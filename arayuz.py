import os
import sys
import datetime
import warnings

warnings.filterwarnings("ignore")

if __name__ == "__main__" and not os.environ.get("STREAMLIT_RUNNING"):
    try:
        from streamlit.web import cli as stcli
        os.environ["STREAMLIT_RUNNING"] = "1"
        sys.argv = ["streamlit", "run", os.path.abspath(__file__)]
        sys.exit(stcli.main())
    except Exception:
        pass

import joblib
import numpy as np
import pandas as pd
import streamlit as st

import ui_theme as ui

# ==============================================================================
# 1. YOLLAR VE SABİTLER
# ==============================================================================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
MODEL_DIR = os.path.join(BASE_DIR, "models")
COMP_DIR = os.path.join(MODEL_DIR, "comparison")

BUSINESS_TYPE = "Cafeteria"
BUSINESS_CATS = ["Cafeteria", "Cloud Kitchen", "Restaurant", "Supermarket"]
FOOD_CATS = ["Bakery", "Dairy", "Fruits", "Meat", "Prepared Food", "Vegetables"]
CAMPUS_EVENT_CATS = ["No", "Yes"]
WEATHER_CATS = ["Cloudy", "Hot", "Rainy", "Sunny"]

FEATURE_COLS = [
    "Business_Type", "Food_Category", "Campus_Event", "Weather",
    "Purchase_Quantity", "Daily_Demand", "Planned_Surplus", "Order_Cover",
    "DayOfWeek", "Month", "IsWeekend", "Is_Friday",
]
CAT_COLS = ["Business_Type", "Food_Category", "Campus_Event", "Weather"]

CATEGORY_TR = {
    "Prepared Food": "Sıcak Yemek / Günün Menüsü",
    "Bakery": "Ekmek & Fırın Ürünleri",
    "Meat": "Et, Tavuk & Balık Menüsü",
    "Dairy": "Süt & Yoğurt / Ayran",
    "Vegetables": "Sebze Yemeği & Salata Barı",
    "Fruits": "Meyve & Tatlı",
}
TR_TO_CAT = {v: k for k, v in CATEGORY_TR.items()}

WEATHER_TR = {
    "Sunny": "Güneşli", "Cloudy": "Bulutlu", "Rainy": "Yağmurlu", "Hot": "Çok Sıcak",
}
TR_TO_WEATHER = {v: k for k, v in WEATHER_TR.items()}

REASON_TR = {
    "No Waste": "İsraf Yok",
    "Overproduction": "Fazla Üretim",
    "Low Demand": "Düşük Talep",
    "Expired": "Bayatlama / SKT",
    "Storage Issue": "Depolama Sorunu",
}

FEATURE_GROUPS = {
    "Planlanan fazlalık": ["Planned_Surplus"],
    "Pişirilen miktar": ["Purchase_Quantity"],
    "Öğrenci talebi": ["Daily_Demand"],
    "Sipariş karşılama oranı": ["Order_Cover"],
    "Cuma & takvim": ["Is_Friday", "DayOfWeek", "IsWeekend", "Month"],
    "Kampüs etkinliği": ["Campus_Event"],
    "Hava durumu": ["Weather"],
    "Menü kategorisi": ["Food_Category", "Business_Type"],
}

MODEL_FILES = [
    "food_demand_model.pkl", "food_waste_regressor_model.pkl",
    "food_waste_classifier_model.pkl", "quantile_models.pkl",
    "rf_model.pkl", "xgb_model.pkl", "catboost_model.pkl",
]

