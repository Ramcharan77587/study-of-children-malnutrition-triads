#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
NIErnaya Phase 3 — Grand Finale 10-Slide Light-Theme PowerPoint Generator
Designed for a crisp 7-minute slide presentation (+ 3-minute live Streamlit demo = 10:00 total).
Includes embedded Presenter Notes with timestamps on every slide.
"""

import io
from pathlib import Path
import pptx
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from PIL import Image

BASE_DIR = Path(r"D:\DAV NIErnaya")
OUT_PATH = BASE_DIR / "03_Final_Report/NIErnaya_Phase3_Grand_Finale_Deck.pptx"

# ─────────────────────────── Light Executive Palette ─────────────────────────
C_BG         = RGBColor(248, 250, 252)   # Crisp Alabaster (#F8FAFC)
C_WHITE      = RGBColor(255, 255, 255)   # Pure White Card (#FFFFFF)
C_BORDER     = RGBColor(203, 213, 225)   # Hairline Slate Border (#CBD5E1)
C_BORDER_DK  = RGBColor(148, 163, 184)   # Stronger Border (#94A3B8)

C_INK        = RGBColor(15, 23, 42)      # Primary Dark Ink (#0F172A)
C_BODY       = RGBColor(51, 65, 85)      # Body Slate (#334155)
C_MUTED      = RGBColor(100, 116, 139)   # Muted Label (#64748B)

C_BLUE       = RGBColor(2, 132, 199)     # Primary Sapphire (#0284C7)
C_BLUE_DARK  = RGBColor(3, 105, 161)     # Deep Sapphire (#0369A1)
C_BLUE_BG    = RGBColor(239, 246, 255)   # Soft Blue Tint (#EFF6FF)
C_BLUE_BD    = RGBColor(147, 197, 253)   # Blue Card Border (#93C5FD)

C_TEAL       = RGBColor(13, 148, 136)    # Emerald Teal (#0D9488)
C_TEAL_BG    = RGBColor(240, 253, 250)   # Soft Teal Tint (#F0FDFA)
C_TEAL_BD    = RGBColor(94, 234, 212)    # Teal Border (#5EEAD4)

C_RED        = RGBColor(220, 38, 38)     # Crimson Highlight (#DC2626)
C_RED_BG     = RGBColor(254, 242, 242)   # Soft Red Tint (#FEF2F2)
C_RED_BD     = RGBColor(252, 165, 165)   # Red Border (#FCA5A5)

C_AMBER      = RGBColor(217, 119, 6)     # Rich Amber (#D97706)
C_AMBER_BG   = RGBColor(255, 251, 235)   # Soft Amber Tint (#FFFBEB)
C_AMBER_BD   = RGBColor(252, 211, 77)    # Amber Border (#FCD34D)

C_PURPLE     = RGBColor(124, 58, 237)    # Indigo Violet (#7C3AED)

FONT_HEADING = "Segoe UI"
FONT_BODY    = "Segoe UI"
FONT_MONO    = "Consolas"


def img_to_bytes(path):
    img = Image.open(path)
    if img.mode not in ("RGB", "RGBA"):
        img = img.convert("RGBA")
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    buf.seek(0)
    return buf, img.size


def add_image_fit(slide, path, left, top, max_w, max_h):
    """Embed image preserving exact aspect ratio inside bounding box."""
    buf, (iw, ih) = img_to_bytes(path)
    box_ratio = max_w / max_h
    img_ratio = iw / ih
    if img_ratio > box_ratio:
        w = max_w
        h = w / img_ratio
    else:
        h = max_h
        w = h * img_ratio
    cx = left + (max_w - w) / 2
    cy = top + (max_h - h) / 2
    return slide.shapes.add_picture(buf, cx, cy, width=w, height=h)


def set_bg(slide, color=C_BG):
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def set_notes(slide, text):
    notes_slide = slide.notes_slide
    tf = notes_slide.notes_text_frame
    tf.text = text.strip()


def add_card(slide, left, top, width, height, bg=C_WHITE, border=C_BORDER, radius=0.04, border_pt=1.0):
    shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
    if shape.adjustments:
        shape.adjustments[0] = radius
    shape.fill.solid()
    shape.fill.fore_color.rgb = bg
    shape.line.color.rgb = border
    shape.line.width = Pt(border_pt)
    return shape


def add_accent_bar(slide, left, top, width, height, color=C_BLUE):
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, left, top, width, height)
    bar.fill.solid()
    bar.fill.fore_color.rgb = color
    bar.line.fill.background()
    return bar


def add_header(slide, slide_num, category, title, time_tag):
    # Top subtle accent bar
    add_accent_bar(slide, Inches(0), Inches(0), Inches(13.333), Inches(0.07), C_BLUE)

    # Category pill text
    cat_box = slide.shapes.add_textbox(Inches(0.65), Inches(0.24), Inches(9.0), Inches(0.28))
    tf = cat_box.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
    p = tf.paragraphs[0]
    p.text = category.upper()
    p.font.name = FONT_HEADING
    p.font.size = Pt(9.5)
    p.font.bold = True
    p.font.color.rgb = C_BLUE

    # Time badge on top right
    t_badge = add_card(slide, Inches(10.85), Inches(0.22), Inches(1.83), Inches(0.32), bg=C_BLUE_BG, border=C_BLUE_BD, radius=0.25)
    pt = t_badge.text_frame.paragraphs[0]
    pt.text = time_tag
    pt.alignment = PP_ALIGN.CENTER
    pt.font.name = FONT_MONO
    pt.font.size = Pt(9.5)
    pt.font.bold = True
    pt.font.color.rgb = C_BLUE_DARK

    # Slide Number + Title
    t_box = slide.shapes.add_textbox(Inches(0.65), Inches(0.50), Inches(12.0), Inches(0.55))
    tf2 = t_box.text_frame
    tf2.word_wrap = True
    tf2.margin_left = tf2.margin_top = tf2.margin_right = tf2.margin_bottom = 0
    p2 = tf2.paragraphs[0]
    r_num = p2.add_run()
    r_num.text = f"{slide_num:02d}  |  "
    r_num.font.name = FONT_MONO
    r_num.font.size = Pt(20)
    r_num.font.bold = True
    r_num.font.color.rgb = C_BLUE
    r_tit = p2.add_run()
    r_tit.text = title
    r_tit.font.name = FONT_HEADING
    r_tit.font.size = Pt(20)
    r_tit.font.bold = True
    r_tit.font.color.rgb = C_INK

    # Divider line
    add_accent_bar(slide, Inches(0.65), Inches(1.08), Inches(12.033), Inches(0.02), C_BORDER)


def add_footer(slide, slide_num, total=10, right_note="Project NIErnaya · Phase 3 Grand Finale"):
    add_accent_bar(slide, Inches(0.65), Inches(7.05), Inches(12.033), Inches(0.015), C_BORDER)
    lb = slide.shapes.add_textbox(Inches(0.65), Inches(7.10), Inches(7.5), Inches(0.28))
    p = lb.text_frame.paragraphs[0]
    p.text = "Source: NFHS-5 (2019–21, IIPS & MoHFW, Govt. of India) · 706 Factual Districts"
    p.font.name = FONT_BODY
    p.font.size = Pt(8.5)
    p.font.color.rgb = C_MUTED

    rb = slide.shapes.add_textbox(Inches(8.2), Inches(7.10), Inches(4.48), Inches(0.28))
    p2 = rb.text_frame.paragraphs[0]
    p2.alignment = PP_ALIGN.RIGHT
    p2.text = f"{right_note}   |   {slide_num}/{total}"
    p2.font.name = FONT_BODY
    p2.font.size = Pt(8.5)
    p2.font.bold = True
    p2.font.color.rgb = C_MUTED


def add_kpi_card(slide, left, top, width, height, label, value, sub, accent=C_BLUE, bg=C_WHITE, border=C_BORDER, val_pt=24):
    add_card(slide, left, top, width, height, bg=bg, border=border, radius=0.06)
    add_accent_bar(slide, left + Inches(0.02), top + Inches(0.12), Inches(0.07), height - Inches(0.24), accent)

    tb = slide.shapes.add_textbox(left + Inches(0.20), top + Inches(0.12), width - Inches(0.30), height - Inches(0.22))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0

    p0 = tf.paragraphs[0]
    p0.text = label.upper()
    p0.font.name = FONT_HEADING
    p0.font.size = Pt(9)
    p0.font.bold = True
    p0.font.color.rgb = C_MUTED

    p1 = tf.add_paragraph()
    p1.text = str(value)
    p1.font.name = FONT_MONO
    p1.font.size = Pt(val_pt)
    p1.font.bold = True
    p1.font.color.rgb = accent
    p1.space_before = Pt(3)

    if sub:
        p2 = tf.add_paragraph()
        p2.text = sub
        p2.font.name = FONT_BODY
        p2.font.size = Pt(9)
        p2.font.color.rgb = C_BODY
        p2.space_before = Pt(2)


def add_rich_bullets(slide, left, top, width, height, items, font_size=11.5, space_after=6):
    """items: list of (bold_prefix, body_text, prefix_color)"""
    tb = slide.shapes.add_textbox(left, top, width, height)
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
    for idx, (prefix, body, pcol) in enumerate(items):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after)
        p.line_spacing = 1.18
        if prefix:
            r1 = p.add_run()
            r1.text = prefix + " "
            r1.font.name = FONT_HEADING
            r1.font.size = Pt(font_size)
            r1.font.bold = True
            r1.font.color.rgb = pcol
        r2 = p.add_run()
        r2.text = body
        r2.font.name = FONT_BODY
        r2.font.size = Pt(font_size)
        r2.font.color.rgb = C_BODY
    return tb


def style_cell(cell, text, font_size=9.5, bold=False, color=C_BODY, bg=None, align=PP_ALIGN.LEFT):
    cell.text = ""
    cell.vertical_anchor = MSO_ANCHOR.MIDDLE
    if bg:
        cell.fill.solid()
        cell.fill.fore_color.rgb = bg
    p = cell.text_frame.paragraphs[0]
    p.alignment = align
    p.text = str(text)
    p.font.name = FONT_BODY
    p.font.size = Pt(font_size)
    p.font.bold = bold
    p.font.color.rgb = color


def create_phase3_deck():
    prs = pptx.Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # ═════════════════════════════════════════════════════════════════════════
    # SLIDE 1: TITLE SLIDE (0:00 – 0:30)
    # ═════════════════════════════════════════════════════════════════════════
    s1 = prs.slides.add_slide(blank)
    set_bg(s1, C_BG)
    add_accent_bar(s1, Inches(0), Inches(0), Inches(13.333), Inches(0.14), C_BLUE)

    # Central elevated white hero card
    add_card(s1, Inches(0.9), Inches(0.85), Inches(11.533), Inches(5.8), bg=C_WHITE, border=C_BORDER, radius=0.03)
    add_accent_bar(s1, Inches(0.9), Inches(0.85), Inches(0.12), Inches(5.8), C_BLUE)

    # Top badge
    b1 = add_card(s1, Inches(1.45), Inches(1.25), Inches(4.7), Inches(0.42), bg=C_BLUE_BG, border=C_BLUE_BD, radius=0.2)
    pb1 = b1.text_frame.paragraphs[0]
    pb1.text = "PROJECT NIERNAYA  ·  PHASE 3 GRAND FINALE"
    pb1.alignment = PP_ALIGN.CENTER
    pb1.font.name = FONT_HEADING
    pb1.font.size = Pt(10.5)
    pb1.font.bold = True
    pb1.font.color.rgb = C_BLUE_DARK

    # Main Title
    t1 = s1.shapes.add_textbox(Inches(1.45), Inches(1.90), Inches(10.4), Inches(1.45))
    tf = t1.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "Decoding India's Child Malnutrition Triad"
    p.font.name = FONT_HEADING
    p.font.size = Pt(38)
    p.font.bold = True
    p.font.color.rgb = C_INK

    p2 = tf.add_paragraph()
    p2.text = "District-Level Exploratory Analysis, Feature Engineering & Interactive Geospatial Intelligence (NFHS-5 · UN SDG 2.2)"
    p2.font.name = FONT_HEADING
    p2.font.size = Pt(16)
    p2.font.color.rgb = C_BLUE
    p2.space_before = Pt(8)

    # 4 Headline Metrics Strip
    kpis_s1 = [
        ("GEOGRAPHIC SCOPE", "706 Districts", "100% factual records", C_BLUE, C_BLUE_BG, C_BLUE_BD),
        ("ADMIN UNITS", "37 States/UTs", "Pan-India coverage", C_TEAL, C_TEAL_BG, C_TEAL_BD),
        ("COMPLETENESS", "0% Missing", "All 10 survey indicators", C_AMBER, C_AMBER_BG, C_AMBER_BD),
        ("GIS COVERAGE", "99.4% Mapped", "637/641 Census polygons", C_RED, C_RED_BG, C_RED_BD),
    ]
    for i, (lbl, val, sub, col, bgc, bdc) in enumerate(kpis_s1):
        left = Inches(1.45 + i * 2.65)
        add_kpi_card(s1, left, Inches(3.98), Inches(2.45), Inches(1.25), lbl, val, sub, accent=col, bg=bgc, border=bdc, val_pt=19)

    # Timing & Presenter Footer on Title
    tb_t = s1.shapes.add_textbox(Inches(1.45), Inches(5.52), Inches(10.4), Inches(0.85))
    tf_t = tb_t.text_frame
    tf_t.word_wrap = True
    pt1 = tf_t.paragraphs[0]
    pt1.text = "National Insights & Evidence-Based Research for Nutritional Advocacy & Yield Analytics"
    pt1.font.name = FONT_HEADING
    pt1.font.size = Pt(12)
    pt1.font.bold = True
    pt1.font.color.rgb = C_INK
    pt2 = tf_t.add_paragraph()
    pt2.text = "Presentation Format: 7-Min Deck Walkthrough + 3-Min Live Working Streamlit Dashboard Demo + 5-Min Q&A"
    pt2.font.name = FONT_BODY
    pt2.font.size = Pt(10.5)
    pt2.font.color.rgb = C_MUTED
    pt2.space_before = Pt(4)

    set_notes(s1, """[0:00 – 0:30 | 30 sec]
