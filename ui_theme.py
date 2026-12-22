"""
Yemekhane Talep & İsraf Karar Destek Sistemi - Tasarım ve Tema Modülü
=====================================================================
Karanlık (Dark) ve Aydınlık (Light) tema ile %100 uyumlu, modern ve tutarlı
UI bileşenleri, adaptif renkler ve Plotly tema tanımları.
"""

import streamlit as st

# ==============================================================================
# 1. ADAPTİF VE CANLI RENK PALETİ (HER İKİ TEMAYLA DA UYUMLU)
# ==============================================================================
ACCENT = "#10b981"        # Zümrüt Yeşili (Emerald 500 - Canlı ve net)
PRIMARY = "#3b82f6"       # İşlem Mavisi (Blue 500)
NEG = "#f43f5e"           # İsraf / Risk Kırmızısı (Rose 500)
WARN = "#f59e0b"          # Dikkat Sarısı (Amber 500)
PURPLE = "#a855f7"        # Yapay Zeka Moru (Purple 500)
CYAN = "#06b6d4"          # Bilgi Turkuazı (Cyan 500)
MUTED = "#94a3b8"         # Nötr Gri (Slate 400)
LINE = "rgba(128, 128, 128, 0.2)"

# Grafik Renkleri (Karanlıkta kaybolmayan canlı tonlar)
CHART_BLUE = "#38bdf8"    # Açık Mavi / Gökyüzü (Sky 400)
CHART_INDIGO = "#818cf8"  # İndigo (Indigo 400)
CHART_MUTED = "#94a3b8"   # Nötr gri çizgi/bar

# ==============================================================================
# 2. GRAFİK TEMA DÜZENİ (PLOTLY - ADAPTİF)
# ==============================================================================
PLOT_LAYOUT = dict(
    margin=dict(l=15, r=15, t=40, b=15),
    font=dict(family="Plus Jakarta Sans, -apple-system, sans-serif", size=12),
    height=310,
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    xaxis=dict(showgrid=True, gridcolor="rgba(128, 128, 128, 0.15)", zeroline=False),
    yaxis=dict(showgrid=True, gridcolor="rgba(128, 128, 128, 0.15)", zeroline=False),
    hoverlabel=dict(
        bgcolor="#0f172a",
        font_size=12,
        font_family="Plus Jakarta Sans, -apple-system, sans-serif",
        font_color="#ffffff"
    )
)