RESCUE_CATALOG = [
    {
        "tier": "1. İnsan Tüketimi",
        "action": "Kampüs İçi Askıda Yemek & Gece Yurt Dağıtımı",
        "categories": ["Prepared Food", "Bakery"],
        "reasons": ["Overproduction", "Low Demand"],
        "min_qty": 5,
        "detail": "Kalan temiz sıcak yemekler hijyenik porsiyonlanıp sınav dönemindeki kütüphane öğrencilerine ve yurtlara ulaştırılır.",
        "benefit": "Öğrenci refahı ve doğrudan sıfır gıda kaybı.",
    },
    {
        "tier": "1. İnsan Tüketimi",
        "action": "Belediye Aşevi & Yerel Gıda Bankası Transferi",
        "categories": ["Bakery", "Fruits", "Vegetables", "Dairy", "Prepared Food"],
        "reasons": ["Overproduction", "Low Demand"],
        "min_qty": 15,
        "detail": "Sözleşmeli sivil toplum kuruluşları ile anlık bildirimle ihtiyaç sahiplerine soğuk zincirli transfer sağlanır.",
        "benefit": "Toplumsal dayanışma ve israfı önleme.",
    },
    {
        "tier": "2. İleri Dönüşüm",
        "action": "Ertesi Gün 'Şefin Spesiyali' Menüsü",
        "categories": ["Meat", "Vegetables", "Fruits", "Dairy"],
        "reasons": ["Overproduction", "Low Demand"],
        "min_qty": 8,
        "detail": "Mutfak şefi, artan taze sebze ve et bileşenleriyle ertesi günün çorba veya fırın güveç menüsünü zenginleştirir.",
        "benefit": "Yeni hammadde alım maliyetini %30 azaltır.",
    },
    {
        "tier": "2. İleri Dönüşüm",
        "action": "Kruton Ekmek & Meyve Kompostosu",
        "categories": ["Fruits", "Bakery"],
        "reasons": ["Overproduction", "Expired", "Low Demand"],
        "min_qty": 4,
        "detail": "Kalan ekmekler fırınlanıp çorbalık kruton yapılır; meyveler tatlı veya kompostoya dönüştürülür.",
        "benefit": "Raf ömrünü güvenle uzatma.",
    },
    {
        "tier": "3. Hayvan Besleme",
        "action": "Kampüs Sokak Hayvanları & Barınak Paylaşımı",
        "categories": ["Meat", "Prepared Food", "Dairy"],
        "reasons": ["Overproduction", "Low Demand", "Expired", "Storage Issue"],
        "min_qty": 5,
        "detail": "Uygun et ve süt ürünleri kampüs hayvan besleme odaklarına ve yerel barınaklara teslim edilir.",
        "benefit": "Hayvan dostlarımıza düzenli taze besin kaynağı.",
    },
    {
        "tier": "4. Kompost & Sıfır Atık",
        "action": "Üniversite Kompost Ünitesi & Organik Gübre",
        "categories": ["Vegetables", "Fruits", "Bakery", "Dairy", "Meat", "Prepared Food"],
        "reasons": ["Expired", "Storage Issue", "Overproduction", "Low Demand"],
        "min_qty": 2,
        "detail": "Tüketime uygun olmayan organik atıklar kompost makinesine aktarılarak kampüs bahçelerinde organik gübreye dönüştürülür.",
        "benefit": "Döngüsel ekonomi ve sıfır çöp sahası atığı.",
    },
]


# ==============================================================================
# 2. MODEL VE VERİ YÜKLEME
# ==============================================================================
def get_models_mtime():
    return tuple(
        os.path.getmtime(os.path.join(MODEL_DIR, f))
        for f in MODEL_FILES if os.path.exists(os.path.join(MODEL_DIR, f))
    )


@st.cache_resource
def load_models(_mtime_hash):
    models = {"loaded": False, "extra": {}}
    try:
        paths = {
            "demand": os.path.join(MODEL_DIR, "food_demand_model.pkl"),
            "regressor": os.path.join(MODEL_DIR, "food_waste_regressor_model.pkl"),
            "classifier": os.path.join(MODEL_DIR, "food_waste_classifier_model.pkl"),
            "quantiles": os.path.join(MODEL_DIR, "quantile_models.pkl"),
        }
        if all(os.path.exists(p) for p in paths.values()):
            for k, p in paths.items():
                models[k] = joblib.load(p)
            models["loaded"] = True
        else:
            models["error"] = "Üretim modeli dosyaları (.pkl) bulunamadı."
    except Exception as e:
        models["error"] = str(e)

    for key, fname in [
        ("RandomForest", "rf_model.pkl"),
        ("XGBoost", "xgb_model.pkl"),
        ("CatBoost", "catboost_model.pkl"),
    ]:
        p = os.path.join(COMP_DIR, fname)
        if os.path.exists(p):
            try:
                models["extra"][key] = joblib.load(p)
            except Exception:
                pass
    return models


