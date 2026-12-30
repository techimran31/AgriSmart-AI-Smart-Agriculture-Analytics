"""Quarter-Based Crop Recommendation page."""

import sys
from datetime import datetime
from io import BytesIO
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st

try:
    from sklearn.ensemble import RandomForestClassifier
except ImportError:
    RandomForestClassifier = None

from frontend.components.data_utils import (
    is_uploaded_dataset,
    load_dataset,
    reset_uploaded_dataset,
    save_uploaded_dataset,
)
from frontend.components.sidebar import render_sidebar

render_sidebar()

QUARTERS = {
    "Q1 (January - March)": {
        "months": "January, February, March",
        "season": "Late Rabi / Zaid",
        "crops": [
            "wheat",
            "maize",
            "groundnut",
            "pulses",
            "millets",
            "rice",
            "chilli",
        ],
    },
    "Q2 (April - June)": {
        "months": "April, May, June",
        "season": "Zaid / Kharif preparation and early sowing",
        "crops": [
            "rice",
            "maize",
            "cotton",
            "groundnut",
            "soybean",
            "millets",
            "pulses",
            "sugarcane",
            "chilli",
            "turmeric",
        ],
    },
    "Q3 (July - September)": {
        "months": "July, August, September",
        "season": "Kharif",
        "crops": [
            "rice",
            "maize",
            "cotton",
            "soybean",
            "millets",
            "pulses",
            "sugarcane",
            "turmeric",
            "chilli",
        ],
    },
    "Q4 (October - December)": {
        "months": "October, November, December",
        "season": "Kharif harvest / Rabi sowing",
        "crops": [
            "wheat",
            "pulses",
            "maize",
            "groundnut",
            "rice",
            "sugarcane",
            "turmeric",
        ],
    },
}

FEATURES = ["N", "P", "K", "temperature", "humidity", "ph", "rainfall"]
TARGET = "label"


class _NumpyFallbackRecommender:
    """Pure-NumPy standardized centroid softmax fallback when sklearn DLLs are blocked."""

    def __init__(self) -> None:
        self.classes_: np.ndarray = np.array([])
        self._means: np.ndarray = np.array([])
        self._stds: np.ndarray = np.array([])
        self._centroids: np.ndarray = np.array([])

    def fit(self, x_df: pd.DataFrame, y_series: pd.Series) -> "_NumpyFallbackRecommender":
        values = x_df.to_numpy(dtype=float)
        self._means = values.mean(axis=0)
        stds = values.std(axis=0)
        self._stds = np.where(stds > 1e-8, stds, 1.0)
        scaled = (values - self._means) / self._stds

        classes = sorted(y_series.unique().tolist())
        self.classes_ = np.array(classes)
        self._centroids = np.vstack(
            [scaled[y_series.to_numpy() == cls].mean(axis=0) for cls in classes]
        )
        return self

    def predict_proba(self, input_df: pd.DataFrame) -> np.ndarray:
        row = (input_df.to_numpy(dtype=float) - self._means) / self._stds
        dists = np.linalg.norm(self._centroids - row[0], axis=1)
        logits = -dists
        logits -= logits.max()
        exp_vals = np.exp(logits)
        return np.array([exp_vals / exp_vals.sum()])


@st.cache_resource(show_spinner=False)
def _train_model(df: pd.DataFrame):
    """Train a RandomForestClassifier (or NumPy fallback) on the crop dataset."""
    x_data = df[FEATURES].apply(pd.to_numeric, errors="coerce")
    valid_rows = x_data.notna().all(axis=1) & df[TARGET].notna()
    x_clean = x_data.loc[valid_rows]
    y_clean = df.loc[valid_rows, TARGET].astype(str).str.strip().str.lower()

    if len(x_clean) == 0 or y_clean.nunique() < 2:
        return None

    if RandomForestClassifier is not None:
        model = RandomForestClassifier(
            n_estimators=150,
            random_state=42,
            class_weight="balanced",
        )
    else:
        model = _NumpyFallbackRecommender()
    model.fit(x_clean, y_clean)
    return model


COLUMN_ALIASES = {
    "n": "N",
    "nitrogen": "N",
    "p": "P",
    "phosphorus": "P",
    "k": "K",
    "potassium": "K",
    "temperature": "temperature",
    "temp": "temperature",
    "humidity": "humidity",
    "ph": "ph",
    "rainfall": "rainfall",
    "label": "label",
    "crop": "label",
}


