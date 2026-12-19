import unittest
from unittest.mock import patch

from app import create_app
from sqlalchemy import create_engine
from sqlalchemy.exc import OperationalError
from app.services.tickets import tickets


class ApiTests(unittest.TestCase):
    def setUp(self):
        engine = create_engine("sqlite://")
        self.addCleanup(engine.dispose)
        tickets.metadata.create_all(engine)
        self.app = create_app(engine)
        self.client = self.app.test_client()
        self.url = "/api/tickets"

    def test_ready(self):
        self.assertEqual(self.client.get("/ready").status_code, 200)

    def test_database_unavailable(self):
        store = self.app.extensions["tickets"]
        with patch.object(store, "probe", side_effect=OperationalError(
            "SELECT 1", {}, RuntimeError("database offline")
        )):
            self.assertEqual(self.client.get("/health").status_code, 200)
            self.assertEqual(self.client.get("/ready").status_code, 503)

    def test_dashboard(self):
        self.assertIn(b"New ticket", self.client.get("/dashboard").data)

    def test_health(self):
        response = self.client.get("/health")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json["status"], "ok")

    def test_ticket_lifecycle(self):
        response = self.client.post(self.url, json={"title": "VPN"})
        self.assertEqual(response.status_code, 201)
        path = response.location
        self.assertEqual(self.client.get(path).json["status"], "Open")
        self.assertEqual(self.client.patch(path, json={"status": "Resolved"}).status_code, 200)
        self.assertEqual(self.client.get(self.url + "?status=Open").json, [])
        self.assertEqual(self.client.get(path).json["status"], "Resolved")
        self.assertEqual(self.client.delete(path).status_code, 204)
        self.assertEqual(self.client.get(path).status_code, 404)

    def test_bad_priority(self):
        data = {"title": "VPN", "priority": "Urgent"}
        self.assertEqual(self.client.post(self.url, json=data).status_code, 400)
        self.assertEqual(self.client.get(self.url).json, [])

    def test_request_log(self):
        with self.assertLogs(self.app.logger, level="INFO") as logs:
            self.client.get("/health?token=example")
        self.assertIn("status=200 duration_ms=", logs.output[0])
        self.assertNotIn("example", logs.output[0])

    @patch.dict("os.environ", APP_PORT="5050", LOG_LEVEL="warning")
    def test_config(self):
        config = create_app(create_engine("sqlite://")).config
        self.assertEqual(config["APP_PORT"], 5050)
        self.assertEqual(config["LOG_LEVEL"], "WARNING")
