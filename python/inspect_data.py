
import pandas as pd

# Load the dataset
df = pd.read_csv("data/raw/city_day.csv")

# 1. Dataset dimensions
print("\n--- DATASET SHAPE ---")
print(df.shape)

# 2. First five records
print("\n--- FIRST FIVE RECORDS ---")
print(df.head())

# 3. Column names
print("\n--- COLUMN NAMES ---")
print(df.columns.tolist())

# 4. Data types and information
print("\n--- DATA INFORMATION ---")
df.info()

# 5. Missing values
print("\n--- MISSING VALUES ---")
print(df.isnull().sum())

# 6. Duplicate records
print("\n--- DUPLICATE RECORDS ---")
print(df.duplicated().sum())

# 7. Statistical summary
print("\n--- STATISTICAL SUMMARY ---")
print(df.describe())

# 8. Unique cities
print("\n--- UNIQUE CITIES ---")
print(df["City"].nunique())
print(df["City"].unique())
