# 📊 UPI Transaction Analytics — Data Project

## 🎯 Project Motive
## Active Link : https://upi-transaction-analytics.streamlit.app/

India's Unified Payments Interface (UPI) processes **billions of transactions every month**, making it one of the largest real-time payment systems in the world. With this massive scale comes critical challenges:

- **Fraud Detection** — Identifying the tiny fraction of fraudulent transactions hidden among legitimate ones.
- **Spending Pattern Analysis** — Understanding *when*, *where*, and *how* users transact to improve services.
- **Demographic Insights** — Revealing behavioral differences across age groups, states, and device ecosystems.
- **Operational Intelligence** — Helping banks, fintech companies, and regulators make data-driven decisions.

This project aims to **analyze 250,000 UPI transactions from the year 2024** to uncover actionable insights and build an **interactive Streamlit dashboard** that makes the data explorable by anyone — no coding required.

---

## 📁 Dataset Overview

| Property         | Detail                                              |
| ---------------- | --------------------------------------------------- |
| **File**         | `transaction.xlsx`                                  |
| **Size**         | ~35 MB                                              |
| **Records**      | 250,000 transactions                                |
| **Time Span**    | January 1, 2024 → December 30, 2024                |
| **Missing Data** | **None** — all 18 columns are fully populated       |

### Column Dictionary

| #  | Column               | Type     | Description                                       |
| -- | -------------------- | -------- | ------------------------------------------------- |
| 1  | `Sr No.`             | int      | Row serial number                                 |
| 2  | `transaction id`     | string   | Unique transaction identifier (e.g. TXN0000000001)|
| 3  | `timestamp`          | datetime | Date & time of the transaction                    |
| 4  | `transaction type`   | string   | **P2P** (Person-to-Person) or **P2M** (Person-to-Merchant) |
| 5  | `merchant_category`  | string   | Category — Entertainment, Grocery, Fuel, Shopping, etc. |
| 6  | `amount (INR)`       | int      | Transaction amount in Indian Rupees (₹10 – ₹42,099) |
| 7  | `transaction_status` | string   | SUCCESS, FAILED, or PENDING                       |
| 8  | `sender_age_group`   | string   | Age bracket of the sender (18-25, 26-35, 36-45, etc.) |
| 9  | `receiver_age_group` | string   | Age bracket of the receiver                       |
| 10 | `sender_state`       | string   | Indian state of the sender (Delhi, Karnataka, UP, etc.) |
| 11 | `sender_bank`        | string   | Sender's bank (SBI, ICICI, Axis, Yes Bank, PNB, etc.) |
| 12 | `receiver_bank`      | string   | Receiver's bank                                   |
| 13 | `device_type`        | string   | Android or iOS                                    |
| 14 | `network_type`       | string   | 4G, 5G, or WiFi                                   |
| 15 | `fraud_flag`         | int      | **0** = Legitimate, **1** = Fraudulent            |
| 16 | `hour_of_day`        | int      | Hour extracted from timestamp (0–23)               |
| 17 | `day_of_week`        | string   | Day name (Monday–Sunday)                          |
| 18 | `is_weekend`         | int      | **1** = Weekend (Sat/Sun), **0** = Weekday        |

---

## 📈 Key Insights from Exploratory Analysis

> These findings are derived from the Jupyter notebook `transaction_analysis.ipynb`.

### 💰 Transaction Amounts
- **Mean**: ₹1,312 | **Median**: ₹629 → distribution is **heavily right-skewed** (many small transactions, few large ones).
- **Range**: ₹10 to ₹42,099.
- **Std. Deviation**: ₹1,848 — indicating wide variance.

### 🕐 Temporal Patterns
- Transactions **peak between 11 AM – 7 PM** (afternoon to evening).
- **~29% of transactions** occur on weekends; weekdays dominate activity.

### 🚨 Fraud Landscape
- Only **0.19% of transactions** are flagged as fraudulent (480 out of 250,000).
- This extreme class imbalance is a key challenge for any fraud detection model.

### 📱 Device & Network
- Both **Android** and **iOS** devices are represented.
- Network types include **4G**, **5G**, and **WiFi**.

---

## 🖥️ Dashboard Summary — What It Will Show

The planned **Streamlit interactive dashboard** will present the following panels:

### 1. 🏠 Overview Panel
| Metric                    | Description                              |
| ------------------------- | ---------------------------------------- |
| Total Transactions        | Count of all records (250K)              |
| Total Volume (₹)          | Sum of all transaction amounts           |
| Success Rate (%)          | Percentage of successful transactions    |
| Fraud Rate (%)            | Percentage of flagged transactions       |

### 2. 📊 Transaction Distribution
- **Histogram** of transaction amounts with KDE overlay.
- **Box plot** comparing amounts across merchant categories.

### 3. 📅 Time-Series Analysis
- **Daily / Monthly transaction volume** trend line.
- **Hourly heatmap** — transactions by hour × day of week.
- **Weekend vs. Weekday** comparison bar chart.

### 4. 🗺️ Geographic & Demographic Breakdown
- **State-wise transaction count** bar chart / map.
- **Age group distribution** — sender & receiver.
- **Bank-wise market share** — sender & receiver banks.

### 5. 📱 Device & Network Analytics
- **Android vs iOS** transaction split.
- **Network type (4G / 5G / WiFi)** usage distribution.
- Cross-tabulation of device × network × fraud rate.

### 6. 🚨 Fraud Analysis Panel
- **Fraud by merchant category** — which categories see more fraud.
- **Fraud by hour of day** — peak fraud hours.
- **Fraud by amount range** — are high-value transactions riskier?
- **Fraud by device/network** — any device-specific patterns.

### 7. 🔍 Interactive Filters
Users will be able to filter by:
- Date range
- Transaction type (P2P / P2M)
- Merchant category
- State
- Bank
- Device type
- Fraud flag

---

## 🛠️ Tech Stack

| Tool        | Purpose                                |
| ----------- | -------------------------------------- |
| **Python**  | Core programming language              |
| **Pandas**  | Data loading, cleaning & manipulation  |
| **openpyxl**| Reading `.xlsx` Excel files            |
| **Plotly**  | Interactive charts & visualizations    |
| **Streamlit**| Web-based interactive dashboard       |
| **Seaborn / Matplotlib** | Static EDA plots (notebook) |

---

## 🚀 Getting Started

### Prerequisites
- Python 3.10+
- pip

### Installation

```bash
# Clone or navigate to the project directory
cd "DATA PROJECT"

# Create a virtual environment (recommended)
python -m venv .venv
.venv\Scripts\activate    # Windows

# Install dependencies
pip install -r requirements.txt
```

### Run the Dashboard

```bash
streamlit run app.py
```

> **Note**: The dashboard script (`app.py`) is under development. The exploratory analysis is available in `transaction_analysis.ipynb`.

---

## 📂 Project Structure

```
DATA PROJECT/
├── .venv/                        # Python virtual environment
├── transaction.xlsx              # Source dataset (250K UPI transactions)
├── transaction_analysis.ipynb    # Jupyter notebook — EDA & insights
├── requirements.txt              # Python dependencies
├── README.md                     # This file
└── app.py                        # Streamlit dashboard (planned)
```

---

## 📝 License

This project is for **educational and analytical purposes only**. The transaction data is synthetic / anonymized and does not represent real financial records.

---

<p align="center">
  <b>Built with 💜 by Poorva</b>
</p>
