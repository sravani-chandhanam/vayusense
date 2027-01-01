
import pandas as pd
from pathlib import Path

# ----------------------------------
# 1. Load original dataset
# ----------------------------------

input_file = Path("data/raw/city_day.csv")

df = pd.read_csv(input_file)

print("Original dataset shape:", df.shape)


# ----------------------------------
# 2. Standardize column names
# ----------------------------------

df.columns = df.columns.str.strip()


# ----------------------------------
# 3. Clean city names
# ----------------------------------

df["City"] = df["City"].astype("string").str.strip()


# ----------------------------------
# 4. Convert dates
# ----------------------------------

df["Date"] = pd.to_datetime(
    df["Date"],
    errors="coerce"
)

invalid_dates = df["Date"].isna().sum()

print("\nInvalid dates:", invalid_dates)


# ----------------------------------
# 5. Convert pollutant columns
# ----------------------------------

numeric_columns = [
    "PM2.5", "PM10", "NO", "NO2", "NOx",
    "NH3", "CO", "SO2", "O3",
    "Benzene", "Toluene", "Xylene", "AQI"
]

for column in numeric_columns:
    df[column] = pd.to_numeric(
        df[column],
        errors="coerce"
    )


# ----------------------------------
# 6. Standardize AQI category
# ----------------------------------

df["AQI_Bucket"] = (
    df["AQI_Bucket"]
    .astype("string")
    .str.strip()
)


# ----------------------------------
# 7. Check duplicate city-date records
# ----------------------------------

duplicate_count = df.duplicated(
    subset=["City", "Date"]
).sum()

print("\nDuplicate city-date records:", duplicate_count)


# ----------------------------------
# 8. Flag AQI anomalies
# ----------------------------------

aqi_anomalies = df[
    (df["AQI"] < 0) |
    (df["AQI"] > 500)
].copy()

print("\nAQI anomalies:", len(aqi_anomalies))


# ----------------------------------
# 9. Save anomaly report
# ----------------------------------

Path("outputs").mkdir(exist_ok=True)

aqi_anomalies.to_csv(
    "outputs/aqi_anomalies.csv",
    index=False
)


# ----------------------------------
# 10. Save cleaned dataset
# ----------------------------------

Path("data/processed").mkdir(
    parents=True,
    exist_ok=True
)

df.to_csv(
    "data/processed/air_quality_cleaned.csv",
    index=False
)


# ----------------------------------
# 11. Final report
# ----------------------------------

print("\n--- CLEANING SUMMARY ---")

print("Final shape:", df.shape)

print("Missing values:")
print(df.isnull().sum())

print("\nCleaned dataset saved successfully!")

print("Anomaly report saved successfully!")
