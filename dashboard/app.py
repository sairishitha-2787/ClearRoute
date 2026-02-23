"""
ClearRoute -- Analytics Dashboard
Hyderabad Waste Management AI Project
Run from project root: python -m streamlit run dashboard/app.py
"""

import os
import warnings
warnings.filterwarnings("ignore")

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import folium
import streamlit as st
from pathlib import Path

try:
    from streamlit_folium import st_folium
    HAS_FOLIUM = True
except ImportError:
    HAS_FOLIUM = False

# =============================================================================
# PAGE CONFIG  (must be first Streamlit call)
# =============================================================================
st.set_page_config(
    page_title="ClearRoute",
    layout="wide",
    initial_sidebar_state="expanded",
)

# =============================================================================
# CUSTOM CSS
# =============================================================================
CUSTOM_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;600;700;800&family=DM+Sans:wght@300;400;500&family=Plus+Jakarta+Sans:wght@600;700;800&display=swap');

/* ---- Page background ---- */
[data-testid="stAppViewContainer"] {
    background: linear-gradient(135deg, #fff0f6 0%, #f0fdfb 50%, #f4faf0 100%);
    font-family: 'DM Sans', sans-serif;
}

/* ---- Sidebar ---- */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg,
        rgba(255,240,246,0.97) 0%,
        rgba(240,253,251,0.97) 100%);
    backdrop-filter: blur(20px);
    border-right: 1px solid rgba(255,111,175,0.15);
}
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
    color: #2B2D42;
}

/* ---- Glass KPI card ---- */
.cr-card {
    background: rgba(255,255,255,0.72);
    backdrop-filter: blur(16px);
    border: 1px solid rgba(255,111,175,0.18);
    border-radius: 20px;
    padding: 22px 22px 18px;
    box-shadow: 0 8px 28px rgba(255,111,175,0.09);
    animation: fadeUp 0.5s ease both;
    transition: transform 0.25s, box-shadow 0.25s, border-color 0.25s;
    overflow: hidden;
    position: relative;
}
.cr-card:hover {
    transform: translateY(-4px);
    box-shadow: 0 16px 40px rgba(20,184,166,0.16);
    border-color: rgba(20,184,166,0.35);
}

