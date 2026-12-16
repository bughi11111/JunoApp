"""Tests for Flask REST API and OrderStorage lifecycle."""

import tempfile
import unittest
from pathlib import Path

from backend.server import create_app


class BackendApiTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp_dir = tempfile.TemporaryDirectory()
        self.storage_path = Path(self.tmp_dir.name) / "orders.json"
        self.flask_app = create_app(storage_path=self.storage_path)
        self.client = self.flask_app.test_client()

    def tearDown(self) -> None:
        self.tmp_dir.cleanup()

    def test_health_and_kds_page(self) -> None:
        health = self.client.get("/api/health")
        self.assertEqual(health.status_code, 200)
        self.assertEqual(health.get_json(), {"status": "ok"})

        kds = self.client.get("/")
        self.assertEqual(kds.status_code, 200)
        self.assertIn(b"KITCHEN DISPLAY SYSTEM", kds.data)

    def test_order_lifecycle_pending_ready_ack(self) -> None:
        empty_post = self.client.post("/api/orders", json={"table": "Table 1", "items": []})
        self.assertEqual(empty_post.status_code, 400)

        bad_total = self.client.post(
            "/api/orders",
            json={"table": "Table 1", "total": "invalid", "items": [{"nume": "Wine"}]},
        )
        self.assertEqual(bad_total.status_code, 400)

        bad_body = self.client.post("/api/orders", json=["not-an-object"])
        self.assertEqual(bad_body.status_code, 400)

        create_res = self.client.post(
            "/api/orders",
            json={
                "id": "ord-101",
                "table": "Table 4",
                "username": "admin",
                "total": 60,
                "items": [{"nume": "Aperol Spritz", "quantity": 2}],
            },
        )
        self.assertEqual(create_res.status_code, 201)

        pending = self.client.get("/api/orders?status=pending").get_json()["orders"]
        self.assertEqual(len(pending), 1)
        self.assertEqual(pending[0]["id"], "ord-101")

        ready_res = self.client.post("/api/orders/ord-101/ready")
        self.assertEqual(ready_res.status_code, 200)
        self.assertEqual(ready_res.get_json()["status"], "ready")

        ready_list = self.client.get("/api/orders?status=ready&username=admin").get_json()["orders"]
        self.assertEqual(len(ready_list), 1)

        ack_res = self.client.post("/api/orders/ord-101/ack")
        self.assertEqual(ack_res.status_code, 200)
        self.assertEqual(ack_res.get_json()["status"], "completed")

        ready_after_ack = self.client.get("/api/orders?status=ready").get_json()["orders"]
        self.assertEqual(ready_after_ack, [])


if __name__ == "__main__":
    unittest.main()
