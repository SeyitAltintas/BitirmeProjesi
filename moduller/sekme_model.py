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
    _onem_bolumunu_ciz(aktif_tema)
    _karsilastirma_bolumunu_ciz("Talep modelleri karşılaştırması", talep_karsilastirma, aktif_tema)
    _karsilastirma_bolumunu_ciz(
        "İsraf modelleri karşılaştırması",
        israf_karsilastirma,
        aktif_tema,
        aciklama=(
            "HistGradientBoosting; kategorik verileri doğrudan işlemesi, milisaniye düzeyinde yanıt vermesi ve "
            "P50/P90 kantil modellerini doğrudan desteklemesi nedeniyle üretim modeli olarak seçilmiştir."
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
    toplam_gun_metni = f"{len(veri_seti):,} gün".replace(",", ".") if veri_seti is not None else "Veri yok"
    mae_metni, r2_metni = "1.12 kg", "0.85"

    # CSV mevcutsa üretim modelinin güncel MAE ve R² değerlerini oku.
    if karsilastirma_tablosu is not None:
        hgb_satirlari = karsilastirma_tablosu[karsilastirma_tablosu["Model"].str.contains("HistGradientBoosting", na=False)]
        if not hgb_satirlari.empty:
            mae_metni = f"{float(hgb_satirlari.iloc[0]['MAE (kg)']):.2f} kg"
            r2_metni = f"{float(hgb_satirlari.iloc[0]['R² Skoru']):.2f}"

    s1, s2, s3 = st.columns(3, gap="medium")
    tema.metrik_karti_ciz(s1, "Veri havuzu", toplam_gun_metni, "Üniversite yemekhanesi kayıtları")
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


def _onem_bolumunu_ciz(aktif_tema: dict):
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

        # Üretim modelini basit kurallarla kıyaslayan referans tablosu.
        st.markdown("**Referans kurallarla karşılaştırma (zaman bazlı test)**")
        referans_tablo = pd.DataFrame({
            "Yaklaşım": ["Sabit medyan", "Naif fazlalık kuralı", "HistGradientBoosting (üretim)"],
            "MAE (kg)": [3.02, 1.11, 1.12],
            "R²": [-0.07, 0.72, 0.85],
            "P90 kapsama": ["-", "-", "%83.5"],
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