Good morning jury members. We present Project NIErnaya — a district-level analytics and geospatial intelligence system addressing India's Child Malnutrition Triad under UN SDG Target 2.2.
Across 706 factual NFHS-5 districts and 37 States/UTs with zero missing analytical data, we uncover why national policies fail when stunting and wasting are treated as one problem. In the next 7 minutes we will walk through our findings and then switch straight into our live Streamlit dashboard.""")

    # ═════════════════════════════════════════════════════════════════════════
    # SLIDE 2: PROBLEM STATEMENT, IMPORTANCE & OBJECTIVES (0:30 – 1:15)
    # ═════════════════════════════════════════════════════════════════════════
    s2 = prs.slides.add_slide(blank)
    set_bg(s2, C_BG)
    add_header(s2, 2, "Criterion 1 · Problem Statement & Objectives", "Why District-Level Analysis of the Malnutrition Triad Matters", "0:30 – 1:15 (45s)")

    # Top 3 Triad Cards
    triad = [
        ("Stunting (HAZ < -2 SD)", "33.51%", "Chronic linear growth failure; irreversible cognitive deficit after age 2. Range: 13.2%–60.6%.", C_RED, C_RED_BG, C_RED_BD),
        ("Wasting (WHZ < -2 SD)", "18.54%", "Acute weight-for-height shock carrying up to 9× immediate mortality risk. Range: 4.5%–48.0%.", C_AMBER, C_AMBER_BG, C_AMBER_BD),
        ("Underweight (WAZ < -2 SD)", "29.50%", "Composite metric capturing both chronic stunting & acute wasting. Widest SD: 9.68%.", C_BLUE, C_BLUE_BG, C_BLUE_BD),
    ]
    for i, (lbl, val, desc, col, bgc, bdc) in enumerate(triad):
        add_kpi_card(s2, Inches(0.65 + i * 4.1), Inches(1.30), Inches(3.83), Inches(1.65), lbl, val, desc, accent=col, bg=bgc, border=bdc)

    # Bottom 2 Cards: Importance vs Objectives & Intended Outcome
    add_card(s2, Inches(0.65), Inches(3.20), Inches(5.85), Inches(3.60), bg=C_WHITE, border=C_BORDER)
    add_accent_bar(s2, Inches(0.65), Inches(3.20), Inches(5.85), Inches(0.06), C_RED)
    tb_l = s2.shapes.add_textbox(Inches(0.90), Inches(3.38), Inches(5.35), Inches(0.35))
    pl = tb_l.text_frame.paragraphs[0]
    pl.text = "Problem Importance: Why State Averages Mislead"
    pl.font.name = FONT_HEADING; pl.font.size = Pt(14); pl.font.bold = True; pl.font.color.rgb = C_INK
    add_rich_bullets(s2, Inches(0.90), Inches(3.85), Inches(5.35), Inches(2.75), [
        ("Global Scale:", "India carries ~1/3 of the world's stunted children, threatening UN SDG 2.2 (zero hunger by 2030).", C_RED),
        ("Distinct Etiologies:", "Chronic stunting stems from long-term WASH & maternal deficits; acute wasting spikes from illness & feeding shocks.", C_INK),
        ("District Execution:", "District Magistrates & CMOs allocate POSHAN 2.0 funds—state aggregates mask 40%+ tribal hotspots.", C_BLUE),
    ], font_size=11.5, space_after=10)

    add_card(s2, Inches(6.83), Inches(3.20), Inches(5.85), Inches(3.60), bg=C_WHITE, border=C_BORDER)
    add_accent_bar(s2, Inches(6.83), Inches(3.20), Inches(5.85), Inches(0.06), C_TEAL)
    tb_r = s2.shapes.add_textbox(Inches(7.08), Inches(3.38), Inches(5.35), Inches(0.35))
    pr = tb_r.text_frame.paragraphs[0]
    pr.text = "Project Objectives & Intended Outcome"
    pr.font.name = FONT_HEADING; pr.font.size = Pt(14); pr.font.bold = True; pr.font.color.rgb = C_INK
    add_rich_bullets(s2, Inches(7.08), Inches(3.85), Inches(5.35), Inches(2.75), [
        ("1. Audit & Clean:", "Validate all 706 districts with zero synthetic imputation and strict boundary checks.", C_TEAL),
        ("2. Quantify Drivers:", "Measure how literacy, sanitation, water, ANC, anaemia & early marriage drive each triad outcome.", C_TEAL),
        ("3. Engineer & Compress:", "Build leakage-free composite vulnerability indices and extract orthogonal PCA axes.", C_TEAL),
        ("4. Decision Support:", "Deliver a working Streamlit GIS dashboard enabling targeted regional policy instead of uniform schemes.", C_BLUE_DARK),
    ], font_size=11.5, space_after=8)

    add_footer(s2, 2)
    set_notes(s2, """[0:30 – 1:15 | 45 sec]