@st.cache_data
def load_dataset():
    for fname in ("yemekhane_oznitelikler.csv", "yemekhane_veriseti.csv"):
        p = os.path.join(DATA_DIR, fname)
        if os.path.exists(p):
            try:
                return pd.read_csv(p, parse_dates=["Date"])
            except Exception:
                return None
    return None


@st.cache_data
def load_csv(path):
    return pd.read_csv(path) if os.path.exists(path) else None


# ==============================================================================
# 3. TAHMİN, XAI VE ANALİZ HESAPLARI
# ==============================================================================
def to_model_df(raw_df):
    out = raw_df.copy()
    for col, cats in [
        ("Business_Type", BUSINESS_CATS),
        ("Food_Category", FOOD_CATS),
        ("Campus_Event", CAMPUS_EVENT_CATS),
        ("Weather", WEATHER_CATS),
    ]:
        out[col] = pd.Categorical(out[col], categories=cats)
    return out


def predict_extra(models, name, raw_df):
    """RF / XGBoost / CatBoost için tek satırlık israf tahmini (kg)."""
    m = models["extra"][name]
    x = raw_df[FEATURE_COLS].copy()
    if name == "CatBoost":
        for c in CAT_COLS:
            x[c] = x[c].astype(str)
        return max(0.0, float(m["reg"].predict(x)[0]))
    x[CAT_COLS] = m["encoder"].transform(x[CAT_COLS])
    return max(0.0, float(m["reg"].predict(x.astype(float))[0]))


def run_waste_analysis(models, raw_df, expected_demand, planned_surplus, is_friday, event_val, sel_weather):
    """İsraf, kantil (P50/P90), sınıflandırma, çoklu model ve yerel XAI hesabı."""
    input_df = to_model_df(raw_df)
    pred_waste = max(0.0, float(models["regressor"].predict(input_df)[0]))
    p50_waste = max(0.0, float(models["quantiles"][0.5].predict(input_df)[0]))
    p90_waste = max(0.0, float(models["quantiles"][0.9].predict(input_df)[0]))
    proba = models["classifier"].predict_proba(input_df)[0]
    classes = models["classifier"].classes_
    pred_reason = classes[np.argmax(proba)]

    multi = {"HistGradientBoosting (üretim)": pred_waste}
    for name in ["RandomForest", "XGBoost", "CatBoost"]:
        if name in models["extra"]:
            try:
                multi[name] = predict_extra(models, name, raw_df)
            except Exception:
                pass

    def _pred(**chg):
        d = raw_df.copy()
        for k, v in chg.items():
            d[k] = v
        return float(models["regressor"].predict(to_model_df(d))[0])

    cf = {
        "Planlanan üretimin talebi aşan kısmı": dict(
            Purchase_Quantity=float(expected_demand), Planned_Surplus=0.0, Order_Cover=1.0
        ),
        "Cuma günü": dict(Is_Friday=0),
        "Kampüs etkinliği": dict(Campus_Event="No"),
        "Hava durumu": dict(Weather="Cloudy"),
    }
    if planned_surplus <= 0:
        cf.pop("Planlanan üretimin talebi aşan kısmı")
    if not is_friday:
        cf.pop("Cuma günü")
    if event_val == "No":
        cf.pop("Kampüs etkinliği")
    if sel_weather == "Cloudy":
        cf.pop("Hava durumu")

    xai = {name: pred_waste - _pred(**chg) for name, chg in cf.items()}
    return {
        "waste": pred_waste, "p50": p50_waste, "p90": p90_waste,
        "reason": pred_reason, "proba": dict(zip(classes, proba)),
        "classes": classes, "proba_arr": proba, "xai": xai, "multi": multi,
    }


