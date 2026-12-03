# Cart Recovery Agent
## Operational and Testing Note

### 1. Project Overview

Cart Recovery Agent is a Python-based application designed to identify possible reasons for e-commerce cart abandonment and generate personalized recovery strategies.

The system analyzes cart information, verifies inventory, estimates delivery charges, identifies abandonment reasons, and generates suitable recovery messages and coupons.

### 2. Technology Used

- Python
- Streamlit
- Pandas
- JSON for sample data storage

### 3. Application Setup

**Requirements:** Python and pip.

1. Clone the GitHub repository:
   `https://github.com/Akhilan-SS/cart-recovery-agent`

2. Open the project directory.

3. Create and activate a virtual environment.

4. Install dependencies:
   `pip install -r requirements.txt`

5. Start the application:
   `streamlit run app.py`

### 4. System Workflow

1. Select a customer.
2. Enter cart products and quantities.
3. Provide the delivery pincode.
4. Verify product availability and quantities.
5. Calculate estimated shipping charges.
6. Identify the possible abandonment reason.
7. Generate coupons or recommend substitute products.
8. Prepare personalized WhatsApp and email messages.
9. Recommend a suitable message delivery time.
10. Display the analysis on the Streamlit dashboard.

### 5. Testing and Results

| Test scenario | Expected behaviour | Result |
|---|---|---|
| Available product | Calculate cart and delivery total | Passed |
| Insufficient stock | Identify stock issue and prevent final total | Passed |
| High delivery fee | Generate free-shipping coupon | Passed |
| Coupon redemption | Apply shipping discount | Passed |
| Price hesitation | Generate 5% discount coupon with ₹300 cap | Passed |
| Invalid product | Reject invalid product | Passed |
| Invalid pincode | Reject invalid pincode | Passed |
| Coupon reuse | Prevent duplicate redemption | Passed |
| Expired coupon | Reject expired coupon | Passed |

### 6. Fail-Safe Mechanisms

- Validates customer and product information.
- Checks requested quantities against available stock.
- Prevents final payable calculations for incomplete orders.
- Validates Indian six-digit pincodes.
- Restricts coupon redemption to the intended customer.
- Prevents repeated coupon redemption.
- Checks coupon expiry before applying discounts.
- Handles invalid inputs and missing data through error responses.

### 7. Current Limitations

- Uses sample customer, inventory, and shipping data.
- Uses rule-based logic for abandonment detection.
- WhatsApp and email messages are generated as previews; actual delivery is not integrated.
- Send-time recommendations use predefined customer activity hours.
- JSON files are used instead of a production database.
- Shipping charges are estimates, not live courier quotations.

### 8. Deployment

The application is deployed using Streamlit Community Cloud.

**Live Application:**
https://cart-recovery-agent-akhilan.streamlit.app

**GitHub Repository:**
https://github.com/Akhilan-SS/cart-recovery-agent

### 9. Conclusion

The project demonstrates how an automated system can identify potential reasons for cart abandonment and recommend suitable recovery actions. Testing confirms that the main inventory, shipping, coupon, and message-generation workflows operate as expected in the prototype environment.