"""
Model ve CSV veri yükleme modülü.
Fonksiyonlar uygulama başlangıcındaki çalışma sırasına göre dizilmiştir.
"""
import os
import joblib
import pandas as pd
import streamlit as st

from moduller.ayarlar import (
    KARSILASTIRMA_DIZINI,
    KARSILASTIRMA_MODEL_DOSYALARI,
    MODEL_DIZINI,
    URETIM_MODEL_DOSYALARI,
    VERI_DIZINI,
)


def model_degisiklik_zamanlarini_al() -> tuple[float, ...]:
    """Model dosyaları güncellendiğinde önbelleği yenilemek için zaman damgalarını toplar."""
    # Üretim ve karşılaştırma modellerinin tam dosya yollarını listele.
    yollar = [
        *(os.path.join(MODEL_DIZINI, ad) for ad in URETIM_MODEL_DOSYALARI.values()),
        *(os.path.join(KARSILASTIRMA_DIZINI, ad) for ad in KARSILASTIRMA_MODEL_DOSYALARI.values()),
    ]
    # Yalnızca diskte bulunan dosyaların son değişiklik zamanını döndür.
    return tuple(os.path.getmtime(yol) for yol in yollar if os.path.exists(yol))


@st.cache_resource
def modelleri_yukle(_zaman_ozeti: tuple[float, ...]) -> dict:
    """Ana üretim modellerini ve ek karşılaştırma modellerini önbellekli yükler."""
    modeller = {"yuklendi": False, "ekstra": {}}

    # 1. Üretim modellerini (talep, regresör, sınıflandırıcı, kantiller) yükle.
    try:
        yollar = {anahtar: os.path.join(MODEL_DIZINI, dosya) for anahtar, dosya in URETIM_MODEL_DOSYALARI.items()}
        if all(os.path.exists(yol) for yol in yollar.values()):
            for anahtar, yol in yollar.items():
                modeller[anahtar] = joblib.load(yol)
            modeller["yuklendi"] = True
        else:
            modeller["hata"] = "Üretim modeli dosyaları (.pkl) bulunamadı."
    except Exception as hata:
        modeller["hata"] = str(hata)

    # 2. Varsa karşılaştırma modellerini (RF, XGBoost, CatBoost) yükle.
    for anahtar, dosya in KARSILASTIRMA_MODEL_DOSYALARI.items():
        yol = os.path.join(KARSILASTIRMA_DIZINI, dosya)
        if os.path.exists(yol):
            try:
                modeller["ekstra"][anahtar] = joblib.load(yol)
            except Exception:
                pass
    return modeller


@st.cache_data
def veri_setini_yukle() -> pd.DataFrame | None:
    """Yemekhane geçmiş veri setini tarih sütunuyla birlikte okur."""
    # Önce öznitelikli dosyayı, yoksa ham yemekhane dosyasını dene.
    for dosya in ("yemekhane_oznitelikler.csv", "yemekhane_veriseti.csv"):
        yol = os.path.join(VERI_DIZINI, dosya)
        if os.path.exists(yol):
            try:
                return pd.read_csv(yol, parse_dates=["Date"])
            except Exception:
                return None
    return None


@st.cache_data
def csv_yukle(dosya_yolu: str) -> pd.DataFrame | None:
    """Verilen yoldaki CSV tablosunu varsa okur."""
    return pd.read_csv(dosya_yolu) if os.path.exists(dosya_yolu) else None
