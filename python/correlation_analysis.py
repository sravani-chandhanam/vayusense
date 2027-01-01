
import mysql.connector
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

# MySQL connection
conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password=input("Enter MySQL password: "),
    database="vayusense_db"
)

print("\nPOLLUTANT CORRELATION ANALYSIS")

# Fetch pollutant data and AQI
query = """
SELECT
    pm25, pm10, no_value, no2, nox, nh3,
    co, so2, o3, benzene, toluene, xylene, aqi
FROM air_quality_readings;
"""

df = pd.read_sql(query, conn)

conn.close()

# Calculate correlation
correlation = df.corr(method="pearson")

print("\nCORRELATION WITH AQI:")
print(correlation["aqi"].sort_values(ascending=False).round(3))

# Save correlation matrix
correlation.to_csv("outputs/correlation_matrix.csv")

# Create heatmap
plt.figure(figsize=(13, 9))

plt.imshow(
    correlation,
    cmap="coolwarm",
    vmin=-1,
    vmax=1,
    aspect="auto"
)

plt.colorbar(label="Correlation Coefficient")

plt.xticks(
    range(len(correlation.columns)),
    correlation.columns,
    rotation=45,
    ha="right"
)

plt.yticks(
    range(len(correlation.columns)),
    correlation.columns
)

# Display correlation values
for i in range(len(correlation)):
    for j in range(len(correlation)):
        value = correlation.iloc[i, j]
        if pd.notna(value):
            plt.text(j, i, f"{value:.2f}",
                     ha="center", va="center", fontsize=7)

plt.title("Pollutant Correlation Heatmap")
plt.tight_layout()

plt.savefig(
    "outputs/pollutant_correlation_heatmap.png",
    dpi=300
)

print("\nCorrelation matrix CSV saved successfully!")
print("Correlation heatmap saved successfully!")
print("\nCorrelation analysis completed!")
