
import json
import secrets
import string
import math
from pathlib import Path
from datetime import datetime, timedelta, timezone

BASE_DIR = Path(__file__).resolve().parent
COUPON_FILE = BASE_DIR / "database" / "coupons.json"


def load_coupons():
    """Load previously generated coupons."""

    try:
        with open(COUPON_FILE, "r", encoding="utf-8") as file:
            data = json.load(file)
            return data.get("coupons", [])

    except FileNotFoundError:
        return []

    except json.JSONDecodeError:
        raise ValueError("Coupon database contains invalid JSON.")


def save_coupons(coupons):
    """Save coupons to the JSON database."""

    with open(COUPON_FILE, "w", encoding="utf-8") as file:
        json.dump({"coupons": coupons}, file, indent=4)


def generate_code():
    """Generate a unique random coupon code."""

    characters = string.ascii_uppercase + string.digits

    return "CART-" + "".join(
        secrets.choice(characters) for _ in range(8)
    )


def create_coupon(user_id, abandonment_reason):
    """
    Generate a personalized, single-use coupon.

    Reuse an existing active, unexpired coupon for the
    same customer and abandonment reason.
    """

    if not isinstance(user_id, str) or not user_id.strip():
        raise ValueError("A valid user ID is required.")

    coupon_settings = {
        "high_delivery_fee": {
            "discount_type": "free_shipping",
            "discount_value": 0
        },
        "price_hesitation": {
            "discount_type": "percentage",
            "discount_value": 5
        }
    }

    if abandonment_reason not in coupon_settings:
        return None

    coupons = load_coupons()
    now = datetime.now(timezone.utc)

    # Expire old active coupons
    for existing in coupons:
        if existing.get("status") == "active":
            expiry = datetime.fromisoformat(
                existing["expires_at"]
            )

            if expiry.tzinfo is None:
                expiry = expiry.replace(tzinfo=timezone.utc)

            if now >= expiry:
                existing["status"] = "expired"

    # Reuse an existing active coupon for this customer
    for existing in coupons:

        if (
            existing.get("user_id") == user_id
            and existing.get("reason") == abandonment_reason
            and existing.get("status") == "active"
        ):
            save_coupons(coupons)
            return existing

    existing_codes = {
        coupon["code"] for coupon in coupons
    }

    # Generate a unique code
    for _ in range(10):
        code = generate_code()

        if code not in existing_codes:
            break
    else:
        raise RuntimeError("Unable to generate a unique coupon.")

    settings = coupon_settings[abandonment_reason]

    coupon = {
        "code": code,
        "user_id": user_id,
        "reason": abandonment_reason,
        "discount_type": settings["discount_type"],
        "discount_value": settings["discount_value"],
        "max_discount": 300,
        "single_use": True,
        "status": "active",
        "created_at": now.isoformat(),
        "expires_at": (
            now + timedelta(hours=48)
        ).isoformat()
    }

    coupons.append(coupon)
    save_coupons(coupons)

    return coupon


def redeem_coupon(code, user_id, cart_total, shipping_charge=0):
    """
    Validate and redeem a coupon exactly once.

    cart_total: Product subtotal before shipping.
    shipping_charge: Delivery charge to be removed by free-shipping coupons.
    """

    if (
        not isinstance(code, str)
        or not isinstance(user_id, str)
        or not user_id.strip()
    ):
        raise ValueError("Invalid coupon or customer information.")

    for value, name in [
        (cart_total, "Cart total"),
        (shipping_charge, "Shipping charge")
    ]:
        if (
            isinstance(value, bool)
            or not isinstance(value, (int, float))
            or not math.isfinite(value)
            or value < 0
        ):
            raise ValueError(f"Invalid {name.lower()}.")

    coupons = load_coupons()

    for coupon in coupons:

        if coupon["code"] != code:
            continue

        if coupon["user_id"] != user_id:
            return {
                "success": False,
                "message": "Coupon belongs to another customer."
            }

        if coupon["status"] != "active":
            return {
                "success": False,
                "message": "Coupon already used or unavailable."
            }

        expiry = datetime.fromisoformat(coupon["expires_at"])

        if expiry.tzinfo is None:
            expiry = expiry.replace(tzinfo=timezone.utc)

        if datetime.now(timezone.utc) >= expiry:
            coupon["status"] = "expired"
            save_coupons(coupons)

            return {
                "success": False,
                "message": "Coupon has expired."
            }

        if coupon["discount_type"] == "percentage":

            discount = min(
                cart_total * coupon["discount_value"] / 100,
                coupon["max_discount"]
            )

        elif coupon["discount_type"] == "free_shipping":

            discount = shipping_charge

        else:
            return {
                "success": False,
                "message": "Unsupported coupon type."
            }

        final_total = cart_total + shipping_charge - discount

        coupon["status"] = "redeemed"
        coupon["redeemed_at"] = datetime.now(
            timezone.utc
        ).isoformat()

        save_coupons(coupons)

        return {
            "success": True,
            "discount": round(discount, 2),
            "product_total": round(cart_total, 2),
            "shipping_charge": round(shipping_charge, 2),
            "final_total": round(final_total, 2),
            "message": "Coupon redeemed successfully."
        }

    return {
        "success": False,
        "message": "Coupon not found."
    }
