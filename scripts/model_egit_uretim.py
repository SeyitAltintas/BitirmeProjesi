"""
Üretim modelleri eğitim scripti (HistGradientBoosting).
Talep, israf regresyon, P50/P90 kantil ve neden modellerini eğitip kaydeder.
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
from sklearn.ensemble import HistGradientBoostingClassifier, HistGradientBoostingRegressor
from sklearn.metrics import accuracy_score, mean_absolute_error, mean_squared_error, r2_score

from moduller.ayarlar import (
    ISRAF_OZNITELIKLERI,
    KATEGORI_DEGERLERI,
    MODEL_DIZINI,
    TALEP_OZNITELIKLERI,
    VERI_DIZINI,
)


def baslat():
    """Eğitim akışını sırayla çalıştırır."""
    # 1. Veriyi oku ve zaman bazlı eğitim/test olarak böl.
    egitim_verisi, test_verisi = veriyi_yukle_ve_bol()
    # 2. Günlük talep tahmin modelini eğit.
    talep_modeli = talep_modelini_egit(egitim_verisi, test_verisi)
    # 3. İsraf regresyon, P50/P90 kantil ve sınıflandırma modellerini eğit.
    israf_regresoru, kantiller, israf_siniflandirici = israf_modellerini_egit(egitim_verisi, test_verisi)
    # 4. Eğitilen 4 modeli models/ klasörüne kaydet.
    modelleri_kaydet(talep_modeli, israf_regresoru, kantiller, israf_siniflandirici)


def veriyi_yukle_ve_bol() -> tuple[pd.DataFrame, pd.DataFrame]:
    """Veri setini yükler; Ocak-Eylül eğitim, Ekim-Aralık test olarak ayırır."""
    veri_yolu = os.path.join(VERI_DIZINI, "yemekhane_oznitelikler.csv")
    veri = pd.read_csv(veri_yolu, parse_dates=["Date"])
    # Eksik hava durumu değerlerini bulutlu ile doldur.
    veri["Weather"] = veri["Weather"].fillna("Cloudy")
    egitim = veri[veri["Date"].dt.month <= 9].copy()
    test = veri[veri["Date"].dt.month >= 10].copy()
    return egitim, test


def talep_modelini_egit(egitim_verisi: pd.DataFrame, test_verisi: pd.DataFrame) -> HistGradientBoostingRegressor:
    """Günlük öğrenci talebini (Daily_Demand) tahmin eden modeli eğitir."""
    print("=" * 60)
    print("1. AŞAMA: TALEP TAHMİN MODELİ EĞİTİMİ (Daily_Demand kg)")
    print("=" * 60)

    # Talep değeri eksik satırları çıkar ve öznitelikleri hazırla.
    egitim = egitim_verisi.dropna(subset=["Daily_Demand"])
    test = test_verisi.dropna(subset=["Daily_Demand"])
    X_egitim, y_egitim = oznitelikleri_hazirla(egitim, TALEP_OZNITELIKLERI), egitim["Daily_Demand"].values
    X_test, y_test = oznitelikleri_hazirla(test, TALEP_OZNITELIKLERI), test["Daily_Demand"].values

    # Kıyaslama için sabit medyan referans hatasını hesapla.
    referans_mae = mean_absolute_error(y_test, np.full_like(y_test, np.median(y_egitim)))
    print(f"Referans (Sabit Medyan) Talep MAE: {referans_mae:.2f} kg")

    # HistGradientBoosting talep modelini eğit.
    model = HistGradientBoostingRegressor(
        max_iter=300, learning_rate=0.08, max_leaf_nodes=31,
        min_samples_leaf=15, l2_regularization=0.1,
        categorical_features="from_dtype", random_state=42,
    ).fit(X_egitim, y_egitim)

    # Test dönemi başarım metriklerini yazdır.
    tahmin = model.predict(X_test)
    mae = mean_absolute_error(y_test, tahmin)
    rmse = np.sqrt(mean_squared_error(y_test, tahmin))
    r2 = r2_score(y_test, tahmin)
    print("HGB Talep Modeli Başarımı:")
    print(f"  MAE  : {mae:.2f} kg (Referansa göre %{(referans_mae - mae) / referans_mae * 100:.1f} iyileşme)")
    print(f"  RMSE : {rmse:.2f} kg")
    print(f"  R²   : {r2:.3f}")
    return model


def israf_modellerini_egit(egitim_verisi: pd.DataFrame, test_verisi: pd.DataFrame):
    """İsraf miktarı, P50/P90 kantil ve israf nedeni modellerini eğitir."""
    print("\n" + "=" * 60)
    print("2. AŞAMA: İSRAF REGRESYON, KUANTİL VE SINIFLANDIRMA MODELLERİ")
    print("=" * 60)

    # Giriş özniteliklerini ve hedef dizilerini hazırla.
    X_egitim = oznitelikleri_hazirla(egitim_verisi, ISRAF_OZNITELIKLERI)
    X_test = oznitelikleri_hazirla(test_verisi, ISRAF_OZNITELIKLERI)
    y_egitim, y_test = egitim_verisi["Waste_Quantity"].values, test_verisi["Waste_Quantity"].values
    s_egitim = egitim_verisi["Waste_Reason"].astype(str).to_numpy(dtype=object)
    s_test = test_verisi["Waste_Reason"].astype(str).to_numpy(dtype=object)

    # 1. Ana israf regresyon modelini eğit.
    israf_regresoru = HistGradientBoostingRegressor(
        max_iter=400, learning_rate=0.08, max_leaf_nodes=31,
        min_samples_leaf=20, l2_regularization=0.1,
        categorical_features="from_dtype", random_state=42,
    ).fit(X_egitim, y_egitim)

    # 2. Medyan (P50) ve üst tavan (P90) kantil modellerini eğit.
    kantiller = {
        k: HistGradientBoostingRegressor(
            loss="quantile", quantile=k, max_iter=300, learning_rate=0.08,
            random_state=42, categorical_features="from_dtype",
        ).fit(X_egitim, y_egitim)
        for k in (0.5, 0.9)
    }

    # 3. İsraf nedeni sınıflandırma modelini eğit.
    israf_siniflandirici = HistGradientBoostingClassifier(
        max_iter=300, learning_rate=0.1, random_state=42,
        categorical_features="from_dtype",
    ).fit(X_egitim, s_egitim)

    # Test sonuçlarını özetle.
    tahmin = np.maximum(0, israf_regresoru.predict(X_test))
    print("HGB İsraf Modelleri Başarımı:")
    print(f"  MAE            : {mean_absolute_error(y_test, tahmin):.3f} kg")
    print(f"  RMSE           : {np.sqrt(mean_squared_error(y_test, tahmin)):.3f} kg")
    print(f"  R²             : {r2_score(y_test, tahmin):.3f}")
    print(f"  P90 Kapsama    : %{(y_test <= kantiller[0.9].predict(X_test)).mean() * 100:.1f}")
    print(f"  Sınıflandırıcı : %{accuracy_score(s_test, israf_siniflandirici.predict(X_test)) * 100:.1f}")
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
