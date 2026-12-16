
import math
import re
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

import requests
from flask import current_app


ROUTES_API_URL = "https://routes.googleapis.com/directions/v2:computeRoutes"
FIELD_MASK = "routes.distanceMeters,routes.duration,routes.polyline.encodedPolyline"


def validate_coordinate(value, name, minimum=-90, maximum=90):
    if value is None or isinstance(value, bool):
        raise ValueError(f"Select a valid {name}.")

    try:
        coordinate = Decimal(str(value).strip())
    except (InvalidOperation, TypeError, ValueError):
        raise ValueError(f"Select a valid {name}.")

    if not coordinate.is_finite():
        raise ValueError(f"Select a valid {name}.")

    if not Decimal(str(minimum)) <= coordinate <= Decimal(str(maximum)):
        raise ValueError(f"{name.capitalize()} is outside the valid range.")

    return coordinate


def validate_delivery_area(distance_km):
    maximum = Decimal(str(current_app.config["DELIVERY_MAX_DISTANCE_KM"]))
    if not maximum.is_finite() or maximum <= 0:
        raise RuntimeError("The delivery distance limit is invalid.")
    if distance_km > maximum:
        raise ValueError("This delivery location is outside our delivery area.")


def _positive_config(name, default):
    try:
        value = Decimal(str(current_app.config.get(name, default)))
    except (InvalidOperation, TypeError, ValueError):
        raise RuntimeError(f"{name} is invalid.")
    if not value.is_finite() or value <= 0:
        raise RuntimeError(f"{name} must be greater than zero.")
    return value


def haversine_km(origin_lat, origin_lon, destination_lat, destination_lon):
    lat1 = math.radians(float(origin_lat))
    lon1 = math.radians(float(origin_lon))
    lat2 = math.radians(float(destination_lat))
    lon2 = math.radians(float(destination_lon))
    delta_lat = lat2 - lat1
    delta_lon = lon2 - lon1
    a = (
        math.sin(delta_lat / 2) ** 2
        + math.cos(lat1) * math.cos(lat2) * math.sin(delta_lon / 2) ** 2
    )
    return 6371.0 * 2 * math.asin(min(1.0, math.sqrt(a)))


def local_route(latitude, longitude):
    destination_lat = validate_coordinate(latitude, "delivery latitude", -90, 90)
    destination_lon = validate_coordinate(longitude, "delivery longitude", -180, 180)
    origin_lat = validate_coordinate(
        current_app.config["SHOP_LATITUDE"],
        "shop latitude",
        -90,
        90
    )
    origin_lon = validate_coordinate(
        current_app.config["SHOP_LONGITUDE"],
        "shop longitude",
        -180,
        180
    )

    straight_line = haversine_km(
        origin_lat,
        origin_lon,
        destination_lat,
        destination_lon
    )
    road_factor = _positive_config("DELIVERY_LOCAL_ROAD_FACTOR", 1.25)
    speed = _positive_config("DELIVERY_LOCAL_AVERAGE_SPEED_KMH", 25.0)
    distance_km = (
        Decimal(str(straight_line)) * road_factor
    ).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    if distance_km < Decimal("0.01") and straight_line >= 0:
        distance_km = Decimal("0.01")

    duration_seconds = int(
        (distance_km / speed * Decimal("3600")).quantize(
            Decimal("1"),
            rounding=ROUND_HALF_UP
        )
    )
    duration_seconds = max(60, duration_seconds)

    validate_delivery_area(distance_km)

    return {
        "provider": "local",
        "is_estimate": True,
        "distance_km": distance_km,
        "duration_seconds": duration_seconds,
        "encoded_polyline": None,
    }


