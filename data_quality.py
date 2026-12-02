
import pandas as pd

# Load the dataset
df = pd.read_excel("Online Retail.xlsx")

print("\n===== DATASET OVERVIEW =====")
print("Total rows:", len(df))
print("Total columns:", len(df.columns))

print("\n===== DATA TYPES =====")
print(df.dtypes)

print("\n===== MISSING VALUES =====")
print(df.isnull().sum())

print("\n===== DUPLICATE ROWS =====")
print("Duplicate rows:", df.duplicated().sum())

print("\n===== QUANTITY CHECK =====")
print("Zero or negative quantities:", (df["Quantity"] <= 0).sum())
print("Positive quantities:", (df["Quantity"] > 0).sum())

print("\n===== PRICE CHECK =====")
print("Zero or negative prices:", (df["UnitPrice"] <= 0).sum())
print("Positive prices:", (df["UnitPrice"] > 0).sum())

print("\n===== INVOICE CHECK =====")
print("Invoices starting with C:",
      df["InvoiceNo"].astype(str).str.startswith("C").sum())

print("\n===== DATE RANGE =====")
print("First date:", df["InvoiceDate"].min())
print("Last date:", df["InvoiceDate"].max())

print("\n===== ANALYSIS COMPLETE =====")
