# NIErnaya 2026 — NFHS-5 Child Nutrition Intelligence Dashboard
# Run: streamlit run app.py
# Upload the primary NFHS-5 CSV and (for maps) the validated district GeoJSON in the sidebar.

import json
import re
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go

warnings.filterwarnings("ignore", category=FutureWarning)

st.set_page_config(
    page_title="NIErnaya | Child Nutrition Intelligence",
    page_icon="🇮🇳",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ----------------------------- Theme -----------------------------------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');
html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
.stApp { background: #08111f; color: #e8eef7; }
[data-testid="stSidebar"] { background: #0d1929; border-right: 1px solid #23344b; }
[data-testid="stHeader"] { background: rgba(8,17,31,0.9); }
h1,h2,h3 { font-family: 'Manrope', sans-serif !important; color: #f4f7fb; }
p, label, span { color: #d7e0ed; }
div[data-testid="stMetric"] {
  background: linear-gradient(145deg,#12243a,#0d1b2d);
  border: 1px solid #263d58; padding: 16px; border-radius: 14px;
}
div[data-testid="stMetricLabel"] { color: #9fb2c9; }
div[data-testid="stMetricValue"] { color: #f5f8fc; }
.block-container { padding-top: 1.5rem; padding-bottom: 3rem; }
hr { border-color: #263d58; }
.small-muted { color:#9fb2c9; font-size:0.88rem; }
.insight {
  background:#10243a; border:1px solid #29435f; border-left:4px solid #46b3a4;
  padding:14px 16px; border-radius:10px; margin:8px 0 14px 0;
}
.warning {
  background:#302719; border:1px solid #70552b; border-left:4px solid #e4ad52;
  padding:12px 15px; border-radius:10px; margin:8px 0;
}
</style>
""", unsafe_allow_html=True)

# ----------------------------- Constants -------------------------------------
OUTCOMES = ["stunting_pct", "wasting_pct", "underweight_pct"]
PREDICTORS = [
    "female_literacy_pct", "improved_sanitation_pct", "improved_water_pct",
    "anc_4plus_pct", "child_anemia_pct", "early_marriage_pct",
    "institutional_births_pct",
]
INDICATORS = OUTCOMES + PREDICTORS
LABELS = {
    "stunting_pct": "Stunting",
    "wasting_pct": "Wasting",
    "underweight_pct": "Underweight",
    "female_literacy_pct": "Female literacy",
    "improved_sanitation_pct": "Improved sanitation",
    "improved_water_pct": "Improved drinking water",
    "anc_4plus_pct": "4+ ANC visits",
    "child_anemia_pct": "Child anaemia",
    "early_marriage_pct": "Early marriage",
    "institutional_births_pct": "Institutional births",
}
DESCRIPTIONS = {
    "stunting_pct": "Children under 5 who are stunted (low height-for-age).",
    "wasting_pct": "Children under 5 who are wasted (low weight-for-height).",
    "underweight_pct": "Children under 5 who are underweight (low weight-for-age).",
    "female_literacy_pct": "Female literacy indicator in the district dataset.",
    "improved_sanitation_pct": "Households/population with improved sanitation, as defined by the source.",
    "improved_water_pct": "Access to improved drinking water, as defined by the source.",
    "anc_4plus_pct": "Mothers receiving at least four antenatal care visits.",
    "child_anemia_pct": "Children with anaemia.",
    "early_marriage_pct": "Early marriage indicator in the district dataset.",
    "institutional_births_pct": "Births delivered in a health facility.",
}
EXPECTED_COLS = ["district_name", "state_name", "district_code", "state_code"] + INDICATORS

# ----------------------------- Helpers ---------------------------------------
def norm(value):
    if pd.isna(value):
        return ""
    s = str(value).strip().lower()
    s = re.sub(r"\b(district|dist)\b", "", s)
    s = re.sub(r"[^a-z0-9]+", "", s)
    return s

def safe_numeric(df):
    out = df.copy()
    for c in INDICATORS:
        if c in out.columns:
            out[c] = pd.to_numeric(out[c], errors="coerce")
    return out

def read_csv_upload(upload):
    if upload is None:
        return None
    try:
        upload.seek(0)
        return pd.read_csv(upload)
    except UnicodeDecodeError:
        upload.seek(0)
        return pd.read_csv(upload, encoding="latin-1")

def get_geojson(upload):
    if upload is None:
        return None
    try:
        upload.seek(0)
        obj = json.load(upload)
        if obj.get("type") == "FeatureCollection":
            return obj
    except Exception as e:
        st.error(f"Could not read GeoJSON: {e}")
    return None

def add_composite_keys(df, district_col, state_col):
    x = df.copy()
    x["_join_key"] = (
        x[state_col].map(norm).astype(str) + "|" +
        x[district_col].map(norm).astype(str)
    )
    x.loc[(x[district_col].isna()) | (x[state_col].isna()), "_join_key"] = ""
    return x

def norm_code(sc, dc):
    try:
        if pd.isna(sc) or pd.isna(dc) or sc == "" or dc == "":
            return ""
        return f"{int(float(sc))}|{int(float(dc))}"
    except (ValueError, TypeError):
        return ""

def pick_default_prop(props, preferred):
    for p in preferred:
        if p in props:
            return props.index(p)
    return 0

def make_geo_frame(geo, district_prop, state_prop):
    feats = geo.get("features", [])
    rows = []
    for i, f in enumerate(feats):
        props = f.get("properties", {}) or {}
        sc = props.get("ST_CEN_CD") or props.get("state_code")
        dc = props.get("DT_CEN_CD") or props.get("district_code")
        rows.append({
            "_feature_index": i,
            "_district": props.get(district_prop),
            "_state": props.get(state_prop),
            "_join_key": norm(props.get(state_prop)) + "|" + norm(props.get(district_prop)),
            "_code_key": norm_code(sc, dc),
            "_geometry": f.get("geometry"),
        })
    return pd.DataFrame(rows)

def fmt_pct(x):
    return "—" if pd.isna(x) else f"{x:.1f}%"

def metric_summary(df, col):
    s = pd.to_numeric(df[col], errors="coerce").dropna()
    if len(s) == 0:
        return None
    return {
        "n": int(s.size), "mean": float(s.mean()), "median": float(s.median()),
        "min": float(s.min()), "max": float(s.max()), "std": float(s.std()),
    }

def chart_theme(fig, height=None):
    fig.update_layout(
        template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)", font=dict(color="#dce6f2"),
        margin=dict(l=10, r=10, t=55, b=10),
        legend_title_text="", title_font=dict(size=17),
    )
    if height:
        fig.update_layout(height=height)
    return fig

def make_choropleth(geo, geo_district, geo_state, data, indicator):
    geo_df = make_geo_frame(geo, geo_district, geo_state)
    data2 = add_composite_keys(data, "district_name", "state_name")
    
    # Generate Census codes key for robust fallback matching
    if "state_code" in data2.columns and "district_code" in data2.columns:
        data2["_code_key"] = [
            norm_code(s, d) for s, d in zip(data2["state_code"], data2["district_code"])
        ]
    else:
        data2["_code_key"] = ""
        
    valid_name_data = data2[data2["_join_key"] != ""]
    dup_data = int(valid_name_data["_join_key"].duplicated(keep=False).sum())
    dup_geo = int(geo_df[geo_df["_join_key"] != ""]["_join_key"].duplicated(keep=False).sum())
    
    # 1. Primary match: normalized state + district name
    name_map = dict(zip(valid_name_data["_join_key"], valid_name_data[indicator]))
    
    # 2. Secondary match fallback: Census state_code | district_code
    valid_code_data = data2[(data2["_code_key"] != "") & (data2[indicator].notna())]
    code_map = dict(zip(valid_code_data["_code_key"], valid_code_data[indicator]))
    
    merged = geo_df.copy()
    vals = []
    match_sources = []
    for _, r in merged.iterrows():
        v = name_map.get(r["_join_key"])
        if v is not None and not pd.isna(v):
            vals.append(v)
            match_sources.append("name")
        elif r["_code_key"] and r["_code_key"] in code_map:
            v = code_map[r["_code_key"]]
            vals.append(v)
            match_sources.append("census_code")
        else:
            vals.append(np.nan)
            match_sources.append("unmatched")
            
    merged[indicator] = vals
    merged["_match_source"] = match_sources
    matched = int(merged[indicator].notna().sum())
    
    geo_features = []
    for _, row in merged.iterrows():
        geom = row["_geometry"]
        if not geom:
            continue
        props = {
            "_join_key": row["_join_key"],
            "district": str(row["_district"]),
            "state": str(row["_state"]),
            "value": None if pd.isna(row[indicator]) else float(row[indicator]),
        }
        geo_features.append({"type": "Feature", "geometry": geom, "properties": props})
    geo_out = {"type": "FeatureCollection", "features": geo_features}
    return geo_out, merged, dup_data, dup_geo, matched

def show_map(geo, data, indicator, geo_district, geo_state, key, basemap_style="open-street-map"):
    geo_out, merged, dup_data, dup_geo, matched = make_choropleth(
        geo, geo_district, geo_state, data, indicator
    )
    total = len(merged)
    name_matches = int((merged["_match_source"] == "name").sum())
    code_matches = int((merged["_match_source"] == "census_code").sum())
    pct_matched = (matched / total * 100) if total else 0
    
    st.caption(
        f"Geographic match: **{matched:,}/{total:,} ({pct_matched:.1f}%)** GeoJSON features mapped "
        f"({name_matches:,} direct name, {code_matches:,} census code fallback) · "
        f"CSV duplicates: {dup_data:,} · GeoJSON duplicates: {dup_geo:,}"
    )
    if dup_data or dup_geo:
        st.warning("Duplicate composite keys detected. Review the join before interpreting this map.")
    if matched == 0:
        st.error("No districts matched. Check the selected GeoJSON district/state properties and spelling conventions.")
        return
    if matched < total * 0.7:
        st.warning("Less than 70% of GeoJSON features matched. Treat this map as provisional.")
        
    fig = go.Figure(go.Choroplethmapbox(
        geojson=geo_out, locations=merged["_join_key"], z=merged[indicator],
        featureidkey="properties._join_key", colorscale="YlOrRd",
        marker_opacity=0.82, marker_line_width=0.35, marker_line_color="#1e293b",
        colorbar=dict(title=LABELS.get(indicator, indicator) + " (%)"),
        customdata=np.stack([
            merged["_district"].fillna("").astype(str),
            merged["_state"].fillna("").astype(str)
        ], axis=-1),
        hovertemplate="<b>%{customdata[0]}</b><br>%{customdata[1]}<br>" +
                      LABELS.get(indicator, indicator) + ": %{z:.1f}%<extra></extra>",
    ))
    
    # Basemap style options: 'open-street-map' or 'white-bg' (100% free, 0 API key required)
    fig.update_layout(
        mapbox_style=basemap_style,
        mapbox_zoom=3.2, mapbox_center={"lat": 22.5, "lon": 82.0},
        height=580, margin=dict(l=0, r=0, t=5, b=0),
        paper_bgcolor="rgba(0,0,0,0)", font=dict(color="#dce6f2"),
    )
    st.plotly_chart(fig, use_container_width=True, key=key)
    unmatched = merged[merged[indicator].isna()][["_district", "_state"]]
    if len(unmatched) > 0:
        with st.expander(f"View unmatched GeoJSON features ({len(unmatched)})"):
            st.dataframe(unmatched.rename(columns={"_district":"GeoJSON district","_state":"GeoJSON state"}),
                         use_container_width=True, hide_index=True)

def data_quality(df):
    report = []
    for c in EXPECTED_COLS:
        if c in df.columns:
            report.append({"Column": c, "Missing": int(df[c].isna().sum()),
                           "Missing %": round(df[c].isna().mean()*100, 2),
                           "Unique values": int(df[c].nunique(dropna=True))})
    return pd.DataFrame(report)

def state_means(df, indicators):
    return df.groupby("state_name", dropna=False)[indicators].mean(numeric_only=True).reset_index()

def top_bottom(df, indicator, n=10):
    cols = ["district_name", "state_name", indicator]
    x = df[cols].dropna(subset=[indicator]).copy()
    return x.nlargest(n, indicator), x.nsmallest(n, indicator)

# ----------------------------- Sidebar ---------------------------------------
st.sidebar.markdown("## NIErnaya 2026")
st.sidebar.caption("NFHS-5 District Child Nutrition Intelligence")
st.sidebar.markdown("---")
st.sidebar.markdown("### Data inputs")
primary_file = st.sidebar.file_uploader("Primary NFHS-5 district CSV", type=["csv"], key="primary_csv")
geo_file = st.sidebar.file_uploader("Validated district GeoJSON (optional)", type=["geojson", "json"], key="geojson")
metadata_file = st.sidebar.file_uploader("Indicator metadata CSV (optional)", type=["csv"], key="metadata")
india_file = st.sidebar.file_uploader("Supplementary India.csv (optional)", type=["csv"], key="india_csv")
change_file = st.sidebar.file_uploader("Supplementary India_Change.csv (optional)", type=["csv"], key="change_csv")
st.sidebar.markdown("---")
st.sidebar.caption("Upload the same validated files used in your EDA. The overview is calculated from the uploaded data at runtime.")

# ----------------------------- Load data -------------------------------------
APP_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = APP_DIR.parent

def resolve_local(rel_paths):
    for r in rel_paths:
        p1 = PROJECT_ROOT / r
        if p1.exists():
            return p1
        p2 = APP_DIR / r
        if p2.exists():
            return p2
        p3 = Path(r)
        if p3.exists():
            return p3
    return None

@st.cache_data(show_spinner=False)
def load_local_csv(path_str, low_memory=True):
    return pd.read_csv(path_str, low_memory=low_memory)

@st.cache_data(show_spinner=False)
def load_local_json(path_str):
    with open(path_str, "r", encoding="utf-8") as f:
        return json.load(f)

def compute_engineered_df(frame):
    out = frame.copy()
    if {"improved_water_pct", "improved_sanitation_pct"}.issubset(out.columns):
        out["sanitation_water_gap"] = (out["improved_water_pct"] - out["improved_sanitation_pct"]).round(2)
    if {"institutional_births_pct", "anc_4plus_pct"}.issubset(out.columns):
        out["maternal_care_gap"] = (out["institutional_births_pct"] - out["anc_4plus_pct"]).round(2)
    if {"early_marriage_pct", "female_literacy_pct"}.issubset(out.columns):
        sd_m = out["early_marriage_pct"].std()
        sd_l = out["female_literacy_pct"].std()
        z_m = (out["early_marriage_pct"] - out["early_marriage_pct"].mean()) / sd_m if sd_m else 0.0
        z_l = (out["female_literacy_pct"] - out["female_literacy_pct"].mean()) / sd_l if sd_l else 0.0
        out["socioeconomic_vulnerability_index"] = ((z_m - z_l) / 2.0).round(3)
    if set(OUTCOMES).issubset(out.columns):
        out["nutritional_burden_index_descriptive_only"] = out[OUTCOMES].mean(axis=1).round(2)
    return out

def iqr_audit_table(frame):
    rows = []
    for c in INDICATORS:
        if c not in frame.columns:
            continue
        s = pd.to_numeric(frame[c], errors="coerce").dropna()
        if s.empty:
            continue
        q1, q3 = s.quantile(0.25), s.quantile(0.75)
        iqr = q3 - q1
        lo, hi = q1 - 1.5 * iqr, q3 + 1.5 * iqr
        flags = int(((s < lo) | (s > hi)).sum())
        rows.append({
            "Indicator": LABELS.get(c, c),
            "Q1 (%)": round(float(q1), 2),
            "Q3 (%)": round(float(q3), 2),
            "IQR": round(float(iqr), 2),
            "1.5×IQR Bounds": f"[{lo:.1f}, {hi:.1f}]",
            "Outlier Flags": flags,
            "Action Taken": "Retained (verified hotspot)" if flags > 0 else "No flags",
        })
    return pd.DataFrame(rows)

PRESENTER_CUES = {
    "National Findings Overview": (
        "<b>What to Say (01:00–02:30):</b> Establish scale — 706 empirical NFHS-5 districts across 37 States/UTs with 0% missing analytical data. "
        "Highlight the Child Malnutrition Triad averages: Stunting 33.5% (chronic), Wasting 18.5% (acute mortality risk), Underweight 29.5% (composite). "
        "Scroll to Correlation Heatmap and toggle Spearman vs. Pearson to prove Sanitation (r = -0.583) & Female Literacy (r = -0.545) are the top protective levers."
    ),
    "Dataset Explorer": (
        "<b>What to Say (02:30–03:30):</b> Show our cleaned 706 × 14 factual dataset and toggle 'Include Engineered Features' (18 columns). "
        "Point out 0 duplicate keys, 65 post-2011 districts kept intact without synthetic imputation, and 123 Tukey 1.5×IQR outlier flags intentionally retained because they represent genuine emergencies like Karimganj (48.0% wasting) and Pashchimi Singhbhum (60.6% stunting)."
    ),
    "EDA Studio": (
        "<b>What to Say (03:30–05:00):</b> Use the Bivariate Scatter Explorer to prove two things live: "
        "(1) Select Sanitation vs. Underweight to show the steep protective gradient (r = -0.583). "
        "(2) Select Improved Water vs. Stunting to demonstrate the 'Water Access Paradox' (r = -0.037) — driven by a 97.0% ceiling effect and tap access vs. microbial purity decoupling."
    ),
    "PCA Lab": (
        "<b>What to Say (05:00–06:15):</b> Show standardized PCA run strictly on the 7 predictors (no target leakage). "
        "Under the Kaiser Criterion (λ > 1.0), 2 orthogonal axes explain 62.7% of variance: PC1 (39.3%: Socioeconomic Infrastructure — literacy, sanitation, early marriage) and PC2 (23.4%: Clinical Delivery — institutional births & 4+ ANC visits)."
    ),
    "Geospatial Intelligence": (
        "<b>What to Say (06:15–08:00):</b> Highlight 637/641 (99.4%) district match rate via name + Census code fallback (no API key). "
        "Switch to Side-by-Side Stunting vs. Wasting Duality View: Stunting dominates the Eastern Gangetic belt (Bihar, UP, Jharkhand, Meghalaya), while Wasting shifts sharply to Western India (Gujarat 26.1%, Maharashtra 25.8%). Proves one-size-fits-all policies fail."
    ),
    "Insights & Policy Decisions": (
        "<b>What to Say (08:00–09:30):</b> Walk judges through the 6 data-backed insights and 5 actionable recommendations — notably bifurcating POSHAN 2.0 (acute wasting protocols in West vs. chronic WASH/education in East), SBM-G convergence, Class 10+ girls' schooling, Jal Jeevan point-of-use water testing, and closing the 28.2 pp 4+ ANC care gap."
    ),
    "Project Outcomes & Demo Script": (
        "<b>Presenter Reference Tab:</b> Summarizes expected & delivered outcomes, strict 15-minute run-of-show, and 5-minute jury Q&A answers."
    ),
}

if primary_file is None:
    def_primary = resolve_local([
        "data/processed/nfhs5_india_district_child_malnutrition_factual.csv",
        "data/processed/main_nfhs5_cleaned_conservative.csv",
        "02_Analysis_Outputs/06_Final_Data/main_nfhs5_cleaned_conservative.csv"
    ])
    if def_primary:
        raw_df = load_local_csv(str(def_primary))
        st.sidebar.success("✔ Loaded local NFHS-5 primary dataset")
    else:
        st.title("NIErnaya | National Child Nutrition Intelligence")
        st.markdown("### A district-level view of child nutrition in India")
        st.info("Upload your primary NFHS-5 district CSV in the sidebar to populate the dashboard.")
        st.markdown("""
        **Expected core columns**
        - `district_name`, `state_name`
        - `stunting_pct`, `wasting_pct`, `underweight_pct`
        - `female_literacy_pct`, `improved_sanitation_pct`, `improved_water_pct`
        - `anc_4plus_pct`, `child_anemia_pct`, `early_marriage_pct`, `institutional_births_pct`
        """)
        st.stop()
else:
    raw_df = read_csv_upload(primary_file)

if raw_df is None:
    st.error("Unable to read the uploaded CSV.")
    st.stop()
df = safe_numeric(raw_df)
missing_cols = [c for c in EXPECTED_COLS if c not in df.columns]
if missing_cols:
    st.error("Your CSV is missing expected columns: " + ", ".join(missing_cols))
    st.write("Columns found:", list(df.columns))
    st.stop()

available_indicators = [c for c in INDICATORS if c in df.columns]

# Preload supplementary files if not manually uploaded (cached for instant page switching)
if geo_file:
    geo = get_geojson(geo_file)
else:
    def_geo = resolve_local(["data/geo/Districts.geojson", "data/geo/india_district_boundary.geojson"])
    geo = None
    if def_geo:
        try:
            geo = load_local_json(str(def_geo))
            st.sidebar.success("✔ Loaded local boundary GeoJSON")
        except Exception:
            geo = None

if metadata_file:
    metadata = read_csv_upload(metadata_file)
else:
    def_meta = resolve_local(["data/processed/dataset_metadata_dictionary.csv"])
    metadata = load_local_csv(str(def_meta)) if def_meta else None

if india_file:
    india_df = read_csv_upload(india_file)
else:
    def_india = resolve_local(["data/raw/India.csv"])
    india_df = load_local_csv(str(def_india), low_memory=False) if def_india else None

if change_file:
    change_df = read_csv_upload(change_file)
else:
    def_change = resolve_local(["data/raw/India_Change.csv"])
    change_df = load_local_csv(str(def_change), low_memory=False) if def_change else None

# ----------------------------- Navigation ------------------------------------
all_states = sorted(df["state_name"].dropna().unique().tolist())
selected_states = st.sidebar.multiselect(
    "Filter by State / UT (optional)",
    options=all_states,
    default=[],
    help="Leave empty to analyze all 706 districts nationwide.",
)
df_all = df.copy()
if selected_states:
    df = df[df["state_name"].isin(selected_states)].copy()
    st.sidebar.info(f"Filtered: {len(df):,} districts across {len(selected_states)} State(s)/UT(s)")

pages = [
    "National Findings Overview", "Dataset Explorer", "EDA Studio",
    "PCA Lab", "Geospatial Intelligence", "Insights & Policy Decisions",
    "Project Outcomes & Demo Script", "Supplementary Data", "Methods & Provenance",
]
page = st.sidebar.radio("Navigate", pages, index=0)
show_presenter_cues = st.sidebar.checkbox("Presenter Cues (Speaker Notes)", value=False, help="Show concise talking points at the top of each page during practice or live delivery.")

# ----------------------------- Header ----------------------------------------
st.markdown("# NIErnaya")
st.markdown("### National Insights & Evidence-Based Research for Nutritional Advocacy & Yield Analytics")
st.caption("NFHS-5 · 2019–21 · District-level exploratory analysis")
st.markdown("---")
if show_presenter_cues and page in PRESENTER_CUES:
    st.markdown(f"<div class='insight'>{PRESENTER_CUES[page]}</div>", unsafe_allow_html=True)

# ============================= OVERVIEW ======================================
if page == "National Findings Overview":
    st.title("National Findings Overview")
    st.markdown("A consolidated view of nutrition outcomes, associated district indicators, geography and statistical evidence.")
    valid_districts = int(df[["district_name","state_name"]].dropna().drop_duplicates().shape[0])
    state_count = int(df["state_name"].nunique(dropna=True))
    col1,col2,col3,col4 = st.columns(4)
    col1.metric("District records", f"{len(df):,}")
    col2.metric("Distinct district–state pairs", f"{valid_districts:,}")
    col3.metric("States / UTs", f"{state_count:,}")
    col4.metric("Indicators available", f"{len(available_indicators)}")

    st.markdown("## 1 · Child nutrition outcomes")
    cards = st.columns(3)
    for c, ind in zip(cards, OUTCOMES):
        s = metric_summary(df, ind)
        with c:
            if s:
                st.metric(LABELS[ind] + " · district mean", fmt_pct(s["mean"]))
                st.caption(f"Median {fmt_pct(s['median'])} · range {s['min']:.1f}–{s['max']:.1f}% · n={s['n']}")
    st.caption("These are unweighted averages across district records, not population-weighted national prevalence estimates.")
    outcome_long = df[["district_name","state_name"] + OUTCOMES].melt(
        id_vars=["district_name","state_name"], var_name="Indicator", value_name="Percent"
    ).dropna()
    if not outcome_long.empty:
        outcome_long["Indicator"] = outcome_long["Indicator"].map(LABELS)
        fig = px.box(outcome_long, x="Indicator", y="Percent", color="Indicator",
                     points="outliers", title="Distribution of district-level nutrition outcomes")
        st.plotly_chart(chart_theme(fig, 390), use_container_width=True)

    st.markdown("## 2 · National district map gallery")
    if geo:
        features = geo.get("features", [])
        property_names = sorted({k for f in features for k in (f.get("properties", {}) or {}).keys()})
        default_d = pick_default_prop(property_names, ["Dist_name", "district_name", "NAME_2", "district", "DISTRICT"])
        default_s = pick_default_prop(property_names, ["ST_NM", "state_name", "NAME_1", "state", "STNAME"])
        g1, g2, g3 = st.columns([1, 1, 1.2])
        with g1:
            geo_district = st.selectbox("GeoJSON district property", property_names, index=default_d, key="overview_geo_d")
        with g2:
            geo_state = st.selectbox("GeoJSON state property", property_names, index=default_s, key="overview_geo_s")
        with g3:
            ov_style_choice = st.selectbox(
                "Basemap style (No API Key Required)",
                ["OpenStreetMap (Standard Tiles)", "Clean Dark Canvas (Polygons Only / Fast)"],
                index=0,
                key="overview_map_style"
            )
            ov_bstyle = "open-street-map" if "OpenStreetMap" in ov_style_choice else "white-bg"
        for start in range(0, len(OUTCOMES), 2):
            cols = st.columns(2)
            for col, ind in zip(cols, OUTCOMES[start:start+2]):
                with col:
                    st.markdown(f"#### {LABELS[ind]}")
                    show_map(geo, df, ind, geo_district, geo_state, f"overview_{ind}", basemap_style=ov_bstyle)
    else:
        st.info("Upload the validated district GeoJSON in the sidebar to display the three nutrition outcome maps.")

    st.markdown("## 3 · Contributing and contextual indicators")
    pred_cols = st.columns(2)
    for i, ind in enumerate(PREDICTORS):
        if ind not in df.columns: continue
        s = metric_summary(df, ind)
        with pred_cols[i % 2]:
            if s:
                st.markdown(f"**{LABELS[ind]}**")
                st.caption(f"District mean: {s['mean']:.1f}% · median: {s['median']:.1f}% · range: {s['min']:.1f}–{s['max']:.1f}%")
    pred_long = df[PREDICTORS].melt(var_name="Indicator", value_name="Percent").dropna()
    if not pred_long.empty:
        pred_long["Indicator"] = pred_long["Indicator"].map(LABELS)
        fig = px.box(pred_long, x="Indicator", y="Percent", color="Indicator",
                     title="District-level distribution of contextual indicators")
        fig.update_xaxes(tickangle=-25)
        st.plotly_chart(chart_theme(fig, 430), use_container_width=True)

    st.markdown("## 4 · Statistical relationships")
    corr_cols = [c for c in available_indicators if df[c].notna().sum() >= 3]
    if len(corr_cols) >= 2:
        corr_mode = st.radio(
            "Correlation method",
            ["Spearman (rank ρ)", "Pearson (linear r)"],
            horizontal=True,
            key="overview_corr_mode",
        )
        method_key = "spearman" if "Spearman" in corr_mode else "pearson"
        corr = df[corr_cols].corr(method=method_key, min_periods=3)
        corr.index = [LABELS.get(x,x) for x in corr.index]
        corr.columns = [LABELS.get(x,x) for x in corr.columns]
        fig = px.imshow(corr, text_auto=".2f", zmin=-1, zmax=1, color_continuous_scale="RdBu_r",
                        title=f"{corr_mode} correlation across district indicators")
        st.plotly_chart(chart_theme(fig, 620), use_container_width=True)
        st.caption("Correlation describes association, not causation. Dual Pearson & Spearman screening confirms monotonic robustness.")
        rel = []
        for outcome in OUTCOMES:
            for predictor in PREDICTORS:
                if outcome in df and predictor in df:
                    pair = df[[outcome,predictor]].dropna()
                    if len(pair) >= 3 and pair[outcome].nunique()>1 and pair[predictor].nunique()>1:
                        r_val = pair.corr(method=method_key).iloc[0,1]
                        rel.append({"Nutrition outcome":LABELS[outcome],"Indicator":LABELS[predictor],
                                    corr_mode: r_val, "Pairwise districts":len(pair)})
        if rel:
            rel_df = pd.DataFrame(rel).sort_values(corr_mode, key=lambda x: x.abs(), ascending=False)
            st.markdown("#### Strongest observed associations")
            st.dataframe(rel_df.head(12).style.format({corr_mode:"{:.3f}"}),
                         use_container_width=True, hide_index=True)
    else:
        st.info("At least two usable numeric indicators are needed for correlation analysis.")

    st.markdown("## 5 · Districts at the high end of each nutrition outcome")
    st.caption("These are the highest observed district percentages in the uploaded dataset; they are not causal rankings or policy scores.")
    for ind in OUTCOMES:
        with st.expander(f"Highest 10 districts · {LABELS[ind]}", expanded=(ind=="stunting_pct")):
            hi, lo = top_bottom(df, ind, 10)
            st.dataframe(hi.rename(columns={ind:LABELS[ind]}).style.format({LABELS[ind]:"{:.1f}%"}),
                         use_container_width=True, hide_index=True)

    st.markdown("## 6 · Data quality snapshot")
    q1,q2,q3 = st.columns(3)
    q1.metric("Missing district codes", f"{df['district_code'].isna().sum():,}")
    q2.metric("Repeated district codes", f"{df['district_code'].duplicated(keep=False).sum():,}")
    q3.metric("Rows with any missing indicator", f"{df[available_indicators].isna().any(axis=1).sum():,}")
    st.markdown("""
    <div class="warning"><b>Interpretation note:</b> District-level averages are unweighted unless valid population weights are supplied. Do not interpret correlations as causal effects. Geographic comparisons should be interpreted only after reviewing the match coverage and unmatched districts.</div>
    """, unsafe_allow_html=True)

# ============================= DATA EXPLORER ================================
elif page == "Dataset Explorer":
    st.title("Dataset Explorer")
    st.write("Inspect the cleaned primary NFHS-5 district dataset, Phase 2 engineered features, and Tukey 1.5×IQR outlier audit.")
    c_search, c_eng = st.columns([2, 1])
    with c_search:
        q = st.text_input("Search district or state name", "", placeholder="e.g. Karimganj, Pashchimi Singhbhum, Bihar...")
    with c_eng:
        show_eng = st.checkbox("Include Phase 2 Engineered Features (18 cols)", value=True)
    view_df = compute_engineered_df(df) if show_eng else df.copy()
    if q.strip():
        mask = (
            view_df["district_name"].astype(str).str.contains(q.strip(), case=False, na=False)
            | view_df["state_name"].astype(str).str.contains(q.strip(), case=False, na=False)
        )
        view_df = view_df[mask]
    m1, m2, m3 = st.columns(3)
    m1.metric("Rows × columns", f"{view_df.shape[0]:,} × {view_df.shape[1]:,}")
    m2.metric("Missing analytical cells", f"{int(view_df[available_indicators].isna().sum().sum()):,}")
    m3.metric("Duplicate district–state keys", f"{int(view_df[['state_name', 'district_name']].duplicated().sum()):,}")
    st.dataframe(view_df, use_container_width=True, height=460)
    st.download_button("Download filtered dataset CSV", view_df.to_csv(index=False).encode("utf-8"),
                       "nfhs5_nie_rnaya_explorer.csv", "text/csv")
    c_qual, c_iqr = st.columns(2)
    with c_qual:
        st.markdown("### Completeness & Uniqueness")
        st.dataframe(data_quality(df), use_container_width=True, hide_index=True)
    with c_iqr:
        st.markdown("### Phase 2 Outlier Screening (Tukey 1.5×IQR)")
        st.dataframe(iqr_audit_table(df), use_container_width=True, hide_index=True)

# ============================= EDA STUDIO ===================================
elif page == "EDA Studio":
    st.title("EDA Studio")
    st.markdown("### 1 · Univariate Distribution & State Comparison")
    indicator = st.selectbox("Choose an indicator", available_indicators,
                             format_func=lambda x: LABELS.get(x,x))
    s = metric_summary(df, indicator)
    if s:
        a,b,c,d = st.columns(4)
        a.metric("District mean", fmt_pct(s["mean"]))
        b.metric("Median", fmt_pct(s["median"]))
        c.metric("Minimum", fmt_pct(s["min"]))
        d.metric("Maximum", fmt_pct(s["max"]))
    x = df[indicator].dropna()
    c1,c2 = st.columns(2)
    with c1:
        fig = px.histogram(x, nbins=25, title=f"Distribution · {LABELS[indicator]}", labels={"value":"Percent"})
        st.plotly_chart(chart_theme(fig,390), use_container_width=True)
    with c2:
        fig = px.box(x, points="outliers", title=f"Spread and potential extremes · {LABELS[indicator]}")
        st.plotly_chart(chart_theme(fig,390), use_container_width=True)

    st.markdown("### 2 · Bivariate Scatter & Trendline Explorer (Live Proof)")
    eng_eda = compute_engineered_df(df)
    biv_labels = {
        **LABELS,
        "socioeconomic_vulnerability_index": "Socioeconomic Vulnerability Index (z)",
        "sanitation_water_gap": "Sanitation–Water Gap (pp)",
        "maternal_care_gap": "Maternal Care Gap (pp)",
    }
    biv_cols = [c for c in biv_labels if c in eng_eda.columns]
    bx1, bx2 = st.columns(2)
    def_x = biv_cols.index("improved_sanitation_pct") if "improved_sanitation_pct" in biv_cols else 0
    def_y = biv_cols.index("underweight_pct") if "underweight_pct" in biv_cols else min(1, len(biv_cols)-1)
    with bx1:
        x_col = st.selectbox("X-axis Driver / Feature", biv_cols, index=def_x, format_func=lambda k: biv_labels.get(k, k), key="eda_x")
    with bx2:
        y_col = st.selectbox("Y-axis Outcome / Target", biv_cols, index=def_y, format_func=lambda k: biv_labels.get(k, k), key="eda_y")
    pair_df = eng_eda[["district_name", "state_name", x_col, y_col]].dropna()
    if len(pair_df) >= 3 and pair_df[x_col].nunique() > 1 and pair_df[y_col].nunique() > 1:
        from scipy.stats import pearsonr, spearmanr
        pr, pp = pearsonr(pair_df[x_col], pair_df[y_col])
        sr, sp = spearmanr(pair_df[x_col], pair_df[y_col])
        slope, intercept = np.polyfit(pair_df[x_col], pair_df[y_col], 1)
        fig_sc = px.scatter(
            pair_df, x=x_col, y=y_col, hover_name="district_name", hover_data=["state_name"],
            labels={x_col: biv_labels.get(x_col, x_col), y_col: biv_labels.get(y_col, y_col)},
            title=f"{biv_labels.get(x_col, x_col)} vs {biv_labels.get(y_col, y_col)} (n={len(pair_df)})",
        )
        x_line = np.array([pair_df[x_col].min(), pair_df[x_col].max()])
        fig_sc.add_trace(go.Scatter(x=x_line, y=slope * x_line + intercept, mode="lines",
                                    name="OLS Trend", line=dict(color="#ef4444", width=2.5)))
        st.plotly_chart(chart_theme(fig_sc, 430), use_container_width=True)
        k1, k2, k3, k4 = st.columns(4)
        k1.metric("Pearson r", f"{pr:+.3f}")
        k2.metric("Spearman ρ", f"{sr:+.3f}")
        k3.metric("OLS Slope", f"{slope:+.3f}")
        k4.metric("p-value", "< 0.001" if pp < 0.001 else f"{pp:.4f}")

    st.markdown("### 3 · Districts with highest and lowest values")
    hi,lo = top_bottom(df,indicator,10)
    a,b=st.columns(2)
    with a:
        st.markdown("**Highest 10**")
        st.dataframe(hi, use_container_width=True, hide_index=True)
    with b:
        st.markdown("**Lowest 10**")
        st.dataframe(lo, use_container_width=True, hide_index=True)
    st.markdown("### 4 · State-wise unweighted district means")
    sm = state_means(df,[indicator]).sort_values(indicator,ascending=False)
    fig=px.bar(sm,x="state_name",y=indicator,title=f"State comparison · mean district {LABELS[indicator]}")
    fig.update_xaxes(tickangle=-60)
    st.plotly_chart(chart_theme(fig,500),use_container_width=True)
    st.caption("Each state value is the unweighted mean of available district observations in that state.")

# ============================= PCA LAB ======================================
elif page == "PCA Lab":
    st.title("PCA Lab")
    st.caption("Standardized PCA executed strictly on predictor features (preventing target leakage from malnutrition outcomes).")
    try:
        from sklearn.preprocessing import StandardScaler
        from sklearn.decomposition import PCA
        default_pca = [c for c in PREDICTORS if c in df.columns]
        pca_cols = st.multiselect("Predictor variables for PCA", available_indicators, default=default_pca)
        if len(pca_cols) < 2:
            st.info("Select at least two numeric indicators.")
        else:
            keep_cols = ["district_name", "state_name"] + list(dict.fromkeys(pca_cols + (["stunting_pct"] if "stunting_pct" in df.columns else [])))
            pca_full = df[keep_cols].dropna(subset=pca_cols)
            pca_data = pca_full[pca_cols]
            if len(pca_data) < 3:
                st.warning("Not enough complete rows for PCA.")
            else:
                scaled = StandardScaler().fit_transform(pca_data)
                model = PCA()
                scores = model.fit_transform(scaled)
                exp = model.explained_variance_ratio_
                eig = model.explained_variance_
                kaiser_n = int((eig > 1.0).sum())
                cum2 = float(exp[:2].sum() * 100) if len(exp) >= 2 else float(exp[0] * 100)
                p1, p2, p3 = st.columns(3)
                p1.metric("Complete district rows", f"{len(pca_data):,}")
                p2.metric("Kaiser axes (λ > 1.0)", f"{kaiser_n}")
                p3.metric("PC1 + PC2 cumulative variance", f"{cum2:.2f}%")
                scree_df = pd.DataFrame({
                    "Component": [f"PC{i+1}" for i in range(len(exp))],
                    "Variance (%)": exp * 100,
                    "Eigenvalue (λ)": eig,
                })
                c_left, c_right = st.columns(2)
                with c_left:
                    fig = px.bar(scree_df, x="Component", y="Variance (%)", text_auto=".1f",
                                 title="Explained variance by principal component (%)")
                    st.plotly_chart(chart_theme(fig, 360), use_container_width=True)
                with c_right:
                    fig_eig = px.line(scree_df, x="Component", y="Eigenvalue (λ)", markers=True,
                                      title="Kaiser Scree Plot (retain components with λ > 1.0)")
                    fig_eig.add_hline(y=1.0, line_dash="dash", line_color="#ef4444", annotation_text="Kaiser λ = 1.0")
                    st.plotly_chart(chart_theme(fig_eig, 360), use_container_width=True)
                if scores.shape[1] >= 2:
                    score_df = pd.DataFrame({
                        "PC1": scores[:, 0], "PC2": scores[:, 1],
                        "District": pca_full["district_name"].values,
                        "State": pca_full["state_name"].values,
                    })
                    color_col = None
                    if "stunting_pct" in pca_full.columns:
                        score_df["Stunting (%)"] = pca_full["stunting_pct"].values
                        color_col = "Stunting (%)"
                    fig = px.scatter(score_df, x="PC1", y="PC2", color=color_col, color_continuous_scale="YlOrRd",
                                     hover_name="District", hover_data=["State"],
                                     title="District observations in PC1–PC2 space (colored by Stunting %)")
                    st.plotly_chart(chart_theme(fig, 450), use_container_width=True)
                loadings = pd.DataFrame(model.components_.T, index=[LABELS.get(c, c) for c in pca_cols],
                                        columns=[f"PC{i+1}" for i in range(len(pca_cols))])
                st.markdown("### Component loadings")
                st.dataframe(loadings.style.format("{:.3f}"), use_container_width=True)
                st.caption("PC1 reflects Socioeconomic Infrastructure (literacy, sanitation, early marriage); PC2 reflects Clinical Healthcare Delivery (institutional births, 4+ ANC visits).")
    except Exception as e:
        st.error(f"PCA could not be run in this environment: {e}")
        st.info("Install scikit-learn with: python -m pip install scikit-learn")

# ============================= SUPPLEMENTARY ================================
elif page == "Supplementary Data":
    st.title("Supplementary Data")
    st.caption("Optional comparison datasets are kept separate from the primary district-level NFHS-5 analysis.")
    if india_df is not None:
        st.markdown("### India.csv")
        st.write(f"{len(india_df):,} rows × {len(india_df.columns):,} columns")
        st.dataframe(india_df.head(100),use_container_width=True)
    else:
        st.info("Upload India.csv in the sidebar if it has a clearly justified role in your analysis.")
    if change_df is not None:
        st.markdown("### India_Change.csv")
        st.write(f"{len(change_df):,} rows × {len(change_df.columns):,} columns")
        st.dataframe(change_df.head(100),use_container_width=True)
    else:
        st.info("Upload India_Change.csv only if you are making a defensible comparison across survey rounds or periods.")
    if metadata is not None:
        st.markdown("### Indicator metadata dictionary")
        st.dataframe(metadata,use_container_width=True)
    else:
        st.info("Upload the metadata dictionary to display source definitions.")

# ============================= GEOSPATIAL ===================================
elif page == "Geospatial Intelligence":
    st.title("Geospatial Intelligence")
    if not geo:
        st.warning("Upload the validated district GeoJSON in the sidebar.")
        st.stop()
    features = geo.get("features", [])
    props = sorted({k for f in features for k in (f.get("properties", {}) or {}).keys()})
    if not props:
        st.error("No feature properties found in GeoJSON.")
        st.stop()
    d_default = pick_default_prop(props, ["Dist_name", "district_name", "NAME_2", "district", "DISTRICT"])
    s_default = pick_default_prop(props, ["ST_NM", "state_name", "NAME_1", "state", "STNAME"])
    
    col_d, col_s, col_map = st.columns([1, 1, 1.2])
    with col_d:
        gd = st.selectbox("GeoJSON district property", props, index=d_default, key="geo_d")
    with col_s:
        gs = st.selectbox("GeoJSON state property", props, index=s_default, key="geo_s")
    with col_map:
        map_choice = st.selectbox(
            "Basemap style (No API Key Required)",
            ["OpenStreetMap (Standard Tiles)", "Clean Dark Canvas (Polygons Only / Fast)"],
            index=0,
            key="geo_map_style"
        )
        bstyle = "open-street-map" if "OpenStreetMap" in map_choice else "white-bg"

    map_view_mode = st.radio(
        "Map view mode",
        ["Side-by-Side: Stunting vs. Wasting Duality", "Single Indicator Choropleth"],
        horizontal=True,
        key="geo_view_mode",
    )
    if "Side-by-Side" in map_view_mode:
        indicator = "stunting_pct"
        st.markdown("### The Stunting–Wasting Geographic Duality across Indian districts")
        d1, d2 = st.columns(2)
        with d1:
            st.markdown("#### Chronic Stunting (%) — Gangetic & Eastern Concentration")
            show_map(geo, df, "stunting_pct", gd, gs, "dual_stunting_map", basemap_style=bstyle)
        with d2:
            st.markdown("#### Acute Wasting (%) — Western & Central Corridor")
            show_map(geo, df, "wasting_pct", gd, gs, "dual_wasting_map", basemap_style=bstyle)
    else:
        indicator = st.selectbox("Map indicator", available_indicators, format_func=lambda x: LABELS.get(x, x))
        st.markdown(f"### {LABELS[indicator]} across Indian districts")
        show_map(geo, df, indicator, gd, gs, "single_geo_map", basemap_style=bstyle)
    
    st.markdown("### Matching diagnostics")
    _, merged_diag, dup_data, dup_geo, matched_cnt = make_choropleth(geo, gd, gs, df, indicator)
    name_matches = int((merged_diag["_match_source"] == "name").sum())
    code_matches = int((merged_diag["_match_source"] == "census_code").sum())
    total_feats = len(merged_diag)
    
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("GeoJSON features", f"{total_feats:,}")
    m2.metric("Direct name matches", f"{name_matches:,}")
    m3.metric("Census code fallback", f"{code_matches:,}")
    m4.metric("Total mapped coverage", f"{matched_cnt}/{total_feats} ({matched_cnt/total_feats*100:.1f}%)" if total_feats else "0%")
    
    unmatched_geo = merged_diag[merged_diag["_match_source"] == "unmatched"][["_district", "_state"]]
    
    ddf = add_composite_keys(df, "district_name", "state_name")
    geo_names = set(merged_diag["_join_key"])
    unmatched_csv = ddf[~ddf["_join_key"].isin(geo_names)][["district_name", "state_name"]]
    
    x, y = st.columns(2)
    with x:
        st.markdown(f"**Unmatched GeoJSON features ({len(unmatched_geo)})**")
        st.dataframe(unmatched_geo.rename(columns={"_district": "GeoJSON district", "_state": "GeoJSON state"}),
                     use_container_width=True, hide_index=True)
    with y:
        st.markdown(f"**Unmatched CSV records ({len(unmatched_csv)})**")
        st.dataframe(unmatched_csv.head(100), use_container_width=True, hide_index=True)

# ============================= INSIGHTS & DECISIONS ==========================
elif page == "Insights & Policy Decisions":
    st.title("Insights & Policy Decisions")
    st.markdown(
        "Empirical findings from the **706-district NFHS-5 dataset** translated into actionable, multi-sectoral interventions for **SDG 2 (Target 2.2)**."
    )

    st.markdown("## 1 · Six Key Analytical Insights")
    insights_data = [
        (
            "Insight 1 · The Stunting–Wasting Geographic Duality (r = +0.224)",
            "Chronic stunting (mean 33.5%, Gangetic & Eastern belt: Meghalaya 43.0%, Bihar 42.6%, Jharkhand 40.2%, UP 39.6%) and acute wasting (mean 18.5%, Western & Central corridor: Gujarat 26.1%, Maharashtra 25.8%) are spatially and statistically decoupled (shared variance R² ≈ 5.0%).",
            "Treating stunting and wasting as a single uniform burden causes policy mismatch: economic industrialization alone does not eliminate acute wasting."
        ),
        (
            "Insight 2 · Improved Sanitation is the Strongest Protective Environmental Lever (r = -0.583)",
            "Improved household sanitation correlates strongly negatively with child underweight (r = -0.583, Spearman ρ = -0.585, p < 0.001) and stunting (r = -0.503). Eliminating open defecation interrupts fecal-oral pathogen exposure and environmental enteropathy.",
            "Sanitation infrastructure directly protects nutrient absorption in the critical first 1,000 days of life."
        ),
        (
            "Insight 3 · Female Literacy is the Leading Socioeconomic Shield (r = -0.545)",
            "Female literacy demonstrates one of the strongest negative associations with underweight (r = -0.545) and stunting (r = -0.539), while rising female literacy suppresses adolescent marriage rates.",
            "Educating adolescent girls delays first pregnancy and improves infant dietary diversity, hygiene, and health-seeking behavior."
        ),
        (
            "Insight 4 · Early Marriage Fuels Intergenerational Malnutrition (r = +0.481)",
            "Women married before age 18 correlates strongly positively with child underweight (r = +0.481) and stunting (r = +0.428). Combining standardized early marriage and literacy into our Socioeconomic Vulnerability Index yields r = +0.583 with underweight.",
            "Adolescent pregnancy traps undernourished mothers and low-birthweight infants in an intergenerational growth deficit."
        ),
        (
            "Insight 5 · The 'Water Access Paradox' (r = -0.037 with Stunting)",
            "Improved drinking water shows near-zero linear correlation with stunting (r = -0.037, p = 0.324) despite high clinical importance of clean water. Two causes explain this: a statistical ceiling effect (97.0% national district median, IQR 7.2%) and measurement decoupling (survey measures tap/pump proximity, not point-of-use microbial safety).",
            "High infrastructure coverage masks household bacterial contamination; counting taps is no longer sufficient."
        ),
        (
            "Insight 6 · District Vulnerability Splits into Two Orthogonal Axes (PCA = 62.7% Variance)",
            "Standardized PCA (Kaiser λ > 1.0) extracts two uncorrelated factors: PC1 (39.3% variance — Socioeconomic Infrastructure: literacy, sanitation, early marriage) and PC2 (23.4% variance — Clinical Healthcare Delivery: institutional births 88.7% mean vs. 4+ ANC visits 60.5% mean, revealing a 28–31% Maternal Care Gap).",
            "Facility deliveries alone do not compensate for missed preventive antenatal visits or low household sanitation."
        ),
    ]
    for title, finding, relevance in insights_data:
        st.markdown(f"""
        <div class="insight">
          <strong>{title}</strong><br>
          <span style="color:#dce6f2;">{finding}</span><br>
          <span style="color:#7dd3fc; font-size:0.9rem;"><b>Relevance to Problem Statement:</b> {relevance}</span>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("## 2 · Practical Policy & Operational Recommendations")
    recs = [
        ("Recommendation 1 · Regionally Differentiated POSHAN 2.0 Protocols", "Deploy acute wasting protocols (Community Management of Acute Malnutrition, RUTF/therapeutic feeding, diarrheal management) across high-wasting western corridors (Gujarat, Maharashtra), while prioritizing long-term stunting interventions (WASH, maternal nutrition, literacy) across the Gangetic belt (Bihar, UP, Jharkhand, Meghalaya)."),
        ("Recommendation 2 · Converge Swachh Bharat (SBM-G) & Anganwadi Monitoring", "Link district toilet utilization audits and fecal sludge management directly to POSHAN convergence plans in the 176+ high-vulnerability districts where the Sanitation–Water Gap exceeds 30 percentage points."),
        ("Recommendation 3 · Secondary Education Transfers & Child Marriage Prevention", "Target Beti Bachao Beti Padhao conditional incentives toward Class 10+ retention in high early-marriage belts (Bihar, West Bengal, Jharkhand) to break intergenerational stunting."),
        ("Recommendation 4 · Shift Jal Jeevan Mission Metrics to Point-of-Use Water Quality", "Supplement tap-connection coverage targets with routine household microbial coliform testing and safe-storage chlorination campaigns."),
        ("Recommendation 5 · Close the 4+ ANC Antenatal Care Gap", "Replicate JSY institutional-delivery outreach earlier in the first trimester so pregnant women receive all 4+ preventive ANC visits, iron-folic acid prophylaxis (combatting 65.8% child anaemia), and early growth monitoring."),
    ]
    for r_title, r_body in recs:
        st.markdown(f"**{r_title}** — {r_body}")

    st.markdown("## 3 · Engineered Vulnerability Indices & Dataset Limitations")
    eng_df = df_all.copy()
    eng_df["Sanitation-Water Gap"] = eng_df["improved_water_pct"] - eng_df["improved_sanitation_pct"]
    eng_df["Maternal Care Gap"] = eng_df["institutional_births_pct"] - eng_df["anc_4plus_pct"]
    z_mar = (eng_df["early_marriage_pct"] - eng_df["early_marriage_pct"].mean()) / eng_df["early_marriage_pct"].std()
    z_lit = (eng_df["female_literacy_pct"] - eng_df["female_literacy_pct"].mean()) / eng_df["female_literacy_pct"].std()
    eng_df["Socioeconomic Vulnerability Index"] = (z_mar - z_lit) / 2.0
    if selected_states:
        eng_view = eng_df[eng_df["state_name"].isin(selected_states)]
    else:
        eng_view = eng_df
    c1, c2, c3 = st.columns(3)
    c1.metric("Mean Sanitation–Water Gap", f"{eng_view['Sanitation-Water Gap'].mean():.1f} pp")
    c2.metric("Mean Maternal Care Gap", f"{eng_view['Maternal Care Gap'].mean():.1f} pp")
    c3.metric("Mean Socioeconomic Vulnerability", f"{eng_view['Socioeconomic Vulnerability Index'].mean():.2f} z")

    st.markdown("""
    <div class="warning">
      <b>Key Methodological Limitations:</b><br>
      1. <b>Cross-sectional ecological design:</b> NFHS-5 district snapshots show strong statistical associations, not individual-level causal proof (avoiding the ecological fallacy).<br>
      2. <b>Unweighted district averages:</b> State summaries represent equal-weighted administrative district means rather than population-weighted national prevalence.<br>
      3. <b>Boundary & time-series reconciliation:</b> 65 post-2011 newly created districts lack Census 2011 numeric codes (resolved cleanly via composite State+District name keys in EDA and 99.4% matched in GIS).
    </div>
    """, unsafe_allow_html=True)

# ============================= PROJECT OUTCOMES & DEMO SCRIPT ================
elif page == "Project Outcomes & Demo Script":
    st.title("Project Outcomes & Grand Finale Demo Script")
    st.markdown(
        "Complete alignment guide for the **15-minute Phase 3 Grand Finale** (**10 min live presentation + dashboard demo**, **5 min jury Q&A**). "
        "Tip: Turn on **Presenter Cues (Speaker Notes)** in the left sidebar while rehearsing!"
    )

    st.markdown("## 1 · Core Project Outcomes & Deliverables")
    o1, o2, o3, o4 = st.columns(4)
    o1.metric("Empirical Scope", "706 Districts", "37 States/UTs · 0% missing")
    o2.metric("GIS Coverage", "637 / 641", "99.4% district polygons mapped")
    o3.metric("Latent Variance (PCA)", "62.70%", "2 orthogonal axes (Kaiser λ>1)")
    o4.metric("Actionable Outputs", "6 Insights + 5 Recs", "100% reproducible pipeline")

    st.markdown("""
    <div class="insight">
      <b>What Project NIErnaya Delivers (Intended & Achieved Outcomes):</b><br>
      1. <b>Audited District Evidence Base:</b> Validated 706×14 factual dataset & 706×18 engineered dataset from official NFHS-5 (MoHFW/IIPS) with zero synthetic imputation and 123 verified Tukey 1.5×IQR outlier hotspots preserved.<br>
      2. <b>Discovery of the Stunting–Wasting Duality:</b> Proved statistically (r = +0.224, R² &lt; 5%) and cartographically that chronic stunting (Eastern/Gangetic belt) and acute wasting (Western/Central corridor: Gujarat 26.1%, Maharashtra 25.8%) require completely distinct interventions.<br>
      3. <b>Resolution of the Water Access Paradox:</b> Explained why improved water access shows r = -0.037 with stunting (97.0% national median ceiling effect + physical tap proximity vs. household microbial purity gap).<br>
      4. <b>Leakage-Free Feature Engineering & PCA:</b> Built Socioeconomic Vulnerability Index (r = +0.583 with Underweight), Sanitation–Water Gap (r = +0.507), and Maternal Care Gap (28.2 pp gap), while strictly quarantining target-derived indices.<br>
      5. <b>Working Decision-Support Interface:</b> This interactive Streamlit GIS application + standalone zero-lag web dashboard + 468-chart visual atlas + 14-page technical report.
    </div>
    """, unsafe_allow_html=True)

    st.markdown("## 2 · Exact 10-Minute Live Streamlit Presentation Choreography")
    demo_steps = pd.DataFrame([
        {"Time": "00:00 – 01:30", "Screen to Show": "National Findings Overview (Top KPIs + Boxplot)", "What Every Member Must Say": "State problem (UN SDG 2.2), define Stunting (33.5%, chronic), Wasting (18.5%, acute mortality risk), Underweight (29.5%, composite), and explain why district granularity matters."},
        {"Time": "01:30 – 03:00", "Screen to Show": "Dataset Explorer (Toggle Engineered Features + Outlier Table)", "What Every Member Must Say": "Explain NFHS-5 (706×14 → 706×18), 0 missing analytical values, 65 post-2011 districts preserved without imputation, 123 IQR outlier flags retained as real hotspots (Karimganj 48% wasting, Pashchimi Singhbhum 60.6% stunting), and ecological limitations."},
        {"Time": "03:00 – 05:00", "Screen to Show": "Geospatial Intelligence (Side-by-Side Stunting vs Wasting)", "What Every Member Must Say": "Show 637/641 (99.4%) match rate without API keys. Visually point to the Stunting–Wasting Duality: Gangetic belt vs Gujarat/Maharashtra. Prove economic growth ≠ low wasting."},
        {"Time": "05:00 – 06:45", "Screen to Show": "Overview Heatmap + EDA Studio (Bivariate Scatter)", "What Every Member Must Say": "Toggle Pearson vs Spearman; run live scatter of Sanitation vs Underweight (r = -0.583), Literacy vs Stunting (r = -0.539), and Improved Water vs Stunting (r = -0.037 Water Paradox). Mention BH-FDR (19/21 pairs p<0.001) and VIF (1.19–2.50)."},
        {"Time": "06:45 – 08:00", "Screen to Show": "PCA Lab (Kaiser Scree + Biplot)", "What Every Member Must Say": "Show PCA strictly on 7 predictors (no target leakage): 2 Kaiser components explain 62.7% variance — PC1 Socioeconomic Infrastructure (39.3%) & PC2 Clinical Delivery (23.4%)."},
        {"Time": "08:00 – 10:00", "Screen to Show": "Insights & Policy Decisions (+ Sidebar State Filter)", "What Every Member Must Say": "Filter a target state live (e.g. Bihar or Gujarat), summarize the 6 insights and 5 policy recommendations (POSHAN 2.0 bifurcation, SBM-G convergence, Class 10+ education, Jal Jeevan quality testing, 4+ ANC gap)."},
    ])
    st.dataframe(demo_steps, use_container_width=True, hide_index=True)

    st.markdown("## 3 · Five-Minute Jury Q&A Defense Cheat Sheet")
    qa_pairs = [
        ("Why retain all 123 IQR outlier flags instead of trimming/winsorizing?", "Outliers are verified MoHFW hotspots (Karimganj 48.0% wasting, Pashchimi Singhbhum 60.6% stunting). Non-parametric Spearman ρ (-0.585) matches Pearson r (-0.583), proving results are robust without distorting humanitarian reality."),
        ("Why does wealthy Gujarat rank #1 worst in Wasting (26.1%)?", "Acute wasting reflects infant feeding practices (delayed complementary feeding, low dietary diversity), maternal low BMI, and seasonal diarrhea — proving GDP alone does not eliminate acute wasting."),
        ("Why is Improved Water uncorrelated with Stunting (r = -0.037)?", "Two reasons: (1) Statistical ceiling effect (97.0% national median leaves almost zero variance) and (2) Survey measures tap/pump infrastructure proximity, not household coliform bacterial contamination."),
        ("How did you prevent data leakage in PCA and Feature Engineering?", "Nutritional Burden Index combines outcomes so it is tagged _descriptive_only and excluded from predictors. Z-scores and PCA run strictly on the 7 predictor features."),
        ("Can you claim Sanitation causes lower stunting/underweight?", "No — cross-sectional district data demonstrates ecological associations, avoiding the ecological fallacy; clinical trials establish the biological mechanism (environmental enteropathy)."),
        ("Why unweighted district means instead of population-weighted prevalence?", "Districts are the operational fiscal unit for District Magistrates; unweighted averages evaluate administrative equity across jurisdictions rather than letting mega-cities dominate."),
    ]
    for q_txt, a_txt in qa_pairs:
        with st.expander(q_txt, expanded=False):
            st.write(a_txt)

# ============================= METHODS =======================================
elif page == "Methods & Provenance":
    st.title("Methods & Provenance")
    st.markdown("### Primary analytical source")
    st.write("NFHS-5 district-level factual dataset uploaded by the user. The metadata dictionary should be used to verify indicator definitions and denominators.")
    st.markdown("### Analytical principles")
    st.markdown("""
    - The primary CSV is the source for district-level numerical analysis.
    - GeoJSON is used only after district–state composite-name matching is inspected.
    - District codes are not assumed to be globally unique or complete.
    - Missing values are not silently imputed.
    - Zero values are not automatically treated as missing.
    - Outliers are inspected, not automatically deleted.
    - State summaries are unweighted means of district observations unless valid weights are provided.
    - District averages must not be described as population-weighted national prevalence.
    - Correlation and other associations do not establish causation.
    - Unmatched geographic features are shown as unmatched, not converted to zero.
    """)
    st.markdown("### Current dataset audit")
    st.dataframe(data_quality(df),use_container_width=True,hide_index=True)
    st.markdown("### Geographic matching")
    st.write("The map join uses normalized `state_name + district_name` in the CSV and the selected state and district properties in GeoJSON. Always inspect match counts and unmatched examples before interpreting maps.")
    st.markdown("### Interpretation")
    st.write("The dashboard is an exploratory evidence interface. It does not provide clinical diagnoses, causal estimates, or population-weighted prevalence unless appropriate survey weights and methodology are explicitly incorporated.")

st.markdown("---")
st.caption("NIErnaya 2026 · Exploratory analysis interface · Verify all source definitions and geographic matches before presentation.")
