
import pandas as pd
import mysql.connector
import numpy as np
from getpass import getpass

# 1. CSV file path
CSV_PATH = r"C:\Users\Userabcd\Desktop\vayusense\data\processed\air_quality_cleaned.csv"

# 2. Read CSV
df = pd.read_csv(CSV_PATH)

print("CSV loaded:", len(df), "records")

# 3. MySQL connection
DB_USER = "root"
DB_PASSWORD = getpass("Enter MySQL password: ")
DB_HOST = "localhost"
DB_NAME = "vayusense_db"

connection = mysql.connector.connect(
    host=DB_HOST,
    user=DB_USER,
    password=DB_PASSWORD,
    database=DB_NAME
)

cursor = connection.cursor()

# 4. Insert unique cities
cities = df["City"].dropna().unique()

for city in cities:
    cursor.execute(
        "INSERT IGNORE INTO cities (city_name) VALUES (%s)",
        (city,)
    )

connection.commit()

print("Cities inserted:", len(cities))

# 5. Get city ID mapping
cursor.execute("SELECT city_id, city_name FROM cities")

city_mapping = {
    city_name: city_id
    for city_id, city_name in cursor.fetchall()
}

# 6. Prepare reading records
df["city_id"] = df["City"].map(city_mapping)
df["Date"] = pd.to_datetime(df["Date"], errors="coerce")

columns = {
    "PM2.5": "pm25",
    "PM10": "pm10",
    "NO": "no_value",
    "NO2": "no2",
    "NOx": "nox",
    "NH3": "nh3",
    "CO": "co",
    "SO2": "so2",
    "O3": "o3",
    "Benzene": "benzene",
    "Toluene": "toluene",
    "Xylene": "xylene",
    "AQI": "aqi",
    "AQI_Bucket": "aqi_bucket"
}

df = df.rename(columns=columns)

df = df.rename(columns={"Date": "reading_date"})

# 7. Handle missing values
df = df.replace({np.nan: None})

# 8. Insert readings in batches
insert_query = """
INSERT INTO air_quality_readings (
    city_id, reading_date, pm25, pm10, no_value,
    no2, nox, nh3, co, so2, o3,
    benzene, toluene, xylene, aqi, aqi_bucket
)
VALUES (
    %s, %s, %s, %s, %s, %s, %s, %s,
    %s, %s, %s, %s, %s, %s, %s, %s
)
"""

records = []

for _, row in df.iterrows():

    if pd.isna(row["reading_date"]) or pd.isna(row["city_id"]):
        continue

    records.append((
        int(row["city_id"]),
        row["reading_date"].date(),
        row["pm25"],
        row["pm10"],
        row["no_value"],
        row["no2"],
        row["nox"],
        row["nh3"],
        row["co"],
        row["so2"],
        row["o3"],
        row["benzene"],
        row["toluene"],
        row["xylene"],
        row["aqi"],
        row["aqi_bucket"]
    ))

    if len(records) == 1000:
        cursor.executemany(insert_query, records)
        connection.commit()
        records = []

# Insert remaining records
if records:
    cursor.executemany(insert_query, records)
    connection.commit()

print("Air quality data inserted successfully!")

# 9. Verify insertion
cursor.execute("SELECT COUNT(*) FROM cities")
print("Total cities:", cursor.fetchone()[0])

cursor.execute("SELECT COUNT(*) FROM air_quality_readings")
print("Total readings:", cursor.fetchone()[0])

cursor.close()
connection.close()

print("Database import completed!")
