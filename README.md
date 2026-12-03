# 🛒 Cart Recovery Agent

An intelligent abandoned cart recovery system designed for e-commerce platforms. It analyzes abandoned shopping carts, identifies possible reasons for abandonment, and generates personalized customer recovery messages.

## 🌐 Live Demo

**Try the application here:**

https://cart-recovery-agent-akhilan.streamlit.app

## 🎯 Project Objective

To reduce shopping cart abandonment by identifying potential issues such as product unavailability, high delivery charges, and price hesitation, then recommending suitable recovery actions.

## ✨ Key Features

- **Inventory Verification:** Checks product availability and requested quantities.
- **Shipping Calculation:** Estimates delivery charges based on customer pincode.
- **Abandonment Detection:** Identifies stock issues, high delivery fees, and price hesitation using rule-based logic.
- **Substitute Recommendations:** Suggests available alternative products.
- **Personalized Coupons:** Generates free-shipping and percentage-discount coupons.
- **Coupon Management:** Supports expiry, single-use validation, and redemption.
- **Message Generation:** Creates personalized WhatsApp and email recovery messages.
- **Send-Time Recommendation:** Recommends a suitable communication time using customer activity history.
- **Interactive Dashboard:** Displays analysis and recovery recommendations through Streamlit.

## 🛠️ Technology Stack

- Python
- Streamlit
- JSON-based data storage
- Pandas

## 📁 Project Structure

```text
cart-recovery-agent/
│
├── database/
│   ├── inventory.json
│   ├── customers.json
│   ├── shipping.json
│   └── coupons.json
│
├── app.py
├── agent.py
├── inventory.py
├── shipping.py
├── decision_engine.py
├── coupon.py
├── message_generator.py
├── send_time.py
├── requirements.txt
└── README.md
```

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/Akhilan-SS/cart-recovery-agent.git
```

### 2. Navigate to the project directory

```bash
cd cart-recovery-agent
```

### 3. Create a virtual environment

```bash
python -m venv venv
```

### 4. Activate the virtual environment

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 5. Install dependencies

```bash
pip install -r requirements.txt
```

### 6. Run the application

```bash
streamlit run app.py
```

## 🧪 Testing

The project has been tested with the following scenarios:

- Available product and successful cart calculation.
- Insufficient inventory and stock validation.
- High delivery fee detection.
- Free-shipping coupon generation and redemption.
- Price hesitation detection and percentage discount generation.
- Invalid product and customer handling.
- Coupon expiry and duplicate redemption prevention.

## 🏗️ System Workflow

1. Receive abandoned cart information.
2. Validate customer and cart details.
3. Verify inventory and product quantities.
4. Calculate estimated delivery charges.
5. Identify the likely abandonment reason.
6. Generate suitable recovery actions and coupons.
7. Recommend substitute products when necessary.
8. Generate personalized WhatsApp and email messages.
9. Recommend an appropriate communication time.
10. Display the complete analysis through the dashboard.

## 🔒 Fail-Safe Mechanisms

- Validates customer, product, quantity, and pincode inputs.
- Prevents checkout calculations when the complete cart cannot be fulfilled.
- Prevents coupon redemption by unauthorized customers.
- Prevents repeated coupon redemption.
- Checks coupon expiry before redemption.
- Uses estimated shipping charges rather than claiming live courier rates.

## ⚠️ Current Limitations

- Uses mock inventory, customer, and shipping datasets.
- Uses rule-based abandonment detection rather than a trained machine-learning model.
- Generates WhatsApp and email messages but does not actually send them.
- Uses JSON files for storage rather than a production database.
- Send-time recommendations are based on predefined customer activity hours.

## 🚀 Future Enhancements

- Integration with real e-commerce inventory systems.
- WhatsApp Business API and email integration.
- Database integration.
- Machine-learning-based abandonment prediction.
- Improved customer behaviour analysis.
- Live deployment and monitoring.

## 👨‍💻 Author

**Akhilan SS**  
Electronics and Communication Engineering Student

GitHub: [Akhilan-SS](https://github.com/Akhilan-SS)

---

*This project is developed as an intelligent e-commerce cart recovery prototype.*