def simulate_newsvendor(mean_dem: float, c_over: float, c_under: float):
    """1.000 senaryolu Monte Carlo Newsvendor maliyet simülasyonu."""
    std_dem = mean_dem * 0.12
    quantities = np.linspace(mean_dem * 0.7, mean_dem * 1.4, 40)
    rng = np.random.default_rng(42)
    sample_demands = np.clip(rng.normal(mean_dem, std_dem, 1000), 0, None)

    expected_costs, over_costs, under_costs = [], [], []
    for q in quantities:
        o_loss = np.maximum(0, q - sample_demands) * c_over
        u_loss = np.maximum(0, sample_demands - q) * c_under
        expected_costs.append((o_loss + u_loss).mean())
        over_costs.append(o_loss.mean())
        under_costs.append(u_loss.mean())

    opt_q = float(quantities[int(np.argmin(expected_costs))])
    cost_df = pd.DataFrame({
        "Üretim miktarı (kg)": quantities,
        "Toplam beklenen maliyet": expected_costs,
        "Fazla üretim kaybı": over_costs,
        "Eksik üretim kaybı": under_costs,
    })
    return cost_df, opt_q


@st.cache_data
def compute_global_importance(_mtime_hash):
    """Üretim modelinin test dönemi (Ekim-Aralık) üzerinde gerçek permütasyon önemi."""
    from sklearn.inspection import permutation_importance
    df = load_dataset()
    m = load_models(_mtime_hash)
    if df is None or not m["loaded"]:
        return None
    test = df[df["Date"].dt.month >= 10]
    X = to_model_df(test[FEATURE_COLS])
    y = test["Waste_Quantity"].values
    r = permutation_importance(
        m["regressor"], X, y, n_repeats=8, random_state=42,
        scoring="neg_mean_absolute_error",
    )
    imp = dict(zip(FEATURE_COLS, r.importances_mean))
    grouped = {g: max(0.0, sum(imp[c] for c in cols)) for g, cols in FEATURE_GROUPS.items()}
    total = sum(grouped.values()) or 1.0
    return {g: v / total * 100 for g, v in grouped.items()}


# ==============================================================================
# 4. UYGULAMA AKIŞI
# ==============================================================================
theme = ui.setup_page_and_theme()
models = load_models(get_models_mtime())
dataset_df = load_dataset()

tab_today, tab_cost, tab_model = st.tabs(["Bugün", "Maliyet", "Model"])

