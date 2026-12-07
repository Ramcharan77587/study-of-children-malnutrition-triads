# -*- coding: utf-8 -*-
"""
build_phase3_guide.py - Compiles NIErnaya_Phase3_Grand_Finale_Master_Guide.md, .html, and .pdf
Aligned 1-to-1 with the 9 official Phase 3 Grand Finale evaluation criteria and strict 15-minute time limit.
"""

import os
import sys
import subprocess
from pathlib import Path
import markdown

OUT_DIR = Path(r"D:\DAV NIErnaya\03_Final_Report")
OUT_DIR.mkdir(parents=True, exist_ok=True)

md_file = OUT_DIR / "NIErnaya_Phase3_Grand_Finale_Master_Guide.md"
html_file = OUT_DIR / "NIErnaya_Phase3_Grand_Finale_Master_Guide.html"
pdf_file = OUT_DIR / "NIErnaya_Phase3_Grand_Finale_Master_Guide.pdf"

md_content = r"""# Project NIErnaya — Phase 3 Grand Finale Master Preparation & Live Demo Guide

**Project Title:** Decoding India's Child Malnutrition Triad (NFHS-5 District-Level Analytics & Interactive Intelligence Dashboard)  
**Time Format:** **Strict 15 Minutes Total** — **10:00 Presentation + Live Working Dashboard Demo** | **05:00 Jury Q&A**  
**Team Objective:** Every team member must master the entire project (problem statement, dataset, Phase 2 cleaning, EDA, live dashboard, 6 insights, 5 recommendations, and Q&A defense).  
**Live Dashboard URL:** `https://study-of-children-malnutrition-tria-six.vercel.app`  
**Local Native Dashboard:** `streamlit run dashboard/app.py` (with full interactive choropleth maps & CSV export)

---

## 1. Strict 15-Minute Grand Finale Choreography (10-Min Demo + 5-Min Q&A)

> **CRITICAL RULE:** Do NOT rely only on PowerPoint screenshots. Present the narrative concisely, then switch directly into the **live working dashboard** to filter, explore, and prove your findings in real time. Assign a timekeeper to signal at **04:00**, **07:30**, and **09:30** so you finish speaking by **10:00** sharp.

### Minute-by-Minute Run-of-Show (00:00 – 10:00)

| Time Window | Duration | Medium / Screen | What to Show & Do Live | Key Talking Points (Every Member Must Know) |
| :--- | :---: | :--- | :--- | :--- |
| **00:00 – 01:30** | 1m 30s | **Slides 1–2** (PPTX/HTML) | Introduce Project NIErnaya & define the Child Malnutrition Triad | **Problem:** Under UN SDG 2 (Target 2.2), India faces a triple burden across children under 5: **Stunting** (chronic height-for-age deficit, mean **33.51%**), **Wasting** (acute weight-for-height shock, mean **18.54%**), and **Underweight** (composite weight-for-age, mean **29.50%**). **Objective:** Identify which multi-sectoral drivers explain spatial variation across 706 districts to enable targeted policy decisions. |
| **01:30 – 03:00** | 1m 30s | **Slide 3** + Switch to **Dashboard → Overview** | Show dataset scope (`706 districts`, `37 States/UTs`, `0% missingness`) | **Dataset & Phase 2 Preprocessing:** Official NFHS-5 (2019–21, MoHFW/IIPS), `706 × 14` factual records (`706 × 18` engineered). Zero synthetic imputation. `0` missing analytical cells (`65` missing `district_code` belong to post-2011 newly carved districts kept intact). All values verified in `[0%, 100%]`. `123` Tukey `1.5×IQR` outlier flags audited and **retained** because they represent real humanitarian hotspots (e.g., Karimganj 48.0% wasting; Pashchimi Singhbhum 60.6% stunting). |
| **03:00 – 05:00** | 2m 00s | **LIVE Dashboard → Geospatial Duality Map** | Show **Side-by-Side Stunting vs. Wasting Map**; hover over Bihar/UP and Gujarat/Maharashtra; test **Global State Filter** | **Flagship Discovery — The Stunting–Wasting Duality:** Map coverage = `637/641 (99.4%)` Census polygons (588 name match + 49 Census code fallback). Stunting clusters in the **Eastern/Gangetic belt** (Meghalaya 43.0%, Bihar 42.6%, Jharkhand 40.2%, UP 39.6%), while wasting concentrates in **Western India** (Gujarat 26.1%, Maharashtra 25.8%). Linear correlation between them is only `r = +0.224` (`R² < 5%`). |
| **05:00 – 07:00** | 2m 00s | **LIVE Dashboard → Correlation Heatmap, EDA Studio & PCA Lab** | Toggle **Pearson r / Spearman ρ**; open **EDA Studio** scatter (`improved_sanitation_pct` vs `underweight_pct`, then `improved_water_pct` vs `stunting_pct`); open **PCA Lab** | **EDA & Feature Engineering:** Benjamini–Hochberg FDR adjustment across 21 tests confirms **Improved Sanitation** (`r = -0.583`) and **Female Literacy** (`r = -0.545`) as top protective levers, and **Early Marriage** (`r = +0.481`) as top risk driver. Demonstrate the **Water Access Paradox** (`r = -0.037`) live on scatter plot (97.0% median ceiling effect + tap vs. purity gap). Show **VIF (1.19–2.50)** proving no multicollinearity. Show **PCA** (`62.70%` variance in 2 orthogonal axes: PC1 Socioeconomic `39.31%`, PC2 Clinical Delivery `23.39%`) + leakage quarantine on Nutritional Burden Index. |
| **07:00 – 08:30** | 1m 30s | **LIVE Dashboard → District Explorer & State Deep-Dive** | Filter by **Bihar** or **Gujarat**, sort by **Socioeconomic Vulnerability Index (SVI)** or **Stunting**, hover district bars | **Operational Drill-Down:** Show how a District Magistrate or policy planner can search any district, inspect the **Sanitation–Water Gap** (`r = +0.507` with Underweight) and **Maternal Care Gap** (`institutional births 88.7%` vs `4+ ANC 60.5%`), and export filtered CSV data immediately. |
| **08:30 – 10:00** | 1m 30s | **LIVE Dashboard → Insights & Policy Decisions** (or Slide 16) | Summarize **6 Insights** & **5 Recommendations** clearly | Deliver crisp closing synthesis: bifurcate **POSHAN 2.0** protocols (West = Acute Wasting CMAM; East = Chronic Stunting WASH + Education), converge **SBM-G** with Anganwadi monitoring, incentivize **Class 10+ girls' schooling**, shift **Jal Jeevan Mission** to point-of-use microbial testing, and close the **4+ ANC** gap. End cleanly: *"We welcome your questions."* |
| **10:00 – 15:00** | 5m 00s | **Open Q&A (Any Team Member)** | Keep Dashboard open to prove answers live on screen! | Use Section 7 Q&A Defense Bank below. If asked a factual question, click the exact tab on the live dashboard while answering! |

### Multi-Member Team Role Split (Adjust for 2, 3, or 4 Members)
* **For a 3-Member Team:**
  * **Member A (00:00 – 03:00):** Problem Statement, Objectives, Dataset Provenance, Phase 2 Cleaning & Limitations (`Slides 1–3 + Dashboard Overview`).
  * **Member B (03:00 – 07:00):** Live Dashboard Demo — Geospatial Duality Map, Correlation Heatmap, EDA Scatter Studio (Water Paradox), Engineered Features & PCA Lab.
  * **Member C (07:00 – 10:00):** Live Explorer / State Deep-Dive + 6 Insights + 5 Practical Policy Recommendations & Closing.
* **For a 4-Member Team:** Split Member B into **B1 (03:00–05:00 Geospatial Map + State Disparities)** and **B2 (05:00–07:00 Correlations, Water Paradox, Feature Engineering & PCA)**.
* **Rule #6 Reminder:** Even with split speaking slots, **every member must be able to answer questions on all parts**, because the jury may point to Member A and ask about PCA, or point to Member C and ask about IQR outliers!

---

## 2. Core Mastery Sheet: Problem Statement & Objectives (Criteria 1)

### 2.1 Original Problem Statement
India carries roughly one-third of the global burden of child undernutrition. Despite sustained economic growth and flagship missions like **POSHAN Abhiyaan**, progress across India's 700+ districts remains deeply uneven across three distinct clinical dimensions known as the **Child Malnutrition Triad** (monitored under **UN SDG 2, Target 2.2** — ending all forms of malnutrition by 2030):
1. **Stunting (`stunting_pct`, Height-for-Age Z-score < -2 SD):** Chronic, long-term cumulative growth failure caused by repeated enteric infections and prolonged nutrient deprivation; causes largely irreversible cognitive and physical deficits after age 2.
2. **Wasting (`wasting_pct`, Weight-for-Height Z-score < -2 SD):** Acute, rapid-onset nutritional shock carrying immediate elevated mortality risk.
3. **Underweight (`underweight_pct`, Weight-for-Age Z-score < -2 SD):** Composite index capturing both chronic linear stunting and acute weight loss.

### 2.2 Project Objectives & Intended Outcome
* **Objective 1 (Granularity):** Move beyond misleading state/national averages to audit **all 706 empirical NFHS-5 administrative districts**, the exact operational tier where District Magistrates and Chief Medical Officers deploy funds.
* **Objective 2 (Multi-Sectoral Etiology):** Quantify how education, sanitation, drinking water, antenatal care, institutional delivery, child anaemia, and early marriage associate with each dimension of the triad.
* **Objective 3 (Feature Engineering & Latent Structure):** Engineer policy-relevant vulnerability indices without target leakage and extract orthogonal latent axes via PCA.
* **Intended Outcome:** An open, reproducible **Child Nutrition Intelligence Dashboard** and policy framework enabling regionally targeted, evidence-driven resource allocation instead of one-size-fits-all programming.

---

## 3. Dataset Understanding, Phase 2 Cleaning & Limitations (Criteria 2)

### 3.1 Data Source & Exact Dimensions
* **Primary Dataset (`nfhs5_india_district_child_malnutrition_factual.csv`):** Official **Fifth National Family Health Survey (NFHS-5, 2019–2021)** published by the Ministry of Health and Family Welfare (**MoHFW**) and **IIPS Mumbai**.
* **Structure:** **706 rows (districts)** across **37 States/Union Territories** × **14 columns** (`district_name`, `state_name`, `district_code`, `state_code` + **3 outcomes** + **7 predictors**).
* **Engineered Dataset (`main_nfhs5_engineered.csv`):** **706 rows × 18 columns** (adds 4 composite indices).
* **Supplementary Context Datasets:** `India.csv` (105 survey indicators across 707 rows, kept separate during cleaning review) and `India_Change.csv` (NFHS-4 vs. NFHS-5 delta checks).
* **Geospatial Dataset (`Districts.geojson` / `districts_lite.geojson`):** 641 Census 2011 district polygons (`637/641 = 99.4%` matched using normalized `state_name + district_name` + Census code fallback).

### 3.2 Complete Variable Summary Table (Verified Exact Statistics, n = 706)

| Variable | Role | Mean | Median | Std Dev | Min – Max | IQR |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `stunting_pct` | Outcome | **33.51%** | 32.80% | 8.47% | 13.2% – 60.6% | 11.90 |
| `wasting_pct` | Outcome | **18.54%** | 18.10% | 6.48% | 4.5% – 48.0% | 8.88 |
| `underweight_pct` | Outcome | **29.50%** | 29.35% | 9.68% | 7.2% – 62.4% | 14.10 |
| `female_literacy_pct` | Predictor | **73.09%** | 73.80% | 12.72% | 37.1% – 99.7% | 18.45 |
| `improved_sanitation_pct` | Predictor | **71.95%** | 73.75% | 14.30% | 29.2% – 99.9% | 21.28 |
| `improved_water_pct` | Predictor | **93.78%** | 97.00% | 8.66% | 41.2% – 100.0% | 7.20 |
| `anc_4plus_pct` | Predictor | **60.47%** | 62.40% | 20.30% | 4.4% – 98.7% | 31.08 |
| `child_anemia_pct` | Predictor | **65.81%** | 67.70% | 12.07% | 24.9% – 95.5% | 14.48 |
| `early_marriage_pct` | Predictor | **20.67%** | 18.35% | 12.79% | 0.0% – 80.9% | 17.28 |
| `institutional_births_pct` | Predictor | **88.71%** | 92.20% | 11.96% | 21.4% – 100.0% | 13.68 |

### 3.3 Phase 2 Data Cleaning & Preprocessing Steps (Be Ready to Explain!)
1. **Zero Synthetic Imputation & Missingness Audit:** `0` missing analytical cells across all 10 percentage indicators (`n = 706`). The `65` missing values recorded in `master_audit_summary.csv` occur **exclusively in `district_code`** for 65 post-Census-2011 newly created districts (e.g., Telangana/Chhattisgarh bifurcations); these rows were preserved cleanly using composite `state_name + district_name` keys.
2. **Duplicate & Range Validation:** `0` exact duplicate rows and `0` duplicate composite `state|district` keys. Every percentage observation passed strict range validation `[0.0%, 100.0%]`.
3. **Outlier Screening & Ethical Retention:** Tukey's `1.5 × IQR` rule flagged **123 extreme values** across the 10 variables (including 3 stunting, 7 wasting, 1 underweight, 57 improved water, 23 child anaemia, 7 early marriage, 24 institutional births, 1 sanitation). **All 123 were deliberately retained** because they reflect real-world humanitarian crises verified against MoHFW factsheets (e.g., *Karimganj, Assam = 48.0% wasting*; *Pashchimi Singhbhum, Jharkhand = 60.6% stunting & 62.4% underweight*; *Murshidabad, WB = 55.4% early marriage*).
4. **Domain Feature Engineering (with Target Leakage Quarantine):**
   - `socioeconomic_vulnerability_index` = `(z(early_marriage_pct) - z(female_literacy_pct)) / 2` (`r = +0.583` with Underweight, `+0.550` with Stunting).
   - `sanitation_water_gap` = `improved_water_pct - improved_sanitation_pct` (`r = +0.507` with Underweight, `+0.433` with Stunting).
   - `maternal_care_gap` = `institutional_births_pct - anc_4plus_pct` (`r = +0.171` with Stunting).
   - `nutritional_burden_index_descriptive_only` = `(stunting_pct + wasting_pct + underweight_pct) / 3` — **strictly quarantined** from predictive feature matrices to prevent data leakage.
5. **Standardization & PCA:** Z-score standardization ($\mu=0, \sigma=1$) applied strictly to the 7 predictors before PCA.

### 3.4 Key Dataset Limitations (Must Know for Q&A!)
1. **Cross-Sectional Ecological Design:** NFHS-5 represents a single time-window snapshot at the district aggregate level; correlations reveal **ecological associations**, not individual-level causal proofs (**avoid the ecological fallacy**).
2. **Unweighted District Averages:** State summaries are equal-weighted averages of administrative districts rather than child-population-weighted national prevalence.
3. **Indicator Measurement Limits:** Metrics like `improved_water_pct` measure physical source proximity (tap/tubewell), not point-of-use microbial safety (coliform contamination).
4. **Geographic Boundary Drift:** 65 newly created districts post-2011 lack Census 2011 boundaries in standard shapefiles (`637/641 = 99.4%` GeoJSON coverage achieved via name + Census code fallback).

---

## 4. Exploratory Data Analysis & Statistical Methods (Criteria 3)

* **Parametric + Non-Parametric Dual Screening:** Computed both **Pearson linear $r$** and **Spearman rank-order $\rho$** across all 21 predictor–outcome pairs. Near-identical magnitudes (`r = -0.583` vs `ρ = -0.585` for Sanitation vs. Underweight) prove monotonic gradients rather than outlier leverage artifacts.
* **Multiple Testing Control:** Applied **Benjamini–Hochberg False Discovery Rate (FDR)** adjustment across all 21 tests; 19/21 pairs remain highly significant (`q < 0.01`).
* **Multicollinearity Check (VIF):** Variance Inflation Factors across the 7 predictors stay within **`1.19` to `2.50`** (well below `5.0`), proving predictors carry distinct variance without numerical instability.
* **Dimensionality Reduction (PCA):** Eigen-decomposition under **Kaiser Criterion ($\lambda > 1.0$)** selects 2 orthogonal components capturing **62.70% of total variance**:
  * **PC1 (39.31%):** *Socioeconomic Infrastructure Axis* (Female literacy `-0.521`, Sanitation `-0.484`, Early marriage `+0.438`).
  * **PC2 (23.39%):** *Clinical Healthcare Delivery Axis* (Institutional births `-0.562`, Child anaemia `-0.502`, Improved water `-0.451`, 4+ ANC `-0.403`).

---

## 5. Dashboard Visualizations & Clear Purpose (Criteria 4)

Every chart in BOTH our **Instant Vercel Dashboard** (`index.html`) and **Native Streamlit App** (`dashboard/app.py`) serves a specific analytical decision:

| Dashboard View / Visual | Purpose & Decision Value |
| :--- | :--- |
| **KPI Summary Cards + Global State Filter** | Immediately compares national vs. any filtered state's triad burden, Socioeconomic Vulnerability Index, and Sanitation–Water Gap. |
| **Triad Distribution Boxplots & Histograms** | Reveals distribution spread, skewness (`+0.54` right skew in wasting), and extreme outlier hotspots retained for targeting. |
| **Side-by-Side Stunting vs. Wasting Choropleth Map** | Proves the **Stunting–Wasting Duality** visually across 637 districts without API keys (`588` direct name + `49` Census code matches). |
| **Ranked State Bar Charts** | Exposes the wealth paradox: industrialized states (Gujarat `26.1%`, Maharashtra `25.8%`) lead in wasting while Gangetic states lead in stunting. |
| **Interactive District Explorer + CSV Export** | Lets administrators search any of the 706 districts, sort by vulnerability indices, and export filtered target lists. |
| **Bivariate Scatter + OLS Studio** | Demonstrates linear slopes & Pearson $r$ live (e.g., Sanitation vs. Underweight `r = -0.583` vs. Water Paradox `r = -0.037`). |
| **Pearson / Spearman 10×10 Heatmap** | Separates protective levers (blue) from vulnerability drivers (red) and confirms stunting–wasting independence (`r = +0.224`). |
| **PCA Scree Plot + 2D Biplot** | Visualizes dimensionality compression (`62.70%` variance) and district clustering in socioeconomic vs. clinical space. |

---

## 6. Five+ Meaningful Insights & Practical Recommendations (Criteria 5)

### Six Core Insights (Supported by Exact Data)
1. **The Stunting–Wasting Geographic Duality (`r = +0.224`, shared variance `R² < 5%`):** Chronic stunting concentrates in eastern/northern states (Meghalaya `42.98%`, Bihar `42.59%`, Jharkhand `40.20%`, UP `39.63%`), while acute wasting peaks in western states (Gujarat `26.14%`, Maharashtra `25.80%`). *Relates to Problem:* Economic industrialization does not automatically eliminate acute wasting; uniform policy fails both regions.
2. **Improved Sanitation is the Strongest Protective Environmental Lever (`r = -0.583` Underweight, `-0.503` Stunting, `q < 1e-63`):** Open defecation drives subclinical environmental enteropathy, impairing intestinal nutrient absorption even when calories are consumed.
3. **Female Literacy Protects Across Every Malnutrition Metric (`r = -0.545` Underweight, `-0.539` Stunting):** Educated mothers adopt better infant feeding practices, hygiene, and timely medical care while delaying early marriage.
4. **Early Marriage Triggers Intergenerational Growth Failure (`r = +0.481` Underweight, `+0.428` Stunting):** Adolescent childbearing (<18 years) produces low-birthweight infants. Combining early marriage and literacy into our **Socioeconomic Vulnerability Index** achieves **`r = +0.583`** with underweight.
5. **The "Water Access Paradox" (`r = -0.037` with Stunting, `p = 0.324`):** Improved water access shows near-zero correlation because of a **statistical ceiling effect** (median `97.0%`, IQR `7.2%`) and **measurement decoupling** (physical tap proximity ≠ microbial safety at point of drinking).
6. **Healthcare Access vs. Preventive Continuity Gap (PCA `62.70%` Variance):** While institutional births average **88.71%**, 4+ ANC visits average only **60.47%**—a **28.2 percentage-point Maternal Care Gap** leaving **65.81%** of children anaemic (`r = +0.403` with underweight).

### Five Practical Recommendations Supported by Analysis
1. **Regionally Bifurcate POSHAN 2.0 Protocols:** Deploy **Acute Wasting Management** (CMAM, therapeutic feeds, diarrhea/IYCF programs) across western corridors (Gujarat, Maharashtra), while prioritizing **Chronic Stunting Convergence** (WASH, maternal nutrition, schooling) in Bihar, UP, Jharkhand, and Meghalaya.
2. **Converge Swachh Bharat (SBM-G) with Anganwadi Monitoring:** Prioritize active toilet utilization and fecal-sludge containment in districts where the **Sanitation–Water Gap exceeds 30 percentage points** (`r = +0.507` with Underweight).
3. **Incentivize Girls' Secondary Education (Class 10+) in High Early-Marriage Belts:** Align *Beti Bachao Beti Padhao* cash transfers to secondary completion to delay pregnancy beyond age 18 and lift female literacy.
4. **Shift Jal Jeevan Mission KPIs to Point-of-Use Microbial Testing:** Move from counting tap infrastructure (`97%` median) to household coliform testing and safe-storage chlorination.
5. **Close the 4+ Antenatal Care Gap Early:** Use ASHA/Anganwadi outreach to link institutional-delivery incentives (JSY/PMMVY) with first-trimester ANC registration and Iron–Folic Acid adherence.

---

## 7. Grand Finale Q&A Defense Bank (5-Min Rapid Responses for Any Team Member)

1. **Q: Why didn't you remove the 123 IQR outliers?**  
   *A:* In public health surveillance, extreme values aren't sensor errors—they are genuine emergencies verified against MoHFW factsheets (e.g., Karimganj 48.0% wasting; Pashchimi Singhbhum 60.6% stunting). Deleting them blinds policymakers to vulnerable districts. Moreover, non-parametric Spearman correlations (`ρ = -0.585`) match Pearson (`r = -0.583`), proving our conclusions aren't distorted by outliers.
2. **Q: Why does Gujarat rank #1 worst in wasting despite high GDP?**  
   *A:* Wasting reflects acute infant feeding gaps (delayed complementary feeding, low dietary diversity), maternal low BMI in rural/tribal pockets, and seasonal diarrheal spikes—showing economic growth alone cannot solve acute pediatric wasting.
3. **Q: Are you saying clean drinking water doesn't reduce stunting (`r = -0.037`)?**  
   *A:* No! The zero linear correlation comes from a **ceiling effect** (`97.0%` median district coverage leaves almost no variance) and **measurement limits** (NFHS measures tap proximity, not household bacterial contamination).
4. **Q: How did you prevent data leakage in feature engineering?**  
   *A:* Our target-derived `nutritional_burden_index` is strictly tagged `_descriptive_only` and quarantined from predictive inputs. Z-scores and PCA loadings were computed solely on the 7 predictor columns (`X`).
5. **Q: Can you claim sanitation *causes* lower malnutrition?**  
   *A:* No—because NFHS-5 is cross-sectional and district-aggregated, we strictly state **associations** to avoid the **ecological fallacy**, though clinical trials confirm sanitation prevents environmental enteropathy.
6. **Q: Why unweighted district means instead of population-weighted national prevalence?**  
   *A:* Because each district is an independent administrative unit where District Magistrates execute POSHAN budgets; equal weighting evaluates administrative equity rather than letting mega-cities dominate.
7. **Q: Why keep 2 PCA components instead of 3?**  
   *A:* Under the **Kaiser criterion ($\lambda > 1.0$)**, PC1 ($\lambda = 2.75$, `39.31%`) and PC2 ($\lambda = 1.64$, `23.39%`) capture `62.70%` variance cleanly into Socioeconomic Infrastructure vs. Clinical Delivery, while PC3 drops below `1.0`.
8. **Q: Are female literacy and sanitation multicollinear?**  
   *A:* No—their Variance Inflation Factors (`VIF = 2.45` and `2.50`) sit well below the critical `5.0` threshold, proving each supplies independent explanatory power.

---

## 8. Pre-Finale Laptop & Readiness Checklist
1. **Primary Live Dashboard (Local Native Python):** Open PowerShell in `D:\DAV NIErnaya\dashboard` and run `streamlit run app.py` 15 minutes before entering the hall so all charts & the full `637/641` GeoJSON map are cached in browser memory.
2. **Zero-Lag Instant Backup Dashboard:** Open `D:\DAV NIErnaya\index.html` (works even without running Python!) or the Vercel URL `https://study-of-children-malnutrition-tria-six.vercel.app`.
3. **Presentation Deck Ready:** Keep `03_Final_Report\NIErnaya_Phase2_Presentation_Deck.pptx` (or `.html`) open in Alt-Tab next to your browser dashboard for instant 1-second switching during the 10-minute demo.
4. **Raw & Cleaned Code Ready:** Keep `data/processed/nfhs5_india_district_child_malnutrition_factual.csv`, `02_Analysis_Outputs/06_Final_Data/main_nfhs5_engineered.csv`, and `scripts/NIErnaya_Phase2_Master_Pipeline.py` ready if the jury inspects source files.
"""

