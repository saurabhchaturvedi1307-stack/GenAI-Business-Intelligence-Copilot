
import pandas as pd

# Load the sales analysis dataset
df = pd.read_csv("sales_analysis.csv", parse_dates=["InvoiceDate"])

# Revenue across all included sales rows
row_revenue = df["Revenue"].sum()

# Aggregate each invoice first
invoice_summary = (
    df.groupby("InvoiceNo")
    .agg(
        InvoiceRevenue=("Revenue", "sum"),
        InvoiceDate=("InvoiceDate", "min")
    )
    .reset_index()
)

# Customer and product counts
unique_customers = df["CustomerID"].nunique()
unique_products = df["StockCode"].nunique()
unique_invoices = df["InvoiceNo"].nunique()

# Invoice-level average order value
invoice_aov = (
    invoice_summary["InvoiceRevenue"].mean()
    if len(invoice_summary) > 0 else 0
)

# Monthly revenue totals
invoice_summary["Month"] = (
    invoice_summary["InvoiceDate"].dt.to_period("M").astype(str)
)

monthly_revenue = (
    invoice_summary.groupby("Month")["InvoiceRevenue"]
    .sum()
    .sort_index()
)

print("\n===== KPI VALIDATION =====")
print(f"Sales-row revenue: £{row_revenue:,.2f}")
print(f"Unique invoices: {unique_invoices:,}")
print(f"Unique customers with IDs: {unique_customers:,}")
print(f"Unique products: {unique_products:,}")
print(f"Average revenue per invoice: £{invoice_aov:,.2f}")

print("\n===== MONTHLY REVENUE =====")
print(monthly_revenue.to_string())

print("\n===== VALIDATION CHECK =====")
print("Invoice count matches unique invoice count:",
      len(invoice_summary) == unique_invoices)
print("Revenue matches invoice totals:",
      abs(row_revenue - invoice_summary["InvoiceRevenue"].sum()) < 0.01)
