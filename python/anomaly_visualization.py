
import pandas as pd
import matplotlib.pyplot as plt
import os

os.makedirs("outputs", exist_ok=True)

df = pd.read_csv("outputs/aqi_anomalies.csv")

print("\nAQI ANOMALY ANALYSIS")
print(df.head())
print("\nTotal anomaly records:", len(df))

print("\nAvailable columns:")
print(df.columns.tolist())

df.to_csv("outputs/final_anomaly_report.csv", index=False)

# Visualize anomaly records
plt.figure(figsize=(12, 6))

plt.plot(range(len(df)), df.iloc[:, -1], marker="o", markersize=2)

plt.title("AQI Anomaly Visualization")
plt.xlabel("Anomaly Record Index")
plt.ylabel(df.columns[-1])

plt.tight_layout()
plt.savefig("outputs/aqi_anomaly_visualization.png", dpi=300)
plt.close()

print("\nAnomaly report and chart saved successfully!")
