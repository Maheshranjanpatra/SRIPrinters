
import re
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

import requests
from flask import current_app


ROUTES_API_URL = "https://routes.googleapis.com/directions/v2:computeRoutes"


def validate_coordinate(value, name, minimum, maximum):
    try:
        coordinate = Decimal(str(value))
    except (InvalidOperation, TypeError, ValueError):
        raise ValueError(f"Invalid {name}.")

    if not coordinate.is_finite():
        raise ValueError(f"Invalid {name}.")

    if not minimum <= coordinate <= maximum:
        raise ValueError(f"Invalid {name}.")

    return coordinate


def calculate_road_route(latitude, longitude):
    api_key = current_app.config.get("GOOGLE_MAPS_API_KEY")

    if not api_key:
        raise RuntimeError("Google Routes API is not configured.")

    destination_lat = validate_coordinate(
        latitude,
        "delivery latitude",
        Decimal("-90"),
        Decimal("90")
    )

    destination_lon = validate_coordinate(
        longitude,
        "delivery longitude",
        Decimal("-180"),
        Decimal("180")
    )

    origin_lat = validate_coordinate(
        current_app.config["SHOP_LATITUDE"],
        "shop latitude",
        Decimal("-90"),
        Decimal("90")
    )

    origin_lon = validate_coordinate(
        current_app.config["SHOP_LONGITUDE"],
        "shop longitude",
        Decimal("-180"),
        Decimal("180")
    )

    payload = {
        "origin": {
            "location": {
                "latLng": {
                    "latitude": float(origin_lat),
                    "longitude": float(origin_lon)
                }
            }
        },
        "destination": {
            "location": {
                "latLng": {
                    "latitude": float(destination_lat),
                    "longitude": float(destination_lon)
                }
            }
        },
        "travelMode": "DRIVE",
        "routingPreference": "TRAFFIC_UNAWARE",
        "computeAlternativeRoutes": False,
        "polylineQuality": "OVERVIEW",
        "polylineEncoding": "ENCODED_POLYLINE",
        "languageCode": "en-IN",
        "units": "METRIC"
    }

    headers = {
        "Content-Type": "application/json",
        "X-Goog-Api-Key": api_key,
        "X-Goog-FieldMask": (
            "routes.distanceMeters,"
            "routes.duration,"
            "routes.polyline.encodedPolyline"
        )
    }

    try:
        response = requests.post(
            ROUTES_API_URL,
            json=payload,
            headers=headers,
            timeout=current_app.config.get(
                "DELIVERY_ROUTING_TIMEOUT",
                15
            )
        )

        response.raise_for_status()
        data = response.json()

    except requests.Timeout as exc:
        current_app.logger.warning(
            "Google Routes API request timed out."
        )
        raise RuntimeError(
            "Distance calculation timed out. Please try again."
        ) from exc

    except requests.RequestException as exc:
        current_app.logger.exception(
            "Google Routes API request failed."
        )
        raise RuntimeError(
            "Unable to calculate the delivery route right now."
        ) from exc

    except ValueError as exc:
        current_app.logger.exception(
            "Google Routes API returned invalid JSON."
        )
        raise RuntimeError(
            "The routing service returned an invalid response."
        ) from exc

    routes = data.get("routes") or []

    if not routes:
        raise RuntimeError(
            "No driving route was found for this location."
        )

    route = routes[0]

    try:
        distance_meters = int(route["distanceMeters"])
        duration_text = str(route["duration"])
        encoded_polyline = route["polyline"]["encodedPolyline"]

        duration_match = re.fullmatch(
            r"(\d+(?:\.\d+)?)s",
            duration_text
        )

        if not duration_match:
            raise ValueError("Invalid route duration.")

        duration_seconds = int(
            Decimal(duration_match.group(1)).quantize(
                Decimal("1"),
                rounding=ROUND_HALF_UP
            )
        )

    except (KeyError, TypeError, ValueError, InvalidOperation) as exc:
        current_app.logger.exception(
            "Google Routes API response is incomplete."
        )
        raise RuntimeError(
            "The routing service returned incomplete route details."
        ) from exc

    if distance_meters < 0 or duration_seconds < 0:
        raise RuntimeError("Invalid route details received.")

    distance_km = (
        Decimal(distance_meters) / Decimal("1000")
    ).quantize(
        Decimal("0.01"),
        rounding=ROUND_HALF_UP
    )

    maximum_distance = Decimal(
        str(current_app.config["DELIVERY_MAX_DISTANCE_KM"])
    )

    if distance_km > maximum_distance:
        raise ValueError(
            "This delivery location is outside our delivery area."
        )

    return {
        "distance_meters": distance_meters,
        "distance_km": distance_km,
        "duration_seconds": duration_seconds,
        "encoded_polyline": encoded_polyline
    }
