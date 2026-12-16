"""ViewModel for the Menu Catalog screen."""

from __future__ import annotations

from app.models.menu_item import MenuItem
from app.repositories.menu_repository import MenuRepository
from app.services.cart_service import CartService


class MenuViewModel:
    """Provides grouped menu data and handles adding items to the cart."""

    def __init__(self, menu_repo: MenuRepository, cart_service: CartService) -> None:
        self._menu_repo = menu_repo
        self._cart = cart_service

    def get_grouped_menu(self) -> dict[str, list[MenuItem]]:
        """Return menu items grouped by category."""
        return self._menu_repo.get_grouped_by_category()

    def add_to_cart(self, item: MenuItem) -> int:
        """Add item to cart and return updated total item count."""
        self._cart.add_item(item)
        return self._cart.total_count
