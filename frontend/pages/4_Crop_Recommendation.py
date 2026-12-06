
import streamlit as st
import pandas as pd

from sklearn.ensemble import RandomForestClassifier

from frontend.components.sidebar import render_sidebar
from frontend.components.data_utils import load_dataset

st.set_page_config(
    page_title="Quarter-Based Crop Recommendation",
    page_icon="🌱",
    layout="wide"
)

selected_state, selected_crop = render_sidebar()

st.title("🌱 Quarter-Based Crop Recommendation")
st.caption(
    "Find crop options using soil conditions, weather parameters "
    "and the selected calendar quarter."
)

# --------------------------------------------------
# 1. QUARTER AND SEASONAL CROP INFORMATION
# --------------------------------------------------

QUARTERS = {
    "Q1 (January - March)": {
        "months": "January, February, March",
        "season": "Late Rabi / Zaid",
        "crops": [
            "wheat", "maize", "groundnut", "pulses",
            "millets", "rice", "chilli"
        ]
    },
    "Q2 (April - June)": {
        "months": "April, May, June",
        "season": "Zaid / Kharif preparation and early sowing",
        "crops": [
            "rice", "maize", "cotton", "groundnut",
            "soybean", "millets", "pulses",
            "sugarcane", "chilli", "turmeric"
        ]
    },
    "Q3 (July - September)": {
        "months": "July, August, September",
        "season": "Kharif",
        "crops": [
            "rice", "maize", "cotton", "soybean",
            "millets", "pulses", "sugarcane",
            "turmeric", "chilli"
        ]
    },
    "Q4 (October - December)": {
        "months": "October, November, December",
        "season": "Kharif harvest / Rabi sowing",
        "crops": [
            "wheat", "pulses", "maize", "groundnut",
            "rice", "sugarcane", "turmeric"
        ]
    }
}

selected_quarter = st.selectbox(
    "Select Agricultural Quarter:",
    list(QUARTERS.keys()),
    key="recommendation_quarter"
)

quarter_info = QUARTERS[selected_quarter]

col1, col2 = st.columns(2)

with col1:
    st.info(f"**Quarter:** {selected_quarter}")

with col2:
    st.info(f"**Broad Season:** {quarter_info['season']}")

st.write(f"**Months:** {quarter_info['months']}")

# --------------------------------------------------
# 2. LOAD TRAINING DATASET
# --------------------------------------------------

df = load_dataset("crop_recommendation.csv")

if df.empty:
    st.error(
        "Crop recommendation dataset is missing or empty. "
        "Check data/crop_recommendation.csv."
    )
    st.stop()

features = [
    "N",
    "P",
    "K",
    "temperature",
    "humidity",
    "ph",
    "rainfall"
]

target = "label"

missing_columns = [
    col for col in features + [target]
    if col not in df.columns
]

if missing_columns:
    st.error(
        f"Missing dataset columns: {', '.join(missing_columns)}"
    )
    st.stop()

# Clean training data
X = df[features].apply(pd.to_numeric, errors="coerce")
valid_rows = X.notna().all(axis=1) & df[target].notna()

X = X.loc[valid_rows]
y = df.loc[valid_rows, target].astype(str).str.strip().str.lower()

if len(X) == 0 or y.nunique() < 2:
    st.error("Not enough valid labelled training data.")
    st.stop()

# --------------------------------------------------
# 3. SOIL AND WEATHER INPUTS
# --------------------------------------------------

st.divider()
st.subheader("Enter Soil and Weather Parameters")

col1, col2 = st.columns(2)

with col1:
    nitrogen = st.number_input(
        "Nitrogen (N)",
        min_value=0.0,
        max_value=200.0,
        value=90.0
    )

    phosphorus = st.number_input(
        "Phosphorus (P)",
        min_value=0.0,
        max_value=150.0,
        value=42.0
    )

    potassium = st.number_input(
        "Potassium (K)",
        min_value=0.0,
        max_value=200.0,
        value=43.0
    )

    temperature = st.number_input(
        "Temperature (°C)",
        min_value=0.0,
        max_value=50.0,
        value=25.0
    )

