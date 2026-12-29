"""
Tahmin, yerel XAI, maliyet simülasyonu ve değişken önemi hesapları.
Fonksiyonlar kullanıcı akışındaki çalışma sırasına göre dizilmiştir.
"""
import numpy as np
import pandas as pd
import streamlit as st
from sklearn.inspection import permutation_importance

from moduller.ayarlar import (
    ISRAF_OZNITELIKLERI,
    KATEGORIK_SUTUNLAR,
    KATEGORI_DEGERLERI,
    OZNITELIK_GRUPLARI,
)
from moduller.veri_yukleyici import modelleri_yukle, veri_setini_yukle


def gunluk_talep_tahmin_et(
    modeller: dict,
    secili_kategori: str,
    etkinlik_degeri: str,
    secili_hava: str,
    takvim: dict,
) -> float:
    """Seçili gün koşulları için beklenen günlük talebi (kg) tahmin eder."""
    # Talep modeli yoksa varsayılan güvenli değer döndür.
    if modeller.get("talep") is None:
        return 62.0

    # Tek satırlık girdi tablosunu oluştur (RandomForest Pipeline ham DataFrame alır).
    talep_tablosu = pd.DataFrame([{
        "Food_Category": secili_kategori,
        "Campus_Event": etkinlik_degeri,
        "Weather": secili_hava,
        "DayOfWeek": takvim["haftanin_gunu"],
        "Month": takvim["ay"],
        "IsWeekend": takvim["hafta_sonu_mu"],
        "Is_Friday": takvim["cuma_mi"],
    }])

    # Tahmini en az 10 kg olacak şekilde sınırla.
    return max(10.0, float(modeller["talep"].predict(talep_tablosu)[0]))


def israf_analizi_calistir(
    modeller: dict,
    ham_tablo: pd.DataFrame,
    beklenen_talep: float,
    planlanan_fazlalik: float,
    cuma_mi: int,
    etkinlik_degeri: str,
    secili_hava: str,
) -> dict:
    """İsraf, P50/P90 sınırları, neden olasılığı, çoklu model ve XAI hesabı yapar."""
    # 1. Kantil ve sınıflandırıcı (HGB) için kategorik tablo hazırla; regresör (RF Pipeline) ham tablo alır.
    girdi_tablosu = model_verisine_cevir(ham_tablo)
    ham_girdi = ham_tablo[ISRAF_OZNITELIKLERI]

    # 2. Ana israf tahminini ve P50/P90 kantil sınırlarını fiziksel aralıkta [0, üretim] hesapla.
    ust_sinir = float(ham_tablo["Purchase_Quantity"].iloc[0])
    tahmini_israf = min(ust_sinir, max(0.0, float(modeller["regresor"].predict(ham_girdi)[0])))
    p50_israf = min(ust_sinir, max(0.0, float(modeller["kantiller"][0.5].predict(girdi_tablosu)[0])))
    p90_israf = min(ust_sinir, max(p50_israf, float(modeller["kantiller"][0.9].predict(girdi_tablosu)[0])))

    # 3. İsraf nedeni olasılıklarını bul; tahmini israf 0.0 kg ise nedeni tutarlı olarak 'No Waste' yap.
    olasiliklar = modeller["siniflandirici"].predict_proba(girdi_tablosu)[0]
    siniflar = modeller["siniflandirici"].classes_
    tahmini_neden = "No Waste" if tahmini_israf < 0.05 else siniflar[np.argmax(olasiliklar)]

    # 4. Kıyaslama için diğer 3 algoritmanın tahminlerini de üret.
    coklu_sonuc = {"Random Forest (üretim)": tahmini_israf}
    for model_adi in ("HistGradientBoosting", "XGBoost", "CatBoost"):
        if model_adi in modeller["ekstra"]:
            try:
                coklu_sonuc[model_adi] = _ek_model_tahmin_et(modeller["ekstra"][model_adi], model_adi, ham_tablo)
            except Exception:
                pass

    # 5. Her etkenin israfa net kg katkısını (yerel XAI) hesapla.
    xai = _yerel_xai_hesapla(
        modeller["regresor"], ham_tablo, tahmini_israf,
        beklenen_talep, planlanan_fazlalik, cuma_mi, etkinlik_degeri, secili_hava,
    )

    # 6. Tüm analiz sonuçlarını tek sözlükte topla.
    return {
        "israf": tahmini_israf,
        "p50": p50_israf,
        "p90": p90_israf,
        "neden": tahmini_neden,
        "olasilik": dict(zip(siniflar, olasiliklar)),
        "siniflar": siniflar,
        "olasilik_dizisi": olasiliklar,
        "xai": xai,
        "coklu": coklu_sonuc,
    }


def _ek_model_tahmin_et(model_paketi: dict, model_adi: str, ham_tablo: pd.DataFrame) -> float:
    """HistGradientBoosting, XGBoost veya CatBoost modeliyle tek satır tahmin yapar."""
    x = ham_tablo[ISRAF_OZNITELIKLERI].copy()

    # HGB yerel pandas Categorical formatını alır.
    if model_adi == "HistGradientBoosting":
        return max(0.0, float(model_paketi["reg"].predict(model_verisine_cevir(x))[0]))

    # CatBoost kategorik sütunları metin olarak alır.
    if model_adi == "CatBoost":
        for sutun in KATEGORIK_SUTUNLAR:
            x[sutun] = x[sutun].astype(str)
        return max(0.0, float(model_paketi["reg"].predict(x)[0]))

    # XGBoost için kategorik sütunları sayısal kodla.
    x[KATEGORIK_SUTUNLAR] = model_paketi["encoder"].transform(x[KATEGORIK_SUTUNLAR])
    return max(0.0, float(model_paketi["reg"].predict(x.astype(float))[0]))