# --- SEKME 1: BUGÜN ---
with tab_today:
    if not models["loaded"]:
        ui.render_notice(
            f"<strong>Üretim modelleri yüklenemedi.</strong> {models.get('error', '')}<br>"
            "Modelleri oluşturmak için terminalde <code>python scripts/model_egit_uretim.py</code> "
            "komutunu çalıştırıp sayfayı yenileyin.",
            tone="risk",
        )

    col_left, col_right = st.columns([1.1, 1.35], gap="large")

    with col_left:
        with st.container(border=True):
            ui.render_kicker("Günün koşulları")

            r1_c1, r1_c2 = st.columns([1.45, 0.95])
            sel_cat_tr = r1_c1.selectbox("Menü kategorisi", list(CATEGORY_TR.values()), index=0)
            sel_cat = TR_TO_CAT[sel_cat_tr]
            sel_date = r1_c2.date_input("Planlama tarihi", datetime.date.today())

            r2_c1, r2_c2 = st.columns([1.45, 0.95])
            sel_event = r2_c1.selectbox("Kampüs durumu", ["Normal gün", "Etkinlik / sınav haftası / şenlik"], index=0)
            event_val = "Yes" if sel_event.startswith("Etkinlik") else "No"
            sel_weather_tr = r2_c2.selectbox("Hava durumu", list(WEATHER_TR.values()), index=0)
            sel_weather = TR_TO_WEATHER[sel_weather_tr]

            day_of_week = sel_date.weekday()
            month = sel_date.month
            is_weekend = 1 if day_of_week >= 5 else 0
            is_friday = 1 if day_of_week == 4 else 0

            dem_df = to_model_df(pd.DataFrame([{
                "Business_Type": BUSINESS_TYPE, "Food_Category": sel_cat,
                "Campus_Event": event_val, "Weather": sel_weather,
                "DayOfWeek": int(day_of_week), "Month": int(month),
                "IsWeekend": int(is_weekend), "Is_Friday": int(is_friday),
            }]))
            auto_dem = max(10.0, float(models["demand"].predict(dem_df)[0])) if models.get("demand") is not None else 62.0
            rec_purchase = auto_dem * 1.09

            cond_key = (str(sel_date), sel_cat, sel_weather, event_val)
            if st.session_state.get("last_cond_key") != cond_key or st.session_state.pop("reset_to_rec", False):
                st.session_state["input_demand"] = float(round(auto_dem, 1))
                st.session_state["input_purchase"] = float(round(rec_purchase, 1))
                st.session_state["last_cond_key"] = cond_key

            r3_c1, r3_c2 = st.columns(2)
            expected_demand = r3_c1.number_input(
                "Beklenen talep (kg)", min_value=1.0, step=1.0, key="input_demand",
                help="Tahmin otomatik doldurulur; dilerseniz elle değiştirebilirsiniz.",
            )
            purchase_qty = r3_c2.number_input(
                "Planlanan üretim (kg)", min_value=1.0, step=1.0, key="input_purchase",
                help="Önerilen miktar otomatik doldurulur; mutfak planınıza göre güncelleyebilirsiniz.",
            )

            cal_note = (
                "Cuma · öğleden sonra erken ayrılış eğilimi" if is_friday
                else "Hafta sonu · düşük kampüs yoğunluğu" if is_weekend
                else "Hafta içi · standart gün"
            )
            ui.render_calendar_meta(cal_note, sel_date.strftime("%d.%m.%Y"), sel_weather)

    planned_surplus = purchase_qty - expected_demand
    order_cover = purchase_qty / max(expected_demand, 0.001)
    current_sig = (
        str(sel_date), sel_cat, sel_weather, event_val,
        round(float(expected_demand), 2), round(float(purchase_qty), 2),
    )

    last_pred = st.session_state.get("last_prediction")
    is_fresh = last_pred is not None and last_pred.get("sig") == current_sig
    is_stale = last_pred is not None and last_pred.get("sig") != current_sig

    with col_right:
        with st.container(border=True):
            is_manual = (
                abs(purchase_qty - round(rec_purchase, 1)) > 0.05
                or abs(expected_demand - round(auto_dem, 1)) > 0.05
            )
            ui.render_hero_summary(
                purchase_qty, expected_demand, planned_surplus, order_cover,
                is_manual, last_pred["waste"] if is_fresh else None, theme, sel_cat,
            )
            ui.spacer(14)
            if is_manual:
                act_c1, act_c2 = st.columns([2.4, 1])
                btn_predict = act_c1.button(
                    "İsraf ve riski hesapla", type="primary",
                    use_container_width=True, disabled=not models["loaded"],
                )
                if act_c2.button("Öneriye dön", use_container_width=True):
                    st.session_state["reset_to_rec"] = True
                    st.rerun()
            else:
                btn_predict = st.button(
                    "İsraf ve riski hesapla", type="primary",
                    use_container_width=True, disabled=not models["loaded"],
                )

    if btn_predict and models["loaded"]:
        raw_df = pd.DataFrame([{
            "Business_Type": BUSINESS_TYPE, "Food_Category": sel_cat,
            "Campus_Event": event_val, "Weather": sel_weather,
            "Purchase_Quantity": float(purchase_qty), "Daily_Demand": float(expected_demand),
            "Planned_Surplus": float(planned_surplus), "Order_Cover": float(order_cover),
            "DayOfWeek": int(day_of_week), "Month": int(month),
            "IsWeekend": int(is_weekend), "Is_Friday": int(is_friday),
        }])
        try:
            result = run_waste_analysis(
                models, raw_df, expected_demand, planned_surplus, is_friday, event_val, sel_weather
            )
            result.update({
                "sig": current_sig, "demand": expected_demand, "purchase": purchase_qty,
                "cat": sel_cat, "auto_demand": auto_dem,
            })
            st.session_state["last_prediction"] = result
            st.rerun()
        except Exception as ex:
            st.error(f"Tahmin sırasında hata oluştu: {ex}")

    if is_stale:
        ui.render_notice(
            "<strong>Girdiler değişti, yeniden hesapla.</strong> "
            "Güncel tarih, menü veya miktar için yukarıdaki <em>İsraf ve riski hesapla</em> düğmesine basın.",
            tone="risk",
        )

    if is_fresh:
        res = st.session_state["last_prediction"]
        st.markdown("---")

        c1, c2, c3, c4 = st.columns(4, gap="medium")
        ratio = (res["waste"] / res["purchase"] * 100) if res["purchase"] > 0 else 0.0
        risk_bar_tone = "accent" if ratio <= 5.0 else "risk"
        ui.render_stat_card(
            c1, "Tahmini israf", f"{res['waste']:.1f} kg", f"Üretimin %{ratio:.1f}'i",
            tone="risk" if ratio > 5.0 else "accent", delay=0,
            bar_pct=min(100.0, ratio * 5.0), bar_tone=risk_bar_tone,
        )
        ui.render_stat_card(c2, "Medyan sınır (P50)", f"{res['p50']:.1f} kg", "%50 olasılıkla aşılmaz", delay=1)
        ui.render_stat_card(c3, "Üst tavan (P90)", f"{res['p90']:.1f} kg", "En olumsuz gün tavanı", delay=2)
        prob_pct = res["proba"].get(res["reason"], 0) * 100
        ui.render_stat_card(
            c4, "Ana neden", REASON_TR.get(res["reason"], res["reason"]),
            f"Olasılık %{prob_pct:.1f}", tone="accent" if res["reason"] == "No Waste" else "", delay=3,
        )

        ui.spacer(20)
        g_left, g_right = st.columns([1.35, 1.0], gap="large")
        with g_left:
            with st.container(border=True):
                ui.render_card_header("Tahmini neler etkiledi?", "Her etkenin israfa kg cinsinden net katkısı", icon="spark")
                ui.plot_xai_impact(res["xai"], theme)
        with g_right:
            with st.container(border=True):
                ui.render_card_header("Neden olasılıkları", "Sınıflandırma modelinin sınıf dağılımı", icon="chart")
                ui.plot_reason_proba(res["classes"], res["proba_arr"], REASON_TR, theme)

        ui.render_notice(
            f"<strong>Özet:</strong> {res['demand']:.1f} kg beklenen talep ve {res['purchase']:.1f} kg üretim planıyla "
            f"yaklaşık <strong>{res['waste']:.1f} kg</strong> israf öngörülüyor. "
            f"Değerlendirme planı için ön taahhüt <strong>{res['p50']:.1f} kg</strong>, "
            f"üst rezerv tavanı <strong>{res['p90']:.1f} kg</strong> olarak ayrılabilir.",
            tone="accent",
        )

        with st.expander("Nasıl hesaplandı?"):
            st.markdown(
                "- **Önerilen üretim:** Eksik yemek çıkarma maliyeti (75 ₺/kg), fazla üretim maliyetinden (35 ₺/kg) "
                "daha yüksek olduğu için %68,2 kritik hizmet hedefiyle beklenen talebin üzerine %9 emniyet payı eklenir.\n"
                "- **Tahmini neler etkiledi?:** Her girdi tek tek nötr referans değerine (bulutlu hava, normal gün, "
                "üretim = talep) çekilir ve model çıktısındaki kg değişimi ölçülür. "
                "Kırmızı çubuklar israfı artıran, yeşil çubuklar azaltan etkileri gösterir.\n"
                "- **P50 ve P90:** Kantil regresyon modelleriyle medyan ve en olumsuz gün üst sınırı ayrı ayrı hesaplanır."
            )

        ui.spacer(8)
        cat_label = CATEGORY_TR.get(res["cat"], res["cat"])
        with st.container(border=True):
            ui.render_card_header(
                f"Artan yemek için öneriler · {cat_label}",
                "EPA gıda kurtarma hiyerarşisine göre seçili menü için uygulanabilir adımlar",
                icon="leaf",
            )
            ideas = [i for i in RESCUE_CATALOG if res["cat"] in i["categories"]]
            ui.render_rescue_list(ideas, res["waste"])