def _normalize_uploaded_columns(raw_df: pd.DataFrame) -> pd.DataFrame:
    """Normalize common column names in uploaded CSVs to match model features."""
    renamed = {}
    for col in raw_df.columns:
        key = str(col).strip().lower()
        if key in COLUMN_ALIASES and COLUMN_ALIASES[key] not in renamed.values():
            renamed[col] = COLUMN_ALIASES[key]
    return raw_df.rename(columns=renamed).copy()


def _recommend_for_row(model, row_values: list[float], quarter_info: dict) -> pd.DataFrame:
    """Score all crops for one soil/weather row and filter/rank by quarter."""
    input_df = pd.DataFrame([row_values], columns=FEATURES)
    probabilities = model.predict_proba(input_df)[0]
    probability_df = pd.DataFrame(
        {
            "Crop": pd.Series(model.classes_).astype(str).str.lower(),
            "Model Score (%)": probabilities * 100,
        }
    )

    suitable_crops = [crop.lower() for crop in quarter_info["crops"]]
    probability_df["Seasonally Suitable"] = probability_df["Crop"].isin(suitable_crops)

    seasonal_results = probability_df[probability_df["Seasonally Suitable"]].copy()
    if seasonal_results.empty:
        seasonal_results = probability_df.copy()

    seasonal_results = seasonal_results.sort_values(
        "Model Score (%)", ascending=False
    ).reset_index(drop=True)

    display_df = seasonal_results.copy()
    display_df["Crop"] = display_df["Crop"].str.title()
    display_df["Model Score (%)"] = display_df["Model Score (%)"].round(2)
    return display_df


def _render_barh_report_png(
    labels: list[str],
    values: list[float],
    value_labels: list[str],
    colors: list[str],
    xlabel: str,
    title: str,
    subtitle: str,
    footer: str,
) -> bytes:
    """Render a styled dark-emerald horizontal bar chart report as PNG bytes."""
    fig_height = max(4.5, 0.45 * len(labels) + 2.2)
    fig, ax = plt.subplots(figsize=(10, fig_height), dpi=200)
    fig.patch.set_facecolor("#071812")
    ax.set_facecolor("#0b2119")

    bars = ax.barh(labels, values, color=colors, edgecolor="#36a66c", height=0.6)
    max_val = max(values) if values else 1.0
    ax.set_xlim(0, max(max_val * 1.18, 1.0))
    ax.set_xlabel(xlabel, color="#bbf7d0", fontsize=10, fontweight="bold")
    ax.tick_params(axis="x", colors="#d1fae5", labelsize=9)
    ax.tick_params(axis="y", colors="#ecfdf5", labelsize=10)
    ax.grid(axis="x", color="#36a66c", alpha=0.2, linestyle="--")
    for spine in ("top", "right"):
        ax.spines[spine].set_visible(False)
    for spine in ("bottom", "left"):
        ax.spines[spine].set_color("#36a66c")

    offset = max(max_val * 0.015, 0.05)
    for bar, text_val in zip(bars, value_labels):
        ax.text(
            bar.get_width() + offset,
            bar.get_y() + bar.get_height() / 2,
            text_val,
            va="center",
            ha="left",
            color="#ecfdf5",
            fontsize=9,
            fontweight="bold",
        )

    fig.suptitle(title, color="#ecfdf5", fontsize=13.5, fontweight="bold", y=0.98)
    ax.set_title(subtitle, color="#86efac", fontsize=10.5, pad=12)
    fig.text(0.5, 0.01, footer, ha="center", color="#bbf7d0", fontsize=8.2)
    fig.tight_layout(rect=[0.02, 0.04, 0.98, 0.93])

    buf = BytesIO()
    fig.savefig(buf, format="png", dpi=200, facecolor=fig.get_facecolor())
    plt.close(fig)
    return buf.getvalue()


