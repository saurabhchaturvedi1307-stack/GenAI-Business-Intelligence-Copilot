
import pandas as pd

# Load the Excel dataset
file_path = "Online Retail.xlsx"
df = pd.read_excel(file_path)

# Display basic information
print("\n--- DATASET LOADED SUCCESSFULLY ---")
print("Dataset shape (rows, columns):", df.shape)

print("\n--- COLUMN NAMES ---")
print(df.columns.tolist())

print("\n--- FIRST 5 ROWS ---")
print(df.head())

print("\n--- MISSING VALUES ---")
print(df.isnull().sum())