with col2:
    humidity = st.number_input(
        "Humidity (%)",
        min_value=0.0,
        max_value=100.0,
        value=80.0
    )

    ph = st.number_input(
        "Soil pH",
        min_value=0.0,
        max_value=14.0,
        value=6.5
    )

    rainfall = st.number_input(
        "Rainfall (mm)",
        min_value=0.0,
        max_value=5000.0,
        value=200.0
    )

# --------------------------------------------------
# 4. TRAIN MODEL AND GENERATE RECOMMENDATIONS
# --------------------------------------------------

if st.button("Recommend Crops", type="primary"):

    try:
        model = RandomForestClassifier(
            n_estimators=150,
            random_state=42,
            class_weight="balanced"
        )

        model.fit(X, y)

        input_data = pd.DataFrame(
            [[
                nitrogen,
                phosphorus,
                potassium,
                temperature,
                humidity,
                ph,
                rainfall
            ]],
            columns=features
        )

        # ML model prediction scores
        probabilities = model.predict_proba(input_data)[0]

        probability_df = pd.DataFrame({
            "Crop": model.classes_,
            "Model Score (%)": probabilities * 100
        })

        probability_df["Crop"] = (
            probability_df["Crop"].astype(str).str.lower()
        )

        # --------------------------------------------------
        # 5. APPLY QUARTER-BASED SUITABILITY
        # --------------------------------------------------

        suitable_crops = [
            crop.lower() for crop in quarter_info["crops"]
        ]

        probability_df["Seasonally Suitable"] = (
            probability_df["Crop"].isin(suitable_crops)
        )

        # Only retain crops suitable for the selected quarter.
        seasonal_results = probability_df[
            probability_df["Seasonally Suitable"]
        ].copy()

        if seasonal_results.empty:
            st.warning(
                "The model did not return crops in the seasonal "
                "suitability list for this quarter. Showing all "
                "model predictions instead."
            )
            seasonal_results = probability_df.copy()

        seasonal_results = seasonal_results.sort_values(
            "Model Score (%)",
            ascending=False
        ).reset_index(drop=True)

        # --------------------------------------------------
        # 6. DISPLAY TOP RECOMMENDATION
        # --------------------------------------------------

        best_crop = seasonal_results.iloc[0]["Crop"]

        st.divider()
        st.subheader("🌱 Crop Recommendation Result")

        st.success(
            f"Recommended Crop for {selected_quarter}: "
            f"{best_crop.title()}"
        )

        st.write(f"**Selected State:** {selected_state}")
        st.write(f"**Selected Quarter:** {selected_quarter}")
        st.write(f"**Season:** {quarter_info['season']}")

        st.metric(
            "Top Crop Model Score",
            f"{seasonal_results.iloc[0]['Model Score (%)']:.2f}%"
        )

        # Compare sidebar crop filter with recommendation
        if selected_crop != "All Crops":
            if best_crop.casefold() == selected_crop.casefold():
                st.info(
                    "The top recommendation matches your selected crop."
                )
            else:
                st.info(
                    f"Your selected crop is {selected_crop}, "
                    f"while the top quarter-based recommendation is "
                    f"{best_crop.title()}."
                )

        # --------------------------------------------------
        # 7. DISPLAY RANKED SEASONAL CROPS
        # --------------------------------------------------

        st.subheader("Quarter-Based Crop Ranking")

        display_df = seasonal_results.copy()
        display_df["Crop"] = display_df["Crop"].str.title()
        display_df["Model Score (%)"] = (
            display_df["Model Score (%)"].round(2)
        )

        st.bar_chart(
            display_df.set_index("Crop")["Model Score (%)"]
        )

        st.dataframe(
            display_df,
            use_container_width=True
        )

        st.caption(
            "Model scores are Random Forest class probabilities, "
            "not guaranteed crop success probabilities. Seasonal "
            "crop lists are broad illustrative calendars and are "
            "not state- or district-specific."
        )

    except (ValueError, TypeError) as error:
        st.error(f"Recommendation error: {error}")