def _build_recommendation_graph_png(result: dict) -> bytes:
    """Render a downloadable PNG graph report for the crop recommendation ranking."""
    ranking_df = result["ranking_df"].sort_values("Model Score (%)", ascending=True)
    crops = ranking_df["Crop"].tolist()
    scores = ranking_df["Model Score (%)"].tolist()
    inputs = result["inputs"]
    summary_line = (
        f"N: {inputs['Nitrogen (N)']}, P: {inputs['Phosphorus (P)']}, K: {inputs['Potassium (K)']}  |  "
        f"Temp: {inputs['Temperature (°C)']}°C, Humidity: {inputs['Humidity (%)']}%, "
        f"pH: {inputs['Soil pH']}, Rainfall: {inputs['Rainfall (mm)']} mm  |  "
        f"Generated: {result['generated_at']}"
    )
    return _render_barh_report_png(
        labels=crops,
        values=scores,
        value_labels=[f"{s:.2f}%" for s in scores],
        colors=["#4ade80" if c == result["best_crop"] else "#16834b" for c in crops],
        xlabel="Model Score (%)",
        title="AgriSmart AI — Crop Recommendation Graph Report",
        subtitle=f"{result['quarter']} ({result['season']})  |  Recommended: {result['best_crop']} ({result['top_score']:.2f}%)",
        footer=summary_line,
    )


def _build_batch_graph_png(batch_result: dict) -> bytes:
    """Render a PNG graph report summarizing crop counts for uploaded sample rows."""
    counts = (
        batch_result["results_df"]["Recommended Crop"]
        .value_counts()
        .sort_values(ascending=True)
    )
    crops = counts.index.tolist()
    values = [float(v) for v in counts.values.tolist()]
    return _render_barh_report_png(
        labels=crops,
        values=values,
        value_labels=[str(int(v)) for v in values],
        colors=["#20a45f"] * len(crops),
        xlabel="Number of Samples",
        title="AgriSmart AI — Uploaded Samples Crop Recommendation Graph",
        subtitle=f"{batch_result['quarter']} ({batch_result['season']})  |  Total Samples: {len(batch_result['results_df'])}",
        footer=f"Source: {batch_result['source_name']}  |  Generated: {batch_result['generated_at']}",
    )


st.title("🌾 Crop Recommendation")
st.caption(
    "Select an agricultural quarter, upload soil/weather CSV files or enter parameters manually, "
    "and download recommendation and graph reports."
)

# --------------------------------------------------
# 1. UPLOAD FILES
# --------------------------------------------------
with st.expander("📤 Upload Data", expanded=True):
    uploaded_file = st.file_uploader(
        "Upload CSV file (soil/weather samples or labelled crop dataset)",
        type=["csv"],
        key="crop_rec_csv_uploader",
    )

    if uploaded_file is not None:
        try:
            raw_uploaded_df = pd.read_csv(uploaded_file)
            if raw_uploaded_df.empty:
                st.error("The uploaded CSV file is empty.")
            else:
                norm_df = _normalize_uploaded_columns(raw_uploaded_df)
                missing_feats = [col for col in FEATURES if col not in norm_df.columns]
                if missing_feats:
                    st.error(
                        "Uploaded CSV is missing required columns: "
                        f"{', '.join(missing_feats)}. "
                        f"Expected: {', '.join(FEATURES)} (plus optional '{TARGET}')."
                    )
                elif TARGET in norm_df.columns:
                    valid_train = (
                        norm_df[FEATURES].apply(pd.to_numeric, errors="coerce").notna().all(axis=1)
                        & norm_df[TARGET].notna()
                    )
                    unique_labels = norm_df.loc[valid_train, TARGET].astype(str).str.strip().nunique()
                    if not valid_train.any() or unique_labels < 2:
                        st.error(
                            "Uploaded labelled dataset must contain valid numeric rows across at least 2 crop labels."
                        )
                    else:
                        save_uploaded_dataset("crop_recommendation.csv", norm_df)
                        st.session_state.pop("uploaded_crop_samples", None)
                        st.success(
                            f"Loaded {int(valid_train.sum()):,} labelled records into Crop Recommendation dataset (crop_recommendation.csv)."
                        )
                else:
                    sample_numeric = norm_df[FEATURES].apply(pd.to_numeric, errors="coerce")
                    valid_samples = sample_numeric.dropna().reset_index(drop=True)
                    if valid_samples.empty:
                        st.error("Uploaded CSV has no valid numeric soil/weather rows.")
                    else:
                        st.session_state["uploaded_crop_samples"] = {
                            "name": uploaded_file.name,
                            "df": valid_samples,
                        }
                        st.success(
                            f"Loaded {len(valid_samples):,} soil/weather sample rows from {uploaded_file.name}."
                        )
        except (pd.errors.EmptyDataError, pd.errors.ParserError, UnicodeDecodeError, OSError) as exc:
            st.error(f"Could not read uploaded CSV: {exc}")
    else:
        st.session_state.pop("uploaded_crop_samples", None)

    if is_uploaded_dataset("crop_recommendation.csv"):
        if st.button("Clear Uploaded Crop Dataset", key="reset_crop_dataset_btn"):
            reset_uploaded_dataset("crop_recommendation.csv")
            st.rerun()

