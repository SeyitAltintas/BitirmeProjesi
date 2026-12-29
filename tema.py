"""
Tasarım sistemi, açık/koyu tema CSS'i, kart bileşenleri ve Plotly grafikleri.
Fonksiyonlar sayfa yüklenişindeki çalışma sırasına göre dizilmiştir.
"""

import html
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# ==============================================================================
# 1. RENK PALETLERİ VE GENEL GÖRSEL AYARLAR
# ==============================================================================
# Açık ve koyu tema için ortak renk sözlükleri.
TEMALAR = {
    "acik": {
        "arka_plan": "#FFFFFF",
        "yuzey": "#F5F6F4",
        "metin": "#17201B",
        "soluk": "#5F6B64",
        "vurgu": "#1F6F50",
        "risk": "#B4432F",
        "kenarlik": "rgba(23, 32, 27, 0.10)",
        "kenarlik_guclu": "rgba(23, 32, 27, 0.18)",
        "izgara": "rgba(23, 32, 27, 0.07)",
        "cubuk_arka_plan": "rgba(23, 32, 27, 0.06)",
        "vurgu_yumusak": "rgba(31, 111, 80, 0.12)",
        "risk_yumusak": "rgba(180, 67, 47, 0.10)",
        "uzerinde_arka_plan": "#17201B",
        "uzerinde_metin": "#FFFFFF",
        "vurgu_uzeri": "#FFFFFF",
    },
    "koyu": {
        "arka_plan": "#111613",
        "yuzey": "#18201B",
        "metin": "#EEF2EF",
        "soluk": "#9AA69F",
        "vurgu": "#38A177",
        "risk": "#E06C58",
        "kenarlik": "rgba(238, 242, 239, 0.10)",
        "kenarlik_guclu": "rgba(238, 242, 239, 0.18)",
        "izgara": "rgba(238, 242, 239, 0.07)",
        "cubuk_arka_plan": "rgba(238, 242, 239, 0.08)",
        "vurgu_yumusak": "rgba(56, 161, 119, 0.18)",
        "risk_yumusak": "rgba(224, 108, 88, 0.16)",
        "uzerinde_arka_plan": "#EEF2EF",
        "uzerinde_metin": "#111613",
        "vurgu_uzeri": "#FFFFFF",
    },
}

# Ortak yazı tipi ve Plotly etkileşim ayarları.
YAZI_TIPI = "'Instrument Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif"
GRAFIK_AYARI = {"displayModeBar": False, "responsive": True}


def sayfa_ve_temayi_kur() -> dict:
    """Sayfa ayarını, tema seçiciyi, CSS'i ve üst başlığı başlatır."""
    # 1. Geniş sayfa düzenini ve başlığı ayarla.
    st.set_page_config(
        page_title="Yemekhane Üretim Planı",
        layout="wide",
        initial_sidebar_state="collapsed",
    )
    if "tema_modu" not in st.session_state:
        st.session_state["tema_modu"] = "acik"

    # 2. Sağ üstte açık/koyu tema seçiciyi çiz.
    ust_sol, ust_sag = st.columns([4.2, 1], vertical_alignment="center")
    with ust_sag:
        secilen = st.segmented_control(
            "Tema",
            options=["acik", "koyu"],
            default=st.session_state["tema_modu"],
            format_func=lambda m: ":material/light_mode:" if m == "acik" else ":material/dark_mode:",
            label_visibility="collapsed",
            key="tema_secici",
        )
        if secilen is not None:
            st.session_state["tema_modu"] = secilen

    # 3. Seçili temanın renk paletini al ve CSS stillerini uygula.
    mod = st.session_state["tema_modu"]
    aktif_tema = tema_al(mod)
    tema_css_uygula(mod)

    # 4. Sol üstte uygulama başlığını çiz.
    with ust_sol:
        st.markdown(
            '<div class="yp-brand">'
            '<h1 class="yp-title">Yemekhane Üretim Planı</h1>'
            '<p class="yp-subtitle">Günlük talep tahmini, israf riski ve maliyet optimizasyonu</p>'
            '</div>',
            unsafe_allow_html=True,
        )
    return aktif_tema


def tema_al(mod: str = "acik") -> dict:
    """Seçili moda göre açık veya koyu renk paletini döndürür."""
    return TEMALAR["koyu"] if mod == "koyu" else TEMALAR["acik"]


