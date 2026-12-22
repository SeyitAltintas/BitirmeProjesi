"""
Yemekhane Üretim Planı — Tasarım Sistemi ve Tema Modülü
=======================================================
Apple / Linear disiplininde, sade, ferah, projeksiyona uygun açık ve koyu tema
tanımları, ortak Plotly şablonu ve yalın HTML bileşenleri.
"""

import html
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# ==============================================================================
# 1. RENK PALETLERİ (YALNIZCA 6 ANA RENK + OPASİTE TÜREVLERİ)
# ==============================================================================
THEMES = {
    "light": {
        "bg": "#FFFFFF",
        "surface": "#F5F6F4",
        "text": "#17201B",
        "muted": "#5F6B64",
        "accent": "#1F6F50",
        "risk": "#B4432F",
        "border": "rgba(23, 32, 27, 0.10)",
        "border_strong": "rgba(23, 32, 27, 0.18)",
        "grid": "rgba(23, 32, 27, 0.07)",
        "bar_bg": "rgba(23, 32, 27, 0.06)",
        "accent_soft": "rgba(31, 111, 80, 0.12)",
        "risk_soft": "rgba(180, 67, 47, 0.10)",
        "hover_bg": "#17201B",
        "hover_text": "#FFFFFF",
        "on_accent": "#FFFFFF",
    },
    "dark": {
        "bg": "#111613",
        "surface": "#18201B",
        "text": "#EEF2EF",
        "muted": "#9AA69F",
        "accent": "#38A177",
        "risk": "#E06C58",
        "border": "rgba(238, 242, 239, 0.10)",
        "border_strong": "rgba(238, 242, 239, 0.18)",
        "grid": "rgba(238, 242, 239, 0.07)",
        "bar_bg": "rgba(238, 242, 239, 0.08)",
        "accent_soft": "rgba(56, 161, 119, 0.18)",
        "risk_soft": "rgba(224, 108, 88, 0.16)",
        "hover_bg": "#EEF2EF",
        "hover_text": "#111613",
        "on_accent": "#FFFFFF",
    },
}

FONT_STACK = "'Instrument Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif"
PLOT_CONFIG = {"displayModeBar": False, "responsive": True}


def get_theme(mode: str = "light") -> dict:
    return THEMES["dark"] if mode == "dark" else THEMES["light"]


# ==============================================================================
# 2. ORTAK PLOTLY TEMASI
# ==============================================================================
def get_plot_layout(theme: dict, height: int = 300, orientation: str = "h") -> dict:
    """Tüm grafikler için tek ortak, sade Plotly düzeni."""
    x_grid = orientation == "h"
    y_grid = orientation != "h"
    return dict(
        margin=dict(l=8, r=48 if orientation == "h" else 20, t=28, b=8),
        height=height,
        font=dict(family=FONT_STACK, size=14, color=theme["text"]),
        title=dict(font=dict(family=FONT_STACK, size=15, color=theme["text"]), x=0.0, xanchor="left"),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        xaxis=dict(
            showgrid=x_grid,
            gridcolor=theme["grid"],
            zeroline=False,
            showline=False,
            tickfont=dict(size=13, color=theme["muted"]),
            title_font=dict(size=13, color=theme["muted"]),
        ),
        yaxis=dict(
            showgrid=y_grid,
            gridcolor=theme["grid"],
            zeroline=False,
            showline=False,
            tickfont=dict(size=13, color=theme["text"]),
            title_font=dict(size=13, color=theme["muted"]),
        ),
        hoverlabel=dict(
            bgcolor=theme["hover_bg"],
            bordercolor=theme["hover_bg"],
            font=dict(family=FONT_STACK, size=13, color=theme["hover_text"]),
        ),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="left",
            x=0,
            font=dict(size=13, color=theme["muted"]),
            title_text="",
        ),
    )