selected_quarter = st.selectbox(
    "Select Agricultural Quarter:",
    list(QUARTERS.keys()),
    key="recommendation_quarter",
)

quarter_info = QUARTERS[selected_quarter]

q_col1, q_col2 = st.columns(2)
with q_col1:
    st.info(f"**Quarter:** {selected_quarter}")
with q_col2:
    st.info(f"**Broad Season:** {quarter_info['season']}")

st.write(f"**Months:** {quarter_info['months']}")

df = load_dataset("crop_recommendation.csv")
if df.empty:
    st.info(
        "No crop recommendation dataset uploaded yet. Please upload a labelled CSV dataset "
        "(with N, P, K, temperature, humidity, ph, rainfall, and label/crop columns) "
        "in the **Upload Data** section above."
    )
    st.stop()

missing_columns = [col for col in FEATURES + [TARGET] if col not in df.columns]
if missing_columns:
    st.error(f"Missing dataset columns: {', '.join(missing_columns)}")
    st.stop()

model = _train_model(df)
if model is None:
    st.error("Not enough valid labelled training data.")
    st.stop()

uploaded_samples = st.session_state.get("uploaded_crop_samples")
if uploaded_samples is not None:
    sample_df = uploaded_samples["df"]
    with st.expander(f"Preview Uploaded Samples ({uploaded_samples['name']})", expanded=False):
        st.dataframe(sample_df, width="stretch")

    if st.button("Recommend Crops for Uploaded File", type="primary", key="recommend_uploaded_btn"):
        if len(sample_df) == 1:
            row = sample_df.iloc[0]
            row_vals = [float(row[f]) for f in FEATURES]
            display_df = _recommend_for_row(model, row_vals, quarter_info)
            st.session_state["latest_recommendation"] = {
                "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "quarter": selected_quarter,
                "season": quarter_info["season"],
                "months": quarter_info["months"],
                "best_crop": str(display_df.iloc[0]["Crop"]),
                "top_score": float(display_df.iloc[0]["Model Score (%)"]),
                "inputs": {
                    "Nitrogen (N)": row_vals[0],
                    "Phosphorus (P)": row_vals[1],
                    "Potassium (K)": row_vals[2],
                    "Temperature (°C)": row_vals[3],
                    "Humidity (%)": row_vals[4],
                    "Soil pH": row_vals[5],
                    "Rainfall (mm)": row_vals[6],
                },
                "ranking_df": display_df,
            }
            st.session_state.pop("latest_batch_recommendation", None)
        else:
            batch_rows = []
            for idx, row in sample_df.iterrows():
                row_vals = [float(row[f]) for f in FEATURES]
                ranked = _recommend_for_row(model, row_vals, quarter_info)
                batch_rows.append(
                    {
                        "Sample #": idx + 1,
                        **{f: round(float(row[f]), 2) for f in FEATURES},
                        "Recommended Crop": str(ranked.iloc[0]["Crop"]),
                        "Model Score (%)": float(ranked.iloc[0]["Model Score (%)"]),
                    }
                )
            st.session_state["latest_batch_recommendation"] = {
                "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "quarter": selected_quarter,
                "season": quarter_info["season"],
                "months": quarter_info["months"],
                "source_name": uploaded_samples["name"],
                "results_df": pd.DataFrame(batch_rows),
            }
            st.session_state.pop("latest_recommendation", None)

st.divider()
st.subheader("Enter Soil and Weather Parameters")

in_col1, in_col2 = st.columns(2)
with in_col1:
    nitrogen = st.number_input("Nitrogen (N)", min_value=0.0, max_value=200.0, value=90.0)
    phosphorus = st.number_input("Phosphorus (P)", min_value=0.0, max_value=150.0, value=42.0)
    potassium = st.number_input("Potassium (K)", min_value=0.0, max_value=200.0, value=43.0)
    temperature = st.number_input("Temperature (°C)", min_value=0.0, max_value=50.0, value=25.0)