# --- SEKME 2: MALİYET ---
with tab_cost:
    with st.container(border=True):
        ui.render_card_header("Birim maliyet parametreleri", "Fazla üretim ve eksik üretim maliyetine göre optimum miktar", icon="sliders")
        in1, in2, in3 = st.columns(3, gap="large")
        c_over = in1.number_input("Fazla üretim maliyeti (₺/kg)", min_value=1.0, value=35.0, step=1.0)
        c_under = in2.number_input("Eksik üretim maliyeti (₺/kg)", min_value=1.0, value=75.0, step=1.0)
        critical_ratio = c_under / (c_under + c_over)
        with in3:
            ui.render_critical_ratio(critical_ratio)

    mean_dem = float(expected_demand)
    cost_df, opt_q = simulate_newsvendor(mean_dem, c_over, c_under)

    ui.spacer(16)
    with st.container(border=True):
        ui.render_card_header(
            f"Beklenen günlük maliyet eğrisi · optimum {opt_q:.1f} kg",
            f"{mean_dem:.1f} kg beklenen talep çevresinde 1.000 senaryolu simülasyon",
            icon="trend",
        )
        ui.plot_cost_curve(cost_df, opt_q, mean_dem, theme)

    if c_under > c_over:
        cost_summary = (
            f"Eksik üretim ({c_under:.0f} ₺/kg) fazla üretimden ({c_over:.0f} ₺/kg) daha maliyetli olduğu için "
            f"{mean_dem:.1f} kg beklenen talep yerine emniyet payıyla <strong>{opt_q:.1f} kg</strong> üretmek en düşük maliyeti verir."
        )
    elif c_over > c_under:
        cost_summary = (
            f"Fazla üretim ({c_over:.0f} ₺/kg) eksik üretimden ({c_under:.0f} ₺/kg) daha maliyetli olduğu için "
            f"temkinli davranıp <strong>{opt_q:.1f} kg</strong> üretmek en düşük maliyeti verir."
        )
    else:
        cost_summary = (
            f"İki birim maliyet eşit ({c_over:.0f} ₺/kg); ortalama talep düzeyinde <strong>{opt_q:.1f} kg</strong> üretim dengeyi sağlar."
        )
    ui.render_notice(cost_summary, tone="accent")

    with st.expander("Nasıl hesaplandı?"):
        st.markdown(
            "- **Fazla üretim maliyeti:** Pişip artan 1 kg yemeğin hammadde ve bertaraf bedelidir.\n"
            "- **Eksik üretim maliyeti:** Yemek erken bittiğinde oluşan öğrenci memnuniyetsizliği ve acil ikame maliyetidir.\n"
            "- **Simülasyon:** Beklenen talep çevresinde %12 standart sapma ile 1.000 rastgele talep senaryosu üretilir "
            "(Newsvendor modeli) ve toplam beklenen maliyeti en küçük yapan üretim miktarı seçilir."
        )