# ==============================================================================
# 3. RAFİNE MİNİMAL CSS (OTOMATİK CLASS ADI YOK)
# ==============================================================================
def apply_theme_css(mode: str = "light"):
    t = get_theme(mode)
    css = f"""
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Instrument+Sans:wght@400;500;600;700&subset=latin-ext&display=swap');

        :root {{
            --yp-bg: {t["bg"]};
            --yp-surface: {t["surface"]};
            --yp-text: {t["text"]};
            --yp-muted: {t["muted"]};
            --yp-accent: {t["accent"]};
            --yp-risk: {t["risk"]};
            --yp-border: {t["border"]};
            --yp-border-strong: {t["border_strong"]};
            --background-color: {t["bg"]};
            --secondary-background-color: {t["surface"]};
            --text-color: {t["text"]};
            --primary-color: {t["accent"]};
        }}

        html, body, [data-testid="stAppViewContainer"], [data-testid="stApp"] {{
            background-color: var(--yp-bg) !important;
            color: var(--yp-text) !important;
            font-family: {FONT_STACK} !important;
            font-size: 16px;
            color-scheme: {mode};
            -webkit-font-smoothing: antialiased;
        }}

        /* Üst Streamlit barını sadeleştir (Deploy yazısını gizle, ferah üst alan) */
        [data-testid="stHeader"] {{
            background-color: var(--yp-bg) !important;
            height: 40px !important;
        }}
        [data-testid="stToolbar"] [data-testid="stAppDeployButton"] {{
            display: none !important;
        }}
        [data-testid="stDecoration"] {{
            display: none !important;
        }}

        [data-testid="stSidebar"], [data-testid="collapsedControl"] {{
            display: none;
        }}

        [data-testid="stMainBlockContainer"] {{
            max-width: 1200px;
            padding-top: 40px !important;
            padding-bottom: 40px !important;
            padding-left: 28px !important;
            padding-right: 28px !important;
        }}

        p, li, label, span, div {{
            font-family: {FONT_STACK};
        }}

        /* Gövde metinleri en az 16px */
        [data-testid="stMarkdownContainer"] p,
        [data-testid="stMarkdownContainer"] li {{
            font-size: 16px;
            line-height: 1.55;
            color: var(--yp-text);
        }}

        /* Form etiketleri */
        [data-testid="stWidgetLabel"] p {{
            font-size: 14px !important;
            font-weight: 500 !important;
            color: var(--yp-muted) !important;
            letter-spacing: 0.005em;
        }}

        /* Form alanları — açık ve koyu temada %100 tutarlı yüzey */
        [data-testid="stSelectbox"] [role="group"],
        [data-testid="stSelectbox"] [data-baseweb="select"] > div,
        [data-testid="stDateInputField"],
        [data-testid="stNumberInputContainer"],
        [data-baseweb="input"],
        [data-baseweb="base-input"] {{
            background-color: var(--yp-bg) !important;
            border: 1px solid var(--yp-border-strong) !important;
            color: var(--yp-text) !important;
            border-radius: 8px !important;
            box-shadow: none !important;
        }}

        [data-testid="stSelectbox"] [role="combobox"],
        [data-testid="stSelectbox"] button,
        [data-testid="stSelectbox"] [data-baseweb="select"] div,
        [data-testid="stSelectbox"] [data-baseweb="select"] span,
        [data-testid="stDateInputFieldsScroller"],
        [data-testid="stDateInput"] [data-baseweb="input"],
        [data-testid="stDateInput"] [data-baseweb="input"] div,
        [data-testid="stNumberInputContainer"] > div {{
            background-color: transparent !important;
            border-color: transparent !important;
            color: var(--yp-text) !important;
            box-shadow: none !important;
        }}

        [data-testid="stSelectbox"] [role="combobox"] {{
            border: none !important;
            outline: none !important;
        }}

        /* Açılır select listesi (react-aria listbox) */
        [role="listbox"] {{
            background-color: var(--yp-bg) !important;
            border: 1px solid var(--yp-border-strong) !important;
            border-radius: 10px !important;
            box-shadow: none !important;
        }}
        [role="listbox"] [role="option"] {{
            background-color: transparent !important;
            color: var(--yp-text) !important;
            font-size: 15px !important;
        }}
        [role="listbox"] [role="option"]:hover,
        [role="listbox"] [role="option"][data-focused="true"] {{
            background-color: var(--yp-surface) !important;
        }}
        [role="listbox"] [role="option"][aria-selected="true"] {{
            background-color: var(--yp-surface) !important;
            color: var(--yp-accent) !important;
            font-weight: 600 !important;
        }}

        [data-testid="stDateInputField"] span,
        [data-testid="stDateInputField"] div,
        [data-testid="stDateInputField"] [role="spinbutton"] {{
            color: var(--yp-text) !important;
            font-variant-numeric: tabular-nums;
            font-size: 15px !important;
        }}
        [data-testid="stDateInputField"] [role="spinbutton"]:focus {{
            background-color: var(--yp-accent) !important;
            color: #FFFFFF !important;
            border-radius: 4px;
        }}
        [data-testid="stDateInputField"] button {{
            background-color: transparent !important;
            color: var(--yp-muted) !important;
        }}

        [data-testid="stDateInput"] input,
        [data-testid="stNumberInputContainer"] input,
        [data-baseweb="input"] input,
        input, textarea {{
            background-color: var(--yp-bg) !important;
            color: var(--yp-text) !important;
            -webkit-text-fill-color: var(--yp-text) !important;
            font-variant-numeric: tabular-nums;
            font-size: 15px !important;
        }}

        [data-testid="stNumberInputStepDown"],
        [data-testid="stNumberInputStepUp"] {{
            background-color: var(--yp-bg) !important;
            color: var(--yp-text) !important;
            border-color: var(--yp-border) !important;
        }}
        [data-testid="stNumberInputStepDown"]:hover,
        [data-testid="stNumberInputStepUp"]:hover {{
            background-color: var(--yp-surface) !important;
        }}

        [data-testid="stSelectbox"] span,
        [data-testid="stSelectbox"] div,
        [data-testid="stSelectbox"] svg,
        [data-testid="stDateInput"] svg {{
            color: var(--yp-text) !important;
            fill: var(--yp-muted) !important;
            font-size: 15px !important;
        }}

        /* Açılır menü listesi ve takvim penceresi */
        [data-baseweb="popover"],
        [data-baseweb="popover"] > div,
        [data-baseweb="popover"] ul,
        [data-baseweb="menu"] {{
            background-color: var(--yp-bg) !important;
            border: 1px solid var(--yp-border-strong) !important;
            border-radius: 10px !important;
            box-shadow: none !important;
        }}
        [data-baseweb="menu"] li {{
            color: var(--yp-text) !important;
            font-size: 15px !important;
        }}
        [data-baseweb="menu"] li:hover {{
            background-color: var(--yp-surface) !important;
        }}
        [data-testid="stDateInputCalendar"],
        [data-testid="stDateInputCalendar"] [role="application"],
        [data-testid="stDateInputCalendar"] header,
        [data-testid="stDateInputCalendar"] table,
        [data-baseweb="calendar"],
        [data-baseweb="calendar"] > div,
        [data-baseweb="calendar"] header,
        [data-baseweb="calendar"] [role="presentation"],
        [data-baseweb="calendar"] [role="grid"],
        [data-baseweb="calendar"] [role="row"] {{
            background-color: var(--yp-bg) !important;
            color: var(--yp-text) !important;
        }}
        [data-testid="stDateInputCalendar"] {{
            border: 1px solid var(--yp-border-strong) !important;
            border-radius: 12px !important;
            box-shadow: none !important;
        }}
        [data-testid="stDateInputCalendar"] th {{
            color: var(--yp-muted) !important;
            font-weight: 600 !important;
        }}
        [data-testid="stDateInputCalendar"] button,
        [data-baseweb="calendar"] button {{
            color: var(--yp-text) !important;
            background-color: transparent !important;
        }}
        [data-testid="stDateInputCalendar"] [role="button"],
        [data-testid="stDateInputCalendar"] td div,
        [data-baseweb="calendar"] [role="gridcell"] {{
            color: var(--yp-text) !important;
            background-color: transparent !important;
            font-variant-numeric: tabular-nums;
        }}
        [data-testid="stDateInputCalendar"] [role="button"][data-outside-month="true"],
        [data-testid="stDateInputCalendar"] [data-disabled="true"],
        [data-baseweb="calendar"] [role="gridcell"][aria-disabled="true"] {{
            color: var(--yp-muted) !important;
            opacity: 0.45 !important;
        }}
        [data-testid="stDateInputCalendar"] [role="button"]:hover,
        [data-baseweb="calendar"] [role="gridcell"]:hover {{
            background-color: var(--yp-surface) !important;
        }}
        [data-testid="stDateInputCalendar"] [role="button"][data-selected="true"],
        [data-testid="stDateInputCalendar"] [aria-selected="true"] [role="button"],
        [data-baseweb="calendar"] [role="gridcell"][aria-selected="true"] {{
            background-color: var(--yp-accent) !important;
            color: #FFFFFF !important;
            border-radius: 999px !important;
        }}
        [data-testid="stDateInputCalendar"] svg,
        [data-baseweb="calendar"] svg {{
            fill: var(--yp-text) !important;
            color: var(--yp-text) !important;
        }}

        /* Tema seçici (segmented control) */
        [data-testid="stButtonGroup"] {{
            justify-content: flex-end;
        }}
        [data-testid="stButtonGroup"] button {{
            background-color: var(--yp-surface) !important;
            color: var(--yp-muted) !important;
            border-color: var(--yp-border) !important;
            padding: 4px 12px !important;
        }}
        [data-testid="stButtonGroup"] button p {{
            color: var(--yp-muted) !important;
            font-size: 13px !important;
            font-weight: 500 !important;
        }}
        [data-testid="stButtonGroup"] button[aria-checked="true"],
        [data-testid="stButtonGroup"] button[aria-pressed="true"],
        [data-testid="stButtonGroup"] button[data-testid*="Active"] {{
            background-color: var(--yp-accent) !important;
            border-color: var(--yp-accent) !important;
            color: #FFFFFF !important;
        }}
        [data-testid="stButtonGroup"] button[aria-checked="true"] p,
        [data-testid="stButtonGroup"] button[aria-pressed="true"] p,
        [data-testid="stButtonGroup"] button[data-testid*="Active"] p {{
            color: #FFFFFF !important;
            font-weight: 600 !important;
        }}

        /* Yerel st.container(border=True) — rafine kart yüzeyi */
        [data-testid="stVerticalBlockBorderWrapper"] {{
            border-color: var(--yp-border) !important;
            border-radius: 14px !important;
            background-color: var(--yp-surface) !important;
            padding: 4px !important;
        }}

        /* Sekmeler — rafine üst çizgi hiyerarşisi */
        [data-baseweb="tab-list"] {{
            gap: 28px;
            border-bottom: 1px solid var(--yp-border);
            margin-bottom: 20px;
        }}
        [data-baseweb="tab"] {{
            background: transparent !important;
            padding: 8px 2px 12px 2px !important;
            font-size: 16px !important;
            font-weight: 500 !important;
            color: var(--yp-muted) !important;
        }}
        [data-baseweb="tab"][aria-selected="true"] {{
            color: var(--yp-text) !important;
            font-weight: 600 !important;
        }}
        [data-baseweb="tab-highlight"] {{
            background-color: var(--yp-accent) !important;
            height: 2px !important;
        }}

        /* Butonlar (gradyansız, gölgesiz, net) */
        [data-testid="stBaseButton-primary"] {{
            background-color: var(--yp-accent) !important;
            color: {t["on_accent"]} !important;
            border: 1px solid var(--yp-accent) !important;
            border-radius: 10px !important;
            font-size: 16px !important;
            font-weight: 600 !important;
            padding: 11px 20px !important;
            box-shadow: none !important;
        }}
        [data-testid="stBaseButton-primary"] p,
        [data-testid="stBaseButton-primary"] span {{
            color: {t["on_accent"]} !important;
            font-weight: 600 !important;
        }}
        [data-testid="stBaseButton-secondary"] {{
            background-color: var(--yp-bg) !important;
            color: var(--yp-text) !important;
            border: 1px solid var(--yp-border-strong) !important;
            border-radius: 10px !important;
            font-size: 14px !important;
            font-weight: 500 !important;
            box-shadow: none !important;
        }}
        [data-testid="stBaseButton-secondary"] p,
        [data-testid="stBaseButton-secondary"] span {{
            color: var(--yp-text) !important;
        }}

        /* Expander — açık, kapalı ve hover durumlarında tam tema uyumu */
        [data-testid="stExpander"] {{
            border: 1px solid var(--yp-border) !important;
            border-radius: 12px !important;
            background-color: var(--yp-bg) !important;
            margin-bottom: 8px;
            overflow: hidden;
        }}
        [data-testid="stExpander"] details,
        [data-testid="stExpander"] [data-testid="stExpanderDetails"] {{
            background-color: var(--yp-bg) !important;
        }}
        [data-testid="stExpander"] summary,
        [data-testid="stExpander"] summary:hover,
        [data-testid="stExpander"] summary:focus,
        [data-testid="stExpander"] details[open] > summary,
        [data-testid="stExpander"] details[open] > summary:hover {{
            background-color: var(--yp-surface) !important;
            color: var(--yp-text) !important;
            font-size: 15px !important;
            font-weight: 600 !important;
            padding: 12px 16px !important;
        }}
        [data-testid="stExpander"] details[open] > summary {{
            border-bottom: 1px solid var(--yp-border) !important;
        }}
        [data-testid="stExpander"] summary p,
        [data-testid="stExpander"] summary span {{
            color: var(--yp-text) !important;
            font-size: 15px !important;
            font-weight: 600 !important;
        }}
        [data-testid="stExpander"] summary svg {{
            color: var(--yp-muted) !important;
            fill: var(--yp-muted) !important;
        }}

        hr {{
            border: none;
            border-top: 1px solid var(--yp-border);
            margin: 24px 0;
        }}

        /* --- RAFİNE BİLEŞENLER --- */
        .yp-brand {{
            display: flex;
            flex-direction: column;
            gap: 2px;
        }}
        .yp-title {{
            font-size: 26px;
            font-weight: 700;
            letter-spacing: -0.028em;
            color: var(--yp-text);
            margin: 0;
            line-height: 1.15;
        }}
        .yp-subtitle {{
            font-size: 14px;
            color: var(--yp-muted);
            margin: 0;
            letter-spacing: -0.005em;
        }}
        .yp-kicker {{
            font-size: 12px;
            font-weight: 600;
            letter-spacing: 0.06em;
            text-transform: uppercase;
            color: var(--yp-muted);
            margin-bottom: 8px;
        }}
        .yp-hero-top {{
            display: flex;
            justify-content: space-between;
            align-items: baseline;
            gap: 12px;
            flex-wrap: wrap;
        }}
        .yp-pill {{
            display: inline-block;
            font-size: 12px;
            font-weight: 600;
            padding: 3px 10px;
            border-radius: 999px;
            background-color: {t["accent_soft"]};
            color: var(--yp-accent);
            font-variant-numeric: tabular-nums;
        }}
        .yp-pill.muted {{
            background-color: {t["bar_bg"]};
            color: var(--yp-muted);
        }}
        .yp-pill.risk {{
            background-color: {t["risk_soft"]};
            color: var(--yp-risk);
        }}
        .yp-hero-num {{
            font-size: 58px;
            font-weight: 700;
            letter-spacing: -0.035em;
            line-height: 1.02;
            color: var(--yp-text);
            font-variant-numeric: tabular-nums;
            margin: 4px 0 16px 0;
        }}
        .yp-hero-unit {{
            color: var(--yp-accent);
            font-weight: 600;
        }}
        .yp-kpi-strip {{
            display: grid;
            grid-template-columns: repeat(3, 1fr);
            gap: 12px;
            padding: 12px 0;
            border-top: 1px solid var(--yp-border);
            border-bottom: 1px solid var(--yp-border);
            margin-bottom: 16px;
        }}
        .yp-kpi-item-lbl {{
            font-size: 12px;
            font-weight: 500;
            color: var(--yp-muted);
            margin-bottom: 2px;
        }}
        .yp-kpi-item-val {{
            font-size: 17px;
            font-weight: 600;
            color: var(--yp-text);
            font-variant-numeric: tabular-nums;
        }}
        .yp-meta-line {{
            font-size: 13px;
            color: var(--yp-muted);
            padding-top: 10px;
            border-top: 1px solid var(--yp-border);
            margin-top: 6px;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }}
        .yp-stat {{
            background-color: var(--yp-surface);
            border: 1px solid var(--yp-border);
            border-radius: 12px;
            padding: 18px 20px;
            height: 100%;
        }}
        .yp-stat-lbl {{
            font-size: 13px;
            font-weight: 600;
            letter-spacing: 0.02em;
            color: var(--yp-muted);
            margin-bottom: 8px;
        }}
        .yp-stat-val {{
            font-size: 30px;
            font-weight: 700;
            letter-spacing: -0.025em;
            color: var(--yp-text);
            font-variant-numeric: tabular-nums;
            line-height: 1.1;
        }}
        .yp-stat-val.accent {{ color: var(--yp-accent); }}
        .yp-stat-val.risk {{ color: var(--yp-risk); }}
        .yp-stat-note {{
            font-size: 13px;
            color: var(--yp-muted);
            margin-top: 8px;
            padding-top: 8px;
            border-top: 1px solid var(--yp-border);
            font-variant-numeric: tabular-nums;
        }}
        .yp-notice {{
            background-color: var(--yp-surface);
            border: 1px solid var(--yp-border);
            border-radius: 12px;
            padding: 14px 18px;
            font-size: 15px;
            line-height: 1.5;
            color: var(--yp-text);
            margin: 16px 0;
        }}
        .yp-notice.risk {{
            background-color: {t["risk_soft"]};
            border-color: var(--yp-risk);
        }}
        .yp-notice.accent {{
            background-color: {t["accent_soft"]};
            border-color: var(--yp-accent);
        }}
        .yp-card-head {{
            font-size: 17px;
            font-weight: 600;
            color: var(--yp-text);
            letter-spacing: -0.015em;
            margin: 0 0 2px 0;
        }}
        .yp-card-sub {{
            font-size: 13px;
            color: var(--yp-muted);
            margin: 0 0 12px 0;
        }}
        .yp-balance-wrap {{
            margin-top: 4px;
        }}
        .yp-balance-header {{
            display: flex;
            justify-content: space-between;
            align-items: baseline;
            margin-bottom: 8px;
            font-size: 13px;
            font-weight: 500;
            color: var(--yp-muted);
        }}
        .yp-balance-track {{
            position: relative;
            height: 24px;
            width: 100%;
            background-color: {t["bar_bg"]};
            border-radius: 8px;
            overflow: hidden;
            display: flex;
        }}
        .yp-seg-demand {{
            height: 100%;
            background-color: var(--yp-accent);
        }}
        .yp-seg-surplus {{
            height: 100%;
            background-color: {t["accent_soft"]};
            border-left: 2px solid var(--yp-surface);
        }}
        .yp-seg-waste-overlay {{
            position: absolute;
            top: 0;
            height: 100%;
            background-color: var(--yp-risk);
            border-left: 2px solid var(--yp-surface);
        }}
        .yp-balance-legend {{
            display: flex;
            flex-wrap: wrap;
            gap: 16px;
            margin-top: 10px;
            font-size: 13px;
            color: var(--yp-muted);
            font-variant-numeric: tabular-nums;
        }}
        .yp-dot {{
            display: inline-block;
            width: 9px;
            height: 9px;
            border-radius: 2px;
            margin-right: 6px;
            vertical-align: middle;
        }}
        .yp-rescue-row {{
            display: grid;
            grid-template-columns: 32px 1fr auto;
            gap: 16px;
            align-items: start;
            padding: 14px 4px;
            border-bottom: 1px solid var(--yp-border);
        }}
        .yp-rescue-row:last-child {{
            border-bottom: none;
            padding-bottom: 4px;
        }}
        .yp-rescue-idx {{
            font-size: 13px;
            font-weight: 600;
            color: var(--yp-muted);
            font-variant-numeric: tabular-nums;
            padding-top: 2px;
        }}
        .yp-rescue-title {{
            font-size: 15px;
            font-weight: 600;
            color: var(--yp-text);
        }}
        .yp-rescue-tier {{
            font-size: 13px;
            color: var(--yp-muted);
            margin-left: 8px;
            font-weight: 400;
        }}
        .yp-rescue-detail {{
            font-size: 14px;
            color: var(--yp-muted);
            margin-top: 3px;
            line-height: 1.45;
        }}
        .yp-footer {{
            margin-top: 40px;
            padding-top: 16px;
            border-top: 1px solid var(--yp-border);
            font-size: 13px;
            color: var(--yp-muted);
            display: flex;
            justify-content: space-between;
            flex-wrap: wrap;
            gap: 8px;
        }}
        .yp-table-wrap {{
            width: 100%;
            overflow-x: auto;
            border: 1px solid var(--yp-border);
            border-radius: 10px;
            margin: 8px 0 16px 0;
            background-color: var(--yp-bg);
        }}
        .yp-table {{
            width: 100%;
            border-collapse: collapse;
            font-size: 14px;
            color: var(--yp-text);
        }}
        .yp-table thead th {{
            background-color: var(--yp-surface);
            color: var(--yp-muted);
            font-size: 12px;
            font-weight: 600;
            letter-spacing: 0.03em;
            text-transform: uppercase;
            padding: 11px 14px;
            text-align: right;
            border-bottom: 1px solid var(--yp-border);
            white-space: nowrap;
        }}
        .yp-table thead th:first-child {{
            text-align: left;
        }}
        .yp-table tbody td {{
            padding: 11px 14px;
            text-align: right;
            border-bottom: 1px solid var(--yp-border);
            font-variant-numeric: tabular-nums;
            white-space: nowrap;
        }}
        .yp-table tbody tr:last-child td {{
            border-bottom: none;
        }}
        .yp-table tbody td:first-child {{
            text-align: left;
            font-weight: 500;
            color: var(--yp-text);
        }}
        .yp-table tbody tr.yp-row-highlight td {{
            background-color: var(--yp-surface);
        }}
        .yp-table tbody tr.yp-row-highlight td:first-child {{
            font-weight: 600;
        }}
        .yp-table tbody td.yp-cell-best {{
            color: var(--yp-accent);
            font-weight: 700;
        }}
    </style>
    """
    st.markdown(css, unsafe_allow_html=True)


