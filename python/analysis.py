
import pandas as pd
import matplotlib.pyplot as plt
from sqlalchemy import create_engine, URL
from getpass import getpass
from pathlib import Path

# ==========================================
# 1. DATABASE CONFIGURATION
# ==========================================

DB_USER = "root"
DB_PASSWORD = getpass("Enter MySQL password: ")
DB_HOST = "localhost"
DB_NAME = "vayusense_db"

connection_url = URL.create(
    drivername="mysql+mysqlconnector",
    username=DB_USER,
    password=DB_PASSWORD,
    host=DB_HOST,
    database=DB_NAME
)

engine = create_engine(connection_url)

output_dir = Path("outputs")
output_dir.mkdir(exist_ok=True)

try:

    # ==========================================
    # 2. YEAR-WISE AVERAGE AQI
    # ==========================================

    yearly_query = """
    SELECT
        YEAR(reading_date) AS year,
        ROUND(AVG(aqi), 2) AS average_aqi
    FROM air_quality_readings
    WHERE aqi IS NOT NULL
    GROUP BY YEAR(reading_date)
    ORDER BY year;
    """

    yearly_df = pd.read_sql_query(yearly_query, engine)

    print("\nYEAR-WISE AVERAGE AQI")
    print(yearly_df)

    if yearly_df.empty:
        print("No yearly data found.")
    else:
        plt.figure(figsize=(10, 6))

        plt.plot(
            yearly_df["year"],
            yearly_df["average_aqi"],
            marker="o",
            linewidth=2,
            markersize=7
        )

        for x, y in zip(yearly_df["year"], yearly_df["average_aqi"]):
            plt.annotate(
                f"{y:.2f}",
                (x, y),
                textcoords="offset points",
                xytext=(0, 10),
                ha="center"
            )

        plt.title("Year-wise Average AQI (2015-2020)")
        plt.xlabel("Year")
        plt.ylabel("Average AQI")
        plt.xticks(yearly_df["year"])
        plt.grid(True, linestyle="--", alpha=0.5)
        plt.tight_layout()

        plt.savefig(
            output_dir / "yearly_aqi_trend.png",
            dpi=300
        )

        plt.close()
        print("\nYearly AQI graph saved successfully!")

    # ==========================================
    # 3. MONTHLY AVERAGE AQI
    # ==========================================

    monthly_query = """
    SELECT
        MONTH(reading_date) AS month_number,
        MONTHNAME(reading_date) AS month_name,
        ROUND(AVG(aqi), 2) AS average_aqi
    FROM air_quality_readings
    WHERE aqi IS NOT NULL
    GROUP BY MONTH(reading_date), MONTHNAME(reading_date)
    ORDER BY month_number;
    """

    monthly_df = pd.read_sql_query(monthly_query, engine)

    print("\nMONTHLY AVERAGE AQI")
    print(monthly_df)

    if monthly_df.empty:
        print("No monthly data found.")
    else:
        plt.figure(figsize=(12, 6))

        plt.bar(
            monthly_df["month_name"],
            monthly_df["average_aqi"]
        )

        for x, y in enumerate(monthly_df["average_aqi"]):
            plt.text(
                x,
                y + 3,
                f"{y:.2f}",
                ha="center"
            )

        plt.title("Monthly Average AQI - VayuSense")
        plt.xlabel("Month")
        plt.ylabel("Average AQI")
        plt.xticks(rotation=45)
        plt.grid(axis="y", linestyle="--", alpha=0.5)
        plt.tight_layout()

        plt.savefig(
            output_dir / "monthly_aqi_trend.png",
            dpi=300
        )

        plt.close()
        print("\nMonthly AQI graph saved successfully!")

    print("\nBoth graph generation processes completed!")

except Exception as e:
    print("\nError:", e)

finally:
    engine.dispose()
    print("\nVayuSense analysis completed!")
