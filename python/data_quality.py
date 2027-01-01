
import pandas as pd

df = pd.read_csv("data/raw/city_day.csv")

# 1. Missing value percentage
print("\n--- MISSING VALUE PERCENTAGE ---")

missing_percentage = (
    df.isnull().mean() * 100
).round(2)

print(missing_percentage.sort_values(ascending=False))


# 2. Check duplicate city-date combinations
print("\n--- DUPLICATE CITY-DATE RECORDS ---")

duplicate_dates = df.duplicated(
    subset=["City", "Date"]
).sum()

print("Duplicate city-date records:", duplicate_dates)


# 3. Date range
print("\n--- DATE RANGE ---")

df["Date"] = pd.to_datetime(df["Date"])

print("Starting date:", df["Date"].min())
print("Ending date:", df["Date"].max())


# 4. AQI category distribution
print("\n--- AQI CATEGORY DISTRIBUTION ---")

print(df["AQI_Bucket"].value_counts(dropna=False))


# 5. Check unusually high AQI values
print("\n--- HIGHEST AQI RECORDS ---")

print(
    df.nlargest(10, "AQI")[
        ["City", "Date", "AQI", "AQI_Bucket"]
    ]
)


# 6. City-wise record count
print("\n--- CITY-WISE RECORD COUNT ---")

print(
    df.groupby("City").size().sort_values(ascending=False)
)


# 7. Check negative pollutant values
print("\n--- NEGATIVE POLLUTANT VALUES ---")

pollutant_columns = [
    "PM2.5", "PM10", "NO", "NO2", "NOx",
    "NH3", "CO", "SO2", "O3",
    "Benzene", "Toluene", "Xylene"
]

for column in pollutant_columns:
    print(column, ":", (df[column] < 0).sum())