# ==============================================================================
# 4. YALIN BİLEŞENLER
# ==============================================================================
def stat_card(label: str, value: str, note: str = "", tone: str = "") -> str:
    """Sade, gölgesiz, sol kenarlıksız rafine metrik kutusu."""
    cls = f"yp-stat-val {tone}".strip()
    note_html = f'<div class="yp-stat-note">{html.escape(note)}</div>' if note else ""
    return (
        f'<div class="yp-stat">'
        f'<div class="yp-stat-lbl">{html.escape(label)}</div>'
        f'<div class="{cls}">{html.escape(value)}</div>'
        f'{note_html}'
        f'</div>'
    )


def notice_box(text: str, tone: str = "") -> str:
    """Sade uyarı veya özet kutusu."""
    cls = f"yp-notice {tone}".strip()
    return f'<div class="{cls}">{text}</div>'


def card_header(title: str, subtitle: str = "") -> str:
    sub_html = f'<div class="yp-card-sub">{html.escape(subtitle)}</div>' if subtitle else ""
    return f'<div class="yp-card-head">{html.escape(title)}</div>{sub_html}'


def production_balance_bar(
    demand: float,
    planned: float,
    waste: float | None,
    theme: dict,
) -> str:
    """
    İmza öğe: Talep, planlanan üretim ve tahmini israfı tek kg ekseninde
    gösteren yatay 'üretim dengesi' çubuğu.
    """
    scale_max = max(demand, planned, 1.0)
    demand_pct = min(100.0, (demand / scale_max) * 100.0)
    planned_pct = min(100.0, (planned / scale_max) * 100.0)
    surplus_pct = max(0.0, planned_pct - demand_pct)

    waste_bar_html = ""
    if waste is not None and waste > 0:
        waste_pct = min(planned_pct, (waste / scale_max) * 100.0)
        right_offset = max(0.0, 100.0 - planned_pct)
        waste_bar_html = (
            f'<div class="yp-seg-waste-overlay" '
            f'style="width:{waste_pct:.2f}%; right:{right_offset:.2f}%;"></div>'
        )

    if waste is not None:
        waste_legend = (
            f'<span><span class="yp-dot" style="background:{theme["risk"]};"></span>'
            f'Tahmini israf: <strong>{waste:.1f} kg</strong></span>'
        )
    else:
        waste_legend = (
            f'<span><span class="yp-dot" style="background:{theme["bar_bg"]}; border:1px solid {theme["border_strong"]};"></span>'
            f'Tahmini israf: hesaplanmadı</span>'
        )

    return (
        f'<div class="yp-balance-wrap">'
        f'<div class="yp-balance-header">'
        f'<span>Üretim dengesi</span>'
        f'<span style="font-variant-numeric: tabular-nums;">0 — {scale_max:.1f} kg</span>'
        f'</div>'
        f'<div class="yp-balance-track">'
        f'<div class="yp-seg-demand" style="width:{demand_pct:.2f}%;"></div>'
        f'<div class="yp-seg-surplus" style="width:{surplus_pct:.2f}%;"></div>'
        f'{waste_bar_html}'
        f'</div>'
        f'<div class="yp-balance-legend">'
        f'<span><span class="yp-dot" style="background:{theme["accent"]};"></span>Talep: <strong>{demand:.1f} kg</strong></span>'
        f'<span><span class="yp-dot" style="background:{theme["accent_soft"]}; border:1px solid {theme["accent"]};"></span>Planlanan: <strong>{planned:.1f} kg</strong></span>'
        f'{waste_legend}'
        f'</div>'
        f'</div>'
    )


