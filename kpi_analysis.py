
import pandas as pd

# Load analysis-ready sales data
df = pd.read_csv("sales_analysis.csv", parse_dates=["InvoiceDate"])

# Calculate sales KPIs
total_revenue = df["Revenue"].sum()
total_orders = df["InvoiceNo"].nunique()
total_customers = df["CustomerID"].nunique()
total_products = df["StockCode"].nunique()

# Average Order Value = Revenue / unique invoices
average_order_value = total_revenue / total_orders if total_orders else 0

# Monthly sales trend
df["Month"] = df["InvoiceDate"].dt.to_period("M").astype(str)
monthly_sales = df.groupby("Month")["Revenue"].sum().sort_index()

print("\n===== BUSINESS KPI ANALYSIS =====")
print(f"Total Revenue: {total_revenue:,.2f}")
print(f"Total Orders: {total_orders:,}")
print(f"Unique Customers (with CustomerID): {total_customers:,}")
print(f"Unique Products: {total_products:,}")
print(f"Average Order Value: {average_order_value:,.2f}")

print("\n===== MONTHLY SALES =====")
print(monthly_sales.to_string())

print("\n===== TOP 10 COUNTRIES BY REVENUE =====")
top_countries = (
    df.groupby("Country")["Revenue"]
    .sum()
    .sort_values(ascending=False)
    .head(10)
)
print(top_countries.to_string())

print("\n===== TOP 10 PRODUCTS BY REVENUE =====")
top_products = (
    df.groupby("Description")["Revenue"]
    .sum()
    .sort_values(ascending=False)
    .head(10)
)
print(top_products.to_string())
