
import streamlit as st
import pandas as pd
import plotly.express as px
import os
import mysql.connector

st.set_page_config(
    page_title="VayuSense",
    page_icon="🌍",
    layout="wide"
)

st.title("🌍 VayuSense")
st.subheader("Air Quality Monitoring & Analytics Dashboard")


@st.cache_data(ttl=300)
def load_data():

    if os.getenv("VAYUSENSE_MODE") == "cloud":

        df = pd.read_csv("data/processed/air_quality_cleaned.csv")

        df = df.rename(columns={
            "City": "city_name",
            "Date": "reading_date",
            "AQI": "aqi",
            "AQI_Bucket": "aqi_bucket",
            "PM2.5": "pm25",
            "PM10": "pm10",
            "NO2": "no2",
            "SO2": "so2",
            "CO": "co",
            "O3": "o3"
        })

    else:

        conn = mysql.connector.connect(
            host="localhost",
            user="root",
            password=st.secrets["mysql"]["password"],
            database="vayusense_db"
        )

        query = """
        SELECT
            c.city_name,
            a.reading_date,
            a.aqi,
            a.aqi_bucket,
            a.pm25,
            a.pm10,
            a.no2,
            a.so2,
            a.co,
            a.o3
        FROM air_quality_readings a
        JOIN cities c ON a.city_id = c.city_id
        WHERE a.aqi IS NOT NULL
        """

        df = pd.read_sql(query, conn)
        conn.close()

    return df


try:
    df = load_data()

    df["reading_date"] = pd.to_datetime(df["reading_date"], errors="coerce")
    df["aqi"] = pd.to_numeric(df["aqi"], errors="coerce")

    df = df.dropna(subset=["reading_date", "aqi"])

    st.sidebar.header("Dashboard Filters")

    cities = ["All"] + sorted(df["city_name"].dropna().unique().tolist())
    selected_city = st.sidebar.selectbox("Select City", cities)

    years = sorted(df["reading_date"].dt.year.unique().tolist())
    selected_year = st.sidebar.selectbox("Select Year", ["All"] + years)

    if selected_city != "All":
        df = df[df["city_name"] == selected_city]

    if selected_year != "All":
        df = df[df["reading_date"].dt.year == selected_year]

    st.success("Air quality data loaded successfully!")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Readings", f"{len(df):,}")
    col2.metric("Average AQI", f"{df['aqi'].mean():.2f}")
    col3.metric("Highest AQI", f"{df['aqi'].max():.2f}")
    col4.metric("Cities", df["city_name"].nunique())

    st.divider()

    st.subheader("AQI Trend")

    trend = df.groupby("reading_date", as_index=False)["aqi"].mean()

    fig = px.line(
        trend,
        x="reading_date",
        y="aqi",
        title="Daily Average AQI Trend"
    )

    st.plotly_chart(fig, use_container_width=True)

    st.subheader("AQI Category Distribution")

    category = df["aqi_bucket"].value_counts().reset_index()
    category.columns = ["Category", "Count"]

    fig = px.pie(
        category,
        names="Category",
        values="Count",
        title="AQI Category Distribution"
    )

    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Pollutant Analysis")

    pollutants = ["pm25", "pm10", "no2", "so2", "co", "o3"]

    pollutant_data = df[pollutants].apply(
        pd.to_numeric, errors="coerce"
    ).mean().reset_index()

    pollutant_data.columns = ["Pollutant", "Average Concentration"]

    fig = px.bar(
        pollutant_data,
        x="Pollutant",
        y="Average Concentration",
        title="Average Pollutant Concentrations"
    )

    st.plotly_chart(fig, use_container_width=True)

    st.subheader("City-wise Average AQI")

    city_data = df.groupby("city_name", as_index=False)["aqi"].mean()
    city_data = city_data.sort_values("aqi", ascending=False)

    fig = px.bar(
        city_data,
        x="city_name",
        y="aqi",
        title="Average AQI by City"
    )

    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Raw Data")

    st.dataframe(df, use_container_width=True)

    st.download_button(
        "Download Filtered Data CSV",
        df.to_csv(index=False),
        "vayusense_filtered_data.csv",
        "text/csv"
    )

except Exception as e:
    st.error(f"Dashboard error: {e}")
