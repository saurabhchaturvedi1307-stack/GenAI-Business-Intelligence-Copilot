# GenAI-Powered Business Intelligence Copilot

An interactive business intelligence dashboard that combines data analytics, visualization, and Generative AI to turn retail transaction data into meaningful business insights.

## Project Overview

This project analyzes the UCI Online Retail dataset to understand sales performance, customer behavior, product trends, and geographical revenue distribution.

It also integrates Google's Gemini AI to answer business questions, generate actionable recommendations, control dashboard charts through natural language, and identify unusual revenue patterns.

## Key Features

- **Interactive KPI Dashboard:** Monitor revenue, invoices, customers, products, and average order value.
- **Sales Analysis:** Explore monthly sales and order trends.
- **Geographical Analysis:** Analyze revenue across different countries.
- **Product Analysis:** Identify top-performing products.
- **Customer Analytics:** Understand customer segments and purchasing behavior.
- **AI Business Assistant:** Ask business questions using natural language.
- **AI Recommendations:** Generate evidence-based business recommendations.
- **AI Chart Controller:** Modify chart views using natural language commands.
- **Revenue Anomaly Detection:** Identify unusual changes in monthly revenue.

## Tech Stack

| Category | Technologies |
|---|---|
| Programming | Python |
| Data Analysis | Pandas, NumPy |
| Visualization | Plotly |
| Dashboard | Streamlit |
| Generative AI | Google Gemini API |
| Environment | Python-dotenv |
| Dataset | UCI Online Retail |

## Dataset

**Source:** UCI Machine Learning Repository – Online Retail Dataset

The dataset contains transactional records from a UK-based online retail business.

It includes information such as invoice numbers, product descriptions, quantities, invoice dates, unit prices, customer IDs, and countries.

## Key Business Metrics

The following metrics were calculated during data validation:

| Metric | Value |
|---|---:|
| Total Revenue | £10,642,110.80 |
| Unique Invoices | 19,962 |
| Unique Customers | 4,338 |
| Unique Products | 3,922 |
| Average Revenue per Invoice | £533.12 |

*Revenue represents gross positive sales and does not deduct returns or cancellations.*

## Project Structure

```text
GenAI_Business_Copilot/
│
├── app.py
├── app_final_backup.py
├── requirements.txt
├── README.md
├── .gitignore
├── .env
│
├── check_data.py
├── clean_data.py
├── data_quality.py
├── inspect_transactions.py
├── kpi_analysis.py
├── validate_kpis.py
├── test_gemini.py
│
├── Online Retail.xlsx
├── sales_analysis.csv
└── transactions_cleaned.csv
```

*The `.env` file contains the Gemini API key and must never be uploaded to a public repository.*

## Installation and Setup

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd GenAI_Business_Copilot
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

### 3. Activate the environment

**Windows:**

```powershell
.\.venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure Gemini API

Create a `.env` file in the project directory:

```env
GEMINI_API_KEY=your_gemini_api_key
```

### 6. Run the dashboard

```bash
python -m streamlit run app.py
```

## AI Capabilities

The Gemini-powered assistant supports:

- Natural language business questions.
- Data-driven business recommendations.
- Natural language chart control.
- Revenue anomaly explanations.
- Insights based on the currently filtered dashboard data.

## Future Improvements

- Advanced customer lifetime value analysis.
- Sales forecasting.
- More interactive AI-driven visualizations.
- Deployment to a cloud platform.

## Author

**Saurabh Chaturvedi**

Data Analytics | Python | SQL | Power BI | Generative AI