# --- SEKME 3: MODEL ---
with tab_model:
    comp_df = load_csv(os.path.join(COMP_DIR, "model_karsilastirma.csv"))
    dem_comp_df = load_csv(os.path.join(COMP_DIR, "talep_model_karsilastirma.csv"))

    total_days_txt = f"{len(dataset_df):,} gün".replace(",", ".") if dataset_df is not None else "Veri yok"
    mae_txt, r2_txt = "1.12 kg", "0.85"
    if comp_df is not None:
        hgb_rows = comp_df[comp_df["Model"].str.contains("HistGradientBoosting", na=False)]
        if not hgb_rows.empty:
            mae_txt = f"{float(hgb_rows.iloc[0]['MAE (kg)']):.2f} kg"
            r2_txt = f"{float(hgb_rows.iloc[0]['R² Skoru']):.2f}"

    s1, s2, s3 = st.columns(3, gap="medium")
    ui.render_stat_card(s1, "Veri havuzu", total_days_txt, "Üniversite yemekhanesi kayıtları")
    ui.render_stat_card(s2, "Ortalama hata (MAE)", mae_txt, "Ekim–Aralık zaman bazlı test", tone="accent")
    ui.render_stat_card(s3, "Açıklanan varyans (R²)", r2_txt, "İsraf tahmin modeli başarımı")

    ui.spacer(20)
    with st.container(border=True):
        ui.render_card_header(
            "Son girdi için farklı modellerin israf tahmini",
            "Aynı mutfak koşulları için dört farklı algoritmanın ürettiği sonuçlar",
            icon="layers",
        )
        if "last_prediction" in st.session_state and "multi" in st.session_state["last_prediction"]:
            ui.plot_multi_model(st.session_state["last_prediction"]["multi"], theme)
        else:
            ui.render_notice(
                "Henüz tahmin çalıştırılmadı. <strong>Bugün</strong> sekmesinde bir analiz çalıştırdığınızda "
                "dört modelin aynı girdi için tahminleri burada karşılaştırılır."
            )

    ui.spacer(12)
    with st.expander("Veri seti dağılımı ve israf nedenleri"):
        if dataset_df is None:
            ui.render_notice(
                "Veri seti bulunamadı. <code>data/yemekhane_oznitelikler.csv</code> dosyasının mevcut olduğundan emin olun.",
                tone="risk",
            )
        else:
            d1, d2 = st.columns(2, gap="medium")
            ui.render_stat_card(d1, "Sıfır israf oranı", f"%{(dataset_df['Waste_Quantity'] == 0).mean()*100:.1f}", "Atıksız kapanan günler")
            ui.render_stat_card(d2, "Ortalama günlük israf", f"{dataset_df['Waste_Quantity'].mean():.2f} kg", "Tüm menüler ortalaması")
            g1, g2 = st.columns(2, gap="large")
            with g1:
                ui.plot_waste_distribution(dataset_df, theme)
            with g2:
                ui.plot_waste_reasons(dataset_df, REASON_TR, theme)

    with st.expander("Hangi değişkenler belirleyici? (Permütasyon önemi ve referans karşılaştırma)"):
        gi = compute_global_importance(get_models_mtime())
        if gi:
            ui.plot_feature_importance(gi, theme)
            st.caption("Her değişkenin değerleri test döneminde karıştırıldığında ortalama hatanın (MAE) ne kadar bozulduğu ölçülür; toplam %100'e normalize edilmiştir.")
        else:
            ui.render_notice("Permütasyon önemi için hem veri seti hem de üretim modeli gereklidir.")

        st.markdown("**Referans kurallarla karşılaştırma (zaman bazlı test)**")
        ref_df = pd.DataFrame({
            "Yaklaşım": ["Sabit medyan", "Naif fazlalık kuralı", "HistGradientBoosting (üretim)"],
            "MAE (kg)": [3.02, 1.11, 1.12],
            "R²": [-0.07, 0.72, 0.85],
            "P90 kapsama": ["-", "-", "%83.5"],
        })
        ui.render_styled_table(ref_df, lower_is_better=("MAE (kg)",), higher_is_better=("R²",))

    with st.expander("Talep modelleri karşılaştırması"):
        if dem_comp_df is None:
            ui.render_notice(
                "Karşılaştırma tablosu bulunamadı. Oluşturmak için <code>python scripts/model_egit_karsilastir.py</code> komutunu çalıştırın.",
                tone="risk",
            )
        else:
            ui.render_styled_table(dem_comp_df, lower_is_better=("MAE (kg)", "RMSE (kg)"), higher_is_better=("R² Skoru",))
            ui.plot_model_comparison(dem_comp_df, theme)

    with st.expander("İsraf modelleri karşılaştırması"):
        if comp_df is None:
            ui.render_notice(
                "Karşılaştırma tablosu bulunamadı. Oluşturmak için <code>python scripts/model_egit_karsilastir.py</code> komutunu çalıştırın.",
                tone="risk",
            )
        else:
            ui.render_styled_table(comp_df, lower_is_better=("MAE (kg)", "RMSE (kg)"), higher_is_better=("R² Skoru",))
            ui.plot_model_comparison(comp_df, theme)
            st.caption(
                "HistGradientBoosting; kategorik verileri doğrudan işlemesi, milisaniye düzeyinde yanıt vermesi ve "
                "P50/P90 kantil modellerini doğrudan desteklemesi nedeniyle üretim modeli olarak seçilmiştir."
            )

    ui.spacer(12)
    if st.button("Modelleri ve veriyi yeniden yükle"):
        st.cache_resource.clear()
        st.cache_data.clear()
        st.rerun()
