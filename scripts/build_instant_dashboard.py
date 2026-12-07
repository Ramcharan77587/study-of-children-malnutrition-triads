# -*- coding: utf-8 -*-
"""
build_instant_dashboard.py - Generates an ultra-fast (<0.5s), zero-lag interactive Phase 3 dashboard
for Vercel & offline presentation demos.
Embeds 706 factual + engineered district records, correlation matrices, PCA scores/loadings,
and lazily fetches compressed districts_lite.geojson (~357 KB gzipped) for interactive India choropleth maps.
"""

import json
import pandas as pd
from pathlib import Path

BASE_DIR = Path(r"D:\DAV NIErnaya")

# 1. Load engineered dataset (contains all 10 raw indicators + 4 composite features across 706 districts)
eng_path = BASE_DIR / "02_Analysis_Outputs/06_Final_Data/main_nfhs5_engineered.csv"
raw_path = BASE_DIR / "data/processed/nfhs5_india_district_child_malnutrition_factual.csv"
df = pd.read_csv(eng_path if eng_path.exists() else raw_path)

# 2. Load PCA scores & merge PC1/PC2
pca_scores = pd.read_csv(BASE_DIR / "02_Analysis_Outputs/05_Feature_Engineering_PCA/pca_scores_complete_cases.csv")
df["PC1"] = pca_scores["PC1"].round(3)
df["PC2"] = pca_scores["PC2"].round(3)

# Round numeric columns cleanly to keep payload compact
num_cols = [c for c in df.columns if c not in ("district_name", "state_name", "district_code", "state_code")]
for c in num_cols:
    df[c] = df[c].round(3)

# 3. Load correlation matrices & PCA tables
corr_p = pd.read_csv(BASE_DIR / "02_Analysis_Outputs/02_Main_EDA/pearson_correlation_matrix.csv", index_col=0)
corr_s = pd.read_csv(BASE_DIR / "02_Analysis_Outputs/02_Main_EDA/spearman_correlation_matrix.csv", index_col=0)
pca_var = pd.read_csv(BASE_DIR / "02_Analysis_Outputs/05_Feature_Engineering_PCA/pca_explained_variance.csv")
pca_load = pd.read_csv(BASE_DIR / "02_Analysis_Outputs/05_Feature_Engineering_PCA/pca_loadings.csv", index_col=0)

# Compute exact summary KPIs directly from dataset
def stat_summary(col):
    s = df[col].dropna()
    return {
        "mean": round(float(s.mean()), 2),
        "median": round(float(s.median()), 2),
        "min": round(float(s.min()), 1),
        "max": round(float(s.max()), 1),
        "std": round(float(s.std()), 2),
    }

stats = {
    "stunting": stat_summary("stunting_pct"),
    "wasting": stat_summary("wasting_pct"),
    "underweight": stat_summary("underweight_pct"),
    "anemia": stat_summary("child_anemia_pct"),
}

data_json = df.to_json(orient="records")
corr_p_json = corr_p.round(3).to_json(orient="split")
corr_s_json = corr_s.round(3).to_json(orient="split")
pca_var_json = pca_var.round(4).to_json(orient="records")
pca_load_json = pca_load.round(3).to_json(orient="split")

indicators = [
    {"id": "stunting_pct", "name": "Stunting (%)", "type": "outcome"},
    {"id": "wasting_pct", "name": "Wasting (%)", "type": "outcome"},
    {"id": "underweight_pct", "name": "Underweight (%)", "type": "outcome"},
    {"id": "female_literacy_pct", "name": "Female Literacy (%)", "type": "predictor"},
    {"id": "improved_sanitation_pct", "name": "Improved Sanitation (%)", "type": "predictor"},
    {"id": "improved_water_pct", "name": "Improved Water (%)", "type": "predictor"},
    {"id": "anc_4plus_pct", "name": "4+ ANC Visits (%)", "type": "predictor"},
    {"id": "child_anemia_pct", "name": "Child Anaemia (%)", "type": "predictor"},
    {"id": "early_marriage_pct", "name": "Early Marriage (%)", "type": "predictor"},
    {"id": "institutional_births_pct", "name": "Institutional Births (%)", "type": "predictor"},
    {"id": "socioeconomic_vulnerability_index", "name": "Socioeconomic Vulnerability Index (z)", "type": "engineered"},
    {"id": "sanitation_water_gap", "name": "Sanitation–Water Gap (pp)", "type": "engineered"},
    {"id": "maternal_care_gap", "name": "Maternal Care Gap (pp)", "type": "engineered"},
]
indicators_json = json.dumps(indicators)

