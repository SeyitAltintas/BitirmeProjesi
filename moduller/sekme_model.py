"""
Model sekmesi.
Başarım metriklerini, çoklu model kıyasını ve veri analizlerini çizer.
"""
import os
import pandas as pd
import streamlit as st

import tema
from moduller.analiz import genel_onem_hesapla
from moduller.ayarlar import KARSILASTIRMA_DIZINI, NEDEN_TR
from moduller.veri_yukleyici import csv_yukle, model_degisiklik_zamanlarini_al


def model_sekmesini_ciz(veri_seti: pd.DataFrame | None, aktif_tema: dict):
    """Model başarım ve karşılaştırma sekmesini sırayla çizer."""
    # 1. Karşılaştırma CSV tablolarını yükle.
    israf_karsilastirma = csv_yukle(os.path.join(KARSILASTIRMA_DIZINI, "model_karsilastirma.csv"))
    talep_karsilastirma = csv_yukle(os.path.join(KARSILASTIRMA_DIZINI, "talep_model_karsilastirma.csv"))

    # 2. Üst metrik kartlarını ve son girdi için 4 model kıyasını çiz.
    _genel_metrikleri_ciz(veri_seti, israf_karsilastirma)
    tema.bosluk_ekle(20)
    _coklu_model_kartini_ciz(aktif_tema)

    # 3. Detaylı analiz açılır bölümlerini sırayla çiz.
    tema.bosluk_ekle(12)
    _veri_seti_bolumunu_ciz(veri_seti, aktif_tema)
    _onem_bolumunu_ciz(aktif_tema, israf_karsilastirma)
    _karsilastirma_bolumunu_ciz("Talep modelleri karşılaştırması", talep_karsilastirma, aktif_tema)
    _karsilastirma_bolumunu_ciz(
        "İsraf modelleri karşılaştırması",
        israf_karsilastirma,
        aktif_tema,
        aciklama=(
            "Noktasal israf tahmininde en yüksek başarıyı veren Random Forest üretim regresörü olarak, "
            "P50/P90 kantil risk tavanlarını yerel destekleyen HistGradientBoosting ise kantil ve sınıflandırma modeli olarak kullanılmaktadır."
        ),
    )

    # 4. Önbelleği temizleyip modelleri yeniden yükleme düğmesi.
    tema.bosluk_ekle(12)
    if st.button("Modelleri ve veriyi yeniden yükle"):
        st.cache_resource.clear()
        st.cache_data.clear()
        st.rerun()


def _genel_metrikleri_ciz(veri_seti: pd.DataFrame | None, karsilastirma_tablosu: pd.DataFrame | None):
    """Üstteki 3 özet kartı (veri sayısı, MAE, R²) çizer."""
    if veri_seti is not None:
        toplam_gun_metni = f"{len(veri_seti):,} gün".replace(",", ".")
        temiz_sayisi = len(veri_seti.dropna(subset=["Daily_Demand", "Planned_Surplus", "Order_Cover"]))
        eksik_sayisi = len(veri_seti) - temiz_sayisi
        veri_notu = f"{temiz_sayisi:,} temiz kayıt · {eksik_sayisi} eksik elendi".replace(",", ".")
    else:
        toplam_gun_metni = "Veri yok"
        veri_notu = "Üniversite yemekhanesi kayıtları"

    mae_metni, r2_metni = "0.92 kg", "0.88"
    # CSV mevcutsa üretim regresörünün güncel MAE ve R² değerlerini oku.
    if karsilastirma_tablosu is not None:
        uretim_satirlari = karsilastirma_tablosu[karsilastirma_tablosu["Model"].str.contains("Üretim", case=False, na=False)]
        if not uretim_satirlari.empty:
            mae_metni = f"{float(uretim_satirlari.iloc[0]['MAE (kg)']):.2f} kg"
            r2_metni = f"{float(uretim_satirlari.iloc[0]['R² Skoru']):.2f}"

    s1, s2, s3 = st.columns(3, gap="medium")
    tema.metrik_karti_ciz(s1, "Veri havuzu", toplam_gun_metni, veri_notu)
    tema.metrik_karti_ciz(s2, "Ortalama hata (MAE)", mae_metni, "Ekim–Aralık zaman bazlı test", ton="vurgu")
    tema.metrik_karti_ciz(s3, "Açıklanan varyans (R²)", r2_metni, "İsraf tahmin modeli başarımı")


def _coklu_model_kartini_ciz(aktif_tema: dict):
    """Son tahmin için 4 algoritmanın israf çıktılarını kıyaslar."""
    with st.container(border=True):
        tema.kart_basligi_ciz(
            "Son girdi için farklı modellerin israf tahmini",
            "Aynı mutfak koşulları için dört farklı algoritmanın ürettiği sonuçlar",
            ikon="katmanlar",
        )
        son_tahmin = st.session_state.get("son_tahmin")
        if son_tahmin and "coklu" in son_tahmin:
            tema.coklu_model_grafigi_ciz(son_tahmin["coklu"], aktif_tema)
        else:
            tema.bildirim_ciz(
                "Henüz tahmin çalıştırılmadı. <strong>Bugün</strong> sekmesinde bir analiz çalıştırdığınızda "
                "dört modelin aynı girdi için tahminleri burada karşılaştırılır."
            )


