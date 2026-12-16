"""Integration test verifying Kivy KV files and ScreenManager build cleanly."""

import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

_PROJECT_ROOT = Path(__file__).resolve().parent.parent
_KIVY_DIR = _PROJECT_ROOT / ".kivy"
_KIVY_DIR.mkdir(parents=True, exist_ok=True)
os.environ.setdefault("KIVY_HOME", str(_KIVY_DIR))
os.environ.setdefault("KIVY_NO_ARGS", "1")


class KivyBuildTests(unittest.TestCase):
    def test_app_builds_all_screens_and_populates_views(self) -> None:
        from app.app import JunoApp
        from app.core.config import AppConfig

        with tempfile.TemporaryDirectory() as tmp_dir:
            tmp_path = Path(tmp_dir)
            config = AppConfig(
                db_path=tmp_path / "ui_test.db",
                orders_fallback_file=tmp_path / "orders.json",
            )
            app = JunoApp(config=config)
            root = app.build()
            app.root = root

            self.assertEqual(
                set(root.screen_names),
                {"login", "home", "menu", "reservation", "cart"},
            )

            # Trigger pre-enter population on menu, reservation, and cart screens
            menu_screen = root.get_screen("menu")
            menu_screen.on_pre_enter()
            self.assertGreater(len(menu_screen.ids.menu_container.children), 0)

            res_screen = root.get_screen("reservation")
            res_screen.on_pre_enter()
            self.assertEqual(len(res_screen.ids.tables_grid.children), config.table_count)
            self.assertEqual(len(res_screen.ids.time_slots_grid.children), len(config.time_slots))

            cart_screen = root.get_screen("cart")
            cart_screen.on_pre_enter()
            self.assertEqual(cart_screen.total_text, "TOTAL: 0 RON")

            # Verify clicking '+' on a ProductCard adds the item to cart
            cards = [
                child
                for child in menu_screen.ids.menu_container.children
                if child.__class__.__name__ == "ProductCard"
            ]
            self.assertGreater(len(cards), 0)
            add_btn = next(
                c for c in cards[-1].children if c.__class__.__name__ == "Button"
            )
            add_btn.trigger_action(duration=0)
            self.assertEqual(app.cart_service.total_count, 1)
            self.assertEqual(menu_screen.cart_count, 1)

            # Verify CartItemRow '+' and '-' buttons work in CartScreen
            cart_screen.on_pre_enter()
            rows = [
                child
                for child in cart_screen.ids.cart_items_container.children
                if child.__class__.__name__ == "CartItemRow"
            ]
            self.assertEqual(len(rows), 1)
            row_buttons = self._find_buttons(rows[0])
            plus_btn = next(b for b in row_buttons if b.text == "+")
            minus_btn = next(b for b in row_buttons if b.text == "-")
            plus_btn.trigger_action(duration=0)
            self.assertEqual(app.cart_service.total_count, 2)
            minus_btn.trigger_action(duration=0)
            self.assertEqual(app.cart_service.total_count, 1)

            # Verify Place Order opens Kitchen Display when submitted to server
            with patch.object(
                app.order_repo,
                "submit_order",
                side_effect=lambda order: (order, True),
            ), patch("app.ui.screens.cart_screen.webbrowser.open") as mock_open:
                cart_screen.place_order()
                mock_open.assert_called_once_with("http://127.0.0.1:5000/")
                self.assertEqual(app.cart_service.total_count, 0)

    @staticmethod
    def _find_buttons(widget) -> list:
        found = []
        for child in widget.children:
            if child.__class__.__name__ == "Button":
                found.append(child)
            found.extend(KivyBuildTests._find_buttons(child))
        return found


if __name__ == "__main__":
    unittest.main()