html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>NIErnaya | Child Nutrition Intelligence Dashboard</title>
  <link rel="icon" href="data:image/svg+xml,<svg xmlns=%22http://www.w3.org/2000/svg%22 viewBox=%220%22%20width=%22100%22%20height=%22100%22><text y=%22.9em%22 font-size=%2290%22>🇮🇳</text></svg>">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=DM+Sans:ital,wght@0,400;0,500;0,600;0,700;1,400&family=Manrope:wght@600;700;800&family=JetBrains+Mono:wght@400;600&display=swap" rel="stylesheet">
  <script src="https://cdn.plot.ly/plotly-2.35.2.min.js"></script>
  <style>
    :root {{
      --bg-dark: #08111f;
      --bg-sidebar: #0d1929;
      --bg-card: #10243a;
      --border: #23344b;
      --border-focus: #0ea5e9;
      --primary: #0ea5e9;
      --primary-hover: #38bdf8;
      --teal: #14b8a6;
      --amber: #f59e0b;
      --crimson: #ef4444;
      --text-main: #f8fafc;
      --text-muted: #94a3b8;
      --text-dim: #64748b;
    }}
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{
      background-color: var(--bg-dark);
      color: var(--text-main);
      font-family: 'DM Sans', -apple-system, BlinkMacSystemFont, sans-serif;
      line-height: 1.5;
      display: flex;
      min-height: 100vh;
      overflow-x: hidden;
    }}
    aside {{
      width: 275px;
      background: var(--bg-sidebar);
      border-right: 1px solid var(--border);
      display: flex;
      flex-direction: column;
      flex-shrink: 0;
      position: sticky;
      top: 0;
      height: 100vh;
      overflow-y: auto;
      z-index: 50;
    }}
    .sidebar-header {{
      padding: 20px 18px 16px 18px;
      border-bottom: 1px solid var(--border);
    }}
    .brand {{ display: flex; align-items: center; gap: 11px; }}
    .brand-icon {{ font-size: 26px; }}
    .brand-title {{
      font-family: 'Manrope', sans-serif;
      font-size: 1.25rem;
      font-weight: 800;
      color: #fff;
      letter-spacing: -0.02em;
    }}
    .brand-badge {{
      display: inline-block;
      font-size: 0.66rem;
      background: rgba(14, 165, 233, 0.15);
      color: var(--primary-hover);
      border: 1px solid rgba(14, 165, 233, 0.35);
      padding: 2px 7px;
      border-radius: 9999px;
      font-weight: 600;
      margin-top: 3px;
      text-transform: uppercase;
      letter-spacing: 0.04em;
    }}
    .nav-list {{ list-style: none; padding: 14px 10px; flex: 1; }}
    .nav-item {{ margin-bottom: 4px; }}
    .nav-link {{
      display: flex;
      align-items: center;
      gap: 10px;
      padding: 9px 13px;
      border-radius: 8px;
      color: var(--text-muted);
      text-decoration: none;
      font-size: 0.9rem;
      font-weight: 500;
      cursor: pointer;
      transition: all 0.15s ease;
    }}
    .nav-link:hover {{ background: rgba(255, 255, 255, 0.04); color: var(--text-main); }}
    .nav-link.active {{
      background: rgba(14, 165, 233, 0.15);
      color: var(--primary-hover);
      border-left: 3px solid var(--primary);
      font-weight: 600;
    }}
    .sidebar-filter {{
      padding: 12px 14px;
      border-top: 1px solid var(--border);
      background: rgba(8, 17, 31, 0.45);
    }}
    .sidebar-filter label {{
      display: block;
      font-size: 0.72rem;
      text-transform: uppercase;
      letter-spacing: 0.05em;
      color: var(--text-muted);
      margin-bottom: 6px;
      font-weight: 600;
    }}
    .sidebar-stats {{
      padding: 14px 16px;
      border-top: 1px solid var(--border);
      background: rgba(0, 0, 0, 0.18);
      font-size: 0.78rem;
    }}
    .stat-pill {{ display: flex; justify-content: space-between; margin-bottom: 5px; color: var(--text-dim); }}
    .stat-pill strong {{ color: var(--text-muted); }}
    main {{ flex: 1; display: flex; flex-direction: column; min-width: 0; background: var(--bg-dark); }}
    header {{
      padding: 13px 26px;
      background: rgba(8, 17, 31, 0.92);
      backdrop-filter: blur(10px);
      border-bottom: 1px solid var(--border);
      display: flex;
      justify-content: space-between;
      align-items: center;
      flex-wrap: wrap;
      gap: 10px;
      position: sticky;
      top: 0;
      z-index: 40;
    }}
    .header-left {{ display: flex; align-items: center; gap: 12px; flex-wrap: wrap; }}
    .header-title {{ font-family: 'Manrope', sans-serif; font-size: 1.12rem; font-weight: 700; }}
    .badge-instant {{
      background: rgba(20, 184, 166, 0.15);
      color: var(--teal);
      border: 1px solid rgba(20, 184, 166, 0.3);
      padding: 3px 9px;
      border-radius: 9999px;
      font-size: 0.72rem;
      font-weight: 600;
    }}
    .badge-scope {{
      background: rgba(14, 165, 233, 0.15);
      color: #7dd3fc;
      border: 1px solid rgba(14, 165, 233, 0.3);
      padding: 3px 9px;
      border-radius: 9999px;
      font-size: 0.72rem;
      font-weight: 600;
    }}
    .btn {{
      display: inline-flex;
      align-items: center;
      gap: 6px;
      padding: 7px 13px;
      border-radius: 6px;
      font-size: 0.82rem;
      font-weight: 600;
      text-decoration: none;
      cursor: pointer;
      border: 1px solid transparent;
      transition: all 0.15s ease;
    }}
    .btn-primary {{ background: var(--primary); color: #fff; }}
    .btn-primary:hover {{ background: var(--primary-hover); }}
    .btn-secondary {{ background: rgba(255, 255, 255, 0.05); color: var(--text-muted); border-color: var(--border); }}
    .btn-secondary:hover {{ background: rgba(255, 255, 255, 0.09); color: var(--text-main); }}
    .content {{ padding: 24px 28px; flex: 1; max-width: 1440px; margin: 0 auto; width: 100%; }}
    .tab-pane {{ display: none; animation: fadeIn 0.2s ease-in-out; }}
    .tab-pane.active {{ display: block; }}
    @keyframes fadeIn {{ from {{ opacity: 0; transform: translateY(4px); }} to {{ opacity: 1; transform: translateY(0); }} }}
    .kpi-grid {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(215px, 1fr));
      gap: 14px;
      margin-bottom: 20px;
    }}
    .kpi-card {{
      background: var(--bg-card);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 16px 18px;
      transition: border-color 0.2s ease;
    }}
    .kpi-card:hover {{ border-color: #334d6e; }}
    .kpi-label {{ font-size: 0.76rem; color: var(--text-muted); text-transform: uppercase; letter-spacing: 0.05em; margin-bottom: 5px; }}
    .kpi-value {{ font-family: 'Manrope', sans-serif; font-size: 1.75rem; font-weight: 800; color: #fff; line-height: 1.1; }}
    .kpi-sub {{ font-size: 0.76rem; color: var(--text-dim); margin-top: 5px; }}
    .card {{
      background: var(--bg-card);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 20px;
      margin-bottom: 20px;
    }}
    .card-header {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      flex-wrap: wrap;
      gap: 10px;
      margin-bottom: 16px;
      padding-bottom: 10px;
      border-bottom: 1px solid var(--border);
    }}
    .card-title {{ font-family: 'Manrope', sans-serif; font-size: 1.06rem; font-weight: 700; color: #fff; }}
    select, input {{
      background: #08111f;
      border: 1px solid var(--border);
      color: #fff;
      padding: 7px 11px;
      border-radius: 6px;
      font-size: 0.85rem;
      font-family: inherit;
      outline: none;
    }}
    select:focus, input:focus {{ border-color: var(--border-focus); }}
    .table-container {{ overflow-x: auto; max-height: 540px; border: 1px solid var(--border); border-radius: 8px; }}
    table {{ width: 100%; border-collapse: collapse; font-size: 0.84rem; text-align: left; }}
    thead th {{
      background: #0d1b2d;
      color: var(--text-muted);
      padding: 10px 12px;
      font-weight: 600;
      position: sticky;
      top: 0;
      z-index: 10;
      border-bottom: 1px solid var(--border);
    }}
    tbody td {{ padding: 8px 12px; border-bottom: 1px solid rgba(35, 52, 75, 0.4); color: var(--text-main); }}
    tbody tr:hover {{ background: rgba(255, 255, 255, 0.03); }}
    .badge-val {{
      display: inline-block;
      padding: 2px 7px;
      border-radius: 4px;
      font-weight: 600;
      font-size: 0.78rem;
      font-family: 'JetBrains Mono', monospace;
    }}
    .val-high {{ background: rgba(239, 68, 68, 0.2); color: #fca5a5; }}
    .val-med {{ background: rgba(245, 158, 11, 0.2); color: #fde68a; }}
    .val-low {{ background: rgba(20, 184, 166, 0.2); color: #99f6e4; }}
    .grid-2 {{ display: grid; grid-template-columns: 1fr 1fr; gap: 18px; }}
    .insight-box {{
      background: #0b1b2e;
      border: 1px solid #243c5a;
      border-left: 4px solid var(--teal);
      border-radius: 8px;
      padding: 14px 16px;
      margin-bottom: 12px;
    }}
    .insight-box h4 {{ color: #7dd3fc; font-size: 0.96rem; margin-bottom: 5px; font-family: 'Manrope', sans-serif; }}
    .insight-box p {{ color: #cbd5e1; font-size: 0.86rem; line-height: 1.55; }}
    .rec-box {{
      background: #0d2133;
      border: 1px solid #1e425e;
      border-left: 4px solid var(--primary);
      border-radius: 8px;
      padding: 14px 16px;
      margin-bottom: 12px;
    }}
    .rec-box h4 {{ color: #38bdf8; font-size: 0.96rem; margin-bottom: 4px; font-family: 'Manrope', sans-serif; }}
    .rec-box p {{ color: #cbd5e1; font-size: 0.86rem; line-height: 1.55; }}
    .warn-box {{
      background: #2b2215;
      border: 1px solid #6b4f23;
      border-left: 4px solid var(--amber);
      border-radius: 8px;
      padding: 14px 16px;
      font-size: 0.85rem;
      color: #fde68a;
    }}
    .mobile-nav {{ display: none; }}
    @media (max-width: 960px) {{
      aside {{ display: none; }}
      .grid-2 {{ grid-template-columns: 1fr; }}
      .mobile-nav {{ display: flex; gap: 8px; flex-wrap: wrap; padding: 10px 18px; background: var(--bg-sidebar); border-bottom: 1px solid var(--border); }}
    }}
  </style>
</head>
<body>

  <aside>
    <div class="sidebar-header">
      <div class="brand">
        <span class="brand-icon">🇮🇳</span>
        <div>
          <div class="brand-title">NIErnaya</div>
          <span class="brand-badge">Phase 3 Live Suite</span>
        </div>
      </div>
    </div>

    <ul class="nav-list">
      <li class="nav-item"><a class="nav-link active" onclick="showTab('overview')"><span>📊</span> National Overview</a></li>
      <li class="nav-item"><a class="nav-link" onclick="showTab('geo')"><span>🗺️</span> Geospatial Duality Map</a></li>
      <li class="nav-item"><a class="nav-link" onclick="showTab('explorer')"><span>🔍</span> District Explorer</a></li>
      <li class="nav-item"><a class="nav-link" onclick="showTab('eda')"><span>📈</span> EDA & Outliers Studio</a></li>
      <li class="nav-item"><a class="nav-link" onclick="showTab('correlations')"><span>🔥</span> Correlation Heatmap</a></li>
      <li class="nav-item"><a class="nav-link" onclick="showTab('pca')"><span>🧬</span> PCA & Feature Lab</a></li>
      <li class="nav-item"><a class="nav-link" onclick="showTab('states')"><span>🏛️</span> State Deep-Dive</a></li>
      <li class="nav-item"><a class="nav-link" onclick="showTab('insights')"><span>💡</span> Insights & Decisions</a></li>
    </ul>

    <div class="sidebar-filter">
      <label for="global-state-filter">Global State / UT Filter</label>
      <select id="global-state-filter" style="width:100%;" onchange="onGlobalStateChange()">
        <option value="ALL">All India (706 Districts)</option>
      </select>
    </div>

    <div class="sidebar-stats">
      <div class="stat-pill"><span>Districts:</span> <strong>706 Factual</strong></div>
      <div class="stat-pill"><span>GIS Match Rate:</span> <strong>637 / 641 (99.4%)</strong></div>
      <div class="stat-pill"><span>Missing Values:</span> <strong>0% (Analytical)</strong></div>
      <div class="stat-pill"><span>PCA Variance:</span> <strong>62.7% (2 Axes)</strong></div>
      <div style="margin-top: 8px; font-size: 0.7rem; color: #475569;">MoHFW / IIPS NFHS-5 (2019–21)</div>
    </div>
  </aside>

  <main>
    <header>
      <div class="header-left">
        <h1 class="header-title" id="page-title">National Findings Overview</h1>
        <span class="badge-instant">⚡ Live Interactive Dashboard</span>
        <span class="badge-scope" id="scope-badge">All India · 706 Districts</span>
      </div>
      <div style="display: flex; gap: 8px; align-items: center;">
        <a href="https://github.com/Ramcharan77587/study-of-children-malnutrition-triads" target="_blank" class="btn btn-secondary">
          <span>🐙</span> GitHub Repo
        </a>
      </div>
    </header>

    <!-- Mobile quick nav -->
    <div class="mobile-nav">
      <button class="btn btn-secondary" onclick="showTab('overview')">Overview</button>
      <button class="btn btn-secondary" onclick="showTab('geo')">Map</button>
      <button class="btn btn-secondary" onclick="showTab('explorer')">Explorer</button>
      <button class="btn btn-secondary" onclick="showTab('eda')">EDA</button>
      <button class="btn btn-secondary" onclick="showTab('correlations')">Heatmap</button>
      <button class="btn btn-secondary" onclick="showTab('pca')">PCA</button>
      <button class="btn btn-secondary" onclick="showTab('insights')">Insights</button>
    </div>

    <div class="content">

      <!-- ==================== TAB 1: OVERVIEW ==================== -->
      <div id="tab-overview" class="tab-pane active">
        <div class="kpi-grid" id="overview-scope-kpis">
          <div class="kpi-card">
            <div class="kpi-label">Active District Scope</div>
            <div class="kpi-value" id="kpi-n-districts">706</div>
            <div class="kpi-sub">Factual NFHS-5 records (0% missing)</div>
          </div>
          <div class="kpi-card">
            <div class="kpi-label">States / UTs Covered</div>
            <div class="kpi-value" id="kpi-n-states">37</div>
            <div class="kpi-sub">Admin units in active filter</div>
          </div>
          <div class="kpi-card">
            <div class="kpi-label">Socioeconomic Risk (SVI)</div>
            <div class="kpi-value" id="kpi-mean-svi">0.00 z</div>
            <div class="kpi-sub">Mean composite vulnerability</div>
          </div>
          <div class="kpi-card">
            <div class="kpi-label">Sanitation–Water Gap</div>
            <div class="kpi-value" id="kpi-mean-swgap">21.8 pp</div>
            <div class="kpi-sub">Water% minus Sanitation%</div>
          </div>
        </div>

        <div class="kpi-grid">
          <div class="kpi-card" style="border-left: 4px solid var(--crimson);">
            <div class="kpi-label">Stunting (HAZ &lt; -2 SD)</div>
            <div class="kpi-value" style="color: #fca5a5;" id="kpi-stunting">{stats['stunting']['mean']}%</div>
            <div class="kpi-sub" id="kpi-stunting-sub">Median: {stats['stunting']['median']}% · Range: {stats['stunting']['min']}%–{stats['stunting']['max']}%</div>
          </div>
          <div class="kpi-card" style="border-left: 4px solid var(--amber);">
            <div class="kpi-label">Wasting (WHZ &lt; -2 SD)</div>
            <div class="kpi-value" style="color: #fde68a;" id="kpi-wasting">{stats['wasting']['mean']}%</div>
            <div class="kpi-sub" id="kpi-wasting-sub">Median: {stats['wasting']['median']}% · Range: {stats['wasting']['min']}%–{stats['wasting']['max']}%</div>
          </div>
          <div class="kpi-card" style="border-left: 4px solid var(--teal);">
            <div class="kpi-label">Underweight (WAZ &lt; -2 SD)</div>
            <div class="kpi-value" style="color: #99f6e4;" id="kpi-underweight">{stats['underweight']['mean']}%</div>
            <div class="kpi-sub" id="kpi-underweight-sub">Median: {stats['underweight']['median']}% · Range: {stats['underweight']['min']}%–{stats['underweight']['max']}%</div>
          </div>
          <div class="kpi-card" style="border-left: 4px solid #a855f7;">
            <div class="kpi-label">Child Anaemia (Hb &lt; 11.0 g/dl)</div>
            <div class="kpi-value" style="color: #d8b4fe;" id="kpi-anemia">{stats['anemia']['mean']}%</div>
            <div class="kpi-sub" id="kpi-anemia-sub">Median: {stats['anemia']['median']}% · Range: {stats['anemia']['min']}%–{stats['anemia']['max']}%</div>
          </div>
        </div>

        <div class="card">
          <div class="card-header">
            <div class="card-title">Distribution of the Child Malnutrition Triad (Unweighted District Records)</div>
            <span style="font-size:0.8rem; color:var(--text-muted);">Boxplots show median, IQR, and high-burden outlier districts</span>
          </div>
          <div id="chart-triad-box" style="height: 360px;"></div>
        </div>

        <div class="card">
          <div class="card-header">
            <div class="card-title">State-Level Disparities — Unweighted District Means</div>
            <select id="select-ranking-indicator" onchange="renderStateRankings()">
              <option value="stunting_pct">Stunting (%)</option>
              <option value="wasting_pct">Wasting (%)</option>
              <option value="underweight_pct">Underweight (%)</option>
              <option value="early_marriage_pct">Early Marriage (%)</option>
              <option value="improved_sanitation_pct">Improved Sanitation (%)</option>
              <option value="female_literacy_pct">Female Literacy (%)</option>
            </select>
          </div>
          <div id="chart-state-ranks" style="height: 490px;"></div>
        </div>
      </div>

      <!-- ==================== TAB 2: GEOSPATIAL DUALITY MAP ==================== -->
      <div id="tab-geo" class="tab-pane">
        <div class="card">
          <div class="card-header">
            <div>
              <div class="card-title">Geospatial Intelligence — District Choropleth Map (637 / 641 Districts · 99.4% Coverage)</div>
              <div style="font-size:0.78rem; color:var(--text-muted); margin-top:2px;">
                Zero API key required · Direct name matching (588) + Census code fallback (49)
              </div>
            </div>
            <div style="display:flex; gap:10px; flex-wrap:wrap; align-items:center;">
              <select id="select-map-mode" onchange="renderGeoMaps()">
                <option value="duality">Side-by-Side: Stunting vs. Wasting Duality</option>
                <option value="single">Single Indicator Choropleth</option>
              </select>
              <select id="select-map-indicator" onchange="renderGeoMaps()" style="display:none;">
                <option value="stunting_pct">Stunting (%)</option>
                <option value="wasting_pct">Wasting (%)</option>
                <option value="underweight_pct">Underweight (%)</option>
                <option value="female_literacy_pct">Female Literacy (%)</option>
                <option value="improved_sanitation_pct">Improved Sanitation (%)</option>
                <option value="improved_water_pct">Improved Water (%)</option>
                <option value="early_marriage_pct">Early Marriage (%)</option>
                <option value="child_anemia_pct">Child Anaemia (%)</option>
                <option value="anc_4plus_pct">4+ ANC Visits (%)</option>
                <option value="institutional_births_pct">Institutional Births (%)</option>
              </select>
            </div>
          </div>

          <div id="geo-loading-banner" style="padding:24px; text-align:center; color:var(--primary-hover);">
            Loading district boundary polygons (357 KB compressed)...
          </div>

          <div id="geo-duality-container" class="grid-2" style="display:none;">
            <div>
              <h4 style="text-align:center; color:#fca5a5; margin-bottom:6px; font-family:'Manrope',sans-serif;">
                Chronic Stunting (%) — Gangetic & Eastern Concentration
              </h4>
              <div id="map-stunting" style="height: 520px;"></div>
            </div>
            <div>
              <h4 style="text-align:center; color:#fde68a; margin-bottom:6px; font-family:'Manrope',sans-serif;">
                Acute Wasting (%) — Western & Central Corridor
              </h4>
              <div id="map-wasting" style="height: 520px;"></div>
            </div>
          </div>

          <div id="geo-single-container" style="display:none;">
            <div id="map-single" style="height: 580px;"></div>
          </div>

          <div class="insight-box" style="margin-top:16px;">
            <h4>Key Spatial Discovery: The Stunting–Wasting Duality (r = +0.224)</h4>
            <p>
              Stunting clusters tightly across Bihar, Uttar Pradesh, Jharkhand, and Meghalaya, whereas acute wasting spikes across Gujarat, Maharashtra, and Karnataka. Sharing less than 5% common variance ($R^2 \approx 0.05$), these two conditions require separate regional interventions.
            </p>
          </div>
        </div>
      </div>

      <!-- ==================== TAB 3: DISTRICT EXPLORER ==================== -->
      <div id="tab-explorer" class="tab-pane">
        <div class="card">
          <div class="card-header">
            <div class="card-title">Interactive District Microdata Explorer (706 Factual & Engineered Records)</div>
            <button class="btn btn-secondary" onclick="exportFilteredCSV()">📥 Export Filtered CSV</button>
          </div>
          <div style="display:flex; gap:12px; margin-bottom:16px; flex-wrap:wrap;">
            <input type="text" id="input-search" placeholder="🔍 Search district or state..." style="flex:1; min-width:220px;" oninput="applyFilters()">
            <select id="select-state-filter" onchange="applyFilters()">
              <option value="ALL">All States / UTs (37)</option>
            </select>
            <select id="select-sort-col" onchange="applyFilters()">
              <option value="stunting_pct">Sort by Stunting (Desc)</option>
              <option value="wasting_pct">Sort by Wasting (Desc)</option>
              <option value="underweight_pct">Sort by Underweight (Desc)</option>
              <option value="socioeconomic_vulnerability_index">Sort by Socioeconomic Vulnerability (Desc)</option>
              <option value="sanitation_water_gap">Sort by Sanitation–Water Gap (Desc)</option>
              <option value="female_literacy_pct">Sort by Female Literacy (Asc)</option>
              <option value="improved_sanitation_pct">Sort by Sanitation (Asc)</option>
              <option value="district_name">Sort by District Name</option>
            </select>
          </div>
          <div class="table-container">
            <table>
              <thead>
                <tr>
                  <th>#</th>
                  <th>District</th>
                  <th>State / UT</th>
                  <th>Stunting</th>
                  <th>Wasting</th>
                  <th>Underweight</th>
                  <th>Literacy</th>
                  <th>Sanitation</th>
                  <th>Early Marriage</th>
                  <th>SW Gap</th>
                  <th>SVI (z)</th>
                </tr>
              </thead>
              <tbody id="table-body"></tbody>
            </table>
          </div>
          <div style="display:flex; justify-content:space-between; align-items:center; margin-top:12px; font-size:0.84rem; color:var(--text-muted);">
            <div id="table-record-count">Showing 0 of 706 districts</div>
            <div style="display:flex; gap:8px;">
              <button class="btn btn-secondary" onclick="prevPage()">Previous</button>
              <span id="page-indicator" style="padding:6px 10px; font-weight:600;">Page 1</span>
              <button class="btn btn-secondary" onclick="nextPage()">Next</button>
            </div>
          </div>
        </div>
      </div>

      <!-- ==================== TAB 4: EDA & OUTLIERS STUDIO ==================== -->
      <div id="tab-eda" class="tab-pane">
        <div class="card">
          <div class="card-header">
            <div class="card-title">Bivariate Scatter & OLS Regression Studio</div>
            <div style="display:flex; gap:10px; flex-wrap:wrap;">
              <select id="select-x-ind" onchange="renderScatterPlot()"></select>
              <span style="color:var(--text-dim); line-height:2.2;">vs</span>
              <select id="select-y-ind" onchange="renderScatterPlot()"></select>
            </div>
          </div>
          <div id="chart-scatter" style="height: 460px;"></div>
          <div id="scatter-stats" style="margin-top:12px; padding:12px 16px; background:#08111f; border-radius:8px; font-size:0.86rem; display:flex; justify-content:space-around; flex-wrap:wrap; gap:10px;"></div>
        </div>

        <div class="grid-2">
          <div class="card">
            <div class="card-header">
              <div class="card-title">Distribution Histogram</div>
              <select id="select-hist-ind" onchange="renderHistogram()"></select>
            </div>
            <div id="chart-histogram" style="height: 330px;"></div>
          </div>
          <div class="card">
            <div class="card-header">
              <div class="card-title">Outlier Audit & Extreme Hotspot Districts (Retained)</div>
            </div>
            <p style="font-size:0.84rem; color:var(--text-muted); margin-bottom:10px;">
              Tukey 1.5 × IQR screening flagged 123 extreme values across 10 variables. <b>100% were retained</b> because they reflect verified humanitarian crises rather than measurement noise:
            </p>
            <div class="table-container" style="max-height:250px;">
              <table>
                <thead><tr><th>District</th><th>State</th><th>Metric</th><th>Value</th></tr></thead>
                <tbody>
                  <tr><td>Pashchimi Singhbhum</td><td>Jharkhand</td><td>Stunting</td><td><span class="badge-val val-high">60.6%</span></td></tr>
                  <tr><td>Karimganj</td><td>Assam</td><td>Wasting</td><td><span class="badge-val val-high">48.0%</span></td></tr>
                  <tr><td>Pashchimi Singhbhum</td><td>Jharkhand</td><td>Underweight</td><td><span class="badge-val val-high">62.4%</span></td></tr>
                  <tr><td>Murshidabad</td><td>West Bengal</td><td>Early Marriage</td><td><span class="badge-val val-high">55.4%</span></td></tr>
                </tbody>
              </table>
            </div>
          </div>
        </div>
      </div>

      <!-- ==================== TAB 5: CORRELATION HEATMAP ==================== -->
      <div id="tab-correlations" class="tab-pane">
        <div class="card">
          <div class="card-header">
            <div class="card-title">Multi-Sectoral Correlation Matrix (10 × 10 Survey Indicators)</div>
            <div style="display:flex; gap:8px;">
              <button class="btn btn-primary" id="btn-corr-pearson" onclick="switchCorr('pearson')">Pearson (r)</button>
              <button class="btn btn-secondary" id="btn-corr-spearman" onclick="switchCorr('spearman')">Spearman (ρ)</button>
            </div>
          </div>
          <div id="chart-heatmap" style="height: 520px;"></div>
          <div style="margin-top:10px; font-size:0.8rem; color:var(--text-dim); text-align:center;">
            * Benjamini–Hochberg FDR correction applied across all 21 predictor–outcome tests; 19/21 pairs remain statistically significant (q &lt; 0.01). VIF range: 1.19–2.50 (no multicollinearity).
          </div>
        </div>
      </div>

      <!-- ==================== TAB 6: PCA & FEATURE LAB ==================== -->
      <div id="tab-pca" class="tab-pane">
        <div class="grid-2">
          <div class="card">
            <div class="card-header"><div class="card-title">PCA Scree Plot (Kaiser Criterion: λ &gt; 1.0)</div></div>
            <div id="chart-scree" style="height: 360px;"></div>
          </div>
          <div class="card">
            <div class="card-header"><div class="card-title">2D PCA Biplot (706 Districts · Colored by Stunting)</div></div>
            <div id="chart-biplot" style="height: 360px;"></div>
          </div>
        </div>
        <div class="card">
          <div class="card-header"><div class="card-title">Engineered Composite Features & Data Leakage Quarantine</div></div>
          <div class="grid-2" style="font-size:0.88rem;">
            <div style="background:#08111f; padding:15px; border-radius:8px;">
              <h4 style="color:#38bdf8; margin-bottom:6px;">PC1: Socioeconomic Infrastructure (39.31%) & SVI</h4>
              <p style="color:var(--text-muted); font-size:0.84rem;">
                Standardized <b>Socioeconomic Vulnerability Index</b> = [z(Early Marriage) − z(Female Literacy)] / 2 achieves <b>r = +0.583</b> with Underweight and <b>+0.550</b> with Stunting.
              </p>
            </div>
            <div style="background:#08111f; padding:15px; border-radius:8px;">
              <h4 style="color:#14b8a6; margin-bottom:6px;">PC2: Clinical Delivery (23.39%) & Leakage Guard</h4>
              <p style="color:var(--text-muted); font-size:0.84rem;">
                <b>Sanitation–Water Gap</b> (r = +0.507 with Underweight) exposes open-defecation contamination near water sources. The target-derived <b>Nutritional Burden Index</b> is quarantined from predictive inputs.
              </p>
            </div>
          </div>
        </div>
      </div>

      <!-- ==================== TAB 7: STATE DEEP-DIVE ==================== -->
      <div id="tab-states" class="tab-pane">
        <div class="card">
          <div class="card-header">
            <div class="card-title">State-Level District Profile Explorer</div>
            <select id="select-deepdive-state" onchange="renderStateDeepDive()"></select>
          </div>
          <div id="state-kpis" class="kpi-grid" style="margin-bottom:16px;"></div>
          <div id="chart-state-districts" style="height: 430px;"></div>
        </div>
      </div>

      <!-- ==================== TAB 8: INSIGHTS & DECISIONS ==================== -->
      <div id="tab-insights" class="tab-pane">
        <div class="card">
          <div class="card-header">
            <div class="card-title">Six Data-Backed Insights & Problem Alignment</div>
          </div>
          <div class="insight-box">
            <h4>1. The Stunting–Wasting Geographic Duality (r = +0.224, R² &lt; 5%)</h4>
            <p>Chronic stunting (mean 33.51%) clusters along the eastern Gangetic plains (Meghalaya 43.0%, Bihar 42.6%, Jharkhand 40.2%), while acute wasting (mean 18.54%) spikes in western industrialized states (Gujarat 26.1%, Maharashtra 25.8%). <b>Decision Relevance:</b> Uniform national policies fail; chronic and acute malnutrition need separate state-specific interventions.</p>
          </div>
          <div class="insight-box">
            <h4>2. Improved Sanitation is the Premier Protective Lever (r = -0.583 Underweight, -0.503 Stunting)</h4>
            <p>Eliminating open defecation reduces fecal-oral enteropathy and improves gut nutrient absorption. Combined with water coverage via the <b>Sanitation–Water Gap</b> (r = +0.507), sanitation shows the strongest single-variable association with lower underweight burden.</p>
          </div>
          <div class="insight-box">
            <h4>3. Female Literacy Shields Child Growth (r = -0.545 Underweight, -0.539 Stunting)</h4>
            <p>Higher maternal literacy empowers dietary diversity, hygiene, and healthcare utilization while suppressing child marriage rates.</p>
          </div>
          <div class="insight-box">
            <h4>4. Early Marriage Propagates Intergenerational Growth Failure (r = +0.481 Underweight)</h4>
            <p>Adolescent mothers (&lt;18 yrs) face elevated risk of low-birthweight infants. Our composite Socioeconomic Vulnerability Index (combining literacy and early marriage) reaches r = +0.583 with Underweight.</p>
          </div>
          <div class="insight-box">
            <h4>5. The "Water Access Paradox" (r = -0.037 with Stunting)</h4>
            <p>Improved drinking water appears uncorrelated due to a <b>statistical ceiling effect</b> (97.0% district median, IQR 7.2%) and <b>measurement decoupling</b>—NFHS counts physical taps/pumps rather than testing point-of-use microbial safety.</p>
          </div>
          <div class="insight-box">
            <h4>6. Orthogonal Latent Axes & Maternal Care Disconnect (PCA = 62.70% Variance)</h4>
            <p>PCA separates district variation into <b>PC1 (39.31%: Socioeconomic Infrastructure)</b> and <b>PC2 (23.39%: Clinical Healthcare Delivery)</b>. Although institutional births average 88.7%, 4+ ANC visits average only 60.5%, exposing a 28.2 pp gap in early preventive care.</p>
          </div>
        </div>

        <div class="card">
          <div class="card-header">
            <div class="card-title">Five Practical Policy & Operational Recommendations</div>
          </div>
          <div class="rec-box">
            <h4>Recommendation 1 · Regionally Bifurcate POSHAN 2.0 Protocols</h4>
            <p>Deploy emergency acute wasting management (CMAM, therapeutic feeding, diarrhea control) across Gujarat, Maharashtra, and northern Karnataka, while focusing chronic stunting investments (WASH, maternal nutrition) in Bihar, UP, Jharkhand, and Meghalaya.</p>
          </div>
          <div class="rec-box">
            <h4>Recommendation 2 · Converge Swachh Bharat (SBM-G) & Anganwadi Nutrition Tracking</h4>
            <p>Prioritize toilet usage verification and fecal sludge management in districts with a Sanitation–Water Gap above 30 percentage points.</p>
          </div>
          <div class="rec-box">
            <h4>Recommendation 3 · Link Conditional Cash Transfers to Girls' Secondary Education (Class 10+)</h4>
            <p>Scale Beti Bachao Beti Padhao educational retention incentives in high early-marriage belts to delay marriage beyond age 18 and break intergenerational stunting.</p>
          </div>
          <div class="rec-box">
            <h4>Recommendation 4 · Upgrade Jal Jeevan Mission to Point-of-Use Microbial Testing</h4>
            <p>Shift monitoring KPIs from tap coverage alone to household coliform testing and safe-storage chlorination.</p>
          </div>
          <div class="rec-box">
            <h4>Recommendation 5 · Close the 4+ Antenatal Care Preventive Gap</h4>
            <p>Incentivize early first-trimester registration and iron-folic acid adherence to address the 65.8% child anaemia baseline before delivery.</p>
          </div>
        </div>

        <div class="warn-box">
          <b>Dataset Provenance, Cleaning & Limitations (Phase 2 -> Phase 3):</b>
          <ul style="margin:6px 0 0 18px;">
            <li><b>Source & Scope:</b> 706 factual district records across 37 States/UTs from NFHS-5 (2019–21, MoHFW/IIPS). Zero synthetic values; 0% missing analytical cells.</li>
            <li><b>Phase 2 Cleaning:</b> Verified [0%, 100%] bounds, 0 duplicate composite keys, preserved 65 post-2011 newly created districts (missing Census 2011 numeric code only), and retained 123 Tukey 1.5×IQR outlier flags as true hotspots.</li>
            <li><b>Limitations:</b> Cross-sectional ecological design (demonstrates association, not individual causality); unweighted district means reflect equal administrative governance units rather than population-weighted national prevalence.</li>
          </ul>
        </div>
      </div>

    </div>
  </main>

  <script>
    const DATA = {data_json};
    const CORR_P = {corr_p_json};
    const CORR_S = {corr_s_json};
    const PCA_VAR = {pca_var_json};
    const PCA_LOAD = {pca_load_json};
    const INDICATORS = {indicators_json};

    let activeStateFilter = 'ALL';
    let currentCorr = 'pearson';
    let filteredData = [...DATA];
    let currentPage = 1;
    const pageSize = 30;
    let geoDataCache = null;

    const PLOT_THEME = {{
      paper_bgcolor: 'rgba(0,0,0,0)',
      plot_bgcolor: 'rgba(0,0,0,0)',
      font: {{ color: '#dce6f2', family: 'DM Sans, sans-serif' }},
      margin: {{ l: 45, r: 20, t: 35, b: 40 }},
    }};

    function getScopedData() {{
      return activeStateFilter === 'ALL' ? DATA : DATA.filter(d => d.state_name === activeStateFilter);
    }}

    window.addEventListener('DOMContentLoaded', () => {{
      populateDropdowns();
      updateOverviewKPIs();
      renderOverview();
      applyFilters();
    }});

    function onGlobalStateChange() {{
      activeStateFilter = document.getElementById('global-state-filter').value;
      const scoped = getScopedData();
      document.getElementById('scope-badge').textContent =
        activeStateFilter === 'ALL' ? `All India · ${{scoped.length}} Districts` : `${{activeStateFilter}} · ${{scoped.length}} Districts`;
      if (activeStateFilter !== 'ALL') {{
        document.getElementById('select-state-filter').value = activeStateFilter;
        document.getElementById('select-deepdive-state').value = activeStateFilter;
      }} else {{
        document.getElementById('select-state-filter').value = 'ALL';
      }}
      updateOverviewKPIs();
      renderOverview();
      applyFilters();
      renderScatterPlot();
      renderHistogram();
      if (document.getElementById('tab-states').classList.contains('active')) renderStateDeepDive();
      if (document.getElementById('tab-geo').classList.contains('active')) renderGeoMaps();
    }}

    function showTab(tabId) {{
      document.querySelectorAll('.tab-pane').forEach(el => el.classList.remove('active'));
      document.querySelectorAll('.nav-link').forEach(el => el.classList.remove('active'));
      const pane = document.getElementById('tab-' + tabId);
      if (pane) pane.classList.add('active');
      const navLink = Array.from(document.querySelectorAll('.nav-link')).find(el => el.getAttribute('onclick').includes("'" + tabId + "'"));
      if (navLink) navLink.classList.add('active');

      const titles = {{
        overview: 'National Findings Overview',
        geo: 'Geospatial Intelligence — Stunting vs. Wasting Duality',
        explorer: 'District Data Explorer',
        eda: 'EDA & Outliers Studio',
        correlations: 'Multi-Sectoral Correlation Matrix',
        pca: 'PCA & Feature Engineering Lab',
        states: 'State-Level Deep-Dive',
        insights: 'Insights & Policy Decisions'
      }};
      document.getElementById('page-title').textContent = titles[tabId] || 'Dashboard';

      if (tabId === 'overview') renderOverview();
      if (tabId === 'geo') loadAndRenderGeo();
      if (tabId === 'eda') {{ renderScatterPlot(); renderHistogram(); }}
      if (tabId === 'correlations') renderHeatmap();
      if (tabId === 'pca') renderPCA();
      if (tabId === 'states') renderStateDeepDive();
    }}

    function populateDropdowns() {{
      const states = Array.from(new Set(DATA.map(d => d.state_name))).sort();
      ['global-state-filter', 'select-state-filter', 'select-deepdive-state'].forEach(id => {{
        const el = document.getElementById(id);
        if (!el) return;
        states.forEach(s => {{
          const opt = document.createElement('option');
          opt.value = s;
          opt.textContent = s;
          el.appendChild(opt);
        }});
      }});
      document.getElementById('select-deepdive-state').value = 'Bihar';

      ['select-x-ind', 'select-y-ind', 'select-hist-ind'].forEach(id => {{
        const el = document.getElementById(id);
        if (!el) return;
        INDICATORS.forEach(ind => {{
          const opt = document.createElement('option');
          opt.value = ind.id;
          opt.textContent = ind.name;
          el.appendChild(opt);
        }});
      }});
      document.getElementById('select-x-ind').value = 'improved_sanitation_pct';
      document.getElementById('select-y-ind').value = 'underweight_pct';
      document.getElementById('select-hist-ind').value = 'stunting_pct';
    }}

    function mean(arr) {{ return arr.length ? arr.reduce((a,b)=>a+b,0)/arr.length : 0; }}
    function median(arr) {{
      if (!arr.length) return 0;
      const s = [...arr].sort((a,b)=>a-b);
      const m = Math.floor(s.length/2);
      return s.length % 2 ? s[m] : (s[m-1]+s[m])/2;
    }}

    function updateOverviewKPIs() {{
      const scoped = getScopedData();
      const statesCount = new Set(scoped.map(d => d.state_name)).size;
      document.getElementById('kpi-n-districts').textContent = scoped.length;
      document.getElementById('kpi-n-states').textContent = statesCount;
      document.getElementById('kpi-mean-svi').textContent = mean(scoped.map(d => d.socioeconomic_vulnerability_index || 0)).toFixed(2) + ' z';
      document.getElementById('kpi-mean-swgap').textContent = mean(scoped.map(d => d.sanitation_water_gap || 0)).toFixed(1) + ' pp';

      const updateCard = (col, valId, subId) => {{
        const arr = scoped.map(d => d[col]);
        document.getElementById(valId).textContent = mean(arr).toFixed(2) + '%';
        document.getElementById(subId).textContent = `Median: ${{median(arr).toFixed(1)}}% · Range: ${{Math.min(...arr).toFixed(1)}}%–${{Math.max(...arr).toFixed(1)}}%`;
      }};
      updateCard('stunting_pct', 'kpi-stunting', 'kpi-stunting-sub');
      updateCard('wasting_pct', 'kpi-wasting', 'kpi-wasting-sub');
      updateCard('underweight_pct', 'kpi-underweight', 'kpi-underweight-sub');
      updateCard('child_anemia_pct', 'kpi-anemia', 'kpi-anemia-sub');
    }}

    function renderOverview() {{
      const scoped = getScopedData();
      const traces = [
        {{ y: scoped.map(d => d.stunting_pct), name: 'Stunting (%)', type: 'box', marker: {{ color: '#ef4444' }}, boxpoints: 'outliers' }},
        {{ y: scoped.map(d => d.wasting_pct), name: 'Wasting (%)', type: 'box', marker: {{ color: '#f59e0b' }}, boxpoints: 'outliers' }},
        {{ y: scoped.map(d => d.underweight_pct), name: 'Underweight (%)', type: 'box', marker: {{ color: '#14b8a6' }}, boxpoints: 'outliers' }},
      ];
      Plotly.newPlot('chart-triad-box', traces, {{
        ...PLOT_THEME,
        yaxis: {{ title: 'Prevalence (%)', gridcolor: '#1e293b' }},
        showlegend: false
      }}, {{ responsive: true, displayModeBar: false }});
      renderStateRankings();
    }}

    function renderStateRankings() {{
      const ind = document.getElementById('select-ranking-indicator').value;
      const stateMap = {{}};
      DATA.forEach(d => {{
        if (!stateMap[d.state_name]) stateMap[d.state_name] = [];
        stateMap[d.state_name].push(d[ind]);
      }});
      const rows = Object.keys(stateMap).map(s => ({{
        state: s,
        avg: mean(stateMap[s])
      }})).sort((a,b) => a.avg - b.avg);

      const trace = {{
        y: rows.map(r => r.state),
        x: rows.map(r => r.avg),
        type: 'bar',
        orientation: 'h',
        marker: {{
          color: rows.map(r => {{
            if (activeStateFilter !== 'ALL' && r.state === activeStateFilter) return '#38bdf8';
            if (ind === 'improved_sanitation_pct' || ind === 'female_literacy_pct') return r.avg < 60 ? '#ef4444' : '#14b8a6';
            return r.avg > 35 ? '#ef4444' : (r.avg > 22 ? '#f59e0b' : '#14b8a6');
          }})
        }}
      }};
      Plotly.newPlot('chart-state-ranks', [trace], {{
        ...PLOT_THEME,
        margin: {{ l: 190, r: 20, t: 10, b: 40 }},
        xaxis: {{ title: 'Unweighted State Mean (%)', gridcolor: '#1e293b' }},
        yaxis: {{ dtick: 1 }}
      }}, {{ responsive: true, displayModeBar: false }});
    }}

    // ==================== GEOSPATIAL CHOROPLETH MAP ====================
    async function loadAndRenderGeo() {{
      if (!geoDataCache) {{
        try {{
          const resp = await fetch('/data/geo/districts_lite.geojson');
          geoDataCache = await resp.json();
          document.getElementById('geo-loading-banner').style.display = 'none';
        }} catch (e) {{
          document.getElementById('geo-loading-banner').innerHTML =
            '<span style="color:#fca5a5;">Could not load GeoJSON from server. Run via Vercel or local HTTP server.</span>';
          return;
        }}
      }}
      renderGeoMaps();
    }}

    function buildChoroplethTrace(ind, title, colorscale, zmin, zmax) {{
      const feats = geoDataCache.features;
      const locs = [];
      const zvals = [];
      const texts = [];
      for (const f of feats) {{
        const p = f.properties;
        const val = p[ind];
        if (val === undefined || val === null) continue;
        if (activeStateFilter !== 'ALL' && p.csv_s !== activeStateFilter && p.s !== activeStateFilter) continue;
        locs.push(f.id);
        zvals.push(val);
        texts.push(`<b>${{p.d}}</b> (${{p.s}})<br>${{title}}: ${{val.toFixed(1)}}%`);
      }}
      return {{
        type: 'choropleth',
        geojson: geoDataCache,
        locations: locs,
        z: zvals,
        featureidkey: 'id',
        text: texts,
        hoverinfo: 'text',
        colorscale: colorscale,
        zmin: zmin,
        zmax: zmax,
        marker: {{ line: {{ color: '#0f172a', width: 0.35 }} }},
        colorbar: {{ title: title, thickness: 12, len: 0.75, tickfont: {{ color: '#cbd5e1' }}, titlefont: {{ color: '#cbd5e1' }} }}
      }};
    }}

    function renderGeoMaps() {{
      if (!geoDataCache) return;
      const mode = document.getElementById('select-map-mode').value;
      const indSel = document.getElementById('select-map-indicator');
      const dualBox = document.getElementById('geo-duality-container');
      const singleBox = document.getElementById('geo-single-container');

      const geoLayout = {{
        paper_bgcolor: 'rgba(0,0,0,0)',
        plot_bgcolor: 'rgba(0,0,0,0)',
        margin: {{ l: 0, r: 0, t: 10, b: 0 }},
        geo: {{
          fitbounds: 'locations',
          visible: false,
          bgcolor: 'rgba(0,0,0,0)',
          projection: {{ type: 'mercator' }}
        }}
      }};

      if (mode === 'duality') {{
        indSel.style.display = 'none';
        dualBox.style.display = 'grid';
        singleBox.style.display = 'none';
        Plotly.newPlot('map-stunting', [buildChoroplethTrace('stunting_pct', 'Stunting (%)', 'YlOrRd', 13, 58)], geoLayout, {{ responsive: true, displayModeBar: false }});
        Plotly.newPlot('map-wasting', [buildChoroplethTrace('wasting_pct', 'Wasting (%)', 'YlOrRd', 6, 36)], geoLayout, {{ responsive: true, displayModeBar: false }});
      }} else {{
        indSel.style.display = 'inline-block';
        dualBox.style.display = 'none';
        singleBox.style.display = 'block';
        const ind = indSel.value;
        const label = indSel.options[indSel.selectedIndex].text;
        const cscale = (ind === 'female_literacy_pct' || ind === 'improved_sanitation_pct' || ind === 'improved_water_pct') ? 'Viridis' : 'YlOrRd';
        const vals = geoDataCache.features.map(f => f.properties[ind]).filter(v => v !== undefined && v !== null);
        Plotly.newPlot('map-single', [buildChoroplethTrace(ind, label, cscale, Math.min(...vals), Math.max(...vals))], geoLayout, {{ responsive: true, displayModeBar: false }});
      }}
    }}

    // ==================== DISTRICT EXPLORER ====================
    function applyFilters() {{
      const q = document.getElementById('input-search').value.toLowerCase().trim();
      const state = document.getElementById('select-state-filter').value;
      const sortCol = document.getElementById('select-sort-col').value;

      filteredData = DATA.filter(d => {{
        const mq = !q || d.district_name.toLowerCase().includes(q) || d.state_name.toLowerCase().includes(q);
        const ms = state === 'ALL' || d.state_name === state;
        return mq && ms;
      }});
      filteredData.sort((a,b) => {{
        if (sortCol === 'district_name') return a.district_name.localeCompare(b.district_name);
        if (sortCol === 'female_literacy_pct' || sortCol === 'improved_sanitation_pct') return a[sortCol] - b[sortCol];
        return b[sortCol] - a[sortCol];
      }});
      currentPage = 1;
      renderTable();
    }}

    function renderTable() {{
      const tbody = document.getElementById('table-body');
      tbody.innerHTML = '';
      const start = (currentPage - 1) * pageSize;
      const end = Math.min(start + pageSize, filteredData.length);
      filteredData.slice(start, end).forEach((d, i) => {{
        const tr = document.createElement('tr');
        tr.innerHTML = `
          <td style="color:var(--text-dim);">${{start + i + 1}}</td>
          <td><strong>${{d.district_name}}</strong></td>
          <td style="color:var(--text-muted);">${{d.state_name}}</td>
          <td><span class="badge-val ${{d.stunting_pct > 35 ? 'val-high' : (d.stunting_pct > 25 ? 'val-med' : 'val-low')}}">${{d.stunting_pct.toFixed(1)}}%</span></td>
          <td><span class="badge-val ${{d.wasting_pct > 22 ? 'val-high' : 'val-med'}}">${{d.wasting_pct.toFixed(1)}}%</span></td>
          <td><span class="badge-val ${{d.underweight_pct > 32 ? 'val-high' : 'val-low'}}">${{d.underweight_pct.toFixed(1)}}%</span></td>
          <td>${{d.female_literacy_pct.toFixed(1)}}%</td>
          <td>${{d.improved_sanitation_pct.toFixed(1)}}%</td>
          <td>${{d.early_marriage_pct.toFixed(1)}}%</td>
          <td>${{(d.sanitation_water_gap || 0).toFixed(1)}} pp</td>
          <td>${{(d.socioeconomic_vulnerability_index || 0).toFixed(2)}}</td>
        `;
        tbody.appendChild(tr);
      }});
      document.getElementById('table-record-count').textContent = `Showing ${{filteredData.length ? start + 1 : 0}}–${{end}} of ${{filteredData.length}} districts`;
      document.getElementById('page-indicator').textContent = `Page ${{currentPage}} of ${{Math.ceil(filteredData.length / pageSize) || 1}}`;
    }}

    function prevPage() {{ if (currentPage > 1) {{ currentPage--; renderTable(); }} }}
    function nextPage() {{ if (currentPage < Math.ceil(filteredData.length / pageSize)) {{ currentPage++; renderTable(); }} }}

    function exportFilteredCSV() {{
      const cols = ['district_name','state_name','stunting_pct','wasting_pct','underweight_pct','female_literacy_pct','improved_sanitation_pct','improved_water_pct','anc_4plus_pct','child_anemia_pct','early_marriage_pct','institutional_births_pct','sanitation_water_gap','maternal_care_gap','socioeconomic_vulnerability_index'];
      let csv = cols.join(',') + '\\n';
      filteredData.forEach(d => {{
        csv += cols.map(c => typeof d[c] === 'string' ? `"${{d[c]}}"` : d[c]).join(',') + '\\n';
      }});
      const a = document.createElement('a');
      a.href = URL.createObjectURL(new Blob([csv], {{ type: 'text/csv' }}));
      a.download = 'niernaya_filtered_districts.csv';
      a.click();
    }}

    // ==================== EDA STUDIO ====================
    function renderScatterPlot() {{
      const scoped = getScopedData();
      const xKey = document.getElementById('select-x-ind').value;
      const yKey = document.getElementById('select-y-ind').value;
      const xVals = scoped.map(d => d[xKey]);
      const yVals = scoped.map(d => d[yKey]);
      const n = xVals.length;
      const xMean = mean(xVals), yMean = mean(yVals);
      let num = 0, den = 0, ssY = 0;
      for (let i=0; i<n; i++) {{
        num += (xVals[i]-xMean)*(yVals[i]-yMean);
        den += (xVals[i]-xMean)**2;
        ssY += (yVals[i]-yMean)**2;
      }}
      const slope = den ? num / den : 0;
      const intercept = yMean - slope * xMean;
      const r = (den && ssY) ? num / Math.sqrt(den * ssY) : 0;
      const xMin = Math.min(...xVals), xMax = Math.max(...xVals);

      Plotly.newPlot('chart-scatter', [
        {{
          x: xVals, y: yVals,
          text: scoped.map(d => `${{d.district_name}} (${{d.state_name}})`),
          mode: 'markers', type: 'scatter',
          marker: {{ color: '#0ea5e9', size: 7, opacity: 0.7 }},
          hovertemplate: '<b>%{{text}}</b><br>' + xKey + ': %{{x:.2f}}<br>' + yKey + ': %{{y:.2f}}<extra></extra>'
        }},
        {{
          x: [xMin, xMax], y: [intercept + slope * xMin, intercept + slope * xMax],
          mode: 'lines', type: 'scatter', line: {{ color: '#ef4444', width: 2.5 }}
        }}
      ], {{
        ...PLOT_THEME, showlegend: false,
        xaxis: {{ title: xKey.replace(/_/g, ' ').toUpperCase(), gridcolor: '#1e293b' }},
        yaxis: {{ title: yKey.replace(/_/g, ' ').toUpperCase(), gridcolor: '#1e293b' }}
      }}, {{ responsive: true, displayModeBar: false }});

      document.getElementById('scatter-stats').innerHTML = `
        <div><strong>Pearson r:</strong> ${{r.toFixed(3)}}</div>
        <div><strong>R² Explained:</strong> ${{(r*r*100).toFixed(1)}}%</div>
        <div><strong>OLS Slope:</strong> ${{slope.toFixed(3)}}</div>
        <div><strong>Districts:</strong> ${{n}}</div>
      `;
    }}

    function renderHistogram() {{
      const scoped = getScopedData();
      const ind = document.getElementById('select-hist-ind').value;
      Plotly.newPlot('chart-histogram', [{{
        x: scoped.map(d => d[ind]), type: 'histogram', nbinsx: 24, marker: {{ color: '#38bdf8' }}
      }}], {{
        ...PLOT_THEME,
        xaxis: {{ title: ind.replace(/_/g, ' ').toUpperCase(), gridcolor: '#1e293b' }},
        yaxis: {{ title: 'District Count', gridcolor: '#1e293b' }}
      }}, {{ responsive: true, displayModeBar: false }});
    }}

    // ==================== CORRELATIONS ====================
    function switchCorr(type) {{
      currentCorr = type;
      document.getElementById('btn-corr-pearson').className = type === 'pearson' ? 'btn btn-primary' : 'btn btn-secondary';
      document.getElementById('btn-corr-spearman').className = type === 'spearman' ? 'btn btn-primary' : 'btn btn-secondary';
      renderHeatmap();
    }}

    function renderHeatmap() {{
      const mat = currentCorr === 'pearson' ? CORR_P : CORR_S;
      const labels = mat.columns.map(c => c.replace(/_pct/g, '').replace(/_/g, ' '));
      Plotly.newPlot('chart-heatmap', [{{
        z: mat.data, x: labels, y: labels, type: 'heatmap', colorscale: 'RdBu_r', zmin: -1, zmax: 1,
        text: mat.data.map(row => row.map(v => v.toFixed(2))), texttemplate: '%{{text}}'
      }}], {{ ...PLOT_THEME, margin: {{ l: 150, r: 40, t: 20, b: 120 }}, xaxis: {{ tickangle: -35 }} }}, {{ responsive: true, displayModeBar: false }});
    }}

    // ==================== PCA ====================
    function renderPCA() {{
      Plotly.newPlot('chart-scree', [
        {{ x: PCA_VAR.map(d => d.component), y: PCA_VAR.map(d => d.eigenvalue), type: 'scatter', mode: 'lines+markers', line: {{ color: '#38bdf8', width: 3 }}, marker: {{ size: 8 }} }},
        {{ x: ['PC1', 'PC7'], y: [1.0, 1.0], type: 'scatter', mode: 'lines', line: {{ color: '#ef4444', dash: 'dash', width: 2 }} }}
      ], {{ ...PLOT_THEME, showlegend: false, xaxis: {{ title: 'Principal Component' }}, yaxis: {{ title: 'Eigenvalue (λ)', gridcolor: '#1e293b' }} }}, {{ responsive: true, displayModeBar: false }});

      const scoped = getScopedData();
      Plotly.newPlot('chart-biplot', [{{
        x: scoped.map(d => d.PC1), y: scoped.map(d => d.PC2),
        text: scoped.map(d => `${{d.district_name}} (${{d.state_name}})`),
        mode: 'markers', type: 'scatter',
        marker: {{ size: 6, color: scoped.map(d => d.stunting_pct), colorscale: 'YlOrRd', colorbar: {{ title: 'Stunting (%)' }} }},
        hovertemplate: '<b>%{{text}}</b><br>PC1: %{{x}}<br>PC2: %{{y}}<extra></extra>'
      }}], {{ ...PLOT_THEME, xaxis: {{ title: 'PC1: Socioeconomic (39.3%)', gridcolor: '#1e293b' }}, yaxis: {{ title: 'PC2: Clinical Delivery (23.4%)', gridcolor: '#1e293b' }} }}, {{ responsive: true, displayModeBar: false }});
    }}

    // ==================== STATE DEEP DIVE ====================
    function renderStateDeepDive() {{
      const state = document.getElementById('select-deepdive-state').value || 'Bihar';
      const sd = DATA.filter(d => d.state_name === state).sort((a,b) => b.stunting_pct - a.stunting_pct);
      document.getElementById('state-kpis').innerHTML = `
        <div class="kpi-card"><div class="kpi-label">Districts Surveyed</div><div class="kpi-value">${{sd.length}}</div><div class="kpi-sub">${{state}}</div></div>
        <div class="kpi-card"><div class="kpi-label">Mean Stunting</div><div class="kpi-value" style="color:#fca5a5;">${{mean(sd.map(d=>d.stunting_pct)).toFixed(1)}}%</div><div class="kpi-sub">National: {stats['stunting']['mean']}%</div></div>
        <div class="kpi-card"><div class="kpi-label">Mean Wasting</div><div class="kpi-value" style="color:#fde68a;">${{mean(sd.map(d=>d.wasting_pct)).toFixed(1)}}%</div><div class="kpi-sub">National: {stats['wasting']['mean']}%</div></div>
        <div class="kpi-card"><div class="kpi-label">Mean Underweight</div><div class="kpi-value" style="color:#99f6e4;">${{mean(sd.map(d=>d.underweight_pct)).toFixed(1)}}%</div><div class="kpi-sub">National: {stats['underweight']['mean']}%</div></div>
      `;
      Plotly.newPlot('chart-state-districts', [
        {{ x: sd.map(d => d.district_name), y: sd.map(d => d.stunting_pct), name: 'Stunting (%)', type: 'bar', marker: {{ color: '#ef4444' }} }},
        {{ x: sd.map(d => d.district_name), y: sd.map(d => d.wasting_pct), name: 'Wasting (%)', type: 'bar', marker: {{ color: '#f59e0b' }} }}
      ], {{ ...PLOT_THEME, barmode: 'group', xaxis: {{ tickangle: -45 }}, yaxis: {{ title: 'Prevalence (%)', gridcolor: '#1e293b' }} }}, {{ responsive: true, displayModeBar: false }});
    }}
  </script>
</body>
</html>
"""

with open(BASE_DIR / "index.html", "w", encoding="utf-8") as f:
    f.write(html_content)
with open(BASE_DIR / "dashboard/index.html", "w", encoding="utf-8") as f:
    f.write(html_content)

print(f"✔ Built Phase 3 instant dashboard: index.html & dashboard/index.html ({len(html_content):,} bytes)")