with open(md_file, "w", encoding="utf-8") as f:
    f.write(md_content)
print(f"✔ Wrote Markdown: {md_file} ({len(md_content):,} chars)")

html_body = markdown.markdown(
    md_content,
    extensions=["tables", "fenced_code", "sane_lists", "toc"]
)

html_full = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>Project NIErnaya — Phase 3 Grand Finale Master Guide</title>
<style>
  @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@600;700;800&family=JetBrains+Mono:wght@400;600&display=swap');
  @page {{ size: A4; margin: 14mm 13mm 14mm 13mm; }}
  * {{ box-sizing: border-box; -webkit-print-color-adjust: exact !important; print-color-adjust: exact !important; }}
  body {{
    font-family: 'DM Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
    color: #1e293b; background: #ffffff; line-height: 1.5; font-size: 10pt; margin: 0; padding: 0;
  }}
  h1, h2, h3, h4 {{ font-family: 'Manrope', sans-serif; color: #0f172a; font-weight: 700; line-height: 1.25; margin-top: 1.2em; margin-bottom: 0.45em; }}
  h1 {{ font-size: 18pt; color: #0369a1; border-bottom: 3px solid #0284c7; padding-bottom: 6px; margin-top: 0; }}
  h2 {{ font-size: 13.5pt; color: #0f172a; border-bottom: 1.5px solid #cbd5e1; padding-bottom: 4px; page-break-after: avoid; }}
  h3 {{ font-size: 11.5pt; color: #0284c7; page-break-after: avoid; }}
  p, li {{ font-size: 9.8pt; color: #334155; }}
  strong {{ color: #0f172a; }}
  blockquote {{
    background: #eff6ff; border-left: 4px solid #0284c7; margin: 10px 0; padding: 8px 14px;
    color: #1e293b; border-radius: 0 6px 6px 0;
  }}
  table {{ width: 100%; border-collapse: collapse; margin: 10px 0; font-size: 8.8pt; page-break-inside: auto; }}
  tr {{ page-break-inside: avoid; }}
  th, td {{ border: 1px solid #cbd5e1; padding: 6px 8px; text-align: left; vertical-align: top; }}
  th {{ background: #f1f5f9; font-weight: 700; color: #0f172a; }}
  tr:nth-child(even) td {{ background: #f8fafc; }}
  code {{ font-family: 'JetBrains Mono', Consolas, monospace; font-size: 8.5pt; background: #f1f5f9; padding: 1px 4px; border-radius: 3px; color: #0369a1; }}
  hr {{ border: 0; height: 1px; background: #e2e8f0; margin: 16px 0; }}
  li {{ page-break-inside: avoid; margin-bottom: 3px; }}
</style>
</head>
<body>
{html_body}
</body>
</html>
"""

with open(html_file, "w", encoding="utf-8") as f:
    f.write(html_full)
print(f"✔ Wrote HTML: {html_file} ({len(html_full):,} chars)")

edge_path = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
chrome_path = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
browser_bin = edge_path if os.path.exists(edge_path) else chrome_path

if not os.path.exists(browser_bin):
    print("ERROR: No headless browser found for PDF compilation.")
    sys.exit(1)

cmd = [
    browser_bin,
    "--headless=new",
    "--disable-gpu",
    "--no-pdf-header-footer",
    f"--print-to-pdf={pdf_file.resolve()}",
    str(html_file.resolve()),
]
res = subprocess.run(cmd, capture_output=True, text=True)
if os.path.exists(pdf_file) and os.path.getsize(pdf_file) > 0:
    print(f"✔ SUCCESS! PDF generated: {pdf_file} ({os.path.getsize(pdf_file):,} bytes)")
else:
    print("ERROR:", res.returncode, res.stderr)
    sys.exit(1)