/* Gradient accent strip at top of each KPI card */
.cr-kpi-accent {
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 3px;
    background: linear-gradient(90deg, #FF6FAF, #14B8A6, #9DC08B);
    border-radius: 20px 20px 0 0;
}

@keyframes fadeUp {
    from { opacity: 0; transform: translateY(16px); }
    to   { opacity: 1; transform: translateY(0); }
}
.cr-card:nth-child(1) { animation-delay: 0.05s; }
.cr-card:nth-child(2) { animation-delay: 0.10s; }
.cr-card:nth-child(3) { animation-delay: 0.15s; }
.cr-card:nth-child(4) { animation-delay: 0.20s; }

/* ---- KPI typography ---- */
.cr-kpi-value {
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: 2.4rem;
    font-weight: 800;
    color: #0F172A;
    line-height: 1;
    margin-bottom: 6px;
    font-variant-numeric: tabular-nums;
}
.cr-kpi-label {
    font-size: 0.7rem;
    text-transform: uppercase;
    letter-spacing: 1.2px;
    color: #2B2D42;
    opacity: 0.65;
    font-weight: 600;
    margin-bottom: 10px;
}

/* ---- Delta badges ---- */
.cr-delta-up {
    display: inline-block;
    background: rgba(20,184,166,0.12);
    color: #14B8A6;
    border: 1px solid rgba(20,184,166,0.25);
    border-radius: 6px;
    padding: 3px 10px;
    font-size: 0.72rem;
    font-weight: 600;
}
.cr-delta-down {
    display: inline-block;
    background: rgba(255,111,175,0.10);
    color: #FF6FAF;
    border: 1px solid rgba(255,111,175,0.25);
    border-radius: 6px;
    padding: 3px 10px;
    font-size: 0.72rem;
    font-weight: 600;
}

/* ---- Section title (gradient text) ---- */
.cr-section-title {
    font-family: 'Syne', sans-serif;
    font-size: 1.15rem;
    font-weight: 700;
    background: linear-gradient(90deg, #FF6FAF 0%, #14B8A6 60%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    margin-bottom: 4px;
    display: inline-block;
}

/* ---- Section divider ---- */
.cr-divider {
    font-size: 0.65rem;
    text-transform: uppercase;
    letter-spacing: 1.5px;
    color: #14B8A6;
    font-weight: 700;
    border-bottom: 1px solid rgba(20,184,166,0.20);
    padding-bottom: 8px;
    margin-bottom: 16px;
    margin-top: 24px;
}

/* ---- Insight box ---- */
.cr-insight {
    background: rgba(20,184,166,0.06);
    border: 1px solid rgba(20,184,166,0.18);
    border-left: 3px solid #14B8A6;
    border-radius: 12px;
    padding: 14px 18px;
    font-size: 0.85rem;
    color: #0F172A;
    line-height: 1.65;
    animation: fadeUp 0.6s ease 0.3s both;
}

/* ---- Fill level badges ---- */
.badge-high   { background: rgba(255,111,175,0.14); color: #FF6FAF; padding: 2px 8px;
    border-radius: 5px; font-size: 0.7rem; font-weight: 700;
    border: 1px solid rgba(255,111,175,0.28); }
.badge-medium { background: rgba(20,184,166,0.11); color: #14B8A6; padding: 2px 8px;
    border-radius: 5px; font-size: 0.7rem; font-weight: 700;
    border: 1px solid rgba(20,184,166,0.28); }
.badge-low    { background: rgba(157,192,139,0.14); color: #5C9457; padding: 2px 8px;
    border-radius: 5px; font-size: 0.7rem; font-weight: 700;
    border: 1px solid rgba(157,192,139,0.28); }

/* ---- Tab bar ---- */
[data-baseweb="tab-list"] {
    gap: 4px;
    background: rgba(255,255,255,0.55);
    backdrop-filter: blur(10px);
    border-radius: 12px;
    padding: 4px;
    border: 1px solid rgba(255,111,175,0.12);
    margin-bottom: 8px;
}
[data-baseweb="tab"] {
    border-radius: 8px !important;
    color: #2B2D42 !important;
    font-weight: 600 !important;
    font-size: 0.82rem !important;
    padding: 6px 18px !important;
    transition: all 0.2s !important;
}
[aria-selected="true"][data-baseweb="tab"] {
    background: linear-gradient(135deg,
        rgba(255,111,175,0.16) 0%,
        rgba(20,184,166,0.16) 100%) !important;
    color: #0F172A !important;
    box-shadow: 0 2px 14px rgba(255,111,175,0.18) !important;
}

/* ---- Sidebar logo ---- */
.cr-logo-bar {
    display: flex;
    align-items: center;
    gap: 10px;
    margin-bottom: 2px;
    padding: 2px 0;
}
.cr-logo-dot {
    width: 10px;
    height: 10px;
    border-radius: 50%;
    background: linear-gradient(135deg, #FF6FAF, #14B8A6);
    box-shadow: 0 0 8px rgba(255,111,175,0.55);
    animation: cr_glow 2s ease-in-out infinite;
    flex-shrink: 0;
}
@keyframes cr_glow {
    0%,100% { box-shadow: 0 0 6px rgba(255,111,175,0.45); }
    50%      { box-shadow: 0 0 14px rgba(20,184,166,0.70); }
}
.cr-logo-text {
    font-family: 'Syne', sans-serif;
    font-size: 1.05rem;
    font-weight: 800;
    background: linear-gradient(90deg, #FF6FAF, #14B8A6);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
}

/* ---- Scrollbar ---- */
::-webkit-scrollbar { width: 4px; }
::-webkit-scrollbar-track { background: transparent; }
::-webkit-scrollbar-thumb {
    background: linear-gradient(#FF6FAF, #14B8A6);
    border-radius: 2px;
}
</style>
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

# =============================================================================
# PATHS
# =============================================================================
BASE   = Path(__file__).parent.parent
PROC   = BASE / "outputs" / "processed"
FIGS   = BASE / "outputs" / "figures"
MODELS = BASE / "outputs" / "models"
DATA   = BASE / "data"   / "processed"

# =============================================================================
# DATA LOADING
# =============================================================================
@st.cache_data
def load_all_data():
    files = {
        "master":       (DATA   / "hyderabad_waste_master.csv",   True),
        "opt_monthly":  (PROC   / "optimization_monthly.csv",     False),
        "opt_results":  (PROC   / "optimization_results.csv",     True),
        "opt_zonetype": (PROC   / "optimization_by_zonetype.csv", False),
        "sensitivity":  (PROC   / "sensitivity_results.csv",      False),
        "anomalies":    (PROC   / "anomalies.csv",                True),
        "recycling":    (PROC   / "recycling_results.csv",        False),
        "scenarios":    (PROC   / "recycling_scenarios.csv",      False),
        "model_results":(MODELS / "model_results.csv",            False),
    }
    missing = [k for k, (p, _) in files.items() if not p.exists()]
    if missing:
        st.error(
            f"Missing output files: {', '.join(missing)}.\n\n"
            "Run modules 01 through 06 first, then re-launch the dashboard."
        )
        st.stop()

    out = {}
    for k, (path, has_date) in files.items():
        kwargs = {"parse_dates": ["date"]} if has_date else {}
        out[k] = pd.read_csv(path, **kwargs)
    return out


D             = load_all_data()
master        = D["master"]
opt_monthly   = D["opt_monthly"]
opt_results   = D["opt_results"]
opt_zonetype  = D["opt_zonetype"]
sensitivity   = D["sensitivity"]
anomalies     = D["anomalies"]
recycling     = D["recycling"]
scenarios     = D["scenarios"]
model_results = D["model_results"]

# =============================================================================
# BRAND COLORS & HELPER FUNCTIONS
# =============================================================================
_PINK = "#FF6FAF"
_TEAL = "#14B8A6"
_SAGE = "#9DC08B"
_NAVY = "#0F172A"
_DEEP = "#2B2D42"
_BLUE = "#1E3A8A"

# Folium map CSS (injected once per map into <head>)
_FOLIUM_CSS = """
<style>
@keyframes cr_pulse_pink {
    0%,100% { box-shadow: 0 0 4px #FF6FAF88, 0 0 0 0 #FF6FAF33; }
    50%      { box-shadow: 0 0 10px #FF6FAFcc, 0 0 0 5px #FF6FAF11; }
}
@keyframes cr_pulse_teal {
    0%,100% { box-shadow: 0 0 4px #14B8A688, 0 0 0 0 #14B8A633; }
    50%      { box-shadow: 0 0 10px #14B8A6cc, 0 0 0 5px #14B8A611; }
}
@keyframes cr_pulse_sage {
    0%,100% { box-shadow: 0 0 4px #9DC08B88, 0 0 0 0 #9DC08B33; }
    50%      { box-shadow: 0 0 10px #9DC08Bcc, 0 0 0 5px #9DC08B11; }
}
.crdot-pink { animation: cr_pulse_pink 2.0s ease-in-out infinite; }
.crdot-teal { animation: cr_pulse_teal 1.8s ease-in-out infinite; }
.crdot-sage { animation: cr_pulse_sage 2.2s ease-in-out infinite; }
</style>
"""

_DOT_CLASS = {_PINK: "crdot-pink", _TEAL: "crdot-teal", _SAGE: "crdot-sage"}


def add_folium_css(m):
    """Inject pulse animation CSS into a Folium map's <head>."""
    m.get_root().header.add_child(folium.Element(_FOLIUM_CSS))


def pulsing_dot(color, size=13):
    """Return a pulsing DivIcon Folium marker in the given brand color."""
    cls = _DOT_CLASS.get(color, "crdot-teal")
    return folium.DivIcon(
        html=(
            f'<div class="{cls}" style="'
            f'width:{size}px;height:{size}px;border-radius:50%;'
            f'background:{color};border:2px solid rgba(255,255,255,0.9);'
            f'"></div>'
        ),
        icon_size=(size, size),
        icon_anchor=(size // 2, size // 2),
    )


def fill_color_hex(v):
    return _PINK if v > 80 else _TEAL if v > 60 else _SAGE


def tertile_color_hex(val, series, is_fill=False):
    if is_fill:
        return fill_color_hex(val)
    q33 = series.quantile(0.33)
    q67 = series.quantile(0.67)
    return _PINK if val >= q67 else _TEAL if val >= q33 else _SAGE


def kpi_card(value, label, delta=None, delta_type="up"):
    delta_html = ""
    if delta:
        cls   = "cr-delta-up" if delta_type == "up" else "cr-delta-down"
        arrow = "&#8593;" if delta_type == "up" else "&#8595;"
        delta_html = f'<div class="{cls}">{arrow} {delta}</div>'
    return f"""
    <div class="cr-card">
        <div class="cr-kpi-accent"></div>
        <div class="cr-kpi-label">{label}</div>
        <div class="cr-kpi-value">{value}</div>
        {delta_html}
    </div>
    """


def section_divider(text):
    st.markdown(f'<div class="cr-divider">{text}</div>', unsafe_allow_html=True)


def insight_box(text):
    st.markdown(f'<div class="cr-insight">{text}</div>', unsafe_allow_html=True)


def fmt_inr(v):
    """Format rupee value in Indian notation."""
    if v >= 1e7:
        return f"Rs {v / 1e7:.2f} Cr"
    if v >= 1e5:
        return f"Rs {v / 1e5:.1f} L"
    return f"Rs {v:,.0f}"


def show_fig(fname, caption=None, use_container_width=True):
    """Display a pre-computed PNG figure."""
    fp = FIGS / fname
    if fp.exists():
        if caption:
            st.caption(caption)
        st.image(str(fp), use_container_width=use_container_width)
    else:
        st.warning(f"Figure not found: {fname}  -- re-run the relevant module.")


# Plotly base layout applied to every chart
PLOTLY_BASE = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(family="DM Sans", color=_NAVY),
    colorway=[_TEAL, _PINK, _SAGE, _NAVY, _BLUE],
    margin=dict(t=48, b=40, l=48, r=24),
)


# Per-zone aggregate (used across tabs)
@st.cache_data
def build_zones_summary(df):
    return (
        df.groupby(["zone_id", "zone_name", "zone_type", "latitude", "longitude"])
        .agg(
            avg_fill      = ("fill_level_percent",     "mean"),
            avg_waste     = ("waste_generated_kg",     "mean"),
            total_cost    = ("total_operational_cost", "sum"),
            total_revenue = ("recycling_revenue",      "sum"),
        )
        .reset_index()
    )


zones_summary = build_zones_summary(master)

# Global KPIs (unfiltered -- from full optimization run)
_total_static  = opt_monthly["trips_static"].sum()
_total_ai      = opt_monthly["trips_ai"].sum()
TRIP_REDUC_PCT = (1 - _total_ai / _total_static) * 100
COST_SAVED     = opt_monthly["cost_saved"].sum()
CO2_AVOIDED    = opt_monthly["co2_avoided"].sum()
FUEL_SAVED     = opt_monthly["fuel_saved"].sum()
TRIPS_SAVED    = int(_total_static - _total_ai)
N_ANOMALIES    = len(anomalies)
FEST_ANOM      = int((anomalies["festival_flag"] == 1).sum())
FEST_PCT       = FEST_ANOM / N_ANOMALIES * 100
ANNUAL_OPEX    = master["total_operational_cost"].sum()

# =============================================================================
# SIDEBAR -- GLOBAL FILTERS
# =============================================================================
with st.sidebar:
    st.markdown(
        '<div class="cr-logo-bar">'
        '<div class="cr-logo-dot"></div>'
        '<span class="cr-logo-text">ClearRoute</span>'
        '</div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<p style="font-size:0.74rem;color:#2B2D42;opacity:0.65;margin:0 0 2px;">'
        "Techno-Economic Analysis of AI-Driven<br>Waste Collection Optimization</p>",
        unsafe_allow_html=True,
    )
    st.markdown(
        '<p style="font-size:0.7rem;font-weight:700;color:#14B8A6;'
        'letter-spacing:0.06em;margin:0;">'
        "Hyderabad, TG &middot; 80 Zones &middot; 2025</p>",
        unsafe_allow_html=True,
    )
    st.markdown(
        '<hr style="border:none;border-top:1px solid rgba(255,111,175,0.2);margin:14px 0;">',
        unsafe_allow_html=True,
    )

    ZONE_TYPES_ALL = ["Residential", "Commercial", "Market"]
    sel_zones = st.multiselect(
        "Zone Type", ZONE_TYPES_ALL, default=ZONE_TYPES_ALL, key="zt_filter"
    )
    if not sel_zones:
        sel_zones = ZONE_TYPES_ALL

    month_range = st.slider("Month Range", 1, 12, (1, 12), key="month_filter")

    st.markdown(
        '<hr style="border:none;border-top:1px solid rgba(255,111,175,0.2);margin:14px 0;">',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<p style="font-size:0.68rem;color:#2B2D42;opacity:0.5;">'
        "Figures loaded from outputs/figures/</p>",
        unsafe_allow_html=True,
    )
    if not HAS_FOLIUM:
        st.warning("For interactive maps:\n`pip install streamlit-folium`")

# =============================================================================
# FILTERED VIEWS  (re-evaluated on every sidebar change)
# =============================================================================
mf = master[
    master["zone_type"].isin(sel_zones) &
    master["month"].between(month_range[0], month_range[1])
].copy()

anom_f = anomalies[
    anomalies["zone_type"].isin(sel_zones) &
    anomalies["date"].dt.month.between(month_range[0], month_range[1])
].copy()

opt_m_f = opt_monthly[
    opt_monthly["month_num"].between(month_range[0], month_range[1])
].copy()

zones_f = zones_summary[zones_summary["zone_type"].isin(sel_zones)].copy()

rec_f = recycling[
    recycling["month"].between(month_range[0], month_range[1])
].copy()

# =============================================================================
# TABS
# =============================================================================
tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
    "Overview", "Zone Map", "ML Models", "AI vs Static", "Anomalies", "Recycling",
])


# -----------------------------------------------------------------------------
# TAB 1  OVERVIEW
# -----------------------------------------------------------------------------
with tab1:
    st.markdown(
        '<div class="cr-section-title">ClearRoute Performance Overview</div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<p style="font-size:0.85rem;color:#2B2D42;opacity:0.7;margin-bottom:12px;">'
        "Hyderabad &middot; 80 Zones &middot; 365-day AI Dispatch Simulation</p>",
        unsafe_allow_html=True,
    )

    section_divider("Key Performance Indicators")

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown(kpi_card(
            f"{TRIP_REDUC_PCT:.1f}%",
            "Trips Reduced",
            delta=f"vs {int(_total_static):,} static trips",
            delta_type="up",
        ), unsafe_allow_html=True)
    with c2:
        st.markdown(kpi_card(
            fmt_inr(COST_SAVED),
            "Annual Savings",
            delta="fuel + labor combined",
            delta_type="up",
        ), unsafe_allow_html=True)
    with c3:
        st.markdown(kpi_card(
            f"{int(CO2_AVOIDED):,} kg",
            "CO2 Avoided",
            delta="per year, all zones",
            delta_type="up",
        ), unsafe_allow_html=True)
    with c4:
        st.markdown(kpi_card(
            f"{N_ANOMALIES:,}",
            "Anomalies Flagged",
            delta=f"{FEST_PCT:.0f}% on festival dates",
            delta_type="down",
        ), unsafe_allow_html=True)

    section_divider("Zone Fill Level Map -- Top 10 Zones by Fill")

    map_col, bar_col = st.columns([1.4, 1], gap="medium")

    with map_col:
        if HAS_FOLIUM:
            m1 = folium.Map(
                location=[17.42, 78.44],
                zoom_start=11,
                tiles="CartoDB positron",
            )
            add_folium_css(m1)
            for _, row in zones_f.iterrows():
                fc = fill_color_hex(row["avg_fill"])
                popup_html = (
                    '<div style="font-family:\'DM Sans\',sans-serif;font-size:12px;'
                    'color:#0F172A;min-width:155px;">'
                    f'<b style="font-size:13px;">{row["zone_name"]}</b><br>'
                    f'<span style="opacity:0.6;">Type:</span> {row["zone_type"]}<br>'
                    f'<span style="opacity:0.6;">Avg Fill:</span> {row["avg_fill"]:.1f}%<br>'
                    f'<span style="opacity:0.6;">Avg Waste:</span> {row["avg_waste"]:.0f} kg'
                    '</div>'
                )
                folium.Marker(
                    location=[row["latitude"], row["longitude"]],
                    icon=pulsing_dot(fc),
                    popup=folium.Popup(popup_html, max_width=220),
                    tooltip=f"{row['zone_name']}  |  {row['avg_fill']:.1f}%",
                ).add_to(m1)

            legend_html = (
                '<div style="position:fixed;bottom:24px;left:24px;z-index:9999;'
                'background:rgba(255,255,255,0.96);padding:12px 16px;'
                'border-radius:14px;'
                'box-shadow:0 4px 20px rgba(255,111,175,0.14);'
                'border:1px solid rgba(255,111,175,0.18);'
                'font-family:\'DM Sans\',sans-serif;font-size:12px;line-height:2;">'
                '<b style="color:#0F172A;">Avg Fill Level</b><br>'
                '<span style="color:#FF6FAF;">&#9679;</span>&nbsp;&gt; 80% Critical<br>'
                '<span style="color:#14B8A6;">&#9679;</span>&nbsp;60 - 80% Moderate<br>'
                '<span style="color:#9DC08B;">&#9679;</span>&nbsp;&lt; 60% Normal'
                '</div>'
            )
            m1.get_root().html.add_child(folium.Element(legend_html))
            st_folium(m1, height=400, use_container_width=True)
        else:
            show_fig(
                "01_data_overview.png",
                caption="Zone overview (install streamlit-folium for interactive map)",
            )

    with bar_col:
        top10 = zones_f.nlargest(10, "avg_fill").sort_values("avg_fill")
        bar_colors_top = [
            _PINK if v > 80 else _TEAL if v > 60 else _SAGE
            for v in top10["avg_fill"]
        ]
        fig_top10 = go.Figure(go.Bar(
            y=top10["zone_name"],
            x=top10["avg_fill"],
            orientation="h",
            marker_color=bar_colors_top,
            text=[f"{v:.1f}%" for v in top10["avg_fill"]],
            textposition="outside",
            cliponaxis=False,
        ))
        fig_top10.update_layout(
            **PLOTLY_BASE,
            title=dict(text="Top 10 Zones by Avg Fill Level", font=dict(size=13)),
            xaxis=dict(title="Avg Fill Level (%)", range=[0, 115]),
            height=400,
            showlegend=False,
        )
        st.plotly_chart(fig_top10, use_container_width=True)

    section_divider("Monthly Cost -- Static vs AI Dispatch")

    fig_monthly = go.Figure()
    fig_monthly.add_trace(go.Bar(
        name="Static Schedule",
        x=opt_m_f["Month"],
        y=opt_m_f["cost_static"] / 1e5,
        marker_color=_PINK,
        opacity=0.88,
    ))
    fig_monthly.add_trace(go.Bar(
        name="AI Dispatch",
        x=opt_m_f["Month"],
        y=opt_m_f["cost_ai"] / 1e5,
        marker_color=_TEAL,
        opacity=0.88,
    ))
    fig_monthly.update_layout(
        **PLOTLY_BASE,
        title=dict(
            text="Monthly Operational Cost: Static vs AI Dispatch (Lakhs Rs)",
            font=dict(size=13),
        ),
        barmode="group",
        xaxis_title="Month",
        yaxis_title="Cost (Lakhs Rs)",
        height=380,
        legend=dict(orientation="h", y=1.06),
    )
    st.plotly_chart(fig_monthly, use_container_width=True)


# -----------------------------------------------------------------------------
# TAB 2  ZONE MAP
# -----------------------------------------------------------------------------
with tab2:
    st.markdown(
        '<div class="cr-section-title">Zone Intelligence Map</div>',
        unsafe_allow_html=True,
    )

    col_option = st.radio(
        "Colour zones by",
        ["fill_level_percent", "waste_generated_kg", "total_operational_cost", "recycling_revenue"],
        horizontal=True,
        format_func=lambda x: {
            "fill_level_percent":     "Fill Level (%)",
            "waste_generated_kg":     "Avg Waste (kg)",
            "total_operational_cost": "Total OPEX (Rs)",
            "recycling_revenue":      "Recycling Revenue (Rs)",
        }[x],
    )

    col_map = {
        "fill_level_percent":     "avg_fill",
        "waste_generated_kg":     "avg_waste",
        "total_operational_cost": "total_cost",
        "recycling_revenue":      "total_revenue",
    }
    map_col_name = col_map[col_option]

    col_label_map = {
        "avg_fill":      lambda v: f"Avg Fill: {v:.1f}%",
        "avg_waste":     lambda v: f"Avg Waste: {v:.0f} kg",
        "total_cost":    lambda v: f"Total OPEX: {fmt_inr(v)}",
        "total_revenue": lambda v: f"Revenue: {fmt_inr(v)}",
    }

    if HAS_FOLIUM:
        is_fill_col = col_option == "fill_level_percent"
        ser = zones_f[map_col_name]
        m2 = folium.Map(location=[17.42, 78.44], zoom_start=11, tiles="CartoDB positron")
        add_folium_css(m2)
        for _, row in zones_f.iterrows():
            fc  = tertile_color_hex(row[map_col_name], ser, is_fill=is_fill_col)
            lbl = col_label_map[map_col_name](row[map_col_name])
            popup_html = (
                '<div style="font-family:\'DM Sans\',sans-serif;font-size:12px;color:#0F172A;">'
                f'<b>{row["zone_name"]}</b><br>'
                f'Type: {row["zone_type"]}<br>{lbl}'
                '</div>'
            )
            folium.Marker(
                location=[row["latitude"], row["longitude"]],
                icon=pulsing_dot(fc, size=12),
                popup=folium.Popup(popup_html, max_width=220),
                tooltip=f"{row['zone_name']}  |  {lbl}",
            ).add_to(m2)

        legend2_html = (
            '<div style="position:fixed;bottom:24px;left:24px;z-index:9999;'
            'background:rgba(255,255,255,0.96);padding:12px 16px;'
            'border-radius:14px;'
            'box-shadow:0 4px 20px rgba(255,111,175,0.14);'
            'border:1px solid rgba(255,111,175,0.18);'
            'font-family:\'DM Sans\',sans-serif;font-size:12px;line-height:2;">'
            '<b style="color:#0F172A;">Zone Tier</b><br>'
            '<span style="color:#FF6FAF;">&#9679;</span>&nbsp;High (top tertile)<br>'
            '<span style="color:#14B8A6;">&#9679;</span>&nbsp;Medium<br>'
            '<span style="color:#9DC08B;">&#9679;</span>&nbsp;Low'
            '</div>'
        )
        m2.get_root().html.add_child(folium.Element(legend2_html))
        st_folium(m2, height=480, use_container_width=True)
    else:
        st.info("Install streamlit-folium for the interactive zone map: `pip install streamlit-folium`")

    section_divider("Zone Summary Statistics  (filtered view)")

    k1, k2, k3, k4 = st.columns(4)
    n_critical = int((zones_f["avg_fill"] > 80).sum())
    with k1:
        st.markdown(kpi_card(
            f"{zones_f['avg_fill'].mean():.1f}%",
            "Avg Fill Level",
            delta=f"{n_critical} zones critical",
            delta_type="down" if n_critical > 0 else "up",
        ), unsafe_allow_html=True)
    with k2:
        st.markdown(kpi_card(
            f"{zones_f['avg_waste'].mean():.0f} kg",
            "Avg Daily Waste / Zone",
        ), unsafe_allow_html=True)
    with k3:
        st.markdown(kpi_card(
            fmt_inr(zones_f["total_cost"].sum()),
            "Total OPEX (Filtered)",
        ), unsafe_allow_html=True)
    with k4:
        st.markdown(kpi_card(
            fmt_inr(zones_f["total_revenue"].sum()),
            "Total Recycling Revenue",
        ), unsafe_allow_html=True)

    section_divider("Zone Scatter -- Avg Waste vs Fill Level")
    fig_scatter = go.Figure(go.Scatter(
        x=zones_f["avg_waste"],
        y=zones_f["avg_fill"],
        mode="markers+text",
        text=zones_f["zone_name"],
        textposition="top center",
        textfont=dict(size=7),
        marker=dict(
            size=12,
            color=zones_f["avg_fill"],
            colorscale=[[0, _SAGE], [0.5, _TEAL], [1, _PINK]],
            colorbar=dict(title="Avg Fill %", thickness=12),
            line=dict(color="white", width=1),
            opacity=0.85,
        ),
        hovertemplate=(
            "<b>%{text}</b><br>"
            "Avg Waste: %{x:.1f} kg<br>"
            "Avg Fill: %{y:.1f}%<extra></extra>"
        ),
    ))
    fig_scatter.update_layout(
        **PLOTLY_BASE,
        title=dict(text="Zone Scatter: Avg Daily Waste vs Avg Fill Level", font=dict(size=13)),
        xaxis_title="Avg Daily Waste (kg)",
        yaxis_title="Avg Fill Level (%)",
        height=440,
    )
    st.plotly_chart(fig_scatter, use_container_width=True)


# -----------------------------------------------------------------------------
# TAB 3  ML MODELS
# -----------------------------------------------------------------------------
with tab3:
    st.markdown(
        '<div class="cr-section-title">Machine Learning Model Performance</div>',
        unsafe_allow_html=True,
    )

    horizon = st.radio(
        "Prediction Horizon",
        ["daily", "weekly", "monthly"],
        horizontal=True,
        format_func=str.title,
    )

    fig_name_map = {
        "daily":   "02_model_comparison_daily.png",
        "weekly":  "02_model_comparison_weekly.png",
        "monthly": "02_model_comparison_monthly.png",
    }
    show_fig(fig_name_map[horizon])

    section_divider("Model Results Table  (best R\u00b2 highlighted)")

    sub = model_results[model_results["horizon"] == horizon].copy()
    best_idx = sub.groupby("target")["R2"].idxmax().values

    def highlight_best_row(row):
        if row.name in best_idx:
            return [
                f"background-color:rgba(20,184,166,0.18);"
                f"font-weight:600;color:{_NAVY};"
            ] * len(row)
        return [""] * len(row)

    styled_sub = (
        sub[["model", "target", "MAE", "RMSE", "R2"]]
        .style
        .apply(highlight_best_row, axis=1)
        .format({"MAE": "{:.4f}", "RMSE": "{:.4f}", "R2": "{:.4f}"})
    )
    st.dataframe(styled_sub, use_container_width=True, hide_index=True)

    feat_col, ins_col = st.columns([1.1, 1], gap="medium")
    with feat_col:
        section_divider("Feature Importance  (XGBoost Daily)")
        show_fig("02_feature_importance.png")

    with ins_col:
        section_divider("Model Insight")
        bw = sub[sub["target"] == "waste_generated_kg"].sort_values("R2", ascending=False).iloc[0]
        bf = sub[sub["target"] == "fill_level_percent"].sort_values("R2", ascending=False).iloc[0]
        insight_box(
            f"<b>{horizon.title()} Horizon:</b><br>"
            f"For <i>waste_generated_kg</i>, <b>{bw['model']}</b> achieves the highest "
            f"R&sup2; of <b>{bw['R2']:.4f}</b> (MAE = {bw['MAE']:.2f} kg).<br><br>"
            f"For <i>fill_level_percent</i>, <b>{bf['model']}</b> leads with "
            f"R&sup2; = <b>{bf['R2']:.4f}</b> (MAE = {bf['MAE']:.2f}%).<br><br>"
            f"XGBoost dominates all horizons by capturing non-linear interactions "
            f"between festival flags, seasonal factors, and zone-specific rolling "
            f"averages -- explaining its edge over linear and ensemble baselines."
        )

    section_divider("Interactive R\u00b2 Comparison Across Horizons")
    pivot_r2 = (
        model_results[model_results["target"] == "waste_generated_kg"]
        .pivot(index="model", columns="horizon", values="R2")
        .reset_index()
    )
    fig_r2 = go.Figure()
    colors_r2 = [_TEAL, _PINK, _SAGE]
    for col, clr in zip(["daily", "weekly", "monthly"], colors_r2):
        if col in pivot_r2.columns:
            fig_r2.add_trace(go.Bar(
                name=col.title(),
                x=pivot_r2["model"],
                y=pivot_r2[col],
                marker_color=clr,
                opacity=0.88,
                text=[f"{v:.4f}" for v in pivot_r2[col]],
                textposition="outside",
                cliponaxis=False,
            ))
    fig_r2.update_layout(
        **PLOTLY_BASE,
        title=dict(text="R\u00b2 by Model & Horizon (waste_generated_kg target)", font=dict(size=13)),
        barmode="group",
        xaxis_title="Model",
        yaxis_title="R\u00b2",
        yaxis=dict(range=[0.9, 1.0]),
        legend=dict(orientation="h", y=1.06),
        height=380,
    )
    st.plotly_chart(fig_r2, use_container_width=True)


# -----------------------------------------------------------------------------
# TAB 4  AI vs STATIC
# -----------------------------------------------------------------------------
with tab4:
    st.markdown(
        '<div class="cr-section-title">AI Dispatch vs Static Schedule</div>',
        unsafe_allow_html=True,
    )

    section_divider("Annual Impact Summary")

    t1, t2, t3 = st.columns(3)
    with t1:
        st.markdown(kpi_card(
            f"{TRIPS_SAVED:,}",
            "Trips Saved",
            delta=f"{TRIP_REDUC_PCT:.1f}% reduction in fleet dispatches",
            delta_type="up",
        ), unsafe_allow_html=True)
    with t2:
        st.markdown(kpi_card(
            fmt_inr(COST_SAVED),
            "Annual Cost Saved",
            delta=f"Fuel: {FUEL_SAVED:,.0f} L saved",
            delta_type="up",
        ), unsafe_allow_html=True)
    with t3:
        st.markdown(kpi_card(
            f"{int(CO2_AVOIDED):,} kg",
            "CO2 Avoided",
            delta="0 overflow events recorded",
            delta_type="up",
        ), unsafe_allow_html=True)

    section_divider("Module 3 Analysis Figures")

    r1c1, r1c2 = st.columns(2, gap="medium")
    r2c1, r2c2 = st.columns(2, gap="medium")
    with r1c1:
        show_fig("03_cost_savings_monthly.png", caption="Monthly Cost Savings")
    with r1c2:
        show_fig("03_trips_comparison.png", caption="Trips Comparison")
    with r2c1:
        show_fig("03_co2_savings.png", caption="CO2 Savings")
    with r2c2:
        show_fig("03_prediction_vs_actual.png", caption="Prediction vs Actual Fill Level")

    section_divider("Interactive Monthly Cost Breakdown")

    fig4 = go.Figure()
    fig4.add_trace(go.Bar(
        name="Static Schedule",
        x=opt_m_f["Month"],
        y=opt_m_f["cost_static"] / 1e5,
        marker_color=_PINK,
        opacity=0.88,
        text=[f"{v/1e5:.1f}L" for v in opt_m_f["cost_static"]],
        textposition="outside",
        cliponaxis=False,
    ))
    fig4.add_trace(go.Bar(
        name="AI Dispatch",
        x=opt_m_f["Month"],
        y=opt_m_f["cost_ai"] / 1e5,
        marker_color=_TEAL,
        opacity=0.88,
        text=[f"{v/1e5:.1f}L" for v in opt_m_f["cost_ai"]],
        textposition="outside",
        cliponaxis=False,
    ))
    fig4.add_trace(go.Scatter(
        name="Cost Saved",
        x=opt_m_f["Month"],
        y=opt_m_f["cost_saved"] / 1e5,
        mode="lines+markers",
        line=dict(color=_SAGE, width=2.5, dash="dot"),
        marker=dict(size=7),
    ))
    fig4.update_layout(
        **PLOTLY_BASE,
        title=dict(
            text="Monthly Cost: Static vs AI with Savings Line (Lakhs Rs)",
            font=dict(size=13),
        ),
        barmode="group",
        xaxis_title="Month",
        yaxis_title="Cost (Lakhs Rs)",
        legend=dict(orientation="h", y=1.06),
        height=420,
    )
    st.plotly_chart(fig4, use_container_width=True)

    section_divider("Results by Zone Type")

    zt = opt_zonetype.copy()
    zt.columns = [
        "Zone Type", "Trips (Static)", "Trips (AI)",
        "Trips Saved", "Reduction", "Cost Saved",
        "Fuel Saved (L)", "CO2 Avoided (kg)", "Overflow Events",
    ]
    st.dataframe(zt, use_container_width=True, hide_index=True)

    section_divider("Threshold Sensitivity Analysis")
    sc1, sc2 = st.columns(2, gap="medium")
    with sc1:
        show_fig("04_sensitivity_curve.png", caption="Sensitivity Curve")
    with sc2:
        show_fig("04_threshold_comparison.png", caption="Threshold Comparison")

    fig_sens = go.Figure()
    fig_sens.add_trace(go.Scatter(
        name="Trip Reduction %",
        x=sensitivity["threshold"],
        y=sensitivity["trip_reduction_%"],
        mode="lines+markers",
        line=dict(color=_TEAL, width=2.5),
        marker=dict(size=8),
    ))
    fig_sens.add_trace(go.Scatter(
        name="Service Violation %",
        x=sensitivity["threshold"],
        y=sensitivity["service_violation_rate_%"],
        mode="lines+markers",
        line=dict(color=_PINK, width=2.5, dash="dash"),
        marker=dict(size=8),
    ))
    fig_sens.add_hline(
        y=60,
        line_dash="dot",
        line_color=_SAGE,
        annotation_text="60% cap",
        annotation_position="right",
    )
    fig_sens.update_layout(
        **PLOTLY_BASE,
        title=dict(text="Sensitivity: Trip Reduction vs Service Violation Rate", font=dict(size=13)),
        xaxis_title="Dispatch Threshold (%)",
        yaxis_title="Rate (%)",
        legend=dict(orientation="h", y=1.06),
        height=360,
    )
    st.plotly_chart(fig_sens, use_container_width=True)


# -----------------------------------------------------------------------------
# TAB 5  ANOMALIES
# -----------------------------------------------------------------------------
with tab5:
    st.markdown(
        '<div class="cr-section-title">Anomaly Detection -- IsolationForest + Z-Score</div>',
        unsafe_allow_html=True,
    )

    a1, a2, a3, a4 = st.columns(4)
    with a1:
        st.markdown(kpi_card(
            f"{len(anom_f):,}",
            "Anomalies (Filtered)",
        ), unsafe_allow_html=True)
    with a2:
        fest_f = int((anom_f["festival_flag"] == 1).sum())
        fp_f   = fest_f / len(anom_f) * 100 if len(anom_f) > 0 else 0
        st.markdown(kpi_card(
            f"{fest_f:,}",
            "Festival Coincidences",
            delta=f"{fp_f:.0f}% of anomalies",
            delta_type="down",
        ), unsafe_allow_html=True)
    with a3:
        iso_f = int(anom_f["is_anomaly"].sum()) if "is_anomaly" in anom_f.columns else 0
        st.markdown(kpi_card(
            f"{iso_f:,}",
            "IsolationForest Flags",
        ), unsafe_allow_html=True)
    with a4:
        zs_f = int(anom_f["zscore_anomaly"].sum()) if "zscore_anomaly" in anom_f.columns else 0
        st.markdown(kpi_card(
            f"{zs_f:,}",
            "Z-Score Flags",
        ), unsafe_allow_html=True)

    section_divider("Anomaly Timeline")
    show_fig("05_anomaly_timeline.png")

    section_divider("Calendar Heatmap -- Zone Anomaly Count")
    ac1, ac2 = st.columns(2, gap="medium")
    with ac1:
        show_fig("05_anomaly_calendar.png", caption="Daily Mean Anomaly Score (calendar heatmap)")
    with ac2:
        show_fig("05_anomaly_zones.png", caption="Top 20 Zones by Anomaly Count")

    section_divider("Anomaly Frequency by Month")
    monthly_anom = (
        anom_f.assign(month=pd.to_datetime(anom_f["date"]).dt.month)
        .groupby(["month", "zone_type"])
        .size()
        .reset_index(name="count")
    )
    fig_anom_month = go.Figure()
    clrs_anom = {"Residential": _TEAL, "Commercial": _PINK, "Market": _SAGE}
    for zt_name, grp in monthly_anom.groupby("zone_type"):
        fig_anom_month.add_trace(go.Bar(
            name=zt_name,
            x=grp["month"],
            y=grp["count"],
            marker_color=clrs_anom.get(zt_name, _TEAL),
            opacity=0.88,
        ))
    fig_anom_month.update_layout(
        **PLOTLY_BASE,
        title=dict(text="Monthly Anomaly Count by Zone Type", font=dict(size=13)),
        barmode="stack",
        xaxis=dict(
            title="Month",
            tickmode="array",
            tickvals=list(range(1, 13)),
            ticktext=["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"],
        ),
        yaxis_title="Anomaly Count",
        legend=dict(orientation="h", y=1.06),
        height=360,
    )
    st.plotly_chart(fig_anom_month, use_container_width=True)

    section_divider("Anomaly Records  (filterable)")
    display_cols = [
        "date", "zone_name", "zone_type",
        "waste_generated_kg", "fill_level_percent",
        "festival_flag", "anomaly_score",
        "is_anomaly", "zscore_anomaly", "combined_anomaly",
    ]
    anom_display = anom_f[display_cols].copy()
    anom_display["date"]               = pd.to_datetime(anom_display["date"]).dt.strftime("%Y-%m-%d")
    anom_display["waste_generated_kg"] = anom_display["waste_generated_kg"].round(1)
    anom_display["fill_level_percent"] = anom_display["fill_level_percent"].round(1)
    anom_display["anomaly_score"]      = anom_display["anomaly_score"].round(4)
    st.dataframe(anom_display, use_container_width=True, hide_index=True, height=320)

    section_divider("Insight")
    top3 = (
        anom_f.groupby("zone_name")["combined_anomaly"]
        .sum()
        .sort_values(ascending=False)
        .head(3)
    )
    top3_str = ", ".join(
        [f"<b>{z}</b> ({int(c)} events)" for z, c in top3.items()]
    )
    insight_box(
        f"Of <b>{len(anom_f):,}</b> combined anomalies in the selected view, "
        f"<b>{fest_f:,}</b> ({fp_f:.0f}%) coincide with festival dates -- confirming "
        f"that demand spikes around cultural events are the primary anomaly driver.<br><br>"
        f"Top 3 anomaly zones: {top3_str}.<br><br>"
        f"IsolationForest (contamination = 5%) captures multivariate outliers across "
        f"7 features, while the Z-score threshold of 2.5 independently flags "
        f"univariate waste volume extremes. The union of both methods ensures "
        f"no high-impact event goes undetected."
    )


# -----------------------------------------------------------------------------
# TAB 6  RECYCLING
# -----------------------------------------------------------------------------
with tab6:
    st.markdown(
        '<div class="cr-section-title">Recycling Revenue Analysis</div>',
        unsafe_allow_html=True,
    )

    base_rev = float(scenarios.loc[scenarios["scenario"] == "Base",  "total_revenue"].iloc[0])
    p30_rev  = float(scenarios.loc[scenarios["scenario"] == "+30%",  "total_revenue"].iloc[0])
    added_30 = float(scenarios.loc[scenarios["scenario"] == "+30%",  "added_revenue"].iloc[0])
    off_base = float(scenarios.loc[scenarios["scenario"] == "Base",  "opex_offset_pct"].iloc[0])
    off_p30  = float(scenarios.loc[scenarios["scenario"] == "+30%",  "opex_offset_pct"].iloc[0])

    section_divider("Revenue KPIs")

    r1, r2, r3 = st.columns(3)
    with r1:
        st.markdown(kpi_card(
            fmt_inr(base_rev),
            "Current Annual Revenue",
            delta=f"{off_base:.1f}% of OPEX offset",
            delta_type="up",
        ), unsafe_allow_html=True)
    with r2:
        st.markdown(kpi_card(
            fmt_inr(p30_rev),
            "Revenue at +30% Segregation",
            delta=f"{off_p30:.1f}% OPEX offset",
            delta_type="up",
        ), unsafe_allow_html=True)
    with r3:
        st.markdown(kpi_card(
            fmt_inr(added_30),
            "Additional Revenue Potential",
            delta="+30% better segregation",
            delta_type="up",
        ), unsafe_allow_html=True)

    section_divider("Revenue Figures")

    rf1, rf2 = st.columns(2, gap="medium")
    with rf1:
        show_fig("06_revenue_monthly.png", caption="Monthly Revenue + Cumulative Line")
    with rf2:
        show_fig("06_revenue_scenarios.png", caption="Segregation Scenario Comparison")

    show_fig("06_opex_vs_revenue.png", caption="Monthly OPEX vs Revenue with Offset %")

    section_divider("Interactive Scenario Comparison")

    sc_labels  = scenarios["scenario"].tolist()
    sc_revs    = (scenarios["total_revenue"] / 1e7).tolist()
    sc_offsets = scenarios["opex_offset_pct"].tolist()
    sc_colors  = [_TEAL, _SAGE, _PINK, _BLUE]

    fig_sc = go.Figure()
    fig_sc.add_trace(go.Bar(
        x=sc_labels,
        y=sc_revs,
        marker_color=sc_colors,
        text=[f"{v:.2f} Cr ({o:.1f}% OPEX offset)" for v, o in zip(sc_revs, sc_offsets)],
        textposition="outside",
        cliponaxis=False,
        width=0.45,
    ))
    fig_sc.add_hline(
        y=sc_revs[0],
        line_dash="dash",
        line_color=_PINK,
        annotation_text=f"Base  {sc_revs[0]:.2f} Cr",
        annotation_position="right",
    )
    fig_sc.update_layout(
        **PLOTLY_BASE,
        title=dict(
            text="Annual Recycling Revenue by Segregation Scenario (Crores Rs)",
            font=dict(size=13),
        ),
        xaxis_title="Scenario (increase in recyclable_kg)",
        yaxis_title="Revenue (Crores Rs)",
        showlegend=False,
        height=400,
    )
    st.plotly_chart(fig_sc, use_container_width=True)

    section_divider("Monthly Revenue Breakdown  (filtered)")
    fig_rec_m = go.Figure()
    fig_rec_m.add_trace(go.Bar(
        name="Recycling Revenue",
        x=rec_f["month_name"],
        y=rec_f["total_revenue"] / 1e5,
        marker_color=_SAGE,
        opacity=0.88,
    ))
    fig_rec_m.add_trace(go.Scatter(
        name="OPEX Offset %",
        x=rec_f["month_name"],
        y=rec_f["net_offset_pct"],
        mode="lines+markers",
        line=dict(color=_PINK, width=2.5),
        marker=dict(size=7),
        yaxis="y2",
    ))
    fig_rec_m.update_layout(
        **PLOTLY_BASE,
        title=dict(text="Monthly Recycling Revenue & OPEX Offset %", font=dict(size=13)),
        barmode="group",
        xaxis_title="Month",
        yaxis=dict(title="Revenue (Lakhs Rs)"),
        yaxis2=dict(
            title="OPEX Offset (%)",
            overlaying="y",
            side="right",
            ticksuffix="%",
            showgrid=False,
        ),
        legend=dict(orientation="h", y=1.06),
        height=380,
    )
    st.plotly_chart(fig_rec_m, use_container_width=True)

    section_divider("Insight")
    insight_box(
        f"Current recycling revenue stands at <b>{fmt_inr(base_rev)}</b> annually, "
        f"offsetting <b>{off_base:.1f}%</b> of total operational expenditure. "
        f"The revenue-per-kg ratio is a stable <b>Rs 8.00/kg</b> across all zone types.<br><br>"
        f"A targeted <b>+30% improvement in source segregation</b> -- achievable through "
        f"community awareness campaigns and colour-coded bin deployment -- would generate "
        f"an additional <b>{fmt_inr(added_30)}</b> per year, pushing the OPEX offset to "
        f"<b>{off_p30:.1f}%</b>.<br><br>"
        f"Residential zones show the highest revenue contribution and a 12.75% OPEX offset "
        f"ratio, making them the priority target for segregation improvement programmes. "
        f"Peak revenue months are <b>October and November</b>, driven by festival-season "
        f"volumes -- aligning with the anomaly patterns detected in Module 05."
    )
