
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
    # 2. AQI CATEGORY DISTRIBUTION
    # ==========================================

    category_query = """
    SELECT
        aqi_bucket,
        COUNT(*) AS total_readings,
        ROUND(
            COUNT(*) * 100.0 /
            (SELECT COUNT(*)
             FROM air_quality_readings
             WHERE aqi_bucket IS NOT NULL),
            2
        ) AS percentage
    FROM air_quality_readings
    WHERE aqi_bucket IS NOT NULL
    GROUP BY aqi_bucket
    ORDER BY total_readings DESC;
    """

    category_df = pd.read_sql_query(
        category_query,
        engine
    )

    print("\nAQI CATEGORY DISTRIBUTION")
    print(category_df.to_string(index=False))

    if category_df.empty:
        print("No category data found.")

    else:

        # ==========================================
        # 3. PIE CHART
        # ==========================================

        plt.figure(figsize=(9, 9))

        plt.pie(
            category_df["total_readings"],
            labels=category_df["aqi_bucket"],
            autopct="%1.1f%%",
            startangle=140,
            shadow=False
        )

        plt.title(
            "AQI Category Distribution - VayuSense",
            fontsize=14
        )

        plt.tight_layout()

        plt.savefig(
            output_dir / "aqi_category_distribution.png",
            dpi=300,
            bbox_inches="tight"
        )

        plt.close()

        print("\nAQI category pie chart saved successfully!")

        # ==========================================
        # 4. BAR CHART
        # ==========================================

        plt.figure(figsize=(10, 6))

        plt.bar(
            category_df["aqi_bucket"],
            category_df["total_readings"]
        )

        for x, y in enumerate(category_df["total_readings"]):
            plt.text(
                x,
                y + 100,
                str(y),
                ha="center"
            )

        plt.title("AQI Category Reading Count - VayuSense")
        plt.xlabel("AQI Category")
        plt.ylabel("Number of Readings")
        plt.xticks(rotation=30)
        plt.grid(axis="y", linestyle="--", alpha=0.5)

        plt.tight_layout()

        plt.savefig(
            output_dir / "aqi_category_bar_chart.png",
            dpi=300,
            bbox_inches="tight"
        )

        plt.close()

        print("\nAQI category bar chart saved successfully!")

except Exception as e:
    print("\nError:", e)

finally:
    engine.dispose()
    print("\nVayuSense category analysis completed!")