# ==============================================================================
# 3. ÖZEL CSS STİLLERİ (STREAMLIT NATIVE DEĞİŞKENLERLE TAM UYUM)
# ==============================================================================
CUSTOM_CSS = f"""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

    html, body, [class*="css"] {{
        font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
    }}

    [data-testid="stSidebar"], [data-testid="collapsedControl"] {{ display: none; }}
    .block-container {{ max-width: 1200px; padding-top: 1.5rem; padding-bottom: 3.5rem; }}

    h1, h2, h3, h4 {{
        font-family: 'Plus Jakarta Sans', sans-serif;
        font-weight: 700;
        letter-spacing: -0.02em;
        color: var(--text-color) !important;
    }}

    /* HERO HEADER - ADAPTİF VE ŞIK AMBİYANS */
    .hero-container {{
        background: linear-gradient(135deg, rgba(16, 185, 129, 0.12) 0%, rgba(59, 130, 246, 0.08) 50%, rgba(168, 85, 247, 0.08) 100%) !important;
        border: 1px solid rgba(16, 185, 129, 0.3) !important;
        border-radius: 16px;
        padding: 24px 28px;
        margin-bottom: 24px;
        position: relative;
        backdrop-filter: blur(12px);
        box-shadow: 0 8px 24px rgba(0, 0, 0, 0.06);
    }}
    .hero-title {{
        font-size: 1.65rem;
        font-weight: 800;
        margin: 6px 0 8px 0;
        color: var(--text-color) !important;
        letter-spacing: -0.025em;
        line-height: 1.25;
    }}
    .hero-sub {{
        color: var(--text-color) !important;
        opacity: 0.78;
        font-size: 0.92rem;
        margin: 0;
        line-height: 1.45;
    }}

    /* ADIM / STEPPER BANNER */
    .step-banner {{
        background: var(--secondary-background-color) !important;
        border: 1px solid rgba(128, 128, 128, 0.2) !important;
        border-radius: 12px;
        padding: 13px 18px;
        margin: 20px 0 14px 0;
        display: flex;
        align-items: center;
        gap: 14px;
        box-shadow: 0 2px 6px rgba(0, 0, 0, 0.04);
    }}
    .step-number {{
        background: linear-gradient(135deg, #10b981 0%, #059669 100%) !important;
        color: #ffffff !important;
        width: 32px;
        height: 32px;
        border-radius: 8px;
        display: flex;
        align-items: center;
        justify-content: center;
        font-weight: 700;
        font-size: 0.95rem;
        flex-shrink: 0;
        box-shadow: 0 2px 6px rgba(16, 185, 129, 0.35);
    }}
    .step-info {{
        flex: 1;
    }}
    .step-title {{
        font-weight: 700;
        font-size: 1.02rem;
        color: var(--text-color) !important;
        margin-bottom: 2px;
    }}
    .step-desc {{
        font-size: 0.83rem;
        color: var(--text-color) !important;
        opacity: 0.72;
    }}

    /* MODERN KPI KARTLARI */
    .card {{
        background: var(--secondary-background-color) !important;
        border: 1px solid rgba(128, 128, 128, 0.2) !important;
        border-radius: 14px;
        padding: 16px 20px;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.04);
        transition: all 0.25s cubic-bezier(0.4, 0, 0.2, 1);
        height: 100%;
        position: relative;
        overflow: hidden;
    }}
    .card:hover {{
        transform: translateY(-2px);
        box-shadow: 0 10px 24px rgba(0, 0, 0, 0.09);
        border-color: rgba(16, 185, 129, 0.5) !important;
    }}
    .card .icon-bubble {{
        font-size: 1.3rem;
        margin-bottom: 6px;
        display: inline-block;
    }}
    .card .lbl {{
        color: var(--text-color) !important;
        opacity: 0.72;
        font-size: 0.78rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        margin-bottom: 4px;
    }}
    .card .val {{
        font-size: 1.85rem;
        font-weight: 750;
        letter-spacing: -0.02em;
        margin: 2px 0 6px 0;
        color: var(--text-color);
    }}
    .card .note {{
        color: var(--text-color) !important;
        opacity: 0.68;
        font-size: 0.8rem;
    }}

    /* KART KENARIK VURGULARI */
    .border-accent {{ border-left: 4px solid {ACCENT} !important; }}
    .border-primary {{ border-left: 4px solid {PRIMARY} !important; }}
    .border-neg {{ border-left: 4px solid {NEG} !important; }}
    .border-warn {{ border-left: 4px solid {WARN} !important; }}
    .border-purple {{ border-left: 4px solid {PURPLE} !important; }}

    /* ÇİPLER (CHIPS / BADGES) */
    .chip {{
        display: inline-flex;
        align-items: center;
        gap: 6px;
        background: var(--secondary-background-color) !important;
        border: 1px solid rgba(128, 128, 128, 0.22) !important;
        border-radius: 999px;
        padding: 4px 14px;
        margin: 0 6px 6px 0;
        font-size: 0.82rem;
        font-weight: 550;
        color: var(--text-color) !important;
    }}

    /* SEKMELER (TABS) */
    .stTabs [data-baseweb="tab-list"] {{
        gap: 8px;
        border-bottom: 2px solid rgba(128, 128, 128, 0.2);
        padding-bottom: 2px;
    }}
    .stTabs [data-baseweb="tab"] {{
        border-radius: 8px 8px 0 0;
        padding: 10px 18px;
        font-weight: 600;
        color: var(--text-color);
        opacity: 0.7;
        font-size: 0.93rem;
        transition: all 0.15s ease;
    }}
    .stTabs [data-baseweb="tab"]:hover {{
        opacity: 1;
        color: {ACCENT};
    }}
    .stTabs [aria-selected="true"] {{
        opacity: 1 !important;
        color: {ACCENT} !important;
        border-bottom: 2px solid {ACCENT} !important;
        background: transparent !important;
    }}

    /* BUTONLAR */
    .stButton > button[kind="primary"] {{
        background: linear-gradient(135deg, {ACCENT} 0%, #059669 100%) !important;
        color: #ffffff !important;
        font-weight: 650 !important;
        border: none !important;
        border-radius: 10px !important;
        padding: 0.65rem 1.6rem !important;
        box-shadow: 0 4px 12px rgba(16, 185, 129, 0.35) !important;
        transition: all 0.2s ease !important;
    }}
    .stButton > button[kind="primary"]:hover {{
        transform: translateY(-1px) !important;
        box-shadow: 0 6px 18px rgba(16, 185, 129, 0.5) !important;
    }}
    .stButton > button {{
        border-radius: 10px !important;
        font-weight: 600 !important;
        transition: all 0.15s ease !important;
    }}

    /* GENEL FORM ELEMANLARI */
    div[data-baseweb="input"] {{
        border-radius: 8px !important;
    }}
    hr {{
        margin: 1.8rem 0;
        border-color: rgba(128, 128, 128, 0.2);
    }}
</style>
"""


