
import streamlit as st
import json

from pathlib import Path
from agent import process_abandoned_cart
from coupon import redeem_coupon

# =====================================
# PAGE CONFIGURATION
# =====================================

st.set_page_config(
    page_title="Cart Recovery Agent",
    page_icon="🛒",
    layout="wide"
)

BASE_DIR = Path(__file__).resolve().parent
DATABASE_DIR = BASE_DIR / "database"


# =====================================
# LOAD DATABASE
# =====================================

def load_json(filename):
    with open(
        DATABASE_DIR / filename,
        "r",
        encoding="utf-8"
    ) as file:
        return json.load(file)


inventory = load_json("inventory.json")["products"]
customers = load_json("customers.json")["customers"]


# =====================================
# CUSTOM CSS
# =====================================

st.markdown("""
<style>
.main {
    background-color: #f5f7fb;
}

.block-container {
    padding-top: 2rem;
}

.metric-card {
    background: white;
    padding: 18px;
    border-radius: 12px;
    border: 1px solid #e5e7eb;
}
</style>
""", unsafe_allow_html=True)


# =====================================
# HEADER
# =====================================

st.title("🛒 Cart Recovery Agent")

st.caption(
    "Abandoned cart analysis and "
    "personalized customer retention system"
)

st.divider()


# =====================================
# CUSTOMER INPUT
# =====================================

st.subheader("Customer Information")

customer_options = {
    f"{c['name']} ({c['user_id']})": c
    for c in customers
}

selected_customer_name = st.selectbox(
    "Select Customer",
    list(customer_options.keys())
)

customer = customer_options[selected_customer_name]

col1, col2 = st.columns(2)

with col1:
    st.text_input(
        "Customer Name",
        value=customer["name"],
        disabled=True
    )

with col2:
    st.text_input(
        "Preferred Channel",
        value=customer["preferred_channel"],
        disabled=True
    )


# =====================================
# CART INPUT
# =====================================

st.divider()

st.subheader("Abandoned Cart Details")

product_options = {
    f"{p['name']} - ₹{p['price']}": p
    for p in inventory
}

selected_products = st.multiselect(
    "Select Cart Products",
    list(product_options.keys()),
    default=[list(product_options.keys())[0]]
)

cart_items = []

if selected_products:
    st.write("Product Quantities")

    for product_name in selected_products:
        product = product_options[product_name]

        quantity = st.number_input(
            f"Quantity - {product['name']}",
            min_value=1,
            max_value=100,
            value=1,
            key=product["product_id"]
        )

        cart_items.append({
            "product_id": product["product_id"],
            "quantity": quantity
        })


# =====================================
# DELIVERY INFORMATION
# =====================================

st.divider()

st.subheader("Delivery Information")

pincode = st.text_input(
    "Customer Pincode",
    value="600001",
    max_chars=6
)

timestamp = st.text_input(
    "Cart Drop-off Timestamp",
    value="2026-12-03T18:30:00"
)


# =====================================
# AGENT EXECUTION
# =====================================

st.divider()

if st.button(
    "🔍 Analyze Abandoned Cart",
    type="primary",
    use_container_width=True
):
    if not cart_items:
        st.error("Please select at least one product.")

    else:
        payload = {
            "user_id": customer["user_id"],
            "items": cart_items,
            "timestamp": timestamp,
            "pincode": pincode
        }

        try:
            result = process_abandoned_cart(payload)

            st.session_state.pop(
                "coupon_redemption_result",
                None
            )

            st.session_state["agent_result"] = result
            st.session_state["result_customer_id"] = customer["user_id"]

        except Exception as error:
            st.error(f"Agent execution failed: {error}")


# =====================================
# DISPLAY RESULTS
# =====================================

