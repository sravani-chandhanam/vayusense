
import mysql.connector
import pandas as pd
import matplotlib.pyplot as plt

# MySQL connection
conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password=input("Enter MySQL password: "),
    database="vayusense_db"
)

print("\nSEASONAL AQI ANALYSIS")

query = """
SELECT
    CASE
        WHEN MONTH(reading_date) IN (12, 1, 2)
            THEN 'Winter'
        WHEN MONTH(reading_date) IN (3, 4, 5)
            THEN 'Pre-Monsoon'
        WHEN MONTH(reading_date) IN (6, 7, 8, 9)
            THEN 'Monsoon'
        ELSE 'Post-Monsoon'
    END AS season,

    COUNT(*) AS total_readings,
    ROUND(AVG(aqi), 2) AS average_aqi,
    ROUND(MAX(aqi), 2) AS maximum_aqi,
    ROUND(MIN(aqi), 2) AS minimum_aqi

FROM air_quality_readings

WHERE aqi IS NOT NULL

GROUP BY season

ORDER BY FIELD(
    season,
    'Winter',
    'Pre-Monsoon',
    'Monsoon',
    'Post-Monsoon'
);
"""

df = pd.read_sql(query, conn)
conn.close()

print("\nSEASON-WISE AQI RESULTS")
print(df.to_string(index=False))

# Save CSV
df.to_csv(
    "outputs/seasonal_aqi_analysis.csv",
    index=False
)

# Generate chart
plt.figure(figsize=(10, 6))

plt.bar(
    df["season"],
    df["average_aqi"]
)

plt.title("Seasonal Air Quality Index Comparison")
plt.xlabel("Seasons")
plt.ylabel("Average AQI")
plt.xticks(rotation=20)
plt.tight_layout()

plt.savefig(
    "outputs/seasonal_aqi_comparison.png",
    dpi=300
)

plt.close()

print("\nSeasonal AQI CSV saved successfully!")
print("Seasonal AQI chart saved successfully!")
print("\nSeasonal analysis completed!")
