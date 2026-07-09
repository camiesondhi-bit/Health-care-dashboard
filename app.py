"""
Healthcare Analytics Dashboard
================================
A Streamlit dashboard for analyzing patient data: age distribution, disease
distribution, BMI analysis, blood pressure analysis, and gender analysis.

Run with:  streamlit run app.py

Note: This tool is for aggregate data analysis / educational and
demonstration purposes only. It does not provide medical advice or
diagnoses, and should not be used as a substitute for professional
clinical judgment.
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

# ----------------------------------------------------------------------
# PAGE CONFIG
# ----------------------------------------------------------------------
st.set_page_config(
    page_title="Healthcare Analytics Dashboard",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ----------------------------------------------------------------------
# CUSTOM CSS — clean, modern UI
# ----------------------------------------------------------------------
st.markdown("""
<style>
    .main { background-color: #f8f9fb; }
    .block-container { padding-top: 2rem; padding-bottom: 2rem; }

    div[data-testid="stMetric"] {
        background: #ffffff;
        border: 1px solid #eef0f4;
        border-radius: 12px;
        padding: 18px 16px;
        box-shadow: 0 1px 3px rgba(0,0,0,0.04);
    }
    div[data-testid="stMetricLabel"] { font-weight: 600; color: #667085; }
    div[data-testid="stMetricValue"] { color: #1d2939; }

    h1 { font-weight: 800; color: #1d2939; }
    h2, h3 { font-weight: 700; color: #1d2939; }

    section[data-testid="stSidebar"] {
        background-color: #ffffff;
        border-right: 1px solid #eef0f4;
    }

    .stTabs [data-baseweb="tab-list"] { gap: 4px; }
    .stTabs [data-baseweb="tab"] {
        border-radius: 8px 8px 0 0;
        padding: 8px 18px;
        font-weight: 600;
    }

    .disclaimer-box {
        background:#eef4ff;
        border:1px solid #bac8ff;
        border-radius:10px;
        padding:10px 16px;
        font-size:0.88rem;
        color:#364fc7;
    }
</style>
""", unsafe_allow_html=True)

COLOR_SEQ = ["#4C6EF5", "#22C3A6", "#F59F00", "#FA5252", "#845EF7", "#20C997", "#FF922B"]
BMI_COLORS = {"Underweight": "#4DABF7", "Normal": "#22C3A6", "Overweight": "#F59F00", "Obese": "#FA5252"}
BP_COLORS = {"Normal": "#22C3A6", "Elevated": "#FFD43B", "Hypertension Stage 1": "#F59F00",
             "Hypertension Stage 2": "#FA5252"}

st.markdown(
    '<div class="disclaimer-box">This dashboard is for aggregate data exploration and educational '
    'purposes only. It does not provide medical advice, diagnoses, or clinical recommendations.</div>',
    unsafe_allow_html=True,
)
st.markdown("")

# ----------------------------------------------------------------------
# SAMPLE DATA (used when no file is uploaded) — entirely synthetic
# ----------------------------------------------------------------------
@st.cache_data
def generate_sample_data(n=500, seed=42):
    rng = np.random.default_rng(seed)
    genders = ["Male", "Female", "Other"]
    diseases = ["Diabetes", "Hypertension", "Asthma", "Cardiac Disorder", "Thyroid Disorder", "None"]

    ages = rng.integers(1, 90, n)
    genders_arr = rng.choice(genders, n, p=[0.48, 0.48, 0.04])
    heights_cm = rng.normal(165, 10, n).clip(120, 200)
    weights_kg = rng.normal(68, 15, n).clip(30, 140)
    bmi = weights_kg / ((heights_cm / 100) ** 2)
    systolic = rng.normal(122, 15, n).clip(90, 190).round().astype(int)
    diastolic = rng.normal(80, 10, n).clip(55, 120).round().astype(int)
    disease_arr = rng.choice(diseases, n, p=[0.15, 0.18, 0.10, 0.08, 0.09, 0.40])

    return pd.DataFrame({
        "Patient ID": [f"P-{1000+i}" for i in range(n)],
        "Age": ages,
        "Gender": genders_arr,
        "Height (cm)": heights_cm.round(1),
        "Weight (kg)": weights_kg.round(1),
        "BMI": bmi.round(1),
        "Systolic BP": systolic,
        "Diastolic BP": diastolic,
        "Disease": disease_arr,
    })

# ----------------------------------------------------------------------
# DATA LOADING / COLUMN MAPPING
# ----------------------------------------------------------------------
def load_csv(uploaded_file):
    try:
        return pd.read_csv(uploaded_file)
    except Exception as e:
        st.error(f"Could not read the CSV file: {e}")
        return None

def guess_col(candidates, columns):
    for c in candidates:
        for col in columns:
            if c.lower() == col.lower():
                return col
    for c in candidates:
        for col in columns:
            if c.lower() in col.lower():
                return col
    return columns[0]

def bmi_category(bmi):
    if pd.isna(bmi):
        return np.nan
    if bmi < 18.5:
        return "Underweight"
    elif bmi < 25:
        return "Normal"
    elif bmi < 30:
        return "Overweight"
    return "Obese"

def bp_category(systolic, diastolic):
    if pd.isna(systolic) or pd.isna(diastolic):
        return np.nan
    if systolic < 120 and diastolic < 80:
        return "Normal"
    elif systolic < 130 and diastolic < 80:
        return "Elevated"
    elif systolic < 140 or diastolic < 90:
        return "Hypertension Stage 1"
    return "Hypertension Stage 2"

# ----------------------------------------------------------------------
# SIDEBAR — Upload & Column Mapping
# ----------------------------------------------------------------------
st.sidebar.title("🏥 Healthcare Dashboard")
st.sidebar.caption("Upload your patient data CSV to get started.")

uploaded_file = st.sidebar.file_uploader("Upload CSV", type=["csv"])

using_sample = False
if uploaded_file is not None:
    raw_df = load_csv(uploaded_file)
    if raw_df is None or raw_df.empty:
        st.sidebar.warning("File appears empty or unreadable. Using sample data instead.")
        raw_df = generate_sample_data()
        using_sample = True
else:
    raw_df = generate_sample_data()
    using_sample = True

if using_sample:
    st.sidebar.info("No file uploaded — showing synthetic sample data so you can preview the dashboard.")

st.sidebar.markdown("---")
st.sidebar.subheader("Column Mapping")
st.sidebar.caption("Match your CSV columns to the fields the dashboard needs.")

columns = list(raw_df.columns)

age_col = st.sidebar.selectbox("Age column", columns,
                                index=columns.index(guess_col(["age"], columns)))
gender_col = st.sidebar.selectbox("Gender column", columns,
                                   index=columns.index(guess_col(["gender", "sex"], columns)))
disease_col = st.sidebar.selectbox("Disease / Diagnosis column", columns,
                                    index=columns.index(guess_col(["disease", "diagnosis", "condition"], columns)))

bmi_source = st.sidebar.radio("BMI data available as:", ["Direct BMI column", "Height & Weight columns", "Not available"], index=0)
bmi_col = None
height_col = weight_col = None
if bmi_source == "Direct BMI column":
    bmi_col = st.sidebar.selectbox("BMI column", columns,
                                    index=columns.index(guess_col(["bmi"], columns)))
elif bmi_source == "Height & Weight columns":
    height_col = st.sidebar.selectbox("Height (cm) column", columns,
                                       index=columns.index(guess_col(["height"], columns)))
    weight_col = st.sidebar.selectbox("Weight (kg) column", columns,
                                       index=columns.index(guess_col(["weight"], columns)))

bp_available = st.sidebar.checkbox("Blood pressure data available", value=True)
systolic_col = diastolic_col = None
if bp_available:
    systolic_col = st.sidebar.selectbox("Systolic BP column", columns,
                                         index=columns.index(guess_col(["systolic"], columns)))
    diastolic_col = st.sidebar.selectbox("Diastolic BP column", columns,
                                          index=columns.index(guess_col(["diastolic"], columns)))

# ----------------------------------------------------------------------
# DATA PREP
# ----------------------------------------------------------------------
df = raw_df.copy()
df[age_col] = pd.to_numeric(df[age_col], errors="coerce")
df = df.dropna(subset=[age_col])
df[age_col] = df[age_col].astype(int)

if bmi_source == "Direct BMI column":
    df[bmi_col] = pd.to_numeric(df[bmi_col], errors="coerce")
    df["BMI_calc"] = df[bmi_col]
elif bmi_source == "Height & Weight columns":
    df[height_col] = pd.to_numeric(df[height_col], errors="coerce")
    df[weight_col] = pd.to_numeric(df[weight_col], errors="coerce")
    df["BMI_calc"] = df[weight_col] / ((df[height_col] / 100) ** 2)
else:
    df["BMI_calc"] = np.nan

df["BMI Category"] = df["BMI_calc"].apply(bmi_category)

if bp_available:
    df[systolic_col] = pd.to_numeric(df[systolic_col], errors="coerce")
    df[diastolic_col] = pd.to_numeric(df[diastolic_col], errors="coerce")
    df["BP Category"] = df.apply(lambda r: bp_category(r[systolic_col], r[diastolic_col]), axis=1)
else:
    df["BP Category"] = np.nan

# ----------------------------------------------------------------------
# SIDEBAR — Filters
# ----------------------------------------------------------------------
st.sidebar.markdown("---")
st.sidebar.subheader("Filters")

genders_available = sorted(df[gender_col].dropna().astype(str).unique().tolist())
selected_genders = st.sidebar.multiselect("Gender", genders_available, default=genders_available)

age_min, age_max = int(df[age_col].min()), int(df[age_col].max())
age_range = st.sidebar.slider("Age range", age_min, age_max, (age_min, age_max))

diseases_available = sorted(df[disease_col].dropna().astype(str).unique().tolist())
selected_diseases = st.sidebar.multiselect("Disease / Diagnosis", diseases_available, default=diseases_available)

mask = (
    df[gender_col].astype(str).isin(selected_genders)
    & (df[age_col] >= age_range[0]) & (df[age_col] <= age_range[1])
    & df[disease_col].astype(str).isin(selected_diseases)
)
fdf = df[mask].copy()

# ----------------------------------------------------------------------
# HEADER
# ----------------------------------------------------------------------
st.title("🏥 Healthcare Analytics Dashboard")
st.caption("Age, disease, BMI, blood pressure, and gender analysis across patient records.")

if fdf.empty:
    st.warning("No data matches the current filters. Try widening your selection.")
    st.stop()

# ----------------------------------------------------------------------
# KPI ROW
# ----------------------------------------------------------------------
total_patients = len(fdf)
avg_age = fdf[age_col].mean()
avg_bmi = fdf["BMI_calc"].mean()
pct_no_disease = (fdf[disease_col].astype(str).str.lower() == "none").mean() * 100 if disease_col else np.nan
most_common_disease = fdf[disease_col].value_counts().idxmax()

k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Total Patients", f"{total_patients:,}")
k2.metric("Average Age", f"{avg_age:.1f} yrs")
k3.metric("Average BMI", f"{avg_bmi:.1f}" if not np.isnan(avg_bmi) else "N/A")
k4.metric("Most Common Diagnosis", str(most_common_disease))
k5.metric("No Diagnosis Recorded", f"{pct_no_disease:.1f}%" if not np.isnan(pct_no_disease) else "N/A")

st.markdown("")

# ----------------------------------------------------------------------
# TABS
# ----------------------------------------------------------------------
tab1, tab2, tab3, tab4, tab5 = st.tabs(
    ["👥 Age Distribution", "🩺 Disease Distribution", "⚖️ BMI Analysis",
     "❤️ Blood Pressure", "🚻 Gender Analysis"]
)

# ---- Tab 1: Age Distribution ----
with tab1:
    c1, c2 = st.columns([2, 1])

    with c1:
        fig1 = px.histogram(
            fdf, x=age_col, nbins=20, color_discrete_sequence=["#4C6EF5"],
            title="Age Distribution", labels={age_col: "Age"},
        )
        fig1.update_layout(plot_bgcolor="white", bargap=0.1)
        st.plotly_chart(fig1, use_container_width=True)

    with c2:
        bins = [0, 12, 18, 35, 50, 65, 120]
        labels = ["0-12 (Child)", "13-18 (Teen)", "19-35 (Young Adult)",
                  "36-50 (Adult)", "51-65 (Middle Age)", "65+ (Senior)"]
        fdf["Age Group"] = pd.cut(fdf[age_col], bins=bins, labels=labels, right=True)
        age_group_counts = fdf["Age Group"].value_counts().reindex(labels, fill_value=0)
        fig2 = px.pie(
            names=age_group_counts.index, values=age_group_counts.values,
            title="Age Group Split", hole=0.5, color_discrete_sequence=COLOR_SEQ,
        )
        fig2.update_traces(textinfo="percent")
        st.plotly_chart(fig2, use_container_width=True)

    st.markdown("#### Age Distribution by Gender")
    fig3 = px.box(
        fdf, x=gender_col, y=age_col, color=gender_col,
        color_discrete_sequence=COLOR_SEQ,
    )
    fig3.update_layout(plot_bgcolor="white", showlegend=False)
    st.plotly_chart(fig3, use_container_width=True)

# ---- Tab 2: Disease Distribution ----
with tab2:
    c1, c2 = st.columns([1, 1])

    with c1:
        disease_counts = fdf[disease_col].value_counts().reset_index()
        disease_counts.columns = ["Disease", "Count"]
        fig4 = px.bar(
            disease_counts.sort_values("Count"), x="Count", y="Disease", orientation="h",
            title="Disease / Diagnosis Distribution", color="Count",
            color_continuous_scale="Reds",
        )
        fig4.update_layout(showlegend=False, coloraxis_showscale=False, plot_bgcolor="white")
        st.plotly_chart(fig4, use_container_width=True)

    with c2:
        fig5 = px.pie(
            disease_counts, names="Disease", values="Count",
            title="Diagnosis Share", hole=0.4, color_discrete_sequence=COLOR_SEQ,
        )
        fig5.update_traces(textinfo="percent")
        st.plotly_chart(fig5, use_container_width=True)

    st.markdown("#### Disease Distribution by Age Group")
    if "Age Group" not in fdf.columns:
        bins = [0, 12, 18, 35, 50, 65, 120]
        labels = ["0-12", "13-18", "19-35", "36-50", "51-65", "65+"]
        fdf["Age Group"] = pd.cut(fdf[age_col], bins=bins, labels=labels, right=True)
    disease_age = fdf.groupby(["Age Group", disease_col]).size().reset_index(name="Count")
    fig6 = px.bar(
        disease_age, x="Age Group", y="Count", color=disease_col,
        barmode="stack", color_discrete_sequence=COLOR_SEQ,
    )
    fig6.update_layout(plot_bgcolor="white")
    st.plotly_chart(fig6, use_container_width=True)

# ---- Tab 3: BMI Analysis ----
with tab3:
    if fdf["BMI_calc"].notna().sum() == 0:
        st.info("No BMI data available. Select a BMI source (direct column or height/weight) in the sidebar.")
    else:
        c1, c2 = st.columns([1, 1])
        with c1:
            fig7 = px.histogram(
                fdf, x="BMI_calc", nbins=25, color_discrete_sequence=["#845EF7"],
                title="BMI Distribution", labels={"BMI_calc": "BMI"},
            )
            fig7.update_layout(plot_bgcolor="white", bargap=0.1)
            st.plotly_chart(fig7, use_container_width=True)

        with c2:
            bmi_counts = fdf["BMI Category"].value_counts().reindex(
                ["Underweight", "Normal", "Overweight", "Obese"], fill_value=0
            )
            fig8 = px.pie(
                names=bmi_counts.index, values=bmi_counts.values,
                title="BMI Category Split", hole=0.5,
                color=bmi_counts.index, color_discrete_map=BMI_COLORS,
            )
            fig8.update_traces(textinfo="percent+label")
            st.plotly_chart(fig8, use_container_width=True)

        st.markdown("#### BMI Category by Gender")
        bmi_gender = fdf.groupby([gender_col, "BMI Category"]).size().reset_index(name="Count")
        fig9 = px.bar(
            bmi_gender, x=gender_col, y="Count", color="BMI Category",
            barmode="stack", color_discrete_map=BMI_COLORS,
            category_orders={"BMI Category": ["Underweight", "Normal", "Overweight", "Obese"]},
        )
        fig9.update_layout(plot_bgcolor="white")
        st.plotly_chart(fig9, use_container_width=True)

# ---- Tab 4: Blood Pressure ----
with tab4:
    if not bp_available or fdf["BP Category"].notna().sum() == 0:
        st.info("No blood pressure data available. Enable it and map Systolic/Diastolic columns in the sidebar.")
    else:
        c1, c2 = st.columns([1, 1])
        with c1:
            fig10 = px.scatter(
                fdf, x=systolic_col, y=diastolic_col, color="BP Category",
                color_discrete_map=BP_COLORS,
                title="Systolic vs. Diastolic BP",
                labels={systolic_col: "Systolic (mmHg)", diastolic_col: "Diastolic (mmHg)"},
            )
            fig10.update_layout(plot_bgcolor="white")
            st.plotly_chart(fig10, use_container_width=True)

        with c2:
            bp_counts = fdf["BP Category"].value_counts().reindex(
                ["Normal", "Elevated", "Hypertension Stage 1", "Hypertension Stage 2"], fill_value=0
            )
            fig11 = px.pie(
                names=bp_counts.index, values=bp_counts.values,
                title="Blood Pressure Category Split", hole=0.5,
                color=bp_counts.index, color_discrete_map=BP_COLORS,
            )
            fig11.update_traces(textinfo="percent+label")
            st.plotly_chart(fig11, use_container_width=True)

        st.markdown("#### Blood Pressure Category by Age Group")
        if "Age Group" not in fdf.columns:
            bins = [0, 12, 18, 35, 50, 65, 120]
            labels = ["0-12", "13-18", "19-35", "36-50", "51-65", "65+"]
            fdf["Age Group"] = pd.cut(fdf[age_col], bins=bins, labels=labels, right=True)
        bp_age = fdf.groupby(["Age Group", "BP Category"]).size().reset_index(name="Count")
        fig12 = px.bar(
            bp_age, x="Age Group", y="Count", color="BP Category",
            barmode="stack", color_discrete_map=BP_COLORS,
            category_orders={"BP Category": ["Normal", "Elevated", "Hypertension Stage 1", "Hypertension Stage 2"]},
        )
        fig12.update_layout(plot_bgcolor="white")
        st.plotly_chart(fig12, use_container_width=True)

        st.caption(
            "BP categories follow standard clinical thresholds (Normal <120/80, Elevated 120-129/<80, "
            "Stage 1 130-139 or 80-89, Stage 2 ≥140 or ≥90) for general reference only — not a diagnosis."
        )

# ---- Tab 5: Gender Analysis ----
with tab5:
    c1, c2 = st.columns([1, 1])

    with c1:
        gender_counts = fdf[gender_col].value_counts()
        fig13 = px.pie(
            names=gender_counts.index, values=gender_counts.values,
            title="Gender Distribution", hole=0.5, color_discrete_sequence=COLOR_SEQ,
        )
        fig13.update_traces(textinfo="percent+label")
        st.plotly_chart(fig13, use_container_width=True)

    with c2:
        gender_avg_age = fdf.groupby(gender_col)[age_col].mean().reset_index()
        fig14 = px.bar(
            gender_avg_age, x=gender_col, y=age_col, color=gender_col,
            title="Average Age by Gender", color_discrete_sequence=COLOR_SEQ,
            text=age_col,
        )
        fig14.update_traces(texttemplate="%{text:.1f}", textposition="outside")
        fig14.update_layout(showlegend=False, plot_bgcolor="white")
        st.plotly_chart(fig14, use_container_width=True)

    if fdf["BMI_calc"].notna().sum() > 0:
        st.markdown("#### Average BMI by Gender")
        gender_bmi = fdf.groupby(gender_col)["BMI_calc"].mean().reset_index()
        fig15 = px.bar(
            gender_bmi, x=gender_col, y="BMI_calc", color=gender_col,
            color_discrete_sequence=COLOR_SEQ, text="BMI_calc",
            labels={"BMI_calc": "Average BMI"},
        )
        fig15.update_traces(texttemplate="%{text:.1f}", textposition="outside")
        fig15.update_layout(showlegend=False, plot_bgcolor="white")
        st.plotly_chart(fig15, use_container_width=True)

    st.markdown("#### Disease Distribution by Gender")
    disease_gender = fdf.groupby([gender_col, disease_col]).size().reset_index(name="Count")
    fig16 = px.bar(
        disease_gender, x=gender_col, y="Count", color=disease_col,
        barmode="stack", color_discrete_sequence=COLOR_SEQ,
    )
    fig16.update_layout(plot_bgcolor="white")
    st.plotly_chart(fig16, use_container_width=True)

# ----------------------------------------------------------------------
# DATA EXPLORER + FOOTER
# ----------------------------------------------------------------------
with st.expander("🗂️ View & Download Filtered Data"):
    st.dataframe(fdf, use_container_width=True, height=350)
    csv_out = fdf.to_csv(index=False).encode("utf-8")
    st.download_button("⬇️ Download Filtered Data as CSV", data=csv_out,
                        file_name="filtered_patient_data.csv", mime="text/csv")

st.markdown("---")
st.caption("Built with Streamlit, Pandas, NumPy, and Plotly. For educational/analytical use only — not medical advice.")