if "agent_result" in st.session_state:

    result = st.session_state["agent_result"]

    st.divider()
    st.subheader("Agent Analysis")

    if not result["success"]:

        st.error(
            result.get("error", result.get("message", "Analysis failed."))
        )

    else:

        # ---------------------------------
        # RESULT CUSTOMER
        # ---------------------------------

        result_customer_id = st.session_state.get(
            "result_customer_id",
            customer["user_id"]
        )

        result_customer = next(
            (
                c for c in customers
                if c["user_id"] == result_customer_id
            ),
            customer
        )

        # ---------------------------------
        # CART STATUS
        # ---------------------------------

        cart = result["cart"]
        shipping = result["shipping"]

        order_fulfillable = cart.get(
            "order_fulfillable",
            all(
                item.get("status") == "available"
                for item in cart.get("items", [])
            )
        )

        requested_cart_total = cart.get(
            "requested_cart_total",
            cart.get("cart_total", 0)
        )

        fulfillable_cart_total = cart.get(
            "fulfillable_cart_total",
            requested_cart_total
        )

        # ---------------------------------
        # ABANDONMENT REASON
        # ---------------------------------

        analysis = result["abandonment_analysis"]

        st.subheader("Abandonment Analysis")

        st.info(
            f"Detected Reason: "
            f"{analysis['reason'].replace('_', ' ').title()}"
        )

        st.write("Evidence:", analysis["evidence"])

        st.write(
            "Recommended Action:",
            analysis["recommended_action"]
        )

        # ---------------------------------
        # ORDER FULFILLMENT STATUS
        # ---------------------------------

        st.subheader("Order Fulfillment Status")

        if order_fulfillable:
            st.success(
                "All requested products and quantities are available."
            )
        else:
            st.warning(
                "The complete cart cannot currently be fulfilled. "
                "Unavailable quantities must be resolved before checkout."
            )

            st.write("Requested cart value:", f"₹{requested_cart_total}")
            st.write(
                "Value of available products:",
                f"₹{fulfillable_cart_total}"
            )

        # ---------------------------------
        # CART AND SHIPPING METRICS
        # ---------------------------------

        st.subheader("Cart and Delivery Analysis")

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Requested Cart Value",
            f"₹{requested_cart_total}"
        )

        col2.metric(
            "Fulfillable Cart Value",
            f"₹{fulfillable_cart_total}"
        )

        col3.metric(
            "Delivery Charge",
            f"₹{shipping['delivery_charge']}"
        )

        if order_fulfillable:
            final_total = shipping.get("final_total")

            if final_total is None:
                final_total = (
                    fulfillable_cart_total
                    + shipping["delivery_charge"]
                )

            st.metric(
                "Final Payable Amount",
                f"₹{final_total}"
            )
        else:
            st.warning(
                "Final payable amount is unavailable because "
                "the complete cart cannot be fulfilled."
            )

        if shipping.get("estimated_only"):
            st.caption(
                "Shipping amount is an estimate, not a confirmed checkout total."
            )

        # ---------------------------------
        # INVENTORY VERIFICATION
        # ---------------------------------

        st.subheader("Inventory Verification")

        st.dataframe(
            cart["items"],
            use_container_width=True
        )

        # ---------------------------------
        # COUPON
        # ---------------------------------

        st.subheader("Personalized Coupon")

        coupon = result.get("coupon")

        if coupon:

            st.success(
                f"Coupon Code: {coupon['code']}"
            )

            st.write(
                "Discount Type:",
                coupon["discount_type"]
            )

            st.write(
                "Discount Value:",
                coupon["discount_value"]
            )

        else:
            st.info("No coupon required for this cart.")

        # ---------------------------------
        # COUPON REDEMPTION
        # ---------------------------------

        if coupon and order_fulfillable:

            st.subheader("Redeem Your Coupon")

            with st.form("coupon_redemption_form"):

                entered_coupon = st.text_input(
                    "Enter Coupon Code",
                    value=coupon["code"]
                ).strip().upper()

                redeem_button = st.form_submit_button(
                    "Redeem Coupon",
                    use_container_width=True
                )

            if redeem_button:

                try:
                    redemption = redeem_coupon(
                        entered_coupon,
                        result_customer_id,
                        fulfillable_cart_total,
                        shipping["delivery_charge"]
                    )

                    st.session_state[
                        "coupon_redemption_result"
                    ] = redemption

                except (
                    ValueError,
                    FileNotFoundError,
                    json.JSONDecodeError
                ) as error:

                    st.session_state[
                        "coupon_redemption_result"
                    ] = {
                        "success": False,
                        "message": str(error)
                    }

            if "coupon_redemption_result" in st.session_state:

                redemption = st.session_state[
                    "coupon_redemption_result"
                ]

                if redemption["success"]:

                    st.success("Coupon redeemed successfully!")

                    col1, col2, col3 = st.columns(3)

                    col1.metric(
                        "Discount Applied",
                        f"₹{redemption['discount']}"
                    )

                    col2.metric(
                        "Shipping Charge",
                        f"₹{redemption['shipping_charge']}"
                    )

                    col3.metric(
                        "Final Payable Amount",
                        f"₹{redemption['final_total']}"
                    )

                else:
                    st.error(redemption["message"])

        elif coupon and not order_fulfillable:

            st.info(
                "Coupon redemption is disabled until all requested "
                "products and quantities are available."
            )

        # ---------------------------------
        # SUBSTITUTE PRODUCTS
        # ---------------------------------

        st.subheader("Substitute Recommendations")

        substitutes = result.get(
            "substitute_recommendations",
            []
        )

        if substitutes:

            st.dataframe(
                substitutes,
                use_container_width=True
            )

        else:
            st.info("No substitute products required.")

        # ---------------------------------
        # SEND TIME
        # ---------------------------------

        st.subheader("Optimal Send-Time Recommendation")

        send_time = result["send_time_recommendation"]

        if send_time["success"]:

            st.success(
                send_time["recommended_send_time"]
            )

            st.caption(send_time["basis"])

        else:
            st.warning(send_time["message"])

        # ---------------------------------
        # CHANNEL
        # ---------------------------------

        st.subheader("Recommended Communication Channel")

        st.success(result["recommended_channel"])

        # ---------------------------------
        # WHATSAPP
        # ---------------------------------

        st.subheader("WhatsApp Message")

        whatsapp = result["recovery_messages"]["whatsapp"]["message"]

        st.text_area(
            "Personalized WhatsApp Copy",
            value=whatsapp,
            height=150
        )

        # ---------------------------------
        # EMAIL
        # ---------------------------------

        st.subheader("Email Message")

        email = result["recovery_messages"]["email"]

        st.text_input(
            "Email Subject",
            value=email["subject"]
        )

        st.text_area(
            "Email Content",
            value=email["message"],
            height=200
        )

        # ---------------------------------
        # FINAL JSON
        # ---------------------------------

        with st.expander("View Complete Recovery JSON"):

            st.json(result)

        st.caption(
            "Demo mode: Messages are generated but not actually sent."
        )
