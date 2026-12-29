"""
Maliyet sekmesi.
Birim maliyetlere göre Monte Carlo Newsvendor simülasyonunu çizer.
"""
import streamlit as st

import tema
from moduller.analiz import maliyet_simulasyonu_yap


def maliyet_sekmesini_ciz(beklenen_talep: float, aktif_tema: dict):
    """Maliyet optimizasyonu sekmesini sırayla çizer."""
    # 1. Fazla ve eksik üretim birim maliyetlerini al.
    fazla_maliyet, eksik_maliyet = _maliyet_girdilerini_ciz()

    # 2. 1.000 senaryolu maliyet eğrisini ve optimum miktarı hesapla.
    ort_talep = float(beklenen_talep)
    maliyet_tablosu, en_iyi_miktar = maliyet_simulasyonu_yap(ort_talep, fazla_maliyet, eksik_maliyet)

    # 3. Maliyet eğrisi grafiğini çiz.
    tema.bosluk_ekle(16)
    with st.container(border=True):
        tema.kart_basligi_ciz(
            f"Beklenen günlük maliyet eğrisi · optimum {en_iyi_miktar:.1f} kg",
            f"{ort_talep:.1f} kg beklenen talep çevresinde 1.000 senaryolu simülasyon",
            ikon="egilim",
        )
        tema.maliyet_egrisi_ciz(maliyet_tablosu, en_iyi_miktar, ort_talep, aktif_tema)

    # 4. Sonuç özetini ve yöntem açıklamasını göster.
    tema.bildirim_ciz(_maliyet_ozeti_olustur(ort_talep, en_iyi_miktar, fazla_maliyet, eksik_maliyet), ton="vurgu")

    with st.expander("Nasıl hesaplandı?"):
        st.markdown(
            "- **Fazla üretim maliyeti:** Pişip artan 1 kg yemeğin hammadde ve bertaraf bedelidir.\n"
            "- **Eksik üretim maliyeti:** Yemek erken bittiğinde oluşan öğrenci memnuniyetsizliği ve acil ikame maliyetidir.\n"
            "- **Simülasyon:** Beklenen talep çevresinde %12 standart sapma ile 1.000 rastgele talep senaryosu üretilir "
            "(Newsvendor modeli) ve toplam beklenen maliyeti en küçük yapan üretim miktarı seçilir."
        )


def _maliyet_girdilerini_ciz() -> tuple[float, float]:
    """Birim maliyet kutularını ve kritik hizmet oranını çizer."""
    with st.container(border=True):
        tema.kart_basligi_ciz(
            "Birim maliyet parametreleri",
            "Fazla üretim ve eksik üretim maliyetine göre optimum miktar",
            ikon="ayarlar",
        )
        g1, g2, g3 = st.columns(3, gap="large")
        fazla_maliyet = g1.number_input(
            "Fazla üretim maliyeti (₺/kg)", min_value=1.0, value=35.0, step=1.0, key="fazla_maliyet",
        )
        eksik_maliyet = g2.number_input(
            "Eksik üretim maliyeti (₺/kg)", min_value=1.0, value=75.0, step=1.0, key="eksik_maliyet",
        )
        # Kritik oran = eksik / (eksik + fazla).
        with g3:
            tema.kritik_oran_ciz(eksik_maliyet / (eksik_maliyet + fazla_maliyet))
    return float(fazla_maliyet), float(eksik_maliyet)


def _maliyet_ozeti_olustur(
    ort_talep: float,
    en_iyi_miktar: float,
    fazla_maliyet: float,
    eksik_maliyet: float,
) -> str:
    """Maliyet karşılaştırmasına göre kısa özet cümlesi üretir."""
    if eksik_maliyet > fazla_maliyet:
        return (
            f"Eksik üretim ({eksik_maliyet:.0f} ₺/kg) fazla üretimden ({fazla_maliyet:.0f} ₺/kg) daha maliyetli olduğu için "
            f"{ort_talep:.1f} kg beklenen talep yerine emniyet payıyla <strong>{en_iyi_miktar:.1f} kg</strong> üretmek en düşük maliyeti verir."
        )
    if fazla_maliyet > eksik_maliyet:
        return (
            f"Fazla üretim ({fazla_maliyet:.0f} ₺/kg) eksik üretimden ({eksik_maliyet:.0f} ₺/kg) daha maliyetli olduğu için "
            f"temkinli davranıp <strong>{en_iyi_miktar:.1f} kg</strong> üretmek en düşük maliyeti verir."
        )
    return (
        f"İki birim maliyet eşit ({fazla_maliyet:.0f} ₺/kg); ortalama talep düzeyinde <strong>{en_iyi_miktar:.1f} kg</strong> üretim dengeyi sağlar."
    )
