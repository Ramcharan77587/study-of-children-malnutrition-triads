# -*- coding: utf-8 -*-
"""
build_lite_geojson.py - Simplifies data/geo/Districts.geojson (26.7 MB) into
data/geo/districts_lite.geojson (~1.2 MB raw, ~357 KB gzipped) with pre-joined
NFHS-5 attributes for sub-second browser choropleth rendering on Vercel.
"""

import json
import os
import re
from pathlib import Path
import pandas as pd

BASE_DIR = Path(r"D:\DAV NIErnaya")
SRC_GEO = BASE_DIR / "data/geo/Districts.geojson"
SRC_CSV = BASE_DIR / "data/processed/nfhs5_india_district_child_malnutrition_factual.csv"
OUT_GEO = BASE_DIR / "data/geo/districts_lite.geojson"


def norm(val):
    if pd.isna(val):
        return ""
    s = re.sub(r"\b(district|dist)\b", "", str(val).strip().lower())
    return re.sub(r"[^a-z0-9]+", "", s)


def norm_code(sc, dc):
    try:
        if pd.isna(sc) or pd.isna(dc) or sc == "" or dc == "":
            return ""
        return f"{int(float(sc))}|{int(float(dc))}"
    except (ValueError, TypeError):
        return ""


def simplify_ring(ring, min_dist=0.03):
    if len(ring) <= 6:
        return [[round(x, 3), round(y, 3)] for x, y in ring]
    kept = [[round(ring[0][0], 3), round(ring[0][1], 3)]]
    lx, ly = ring[0]
    for pt in ring[1:-1]:
        x, y = pt
        if abs(x - lx) >= min_dist or abs(y - ly) >= min_dist:
            kept.append([round(x, 3), round(y, 3)])
            lx, ly = x, y
    kept.append([round(ring[-1][0], 3), round(ring[-1][1], 3)])
    if len(kept) < 4 and len(ring) >= 4:
        return [[round(x, 3), round(y, 3)] for x, y in ring[:4]]
    return kept


def simplify_geom(geom, min_dist=0.03):
    gtype = geom.get("type")
    coords = geom.get("coordinates", [])
    if gtype == "Polygon":
        return {"type": "Polygon", "coordinates": [simplify_ring(r, min_dist) for r in coords]}
    if gtype == "MultiPolygon":
        return {
            "type": "MultiPolygon",
            "coordinates": [[simplify_ring(r, min_dist) for r in poly] for poly in coords],
        }
    return geom


def main():
    with open(SRC_GEO, encoding="utf-8") as f:
        geo = json.load(f)
    df = pd.read_csv(SRC_CSV)

    df["_nk"] = df["state_name"].map(norm) + "|" + df["district_name"].map(norm)
    df["_ck"] = [norm_code(s, d) for s, d in zip(df["state_code"], df["district_code"])]

    nk_map = dict(zip(df["_nk"], df.to_dict(orient="records")))
    valid_ck = df[df["_ck"] != ""]
    ck_map = dict(zip(valid_ck["_ck"], valid_ck.to_dict(orient="records")))

    indicators = [
        "stunting_pct", "wasting_pct", "underweight_pct",
        "female_literacy_pct", "improved_sanitation_pct", "improved_water_pct",
        "anc_4plus_pct", "child_anemia_pct", "early_marriage_pct",
        "institutional_births_pct",
    ]

    lite_features = []
    matched = 0
    for idx, feat in enumerate(geo.get("features", [])):
        props = feat.get("properties", {}) or {}
        nk = norm(props.get("ST_NM")) + "|" + norm(props.get("Dist_name"))
        ck = norm_code(props.get("ST_CEN_CD"), props.get("DT_CEN_CD"))
        rec = nk_map.get(nk)
        match_type = "name" if rec else None
        if not rec and ck:
            rec = ck_map.get(ck)
            if rec:
                match_type = "code"

        out_props = {
            "id": str(idx),
            "Dist_name": props.get("Dist_name") or props.get("DISTRICT") or "",
            "ST_NM": props.get("ST_NM") or "",
            "ST_CEN_CD": props.get("ST_CEN_CD"),
            "DT_CEN_CD": props.get("DT_CEN_CD"),
            "d": props.get("Dist_name") or props.get("DISTRICT") or "",
            "s": props.get("ST_NM") or "",
            "m": match_type or "unmatched",
        }
        if rec:
            matched += 1
            out_props["csv_d"] = rec["district_name"]
            out_props["csv_s"] = rec["state_name"]
            for col in indicators:
                out_props[col] = round(float(rec[col]), 1)

        lite_features.append({
            "type": "Feature",
            "id": str(idx),
            "properties": out_props,
            "geometry": simplify_geom(feat["geometry"], 0.03),
        })

    lite = {"type": "FeatureCollection", "features": lite_features}
    OUT_GEO.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT_GEO, "w", encoding="utf-8") as f:
        json.dump(lite, f, separators=(",", ":"))

    sz_mb = os.path.getsize(OUT_GEO) / (1024 * 1024)
    print(f"Generated {OUT_GEO}: {len(lite_features)} features, {matched} matched ({matched/len(lite_features)*100:.1f}%), {sz_mb:.2f} MB")


if __name__ == "__main__":
    main()