def render_table(
    df,
    lower_is_better: tuple[str, ...] = (),
    higher_is_better: tuple[str, ...] = (),
    highlight_contains: str = "HistGradientBoosting",
) -> str:
    """Açık ve koyu tema ile tam uyumlu, tabular rakamlı minimal HTML tablo."""
    cols = list(df.columns)
    best_vals: dict[str, float] = {}
    for col in lower_is_better:
        if col in df.columns:
            nums = [float(v) for v in df[col] if _is_number(v)]
            if nums:
                best_vals[col] = min(nums)
    for col in higher_is_better:
        if col in df.columns:
            nums = [float(v) for v in df[col] if _is_number(v)]
            if nums:
                best_vals[col] = max(nums)

    thead = "".join(f"<th>{html.escape(str(c))}</th>" for c in cols)
    rows_html = []
    for _, row in df.iterrows():
        first_val = str(row[cols[0]])
        row_cls = ' class="yp-row-highlight"' if (highlight_contains and highlight_contains in first_val) else ""
        cells = []
        for c in cols:
            val = row[c]
            is_best = (
                c in best_vals
                and _is_number(val)
                and abs(float(val) - best_vals[c]) < 1e-9
            )
            cell_cls = ' class="yp-cell-best"' if is_best else ""
            if isinstance(val, float):
                disp = f"{val:.3f}".rstrip("0").rstrip(".") if abs(val) < 100 else f"{val:.2f}"
                if "." not in disp and c != "Eğitim Süresi (s)":
                    disp = f"{val:.2f}"
            else:
                disp = str(val)
            cells.append(f"<td{cell_cls}>{html.escape(disp)}</td>")
        rows_html.append(f"<tr{row_cls}>{''.join(cells)}</tr>")

    return (
        f'<div class="yp-table-wrap">'
        f'<table class="yp-table">'
        f'<thead><tr>{thead}</tr></thead>'
        f'<tbody>{"".join(rows_html)}</tbody>'
        f'</table>'
        f'</div>'
    )


