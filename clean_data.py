
import pandas as pd

print("Loading original dataset...")

# 1. Load original data
df = pd.read_excel("Online Retail.xlsx")

print("Original rows:", len(df))

# 2. Remove exact duplicate rows
df = df.drop_duplicates().copy()

# 3. Clean text columns
df["InvoiceNo"] = df["InvoiceNo"].astype(str).str.strip()
df["StockCode"] = df["StockCode"].astype(str).str.strip()
df["Country"] = df["Country"].astype(str).str.strip()
df["Description"] = df["Description"].astype("string").str.strip()

# 4. Create transaction flags BEFORE filtering
df["IsCancellation"] = df["InvoiceNo"].str.startswith("C")
df["IsReturnOrReversal"] = df["Quantity"] < 0
df["IsInvalidPrice"] = df["UnitPrice"] <= 0

# 5. Calculate transaction value
df["Revenue"] = df["Quantity"] * df["UnitPrice"]

# 6. Create a separate analysis-ready dataset
# Keep positive-price sales rows with positive quantities.
# Retain original cancellation/return information in the source file.
sales_df = df[
    (df["Quantity"] > 0) &
    (df["UnitPrice"] > 0) &
    (~df["IsCancellation"])
].copy()

# 7. Add a month column for dashboard trends
sales_df["InvoiceDate"] = pd.to_datetime(sales_df["InvoiceDate"])
sales_df["Month"] = sales_df["InvoiceDate"].dt.to_period("M").astype(str)

# 8. Save both datasets
df.to_csv("transactions_cleaned.csv", index=False)
sales_df.to_csv("sales_analysis.csv", index=False)

print("\n===== CLEANING COMPLETE =====")
print("Rows after duplicate removal:", len(df))
print("Analysis-ready sales rows:", len(sales_df))
print("Rows with missing CustomerID in sales data:",
      sales_df["CustomerID"].isna().sum())
print("Rows with missing Description in sales data:",
      sales_df["Description"].isna().sum())
print("Sales date range:",
      sales_df["InvoiceDate"].min(), "to", sales_df["InvoiceDate"].max())

print("\nFiles created:")
print("1. transactions_cleaned.csv")
print("2. sales_analysis.csv")
