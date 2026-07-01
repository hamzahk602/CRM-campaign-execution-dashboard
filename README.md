# CRM Campaign Execution Dashboard

A professional **Streamlit** dashboard built for CRM Campaign Executives, simulating the day-to-day responsibilities of campaign planning, audience segmentation, execution monitoring, and business insights — using the **Bank Marketing Dataset**.

## Overview

This dashboard reflects how a WebEngage Campaign Executive plans campaigns, segments customers, monitors execution, collaborates with stakeholders, and presents actionable insights. It contains **three fully interactive dashboards** with KPI cards, data visualizations, filters, and a campaign configuration panel.

> **No Machine Learning or predictive analytics** is included — this is purely a descriptive, campaign-execution-focused dashboard.

---

## Dashboards

### 1. Campaign Command Center
- **KPIs:** Total Customers, Eligible Customers, Successful Conversions, Conversion Rate
- **Visualizations:**
  - Campaign Outcome (Yes vs No)
  - Conversion by Month
  - Conversion by Job
  - Call Duration vs Conversion
- **Features:** Campaign Configuration Panel (Name, Objective, Channel, Status)

### 2. Audience Intelligence
- **KPIs:** High-Value Customers, Returning Customers, Housing Loan Customers, Previous Campaign Success
- **Visualizations:**
  - Age Distribution
  - Balance Distribution
  - Education Distribution
  - Previous Campaign Outcome
- **Features:** Rich filter panel for Month, Job, Age, Education, Contact Type, and Loan Status

### 3. Campaign Optimization Hub
- **KPIs:** Best Performing Month, Best Customer Segment, Average Campaign Attempts, Estimated Campaign ROI
- **Visualizations:**
  - Campaign Funnel
  - Campaign Attempts vs Conversion
  - Monthly Performance Trend
  - Top Customer Segments
- **Features:** 6 data-driven business insights and recommendations for future campaign optimization

---

## Tech Stack

| Tool      | Purpose                          |
|-----------|----------------------------------|
| Streamlit | UI framework & app layout        |
| Pandas    | Data manipulation & aggregation  |
| Plotly    | Interactive charts & visualizations|
| openpyxl  | Excel file parsing               |

---

## Project Structure

```
.
├── app.py              # Main Streamlit application (all 3 dashboards)
├── requirements.txt  # Python dependencies
├── README.md         # Project documentation
└── data/
    └── bank.xlsx     # Bank Marketing dataset (place here or update path)
```

---

## Installation & Setup

1. **Clone or copy** the project files into a local directory.

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Place the dataset:**
   - The app expects the dataset at `/Users/mdhamzahkhan/Desktop/bank.xlsx` by default.
   - To use a custom path, set the environment variable:
     ```bash
     export CRM_DATA_PATH=/path/to/your/bank.xlsx
     ```

4. **Run the Streamlit app:**
   ```bash
   streamlit run app.py
   ```

5. **Open your browser** at the local URL shown (typically `http://localhost:8501`).

---

## Dataset

The dashboard uses the **Bank Marketing Dataset** (UCI Machine Learning Repository), containing data from a Portuguese banking institution's direct marketing campaigns (phone calls) to promote term deposits.

**Key fields used:**
- `age` — Customer age
- `job` — Type of job
- `education` — Education level
- `balance` — Average yearly balance (EUR)
- `housing` / `loan` — Housing and personal loan status
- `contact` — Contact communication type
- `channel` — Campaign channel (SMS, Push Notification, SMS or Email, In-App, On-Site, Push + SMS)
- `month` — Last contact month
- `duration` — Last contact duration (seconds)
- `campaign` — Number of contacts performed during this campaign
- `previous` — Number of contacts performed before this campaign
- `poutcome` — Outcome of the previous marketing campaign
- `y` — Has the client subscribed to a term deposit? (yes/no)

---

## Dataset Enhancement

A `channel` column has been added to the dataset with random assignment of campaign channels:
- **SMS**
- **Push Notification**
- **SMS or Email**
- **In-App**
- **On-Site**
- **Push + SMS**

This enables channel-level performance analysis across all dashboards, including channel conversion rates, channel filtering, and channel-specific business insights.

---

## Key Design Decisions

- **Sidebar Navigation:** Clean, tab-style dashboard switching with persistent campaign configuration across all views.
- **KPI Cards:** Styled HTML cards with color-coded borders for at-a-glance executive reporting.
- **Interactive Plotly Charts:** Hover, zoom, and toggle traces for deep-dive analysis.
- **Modular Code:** Data loading, KPI rendering, and chart generation are separated into reusable functions.
- **Data-Driven Insights:** All 6 insights in Dashboard 3 are dynamically computed from the dataset, ensuring they are factual and specific to the current data.

---

## Future Enhancements (Not in Scope)

- Real-time campaign event streaming (Kafka/Webhook ingestion)
- A/B test result comparison panels
- Multi-campaign portfolio management views
- Integration with WebEngage / MoEngage / CleverTap APIs for live campaign sync

---

## Author

Built for interview and portfolio demonstration purposes as a Senior Streamlit Developer & CRM Campaign Executive role simulation.

