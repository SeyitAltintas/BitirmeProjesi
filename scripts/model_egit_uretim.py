"""
Üretim modelleri eğitim scripti.
1. Talep Tahmin Modeli: Random Forest Pipeline (en yüksek talep başarımı)
2. İsraf Regresyon, P50/P90 Kantil ve Neden Modelleri: HistGradientBoosting
Çalıştırma: python scripts/model_egit_uretim.py
"""
import os
import sys

# Proje kök klasörünü Python arama yoluna ekle.
ANA_DIZIN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ANA_DIZIN not in sys.path:
    sys.path.insert(0, ANA_DIZIN)

import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import (
    HistGradientBoostingClassifier,
    HistGradientBoostingRegressor,
    RandomForestRegressor,
)
from sklearn.metrics import accuracy_score, mean_absolute_error, mean_squared_error, r2_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OrdinalEncoder

from moduller.ayarlar import (
    ISRAF_OZNITELIKLERI,
    KATEGORIK_SUTUNLAR,
    KATEGORI_DEGERLERI,
    MODEL_DIZINI,
    TALEP_OZNITELIKLERI,
    VERI_DIZINI,
)


def baslat():
    """Eğitim akışını sırayla çalıştırır."""
    # 1. Veriyi temizle ve zaman bazlı eğitim/test olarak böl.
    egitim_verisi, test_verisi = veriyi_yukle_ve_bol()
    # 2. Günlük talep tahmin modelini (Random Forest Pipeline) eğit.
    talep_modeli = talep_modelini_egit(egitim_verisi, test_verisi)
    # 3. İsraf regresyon, P50/P90 kantil ve sınıflandırma modellerini eğit.
    israf_regresoru, kantiller, israf_siniflandirici = israf_modellerini_egit(egitim_verisi, test_verisi)
    # 4. Eğitilen 4 modeli models/ klasörüne kaydet.
    modelleri_kaydet(talep_modeli, israf_regresoru, kantiller, israf_siniflandirici)


def veriyi_yukle_ve_bol() -> tuple[pd.DataFrame, pd.DataFrame]:
    """Veri setini temizler; Ocak-Eylül eğitim, Ekim-Aralık test olarak ayırır."""
    veri_yolu = os.path.join(VERI_DIZINI, "yemekhane_oznitelikler.csv")
    veri = pd.read_csv(veri_yolu, parse_dates=["Date"])
    # Eksik hava değerlerini doldur ve boş talep/fazlalık satırlarını temizle.
    veri["Weather"] = veri["Weather"].fillna("Cloudy")
    veri = veri.dropna(subset=["Daily_Demand", "Planned_Surplus", "Order_Cover"]).copy()
    egitim = veri[veri["Date"].dt.month <= 9].copy()
    test = veri[veri["Date"].dt.month >= 10].copy()
    print(f"[OK] Temiz veri: {len(veri)} satır (Eğitim: {len(egitim)}, Test: {len(test)})")
    return egitim, test


def talep_modelini_egit(egitim_verisi: pd.DataFrame, test_verisi: pd.DataFrame) -> Pipeline:
    """Günlük öğrenci talebini (Daily_Demand) tahmin eden Random Forest Pipeline'ını eğitir."""
    print("=" * 60)
    print("1. AŞAMA: TALEP TAHMİN MODELİ EĞİTİMİ (Random Forest)")
    print("=" * 60)

    X_egitim, y_egitim = egitim_verisi[TALEP_OZNITELIKLERI].copy(), egitim_verisi["Daily_Demand"].values
    X_test, y_test = test_verisi[TALEP_OZNITELIKLERI].copy(), test_verisi["Daily_Demand"].values

    # Kıyaslama için sabit medyan referans hatasını hesapla.
    referans_mae = mean_absolute_error(y_test, np.full_like(y_test, np.median(y_egitim)))
    print(f"Referans (Sabit Medyan) Talep MAE: {referans_mae:.2f} kg")

    # Kategorik sütunları kodlayan ve Random Forest çalıştıran tekil Pipeline kur.
    kodlayici = ColumnTransformer(
        transformers=[
            (
                "kat",
                OrdinalEncoder(
                    categories=[KATEGORI_DEGERLERI[s] for s in KATEGORIK_SUTUNLAR],
                    handle_unknown="use_encoded_value",
                    unknown_value=-1,
                ),
                KATEGORIK_SUTUNLAR,
            )
        ],
        remainder="passthrough",
    )
    model = Pipeline([
        ("on_isleme", kodlayici),
        ("rf", RandomForestRegressor(n_estimators=300, max_depth=15, min_samples_leaf=5, random_state=42, n_jobs=-1)),
    ]).fit(X_egitim, y_egitim)

    # Test dönemi başarım metriklerini yazdır.
    tahmin = model.predict(X_test)
    mae = mean_absolute_error(y_test, tahmin)
    rmse = np.sqrt(mean_squared_error(y_test, tahmin))
    r2 = r2_score(y_test, tahmin)
    print("Random Forest Talep Modeli Başarımı:")
    print(f"  MAE  : {mae:.2f} kg (Referansa göre %{(referans_mae - mae) / referans_mae * 100:.1f} iyileşme)")
    print(f"  RMSE : {rmse:.2f} kg")
    print(f"  R²   : {r2:.3f}")
    return model


