
import mysql.connector
import pandas as pd
import matplotlib.pyplot as plt
import os

os.makedirs("outputs", exist_ok=True)

conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password=input("Enter MySQL password: "),
    database="vayusense_db"
)

print("\nVAYUSENSE ADVANCED INSIGHTS")

# 1. Year-wise AQI category distribution
query1 = """
SELECT
    YEAR(reading_date) AS year,
    aqi_bucket,
    COUNT(*) AS total_readings
FROM air_quality_readings
WHERE aqi_bucket IS NOT NULL
GROUP BY YEAR(reading_date), aqi_bucket
ORDER BY year;
"""

category = pd.read_sql(query1, conn)
category.to_csv("outputs/yearly_category_distribution.csv", index=False)

pivot = category.pivot(
    index="year",
    columns="aqi_bucket",
    values="total_readings"
).fillna(0)

pivot.plot(kind="bar", stacked=True, figsize=(13, 7))
plt.title("Year-wise AQI Category Distribution")
plt.xlabel("Year")
plt.ylabel("Number of Readings")
plt.tight_layout()
plt.savefig("outputs/yearly_category_distribution.png", dpi=300)
plt.close()

# 2. Data completeness analysis
query2 = """
SELECT
    COUNT(*) AS total_records,
    COUNT(aqi) AS available_aqi,
    COUNT(pm25) AS available_pm25,
    COUNT(pm10) AS available_pm10,
    COUNT(no2) AS available_no2,
    COUNT(co) AS available_co,
    COUNT(so2) AS available_so2,
    COUNT(o3) AS available_o3
FROM air_quality_readings;
"""

completeness = pd.read_sql(query2, conn)
print("\nDATA COMPLETENESS")
print(completeness.to_string(index=False))
completeness.to_csv("outputs/data_completeness.csv", index=False)

# 3. Overall pollution statistics
query3 = """
SELECT
    COUNT(*) AS total_readings,
    ROUND(AVG(aqi), 2) AS average_aqi,
    ROUND(MAX(aqi), 2) AS highest_aqi,
    ROUND(MIN(aqi), 2) AS lowest_aqi,
    COUNT(DISTINCT city_id) AS total_cities,
    MIN(reading_date) AS first_reading,
    MAX(reading_date) AS last_reading
FROM air_quality_readings;
"""

summary = pd.read_sql(query3, conn)
print("\nOVERALL VAYUSENSE SUMMARY")
print(summary.to_string(index=False))
summary.to_csv("outputs/overall_pollution_summary.csv", index=False)

conn.close()

print("\nAdvanced insights completed successfully!")
print("All reports and charts saved in outputs folder.")