Child malnutrition has three distinct dimensions: Stunting at 33.51% (chronic cognitive/physical deficit), Wasting at 18.54% (acute mortality risk), and Underweight at 29.50%.
We chose the administrative district as our unit because District Magistrates allocate POSHAN budgets—state averages hide hotspots exceeding 60%. Our objective is to isolate multi-sectoral drivers and build a live decision-support interface for targeted interventions.""")

    # ═════════════════════════════════════════════════════════════════════════
    # SLIDE 3: DATASET UNDERSTANDING, PHASE 2 CLEANING & LIMITATIONS (1:15 – 2:00)
    # ═════════════════════════════════════════════════════════════════════════
    s3 = prs.slides.add_slide(blank)
    set_bg(s3, C_BG)
    add_header(s3, 3, "Criterion 2 · Dataset & Phase 2 Preprocessing", "Data Governance, Outlier Preservation & Methodological Limits", "1:15 – 2:00 (45s)")

    # Left: Provenance & Cleaning Table
    add_card(s3, Inches(0.65), Inches(1.28), Inches(7.45), Inches(5.55), bg=C_WHITE, border=C_BORDER)
    tb3 = s3.shapes.add_textbox(Inches(0.88), Inches(1.42), Inches(7.0), Inches(0.35))
    p3 = tb3.text_frame.paragraphs[0]
    p3.text = "NFHS-5 Dataset Structure & Phase 2 Audit Trail"
    p3.font.name = FONT_HEADING; p3.font.size = Pt(13.5); p3.font.bold = True; p3.font.color.rgb = C_INK

    rows_audit = [
        ("Audit Dimension", "Verified Result", "Engineering & Governance Action"),
        ("Primary Source", "NFHS-5 (2019–21)", "MoHFW / IIPS Mumbai official district factsheets"),
        ("Dimensions", "706 × 14  →  706 × 18", "3 outcomes + 7 predictors + 4 engineered composite features"),
        ("Missing Analytical Data", "0 cells (0.0%)", "Zero synthetic imputation; 65 missing district_code = new post-2011 districts"),
        ("Duplicate & Range Gate", "0 duplicates · [0, 100%]", "Composite state|district keys verified; all percentages strictly bounded"),
        ("Outlier Audit (1.5×IQR)", "123 flags retained (100%)", "Preserved genuine crises: Karimganj 48.0% wasting; P. Singhbhum 60.6% stunting"),
        ("GIS Crosswalk", "637 / 641 (99.4%)", "Normalized state+district match (588) + Census code fallback (49)"),
    ]
    tbl_shape = s3.shapes.add_table(len(rows_audit), 3, Inches(0.88), Inches(1.88), Inches(7.0), Inches(4.70))
    tbl = tbl_shape.table
    tbl.columns[0].width = Inches(2.05)
    tbl.columns[1].width = Inches(1.85)
    tbl.columns[2].width = Inches(3.10)
    for r_idx, r_data in enumerate(rows_audit):
        is_hdr = (r_idx == 0)
        bg_row = C_BLUE_DARK if is_hdr else (C_BG if r_idx % 2 == 1 else C_WHITE)
        fg_col = C_WHITE if is_hdr else C_BODY
        for c_idx, val in enumerate(r_data):
            bold_c = is_hdr or (c_idx in (0, 1))
            col_txt = C_WHITE if is_hdr else (C_BLUE_DARK if c_idx == 1 else (C_INK if c_idx == 0 else C_BODY))
            style_cell(tbl.cell(r_idx, c_idx), val, font_size=9.5, bold=bold_c, color=col_txt, bg=bg_row)

    # Right: 2 Stacked Cards (Why Retain Outliers + Limitations)
    add_card(s3, Inches(8.32), Inches(1.28), Inches(4.36), Inches(2.45), bg=C_TEAL_BG, border=C_TEAL_BD)
    tb_o = s3.shapes.add_textbox(Inches(8.52), Inches(1.42), Inches(3.96), Inches(0.32))
    po = tb_o.text_frame.paragraphs[0]
    po.text = "Why We Retained All 123 Outliers"
    po.font.name = FONT_HEADING; po.font.size = Pt(12.5); po.font.bold = True; po.font.color.rgb = C_TEAL
    add_rich_bullets(s3, Inches(8.52), Inches(1.82), Inches(3.96), Inches(1.80), [
        ("Real Crises:", "Extreme values reflect verified tribal/flood hotspots, not sensor errors.", C_INK),
        ("Robustness:", "Spearman rank ρ matches Pearson r within ±0.02, proving findings aren't outlier-skewed.", C_INK),
    ], font_size=10.5, space_after=8)

    add_card(s3, Inches(8.32), Inches(3.92), Inches(4.36), Inches(2.91), bg=C_AMBER_BG, border=C_AMBER_BD)
    tb_lim = s3.shapes.add_textbox(Inches(8.52), Inches(4.06), Inches(3.96), Inches(0.32))
    plim = tb_lim.text_frame.paragraphs[0]
    plim.text = "Dataset Limitations (Transparent Scope)"
    plim.font.name = FONT_HEADING; plim.font.size = Pt(12.5); plim.font.bold = True; plim.font.color.rgb = C_AMBER
    add_rich_bullets(s3, Inches(8.52), Inches(4.46), Inches(3.96), Inches(2.25), [
        ("1. Cross-Sectional:", "Shows associations, not individual causality (avoids ecological fallacy).", C_INK),
        ("2. Unweighted Means:", "State means weight each district equally for administrative governance.", C_INK),
        ("3. Infrastructure Proxy:", "Water metric measures tap proximity, not household bacterial safety.", C_INK),
    ], font_size=10.2, space_after=7)

    add_footer(s3, 3)
    set_notes(s3, """[1:15 – 2:00 | 45 sec]
