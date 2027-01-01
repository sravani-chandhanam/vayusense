
import streamlit as st
import pandas as pd
import plotly.express as px
import os
import mysql.connector

st.set_page_config(
    page_title="VayuSense | Air Quality Analytics",
    page_icon="🌍",
    layout="wide"
)

st.markdown(
    """
    <style>
    :root {
        --navy: #0b1220;
        --sidebar: #0a1424;
        --panel: #111d2e;
        --panel-border: rgba(148, 163, 184, 0.15);
        --text: #e5edf7;
        --muted: #94a3b8;
        --teal: #2dd4bf;
    }

    [data-testid="stAppViewContainer"] {
        background:
            radial-gradient(ellipse at 82% 0%, rgba(14, 116, 144, 0.14), transparent 36%),
            var(--navy);
        color: var(--text);
    }
    [data-testid="stHeader"] { background: transparent; }
    section[data-testid="stSidebar"] {
        background: var(--sidebar);
        border-right: 1px solid var(--panel-border);
    }
    section[data-testid="stSidebar"] h2 { color: var(--text) !important; }
    .block-container {
        max-width: 1480px;
        padding: 2rem 2rem 3rem;
    }
    [data-testid="stMetric"] {
        background: linear-gradient(145deg, rgba(20, 35, 54, 0.96), rgba(15, 28, 45, 0.96));
        border: 1px solid var(--panel-border);
        border-radius: 16px;
        padding: 16px 12px;
        min-height: 116px;
    }
    [data-testid="stMetricLabel"] { color: var(--muted); }
    [data-testid="stMetricValue"] { color: var(--text); }
    [data-testid="stMetricLabel"] p {
        font-size: 0.78rem;
        white-space: normal;
    }
    [data-testid="stMetricValue"] p {
        font-size: clamp(1rem, 1.65vw, 1.5rem) !important;
        line-height: 1.25;
        white-space: nowrap;
    }
    [data-testid="stVerticalBlockBorderWrapper"] {
        background: rgba(17, 29, 46, 0.76);
        border-color: var(--panel-border);
        border-radius: 18px;
    }
    [data-baseweb="select"] > div,
    [data-baseweb="input"] > div {
        background-color: #111d2e;
        border-color: var(--panel-border);
    }
    [data-baseweb="select"] *,
    [data-baseweb="input"] input {
        color: var(--text);
    }
    [data-testid="stRadioOption"][data-selected="true"] > div > div:first-child {
        border-color: var(--teal) !important;
    }
    [data-testid="stRadioOption"][data-selected="true"] > div > div:first-child > div {
        background-color: var(--teal) !important;
    }
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
        color: var(--muted);
    }
    .brand-mark {
        color: var(--text);
        font-size: 1.45rem;
        font-weight: 750;
        letter-spacing: -0.04em;
        padding: 0.4rem 0 1.1rem;
    }
    .brand-mark span { color: var(--teal); }
    .eyebrow {
        color: var(--teal);
        font-size: 0.72rem;
        font-weight: 700;
        letter-spacing: 0.12em;
        text-transform: uppercase;
        margin-bottom: 0.3rem;
    }
    .status-pill {
        display: inline-flex;
        align-items: center;
        gap: 0.5rem;
        border: 1px solid rgba(45, 212, 191, 0.25);
        border-radius: 999px;
        background: rgba(45, 212, 191, 0.08);
        color: #99f6e4;
        font-size: 0.78rem;
        font-weight: 650;
        padding: 0.48rem 0.78rem;
        white-space: nowrap;
    }
    .status-dot {
        width: 0.48rem;
        height: 0.48rem;
        border-radius: 50%;
        background: #34d399;
        box-shadow: 0 0 0 4px rgba(52, 211, 153, 0.12);
    }
    @media (max-width: 1100px) {
        .block-container { padding-left: 1.25rem; padding-right: 1.25rem; }
    }
    @media (max-width: 700px) {
        .block-container { padding: 1.25rem 1rem 2rem; }
        [data-testid="stMetric"] { padding: 14px; }
    }
    </style>
    """,
    unsafe_allow_html=True
)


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