with in_col2:
    humidity = st.number_input("Humidity (%)", min_value=0.0, max_value=100.0, value=80.0)
    ph = st.number_input("Soil pH", min_value=0.0, max_value=14.0, value=6.5)
    rainfall = st.number_input("Rainfall (mm)", min_value=0.0, max_value=5000.0, value=200.0)

if st.button("Recommend Crops", type="primary"):
    display_df = _recommend_for_row(
        model,
        [nitrogen, phosphorus, potassium, temperature, humidity, ph, rainfall],
        quarter_info,
    )

    st.session_state["latest_recommendation"] = {
        "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "quarter": selected_quarter,
        "season": quarter_info["season"],
        "months": quarter_info["months"],
        "best_crop": str(display_df.iloc[0]["Crop"]),
        "top_score": float(display_df.iloc[0]["Model Score (%)"]),
        "inputs": {
            "Nitrogen (N)": nitrogen,
            "Phosphorus (P)": phosphorus,
            "Potassium (K)": potassium,
            "Temperature (°C)": temperature,
            "Humidity (%)": humidity,
            "Soil pH": ph,
            "Rainfall (mm)": rainfall,
        },
        "ranking_df": display_df,
    }
    st.session_state.pop("latest_batch_recommendation", None)

latest = st.session_state.get("latest_recommendation")
if latest is not None:
    display_df = latest["ranking_df"]

    st.divider()
    st.subheader("🌱 Crop Recommendation Result")
    st.success(
        f"Recommended Crop for {latest['quarter']}: {latest['best_crop']}"
    )
    st.metric("Top Crop Model Score", f"{latest['top_score']:.2f}%")

    st.subheader("Quarter-Based Crop Ranking")
    st.bar_chart(display_df.set_index("Crop")["Model Score (%)"])
    st.dataframe(display_df, width="stretch")

    st.divider()
    st.subheader("📥 Download Recommendation Reports")

    export_df = display_df.copy()
    export_df.insert(0, "Quarter", latest["quarter"])
    export_df.insert(1, "Season", latest["season"])
    csv_bytes = export_df.to_csv(index=False).encode("utf-8")
    graph_png_bytes = _build_recommendation_graph_png(latest)

    quarter_slug = latest["quarter"].split(" ")[0].lower()
    dl1, dl2 = st.columns(2)
    with dl1:
        st.download_button(
            "⬇️ Download Recommendation Report (CSV)",
            data=csv_bytes,
            file_name=f"crop_recommendation_report_{quarter_slug}.csv",
            mime="text/csv",
            width="stretch",
        )
    with dl2:
        st.download_button(
            "⬇️ Download Graph Report (PNG)",
            data=graph_png_bytes,
            file_name=f"crop_recommendation_graph_{quarter_slug}.png",
            mime="image/png",
            width="stretch",
        )

latest_batch = st.session_state.get("latest_batch_recommendation")
if latest_batch is not None:
    batch_df = latest_batch["results_df"]

    st.divider()
    st.subheader(f"🌱 Uploaded File Recommendations ({latest_batch['source_name']})")
    top_crop = batch_df["Recommended Crop"].mode().iloc[0]
    m1, m2 = st.columns(2)
    m1.metric("Uploaded Samples Processed", f"{len(batch_df):,}")
    m2.metric("Most Recommended Crop", top_crop)

    st.subheader("Recommended Crop Distribution")
    st.bar_chart(batch_df["Recommended Crop"].value_counts())
    st.dataframe(batch_df, width="stretch")

    st.divider()
    st.subheader("📥 Download Uploaded File Reports")

    batch_export = batch_df.copy()
    batch_export.insert(1, "Quarter", latest_batch["quarter"])
    batch_export.insert(2, "Season", latest_batch["season"])
    batch_csv_bytes = batch_export.to_csv(index=False).encode("utf-8")
    batch_graph_bytes = _build_batch_graph_png(latest_batch)

    quarter_slug = latest_batch["quarter"].split(" ")[0].lower()
    bd1, bd2 = st.columns(2)
    with bd1:
        st.download_button(
            "⬇️ Download Batch Results (CSV)",
            data=batch_csv_bytes,
            file_name=f"crop_batch_recommendations_{quarter_slug}.csv",
            mime="text/csv",
            width="stretch",
        )
    with bd2:
        st.download_button(
            "⬇️ Download Graph Report (PNG)",
            data=batch_graph_bytes,
            file_name=f"crop_batch_graph_{quarter_slug}.png",
            mime="image/png",
            width="stretch",
        )