def _veri_seti_bolumunu_ciz(veri_seti: pd.DataFrame | None, aktif_tema: dict):
    """Veri seti özet kartlarını, histogramı ve neden dağılımını çizer."""
    with st.expander("Veri seti dağılımı ve israf nedenleri"):
        if veri_seti is None:
            tema.bildirim_ciz(
                "Veri seti bulunamadı. <code>data/yemekhane_oznitelikler.csv</code> dosyasının mevcut olduğundan emin olun.",
                ton="risk",
            )
            return

        # Sıfır israf oranı ve ortalama günlük israf kartları.
        d1, d2 = st.columns(2, gap="medium")
        tema.metrik_karti_ciz(
            d1, "Sıfır israf oranı", f"%{(veri_seti['Waste_Quantity'] == 0).mean() * 100:.1f}",
            "Atıksız kapanan günler",
        )
        tema.metrik_karti_ciz(
            d2, "Ortalama günlük israf", f"{veri_seti['Waste_Quantity'].mean():.2f} kg",
            "Tüm menüler ortalaması",
        )

        # İsraf miktarı ve neden dağılımı grafikleri.
        g1, g2 = st.columns(2, gap="large")
        with g1:
            tema.israf_dagilim_grafigi_ciz(veri_seti, aktif_tema)
        with g2:
            tema.israf_nedenleri_grafigi_ciz(veri_seti, NEDEN_TR, aktif_tema)


def _onem_bolumunu_ciz(aktif_tema: dict, karsilastirma_tablosu: pd.DataFrame | None):
    """Permütasyon önemi grafiğini ve referans karşılaştırma tablosunu çizer."""
    with st.expander("Hangi değişkenler belirleyici? (Permütasyon önemi ve referans karşılaştırma)"):
        genel_onem = genel_onem_hesapla(model_degisiklik_zamanlarini_al())
        if genel_onem:
            tema.oznitelik_onem_grafigi_ciz(genel_onem, aktif_tema)
            st.caption(
                "Her değişkenin değerleri test döneminde karıştırıldığında ortalama hatanın (MAE) ne kadar "
                "bozulduğu ölçülür; toplam %100'e normalize edilmiştir."
            )
        else:
            tema.bildirim_ciz("Permütasyon önemi için hem veri seti hem de üretim modeli gereklidir.")

        # Üretim regresörünün ve HGB kantil modelinin güncel metriklerini CSV'den oku.
        uretim_mae, uretim_r2, hgb_p90 = 0.92, 0.88, "%86.3"
        if karsilastirma_tablosu is not None:
            u_satir = karsilastirma_tablosu[karsilastirma_tablosu["Model"].str.contains("Üretim", case=False, na=False)]
            if not u_satir.empty:
                uretim_mae = round(float(u_satir.iloc[0]["MAE (kg)"]), 2)
                uretim_r2 = round(float(u_satir.iloc[0]["R² Skoru"]), 2)
            h_satir = karsilastirma_tablosu[karsilastirma_tablosu["Model"].str.contains("HistGradientBoosting", na=False)]
            if not h_satir.empty and str(h_satir.iloc[0]["P90 Kapsama (%)"]).startswith("%"):
                hgb_p90 = str(h_satir.iloc[0]["P90 Kapsama (%)"])

        # Üretim modelini temiz test dönemindeki basit kurallarla kıyaslayan referans tablosu.
        st.markdown("**Referans kurallarla karşılaştırma (zaman bazlı temiz test · 365 gün)**")
        referans_tablo = pd.DataFrame({
            "Yaklaşım": ["Sabit medyan", "Naif fazlalık kuralı", "Random Forest (Üretim) + HGB Kantil"],
            "MAE (kg)": [3.04, 1.10, uretim_mae],
            "R²": [-0.07, 0.83, uretim_r2],
            "P90 kapsama": ["-", "-", hgb_p90],
        })
        tema.tablo_ciz(referans_tablo, dusuk_daha_iyi=("MAE (kg)",), yuksek_daha_iyi=("R²",))


def _karsilastirma_bolumunu_ciz(
    baslik: str,
    tablo: pd.DataFrame | None,
    aktif_tema: dict,
    aciklama: str | None = None,
):
    """Talep veya israf modeli karşılaştırma tablosu ile grafiklerini çizer."""
    with st.expander(baslik):
        if tablo is None:
            tema.bildirim_ciz(
                "Karşılaştırma tablosu bulunamadı. Oluşturmak için "
                "<code>python scripts/model_egit_karsilastir.py</code> komutunu çalıştırın.",
                ton="risk",
            )
            return

        tema.tablo_ciz(tablo, dusuk_daha_iyi=("MAE (kg)", "RMSE (kg)"), yuksek_daha_iyi=("R² Skoru",))
        tema.model_karsilastirma_grafigi_ciz(tablo, aktif_tema)
        if aciklama:
            st.caption(aciklama)
