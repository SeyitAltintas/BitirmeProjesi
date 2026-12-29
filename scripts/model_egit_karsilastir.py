"""
Model karşılaştırma scripti.
HGB, Random Forest, XGBoost ve CatBoost modellerini eğitir ve kıyaslar.
Çalıştırma: python scripts/model_egit_karsilastir.py
"""
import os
import sys
import time
import warnings

# Gereksiz uyarıları gizle ve proje kök dizinini ekle.
warnings.filterwarnings("ignore")
ANA_DIZIN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ANA_DIZIN not in sys.path:
    sys.path.insert(0, ANA_DIZIN)

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import (
    HistGradientBoostingClassifier,
    HistGradientBoostingRegressor,
    RandomForestClassifier,
    RandomForestRegressor,
)
from sklearn.metrics import accuracy_score, mean_absolute_error, mean_squared_error, r2_score
from sklearn.preprocessing import LabelEncoder, OrdinalEncoder

from moduller.ayarlar import (
    ISRAF_OZNITELIKLERI,
    KARSILASTIRMA_DIZINI,
    KATEGORIK_SUTUNLAR,
    KATEGORI_DEGERLERI,
    MODEL_DIZINI,
    TALEP_OZNITELIKLERI,
    VERI_DIZINI,
)

# XGBoost ve CatBoost yüklüyse etkinleştir.
try:
    from xgboost import XGBClassifier, XGBRegressor
    XGB_VAR = True
except ImportError:
    XGB_VAR = False

try:
    from catboost import CatBoostClassifier, CatBoostRegressor
    CATBOOST_VAR = True
except ImportError:
    CATBOOST_VAR = False


def baslat():
    """Karşılaştırma akışını sırayla yürütür."""
    # 1. Çıktı klasörünü hazırla ve veri setini yükle.
    os.makedirs(KARSILASTIRMA_DIZINI, exist_ok=True)
    veri = veriyi_yukle()

    # 2. Talep ve israf modellerini ayrı ayrı kıyasla.
    talep_tablosu = talep_modellerini_karsilastir(veri)
    israf_tablosu = israf_modellerini_karsilastir(veri)

    # 3. Özet karşılaştırma tablolarını ekrana yazdır.
    print("\n" + "=" * 60)
    print("TALEP MODELLERİ KARŞILAŞTIRMASI:")
    print(talep_tablosu.to_string(index=False))
    print("\nİSRAF MODELLERİ KARŞILAŞTIRMASI:")
    print(israf_tablosu.to_string(index=False))
    print("=" * 60)


def veriyi_yukle() -> pd.DataFrame:
    """Öznitelikli veri setini okur ve eksik hava değerlerini doldurur."""
    veri = pd.read_csv(os.path.join(VERI_DIZINI, "yemekhane_oznitelikler.csv"), parse_dates=["Date"])
    veri["Weather"] = veri["Weather"].fillna("Cloudy")
    print(f"[OK] Veri yüklendi: {len(veri)} satır, {veri.shape[1]} sütun")
    return veri


