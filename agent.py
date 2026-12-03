
import json
from pathlib import Path
from datetime import datetime

from inventory import check_inventory, recommend_substitutes
from shipping import calculate_shipping
from decision_engine import analyze_abandonment
from coupon import create_coupon
from message_generator import generate_messages
from send_time import predict_send_time


BASE_DIR = Path(__file__).resolve().parent
DATABASE_DIR = BASE_DIR / "database"


def load_customers():
    """Load customer information from the database."""

    customer_file = DATABASE_DIR / "customers.json"

    with open(customer_file, "r", encoding="utf-8") as file:
        data = json.load(file)

    return data.get("customers", [])


def process_abandoned_cart(payload):
    """
    Main abandoned cart recovery agent.

    Validates input, checks inventory, calculates shipping,
    detects possible abandonment reasons, recommends substitutes,
    generates coupons and personalized recovery messages.
    """

    try:

        # ---------------------------------
        # 1. VALIDATE INPUT
        # ---------------------------------

        if not isinstance(payload, dict):
            raise ValueError("Input must be a valid JSON object.")

        user_id = payload.get("user_id")
        items = payload.get("items")
        timestamp = payload.get("timestamp")
        pincode = payload.get("pincode")

        if not isinstance(user_id, str) or not user_id.strip():
            raise ValueError("Valid customer ID is required.")

        if not isinstance(items, list) or not items:
            raise ValueError("Cart must contain at least one product.")

        if not timestamp:
            raise ValueError("Cart timestamp is required.")

        if pincode is None:
            raise ValueError("Customer pincode is required.")

        # Validate timestamp format
        datetime.fromisoformat(
            timestamp.replace("Z", "+00:00")
        )

        # ---------------------------------
        # 2. IDENTIFY CUSTOMER
        # ---------------------------------

        customers = load_customers()

        customer = next(
            (
                item for item in customers
                if item.get("user_id") == user_id
            ),
            None
        )

        if customer is None:
            return {
                "success": False,
                "status": "manual_review_required",
                "message": "Customer not found."
            }

        # ---------------------------------
        # 3. VERIFY INVENTORY
        # ---------------------------------

        inventory_results = check_inventory(items)

        # Stop processing invalid product information
        invalid_items = [
            item for item in inventory_results
            if item.get("status") in [
                "product_not_found",
                "invalid_quantity"
            ]
        ]

        if invalid_items:
            return {
                "success": False,
                "status": "manual_review_required",
                "message": "Invalid product information detected.",
                "inventory_results": invalid_items
            }

        # ---------------------------------
        # 4. CALCULATE CART VALUE
        # ---------------------------------

        cart_total = sum(
            item["subtotal"]
            for item in inventory_results
        )

        # ---------------------------------
        # 5. CALCULATE SHIPPING
        # ---------------------------------

        shipping_result = calculate_shipping(
            pincode,
            cart_total
        )

        # ---------------------------------
        # 6. DETECT ABANDONMENT REASON
        # ---------------------------------

        analysis = analyze_abandonment(
            items,
            inventory_results,
            shipping_result
        )

        # ---------------------------------
        # 7. RECOMMEND SUBSTITUTE PRODUCTS
        # ---------------------------------

        # IMPORTANT: Define substitutes before generating messages.
        substitutes = recommend_substitutes(
            inventory_results
        )

        # ---------------------------------
        # 8. GENERATE PERSONALIZED COUPON
        # ---------------------------------

        coupon = None

        if analysis["reason"] in [
            "high_delivery_fee",
            "price_hesitation"
        ]:

            coupon = create_coupon(
                user_id,
                analysis["reason"]
            )

        # ---------------------------------
        # 9. GENERATE RECOVERY MESSAGES
        # ---------------------------------

        messages = generate_messages(
            customer,
            inventory_results,
            shipping_result,
            analysis,
            coupon,
            substitutes
        )

        # ---------------------------------
        # 10. PREDICT SEND TIME
        # ---------------------------------

        send_time = predict_send_time(
            customer.get("activity_hours", [])
        )

        # ---------------------------------
        # 11. PREPARE FINAL RECOVERY PAYLOAD
        # ---------------------------------

        recovery_payload = {
            "success": True,
            "status": "processed",

            "customer": {
                "user_id": customer["user_id"],
                "name": customer["name"],
                "preferred_channel": customer.get(
                    "preferred_channel", "Email"
                )
            },

            "cart": {
                "items": inventory_results,
                "cart_total": cart_total
            },

            "shipping": shipping_result,

            "abandonment_analysis": analysis,

            "coupon": coupon,

            "substitute_recommendations": substitutes,

            "recovery_messages": messages,

            "recommended_channel": messages[
                "recommended_channel"
            ],

            "send_time_recommendation": send_time,

            "notification_status": "not_sent_mock_mode"
        }

        return recovery_payload

    # ---------------------------------
    # 12. SAFE ERROR HANDLING
    # ---------------------------------

    except (
        ValueError,
        FileNotFoundError,
        json.JSONDecodeError,
        KeyError,
        TypeError
    ) as error:

        return {
            "success": False,
            "status": "safe_failure",
            "error": str(error),
            "notification_status": "not_sent_mock_mode"
        }

    except Exception as error:

        return {
            "success": False,
            "status": "manual_review_required",
            "error": f"Unexpected processing error: {str(error)}",
            "notification_status": "not_sent_mock_mode"
        }


# ---------------------------------
# 13. DIRECT TEST
# ---------------------------------

if __name__ == "__main__":

    sample_payload = {
        "user_id": "U001",

        "items": [
            {
                "product_id": "P103",
                "quantity": 1
            }
        ],

        "timestamp": "2026-12-03T18:30:00",

        "pincode": "600001"
    }

    result = process_abandoned_cart(sample_payload)

    print(
        json.dumps(
            result,
            indent=4
        )
    )
