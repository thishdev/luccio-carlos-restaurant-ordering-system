"""Menu data for Luccio Carlo's restaurant."""

from __future__ import annotations

from typing import Dict

from .models import MenuItem

TABLE_NUMBERS = (1, 2, 3, 4, 5)
SESSIONS = ("early", "late")
SESSION_LABELS = {"early": "Early Session", "late": "Late Session"}
PAYMENT_METHODS = ("cash", "credit card")


def build_menu_catalog() -> Dict[str, Dict[str, MenuItem]]:
    """Return the complete menu grouped by category."""

    starters = {
        "S1": MenuItem("S1", "House Cured Bourbon Gravadlax", "starter", 9.99),
        "S2": MenuItem("S2", "Bloc de Pate", "starter", 14.99),
        "S3": MenuItem("S3", "Village Market Tasting Plate", "starter", 7.99),
        "S4": MenuItem("S4", "White's Out Seafood Cocktail", "starter", 14.99),
        "S5": MenuItem("S5", "Twice Baked Essex Camembert Souffle", "starter", 9.99),
    }

    mains = {
        "M1": MenuItem("M1", "28 Day Aged Rib of Beef", "main course", 45.99),
        "M2": MenuItem("M2", "Steak Diane", "main course", 49.99, kitchen_priority=True),
        "M3": MenuItem("M3", "Fresh Caught Lobster", "main course", 49.99, kitchen_priority=True),
        "M4": MenuItem("M4", "Rack of Welsh Lamb", "main course", 24.99),
        "M5": MenuItem("M5", "Pan Fried Cod Loin", "main course", 24.99),
        "M6": MenuItem("M6", "Charred Cauliflower Steak", "main course", 29.99),
    }

    desserts = {
        "D1": MenuItem("D1", "Poached Alice Pears", "dessert", 8.99),
        "D2": MenuItem("D2", "Apricot & Brandy Macaroon", "dessert", 7.99),
        "D3": MenuItem("D3", "Floating Island", "dessert", 7.99),
        "D4": MenuItem("D4", "Dark Chocolate & Strawberry Cheesecake", "dessert", 8.99),
        "D5": MenuItem("D5", "Macadamia Blondie & Chocolate Brownie", "dessert", 5.99),
    }

    coffee = {
        "C1": MenuItem("C1", "Coffee and biscuits", "coffee", 5.99),
    }

    beverages = {
        "B1": MenuItem("B1", "Still Water", "beverage", 2.99),
        "B2": MenuItem("B2", "Sparkling Water", "beverage", 3.49),
        "B3": MenuItem("B3", "Orange Juice", "beverage", 3.99),
        "B4": MenuItem("B4", "Italian Soda", "beverage", 4.49),
        "B5": MenuItem("B5", "House Red Wine", "beverage", 7.99),
        "B6": MenuItem("B6", "House White Wine", "beverage", 7.99),
        "B7": MenuItem("B7", "Prosecco Glass", "beverage", 9.99),
        "B8": MenuItem("B8", "Beer", "beverage", 5.99),
    }

    return {
        "starters": starters,
        "mains": mains,
        "desserts": desserts,
        "coffee": coffee,
        "beverages": beverages,
    }


def flatten_menu(catalog: Dict[str, Dict[str, MenuItem]]) -> Dict[str, MenuItem]:
    """Flatten grouped menu data into a code lookup map."""

    menu: Dict[str, MenuItem] = {}
    for category_map in catalog.values():
        menu.update(category_map)
    return menu


def display_menu_section(title: str, section: Dict[str, MenuItem]) -> str:
    lines = [title]
    for item in section.values():
        suffix = " - priority kitchen order" if item.kitchen_priority else ""
        lines.append(f"{item.code}: {item.name} - \u00A3{item.price:.2f}{suffix}")
    return "\n".join(lines)


def display_full_menu(catalog: Dict[str, Dict[str, MenuItem]]) -> str:
    return "\n\n".join(
        [
            display_menu_section("Starters", catalog["starters"]),
            display_menu_section("Main courses", catalog["mains"]),
            display_menu_section("Desserts", catalog["desserts"]),
            display_menu_section("Coffee", catalog["coffee"]),
            display_menu_section("Beverages", catalog["beverages"]),
        ]
    )