def talep_modellerini_karsilastir(veri: pd.DataFrame) -> pd.DataFrame:
    """Talep tahmini için 4 algoritmayı eğitir, test eder ve kaydeder."""
    print("\n" + "=" * 60)
    print("1. GÖREV: TALEP TAHMİNİ KARŞILAŞTIRMASI (Daily_Demand kg)")
    print("=" * 60)

    # Eksik talep satırlarını ayıkla ve algoritma bazlı görünümleri üret.
    temiz = veri.dropna(subset=["Daily_Demand"]).copy()
    bolunmus = oznitelik_gorunumlerini_olustur(temiz, TALEP_OZNITELIKLERI)
    y_egitim = bolunmus["egitim"]["Daily_Demand"].values
    y_test = bolunmus["test"]["Daily_Demand"].values

    # Sabit medyan referans satırını ekle.
    ref_mae, ref_rmse, ref_r2 = regresyon_metrikleri(y_test, np.full_like(y_test, np.median(y_egitim)))
    sonuclar = [{
        "Model": "Sabit Medyan (Referans)", "MAE (kg)": ref_mae, "RMSE (kg)": ref_rmse,
        "R² Skoru": ref_r2, "Eğitim Süresi (s)": 0.0, "İyileşme (%)": "0.0%",
    }]
    print(f"Sabit Medyan Referans: MAE={ref_mae} kg")

    # HGB modeli diskte varsa yükle, yoksa yeniden eğit.
    def _hgb_egit():
        try:
            return joblib.load(os.path.join(MODEL_DIZINI, "food_demand_model.pkl"))
        except Exception:
            return HistGradientBoostingRegressor(
                max_iter=300, learning_rate=0.08, categorical_features="from_dtype", random_state=42,
            ).fit(bolunmus["hgb"][0], y_egitim)

    # Kıyaslanacak aday modelleri tanımla.
    adaylar = [
        ("hgb", "HistGradientBoosting (Üretim)", _hgb_egit, bolunmus["hgb"][1]),
        (
            "rf", "Random Forest",
            lambda: RandomForestRegressor(
                n_estimators=300, max_depth=15, min_samples_leaf=5, random_state=42, n_jobs=-1,
            ).fit(bolunmus["kodlu"][0], y_egitim),
            bolunmus["kodlu"][1],
        ),
    ]
    if XGB_VAR:
        adaylar.append((
            "xgb", "XGBoost",
            lambda: XGBRegressor(
                n_estimators=300, learning_rate=0.08, max_depth=5, subsample=0.8, random_state=42, verbosity=0,
            ).fit(bolunmus["kodlu"][0], y_egitim),
            bolunmus["kodlu"][1],
        ))
    if CATBOOST_VAR:
        adaylar.append((
            "catboost", "CatBoost",
            lambda: CatBoostRegressor(
                iterations=300, learning_rate=0.08, depth=5, cat_features=KATEGORIK_SUTUNLAR, random_seed=42, verbose=0,
            ).fit(bolunmus["cb"][0], y_egitim),
            bolunmus["cb"][1],
        ))

    # Her adayı eğit, test skorlarını ölç ve kaydet.
    egitilenler = {"xgb": None, "catboost": None, "encoder": bolunmus["kodlayici"]}
    for anahtar, etiket, egit_fonk, X_test in adaylar:
        baslangic = time.time()
        model = egit_fonk()
        sure = round(time.time() - baslangic, 2)
        mae, rmse, r2 = regresyon_metrikleri(y_test, model.predict(X_test))
        iyilesme = round((ref_mae - mae) / ref_mae * 100, 1)
        sonuclar.append({
            "Model": etiket, "MAE (kg)": mae, "RMSE (kg)": rmse,
            "R² Skoru": r2, "Eğitim Süresi (s)": sure, "İyileşme (%)": f"%{iyilesme}",
        })
        egitilenler[anahtar] = model
        print(f"{etiket}: MAE={mae} kg, R²={r2}, İyileşme=%{iyilesme}")

    # Modelleri ve karşılaştırma CSV'sini diske yaz.
    joblib.dump(egitilenler, os.path.join(KARSILASTIRMA_DIZINI, "demand_models_comparison.pkl"))
    karsilastirma_tablosu = pd.DataFrame(sonuclar)
    karsilastirma_tablosu.to_csv(os.path.join(KARSILASTIRMA_DIZINI, "talep_model_karsilastirma.csv"), index=False)
    print("[KAYDEDİLDİ] talep_model_karsilastirma.csv")
    return karsilastirma_tablosu


