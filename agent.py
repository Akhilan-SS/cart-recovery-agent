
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
    """Process an abandoned cart and generate recovery recommendations."""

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

        if not isinstance(timestamp, str) or not timestamp.strip():
            raise ValueError("Cart timestamp is required.")

        if pincode is None:
            raise ValueError("Customer pincode is required.")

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
                "message": "Customer not found.",
                "notification_status": "not_sent_mock_mode"
            }

        # ---------------------------------
        # 3. VERIFY INVENTORY
        # ---------------------------------

        inventory_results = check_inventory(items)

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
                "inventory_results": invalid_items,
                "notification_status": "not_sent_mock_mode"
            }

        # ---------------------------------
        # 4. CALCULATE CART VALUES
        # ---------------------------------

        # Value of all quantities requested by the customer
        requested_cart_total = sum(
            item["subtotal"]
            for item in inventory_results
        )

        # Only count products whose requested quantities are available
        fulfillable_items = [
            item for item in inventory_results
            if item["status"] == "available"
        ]

        fulfillable_cart_total = sum(
            item["subtotal"]
            for item in fulfillable_items
        )

        stock_issues = [
            item for item in inventory_results
            if item["status"] in [
                "out_of_stock",
                "insufficient_stock"
            ]
        ]

        order_fulfillable = len(stock_issues) == 0

        # ---------------------------------
        # 5. CALCULATE SHIPPING
        # ---------------------------------

        # Use the fulfillable subtotal for the shipping estimate.
        # Do not present a payable total for an incomplete cart.

        shipping_result = calculate_shipping(
            pincode,
            fulfillable_cart_total
        )

        shipping_result["estimated_only"] = not order_fulfillable

        if order_fulfillable:

            shipping_result["final_total"] = round(
                fulfillable_cart_total
                + shipping_result["delivery_charge"],
                2
            )

        else:

            shipping_result["final_total"] = None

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
                "requested_cart_total": round(
                    requested_cart_total, 2
                ),
                "fulfillable_cart_total": round(
                    fulfillable_cart_total, 2
                ),
                "order_fulfillable": order_fulfillable,
                "stock_issues": stock_issues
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

    print(json.dumps(result, indent=4))