def apply_custom_css():
    """Uygulamaya özel CSS stil tanımlarını enjekte eder."""
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


# ==============================================================================
# 4. GÖRSEL BİLEŞENLER (HTML YARDIMCILARI)
# ==============================================================================
def render_hero_header():
    """Modern Hero Banner çizer."""
    st.markdown(f"""
    <div class="hero-container">
        <h1 class="hero-title">Üniversite Yemekhanesi Talep & Gıda İsrafı Karar Destek Sistemi</h1>
        <p class="hero-sub">2 Aşamalı Dinamik Tahminleme &nbsp;·&nbsp; Newsvendor Emniyetli Üretim &nbsp;·&nbsp; P50/P90 Kuantil Risk Analizi &nbsp;·&nbsp; Açıklanabilir Yapay Zeka (XAI) &nbsp;|&nbsp; TÜBİTAK 2209-A</p>
    </div>
    """, unsafe_allow_html=True)


def step_banner(step_num: int, title: str, desc: str):
    """Aşamalı operasyon akışı için görsel adım başlığı oluşturur."""
    st.markdown(f"""
    <div class="step-banner">
        <div class="step-number">{step_num}</div>
        <div class="step-info">
            <div class="step-title">{title}</div>
            <div class="step-desc">{desc}</div>
        </div>
    </div>
    """, unsafe_allow_html=True)


def card(label: str, value: str, note: str = "", color: str = None, icon: str = "", border: str = None) -> str:
    """
    Modern KPI / İstatistik kartı oluşturur.
    Tema rengine otomatik uyum sağlar.
    """
    border_class = f"border-{border}" if border else ""
    icon_html = f'<div class="icon-bubble">{icon}</div>' if icon else ''
    style = f"color:{color};" if color else ""
    return (f'<div class="card {border_class}">'
            f'{icon_html}'
            f'<div class="lbl">{label}</div>'
            f'<div class="val" style="{style}">{value}</div>'
            f'<div class="note">{note}</div></div>')


def chip(text: str, icon: str = "") -> str:
    """Etiket (chip / rozet) stili HTML elemanı oluşturur."""
    icon_html = f"<span>{icon}</span> " if icon else ""
    return f'<span class="chip">{icon_html}{text}</span>'