Our dataset comes from official NFHS-5 factsheets: 706 districts × 14 columns, expanded to 18 engineered features. Notice zero missing analytical cells and zero duplicate keys. We preserved 65 post-2011 newly created districts without synthetic imputation.
Critically, Tukey's 1.5×IQR test flagged 123 outliers—we retained 100% because districts like Karimganj (48% wasting) are real emergencies. We also explicitly recognize 3 limitations: ecological associations are not individual causal proof, state summaries are unweighted administrative means, and improved water measures infrastructure rather than microbial purity.""")

    # ═════════════════════════════════════════════════════════════════════════
    # SLIDE 4: EDA — DISTRIBUTIONS & EXTREME HOTSPOTS (2:00 – 2:45)
    # ═════════════════════════════════════════════════════════════════════════
    s4 = prs.slides.add_slide(blank)
    set_bg(s4, C_BG)
    add_header(s4, 4, "Criterion 3 · Exploratory Data Analysis (Univariate)", "Distribution Spread, Skewness & Extreme District Hotspots", "2:00 – 2:45 (45s)")

    # Left Card: Boxplot Image
    add_card(s4, Inches(0.65), Inches(1.28), Inches(6.65), Inches(3.45), bg=C_WHITE, border=C_BORDER)
    add_image_fit(s4, BASE_DIR / "01_Visual_Atlas/01_Main_NFHS5/boxplot_outcomes.webp", Inches(0.80), Inches(1.40), Inches(6.35), Inches(3.20))

    # Bottom-Left Card: Key Takeaways
    add_card(s4, Inches(0.65), Inches(4.90), Inches(6.65), Inches(1.93), bg=C_BLUE_BG, border=C_BLUE_BD)
    add_rich_bullets(s4, Inches(0.85), Inches(5.05), Inches(6.25), Inches(1.65), [
        ("Stunting (Baseline Burden):", "Highest prevalence (33.51% mean, IQR 11.9%), mildly skewed (+0.21) — national structural challenge.", C_RED),
        ("Wasting (Acute Shock Tail):", "Right-skewed (+0.54) with severe peaks up to 48.0% (Karimganj, Assam) — urgent acute tail.", C_AMBER),
        ("Underweight (Widest Spread):", "Largest SD (9.68%) and range (7.2%–62.4%), reflecting combined chronic + acute distress.", C_BLUE_DARK),
    ], font_size=10.5, space_after=6)

    # Right Card: Statistical Summary Table (All 10 Indicators Highlights)
    add_card(s4, Inches(7.50), Inches(1.28), Inches(5.18), Inches(5.55), bg=C_WHITE, border=C_BORDER)
    tb4 = s4.shapes.add_textbox(Inches(7.72), Inches(1.42), Inches(4.75), Inches(0.35))
    p4 = tb4.text_frame.paragraphs[0]
    p4.text = "District-Level Summary Metrics (n = 706)"
    p4.font.name = FONT_HEADING; p4.font.size = Pt(13.5); p4.font.bold = True; p4.font.color.rgb = C_INK

    stats_rows = [
        ("Indicator", "Mean", "Median", "Min – Max"),
        ("Stunting (%)", "33.51%", "32.80%", "13.2 – 60.6%"),
        ("Wasting (%)", "18.54%", "18.10%", "4.5 – 48.0%"),
        ("Underweight (%)", "29.50%", "29.35%", "7.2 – 62.4%"),
        ("Child Anaemia (%)", "65.81%", "67.70%", "24.9 – 95.5%"),
        ("Early Marriage (%)", "20.67%", "18.35%", "0.0 – 80.9%"),
        ("Female Literacy (%)", "73.09%", "73.80%", "37.1 – 99.7%"),
        ("Improved Sanitation (%)", "71.95%", "73.75%", "29.2 – 99.9%"),
        ("Improved Water (%)", "93.78%", "97.00%", "41.2 – 100.0%"),
        ("4+ ANC Visits (%)", "60.47%", "62.40%", "4.4 – 98.7%"),
        ("Institutional Births (%)", "88.71%", "92.20%", "21.4 – 100.0%"),
    ]
    t4s = s4.shapes.add_table(len(stats_rows), 4, Inches(7.70), Inches(1.86), Inches(4.78), Inches(4.75))
    t4 = t4s.table
    t4.columns[0].width = Inches(1.88)
    t4.columns[1].width = Inches(0.85)
    t4.columns[2].width = Inches(0.85)
    t4.columns[3].width = Inches(1.20)
    for r_i, row in enumerate(stats_rows):
        hdr = (r_i == 0)
        bgc = C_BLUE_DARK if hdr else (C_RED_BG if r_i <= 3 else (C_BG if r_i % 2 == 0 else C_WHITE))
        for c_i, val in enumerate(row):
            col_t = C_WHITE if hdr else (C_INK if c_i == 0 else (C_RED if (r_i <= 3 and c_i == 1) else C_BODY))
            style_cell(t4.cell(r_i, c_i), val, font_size=9.2, bold=(hdr or c_i in (0, 1)), color=col_t, bg=bgc,
                       align=(PP_ALIGN.LEFT if c_i == 0 else PP_ALIGN.CENTER))

    add_footer(s4, 4)
    set_notes(s4, """[2:00 – 2:45 | 45 sec]
Examining the 706-district distributions reveals three key statistical facts. First, stunting has the highest baseline mean (33.51%), showing widespread structural deprivation. Second, wasting is right-skewed (+0.54) with an acute emergency tail reaching 48.0% in Karimganj, Assam. Third, look at the contextual gap on the right: Child Anaemia averages 65.81%, and while institutional births reach 88.7%, 4+ ANC preventive visits lag at 60.5%.""")

    # ═════════════════════════════════════════════════════════════════════════
    # SLIDE 5: THE STUNTING–WASTING DUALITY (2:45 – 3:35)
    # ═════════════════════════════════════════════════════════════════════════
    s5 = prs.slides.add_slide(blank)
    set_bg(s5, C_BG)
    add_header(s5, 5, "Criterion 3 & 5 · Flagship Spatial Finding", "The Stunting–Wasting Geographic Duality (r = +0.224)", "2:45 – 3:35 (50s)")

    # Left Map Card: Stunting
    add_card(s5, Inches(0.65), Inches(1.25), Inches(4.45), Inches(5.60), bg=C_WHITE, border=C_RED_BD)
    tb_ms = s5.shapes.add_textbox(Inches(0.85), Inches(1.36), Inches(4.05), Inches(0.35))
    pms = tb_ms.text_frame.paragraphs[0]
    pms.text = "Chronic Stunting · Eastern & Gangetic Belt"
    pms.font.name = FONT_HEADING; pms.font.size = Pt(12); pms.font.bold = True; pms.font.color.rgb = C_RED
    add_image_fit(s5, BASE_DIR / "01_Visual_Atlas/04_Geographical_Maps/MAIN_STATE_MAP_stunting_pct.webp", Inches(0.75), Inches(1.72), Inches(4.25), Inches(4.05))
    add_card(s5, Inches(0.82), Inches(5.82), Inches(4.11), Inches(0.88), bg=C_RED_BG, border=C_RED_BD)
    add_rich_bullets(s5, Inches(0.95), Inches(5.90), Inches(3.85), Inches(0.75), [
        ("Highest Stunting:", "Meghalaya 43.0% · Bihar 42.6% · DNH 42.4% · Jharkhand 40.2% · UP 39.6%", C_RED),
    ], font_size=9.8, space_after=2)

    # Middle Map Card: Wasting
    add_card(s5, Inches(5.28), Inches(1.25), Inches(4.45), Inches(5.60), bg=C_WHITE, border=C_AMBER_BD)
    tb_mw = s5.shapes.add_textbox(Inches(5.48), Inches(1.36), Inches(4.05), Inches(0.35))
    pmw = tb_mw.text_frame.paragraphs[0]
    pmw.text = "Acute Wasting · Western & Central Corridor"
    pmw.font.name = FONT_HEADING; pmw.font.size = Pt(12); pmw.font.bold = True; pmw.font.color.rgb = C_AMBER
    add_image_fit(s5, BASE_DIR / "01_Visual_Atlas/04_Geographical_Maps/MAIN_STATE_MAP_wasting_pct.webp", Inches(5.38), Inches(1.72), Inches(4.25), Inches(4.05))
    add_card(s5, Inches(5.45), Inches(5.82), Inches(4.11), Inches(0.88), bg=C_AMBER_BG, border=C_AMBER_BD)
    add_rich_bullets(s5, Inches(5.58), Inches(5.90), Inches(3.85), Inches(0.75), [
        ("Highest Wasting:", "Gujarat 26.1% · Maharashtra 25.8% · Bihar 24.3% · Jharkhand 22.7% · Telangana 22.1%", C_AMBER),
    ], font_size=9.8, space_after=2)

    # Right Analytical Takeaways Panel
    add_kpi_card(s5, Inches(9.92), Inches(1.25), Inches(2.76), Inches(1.40), "Stunting–Wasting Corr.", "r = +0.224", "Shared variance R² < 5% — nearly independent!", accent=C_BLUE, bg=C_BLUE_BG, border=C_BLUE_BD)

    add_card(s5, Inches(9.92), Inches(2.82), Inches(2.76), Inches(4.03), bg=C_WHITE, border=C_BORDER)
    tb_d = s5.shapes.add_textbox(Inches(10.08), Inches(2.96), Inches(2.45), Inches(0.35))
    pd_ = tb_d.text_frame.paragraphs[0]
    pd_.text = "Why This Changes Policy"
    pd_.font.name = FONT_HEADING; pd_.font.size = Pt(12.5); pd_.font.bold = True; pd_.font.color.rgb = C_INK
    add_rich_bullets(s5, Inches(10.08), Inches(3.38), Inches(2.45), Inches(3.35), [
        ("Wealth Paradox:", "Industrialized Gujarat & Maharashtra lead India in acute wasting (>25.8%) despite high GDP.", C_AMBER),
        ("Distinct Etiology:", "Wasting responds to feeding diversity & acute diarrhea; stunting needs multi-year WASH & literacy.", C_TEAL),
        ("No Uniform Fix:", "One-size national schemes misallocate resources.", C_RED),
    ], font_size=10.0, space_after=10)

    add_footer(s5, 5)
    set_notes(s5, """[2:45 – 3:35 | 50 sec]
Here is our breakthrough cartographic finding: The Stunting–Wasting Duality.
On the left, chronic stunting concentrates along the eastern Gangetic belt—Meghalaya 43%, Bihar 42.6%, Jharkhand 40.2%, UP 39.6%. On the right, acute wasting shifts sharply west—wealthy, industrialized Gujarat (26.1%) and Maharashtra (25.8%) rank #1 and #2 worst nationally.
Their correlation is only r = +0.224 (under 5% shared variance). This proves economic growth alone does not eliminate wasting, and treating them as one uniform problem fails both regions.""")

    # ═════════════════════════════════════════════════════════════════════════
    # SLIDE 6: MULTI-SECTORAL DRIVERS & WATER PARADOX (3:35 – 4:25)
    # ═════════════════════════════════════════════════════════════════════════
    s6 = prs.slides.add_slide(blank)
    set_bg(s6, C_BG)
    add_header(s6, 6, "Criterion 3 · Correlation & Statistical Inference", "Multi-Sectoral Drivers, FDR Testing & The Water Access Paradox", "3:35 – 4:25 (50s)")

    # Left: Correlation Heatmap
    add_card(s6, Inches(0.65), Inches(1.25), Inches(6.00), Inches(5.60), bg=C_WHITE, border=C_BORDER)
    tb_h = s6.shapes.add_textbox(Inches(0.85), Inches(1.36), Inches(5.60), Inches(0.35))
    ph = tb_h.text_frame.paragraphs[0]
    ph.text = "10×10 Pearson Correlation Matrix (BH-FDR Screened)"
    ph.font.name = FONT_HEADING; ph.font.size = Pt(12.5); ph.font.bold = True; ph.font.color.rgb = C_INK
    add_image_fit(s6, BASE_DIR / "02_Analysis_Outputs/02_Main_EDA/correlation_heatmap.png", Inches(0.75), Inches(1.72), Inches(5.80), Inches(4.32))
    tb_fn = s6.shapes.add_textbox(Inches(0.85), Inches(6.14), Inches(5.60), Inches(0.58))
    tf_fn = tb_fn.text_frame
    tf_fn.word_wrap = True
    pfn = tf_fn.paragraphs[0]
    pfn.text = "19/21 pairs significant after Benjamini–Hochberg FDR (q < 0.01) · Max VIF = 2.50 (no multicollinearity)"
    pfn.font.name = FONT_BODY; pfn.font.size = Pt(9.5); pfn.font.bold = True; pfn.font.color.rgb = C_BLUE_DARK

    # Top Right: Two Scatter Plots Side by Side (Protective vs Paradox)
    add_card(s6, Inches(6.85), Inches(1.25), Inches(2.83), Inches(2.80), bg=C_WHITE, border=C_TEAL_BD)
    tb_s1 = s6.shapes.add_textbox(Inches(6.95), Inches(1.32), Inches(2.63), Inches(0.32))
    ps1 = tb_s1.text_frame.paragraphs[0]
    ps1.text = "Sanitation vs Underweight (r=-0.583)"
    ps1.alignment = PP_ALIGN.CENTER; ps1.font.name = FONT_HEADING; ps1.font.size = Pt(9.5); ps1.font.bold = True; ps1.font.color.rgb = C_TEAL
    add_image_fit(s6, BASE_DIR / "01_Visual_Atlas/01_Main_NFHS5/scatter_improved_sanitation_pct_vs_underweight_pct.webp", Inches(6.92), Inches(1.66), Inches(2.68), Inches(2.30))

    add_card(s6, Inches(9.85), Inches(1.25), Inches(2.83), Inches(2.80), bg=C_WHITE, border=C_AMBER_BD)
    tb_s2 = s6.shapes.add_textbox(Inches(9.95), Inches(1.32), Inches(2.63), Inches(0.32))
    ps2 = tb_s2.text_frame.paragraphs[0]
    ps2.text = "Water vs Stunting Paradox (r=-0.037)"
    ps2.alignment = PP_ALIGN.CENTER; ps2.font.name = FONT_HEADING; ps2.font.size = Pt(9.5); ps2.font.bold = True; ps2.font.color.rgb = C_AMBER
    add_image_fit(s6, BASE_DIR / "01_Visual_Atlas/01_Main_NFHS5/scatter_improved_water_pct_vs_stunting_pct.webp", Inches(9.92), Inches(1.66), Inches(2.68), Inches(2.30))

    # Bottom Right: Structured Findings Card
    add_card(s6, Inches(6.85), Inches(4.22), Inches(5.83), Inches(2.63), bg=C_WHITE, border=C_BORDER)
    add_rich_bullets(s6, Inches(7.05), Inches(4.36), Inches(5.45), Inches(2.40), [
        ("Top Protective (#1):", "Improved Sanitation (r = -0.583 Underweight, ρ = -0.585) — blocks fecal-oral enteropathy.", C_TEAL),
        ("Top Protective (#2):", "Female Literacy (r = -0.545 Underweight, -0.539 Stunting) — improves diet & care.", C_TEAL),
        ("Top Risk Driver:", "Early Marriage <18 yrs (r = +0.481 Underweight, +0.428 Stunting) — low birthweight cycle.", C_RED),
        ("Water Access Paradox:", "r = -0.037 (p = 0.324) due to 97.0% median ceiling effect + physical tap vs. microbial safety gap.", C_AMBER),
    ], font_size=10.3, space_after=7)

    add_footer(s6, 6)
    set_notes(s6, """[3:35 – 4:25 | 50 sec]
Next, dual Pearson and Spearman screening with Benjamini–Hochberg FDR correction reveals clear causal-pathway drivers. Improved Sanitation (r = -0.583) and Female Literacy (r = -0.545) are our strongest protective levers, while Early Marriage (+0.481) amplifies underweight. All VIFs sit between 1.19 and 2.50, confirming no multicollinearity.
Notice the top-right scatter: Improved Water shows near-zero correlation (r = -0.037). This 'Water Access Paradox' happens because national water coverage reached a 97.0% median ceiling AND NFHS measures tap proximity rather than point-of-use bacterial purity.""")

    # ═════════════════════════════════════════════════════════════════════════
    # SLIDE 7: FEATURE ENGINEERING, LEAKAGE GUARD & PCA (4:25 – 5:10)
    # ═════════════════════════════════════════════════════════════════════════
    s7 = prs.slides.add_slide(blank)
    set_bg(s7, C_BG)
    add_header(s7, 7, "Criterion 2 & 3 · Feature Engineering & PCA", "Leakage-Free Composite Indices & Two Orthogonal PCA Axes", "4:25 – 5:10 (45s)")

    # Left Column: 4 Engineered Indices + Quarantine Callout
    add_card(s7, Inches(0.65), Inches(1.25), Inches(5.55), Inches(5.60), bg=C_WHITE, border=C_BORDER)
    tb7 = s7.shapes.add_textbox(Inches(0.85), Inches(1.38), Inches(5.15), Inches(0.35))
    p7 = tb7.text_frame.paragraphs[0]
    p7.text = "Four Engineered Domain Indices (706 × 18 Matrix)"
    p7.font.name = FONT_HEADING; p7.font.size = Pt(13); p7.font.bold = True; p7.font.color.rgb = C_INK

    add_rich_bullets(s7, Inches(0.85), Inches(1.82), Inches(5.15), Inches(3.25), [
        ("1. Socioeconomic Vulnerability Index (SVI):", "[z(Early Marriage) − z(Literacy)] / 2 → strongest composite predictor (r = +0.583 Underweight, +0.550 Stunting).", C_BLUE_DARK),
        ("2. Sanitation–Water Gap:", "Water% − Sanitation% → exposes fecal contamination around water sources (r = +0.507 Underweight).", C_TEAL),
        ("3. Maternal Care Gap:", "Institutional Births (88.7%) − 4+ ANC (60.5%) = 28.2 pp gap in early preventive care.", C_AMBER),
        ("4. Nutritional Burden Index (Quarantined):", "Mean of 3 outcomes — strictly tagged descriptive_only and excluded from PCA/predictors to prevent data leakage.", C_RED),
    ], font_size=10.6, space_after=10)

    add_card(s7, Inches(0.85), Inches(5.25), Inches(5.15), Inches(1.38), bg=C_RED_BG, border=C_RED_BD)
    add_rich_bullets(s7, Inches(1.02), Inches(5.38), Inches(4.80), Inches(1.15), [
        ("Data Leakage Safeguard:", "Z-score scaling & PCA were computed strictly on the 7 predictor features (X) without any outcome variables (y) — guaranteeing zero target leakage.", C_RED),
    ], font_size=10.2, space_after=2)

    # Right Top: Scree Plot
    add_card(s7, Inches(6.40), Inches(1.25), Inches(6.28), Inches(2.75), bg=C_WHITE, border=C_BORDER)
    add_image_fit(s7, BASE_DIR / "02_Analysis_Outputs/05_Feature_Engineering_PCA/pca_scree_plot.png", Inches(6.50), Inches(1.32), Inches(6.08), Inches(2.58))

    # Right Bottom: Loadings + Summary
    add_card(s7, Inches(6.40), Inches(4.15), Inches(6.28), Inches(2.70), bg=C_WHITE, border=C_TEAL_BD)
    add_image_fit(s7, BASE_DIR / "01_Visual_Atlas/01_Main_NFHS5/pca_loadings.webp", Inches(6.50), Inches(4.25), Inches(2.65), Inches(2.50))
    add_rich_bullets(s7, Inches(9.25), Inches(4.32), Inches(3.28), Inches(2.40), [
        ("Kaiser Cutoff (λ > 1.0):", "2 orthogonal axes explain 62.70% of total variance.", C_BLUE_DARK),
        ("PC1 · 39.31% Variance:", "Socioeconomic Infrastructure (literacy -0.52, sanitation -0.48, marriage +0.44).", C_TEAL),
        ("PC2 · 23.39% Variance:", "Clinical Healthcare Delivery (institutional births -0.56, anaemia -0.50, 4+ ANC -0.40).", C_AMBER),
    ], font_size=10.0, space_after=8)

    add_footer(s7, 7)
    set_notes(s7, """[4:25 – 5:10 | 45 sec]
To capture multi-sectoral interactions, we engineered 4 indices. Our Socioeconomic Vulnerability Index correlates at r = +0.583 with underweight, and the Sanitation-Water Gap at r = +0.507. Crucially, the target-derived Nutritional Burden Index was quarantined from modeling inputs to prevent data leakage.
Running standardized PCA strictly on the 7 predictors under the Kaiser criterion (eigenvalue > 1) extracts two clean orthogonal axes explaining 62.70% of total variance: PC1 captures Socioeconomic Infrastructure (39.3%) and PC2 captures Clinical Delivery (23.4%).""")

    # ═════════════════════════════════════════════════════════════════════════
    # SLIDE 8: WORKING DASHBOARD ARCHITECTURE & LIVE DEMO CUE (5:10 – 5:45)
    # ═════════════════════════════════════════════════════════════════════════
    s8 = prs.slides.add_slide(blank)
    set_bg(s8, C_BG)
    add_header(s8, 8, "Criterion 4 · Interactive Working Application", "Live Streamlit GIS Dashboard & Decision Interface", "5:10 – 5:45 (35s)")

    # Banner CTA
    add_card(s8, Inches(0.65), Inches(1.25), Inches(12.033), Inches(0.88), bg=C_BLUE_BG, border=C_BLUE_BD)
    tb_b = s8.shapes.add_textbox(Inches(0.90), Inches(1.36), Inches(11.55), Inches(0.66))
    pb = tb_b.text_frame.paragraphs[0]
    pb.text = "LIVE DEMONSTRATION READY  ·  Local Streamlit App (localhost:8501)  +  Fast Web Backup (Vercel)"
    pb.font.name = FONT_HEADING; pb.font.size = Pt(15); pb.font.bold = True; pb.font.color.rgb = C_BLUE_DARK
    pb2 = tb_b.text_frame.add_paragraph()
    pb2.text = "Built with Python, Streamlit, Plotly MapLibre (0 API Keys), Scikit-Learn & SciPy — dynamically filters all 706 districts in real time."
    pb2.font.name = FONT_BODY; pb2.font.size = Pt(10.5); pb2.font.color.rgb = C_BODY

    # 6 Interactive Modules Grid (3x2)
    modules = [
        ("1. National Findings Overview", "Triad KPIs, boxplots, Pearson/Spearman toggle heatmap, and highest-burden districts.", C_BLUE),
        ("2. Geospatial Intelligence", "Side-by-side Stunting vs. Wasting Duality choropleth (637/641 = 99.4% match) with OSM & Clean Canvas.", C_RED),
        ("3. EDA & Scatter Studio", "Live X vs. Y bivariate OLS trendlines, r/ρ/p-values, histograms & state bar comparisons.", C_TEAL),
        ("4. Dataset & Outlier Explorer", "Real-time search, CSV export, engineered feature toggle & Tukey 1.5×IQR outlier audit.", C_AMBER),
        ("5. PCA Lab (Interactive)", "Live standardized eigen-decomposition on predictors, Kaiser λ=1 scree line & stunting biplot.", C_PURPLE),
        ("6. Insights, Outcomes & Filters", "Sidebar State/UT filter updating charts + dedicated Insights & Demo Script pages.", C_BLUE_DARK),
    ]
    for idx, (m_title, m_desc, m_col) in enumerate(modules):
        col_i = idx % 3
        row_i = idx // 3
        left = Inches(0.65 + col_i * 4.08)
        top = Inches(2.35 + row_i * 1.55)
        add_card(s8, left, top, Inches(3.88), Inches(1.38), bg=C_WHITE, border=C_BORDER)
        add_accent_bar(s8, left, top, Inches(3.88), Inches(0.06), m_col)
        tb_m = s8.shapes.add_textbox(left + Inches(0.18), top + Inches(0.15), Inches(3.52), Inches(1.12))
        tf_m = tb_m.text_frame; tf_m.word_wrap = True
        pm0 = tf_m.paragraphs[0]
        pm0.text = m_title; pm0.font.name = FONT_HEADING; pm0.font.size = Pt(12); pm0.font.bold = True; pm0.font.color.rgb = m_col
        pm1 = tf_m.add_paragraph()
        pm1.text = m_desc; pm1.font.name = FONT_BODY; pm1.font.size = Pt(10); pm1.font.color.rgb = C_BODY; pm1.space_before = Pt(4)

    # Bottom Live Demo Action Strip
    add_card(s8, Inches(0.65), Inches(5.52), Inches(12.033), Inches(1.30), bg=C_TEAL_BG, border=C_TEAL_BD)
    add_rich_bullets(s8, Inches(0.88), Inches(5.65), Inches(11.6), Inches(1.05), [
        ("What We Will Demonstrate Live After Slide 10 (3 Minutes):", "1) Switch to Geospatial Intelligence to show the 99.4% Duality map;  2) Run live OLS scatter in EDA Studio proving Sanitation (-0.583) vs. Water Paradox (-0.037);  3) Filter by Bihar vs. Gujarat in the sidebar to compare district-level interventions.", C_TEAL),
    ], font_size=11.0, space_after=2)

    add_footer(s8, 8)
    set_notes(s8, """[5:10 – 5:45 | 35 sec]
Rather than relying on static screenshots, we built an interactive Streamlit Geospatial Intelligence dashboard backed by a zero-lag Vercel web version. Every visualization serves a specific decision purpose, with 99.4% district polygon matching, live OLS scatter plots, Kaiser PCA, and a global state filter. Right after our next two summary slides, we will switch directly into Streamlit for a 3-minute live walkthrough.""")

    # ═════════════════════════════════════════════════════════════════════════
    # SLIDE 9: SIX INSIGHTS & FIVE PRACTICAL RECOMMENDATIONS (5:45 – 6:30)
    # ═════════════════════════════════════════════════════════════════════════
    s9 = prs.slides.add_slide(blank)
    set_bg(s9, C_BG)
    add_header(s9, 9, "Criterion 5 · Insights & Decision-Making", "Six Meaningful Insights & Five Actionable Recommendations", "5:45 – 6:30 (45s)")

    # Left: 6 Insights
    add_card(s9, Inches(0.65), Inches(1.25), Inches(5.90), Inches(5.60), bg=C_WHITE, border=C_BORDER)
    add_accent_bar(s9, Inches(0.65), Inches(1.25), Inches(5.90), Inches(0.06), C_BLUE)
    t9l = s9.shapes.add_textbox(Inches(0.85), Inches(1.40), Inches(5.50), Inches(0.32))
    t9l.text_frame.paragraphs[0].text = "Six Analytical Insights (Supported by Data)"
    t9l.text_frame.paragraphs[0].font.name = FONT_HEADING; t9l.text_frame.paragraphs[0].font.size = Pt(13); t9l.text_frame.paragraphs[0].font.bold = True; t9l.text_frame.paragraphs[0].font.color.rgb = C_BLUE_DARK

    add_rich_bullets(s9, Inches(0.85), Inches(1.85), Inches(5.50), Inches(4.85), [
        ("1. Stunting–Wasting Duality (r = +0.224):", "Eastern Gangetic stunting belt vs. Western wasting corridor (Gujarat 26.1%, Maharashtra 25.8%).", C_RED),
        ("2. Sanitation Shield (r = -0.583):", "Strongest protective environmental lever against underweight & stunting via enteropathy reduction.", C_TEAL),
        ("3. Female Literacy (r = -0.545):", "Empowers household diet & delays marriage across all nutrition outcomes.", C_TEAL),
        ("4. Early Marriage Risk (r = +0.481):", "Drives low birthweight; combined SVI correlates at r = +0.583 with underweight.", C_RED),
        ("5. Water Access Paradox (r = -0.037):", "97.0% ceiling effect masks point-of-use bacterial contamination.", C_AMBER),
        ("6. Two Orthogonal PCA Axes (62.7%):", "Socioeconomic infrastructure (39.3%) vs. Clinical delivery (23.4%), exposing a 28.2 pp 4+ ANC gap.", C_BLUE_DARK),
    ], font_size=11.0, space_after=11)

    # Right: 5 Recommendations
    add_card(s9, Inches(6.78), Inches(1.25), Inches(5.90), Inches(5.60), bg=C_TEAL_BG, border=C_TEAL_BD)
    add_accent_bar(s9, Inches(6.78), Inches(1.25), Inches(5.90), Inches(0.06), C_TEAL)
    t9r = s9.shapes.add_textbox(Inches(6.98), Inches(1.40), Inches(5.50), Inches(0.32))
    t9r.text_frame.paragraphs[0].text = "Five Practical Policy Recommendations"
    t9r.text_frame.paragraphs[0].font.name = FONT_HEADING; t9r.text_frame.paragraphs[0].font.size = Pt(13); t9r.text_frame.paragraphs[0].font.bold = True; t9r.text_frame.paragraphs[0].font.color.rgb = C_TEAL

    add_rich_bullets(s9, Inches(6.98), Inches(1.85), Inches(5.50), Inches(4.85), [
        ("1. Bifurcate POSHAN 2.0 Protocols:", "Deploy acute wasting CMAM/therapeutic feeding in Gujarat & Maharashtra; prioritize chronic WASH & maternal nutrition in Bihar, UP & Jharkhand.", C_INK),
        ("2. Converge SBM-G & Anganwadis:", "Target active toilet usage & fecal sludge audits in districts with >30 pp Sanitation–Water Gaps (r = +0.507).", C_INK),
        ("3. Girls' Secondary School Incentives:", "Tie Beti Bachao Beti Padhao cash transfers to Class 10+ retention in high early-marriage belts.", C_INK),
        ("4. Jal Jeevan Quality Testing:", "Shift KPIs from counting physical taps (97% median) to point-of-use coliform screening.", C_INK),
        ("5. Close the 4+ ANC Care Gap:", "Incentivize first-trimester registration & IFA supplementation to cut the 65.8% anaemia baseline.", C_INK),
    ], font_size=11.0, space_after=12)

    add_footer(s9, 9)
    set_notes(s9, """[5:45 – 6:30 | 45 sec]
Slide 9 distills our six insights into five concrete recommendations. Because stunting and wasting are geographically decoupled, POSHAN 2.0 must bifurcate: deploy acute therapeutic feeding protocols in Western India and structural WASH plus girls' secondary schooling across the Gangetic belt. We also recommend converging Swachh Bharat audits in high Sanitation-Water Gap districts, shifting Jal Jeevan Mission to microbial point-of-use testing, and closing the 28-point 4+ ANC preventive gap.""")

    # ═════════════════════════════════════════════════════════════════════════
    # SLIDE 10: PROJECT OUTCOMES & LIVE DEMO LAUNCH (6:30 – 7:00)
    # ═════════════════════════════════════════════════════════════════════════
    s10 = prs.slides.add_slide(blank)
    set_bg(s10, C_BG)
    add_header(s10, 10, "Project Outcomes & Summary", "Key Deliverables, Impact Outcomes & Live Demo Transition", "6:30 – 7:00 (30s)")

    outcomes = [
        ("Outcome 1 · Audited Data Asset", "706 × 18 Clean Store", "Zero missing analytical data, 123 verified outliers preserved, leakage-quarantined features.", C_BLUE, C_BLUE_BG, C_BLUE_BD),
        ("Outcome 2 · Scientific Discovery", "Duality & Water Paradox", "Proved stunting ≠ wasting (r=+0.224) and resolved the 97% water ceiling effect.", C_RED, C_RED_BG, C_RED_BD),
        ("Outcome 3 · Latent Factor Model", "62.70% PCA Explained", "Compressed 7 predictors into 2 orthogonal policy axes; VIF ≤ 2.50 verified.", C_TEAL, C_TEAL_BG, C_TEAL_BD),
        ("Outcome 4 · Working GIS Tool", "99.4% Mapped Live App", "Interactive Streamlit dashboard + instant Vercel web portal + 468-chart visual atlas.", C_AMBER, C_AMBER_BG, C_AMBER_BD),
    ]
    for i, (lbl, val, sub, col, bgc, bdc) in enumerate(outcomes):
        add_kpi_card(s10, Inches(0.65 + (i % 2) * 6.10), Inches(1.30 + (i // 2) * 1.58), Inches(5.93), Inches(1.40), lbl, val, sub, accent=col, bg=bgc, border=bdc)

    # Closing Demo & Q&A Banner
    add_card(s10, Inches(0.65), Inches(4.65), Inches(12.033), Inches(2.15), bg=C_WHITE, border=C_BLUE_BD, border_pt=1.5)
    add_accent_bar(s10, Inches(0.65), Inches(4.65), Inches(0.10), Inches(2.15), C_BLUE)
    tb10 = s10.shapes.add_textbox(Inches(0.95), Inches(4.82), Inches(11.45), Inches(1.85))
    tf10 = tb10.text_frame; tf10.word_wrap = True
    p10_0 = tf10.paragraphs[0]
    p10_0.text = "Thank You — Switching Now to Our Live Streamlit Dashboard Demonstration"
    p10_0.font.name = FONT_HEADING; p10_0.font.size = Pt(20); p10_0.font.bold = True; p10_0.font.color.rgb = C_INK

    p10_1 = tf10.add_paragraph()
    p10_1.text = "Reproducible Suite: dashboard/app.py (localhost:8501) · index.html (Vercel) · 468 WebP Atlas · Technical Report & Phase 3 Guide PDF"
    p10_1.font.name = FONT_MONO; p10_1.font.size = Pt(9.5); p10_1.font.bold = True; p10_1.font.color.rgb = C_BLUE_DARK; p10_1.space_before = Pt(8)

    p10_2 = tf10.add_paragraph()
    p10_2.text = "Remaining Allocation:  3:00 Live Interactive Dashboard Walkthrough (GIS Map, OLS Scatter, PCA & State Filter)  +  5:00 Jury Questions & Answers"
    p10_2.font.name = FONT_BODY; p10_2.font.size = Pt(11.5); p10_2.font.color.rgb = C_BODY; p10_2.space_before = Pt(8)

    add_footer(s10, 10)
    set_notes(s10, """[6:30 – 7:00 | 30 sec]
To conclude our slide summary, Project NIErnaya delivers four validated outcomes: an audited 706-district engineered dataset, statistical proof of the Stunting–Wasting Duality and Water Paradox, a leakage-free 2-axis PCA vulnerability framework, and this live decision-support platform.
We will now spend the next 3 minutes demonstrating the live Streamlit dashboard at localhost:8501, followed by your questions.""")

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    prs.save(OUT_PATH)
    print(f"✔ Generated Phase 3 Light-Theme PPTX: {OUT_PATH} ({OUT_PATH.stat().st_size:,} bytes, {len(prs.slides)} slides)")


if __name__ == "__main__":
    create_phase3_deck()