def israf_modellerini_karsilastir(veri: pd.DataFrame) -> pd.DataFrame:
    """İsraf regresyon ve sınıflandırması için 4 algoritmayı kıyaslar."""
    print("\n" + "=" * 60)
    print("2. GÖREV: İSRAF TAHMİNİ KARŞILAŞTIRMASI (Waste_Quantity kg)")
    print("=" * 60)

    # Eğitim/test görünümlerini ve hedefleri hazırla.
    bolunmus = oznitelik_gorunumlerini_olustur(veri, ISRAF_OZNITELIKLERI)
    y_egitim, y_test = bolunmus["egitim"]["Waste_Quantity"].values, bolunmus["test"]["Waste_Quantity"].values
    s_egitim = bolunmus["egitim"]["Waste_Reason"].astype(str).to_numpy(dtype=object)
    s_test = bolunmus["test"]["Waste_Reason"].astype(str).to_numpy(dtype=object)

    # Sabit medyan referans skorunu ekle.
    ref_mae, ref_rmse, ref_r2 = regresyon_metrikleri(y_test, np.full_like(y_test, np.median(y_egitim)))
    sonuclar = [{
        "Model": "Sabit Medyan (Referans)", "MAE (kg)": ref_mae, "RMSE (kg)": ref_rmse,
        "R² Skoru": ref_r2, "Eğitim Süresi (s)": 0.0,
        "Sınıflandırıcı Doğruluğu (%)": "-", "P90 Kapsama (%)": "-",
    }]

    # 1. HistGradientBoosting (üretim modeli).
    baslangic = time.time()
    try:
        hgb_reg = joblib.load(os.path.join(MODEL_DIZINI, "food_waste_regressor_model.pkl"))
        hgb_clf = joblib.load(os.path.join(MODEL_DIZINI, "food_waste_classifier_model.pkl"))
        hgb_q90 = joblib.load(os.path.join(MODEL_DIZINI, "quantile_models.pkl"))[0.9]
    except Exception:
        hgb_reg = HistGradientBoostingRegressor(
            max_iter=400, learning_rate=0.08, categorical_features="from_dtype", random_state=42,
        ).fit(bolunmus["hgb"][0], y_egitim)
        hgb_clf = HistGradientBoostingClassifier(
            max_iter=300, random_state=42, categorical_features="from_dtype",
        ).fit(bolunmus["hgb"][0], s_egitim)
        hgb_q90 = HistGradientBoostingRegressor(
            loss="quantile", quantile=0.9, max_iter=300, random_state=42, categorical_features="from_dtype",
        ).fit(bolunmus["hgb"][0], y_egitim)
    p90_kapsama = (y_test <= hgb_q90.predict(bolunmus["hgb"][1])).mean() * 100
    sonuclar.append(_israf_modelini_degerlendir(
        "HistGradientBoosting (Üretim)", hgb_reg, hgb_clf, bolunmus["hgb"][1], y_test, s_test,
        time.time() - baslangic, p90_kapsama=f"%{p90_kapsama:.1f}",
    ))

    # 2. Random Forest modeli.
    baslangic = time.time()
    rf_reg = RandomForestRegressor(n_estimators=300, max_depth=20, min_samples_leaf=5, n_jobs=-1, random_state=42).fit(bolunmus["kodlu"][0], y_egitim)
    rf_clf = RandomForestClassifier(n_estimators=200, max_depth=15, min_samples_leaf=5, n_jobs=-1, random_state=42).fit(bolunmus["kodlu"][0], s_egitim)
    sonuclar.append(_israf_modelini_degerlendir("Random Forest", rf_reg, rf_clf, bolunmus["kodlu"][1], y_test, s_test, time.time() - baslangic))
    joblib.dump({"reg": rf_reg, "clf": rf_clf, "encoder": bolunmus["kodlayici"]}, os.path.join(KARSILASTIRMA_DIZINI, "rf_model.pkl"))

    # 3. XGBoost modeli.
    if XGB_VAR:
        baslangic = time.time()
        xgb_reg = XGBRegressor(n_estimators=400, learning_rate=0.08, max_depth=6, subsample=0.8, random_state=42, verbosity=0).fit(bolunmus["kodlu"][0], y_egitim)
        etiket_kodlayici = LabelEncoder().fit(s_egitim)
        xgb_clf = XGBClassifier(
            n_estimators=300, learning_rate=0.1, max_depth=5, subsample=0.8,
            random_state=42, verbosity=0, use_label_encoder=False, eval_metric="mlogloss",
        ).fit(bolunmus["kodlu"][0], etiket_kodlayici.transform(s_egitim))
        sonuclar.append(_israf_modelini_degerlendir(
            "XGBoost", xgb_reg, xgb_clf, bolunmus["kodlu"][1], y_test, etiket_kodlayici.transform(s_test), time.time() - baslangic,
        ))
        joblib.dump(
            {"reg": xgb_reg, "clf": xgb_clf, "encoder": bolunmus["kodlayici"], "label_encoder": etiket_kodlayici},
            os.path.join(KARSILASTIRMA_DIZINI, "xgb_model.pkl"),
        )

    # 4. CatBoost modeli.
    if CATBOOST_VAR:
        baslangic = time.time()
        cb_reg = CatBoostRegressor(
            iterations=400, learning_rate=0.08, depth=6, loss_function="RMSE",
            cat_features=KATEGORIK_SUTUNLAR, random_seed=42, verbose=0,
        ).fit(bolunmus["cb"][0], y_egitim)
        cb_clf = CatBoostClassifier(
            iterations=300, learning_rate=0.1, depth=5,
            cat_features=KATEGORIK_SUTUNLAR, random_seed=42, verbose=0,
        ).fit(bolunmus["cb"][0], s_egitim)
        sonuclar.append(_israf_modelini_degerlendir("CatBoost", cb_reg, cb_clf, bolunmus["cb"][1], y_test, s_test, time.time() - baslangic))
        joblib.dump({"reg": cb_reg, "clf": cb_clf}, os.path.join(KARSILASTIRMA_DIZINI, "catboost_model.pkl"))

    # Karşılaştırma tablosunu CSV olarak kaydet.
    karsilastirma_tablosu = pd.DataFrame(sonuclar)
    karsilastirma_tablosu.to_csv(os.path.join(KARSILASTIRMA_DIZINI, "model_karsilastirma.csv"), index=False)
    print("[KAYDEDİLDİ] model_karsilastirma.csv")
    return karsilastirma_tablosu


