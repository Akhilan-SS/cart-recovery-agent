
import json
from pathlib import Path

# Locate the inventory database
BASE_DIR = Path(__file__).resolve().parent
INVENTORY_FILE = BASE_DIR / "database" / "inventory.json"


def load_inventory():
    """Load product information from the JSON database."""

    try:
        with open(INVENTORY_FILE, "r", encoding="utf-8") as file:
            data = json.load(file)

        return data.get("products", [])

    except FileNotFoundError:
        raise FileNotFoundError("Inventory database not found.")

    except json.JSONDecodeError:
        raise ValueError("Inventory database contains invalid JSON.")


def get_product(product_id):
    """Find a product using its unique product ID."""

    products = load_inventory()

    for product in products:
        if product["product_id"] == product_id:
            return product

    return None


def check_inventory(cart_items):
    """Verify product existence, stock and current price."""

    results = []

    for item in cart_items:

        if not isinstance(item, dict):
            results.append({
                "product_id": None,
                "status": "invalid_quantity"
            })
            continue

        product_id = item.get("product_id")
        quantity = item.get("quantity", 1)

        if (
            not isinstance(quantity, int)
            or isinstance(quantity, bool)
            or quantity <= 0
        ):
            results.append({
                "product_id": product_id,
                "status": "invalid_quantity"
            })
            continue

        product = get_product(product_id)

        if product is None:
            results.append({
                "product_id": product_id,
                "status": "product_not_found"
            })
            continue

        available_stock = product["stock"]

        if available_stock == 0:
            status = "out_of_stock"

        elif available_stock < quantity:
            status = "insufficient_stock"

        else:
            status = "available"

        results.append({
            "product_id": product["product_id"],
            "product_name": product["name"],
            "quantity": quantity,
            "unit_price": product["price"],
            "available_stock": available_stock,
            "subtotal": product["price"] * quantity,
            "status": status,
            "substitute_ids": product.get("substitute_ids", [])
        })

    return results


def recommend_substitutes(inventory_results):
    """
    Recommend alternatives with enough stock
    to fulfil the requested quantity.
    """

    recommendations = []

    for item in inventory_results:

        if item["status"] not in [
            "out_of_stock",
            "insufficient_stock"
        ]:
            continue

        requested_quantity = item.get("quantity", 1)
        substitute_ids = item.get("substitute_ids", [])

        for substitute_id in substitute_ids:

            substitute = get_product(substitute_id)

            if substitute is None:
                continue

            # Check stock against requested quantity
            if substitute["stock"] < requested_quantity:
                continue

            recommendations.append({
                "original_product": item["product_name"],
                "original_product_id": item["product_id"],
                "requested_quantity": requested_quantity,
                "substitute_product": substitute["name"],
                "substitute_product_id": substitute["product_id"],
                "substitute_price": substitute["price"],
                "available_stock": substitute["stock"],
                "reason": "Original product is unavailable"
            })

            # Recommend one suitable alternative
            break

    return recommendations