def style_chart(fig, height=340, showlegend=False):
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0, 0, 0, 0)",
        plot_bgcolor="rgba(0, 0, 0, 0)",
        font={"family": "Inter, sans-serif", "color": "#cbd5e1", "size": 12},
        margin={"l": 12, "r": 12, "t": 12, "b": 12},
        height=height,
        showlegend=showlegend,
        legend={"orientation": "h", "y": -0.08}
    )
    fig.update_xaxes(showgrid=True, gridcolor="rgba(148, 163, 184, 0.12)", zeroline=False)
    fig.update_yaxes(showgrid=False, zeroline=False)


try:
    df = load_data()

    df["reading_date"] = pd.to_datetime(df["reading_date"], errors="coerce")
    df["aqi"] = pd.to_numeric(df["aqi"], errors="coerce")

    df = df.dropna(subset=["reading_date", "aqi"])
    available_data = df

    st.sidebar.markdown(
        '<div class="brand-mark">Vayu<span>Sense</span></div>',
        unsafe_allow_html=True
    )
    page = st.sidebar.radio(
        "Workspace",
        ["Overview", "Data Explorer"],
        label_visibility="collapsed"
    )
    st.sidebar.divider()
    st.sidebar.header("Dashboard Filters")

    cities = ["All"] + sorted(df["city_name"].dropna().unique().tolist())
    selected_city = st.sidebar.selectbox("Select City", cities)

    years = sorted(df["reading_date"].dt.year.unique().tolist())
    selected_year = st.sidebar.selectbox("Select Year", ["All"] + years)

    if selected_city != "All":
        df = df[df["city_name"] == selected_city]

    if selected_year != "All":
        df = df[df["reading_date"].dt.year == selected_year]

    source = (
        "CSV dataset"
        if os.getenv("VAYUSENSE_MODE") == "cloud"
        else "Local MySQL"
    )
    header, status = st.columns([4, 1])
    with header:
        st.markdown('<div class="eyebrow">AIR QUALITY ANALYTICS</div>', unsafe_allow_html=True)
        st.title("VayuSense Dashboard")
        st.caption("Explore air quality patterns, pollutant levels, and city comparisons.")
    with status:
        st.markdown(
            '<div class="status-pill"><span class="status-dot"></span>DATA CONNECTED</div>',
            unsafe_allow_html=True
        )
        st.caption(f"Source: {source}")

    if df.empty:
        if selected_city != "All" and selected_year != "All":
            city_years = sorted(
                available_data.loc[
                    available_data["city_name"] == selected_city,
                    "reading_date"
                ].dt.year.unique()
            )
            available_years = ", ".join(str(year) for year in city_years)
            st.info(
                f"No readings are available for {selected_city} in {selected_year}. "
                f"Available years: {available_years}."
            )
        else:
            st.info("No readings match the selected filters.")
    elif page == "Overview":
        col1, col2, col3, col4 = st.columns(4)

        col1.metric("Total Readings", f"{len(df):,}")
        col2.metric("Average AQI", f"{df['aqi'].mean():.2f}")
        col3.metric("Highest AQI", f"{df['aqi'].max():.2f}")
        col4.metric("Cities", df["city_name"].nunique())

        st.write("")

        trend_column, category_column = st.columns([1.65, 1], gap="large")

        with trend_column:
            with st.container(border=True):
                st.subheader("AQI trend")
                st.caption("Daily average air quality index")
                trend = df.groupby("reading_date", as_index=False)["aqi"].mean()
                fig = px.line(
                    trend,
                    x="reading_date",
                    y="aqi",
                    labels={"reading_date": "Date", "aqi": "Average AQI"},
                    hover_data={"reading_date": "|%b %d, %Y", "aqi": ":.1f"}
                )
                fig.update_traces(
                    line={"color": "#2dd4bf", "width": 3},
                    fill="tozeroy",
                    fillcolor="rgba(45, 212, 191, 0.10)"
                )
                fig.update_layout(hovermode="x unified")
                style_chart(fig, height=360)
                st.plotly_chart(
                    fig,
                    width="stretch",
                    config={"displaylogo": False, "scrollZoom": True}
                )

        with category_column:
            with st.container(border=True):
                st.subheader("AQI categories")
                st.caption("Readings by recorded category")
                category = df["aqi_bucket"].value_counts().rename_axis("Category").reset_index(name="Readings")
                fig = px.pie(
                    category,
                    names="Category",
                    values="Readings",
                    hole=0.68,
                    color_discrete_sequence=["#2dd4bf", "#60a5fa", "#fbbf24", "#fb7185", "#a78bfa"]
                )
                fig.update_traces(textposition="inside", textinfo="percent")
                style_chart(fig, height=360, showlegend=True)
                st.plotly_chart(
                    fig,
                    width="stretch",
                    config={"displaylogo": False}
                )

        pollutant_column, city_column = st.columns(2, gap="large")

        with pollutant_column:
            with st.container(border=True):
                st.subheader("Pollutant concentrations")
                st.caption("Average concentration across selected readings")
                pollutants = ["pm25", "pm10", "no2", "so2", "co", "o3"]
                pollutant_data = df[pollutants].apply(
                    pd.to_numeric, errors="coerce"
                ).mean().rename_axis("Pollutant").reset_index(name="Average Concentration")
                pollutant_data["Pollutant"] = pollutant_data["Pollutant"].str.upper()
                fig = px.bar(
                    pollutant_data,
                    x="Average Concentration",
                    y="Pollutant",
                    orientation="h",
                    color="Pollutant",
                    color_discrete_sequence=["#2dd4bf", "#60a5fa", "#818cf8", "#fbbf24", "#fb7185", "#a78bfa"],
                    labels={"Average Concentration": "Average concentration"}
                )
                fig.update_layout(showlegend=False)
                style_chart(fig, height=360)
                st.plotly_chart(
                    fig,
                    width="stretch",
                    config={"displaylogo": False}
                )

        with city_column:
            with st.container(border=True):
                st.subheader("City-wise average AQI")
                st.caption("Compare average AQI across cities")
                city_data = df.groupby("city_name", as_index=False)["aqi"].mean()
                city_data = city_data.sort_values("aqi", ascending=True)
                fig = px.bar(
                    city_data,
                    x="aqi",
                    y="city_name",
                    orientation="h",
                    labels={"aqi": "Average AQI", "city_name": "City"}
                )
                fig.update_traces(marker_color="#60a5fa")
                fig.update_layout(showlegend=False)
                style_chart(fig, height=max(360, min(650, 28 * len(city_data) + 100)))
                st.plotly_chart(
                    fig,
                    width="stretch",
                    config={"displaylogo": False}
                )

    else:
        st.subheader("Raw air quality readings")
        st.caption("Search the selected city and year results, then export the visible rows.")
        search_query = st.text_input(
            "Search readings",
            placeholder="Search cities, categories, dates, or pollutant values"
        )
        display_df = df
        if search_query:
            matches = display_df.astype("string").apply(
                lambda column: column.str.contains(
                    search_query,
                    case=False,
                    regex=False,
                    na=False
                )
            )
            matches = matches.astype(bool)
            display_df = display_df.loc[matches.any(axis=1)]

        st.caption(f"Showing {len(display_df):,} of {len(df):,} readings")
        if display_df.empty:
            st.info("No readings match your search. Try different terms or adjust the filters.")
        else:
            st.dataframe(
                display_df,
                width="stretch",
                hide_index=True,
                height=560
            )
            st.download_button(
                "Download visible data as CSV",
                display_df.to_csv(index=False).encode("utf-8"),
                "vayusense_filtered_data.csv",
                "text/csv",
                width="stretch"
            )
except Exception as e:
    st.error(f"Dashboard error: {e}")