def _is_number(val) -> bool:
    try:
        if isinstance(val, bool):
            return False
        f = float(val)
        return f == f  # NaN kontrolü
    except (TypeError, ValueError):
        return False


def render_footer():
    st.markdown(
        '<div class="yp-footer">'
        '<span>Yemekhane Üretim Planı</span>'
        '<span>TÜBİTAK 2209-A · Burdur Mehmet Akif Ersoy Üniversitesi</span>'
        '</div>',
        unsafe_allow_html=True,
    )


# ==============================================================================
# 5. YÜKSEK SEVİYELİ SAYFA VE KART BİLEŞENLERİ
# ==============================================================================
def setup_page_and_theme() -> dict:
    """Sayfa yapılandırmasını, tema seçiciyi, CSS'i ve üst başlığı başlatır."""
    st.set_page_config(
        page_title="Yemekhane Üretim Planı",
        layout="wide",
        initial_sidebar_state="collapsed",
    )
    if "theme_mode" not in st.session_state:
        st.session_state["theme_mode"] = "light"

    hdr_left, hdr_right = st.columns([4.2, 1], vertical_alignment="center")
    with hdr_right:
        chosen = st.segmented_control(
            "Tema",
            options=["Açık", "Koyu"],
            default="Açık" if st.session_state["theme_mode"] == "light" else "Koyu",
            label_visibility="collapsed",
            key="theme_selector",
        )
        if chosen is not None:
            st.session_state["theme_mode"] = "dark" if chosen == "Koyu" else "light"

    mode = st.session_state["theme_mode"]
    theme = get_theme(mode)
    apply_theme_css(mode)

    with hdr_left:
        st.markdown(
            '<div class="yp-brand">'
            '<h1 class="yp-title">Yemekhane Üretim Planı</h1>'
            '<p class="yp-subtitle">Günlük talep tahmini, israf riski ve maliyet optimizasyonu</p>'
            '</div>',
            unsafe_allow_html=True,
        )
    return theme


