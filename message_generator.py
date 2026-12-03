
def generate_messages(
    customer,
    inventory_results,
    shipping_result,
    analysis,
    coupon=None,
    substitutes=None
):
    """Generate personalized WhatsApp and Email messages."""

    name = customer.get("name", "there")
    reason = analysis["reason"]

    substitutes = substitutes or []

    unavailable_items = [
        item for item in inventory_results
        if item["status"] in ["out_of_stock", "insufficient_stock"]
    ]

    product_names = [
        item.get("product_name", "Product")
        for item in inventory_results
    ]

    cart_description = ", ".join(product_names)

    whatsapp_message = ""
    email_subject = ""
    email_message = ""

    # ---------------------------------
    # SCENARIO 1: STOCK ISSUE
    # ---------------------------------

    if reason == "stock_issue":

        unavailable_names = ", ".join(
            item["product_name"] for item in unavailable_items
        )

        if substitutes:

            substitute_details = []

            for item in substitutes:

                substitute_details.append(
                    f"{item['substitute_product']} "
                    f"(Rs.{item['substitute_price']})"
                )

            alternatives = ", ".join(substitute_details)

            alternative_message = (
                f"We found an alternative for you: {alternatives}. "
                f"Check it out before completing your order!"
            )

        else:

            alternative_message = (
                "Please check our other available products "
                "for suitable alternatives."
            )

        whatsapp_message = (
            f"Hi {name}! We noticed that you left "
            f"{cart_description} in your shopping cart. "
            f"Unfortunately, {unavailable_names} is currently "
            f"unavailable. We're sorry about that! "
            f"{alternative_message}"
        )

        email_subject = "An update about your shopping cart"

        email_message = (
            f"Hi {name},\n\n"
            f"Thank you for shopping with us!\n\n"
            f"We noticed that you left {cart_description} "
            f"in your cart. Unfortunately, "
            f"{unavailable_names} is currently unavailable.\n\n"
            f"{alternative_message}\n\n"
            f"Thank you for your understanding!"
        )

    # ---------------------------------
    # SCENARIO 2: HIGH DELIVERY FEE
    # ---------------------------------

    elif reason == "high_delivery_fee":

        if coupon and coupon["discount_type"] == "free_shipping":

            offer = (
                f"Use coupon code {coupon['code']} "
                f"for free delivery. This offer is valid for "
                f"48 hours!"
            )

        else:

            offer = (
                "Check whether a free-delivery offer "
                "is available before completing your order."
            )

        whatsapp_message = (
            f"Hi {name}! Your cart is waiting. "
            f"We noticed your delivery charge is "
            f"Rs.{shipping_result['delivery_charge']}. "
            f"{offer} We hope to see you shopping with us!"
        )

        email_subject = "A little help with your delivery charges"

        email_message = (
            f"Hi {name},\n\n"
            f"You still have items waiting in your cart.\n\n"
            f"We noticed that your delivery charge is "
            f"Rs.{shipping_result['delivery_charge']}.\n\n"
            f"{offer}\n\n"
            f"Complete your purchase whenever you're ready!"
        )

    # ---------------------------------
    # SCENARIO 3: PRICE HESITATION
    # ---------------------------------

    elif reason == "price_hesitation":

        if coupon and coupon["discount_type"] == "percentage":

            offer = (
                f"Enjoy {coupon['discount_value']}% off "
                f"with coupon code {coupon['code']}. "
                f"Your offer is valid for 48 hours!"
            )

        else:

            offer = "Your selected products are waiting for you."

        whatsapp_message = (
            f"Hi {name}! Still thinking about your "
            f"{cart_description}? We have something special "
            f"for you. {offer} "
            f"Don't miss out on your favourite products!"
        )

        email_subject = "A special offer for your shopping cart"

        email_message = (
            f"Hi {name},\n\n"
            f"We noticed that you were interested in "
            f"{cart_description}.\n\n"
            f"{offer}\n\n"
            f"Your shopping cart is waiting for you. "
            f"Complete your purchase when you're ready!"
        )

    # ---------------------------------
    # SCENARIO 4: GENERAL REMINDER
    # ---------------------------------

    else:

        whatsapp_message = (
            f"Hi {name}! You left {cart_description} "
            f"in your shopping cart. "
            f"Your selected products are waiting for you. "
            f"Visit your cart whenever you're ready!"
        )

        email_subject = "You left something in your cart"

        email_message = (
            f"Hi {name},\n\n"
            f"You recently added {cart_description} "
            f"to your shopping cart.\n\n"
            f"Your selected products are waiting for you. "
            f"Visit your cart whenever you're ready!\n\n"
            f"Thank you for shopping with us."
        )

    # ---------------------------------
    # SELECT COMMUNICATION CHANNEL
    # ---------------------------------

    preferred_channel = customer.get(
        "preferred_channel", "Email"
    )

    if preferred_channel not in ["WhatsApp", "Email"]:
        preferred_channel = "Email"

    return {
        "whatsapp": {
            "message": whatsapp_message
        },
        "email": {
            "subject": email_subject,
            "message": email_message
        },
        "recommended_channel": preferred_channel
    }
