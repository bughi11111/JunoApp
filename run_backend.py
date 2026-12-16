"""Entry point for the Juno Wine Garden Kitchen Display & REST API server."""

from __future__ import annotations

from backend.server import create_app


def main() -> None:
    """Start the Flask server on localhost:5000."""
    app = create_app()
    app.run(host="127.0.0.1", port=5000, debug=False)


if __name__ == "__main__":
    main()