def spacer(px_height: int = 16):
    st.markdown(f'<div style="height:{px_height}px;"></div>', unsafe_allow_html=True)


def render_kicker(text: str):
    st.markdown(f'<div class="yp-kicker">{html.escape(text)}</div>', unsafe_allow_html=True)


def render_card_header(title: str, subtitle: str = ""):
    st.markdown(card_header(title, subtitle), unsafe_allow_html=True)


def render_stat_card(container, label: str, value: str, note: str = "", tone: str = ""):
    container.markdown(stat_card(label, value, note, tone), unsafe_allow_html=True)


def render_notice(text: str, tone: str = ""):
    st.markdown(notice_box(text, tone), unsafe_allow_html=True)


def render_calendar_meta(cal_note: str, date_str: str):
    st.markdown(
        f'<div class="yp-meta-line">'
        f'<span>{html.escape(cal_note)}</span>'
        f'<span>{html.escape(date_str)}</span>'
        f'</div>',
        unsafe_allow_html=True,
    )


def render_hero_summary(
    purchase_qty: float,
    expected_demand: float,
    planned_surplus: float,
    order_cover: float,
    is_manual: bool,
    waste_for_bar: float | None,
    theme: dict,
):
    """Sağdaki ana cevap kartının üst, KPI şeridi ve üretim dengesi çubuğunu çizer."""
    kicker_txt = "Planlanan üretim" if is_manual else "Önerilen üretim"
    pill_cls = "yp-pill muted" if is_manual else "yp-pill"
    pill_txt = "Elle güncellendi" if is_manual else "%9 emniyet payı dahil"
    surplus_sign = "+" if planned_surplus >= 0 else ""

    st.markdown(
        f'<div class="yp-hero-top">'
        f'<div class="yp-kicker" style="margin-bottom:0;">{kicker_txt}</div>'
        f'<span class="{pill_cls}">{pill_txt}</span>'
        f'</div>'
        f'<div class="yp-hero-num">{purchase_qty:.1f} '
        f'<span class="yp-hero-unit">kg pişirin</span></div>'
        f'<div class="yp-kpi-strip">'
        f'<div><div class="yp-kpi-item-lbl">Beklenen talep</div>'
        f'<div class="yp-kpi-item-val">{expected_demand:.1f} kg</div></div>'
        f'<div><div class="yp-kpi-item-lbl">Planlanan fark</div>'
        f'<div class="yp-kpi-item-val">{surplus_sign}{planned_surplus:.1f} kg</div></div>'
        f'<div><div class="yp-kpi-item-lbl">Karşılama oranı</div>'
        f'<div class="yp-kpi-item-val">%{order_cover * 100:.0f}</div></div>'
        f'</div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        production_balance_bar(expected_demand, purchase_qty, waste_for_bar, theme),
        unsafe_allow_html=True,
    )


