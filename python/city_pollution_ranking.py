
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

print("\nCITY POLLUTION RANKING ANALYSIS")

# Join cities and air quality tables
query = """
SELECT
    c.city_name,
    COUNT(a.reading_id) AS total_readings,
    ROUND(AVG(a.aqi), 2) AS average_aqi,
    ROUND(MAX(a.aqi), 2) AS maximum_aqi,
    ROUND(MIN(a.aqi), 2) AS minimum_aqi
FROM cities c
JOIN air_quality_readings a
    ON c.city_id = a.city_id
WHERE a.aqi IS NOT NULL
GROUP BY c.city_id, c.city_name
ORDER BY average_aqi DESC;
"""

df = pd.read_sql(query, conn)
conn.close()

# Display complete ranking
print("\nCITY-WISE POLLUTION RANKING")
print(df.to_string(index=False))

# Save ranking
df.to_csv(
    "outputs/city_pollution_ranking.csv",
    index=False
)

# Top 10 polluted cities
top10 = df.head(10)

plt.figure(figsize=(12, 6))
plt.bar(top10["city_name"], top10["average_aqi"])

plt.title("Top 10 Most Polluted Cities")
plt.xlabel("Cities")
plt.ylabel("Average AQI")
plt.xticks(rotation=45, ha="right")
plt.tight_layout()

plt.savefig(
    "outputs/most_polluted_cities.png",
    dpi=300
)
plt.close()

# Bottom 10 polluted cities
bottom10 = df.tail(10).sort_values("average_aqi")

plt.figure(figsize=(12, 6))
plt.bar(bottom10["city_name"], bottom10["average_aqi"])

plt.title("Top 10 Least Polluted Cities")
plt.xlabel("Cities")
plt.ylabel("Average AQI")
plt.xticks(rotation=45, ha="right")
plt.tight_layout()

plt.savefig(
    "outputs/least_polluted_cities.png",
    dpi=300
)
plt.close()

print("\nCity ranking CSV saved successfully!")
print("Most polluted cities chart saved successfully!")
print("Least polluted cities chart saved successfully!")

print("\nCity pollution ranking completed!")