def _yerel_xai_hesapla(
    regresor,
    ham_tablo: pd.DataFrame,
    tahmini_israf: float,
    beklenen_talep: float,
    planlanan_fazlalik: float,
    cuma_mi: int,
    etkinlik_degeri: str,
    secili_hava: str,
) -> dict[str, float]:
    """Aktif etkenleri tek tek nötrleyip israfa kg etkisini ölçer."""
    # Yalnızca aktif olan koşullar için karşı-olgu senaryosu ekle.
    karsi_olgular = {}
    if planlanan_fazlalik > 0:
        karsi_olgular["Planlanan üretimin talebi aşan kısmı"] = dict(
            Purchase_Quantity=float(beklenen_talep), Planned_Surplus=0.0, Order_Cover=1.0
        )
    if cuma_mi:
        karsi_olgular["Cuma günü"] = dict(Is_Friday=0)
    if etkinlik_degeri != "No":
        karsi_olgular["Kampüs etkinliği"] = dict(Campus_Event="No")
    if secili_hava != "Cloudy":
        karsi_olgular["Hava durumu"] = dict(Weather="Cloudy")

    # Her senaryo için tahmin farkını (mevcut - nötr) hesapla.
    etkiler = {}
    for etiket, degisiklikler in karsi_olgular.items():
        senaryo = ham_tablo[ISRAF_OZNITELIKLERI].copy()
        for sutun, deger in degisiklikler.items():
            senaryo[sutun] = deger
        senaryo_tahmini = float(regresor.predict(senaryo)[0])
        etkiler[etiket] = tahmini_israf - senaryo_tahmini
    return etkiler


def model_verisine_cevir(ham_tablo: pd.DataFrame) -> pd.DataFrame:
    """Kategorik sütunları sabit kategori sırasına çevirir."""
    cikti = ham_tablo.copy()
    for sutun, kategoriler in KATEGORI_DEGERLERI.items():
        if sutun in cikti.columns:
            cikti[sutun] = pd.Categorical(cikti[sutun], categories=kategoriler)
    return cikti


def maliyet_simulasyonu_yap(
    ort_talep: float,
    fazla_maliyet: float,
    eksik_maliyet: float,
) -> tuple[pd.DataFrame, float]:
    """1.000 rastgele talep senaryosuyla optimum üretim miktarını bulur."""
    # Talep çevresinde %12 sapmalı 1.000 rastgele senaryo üret (0.5% adımlı yüksek çözünürlük).
    standart_sapma = ort_talep * 0.12
    miktarlar = np.linspace(ort_talep * 0.7, ort_talep * 1.4, 141)
    uretec = np.random.default_rng(42)
    ornek_talepler = np.clip(uretec.normal(ort_talep, standart_sapma, 1000), 0, None)

    # Her üretim miktarı için ortalama fazla, eksik ve toplam maliyeti hesapla.
    fazla_kayiplar = np.maximum(0.0, miktarlar[:, None] - ornek_talepler[None, :]).mean(axis=1) * fazla_maliyet
    eksik_kayiplar = np.maximum(0.0, ornek_talepler[None, :] - miktarlar[:, None]).mean(axis=1) * eksik_maliyet
    beklenen_maliyetler = fazla_kayiplar + eksik_kayiplar

    # Toplam maliyeti en küçük yapan miktarı seç ve grafik tablosunu oluştur.
    en_iyi_miktar = float(miktarlar[int(np.argmin(beklenen_maliyetler))])
    maliyet_tablosu = pd.DataFrame({
        "Üretim miktarı (kg)": miktarlar,
        "Toplam beklenen maliyet": beklenen_maliyetler,
        "Fazla üretim kaybı": fazla_kayiplar,
        "Eksik üretim kaybı": eksik_kayiplar,
    })
    return maliyet_tablosu, en_iyi_miktar


@st.cache_data
def genel_onem_hesapla(_zaman_ozeti: tuple[float, ...]) -> dict[str, float] | None:
    """Test dönemi (Ekim-Aralık) üzerinde değişkenlerin permütasyon önemini hesaplar."""
    veri = veri_setini_yukle()
    modeller = modelleri_yukle(_zaman_ozeti)
    if veri is None or not modeller["yuklendi"]:
        return None

    # Eksik talep satırlarını ayıkla, test dilimini al ve permütasyon önemini çalıştır.
    temiz = veri.dropna(subset=["Daily_Demand", "Planned_Surplus", "Order_Cover"])
    test_verisi = temiz[temiz["Date"].dt.month >= 10]
    X = test_verisi[ISRAF_OZNITELIKLERI]
    y = test_verisi["Waste_Quantity"].values
    sonuc = permutation_importance(
        modeller["regresor"], X, y, n_repeats=8, random_state=42,
        scoring="neg_mean_absolute_error",
    )

    # İlişkili sütunları grupla ve toplamı %100'e normalize et.
    onemler = dict(zip(ISRAF_OZNITELIKLERI, sonuc.importances_mean))
    gruplanmis = {grup: max(0.0, sum(onemler[s] for s in sutunlar)) for grup, sutunlar in OZNITELIK_GRUPLARI.items()}
    toplam = sum(gruplanmis.values()) or 1.0
    return {grup: deger / toplam * 100 for grup, deger in gruplanmis.items()}
