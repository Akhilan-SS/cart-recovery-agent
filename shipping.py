
import json
import re
from pathlib import Path

# Locate shipping database
BASE_DIR = Path(__file__).resolve().parent
SHIPPING_FILE = BASE_DIR / "database" / "shipping.json"


def load_shipping_data():
    """Load shipping configuration."""

    try:
        with open(SHIPPING_FILE, "r", encoding="utf-8") as file:
            return json.load(file)

    except FileNotFoundError:
        raise FileNotFoundError("Shipping database not found.")

    except json.JSONDecodeError:
        raise ValueError("Invalid shipping database JSON.")


def calculate_shipping(pincode, cart_total):
    """Calculate delivery charges using pincode and cart value."""

    # Validate pincode
    pincode = str(pincode).strip()

    if not re.fullmatch(r"[1-9][0-9]{5}", pincode):
        raise ValueError("Please provide a valid 6-digit Indian pincode.")

    # Validate cart total
    if (
        isinstance(cart_total, bool)
        or not isinstance(cart_total, (int, float))
        or cart_total < 0
    ):
        raise ValueError("Cart total must be a non-negative number.")

    shipping_data = load_shipping_data()

    free_threshold = shipping_data["free_shipping_threshold"]

    # Check free shipping eligibility
    if cart_total >= free_threshold:
        return {
            "pincode": pincode,
            "zone": "Free Shipping",
            "delivery_charge": 0,
            "free_shipping": True,
            "cart_total": cart_total,
            "final_total": cart_total
        }

    # Identify shipping zone
    matched_zone = None

    for zone in shipping_data["shipping_zones"]:
        for prefix in zone["pincode_prefixes"]:

            if pincode.startswith(prefix):
                matched_zone = zone
                break

        if matched_zone:
            break

    # Apply default shipping rate if no zone matches
    if matched_zone:
        zone_name = matched_zone["zone"]
        delivery_charge = matched_zone["delivery_charge"]

    else:
        zone_name = "Default"
        delivery_charge = shipping_data["default_delivery_charge"]

    return {
        "pincode": pincode,
        "zone": zone_name,
        "delivery_charge": delivery_charge,
        "free_shipping": False,
        "cart_total": cart_total,
        "final_total": cart_total + delivery_charge
    }
