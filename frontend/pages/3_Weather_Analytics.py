
import streamlit as st
import pandas as pd
import requests
from datetime import date
import calendar

from frontend.components.sidebar import render_sidebar

st.set_page_config(
    page_title="Weather Analytics | AgriSmart AI",
    page_icon="🌦️",
    layout="wide"
)

selected_state, selected_crop = render_sidebar()

st.title("🌦️ Weather Analytics")
st.caption("Historical weather and quarterly climate analysis")

STATE_COORDINATES = {
    "Andhra Pradesh": (16.5062, 80.6480),
    "Arunachal Pradesh": (27.0844, 93.6053),
    "Assam": (26.1445, 91.7362),
    "Bihar": (25.5941, 85.1376),
    "Chhattisgarh": (21.2514, 81.6296),
    "Goa": (15.4909, 73.8278),
    "Gujarat": (23.0225, 72.5714),
    "Haryana": (30.7333, 76.7794),
    "Himachal Pradesh": (31.1048, 77.1734),
    "Jharkhand": (23.3441, 85.3096),
    "Karnataka": (12.9716, 77.5946),
    "Kerala": (8.5241, 76.9366),
    "Madhya Pradesh": (23.2599, 77.4126),
    "Maharashtra": (19.0760, 72.8777),
    "Manipur": (24.8170, 93.9368),
    "Meghalaya": (25.5788, 91.8933),
    "Mizoram": (23.7271, 92.7176),
    "Nagaland": (25.6751, 94.1086),
    "Odisha": (20.2961, 85.8245),
    "Punjab": (30.7333, 76.7794),
    "Rajasthan": (26.9124, 75.7873),
    "Sikkim": (27.3389, 88.6065),
    "Tamil Nadu": (13.0827, 80.2707),
    "Telangana": (17.3850, 78.4867),
    "Tripura": (23.8315, 91.2868),
    "Uttar Pradesh": (26.8467, 80.9462),
    "Uttarakhand": (30.3165, 78.0322),
    "West Bengal": (22.5726, 88.3639)
}

QUARTERS = {
    "Q1": (1, 3, "Rabi / Late Rabi"),
    "Q2": (4, 6, "Late Rabi / Zaid"),
    "Q3": (7, 9, "Kharif"),
    "Q4": (10, 12, "Kharif / Rabi Transition")
}

if selected_state == "All States":
    st.info("Select a state from the sidebar to analyze weather.")
    st.stop()

col1, col2 = st.columns(2)

with col1:
    selected_year = st.selectbox(
        "Select Year:",
        list(range(date.today().year - 5, date.today().year + 1)),
        index=5,
        key="weather_year"
    )

with col2:
    selected_quarter = st.selectbox(
        "Select Quarter:",
        ["Q1", "Q2", "Q3", "Q4"],
        key="weather_quarter"
    )

start_month, end_month, broad_season = QUARTERS[selected_quarter]

st.info(f"🌱 Broad Season: {broad_season}")

latitude, longitude = STATE_COORDINATES[selected_state]

start_date = date(selected_year, start_month, 1)
last_day = calendar.monthrange(selected_year, end_month)[1]
end_date = date(selected_year, end_month, last_day)

# Archive data is generally available only up to yesterday.
available_until = date.today() - pd.Timedelta(days=1)

if start_date > available_until:
    st.warning(
        "This quarter has not occurred yet. Historical weather "
        "records are not available for the selected period."
    )
    st.stop()

if end_date > available_until:
    end_date = available_until

if st.button("Analyze Weather", type="primary"):
    url = "https://archive-api.open-meteo.com/v1/archive"

    params = {
        "latitude": latitude,
        "longitude": longitude,
        "start_date": start_date.isoformat(),
        "end_date": end_date.isoformat(),
        "daily": (
            "temperature_2m_max,temperature_2m_min,"
            "temperature_2m_mean,precipitation_sum"
        ),
        "hourly": "relative_humidity_2m",
        "timezone": "Asia/Kolkata"
    }

    try:
        with st.spinner("Loading historical weather records..."):
            response = requests.get(url, params=params, timeout=30)
            response.raise_for_status()
            weather = response.json()

        daily = weather.get("daily", {})

        if not daily.get("time"):
            st.error("No weather records were returned.")
            st.stop()

        weather_df = pd.DataFrame({
            "date": pd.to_datetime(daily["time"]),
            "Maximum Temperature": daily["temperature_2m_max"],
            "Minimum Temperature": daily["temperature_2m_min"],
            "Average Temperature": daily["temperature_2m_mean"],
            "Rainfall": daily["precipitation_sum"]
        })

        hourly = weather.get("hourly", {})

        if hourly.get("time") and hourly.get("relative_humidity_2m"):
            humidity_df = pd.DataFrame({
                "date": pd.to_datetime(hourly["time"]).date,
                "Humidity": hourly["relative_humidity_2m"]
            })

            humidity_daily = (
                humidity_df.groupby("date")["Humidity"]
                .mean()
                .reset_index()
            )

            weather_df["date_only"] = weather_df["date"].dt.date
            weather_df = weather_df.merge(
                humidity_daily,
                left_on="date_only",
                right_on="date",
                how="left",
                suffixes=("", "_humidity")
            )
            weather_df.drop(
                columns=["date_only", "date_humidity"],
                errors="ignore",
                inplace=True
            )
        else:
            weather_df["Humidity"] = float("nan")

        st.success(
            f"{selected_state} | {selected_year} | {selected_quarter} analysis ready"
        )

        st.subheader("Quarterly Weather Overview")

        c1, c2, c3, c4 = st.columns(4)

        c1.metric(
            "Average Temperature",
            f"{weather_df['Average Temperature'].mean():.1f} °C"
        )
        c2.metric(
            "Maximum Temperature",
            f"{weather_df['Maximum Temperature'].max():.1f} °C"
        )
        c3.metric(
            "Total Rainfall",
            f"{weather_df['Rainfall'].sum():.1f} mm"
        )

        humidity_mean = weather_df["Humidity"].mean()
        c4.metric(
            "Average Humidity",
            f"{humidity_mean:.1f}%" if pd.notna(humidity_mean) else "N/A"
        )

        st.divider()

        st.subheader("📊 Year-wise & Quarter-wise Weather Analytics")

        temperature_data = weather_df.set_index("date")[
            [
                "Maximum Temperature",
                "Minimum Temperature",
                "Average Temperature"
            ]
        ]

        st.markdown("**Temperature Trend**")
        st.line_chart(temperature_data)

        st.markdown("**Rainfall Trend**")
        st.bar_chart(weather_df.set_index("date")["Rainfall"])

        if weather_df["Humidity"].notna().any():
            st.markdown("**Humidity Trend**")
            st.line_chart(weather_df.set_index("date")["Humidity"])

        st.caption(
            "Source: Open-Meteo Historical Weather Archive. "
            "Weather is for an approximate state reference location, "
            "not an individual farm."
        )

    except requests.RequestException as error:
        st.error(f"Weather API error: {error}")
    except (KeyError, TypeError, ValueError) as error:
        st.error(f"Could not process weather data: {error}")
