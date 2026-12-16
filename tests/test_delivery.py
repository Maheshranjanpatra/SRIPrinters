import unittest
from unittest.mock import patch

import requests

from app import create_app
from app.services.delivery import calculate_road_route, google_route, validate_coordinate


class DeliveryTestCase(unittest.TestCase):
    def setUp(self):
        self.app = create_app({
            "TESTING": True,
            "SECRET_KEY": "test-secret",
            "DELIVERY_ROUTING_PROVIDER": "local",
            "DELIVERY_MAX_DISTANCE_KM": 30,
            "DELIVERY_ROUTING_TIMEOUT": 15,
            "DELIVERY_LOCAL_ROAD_FACTOR": 1.25,
            "DELIVERY_LOCAL_AVERAGE_SPEED_KMH": 25,
            "SHOP_LATITUDE": 19.9060168,
            "SHOP_LONGITUDE": 83.1523823,
        })

    def test_valid_coordinates_and_nan_rejected(self):
        with self.app.app_context():
            self.assertEqual(validate_coordinate("19.5", "delivery latitude"), 19.5)
            for value in (None, "abc", float("nan"), float("inf"), 91):
                with self.subTest(value=value):
                    with self.assertRaises(ValueError):
                        validate_coordinate(value, "delivery latitude", -90, 90)

    def test_local_route_is_estimate_and_no_api_key_needed(self):
        with self.app.app_context():
            route = calculate_road_route(19.9060168, 83.1523823)
            self.assertEqual(route["provider"], "local")
            self.assertTrue(route["is_estimate"])
            self.assertIsNone(route["encoded_polyline"])
            self.assertGreater(route["distance_km"], 0)
            self.assertGreater(route["duration_seconds"], 0)

    def test_local_route_rejects_distance_limit(self):
        with self.app.app_context():
            with self.assertRaises(ValueError):
                calculate_road_route(25.0, 83.1523823)

    def test_google_missing_key_is_clear(self):
        self.app.config["DELIVERY_ROUTING_PROVIDER"] = "google"
        self.app.config["GOOGLE_MAPS_API_KEY"] = ""
        with self.app.app_context():
            with self.assertRaisesRegex(RuntimeError, "GOOGLE_MAPS_API_KEY"):
                calculate_road_route(19.9060168, 83.1523823)

    @patch("app.services.delivery.requests.post")
    def test_google_successful_response(self, post):
        post.return_value.raise_for_status = lambda: None
        post.return_value.json.return_value = {
            "routes": [{
                "distanceMeters": 12500,
                "duration": "1800s",
                "polyline": {"encodedPolyline": "_p~iF~ps|U"}
            }]
        }
        self.app.config["GOOGLE_MAPS_API_KEY"] = "test-key"
        with self.app.app_context():
            route = google_route(19.9060168, 83.1523823)
            self.assertEqual(route["provider"], "google")
            self.assertFalse(route["is_estimate"])
            self.assertEqual(route["distance_km"], 12.50)
            self.assertEqual(route["duration_seconds"], 1800)
            headers = post.call_args.kwargs["headers"]
            self.assertEqual(headers["X-Goog-Api-Key"], "test-key")
            self.assertIn("routes.distanceMeters", headers["X-Goog-FieldMask"])

    @patch("app.services.delivery.requests.post")
    def test_google_empty_routes_and_timeout(self, post):
        post.return_value.raise_for_status = lambda: None
        post.return_value.json.return_value = {"routes": []}
        self.app.config["GOOGLE_MAPS_API_KEY"] = "test-key"
        with self.app.app_context():
            with self.assertRaisesRegex(RuntimeError, "No driving route"):
                google_route(19.9060168, 83.1523823)

        post.side_effect = requests.Timeout()
        with self.app.app_context():
            with self.assertRaisesRegex(RuntimeError, "timed out"):
                google_route(19.9060168, 83.1523823)

    def test_invalid_provider_configuration(self):
        self.app.config["DELIVERY_ROUTING_PROVIDER"] = "unknown"
        with self.app.app_context():
            with self.assertRaisesRegex(RuntimeError, "Invalid delivery routing"):
                calculate_road_route(19.9060168, 83.1523823)


if __name__ == "__main__":
    unittest.main()
