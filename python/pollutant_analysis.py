
import mysql.connector
import pandas as pd
import matplotlib.pyplot as plt

# Connect to MySQL
conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password=input("Enter MySQL password: "),
    database="vayusense_db"
)

print("\nPOLLUTANT-WISE ANALYSIS")

query = """
SELECT
    AVG(pm25) AS pm25,
    AVG(pm10) AS pm10,
    AVG(no_value) AS no_value,
    AVG(no2) AS no2,
    AVG(nox) AS nox,
    AVG(nh3) AS nh3,
    AVG(co) AS co,
    AVG(so2) AS so2,
    AVG(o3) AS o3,
    AVG(benzene) AS benzene,
    AVG(toluene) AS toluene,
    AVG(xylene) AS xylene
FROM air_quality_readings;
"""

df = pd.read_sql(query, conn)

# Convert results into a readable format
result = df.iloc[0].dropna()

print("\nAverage Pollutant Concentrations:")
print(result.round(2))

# Save analysis as CSV
result.to_csv("outputs/pollutant_analysis.csv",
              header=["Average Concentration"])

# Generate bar chart
plt.figure(figsize=(12, 6))

result.plot(kind="bar")

plt.title("Average Pollutant Concentrations")
plt.xlabel("Pollutants")
plt.ylabel("Average Concentration")
plt.xticks(rotation=45)
plt.tight_layout()

plt.savefig("outputs/pollutant_comparison.png", dpi=300)

print("\nPollutant analysis CSV saved successfully!")
print("Pollutant comparison chart saved successfully!")

conn.close()