# ==============================================================================
# 2. RAFİNE MİNİMAL CSS
# ==============================================================================
def tema_css_uygula(mod: str = "acik"):
    """Aktif temaya göre arka plan, kart, form ve tablo CSS'ini sayfaya basar."""
    t = tema_al(mod)
    renk_semasi = "dark" if mod == "koyu" else "light"
    if mod == "koyu":
        kontur_rengi = "%2338A177"
        kontur_op = "0.14"
        parilti_ust = "rgba(56, 161, 119, 0.16)"
        parilti_alt = "rgba(224, 108, 88, 0.06)"
        cam_yuzey = "rgba(24, 32, 27, 0.74)"
        cam_arka_plan = "rgba(17, 22, 19, 0.72)"
        isik_yansima = "rgba(238, 242, 239, 0.09)"
    else:
        kontur_rengi = "%231F6F50"
        kontur_op = "0.11"
        parilti_ust = "rgba(31, 111, 80, 0.10)"
        parilti_alt = "rgba(180, 67, 47, 0.045)"
        cam_yuzey = "rgba(245, 246, 244, 0.78)"
        cam_arka_plan = "rgba(255, 255, 255, 0.76)"
        isik_yansima = "rgba(255, 255, 255, 0.85)"

    # Sürdürülebilirlik / Yeşil Kampüs temasına uygun tam kesintisiz (seamless) topografik kontur SVG deseni
    kontur_svg = (
        f"data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='480' height='480' viewBox='0 0 480 480'%3E"
        f"%3Cg fill='none' stroke='{kontur_rengi}' stroke-width='1.15' stroke-opacity='{kontur_op}'%3E"
        f"%3Cpath d='M0 40 C 120 0, 360 80, 480 40'/%3E"
        f"%3Cpath d='M0 120 C 120 80, 360 160, 480 120'/%3E"
        f"%3Cpath d='M0 200 C 120 160, 360 240, 480 200'/%3E"
        f"%3Cpath d='M0 280 C 120 240, 360 320, 480 280'/%3E"
        f"%3Cpath d='M0 360 C 120 320, 360 400, 480 360'/%3E"
        f"%3Cpath d='M0 440 C 120 400, 360 480, 480 440'/%3E"
        f"%3C/g%3E%3C/svg%3E"
    )

    css = f"""
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Instrument+Sans:wght@400;500;600;700&subset=latin-ext&display=swap');

        :root {{
            --yp-bg: {t["arka_plan"]};
            --yp-surface: {t["yuzey"]};
            --yp-glass: {cam_yuzey};
            --yp-glass-bg: {cam_arka_plan};
            --yp-text: {t["metin"]};
            --yp-muted: {t["soluk"]};
            --yp-accent: {t["vurgu"]};
            --yp-risk: {t["risk"]};
            --yp-border: {t["kenarlik"]};
            --yp-border-strong: {t["kenarlik_guclu"]};
            --background-color: {t["arka_plan"]};
            --secondary-background-color: {t["yuzey"]};
            --text-color: {t["metin"]};
            --primary-color: {t["vurgu"]};
        }}

        html, body, [data-testid="stApp"] {{
            background-color: var(--yp-bg) !important;
            color: var(--yp-text) !important;
            font-family: {YAZI_TIPI} !important;
            font-size: 16px;
            color-scheme: {renk_semasi};
            -webkit-font-smoothing: antialiased;
        }}

        /* Arka plan: Organik topografik kontur çizgileri + yumuşak atmosfer ışığı */
        [data-testid="stAppViewContainer"] {{
            background-color: var(--yp-bg) !important;
            background-image:
                radial-gradient(ellipse 72% 45% at 50% -8%, {parilti_ust}, transparent 70%),
                radial-gradient(ellipse 45% 40% at 92% 96%, {parilti_alt}, transparent 70%),
                url("{kontur_svg}") !important;
            background-size: 100% 100%, 100% 100%, 480px 480px !important;
            background-position: top center, bottom right, 0 0 !important;
            background-attachment: fixed !important;
            color: var(--yp-text) !important;
            font-family: {YAZI_TIPI} !important;
        }}

        /* Üst Streamlit barını sadeleştir (Deploy yazısını gizle, arka plan kesintisiz aksın) */
        [data-testid="stHeader"] {{
            background-color: transparent !important;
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
            font-family: {YAZI_TIPI};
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

        /* Premium simge tema seçici (Apple / Linear hap kapsül) */
        [data-testid="stButtonGroup"] {{
            display: flex;
            justify-content: flex-end;
        }}
        [data-testid="stButtonGroup"] > div {{
            display: inline-flex !important;
            width: auto !important;
            background-color: var(--yp-glass) !important;
            border: 1px solid var(--yp-border-strong) !important;
            border-radius: 999px !important;
            padding: 3px !important;
            gap: 2px !important;
            backdrop-filter: blur(10px) !important;
            -webkit-backdrop-filter: blur(10px) !important;
        }}
        [data-testid="stButtonGroup"] button {{
            width: 36px !important;
            min-width: 36px !important;
            height: 32px !important;
            min-height: 32px !important;
            padding: 0 !important;
            border: none !important;
            border-radius: 999px !important;
            background-color: transparent !important;
            color: var(--yp-muted) !important;
            display: inline-flex !important;
            align-items: center !important;
            justify-content: center !important;
        }}
        [data-testid="stButtonGroup"] button:hover {{
            color: var(--yp-text) !important;
            background-color: {t["cubuk_arka_plan"]} !important;
        }}
        [data-testid="stButtonGroup"] button p,
        [data-testid="stButtonGroup"] button span {{
            color: var(--yp-muted) !important;
            font-size: 18px !important;
            line-height: 1 !important;
            display: inline-flex !important;
            align-items: center !important;
            justify-content: center !important;
        }}
        [data-testid="stButtonGroup"] button[aria-checked="true"],
        [data-testid="stButtonGroup"] button[aria-pressed="true"],
        [data-testid="stButtonGroup"] button[data-testid*="Active"] {{
            background-color: var(--yp-accent) !important;
            color: #FFFFFF !important;
        }}
        [data-testid="stButtonGroup"] button[aria-checked="true"] p,
        [data-testid="stButtonGroup"] button[aria-checked="true"] span,
        [data-testid="stButtonGroup"] button[aria-pressed="true"] p,
        [data-testid="stButtonGroup"] button[aria-pressed="true"] span,
        [data-testid="stButtonGroup"] button[data-testid*="Active"] p,
        [data-testid="stButtonGroup"] button[data-testid*="Active"] span {{
            color: #FFFFFF !important;
        }}

        /* Özel ince kaydırma çubuğu ve metin seçim rengi */
        ::selection {{
            background-color: {t["vurgu_yumusak"]};
            color: var(--yp-text);
        }}
        ::-webkit-scrollbar {{
            width: 6px;
            height: 6px;
        }}
        ::-webkit-scrollbar-track {{
            background: transparent;
        }}
        ::-webkit-scrollbar-thumb {{
            background-color: var(--yp-border-strong);
            border-radius: 999px;
        }}
        ::-webkit-scrollbar-thumb:hover {{
            background-color: var(--yp-muted);
        }}

        /* Yerel st.container(border=True) — buzlu cam + 1px üst ışık yansıması */
        [data-testid="stVerticalBlockBorderWrapper"] {{
            border-color: var(--yp-border) !important;
            border-radius: 14px !important;
            background-color: var(--yp-glass) !important;
            backdrop-filter: blur(12px) saturate(115%) !important;
            -webkit-backdrop-filter: blur(12px) saturate(115%) !important;
            box-shadow: inset 0 1px 0 {isik_yansima} !important;
            padding: 4px !important;
        }}

        /* Sekmeler — Stripe tarzı: aktif sekmede yumuşak yeşil vurgu + net 2px alt çizgi */
        [role="tablist"],
        [data-baseweb="tab-list"] {{
            gap: 20px;
            border-bottom: 1px solid var(--yp-border);
            margin-bottom: 22px;
        }}
        [role="tab"],
        [data-baseweb="tab"] {{
            position: relative;
            background: transparent !important;
            padding: 8px 14px 11px 14px !important;
            border-radius: 8px 8px 0 0 !important;
            font-size: 16px !important;
            font-weight: 500 !important;
            color: var(--yp-muted) !important;
            transition: color 0.16s ease, background-color 0.16s ease !important;
        }}
        [role="tab"]:hover,
        [data-baseweb="tab"]:hover {{
            color: var(--yp-text) !important;
            background-color: {t["cubuk_arka_plan"]} !important;
        }}
        [role="tab"][aria-selected="true"],
        [data-baseweb="tab"][aria-selected="true"] {{
            color: var(--yp-accent) !important;
            font-weight: 600 !important;
            background: linear-gradient(180deg, transparent 0%, {t["vurgu_yumusak"]} 100%) !important;
            border-bottom: 2px solid var(--yp-accent) !important;
        }}
        [data-baseweb="tab-highlight"] {{
            background-color: var(--yp-accent) !important;
            height: 2px !important;
        }}

        /* Butonlar (gradyansız, gölgesiz, net) */
        [data-testid="stBaseButton-primary"] {{
            background-color: var(--yp-accent) !important;
            color: {t["vurgu_uzeri"]} !important;
            border: 1px solid var(--yp-accent) !important;
            border-radius: 10px !important;
            font-size: 16px !important;
            font-weight: 600 !important;
            padding: 11px 20px !important;
            box-shadow: none !important;
        }}
        [data-testid="stBaseButton-primary"] p,
        [data-testid="stBaseButton-primary"] span {{
            color: {t["vurgu_uzeri"]} !important;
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
            background-color: {t["vurgu_yumusak"]};
            color: var(--yp-accent);
            font-variant-numeric: tabular-nums;
        }}
        .yp-pill.muted {{
            background-color: {t["cubuk_arka_plan"]};
            color: var(--yp-muted);
        }}
        .yp-pill.risk {{
            background-color: {t["risk_yumusak"]};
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
            background-color: var(--yp-glass);
            backdrop-filter: blur(12px) saturate(115%);
            -webkit-backdrop-filter: blur(12px) saturate(115%);
            box-shadow: inset 0 1px 0 {isik_yansima};
            border: 1px solid var(--yp-border);
            border-radius: 12px;
            padding: 18px 20px;
            height: 100%;
        }}
        .yp-risk-track {{
            width: 100%;
            height: 4px;
            border-radius: 999px;
            background-color: {t["cubuk_arka_plan"]};
            margin-top: 10px;
            overflow: hidden;
        }}
        .yp-risk-fill {{
            height: 100%;
            border-radius: 999px;
            transform-origin: left center;
            animation: yp-bar-grow 0.65s cubic-bezier(0.22, 1, 0.36, 1) 0.1s both;
        }}
        .yp-risk-fill.risk {{ background-color: var(--yp-risk); }}
        .yp-risk-fill.vurgu {{ background-color: var(--yp-accent); }}
        .yp-card-head-row {{
            display: flex;
            align-items: center;
            gap: 10px;
            margin-bottom: 10px;
        }}
        .yp-head-icon {{
            width: 30px;
            height: 30px;
            flex-shrink: 0;
            border-radius: 8px;
            background-color: var(--yp-bg);
            border: 1px solid var(--yp-border);
            display: inline-flex;
            align-items: center;
            justify-content: center;
            color: var(--yp-accent);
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
        .yp-stat-val.vurgu {{ color: var(--yp-accent); }}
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
            background-color: {t["risk_yumusak"]};
            border-color: var(--yp-risk);
        }}
        .yp-notice.vurgu {{
            background-color: {t["vurgu_yumusak"]};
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
            background-color: {t["cubuk_arka_plan"]};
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
            background-color: {t["vurgu_yumusak"]};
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

        /* --- SAKİN MİKRO-ANİMASYONLAR & İLLÜSTRASYON ÇERÇEVELERİ --- */
        @keyframes yp-fade-up {{
            from {{ opacity: 0; transform: translateY(8px); }}
            to {{ opacity: 1; transform: translateY(0); }}
        }}
        @keyframes yp-bar-grow {{
            from {{ transform: scaleX(0); }}
            to {{ transform: scaleX(1); }}
        }}
        @keyframes yp-icon-pop {{
            from {{ opacity: 0; transform: scale(0.92); }}
            to {{ opacity: 1; transform: scale(1); }}
        }}
        @keyframes yp-pulse {{
            0%, 100% {{ opacity: 1; transform: scale(1); }}
            50% {{ opacity: 0.35; transform: scale(0.85); }}
        }}
        @keyframes yp-steam {{
            0% {{ opacity: 0; transform: translateY(3px); }}
            45% {{ opacity: 0.85; }}
            100% {{ opacity: 0; transform: translateY(-4px); }}
        }}

        .yp-hero-main {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            gap: 20px;
            margin: 6px 0 16px 0;
        }}
        .yp-hero-main .yp-hero-num {{
            margin: 0;
        }}
        .yp-menu-art {{
            width: 84px;
            height: 84px;
            flex-shrink: 0;
            border-radius: 16px;
            background-color: var(--yp-bg);
            border: 1px solid var(--yp-border);
            display: flex;
            align-items: center;
            justify-content: center;
            animation: yp-icon-pop 0.38s cubic-bezier(0.22, 1, 0.36, 1) both;
            transition: border-color 0.18s ease;
        }}
        .yp-menu-art:hover {{
            border-color: var(--yp-border-strong);
        }}
        .yp-steam-1 {{ animation: yp-steam 2.6s ease-in-out infinite; }}
        .yp-steam-2 {{ animation: yp-steam 2.6s ease-in-out 0.6s infinite; }}
        .yp-steam-3 {{ animation: yp-steam 2.6s ease-in-out 1.2s infinite; }}

        .yp-pulse-dot {{
            display: inline-block;
            width: 6px;
            height: 6px;
            border-radius: 999px;
            background-color: var(--yp-accent);
            margin-right: 6px;
            vertical-align: middle;
            animation: yp-pulse 2.4s ease-in-out infinite;
        }}

        .yp-seg-demand, .yp-seg-surplus {{
            transform-origin: left center;
            animation: yp-bar-grow 0.65s cubic-bezier(0.22, 1, 0.36, 1) both;
        }}
        .yp-seg-waste-overlay {{
            transform-origin: right center;
            animation: yp-bar-grow 0.65s cubic-bezier(0.22, 1, 0.36, 1) 0.12s both;
        }}

        .yp-stat {{
            transition: border-color 0.18s ease;
            animation: yp-fade-up 0.42s cubic-bezier(0.22, 1, 0.36, 1) both;
        }}
        .yp-stat:hover {{
            border-color: var(--yp-border-strong);
        }}
        .yp-delay-1 {{ animation-delay: 0.06s; }}
        .yp-delay-2 {{ animation-delay: 0.12s; }}
        .yp-delay-3 {{ animation-delay: 0.18s; }}

        .yp-rescue-icon {{
            width: 34px;
            height: 34px;
            border-radius: 9px;
            background-color: var(--yp-bg);
            border: 1px solid var(--yp-border);
            display: flex;
            align-items: center;
            justify-content: center;
            color: var(--yp-accent);
        }}
        .yp-meta-chip {{
            display: inline-flex;
            align-items: center;
            gap: 6px;
        }}

        /* --- MİKRO ETKİLEŞİM CİLASI --- */
        @keyframes yp-tab-in {{
            from {{ opacity: 0; transform: translateY(4px); }}
            to {{ opacity: 1; transform: translateY(0); }}
        }}
        [role="tabpanel"] {{
            animation: yp-tab-in 0.28s cubic-bezier(0.22, 1, 0.36, 1) both;
        }}
        [data-testid="stVerticalBlockBorderWrapper"] {{
            transition: border-color 0.18s ease;
        }}
        [data-testid="stVerticalBlockBorderWrapper"]:hover {{
            border-color: var(--yp-border-strong) !important;
        }}
        [data-testid="stSelectbox"] [role="group"],
        [data-testid="stDateInputField"],
        [data-testid="stNumberInputContainer"] {{
            transition: border-color 0.16s ease, box-shadow 0.16s ease;
        }}
        [data-testid="stSelectbox"] [role="group"]:focus-within,
        [data-testid="stDateInputField"]:focus-within,
        [data-testid="stNumberInputContainer"]:focus-within {{
            border-color: var(--yp-accent) !important;
            box-shadow: 0 0 0 2px {t["vurgu_yumusak"]} !important;
        }}
        [data-testid="stBaseButton-primary"],
        [data-testid="stBaseButton-secondary"],
        [data-testid="stButtonGroup"] button {{
            transition: transform 0.12s ease, opacity 0.16s ease, border-color 0.16s ease, background-color 0.16s ease !important;
        }}
        [data-testid="stBaseButton-primary"]:hover {{
            opacity: 0.92 !important;
        }}
        [data-testid="stBaseButton-primary"]:active,
        [data-testid="stBaseButton-secondary"]:active,
        [data-testid="stButtonGroup"] button:active {{
            transform: scale(0.985) !important;
        }}
        [data-testid="stBaseButton-secondary"]:hover {{
            border-color: var(--yp-accent) !important;
        }}
        [data-baseweb="tab"] {{
            transition: color 0.16s ease !important;
        }}
        [data-baseweb="tab"]:hover {{
            color: var(--yp-text) !important;
        }}
        .yp-balance-track {{
            cursor: default;
            transition: filter 0.18s ease;
        }}
        .yp-balance-track:hover .yp-seg-demand,
        .yp-balance-track:hover .yp-seg-waste-overlay {{
            filter: brightness(1.08);
        }}
        .yp-rescue-row {{
            transition: background-color 0.16s ease;
            border-radius: 8px;
        }}
        .yp-rescue-row:hover {{
            background-color: var(--yp-bg);
        }}

        @media (prefers-reduced-motion: reduce) {{
            *, *::before, *::after {{
                animation-duration: 0.001ms !important;
                animation-iteration-count: 1 !important;
                transition-duration: 0.001ms !important;
            }}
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
# 3. YERLEŞİM VE KART BİLEŞENLERİ (ÇALIŞMA SIRASINA GÖRE)
# ==============================================================================
def bosluk_ekle(yukseklik: int = 16):
    """Bileşenler arasına dikey piksel boşluğu ekler."""
    st.markdown(f'<div style="height:{yukseklik}px;"></div>', unsafe_allow_html=True)


def bildirim_ciz(metin: str, ton: str = ""):
    """Bilgi, uyarı veya özet kutusu çizer."""
    sinif = f"yp-notice {ton}".strip()
    st.markdown(f'<div class="{sinif}">{metin}</div>', unsafe_allow_html=True)


def ust_etiket_ciz(metin: str):
    """Kartların üstündeki küçük büyük-harf bölüm etiketini çizer."""
    st.markdown(f'<div class="yp-kicker">{html.escape(metin)}</div>', unsafe_allow_html=True)


def takvim_bilgisi_ciz(takvim_notu: str, tarih_metni: str, hava_anahtari: str = "Sunny"):
    """Gün tipi, hava ikonu ve tarih satırını çizer."""
    st.markdown(
        f'<div class="yp-meta-line">'
        f'<span class="yp-meta-chip">{_hava_ikonu(hava_anahtari)}<span>{html.escape(takvim_notu)}</span></span>'
        f'<span>{html.escape(tarih_metni)}</span>'
        f'</div>',
        unsafe_allow_html=True,
    )


def ana_ozet_ciz(
    uretim_miktari: float,
    beklenen_talep: float,
    planlanan_fazlalik: float,
    karsilama_orani: float,
    elle_girildi: bool,
    cubuk_israfi: float | None,
    aktif_tema: dict,
    kategori_anahtari: str = "Prepared Food",
    emniyet_yuzde: float = 5.5,
    onerilen_uretim: float | None = None,
):
    """Ana cevap kartının üst başlığını, menü illüstrasyonunu, KPI şeridini ve üretim dengesini çizer."""
    etiket_metni = "Planlanan üretim" if elle_girildi else "Önerilen üretim"
    rozet_sinifi = "yp-pill muted" if elle_girildi else "yp-pill"
    nabiz_html = "" if elle_girildi else '<span class="yp-pulse-dot"></span>'
    if elle_girildi:
        oneri_eki = f" · Öneri: {onerilen_uretim:.1f} kg" if onerilen_uretim is not None else ""
        rozet_metni = f"Elle güncellendi{oneri_eki}"
        birim_metni = "kg planlandı"
    else:
        if emniyet_yuzde > 0.2:
            rozet_metni = f"+%{emniyet_yuzde:.1f} Newsvendor emniyet payı"
        elif emniyet_yuzde < -0.2:
            rozet_metni = f"%{emniyet_yuzde:.1f} temkinli üretim payı"
        else:
            rozet_metni = "Talep dengesi (Newsvendor)"
        birim_metni = "kg pişirin"
    fark_isareti = "+" if planlanan_fazlalik >= 0 else ""

    st.markdown(
        f'<div class="yp-hero-top">'
        f'<div class="yp-kicker" style="margin-bottom:0;">{etiket_metni}</div>'
        f'<span class="{rozet_sinifi}">{nabiz_html}{rozet_metni}</span>'
        f'</div>'
        f'<div class="yp-hero-main">'
        f'<div class="yp-hero-num">{uretim_miktari:.1f} <span class="yp-hero-unit">{birim_metni}</span></div>'
        f'<div class="yp-menu-art" title="{html.escape(kategori_anahtari)}">{_menu_ikonu(kategori_anahtari, aktif_tema)}</div>'
        f'</div>'
        f'<div class="yp-kpi-strip">'
        f'<div><div class="yp-kpi-item-lbl">Beklenen talep</div>'
        f'<div class="yp-kpi-item-val">{beklenen_talep:.1f} kg</div></div>'
        f'<div><div class="yp-kpi-item-lbl">Planlanan fark</div>'
        f'<div class="yp-kpi-item-val">{fark_isareti}{planlanan_fazlalik:.1f} kg</div></div>'
        f'<div><div class="yp-kpi-item-lbl">Karşılama oranı</div>'
        f'<div class="yp-kpi-item-val">%{karsilama_orani * 100:.0f}</div></div>'
        f'</div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        _uretim_dengesi_cubugu(beklenen_talep, uretim_miktari, cubuk_israfi, aktif_tema),
        unsafe_allow_html=True,
    )


def _uretim_dengesi_cubugu(
    talep: float,
    planlanan: float,
    israf: float | None,
    aktif_tema: dict,
) -> str:
    """Talep, planlanan üretim ve tahmini israfı tek kg ekseninde gösteren yatay çubuk."""
    olcek_ust = max(talep, planlanan, 1.0)
    talep_yuzde = min(100.0, (talep / olcek_ust) * 100.0)
    planlanan_yuzde = min(100.0, (planlanan / olcek_ust) * 100.0)
    fazla_yuzde = max(0.0, planlanan_yuzde - talep_yuzde)

    israf_cubugu_html = ""
    if israf is not None and israf > 0:
        israf_yuzde = min(planlanan_yuzde, (israf / olcek_ust) * 100.0)
        sag_bosluk = max(0.0, 100.0 - planlanan_yuzde)
        israf_cubugu_html = (
            f'<div class="yp-seg-waste-overlay" '
            f'style="width:{israf_yuzde:.2f}%; right:{sag_bosluk:.2f}%;"></div>'
        )

    if israf is not None:
        israf_aciklama = (
            f'<span><span class="yp-dot" style="background:{aktif_tema["risk"]};"></span>'
            f'Tahmini israf: <strong>{israf:.1f} kg</strong></span>'
        )
    else:
        israf_aciklama = (
            f'<span><span class="yp-dot" style="background:{aktif_tema["cubuk_arka_plan"]}; '
            f'border:1px solid {aktif_tema["kenarlik_guclu"]};"></span>'
            f'Tahmini israf: hesaplanmadı</span>'
        )

    return (
        f'<div class="yp-balance-wrap">'
        f'<div class="yp-balance-header">'
        f'<span>Üretim dengesi</span>'
        f'<span style="font-variant-numeric: tabular-nums;">0 — {olcek_ust:.1f} kg</span>'
        f'</div>'
        f'<div class="yp-balance-track">'
        f'<div class="yp-seg-demand" style="width:{talep_yuzde:.2f}%;"></div>'
        f'<div class="yp-seg-surplus" style="width:{fazla_yuzde:.2f}%;"></div>'
        f'{israf_cubugu_html}'
        f'</div>'
        f'<div class="yp-balance-legend">'
        f'<span><span class="yp-dot" style="background:{aktif_tema["vurgu"]};"></span>Talep: <strong>{talep:.1f} kg</strong></span>'
        f'<span><span class="yp-dot" style="background:{aktif_tema["vurgu_yumusak"]}; border:1px solid {aktif_tema["vurgu"]};"></span>Planlanan: <strong>{planlanan:.1f} kg</strong></span>'
        f'{israf_aciklama}'
        f'</div>'
        f'</div>'
    )


def metrik_karti_ciz(
    kapsayici,
    etiket: str,
    deger: str,
    not_metni: str = "",
    ton: str = "",
    gecikme: int = 0,
    cubuk_yuzdesi: float | None = None,
    cubuk_tonu: str = "risk",
):
    """Rafine metrik kutusu (opsiyonel 4px risk çubuğuyla)."""
    deger_sinifi = f"yp-stat-val {ton}".strip()
    gecikme_sinifi = f" yp-delay-{gecikme}" if gecikme in (1, 2, 3) else ""
    cubuk_html = ""
    if cubuk_yuzdesi is not None:
        sinirli = max(4.0, min(100.0, float(cubuk_yuzdesi)))
        cubuk_html = f'<div class="yp-risk-track"><div class="yp-risk-fill {cubuk_tonu}" style="width:{sinirli:.1f}%;"></div></div>'
    not_html = f'<div class="yp-stat-note">{html.escape(not_metni)}</div>' if not_metni else ""
    kapsayici.markdown(
        f'<div class="yp-stat{gecikme_sinifi}">'
        f'<div class="yp-stat-lbl">{html.escape(etiket)}</div>'
        f'<div class="{deger_sinifi}">{html.escape(deger)}</div>'
        f'{cubuk_html}'
        f'{not_html}'
        f'</div>',
        unsafe_allow_html=True,
    )


def kart_basligi_ciz(baslik: str, alt_baslik: str = "", ikon: str = ""):
    """Kart başlığını, alt açıklamasını ve varsa sol ikonunu çizer."""
    svg = _baslik_ikonu(ikon) if ikon else ""
    if svg:
        alt_html = f'<div class="yp-card-sub" style="margin-bottom:0;">{html.escape(alt_baslik)}</div>' if alt_baslik else ""
        icerik = (
            f'<div class="yp-card-head-row">'
            f'<div class="yp-head-icon">{svg}</div>'
            f'<div><div class="yp-card-head">{html.escape(baslik)}</div>{alt_html}</div>'
            f'</div>'
        )
    else:
        alt_duz = f'<div class="yp-card-sub">{html.escape(alt_baslik)}</div>' if alt_baslik else ""
        icerik = f'<div class="yp-card-head">{html.escape(baslik)}</div>{alt_duz}'
    st.markdown(icerik, unsafe_allow_html=True)


def kurtarma_listesi_ciz(oneriler: list[dict], israf_kg: float):
    """İkinci Hayat önerilerini özel SVG ikonlu ve durum rozetli liste olarak çizer."""
    if not oneriler:
        bildirim_ciz("Bu menü kategorisi için tanımlı değerlendirme önerisi bulunamadı.")
        return
    satirlar = []
    for oge in oneriler:
        asgari_altinda = israf_kg < oge["asgari_miktar"]
        if asgari_altinda:
            rozet_sinifi = "yp-pill muted"
            rozet_metni = f"Asgari {oge['asgari_miktar']} kg gerekir · tahmini israf ({israf_kg:.1f} kg) bunun altında"
        else:
            rozet_sinifi = "yp-pill"
            rozet_metni = f"Uygun · asgari {oge['asgari_miktar']} kg"
        satirlar.append(
            f'<div class="yp-rescue-row">'
            f'<div class="yp-rescue-icon">{_kurtarma_ikonu(oge["kademe"])}</div>'
            f'<div>'
            f'<div><span class="yp-rescue-title">{html.escape(oge["eylem"])}</span>'
            f'<span class="yp-rescue-tier">{html.escape(oge["kademe"])}</span></div>'
            f'<div class="yp-rescue-detail">{html.escape(oge["detay"])} — {html.escape(oge["fayda"])}</div>'
            f'</div>'
            f'<div><span class="{rozet_sinifi}">{html.escape(rozet_metni)}</span></div>'
            f'</div>'
        )
    st.markdown("".join(satirlar), unsafe_allow_html=True)


def kritik_oran_ciz(kritik_oran: float):
    """Maliyet sekmesindeki kritik hizmet oranı göstergesini çizer."""
    st.markdown(
        f'<div style="padding-top:4px;">'
        f'<div class="yp-kicker" style="margin-bottom:4px;">Kritik hizmet oranı</div>'
        f'<div style="font-size:32px; font-weight:700; color:var(--yp-accent); font-variant-numeric:tabular-nums; line-height:1.1;">'
        f'%{kritik_oran * 100:.1f}</div>'
        f'<div style="font-size:13px; color:var(--yp-muted); margin-top:2px;">Hedeflenen karşılama düzeyi</div>'
        f'</div>',
        unsafe_allow_html=True,
    )


def tablo_ciz(
    tablo,
    dusuk_daha_iyi: tuple[str, ...] = (),
    yuksek_daha_iyi: tuple[str, ...] = (),
    vurgulanan_metin: str = "üretim",
):
    """Açık ve koyu tema ile tam uyumlu, tabular rakamlı minimal HTML tablo."""
    sutunlar = list(tablo.columns)
    en_iyi_degerler: dict[str, float] = {}
    for sutun, secici in [(s, min) for s in dusuk_daha_iyi] + [(s, max) for s in yuksek_daha_iyi]:
        if sutun in tablo.columns:
            sayilar = [float(v) for v in tablo[sutun] if _sayi_mi(v)]
            if sayilar:
                en_iyi_degerler[sutun] = secici(sayilar)

    baslik_html = "".join(f"<th>{html.escape(str(s))}</th>" for s in sutunlar)
    satirlar_html = []
    for _, satir in tablo.iterrows():
        ilk_deger = str(satir[sutunlar[0]])
        satir_sinifi = ' class="yp-row-highlight"' if (vurgulanan_metin and vurgulanan_metin.lower() in ilk_deger.lower()) else ""
        hucreler = []
        for s in sutunlar:
            deger = satir[s]
            en_iyi_mi = s in en_iyi_degerler and _sayi_mi(deger) and abs(float(deger) - en_iyi_degerler[s]) < 1e-9
            hucre_sinifi = ' class="yp-cell-best"' if en_iyi_mi else ""
            if isinstance(deger, float):
                gorunen = f"{deger:.3f}".rstrip("0").rstrip(".") if abs(deger) < 100 else f"{deger:.2f}"
                if "." not in gorunen and s != "Eğitim Süresi (s)":
                    gorunen = f"{deger:.2f}"
            else:
                gorunen = str(deger)
            hucreler.append(f"<td{hucre_sinifi}>{html.escape(gorunen)}</td>")
        satirlar_html.append(f"<tr{satir_sinifi}>{''.join(hucreler)}</tr>")

    st.markdown(
        f'<div class="yp-table-wrap"><table class="yp-table">'
        f'<thead><tr>{baslik_html}</tr></thead>'
        f'<tbody>{"".join(satirlar_html)}</tbody>'
        f'</table></div>',
        unsafe_allow_html=True,
    )


def _sayi_mi(deger) -> bool:
    """Değerin NaN olmayan geçerli bir sayı olup olmadığını kontrol eder."""
    try:
        if isinstance(deger, bool):
            return False
        sayi = float(deger)
        return sayi == sayi
    except (TypeError, ValueError):
        return False


# ==============================================================================
# 4. SVG İKON VE İLLÜSTRASYON YARDIMCILARI
# ==============================================================================
def _hava_ikonu(hava_anahtari: str) -> str:
    """Hava durumuna göre küçük SVG ikon döndürür."""
    ikonlar = {
        "Sunny": (
            '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round">'
            '<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.93 4.93l1.41 1.41M17.66 17.66l1.41 1.41M2 12h2M20 12h2M4.93 19.07l1.41-1.41M17.66 6.34l1.41-1.41"/></svg>'
        ),
        "Cloudy": (
            '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round">'
            '<path d="M17.5 19H9a7 7 0 1 1 6.71-9h1.79a4.5 4.5 0 1 1 0 9Z"/></svg>'
        ),
        "Rainy": (
            '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round">'
            '<path d="M4 14.899A7 7 0 1 1 15.71 8h1.79a4.5 4.5 0 0 1 2.5 8.242"/><path d="M8 19v2M12 17v4M16 19v2"/></svg>'
        ),
        "Hot": (
            '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round">'
            '<path d="M14 4v10.54a4 4 0 1 1-4 0V4a2 2 0 0 1 4 0Z"/></svg>'
        ),
    }
    return ikonlar.get(hava_anahtari, ikonlar["Cloudy"])


def _menu_ikonu(kategori_anahtari: str, aktif_tema: dict) -> str:
    """6 menü kategorisi için tema uyumlu çift tonlu minimal SVG illüstrasyonlar."""
    cizgi = aktif_tema["metin"]
    vurgu = aktif_tema["vurgu"]
    yumusak = aktif_tema["vurgu_yumusak"]
    risk = aktif_tema["risk"]
    risk_yumusak = aktif_tema["risk_yumusak"]
    ikonlar = {
        "Prepared Food": (
            f'<svg width="52" height="52" viewBox="0 0 56 56" fill="none" xmlns="http://www.w3.org/2000/svg">'
            f'<path class="yp-steam-1" d="M20 19C20 16.5 22 15.5 22 13" stroke="{vurgu}" stroke-width="1.8" stroke-linecap="round"/>'
            f'<path class="yp-steam-2" d="M28 17C28 14.5 30 13.5 30 11" stroke="{vurgu}" stroke-width="1.8" stroke-linecap="round"/>'
            f'<path class="yp-steam-3" d="M36 19C36 16.5 38 15.5 38 13" stroke="{vurgu}" stroke-width="1.8" stroke-linecap="round"/>'
            f'<path d="M10 26H46C46 35.94 37.94 43 28 43C18.06 43 10 35.94 10 26Z" fill="{yumusak}" stroke="{cizgi}" stroke-width="1.8" stroke-linejoin="round"/>'
            f'<path d="M8 26H48" stroke="{cizgi}" stroke-width="1.8" stroke-linecap="round"/>'
            f'<path d="M20 46H36" stroke="{cizgi}" stroke-width="1.8" stroke-linecap="round"/>'
            f'</svg>'
        ),
        "Bakery": (
            f'<svg width="52" height="52" viewBox="0 0 56 56" fill="none" xmlns="http://www.w3.org/2000/svg">'
            f'<path d="M10 34C10 23.5 18 17 28 17C38 17 46 23.5 46 34C46 37.3 43.3 40 40 40H16C12.7 40 10 37.3 10 34Z" fill="{yumusak}" stroke="{cizgi}" stroke-width="1.8" stroke-linejoin="round"/>'
            f'<path d="M20 22L24 29M28 20L32 28M36 22L39 28" stroke="{vurgu}" stroke-width="1.8" stroke-linecap="round"/>'
            f'<path d="M12 44H44" stroke="{cizgi}" stroke-width="1.8" stroke-linecap="round"/>'
            f'</svg>'
        ),
        "Meat": (
            f'<svg width="52" height="52" viewBox="0 0 56 56" fill="none" xmlns="http://www.w3.org/2000/svg">'
            f'<ellipse cx="28" cy="31" rx="19" ry="11" fill="{yumusak}" stroke="{cizgi}" stroke-width="1.8"/>'
            f'<path d="M19 29C22 25 32 24 37 28C39 30 37 35 30 35C23 35 17 32 19 29Z" fill="{risk_yumusak}" stroke="{risk}" stroke-width="1.6"/>'
            f'<path d="M24 28L27 32M30 27L33 31" stroke="{risk}" stroke-width="1.5" stroke-linecap="round"/>'
            f'<path d="M36 22C39 19 42 19 43 16" stroke="{vurgu}" stroke-width="1.8" stroke-linecap="round"/>'
            f'</svg>'
        ),
        "Dairy": (
            f'<svg width="52" height="52" viewBox="0 0 56 56" fill="none" xmlns="http://www.w3.org/2000/svg">'
            f'<path d="M18 14H28L26 21L31 28V43C31 44.6 29.6 46 28 46H18C16.4 46 15 44.6 15 43V28L20 21L18 14Z" fill="{yumusak}" stroke="{cizgi}" stroke-width="1.8" stroke-linejoin="round"/>'
            f'<path d="M15 32H31" stroke="{vurgu}" stroke-width="1.6"/>'
            f'<path d="M34 36H46C46 41.5 42.5 46 40 46C37.5 46 34 41.5 34 36Z" fill="{yumusak}" stroke="{cizgi}" stroke-width="1.8" stroke-linejoin="round"/>'
            f'</svg>'
        ),
        "Vegetables": (
            f'<svg width="52" height="52" viewBox="0 0 56 56" fill="none" xmlns="http://www.w3.org/2000/svg">'
            f'<path d="M28 44C28 31 35 20 45 16C45 27 39 36 28 37" fill="{yumusak}" stroke="{vurgu}" stroke-width="1.8" stroke-linejoin="round"/>'
            f'<path d="M28 44C28 33 21 24 12 21C12 31 18 39 28 39" fill="{yumusak}" stroke="{cizgi}" stroke-width="1.8" stroke-linejoin="round"/>'
            f'<path d="M28 46V27" stroke="{cizgi}" stroke-width="1.8" stroke-linecap="round"/>'
            f'<circle cx="23" cy="18" r="3" fill="{risk_yumusak}" stroke="{risk}" stroke-width="1.5"/>'
            f'</svg>'
        ),
        "Fruits": (
            f'<svg width="52" height="52" viewBox="0 0 56 56" fill="none" xmlns="http://www.w3.org/2000/svg">'
            f'<path d="M28 21C22 19 15 24 15 32C15 40 20 46 25 46C27 46 27.5 45 28 45C28.5 45 29 46 31 46C36 46 41 40 41 32C41 24 34 19 28 21Z" fill="{risk_yumusak}" stroke="{cizgi}" stroke-width="1.8" stroke-linejoin="round"/>'
            f'<path d="M28 21C28 16 31 12 35 11" stroke="{vurgu}" stroke-width="1.8" stroke-linecap="round"/>'
            f'<path d="M28 17C24 14 21 15 19 13C21 11 25 12 28 17Z" fill="{yumusak}" stroke="{vurgu}" stroke-width="1.5" stroke-linejoin="round"/>'
            f'</svg>'
        ),
    }
    return ikonlar.get(kategori_anahtari, ikonlar["Prepared Food"])


def _baslik_ikonu(ikon_adi: str) -> str:
    """Kart başlıkları için küçük SVG ikon döndürür."""
    ikonlar = {
        "ayarlar": '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round"><line x1="4" y1="21" x2="4" y2="14"/><line x1="4" y1="10" x2="4" y2="3"/><line x1="12" y1="21" x2="12" y2="12"/><line x1="12" y1="8" x2="12" y2="3"/><line x1="20" y1="21" x2="20" y2="16"/><line x1="20" y1="12" x2="20" y2="3"/><line x1="2" y1="14" x2="6" y2="14"/><line x1="10" y1="8" x2="14" y2="8"/><line x1="18" y1="16" x2="22" y2="16"/></svg>',
        "egilim": '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><polyline points="22 7 13.5 15.5 8.5 10.5 2 17"/><polyline points="16 7 22 7 22 13"/></svg>',
        "katmanlar": '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><polygon points="12 2 2 7 12 12 22 7 12 2"/><polyline points="2 17 12 22 22 17"/><polyline points="2 12 12 17 22 12"/></svg>',
        "grafik": '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><line x1="18" y1="20" x2="18" y2="10"/><line x1="12" y1="20" x2="12" y2="4"/><line x1="6" y1="20" x2="6" y2="14"/></svg>',
        "kivilcim": '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3v18M3 12h18M5.6 5.6l12.8 12.8M18.4 5.6L5.6 18.4"/></svg>',
        "yaprak": '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><path d="M11 20A7 7 0 0 1 9.8 6.1C15.5 5 17 4.48 19 2c1 2 2 4.18 2 8 0 5.5-4.78 10-10 10Z"/><path d="M2 21c0-3 1.85-5.36 5.08-6C9.5 14.52 12 13 13 12"/></svg>',
    }
    return ikonlar.get(ikon_adi, "")


def _kurtarma_ikonu(kademe_metni: str) -> str:
    """EPA kurtarma kademesine (1-4) göre SVG ikon döndürür."""
    if kademe_metni.startswith("1"):
        return (
            '<svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round">'
            '<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/></svg>'
        )
    if kademe_metni.startswith("2"):
        return (
            '<svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round">'
            '<path d="M3 12a9 9 0 1 0 9-9 9.75 9.75 0 0 0-6.74 2.74L3 8"/><path d="M3 3v5h5"/></svg>'
        )
    if kademe_metni.startswith("3"):
        return (
            '<svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round">'
            '<path d="M19 14c1.49-1.46 3-3.21 3-5.5A5.5 5.5 0 0 0 16.5 3c-1.76 0-3 .5-4.5 2-1.5-1.5-2.74-2-4.5-2A5.5 5.5 0 0 0 2 8.5c0 2.3 1.5 4.05 3 5.5l7 7Z"/></svg>'
        )
    return (
        '<svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M11 20A7 7 0 0 1 9.8 6.1C15.5 5 17 4.48 19 2c1 2 2 4.18 2 8 0 5.5-4.78 10-10 10Z"/><path d="M2 21c0-3 1.85-5.36 5.08-6C9.5 14.52 12 13 13 12"/></svg>'
    )


# ==============================================================================
# 5. PLOTLY GRAFİK BİLEŞENLERİ (ÇALIŞMA SIRASINA GÖRE)
# ==============================================================================
def xai_etki_grafigi_ciz(xai_sozlugu: dict, aktif_tema: dict):
    """Her faktörün israfa net kg etkisini yatay çubuk grafikle çizer."""
    xai_tablo = pd.DataFrame({
        "Faktör": list(xai_sozlugu.keys()),
        "Etki (kg)": list(xai_sozlugu.values()),
    }).sort_values("Etki (kg)")
    if xai_tablo.empty:
        bildirim_ciz("Girdiler nötr referans koşullarda (bulutlu, normal gün, üretim talebi aşmıyor).")
        return

    renkler = [aktif_tema["vurgu"] if v < 0 else aktif_tema["risk"] for v in xai_tablo["Etki (kg)"]]
    _cubuk_grafik_ciz(
        x=xai_tablo["Etki (kg)"], y=xai_tablo["Faktör"], renkler=renkler, aktif_tema=aktif_tema,
        metin=[f"{v:+.2f} kg" for v in xai_tablo["Etki (kg)"]],
        yukseklik=250, yon="h", x_baslik="İsrafa etki (kg)",
    )


def neden_olasilik_grafigi_ciz(siniflar, olasilik_dizisi, neden_tr: dict, aktif_tema: dict):
    """Sınıflandırma modelinin neden olasılıklarını yatay çubukla çizer."""
    olasilik_tablo = pd.DataFrame({
        "Sebep": [neden_tr.get(s, s) for s in siniflar],
        "Olasılık (%)": olasilik_dizisi * 100,
    }).sort_values("Olasılık (%)", ascending=True)
    en_yuksek = olasilik_tablo["Olasılık (%)"].max()
    renkler = [aktif_tema["vurgu"] if v >= en_yuksek - 1e-6 else aktif_tema["soluk"] for v in olasilik_tablo["Olasılık (%)"]]
    _cubuk_grafik_ciz(
        x=olasilik_tablo["Olasılık (%)"], y=olasilik_tablo["Sebep"], renkler=renkler, aktif_tema=aktif_tema,
        metin=[f"%{v:.1f}" for v in olasilik_tablo["Olasılık (%)"]],
        yukseklik=250, yon="h", x_baslik="Olasılık (%)", x_aralik=[0, 114],
    )


def maliyet_egrisi_ciz(maliyet_tablosu: pd.DataFrame, en_iyi_miktar: float, ort_talep: float, aktif_tema: dict):
    """Üretim miktarına göre beklenen maliyet eğrilerini ve optimum çizgisini çizer."""
    sekil = px.line(
        maliyet_tablosu,
        x="Üretim miktarı (kg)",
        y=["Toplam beklenen maliyet", "Fazla üretim kaybı", "Eksik üretim kaybı"],
        color_discrete_map={
            "Toplam beklenen maliyet": aktif_tema["metin"],
            "Fazla üretim kaybı": aktif_tema["soluk"],
            "Eksik üretim kaybı": aktif_tema["risk"],
        },
    )
    sekil.update_traces(line=dict(width=2.5))
    sekil.add_vline(
        x=en_iyi_miktar, line_dash="dash", line_color=aktif_tema["vurgu"],
        annotation_text=f"Optimum {en_iyi_miktar:.1f} kg",
        annotation_font_color=aktif_tema["vurgu"],
    )
    sekil.add_vline(
        x=ort_talep, line_dash="dot", line_color=aktif_tema["soluk"],
        annotation_text=f"Beklenen talep {ort_talep:.0f} kg",
        annotation_position="bottom right",
        annotation_font_color=aktif_tema["soluk"],
    )
    sekil.update_layout(**grafik_duzeni_al(aktif_tema, yukseklik=340, yon="v"))
    sekil.update_layout(margin=dict(l=8, r=16, t=36, b=8), yaxis_title="Beklenen maliyet (₺)")
    st.plotly_chart(sekil, width="stretch", config=GRAFIK_AYARI)


def coklu_model_grafigi_ciz(coklu_sozluk: dict, aktif_tema: dict):
    """Aynı girdi için 4 farklı algoritmanın tahminini yatay çubukla kıyaslar."""
    model_tablo = pd.DataFrame({
        "Model": list(coklu_sozluk.keys()),
        "Tahmini israf (kg)": [round(v, 2) for v in coklu_sozluk.values()],
    }).sort_values("Tahmini israf (kg)", ascending=True)
    renkler = [aktif_tema["vurgu"] if "üretim" in m.lower() else aktif_tema["soluk"] for m in model_tablo["Model"]]
    _cubuk_grafik_ciz(
        x=model_tablo["Tahmini israf (kg)"], y=model_tablo["Model"], renkler=renkler, aktif_tema=aktif_tema,
        metin=[f"{v:.2f} kg" for v in model_tablo["Tahmini israf (kg)"]],
        yukseklik=220, yon="h", x_baslik="Tahmini israf (kg)",
    )


def israf_dagilim_grafigi_ciz(veri_seti: pd.DataFrame, aktif_tema: dict):
    """Geçmiş verideki israf miktarlarının histogram dağılımını çizer."""
    sekil = px.histogram(
        veri_seti, x="Waste_Quantity", nbins=30,
        title="İsraf miktarı dağılımı (kg)",
        color_discrete_sequence=[aktif_tema["vurgu"]],
    )
    sekil.update_layout(**grafik_duzeni_al(aktif_tema, yukseklik=280, yon="v"))
    sekil.update_layout(xaxis_title="İsraf (kg)", yaxis_title="Gün sayısı")
    st.plotly_chart(sekil, width="stretch", config=GRAFIK_AYARI)


def israf_nedenleri_grafigi_ciz(veri_seti: pd.DataFrame, neden_tr: dict, aktif_tema: dict):
    """Geçmiş verideki israf nedenlerinin kayıt sayısını çizer."""
    sayim = veri_seti["Waste_Reason"].value_counts().reset_index()
    sayim.columns = ["İsraf nedeni", "Kayıt"]
    sayim["İsraf nedeni"] = sayim["İsraf nedeni"].map(lambda x: neden_tr.get(x, x))
    sayim = sayim.sort_values("Kayıt")
    en_yuksek = sayim["Kayıt"].max()
    renkler = [aktif_tema["vurgu"] if v == en_yuksek else aktif_tema["soluk"] for v in sayim["Kayıt"]]
    _cubuk_grafik_ciz(
        x=sayim["Kayıt"], y=sayim["İsraf nedeni"], renkler=renkler, aktif_tema=aktif_tema,
        yukseklik=280, yon="h", baslik="İsraf nedenleri", x_baslik="Kayıt",
    )


def oznitelik_onem_grafigi_ciz(onem_sozlugu: dict, aktif_tema: dict):
    """Değişken gruplarının permütasyon önem yüzdelerini çizer."""
    onem_tablo = pd.DataFrame({
        "Faktör": list(onem_sozlugu.keys()),
        "Önem (%)": [round(v, 1) for v in onem_sozlugu.values()],
    }).sort_values("Önem (%)")
    ilk_iki = set(onem_tablo.tail(2)["Faktör"])
    renkler = [aktif_tema["vurgu"] if f in ilk_iki else aktif_tema["soluk"] for f in onem_tablo["Faktör"]]
    _cubuk_grafik_ciz(
        x=onem_tablo["Önem (%)"], y=onem_tablo["Faktör"], renkler=renkler, aktif_tema=aktif_tema,
        metin=[f"%{v:.1f}" for v in onem_tablo["Önem (%)"]],
        yukseklik=300, yon="h", baslik="Test döneminde değişkenlerin katkısı (%)", x_baslik="Önem (%)",
    )


def model_karsilastirma_grafigi_ciz(tablo: pd.DataFrame, aktif_tema: dict):
    """Modellerin MAE ve R² skorlarını yan yana iki grafikte kıyaslar."""
    sol, sag = st.columns(2, gap="large")
    with sol:
        en_iyi_mae = tablo["MAE (kg)"].min()
        mae_renkleri = [aktif_tema["vurgu"] if v <= en_iyi_mae + 1e-6 else aktif_tema["soluk"] for v in tablo["MAE (kg)"]]
        _cubuk_grafik_ciz(
            x=tablo["Model"], y=tablo["MAE (kg)"], renkler=mae_renkleri, aktif_tema=aktif_tema,
            metin=tablo["MAE (kg)"], yukseklik=280, yon="v",
            baslik="Ortalama hata — MAE (düşük iyi)", y_baslik="MAE (kg)",
        )
    with sag:
        pozitif = tablo[tablo["R² Skoru"] > 0]
        en_iyi_r2 = pozitif["R² Skoru"].max() if not pozitif.empty else 0
        r2_renkleri = [aktif_tema["vurgu"] if v >= en_iyi_r2 - 1e-6 else aktif_tema["soluk"] for v in pozitif["R² Skoru"]]
        _cubuk_grafik_ciz(
            x=pozitif["Model"], y=pozitif["R² Skoru"], renkler=r2_renkleri, aktif_tema=aktif_tema,
            metin=pozitif["R² Skoru"], yukseklik=280, yon="v",
            baslik="Açıklanan varyans — R² (yüksek iyi)", y_baslik="R² Skoru",
        )


def _cubuk_grafik_ciz(
    x,
    y,
    renkler: list[str],
    aktif_tema: dict,
    metin=None,
    yukseklik: int = 260,
    yon: str = "h",
    baslik: str | None = None,
    x_baslik: str = "",
    y_baslik: str = "",
    x_aralik: list[float] | None = None,
):
    """Ortak tema ve yuvarlatılmış çubuklarla Plotly bar grafiği çizer."""
    cubuk_ayarlari = dict(x=x, y=y, marker=dict(color=renkler, cornerradius=6))
    if yon == "h":
        cubuk_ayarlari["orientation"] = "h"
    if metin is not None:
        cubuk_ayarlari.update(text=metin, textposition="outside", cliponaxis=False)

    sekil = go.Figure(go.Bar(**cubuk_ayarlari))
    sekil.update_layout(**grafik_duzeni_al(aktif_tema, yukseklik=yukseklik, yon=yon))
    ek_duzen = dict(xaxis_title=x_baslik, yaxis_title=y_baslik)
    if baslik:
        ek_duzen["title"] = baslik
    if x_aralik is not None:
        ek_duzen["xaxis_range"] = x_aralik
    sekil.update_layout(**ek_duzen)
    st.plotly_chart(sekil, width="stretch", config=GRAFIK_AYARI)


def grafik_duzeni_al(aktif_tema: dict, yukseklik: int = 300, yon: str = "h") -> dict:
    """Tüm grafikler için tek ortak, sade Plotly düzeni."""
    x_izgara = yon == "h"
    y_izgara = yon != "h"
    return dict(
        margin=dict(l=8, r=48 if yon == "h" else 20, t=28, b=8),
        height=yukseklik,
        font=dict(family=YAZI_TIPI, size=14, color=aktif_tema["metin"]),
        title=dict(font=dict(family=YAZI_TIPI, size=15, color=aktif_tema["metin"]), x=0.0, xanchor="left"),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        xaxis=dict(
            showgrid=x_izgara,
            gridcolor=aktif_tema["izgara"],
            zeroline=False,
            showline=False,
            tickfont=dict(size=13, color=aktif_tema["soluk"]),
            title_font=dict(size=13, color=aktif_tema["soluk"]),
        ),
        yaxis=dict(
            showgrid=y_izgara,
            gridcolor=aktif_tema["izgara"],
            zeroline=False,
            showline=False,
            tickfont=dict(size=13, color=aktif_tema["metin"]),
            title_font=dict(size=13, color=aktif_tema["soluk"]),
        ),
        hoverlabel=dict(
            bgcolor=aktif_tema["uzerinde_arka_plan"],
            bordercolor=aktif_tema["uzerinde_arka_plan"],
            font=dict(family=YAZI_TIPI, size=13, color=aktif_tema["uzerinde_metin"]),
        ),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="left",
            x=0,
            font=dict(size=13, color=aktif_tema["soluk"]),
            title_text="",
        ),
    )
