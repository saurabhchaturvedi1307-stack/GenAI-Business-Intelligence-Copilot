
import pandas as pd

# Load original dataset
df = pd.read_excel("Online Retail.xlsx")

print("\n===== CANCELLED INVOICES =====")
cancelled = df[
    df["InvoiceNo"].astype(str).str.startswith("C")
]
print(cancelled[["InvoiceNo", "Description", "Quantity", "UnitPrice"]].head(10))
print("Total rows with C invoices:", len(cancelled))

print("\n===== NEGATIVE QUANTITY EXAMPLES =====")
negative_qty = df[df["Quantity"] < 0]
print(negative_qty[["InvoiceNo", "Description", "Quantity", "UnitPrice"]].head(10))
print("Total negative quantity rows:", len(negative_qty))

print("\n===== ZERO OR NEGATIVE PRICE EXAMPLES =====")
invalid_price = df[df["UnitPrice"] <= 0]
print(invalid_price[["InvoiceNo", "Description", "Quantity", "UnitPrice"]].head(10))
print("Total zero/negative price rows:", len(invalid_price))

print("\n===== INSPECTION COMPLETE =====")