def israf_modellerini_egit(egitim_verisi: pd.DataFrame, test_verisi: pd.DataFrame):
    """İsraf regresyonu (RF Pipeline), P50/P90 kantil ve neden modellerini (HGB) eğitir."""
    print("\n" + "=" * 60)
    print("2. AŞAMA: İSRAF REGRESYON (RF), KUANTİL VE SINIFLANDIRMA (HGB)")
    print("=" * 60)

    X_egitim_ham = egitim_verisi[ISRAF_OZNITELIKLERI].copy()
    X_test_ham = test_verisi[ISRAF_OZNITELIKLERI].copy()
    X_egitim_hgb = oznitelikleri_hazirla(egitim_verisi, ISRAF_OZNITELIKLERI)
    X_test_hgb = oznitelikleri_hazirla(test_verisi, ISRAF_OZNITELIKLERI)
    y_egitim, y_test = egitim_verisi["Waste_Quantity"].values, test_verisi["Waste_Quantity"].values
    s_egitim = egitim_verisi["Waste_Reason"].astype(str).to_numpy(dtype=object)
    s_test = test_verisi["Waste_Reason"].astype(str).to_numpy(dtype=object)

    # 1. Ana israf regresyon modelini (Random Forest Pipeline) eğit.
    kodlayici = ColumnTransformer(
        transformers=[
            (
                "kat",
                OrdinalEncoder(
                    categories=[KATEGORI_DEGERLERI[s] for s in KATEGORIK_SUTUNLAR],
                    handle_unknown="use_encoded_value",
                    unknown_value=-1,
                ),
                KATEGORIK_SUTUNLAR,
            )
        ],
        remainder="passthrough",
    )
    israf_regresoru = Pipeline([
        ("on_isleme", kodlayici),
        ("rf", RandomForestRegressor(n_estimators=300, max_depth=20, min_samples_leaf=5, random_state=42, n_jobs=-1)),
    ]).fit(X_egitim_ham, y_egitim)

    # 2. Medyan (P50) ve üst tavan (P90) kantil modellerini (HGB) eğit.
    kantiller = {
        k: HistGradientBoostingRegressor(
            loss="quantile", quantile=k, max_iter=300, learning_rate=0.08,
            random_state=42, categorical_features="from_dtype",
        ).fit(X_egitim_hgb, y_egitim)
        for k in (0.5, 0.9)
    }

    # 3. İsraf nedeni sınıflandırma modelini (HGB) eğit.
    israf_siniflandirici = HistGradientBoostingClassifier(
        max_iter=300, learning_rate=0.1, random_state=42,
        categorical_features="from_dtype",
    ).fit(X_egitim_hgb, s_egitim)

    # Test sonuçlarını özetle.
    tahmin = np.maximum(0, israf_regresoru.predict(X_test_ham))
    print("Üretim İsraf Modelleri Başarımı (RF Regresör + HGB Kantil/Sınıflandırıcı):")
    print(f"  MAE            : {mean_absolute_error(y_test, tahmin):.3f} kg")
    print(f"  RMSE           : {np.sqrt(mean_squared_error(y_test, tahmin)):.3f} kg")
    print(f"  R²             : {r2_score(y_test, tahmin):.3f}")
    print(f"  P90 Kapsama    : %{(y_test <= kantiller[0.9].predict(X_test_hgb)).mean() * 100:.1f}")
    print(f"  Sınıflandırıcı : %{accuracy_score(s_test, israf_siniflandirici.predict(X_test_hgb)) * 100:.1f}")
    return israf_regresoru, kantiller, israf_siniflandirici


def oznitelikleri_hazirla(veri: pd.DataFrame, oznitelik_sutunlari: list[str]) -> pd.DataFrame:
    """Kategorik sütunları sabit kategori sırasına dönüştürür."""
    X = veri[oznitelik_sutunlari].copy()
    for sutun, kategoriler in KATEGORI_DEGERLERI.items():
        if sutun in X.columns:
            X[sutun] = pd.Categorical(X[sutun], categories=kategoriler)
    return X


def modelleri_kaydet(talep_modeli, israf_regresoru, kantiller: dict, israf_siniflandirici):
    """Eğitilen 4 modeli models/ klasörüne .pkl olarak kaydeder."""
    os.makedirs(MODEL_DIZINI, exist_ok=True)
    dosyalar = {
        "food_demand_model.pkl": talep_modeli,
        "food_waste_regressor_model.pkl": israf_regresoru,
        "quantile_models.pkl": kantiller,
        "food_waste_classifier_model.pkl": israf_siniflandirici,
    }
    for dosya_adi, nesne in dosyalar.items():
        joblib.dump(nesne, os.path.join(MODEL_DIZINI, dosya_adi))

    print("\n" + "=" * 60)
    print(f"[TAMAMLANDI] {len(dosyalar)} model başarıyla kaydedildi -> {MODEL_DIZINI}")
    for sira, dosya_adi in enumerate(dosyalar, start=1):
        print(f"  {sira}. {dosya_adi}")
    print("=" * 60)


if __name__ == "__main__":
    baslat()
