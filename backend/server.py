"""Flask REST API & Kitchen Display System server."""

from __future__ import annotations

from pathlib import Path

from flask import Flask, jsonify, render_template, request
from flask_cors import CORS

from app.core.config import RUNTIME_DATA_DIR
from app.models.order import OrderStatus
from backend.storage import OrderStorage


def create_app(storage_path: Path | None = None) -> Flask:
    """Application factory for the Juno backend."""
    template_dir = Path(__file__).resolve().parent / "templates"
    app = Flask(__name__, template_folder=str(template_dir))
    CORS(app, origins=["http://127.0.0.1:5000", "http://localhost:5000"])

    resolved_path = Path(storage_path) if storage_path else (RUNTIME_DATA_DIR / "orders.json")
    storage = OrderStorage(resolved_path)

    @app.get("/")
    def kitchen_display():
        return render_template("kitchen_display.html")

    @app.get("/api/health")
    def health():
        return jsonify({"status": "ok"})

    @app.get("/api/orders")
    def list_orders():
        status = request.args.get("status")
        username = request.args.get("username")
        orders = storage.list_orders(status=status, username=username)
        return jsonify({"orders": [o.to_dict() for o in orders]})

    @app.post("/api/orders")
    def create_order():
        payload = request.get_json(silent=True)
        if not isinstance(payload, dict):
            return jsonify({"error": "Invalid JSON object payload."}), 400

        items = payload.get("items") if "items" in payload else payload.get("produse")
        if not isinstance(items, list) or not items or not all(isinstance(i, dict) for i in items):
            return jsonify({"error": "Order must contain a non-empty list of item objects."}), 400

        raw_total = payload.get("total", 0)
        try:
            total = int(raw_total)
        except (TypeError, ValueError):
            return jsonify({"error": "Order total must be an integer."}), 400
        if total < 0:
            return jsonify({"error": "Order total cannot be negative."}), 400

        order = storage.create_order(payload)
        return jsonify({"status": "created", "order": order.to_dict()}), 201

    @app.post("/api/orders/<order_id>/ready")
    def mark_order_ready(order_id: str):
        updated = storage.update_status(order_id, OrderStatus.READY)
        if updated is None:
            return jsonify({"error": "Order not found."}), 404
        return jsonify({"status": "ready", "order": updated.to_dict()})

    @app.post("/api/orders/<order_id>/ack")
    def acknowledge_order(order_id: str):
        updated = storage.update_status(order_id, OrderStatus.COMPLETED)
        if updated is None:
            return jsonify({"error": "Order not found."}), 404
        return jsonify({"status": "completed", "order": updated.to_dict()})

    return app
