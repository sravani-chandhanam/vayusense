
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
    # 2. CITY-WISE AVERAGE AQI
    # ==========================================

    city_query = """
    SELECT
        c.city_name,
        ROUND(AVG(a.aqi), 2) AS average_aqi
    FROM cities c
    JOIN air_quality_readings a
        ON c.city_id = a.city_id
    WHERE a.aqi IS NOT NULL
    GROUP BY c.city_id, c.city_name
    ORDER BY average_aqi DESC;
    """

    city_df = pd.read_sql_query(city_query, engine)

    print("\nCITY-WISE AVERAGE AQI")
    print(city_df.to_string(index=False))

    # ==========================================
    # 3. HIGHEST AND LOWEST AQI CITIES
    # ==========================================

    if city_df.empty:
        print("No city data found.")

    else:

        highest_city = city_df.loc[
            city_df["average_aqi"].idxmax()
        ]

        lowest_city = city_df.loc[
            city_df["average_aqi"].idxmin()
        ]

        print("\nHIGHEST AQI CITY")
        print(highest_city.to_string())

        print("\nLOWEST AQI CITY")
        print(lowest_city.to_string())

        # ==========================================
        # 4. CITY-WISE AQI BAR CHART
        # ==========================================

        plt.figure(figsize=(12, 10))

        plt.barh(
            city_df["city_name"],
            city_df["average_aqi"]
        )

        for index, value in enumerate(city_df["average_aqi"]):
            plt.text(
                value + 3,
                index,
                f"{value:.2f}",
                va="center",
                fontsize=8
            )

        plt.title("City-wise Average AQI - VayuSense")
        plt.xlabel("Average AQI")
        plt.ylabel("Cities")

        plt.gca().invert_yaxis()

        plt.grid(
            axis="x",
            linestyle="--",
            alpha=0.5
        )

        plt.tight_layout()

        plt.savefig(
            output_dir / "city_wise_aqi.png",
            dpi=300,
            bbox_inches="tight"
        )

        plt.close()

        print("\nCity-wise AQI graph saved successfully!")

except Exception as e:
    print("\nError:", e)

finally:
    engine.dispose()
    print("\nVayuSense city analysis completed!")