def render_rescue_list(ideas: list[dict], waste_kg: float):
    """İkinci Hayat önerilerini numaralı ve durum rozetli liste olarak çizer."""
    if not ideas:
        render_notice("Bu menü kategorisi için tanımlı değerlendirme önerisi bulunamadı.")
        return
    rows = []
    for idx, item in enumerate(ideas, start=1):
        below_min = waste_kg < item["min_qty"]
        if below_min:
            badge_cls = "yp-pill muted"
            badge_txt = f"Asgari {item['min_qty']} kg gerekir · tahmini israf ({waste_kg:.1f} kg) bunun altında"
        else:
            badge_cls = "yp-pill"
            badge_txt = f"Uygun · asgari {item['min_qty']} kg"
        rows.append(
            f'<div class="yp-rescue-row">'
            f'<div class="yp-rescue-idx">{idx:02d}</div>'
            f'<div>'
            f'<div><span class="yp-rescue-title">{html.escape(item["action"])}</span>'
            f'<span class="yp-rescue-tier">{html.escape(item["tier"])}</span></div>'
            f'<div class="yp-rescue-detail">{html.escape(item["detail"])} — {html.escape(item["benefit"])}</div>'
            f'</div>'
            f'<div><span class="{badge_cls}">{html.escape(badge_txt)}</span></div>'
            f'</div>'
        )
    st.markdown("".join(rows), unsafe_allow_html=True)


def render_critical_ratio(critical_ratio: float):
    st.markdown(
        f'<div style="padding-top:4px;">'
        f'<div class="yp-kicker" style="margin-bottom:4px;">Kritik hizmet oranı</div>'
        f'<div style="font-size:32px; font-weight:700; color:var(--yp-accent); font-variant-numeric:tabular-nums; line-height:1.1;">'
        f'%{critical_ratio * 100:.1f}</div>'
        f'<div style="font-size:13px; color:var(--yp-muted); margin-top:2px;">Hedeflenen karşılama düzeyi</div>'
        f'</div>',
        unsafe_allow_html=True,
    )


def render_styled_table(
    df,
    lower_is_better: tuple[str, ...] = (),
    higher_is_better: tuple[str, ...] = (),
    highlight_contains: str = "HistGradientBoosting",
):
    st.markdown(
        render_table(df, lower_is_better, higher_is_better, highlight_contains),
        unsafe_allow_html=True,
    )


# ==============================================================================
# 6. PLOTLY GRAFİK BİLEŞENLERİ (TEK ORTAK TEMA)
# ==============================================================================
def plot_xai_impact(xai_dict: dict, theme: dict):
    xai_df = pd.DataFrame({
        "Faktör": list(xai_dict.keys()),
        "Etki (kg)": list(xai_dict.values()),
    }).sort_values("Etki (kg)")

    if xai_df.empty:
        render_notice("Girdiler nötr referans koşullarda (bulutlu, normal gün, üretim talebi aşmıyor).")
        return

    fig = go.Figure(go.Bar(
        x=xai_df["Etki (kg)"],
        y=xai_df["Faktör"],
        orientation="h",
        marker_color=[theme["accent"] if v < 0 else theme["risk"] for v in xai_df["Etki (kg)"]],
        text=[f"{v:+.2f} kg" for v in xai_df["Etki (kg)"]],
        textposition="outside",
        cliponaxis=False,
    ))
    fig.update_layout(**get_plot_layout(theme, height=250, orientation="h"))
    fig.update_layout(xaxis_title="İsrafa etki (kg)", yaxis_title="")
    st.plotly_chart(fig, width="stretch", config=PLOT_CONFIG)


def plot_reason_proba(classes, proba_arr, reason_tr: dict, theme: dict):
    proba_df = pd.DataFrame({
        "Sebep": [reason_tr.get(c, c) for c in classes],
        "Olasılık (%)": proba_arr * 100,
    }).sort_values("Olasılık (%)", ascending=True)
    fig = px.bar(
        proba_df,
        x="Olasılık (%)",
        y="Sebep",
        orientation="h",
        color_discrete_sequence=[theme["accent"]],
        text=[f"%{v:.1f}" for v in proba_df["Olasılık (%)"]],
    )
    fig.update_traces(textposition="outside", cliponaxis=False)
    fig.update_layout(**get_plot_layout(theme, height=250, orientation="h"))
    fig.update_layout(xaxis_range=[0, 114], yaxis_title="")
    st.plotly_chart(fig, width="stretch", config=PLOT_CONFIG)


