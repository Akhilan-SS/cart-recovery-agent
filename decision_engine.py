
def analyze_abandonment(
    cart_items,
    inventory_results,
    shipping_result,
    price_threshold=5000
):
    """
    Identify the most likely cart abandonment reason
    using inventory, shipping and cart information.
    """

    # 1. Check for missing or invalid product information
    for item in inventory_results:

        if item["status"] in ["product_not_found", "invalid_quantity"]:
            return {
                "reason": "data_issue",
                "evidence": "Product information is missing or invalid.",
                "recommended_action": "Do not send a promotional message. Request data correction."
            }

    # 2. Check product availability
    unavailable_items = [
        item for item in inventory_results
        if item["status"] in ["out_of_stock", "insufficient_stock"]
    ]

    if unavailable_items:
        product_names = [
            item["product_name"] for item in unavailable_items
        ]

        return {
            "reason": "stock_issue",
            "evidence": f"Unavailable products: {', '.join(product_names)}",
            "recommended_action": "Send a stock alert and recommend available substitutes."
        }

    # 3. Check delivery charges
    delivery_charge = shipping_result["delivery_charge"]
    cart_total = shipping_result["cart_total"]

    delivery_ratio = (
        delivery_charge / cart_total if cart_total > 0 else 0
    )

    if delivery_charge >= 100 or delivery_ratio >= 0.08:

        return {
            "reason": "high_delivery_fee",
            "evidence": (
                f"Delivery charge is Rs.{delivery_charge}, "
                f"which is {delivery_ratio * 100:.1f}% of cart value."
            ),
            "recommended_action": "Consider a shipping discount or free delivery offer."
        }

    # 4. Check for high cart value
    if cart_total >= price_threshold:

        return {
            "reason": "price_hesitation",
            "evidence": f"Cart value of Rs.{cart_total} exceeds the Rs.{price_threshold} threshold.",
            "recommended_action": "Consider a personalized discount coupon."
        }

    # 5. No clear abandonment reason
    return {
        "reason": "unknown",
        "evidence": "No specific inventory, delivery or price issue was identified.",
        "recommended_action": "Send a friendly cart reminder without an automatic discount."
    }