def oznitelik_gorunumlerini_olustur(veri: pd.DataFrame, oznitelikler: list[str]) -> dict:
    """Veriyi Ocak-Eylül / Ekim-Aralık böler ve 3 model formatına çevirir."""
    egitim = veri[veri["Date"].dt.month <= 9].copy()
    test = veri[veri["Date"].dt.month >= 10].copy()
    X_egitim_ham, X_test_ham = egitim[oznitelikler].copy(), test[oznitelikler].copy()

    # RF ve XGBoost için sıralı (Ordinal) sayısal kodlama.
    kodlayici = OrdinalEncoder(
        categories=[KATEGORI_DEGERLERI[s] for s in KATEGORIK_SUTUNLAR],
        handle_unknown="use_encoded_value",
        unknown_value=-1,
    ).fit(X_egitim_ham[KATEGORIK_SUTUNLAR])

    X_egitim_kodlu, X_test_kodlu = X_egitim_ham.copy(), X_test_ham.copy()
    X_egitim_kodlu[KATEGORIK_SUTUNLAR] = kodlayici.transform(X_egitim_ham[KATEGORIK_SUTUNLAR])
    X_test_kodlu[KATEGORIK_SUTUNLAR] = kodlayici.transform(X_test_ham[KATEGORIK_SUTUNLAR])

    # HGB için yerel pandas Categorical formatı.
    X_egitim_hgb, X_test_hgb = X_egitim_ham.copy(), X_test_ham.copy()
    for sutun, kategoriler in KATEGORI_DEGERLERI.items():
        if sutun in oznitelikler:
            X_egitim_hgb[sutun] = pd.Categorical(X_egitim_hgb[sutun], categories=kategoriler)
            X_test_hgb[sutun] = pd.Categorical(X_test_hgb[sutun], categories=kategoriler)

    # CatBoost için metin (str) formatı.
    X_egitim_cb, X_test_cb = X_egitim_ham.copy(), X_test_ham.copy()
    for sutun in KATEGORIK_SUTUNLAR:
        X_egitim_cb[sutun] = X_egitim_cb[sutun].astype(str)
        X_test_cb[sutun] = X_test_cb[sutun].astype(str)

    return {
        "egitim": egitim,
        "test": test,
        "kodlayici": kodlayici,
        "kodlu": (X_egitim_kodlu, X_test_kodlu),
        "hgb": (X_egitim_hgb, X_test_hgb),
        "cb": (X_egitim_cb, X_test_cb),
    }


def _israf_modelini_degerlendir(
    ad: str,
    regresor,
    siniflandirici,
    X_test,
    y_test,
    s_test,
    sure: float,
    p90_kapsama: str = "-",
) -> dict:
    """Bir israf modelinin MAE, RMSE, R² ve sınıflandırıcı doğruluğunu ölçer."""
    tahminler = np.maximum(0, regresor.predict(X_test))
    mae, rmse, r2 = regresyon_metrikleri(y_test, tahminler)
    dogruluk = accuracy_score(s_test, siniflandirici.predict(X_test)) * 100
    print(f"{ad}: MAE={mae} kg, RMSE={rmse}, R²={r2}, Sınıflandırıcı=%{dogruluk:.1f}")
    return {
        "Model": ad, "MAE (kg)": mae, "RMSE (kg)": rmse,
        "R² Skoru": r2, "Eğitim Süresi (s)": round(sure, 2),
        "Sınıflandırıcı Doğruluğu (%)": round(dogruluk, 1), "P90 Kapsama (%)": p90_kapsama,
    }


def regresyon_metrikleri(gercek, tahmin) -> tuple[float, float, float]:
    """MAE, RMSE ve R² metriklerini 3 ondalığa yuvarlayarak döndürür."""
    mae = mean_absolute_error(gercek, tahmin)
    rmse = np.sqrt(mean_squared_error(gercek, tahmin))
    r2 = r2_score(gercek, tahmin)
    return round(mae, 3), round(rmse, 3), round(r2, 3)


if __name__ == "__main__":
    baslat()