def plot_cost_curve(cost_df: pd.DataFrame, opt_q: float, mean_dem: float, theme: dict):
    fig = px.line(
        cost_df,
        x="Üretim miktarı (kg)",
        y=["Toplam beklenen maliyet", "Fazla üretim kaybı", "Eksik üretim kaybı"],
        color_discrete_map={
            "Toplam beklenen maliyet": theme["text"],
            "Fazla üretim kaybı": theme["muted"],
            "Eksik üretim kaybı": theme["risk"],
        },
    )
    fig.update_traces(line=dict(width=2.5))
    fig.add_vline(
        x=opt_q, line_dash="dash", line_color=theme["accent"],
        annotation_text=f"Optimum {opt_q:.1f} kg",
        annotation_font_color=theme["accent"],
    )
    fig.add_vline(
        x=mean_dem, line_dash="dot", line_color=theme["muted"],
        annotation_text=f"Beklenen talep {mean_dem:.0f} kg",
        annotation_position="bottom right",
        annotation_font_color=theme["muted"],
    )
    fig.update_layout(**get_plot_layout(theme, height=340, orientation="v"))
    fig.update_layout(margin=dict(l=8, r=16, t=36, b=8), yaxis_title="Beklenen maliyet (₺)")
    st.plotly_chart(fig, width="stretch", config=PLOT_CONFIG)


def plot_multi_model(multi_dict: dict, theme: dict):
    mp_df = pd.DataFrame({
        "Model": list(multi_dict.keys()),
        "Tahmini israf (kg)": [round(v, 2) for v in multi_dict.values()],
    }).sort_values("Tahmini israf (kg)", ascending=True)
    fig = px.bar(
        mp_df,
        x="Tahmini israf (kg)",
        y="Model",
        orientation="h",
        text=[f"{v:.2f} kg" for v in mp_df["Tahmini israf (kg)"]],
        color_discrete_sequence=[theme["accent"]],
    )
    fig.update_traces(textposition="outside", cliponaxis=False)
    fig.update_layout(**get_plot_layout(theme, height=220, orientation="h"))
    fig.update_layout(yaxis_title="")
    st.plotly_chart(fig, width="stretch", config=PLOT_CONFIG)


def plot_waste_distribution(dataset_df: pd.DataFrame, theme: dict):
    fig = px.histogram(
        dataset_df, x="Waste_Quantity", nbins=30,
        title="İsraf miktarı dağılımı (kg)",
        color_discrete_sequence=[theme["accent"]],
    )
    fig.update_layout(**get_plot_layout(theme, height=280, orientation="v"))
    fig.update_layout(xaxis_title="İsraf (kg)", yaxis_title="Gün sayısı")
    st.plotly_chart(fig, width="stretch", config=PLOT_CONFIG)


def plot_waste_reasons(dataset_df: pd.DataFrame, reason_tr: dict, theme: dict):
    rc = dataset_df["Waste_Reason"].value_counts().reset_index()
    rc.columns = ["İsraf nedeni", "Kayıt"]
    rc["İsraf nedeni"] = rc["İsraf nedeni"].map(lambda x: reason_tr.get(x, x))
    fig = px.bar(
        rc.sort_values("Kayıt"), x="Kayıt", y="İsraf nedeni", orientation="h",
        title="İsraf nedenleri", color_discrete_sequence=[theme["accent"]],
    )
    fig.update_layout(**get_plot_layout(theme, height=280, orientation="h"))
    fig.update_layout(yaxis_title="")
    st.plotly_chart(fig, width="stretch", config=PLOT_CONFIG)


def plot_feature_importance(gi_dict: dict, theme: dict):
    fi = pd.DataFrame({
        "Faktör": list(gi_dict.keys()),
        "Önem (%)": [round(v, 1) for v in gi_dict.values()],
    }).sort_values("Önem (%)")
    fig = px.bar(
        fi, x="Önem (%)", y="Faktör", orientation="h",
        text=[f"%{v:.1f}" for v in fi["Önem (%)"]],
        title="Test döneminde değişkenlerin katkısı (%)",
        color_discrete_sequence=[theme["accent"]],
    )
    fig.update_traces(textposition="outside", cliponaxis=False)
    fig.update_layout(**get_plot_layout(theme, height=300, orientation="h"))
    fig.update_layout(yaxis_title="")
    st.plotly_chart(fig, width="stretch", config=PLOT_CONFIG)


def plot_model_comparison(df: pd.DataFrame, theme: dict):
    col1, col2 = st.columns(2, gap="large")
    with col1:
        fig_m = px.bar(
            df, x="Model", y="MAE (kg)", text="MAE (kg)",
            title="Ortalama hata — MAE (düşük iyi)",
            color_discrete_sequence=[theme["accent"]],
        )
        fig_m.update_traces(textposition="outside", cliponaxis=False)
        fig_m.update_layout(**get_plot_layout(theme, height=280, orientation="v"))
        fig_m.update_layout(xaxis_title="")
        st.plotly_chart(fig_m, width="stretch", config=PLOT_CONFIG)
    with col2:
        fig_r = px.bar(
            df[df["R² Skoru"] > 0], x="Model", y="R² Skoru", text="R² Skoru",
            title="Açıklanan varyans — R² (yüksek iyi)",
            color_discrete_sequence=[theme["text"]],
        )
        fig_r.update_traces(textposition="outside", cliponaxis=False)
        fig_r.update_layout(**get_plot_layout(theme, height=280, orientation="v"))
        fig_r.update_layout(xaxis_title="")
        st.plotly_chart(fig_r, width="stretch", config=PLOT_CONFIG)