def google_route(latitude, longitude):
    destination_lat = validate_coordinate(latitude, "delivery latitude", -90, 90)
    destination_lon = validate_coordinate(longitude, "delivery longitude", -180, 180)
    origin_lat = validate_coordinate(
        current_app.config["SHOP_LATITUDE"],
        "shop latitude",
        -90,
        90
    )
    origin_lon = validate_coordinate(
        current_app.config["SHOP_LONGITUDE"],
        "shop longitude",
        -180,
        180
    )

    api_key = str(current_app.config.get("GOOGLE_MAPS_API_KEY") or "").strip()
    if not api_key:
        raise RuntimeError("Google routing is selected but GOOGLE_MAPS_API_KEY is missing.")

    timeout = _positive_config("DELIVERY_ROUTING_TIMEOUT", 15)
    payload = {
        "origin": {"location": {"latLng": {"latitude": float(origin_lat), "longitude": float(origin_lon)}}},
        "destination": {"location": {"latLng": {"latitude": float(destination_lat), "longitude": float(destination_lon)}}},
        "travelMode": "DRIVE",
        "routingPreference": "TRAFFIC_UNAWARE",
        "computeAlternativeRoutes": False,
        "polylineQuality": "OVERVIEW",
        "polylineEncoding": "ENCODED_POLYLINE",
        "languageCode": "en-IN",
        "units": "METRIC",
    }
    headers = {
        "Content-Type": "application/json",
        "X-Goog-Api-Key": api_key,
        "X-Goog-FieldMask": FIELD_MASK,
    }

    try:
        response = requests.post(
            ROUTES_API_URL,
            json=payload,
            headers=headers,
            timeout=float(timeout),
        )
        response.raise_for_status()
        data = response.json()
    except requests.Timeout as exc:
        current_app.logger.warning("Google Routes API request timed out.")
        raise RuntimeError("Distance calculation timed out. Please try again.") from exc
    except requests.RequestException as exc:
        current_app.logger.warning(
            "Google Routes API request failed: %s",
            getattr(exc.response, "status_code", "unknown"),
        )
        raise RuntimeError("Unable to calculate the delivery route right now.") from exc
    except ValueError as exc:
        current_app.logger.warning("Google Routes API returned invalid JSON.")
        raise RuntimeError("The routing service returned an invalid response.") from exc

    if not isinstance(data, dict):
        raise RuntimeError("The routing service returned an invalid response.")
    routes = data.get("routes")
    if not isinstance(routes, list) or not routes:
        raise RuntimeError("No driving route was found for this location.")

    route = routes[0]
    try:
        distance_meters = int(route["distanceMeters"])
        duration_text = str(route["duration"])
        encoded_polyline = route["polyline"]["encodedPolyline"]
        match = re.fullmatch(r"(\d+(?:\.\d+)?)s", duration_text)
        if not match:
            raise ValueError("Invalid duration")
        duration_seconds = int(
            Decimal(match.group(1)).quantize(
                Decimal("1"),
                rounding=ROUND_HALF_UP
            )
        )
    except (KeyError, TypeError, ValueError, InvalidOperation) as exc:
        current_app.logger.warning("Google Routes API response is incomplete.")
        raise RuntimeError("The routing service returned incomplete route details.") from exc

    if distance_meters < 0 or duration_seconds < 0:
        raise RuntimeError("The routing service returned invalid route details.")
    if not isinstance(encoded_polyline, str) or not encoded_polyline:
        encoded_polyline = None

    distance_km = (
        Decimal(distance_meters) / Decimal("1000")
    ).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    validate_delivery_area(distance_km)

    return {
        "provider": "google",
        "is_estimate": False,
        "distance_km": distance_km,
        "duration_seconds": duration_seconds,
        "encoded_polyline": encoded_polyline,
    }


def calculate_road_route(latitude, longitude):
    provider = str(current_app.config.get("DELIVERY_ROUTING_PROVIDER", "local")).strip().lower()
    if provider not in {"local", "google"}:
        raise RuntimeError("Invalid delivery routing provider configuration.")
    if provider == "google":
        return google_route(latitude, longitude)
    return local_route(latitude, longitude)
