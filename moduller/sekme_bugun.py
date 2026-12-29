"""
Bugün sekmesi.
Günlük koşulları alır, üretim önerisini gösterir ve israf analizini çizer.
"""
import datetime
import pandas as pd
import streamlit as st

import tema
from moduller.analiz import (
    gunluk_talep_tahmin_et,
    israf_analizi_calistir,
    maliyet_simulasyonu_yap,
)
from moduller.ayarlar import (
    HAVA_TR,
    KATEGORI_TR,
    KURTARMA_KATALOGU,
    NEDEN_TR,
    TR_HAVA,
    TR_KATEGORI,
)


def bugun_sekmesini_ciz(modeller: dict, aktif_tema: dict) -> float:
    """Bugün sekmesini çizer ve Maliyet sekmesi için beklenen talebi döndürür."""
    # 1. Model dosyaları eksikse kullanıcıya uyarı göster.
    if not modeller["yuklendi"]:
        tema.bildirim_ciz(
            f"<strong>Üretim modelleri yüklenemedi.</strong> {modeller.get('hata', '')}<br>"
            "Modelleri oluşturmak için terminalde <code>python scripts/model_egit_uretim.py</code> "
            "komutunu çalıştırıp sayfayı yenileyin.",
            ton="risk",
        )

    # 2. Sol sütunda günün koşulları formunu çiz.
    sol_sutun, sag_sutun = st.columns([1.1, 1.35], gap="large")
    with sol_sutun:
        durum = _kosullar_kartini_ciz(modeller)

    # 3. Önceki tahminin güncel girdilerle eşleşip eşleşmediğini kontrol et.
    son_tahmin = st.session_state.get("son_tahmin")
    guncel_mi = son_tahmin is not None and son_tahmin.get("imza") == durum["imza"]
    eski_mi = son_tahmin is not None and son_tahmin.get("imza") != durum["imza"]

    # 4. Sağ sütunda üretim özet kartını ve hesapla düğmesini çiz.
    with sag_sutun:
        hesapla_basildi = _ozet_kartini_ciz(
            durum, modeller["yuklendi"], son_tahmin["israf"] if guncel_mi else None, aktif_tema
        )

    # 5. Düğmeye basıldıysa tahmini hesapla ve sayfayı yenile.
    if hesapla_basildi and modeller["yuklendi"]:
        _tahmini_calistir(modeller, durum)

    # 6. Girdiler son tahminden sonra değiştiyse yeniden hesaplama uyarısı ver.
    if eski_mi:
        tema.bildirim_ciz(
            "<strong>Girdiler değişti, yeniden hesapla.</strong> "
            "Güncel tarih, menü veya miktar için yukarıdaki <em>İsraf ve riski hesapla</em> düğmesine basın.",
            ton="risk",
        )

    # 7. Tahmin güncelse KPI kartlarını, grafikleri ve kurtarma önerilerini göster.
    if guncel_mi:
        _tahmin_sonuclarini_ciz(st.session_state["son_tahmin"], aktif_tema)

    return float(durum["beklenen_talep"])


def _kosullar_kartini_ciz(modeller: dict) -> dict:
    """Sol kart: menü, tarih, etkinlik, hava ve miktar girdilerini toplar."""
    with st.container(border=True):
        tema.ust_etiket_ciz("Günün koşulları")

        # 1. Menü kategorisi ve tarih seçicileri.
        s1_sol, s1_sag = st.columns([1.45, 0.95])
        secili_kategori_tr = s1_sol.selectbox("Menü kategorisi", list(KATEGORI_TR.values()), index=0)
        secili_kategori = TR_KATEGORI[secili_kategori_tr]
        secili_tarih = s1_sag.date_input("Planlama tarihi", datetime.date.today())

        # 2. Kampüs etkinliği ve hava durumu seçicileri.
        s2_sol, s2_sag = st.columns([1.45, 0.95])
        secili_etkinlik = s2_sol.selectbox("Kampüs durumu", ["Normal gün", "Etkinlik / sınav haftası / şenlik"], index=0)
        etkinlik_degeri = "Yes" if secili_etkinlik.startswith("Etkinlik") else "No"
        secili_hava_tr = s2_sag.selectbox("Hava durumu", list(HAVA_TR.values()), index=0)
        secili_hava = TR_HAVA[secili_hava_tr]

        # 3. Seçili tarihten takvim özniteliklerini çıkar.
        haftanin_gunu = secili_tarih.weekday()
        takvim = {
            "haftanin_gunu": int(haftanin_gunu),
            "ay": int(secili_tarih.month),
            "hafta_sonu_mu": int(haftanin_gunu >= 5),
            "cuma_mi": int(haftanin_gunu == 4),
        }

        # 4. Otomatik talep tahmini ve Maliyet sekmesindeki birim maliyetlerle Newsvendor önerisini hesapla.
        otomatik_talep = gunluk_talep_tahmin_et(modeller, secili_kategori, etkinlik_degeri, secili_hava, takvim)
        fazla_maliyet = float(st.session_state.get("fazla_maliyet", 35.0))
        eksik_maliyet = float(st.session_state.get("eksik_maliyet", 75.0))
        _, onerilen_uretim = maliyet_simulasyonu_yap(otomatik_talep, fazla_maliyet, eksik_maliyet)
        emniyet_yuzde = (onerilen_uretim / max(otomatik_talep, 0.001) - 1.0) * 100.0

        # 5. Koşullar veya birim maliyetler değiştiğinde sayısal kutuları güncelle.
        kosul_anahtari = (
            str(secili_tarih), secili_kategori, secili_hava, etkinlik_degeri,
            round(fazla_maliyet, 2), round(eksik_maliyet, 2),
        )
        if st.session_state.get("son_kosul_anahtari") != kosul_anahtari or st.session_state.pop("onerilen_sifirla", False):
            st.session_state["girdi_talep"] = float(round(otomatik_talep, 1))
            st.session_state["girdi_uretim"] = float(round(onerilen_uretim, 1))
            st.session_state["son_kosul_anahtari"] = kosul_anahtari

        # 6. Ana düzenlenebilir girdi olarak planlanan üretim miktarını çiz.
        uretim_miktari = st.number_input(
            f"Planlanan üretim (kg) · öneri: {onerilen_uretim:.1f} kg",
            min_value=1.0,
            step=1.0,
            key="girdi_uretim",
            help="Yapay zeka önerisi otomatik doldurulur; kazan kapasitenize veya senaryonuza göre değiştirebilirsiniz.",
        )

        # 7. İstisna durumlar için beklenen talebi açılır alan içine al (varsayılan kapalı).
        with st.expander(f"Özel durum: tahmini talebi elle düzenle ({otomatik_talep:.1f} kg)"):
            beklenen_talep = st.number_input(
                "Beklenen talep (kg)",
                min_value=1.0,
                step=1.0,
                key="girdi_talep",
                help="Ani misafir grubu veya ders iptali gibi modelin bilmediği istisnalarda kullanın.",
            )

        # 8. Kart altına gün tipi ve hava durumu notunu ekle.
        takvim_notu = (
            "Cuma · öğleden sonra erken ayrılış eğilimi" if takvim["cuma_mi"]
            else "Hafta sonu · düşük kampüs yoğunluğu" if takvim["hafta_sonu_mu"]
            else "Hafta içi · standart gün"
        )
        tema.takvim_bilgisi_ciz(takvim_notu, secili_tarih.strftime("%d.%m.%Y"), secili_hava)

    # Fazlalık, karşılama oranı ve girdi imzasını hesaplayıp döndür.
    planlanan_fazlalik = uretim_miktari - beklenen_talep
    karsilama_orani = uretim_miktari / max(beklenen_talep, 0.001)
    return {
        "secili_tarih": secili_tarih,
        "secili_kategori": secili_kategori,
        "secili_hava": secili_hava,
        "etkinlik_degeri": etkinlik_degeri,
        "takvim": takvim,
        "otomatik_talep": otomatik_talep,
        "onerilen_uretim": onerilen_uretim,
        "emniyet_yuzde": emniyet_yuzde,
        "beklenen_talep": beklenen_talep,
        "uretim_miktari": uretim_miktari,
        "planlanan_fazlalik": planlanan_fazlalik,
        "karsilama_orani": karsilama_orani,
        "imza": (
            str(secili_tarih), secili_kategori, secili_hava, etkinlik_degeri,
            round(float(beklenen_talep), 2), round(float(uretim_miktari), 2),
        ),
    }


def _ozet_kartini_ciz(
    durum: dict,
    modeller_yuklu: bool,
    cubuk_israfi: float | None,
    aktif_tema: dict,
) -> bool:
    """Sağ kart: ana üretim özetini ve hesapla/sıfırla düğmelerini çizer."""
    with st.container(border=True):
        # Kullanıcının önerilen miktarı elle değiştirip değiştirmediğini kontrol et.
        elle_girildi = (
            abs(durum["uretim_miktari"] - round(durum["onerilen_uretim"], 1)) > 0.05
            or abs(durum["beklenen_talep"] - round(durum["otomatik_talep"], 1)) > 0.05
        )
        tema.ana_ozet_ciz(
            durum["uretim_miktari"], durum["beklenen_talep"], durum["planlanan_fazlalik"],
            durum["karsilama_orani"], elle_girildi, cubuk_israfi, aktif_tema,
            durum["secili_kategori"], durum["emniyet_yuzde"], durum["onerilen_uretim"],
        )
        tema.bosluk_ekle(14)

        # Elle değişiklik varsa 'Öneriye dön' düğmesini de göster.
        if elle_girildi:
            dugme_sol, dugme_sag = st.columns([2.4, 1])
            hesapla_basildi = dugme_sol.button(
                "İsraf ve riski hesapla", type="primary",
                use_container_width=True, disabled=not modeller_yuklu,
            )
            if dugme_sag.button("Öneriye dön", use_container_width=True):
                st.session_state["onerilen_sifirla"] = True
                st.rerun()
            return hesapla_basildi

        return st.button(
            "İsraf ve riski hesapla", type="primary",
            use_container_width=True, disabled=not modeller_yuklu,
        )


def _tahmini_calistir(modeller: dict, durum: dict):
    """Form verisinden model girdisi kurar, analizi çalıştırıp oturuma kaydeder."""
    takvim = durum["takvim"]
    ham_tablo = pd.DataFrame([{
        "Food_Category": durum["secili_kategori"],
        "Campus_Event": durum["etkinlik_degeri"],
        "Weather": durum["secili_hava"],
        "Purchase_Quantity": float(durum["uretim_miktari"]),
        "Daily_Demand": float(durum["beklenen_talep"]),
        "Planned_Surplus": float(durum["planlanan_fazlalik"]),
        "Order_Cover": float(durum["karsilama_orani"]),
        "DayOfWeek": takvim["haftanin_gunu"],
        "Month": takvim["ay"],
        "IsWeekend": takvim["hafta_sonu_mu"],
        "Is_Friday": takvim["cuma_mi"],
    }])
    try:
        sonuc = israf_analizi_calistir(
            modeller, ham_tablo, durum["beklenen_talep"], durum["planlanan_fazlalik"],
            takvim["cuma_mi"], durum["etkinlik_degeri"], durum["secili_hava"],
        )
        # Sonuca imza ve temel özet bilgilerini ekleyip oturuma yaz.
        sonuc.update({
            "imza": durum["imza"],
            "talep": durum["beklenen_talep"],
            "uretim": durum["uretim_miktari"],
            "kategori": durum["secili_kategori"],
        })
        st.session_state["son_tahmin"] = sonuc
        st.rerun()
    except Exception as hata:
        st.error(f"Tahmin sırasında hata oluştu: {hata}")


def _tahmin_sonuclarini_ciz(sonuc: dict, aktif_tema: dict):
    """KPI kartları, XAI ve neden grafikleri ile kurtarma önerilerini çizer."""
    st.markdown("---")

    # 1. Dört ana metrik kartı (israf, P50, P90, ana neden).
    k1, k2, k3, k4 = st.columns(4, gap="medium")
    oran = (sonuc["israf"] / sonuc["uretim"] * 100) if sonuc["uretim"] > 0 else 0.0
    risk_tonu = "vurgu" if oran <= 5.0 else "risk"
    tema.metrik_karti_ciz(
        k1, "Tahmini israf", f"{sonuc['israf']:.1f} kg", f"Üretimin %{oran:.1f}'i",
        ton=risk_tonu, gecikme=0, cubuk_yuzdesi=min(100.0, oran * 5.0), cubuk_tonu=risk_tonu,
    )
    tema.metrik_karti_ciz(k2, "Medyan sınır (P50)", f"{sonuc['p50']:.1f} kg", "%50 olasılıkla aşılmaz", gecikme=1)
    tema.metrik_karti_ciz(k3, "Üst tavan (P90)", f"{sonuc['p90']:.1f} kg", "En olumsuz gün tavanı", gecikme=2)
    olasilik_yuzde = sonuc["olasilik"].get(sonuc["neden"], 0) * 100
    tema.metrik_karti_ciz(
        k4, "Ana neden", NEDEN_TR.get(sonuc["neden"], sonuc["neden"]),
        f"Olasılık %{olasilik_yuzde:.1f}", ton="vurgu" if sonuc["neden"] == "No Waste" else "", gecikme=3,
    )

    # 2. Yerel XAI etki grafiği ve neden olasılık grafiği.
    tema.bosluk_ekle(20)
    g_sol, g_sag = st.columns([1.35, 1.0], gap="large")
    with g_sol:
        with st.container(border=True):
            tema.kart_basligi_ciz("Tahmini neler etkiledi?", "Her etkenin israfa kg cinsinden net katkısı", ikon="kivilcim")
            tema.xai_etki_grafigi_ciz(sonuc["xai"], aktif_tema)
    with g_sag:
        with st.container(border=True):
            tema.kart_basligi_ciz("Neden olasılıkları", "Sınıflandırma modelinin sınıf dağılımı", ikon="grafik")
            tema.neden_olasilik_grafigi_ciz(sonuc["siniflar"], sonuc["olasilik_dizisi"], NEDEN_TR, aktif_tema)

    # 3. Özet değerlendirme kutusu ve hesaplama yöntemi açıklaması.
    tema.bildirim_ciz(
        f"<strong>Özet:</strong> {sonuc['talep']:.1f} kg beklenen talep ve {sonuc['uretim']:.1f} kg üretim planıyla "
        f"yaklaşık <strong>{sonuc['israf']:.1f} kg</strong> israf öngörülüyor. "
        f"Değerlendirme planı için ön taahhüt <strong>{sonuc['p50']:.1f} kg</strong>, "
        f"üst rezerv tavanı <strong>{sonuc['p90']:.1f} kg</strong> olarak ayrılabilir.",
        ton="vurgu",
    )

    with st.expander("Nasıl hesaplandı?"):
        fazla_m = float(st.session_state.get("fazla_maliyet", 35.0))
        eksik_m = float(st.session_state.get("eksik_maliyet", 75.0))
        kritik_oran = eksik_m / (eksik_m + fazla_m) * 100.0
        st.markdown(
            f"- **Önerilen üretim:** Maliyet sekmesindeki birim maliyetlere göre (eksik {eksik_m:.0f} ₺/kg, "
            f"fazla {fazla_m:.0f} ₺/kg) %{kritik_oran:.1f} kritik hizmet hedefiyle 1.000 senaryolu Newsvendor "
            "simülasyonu çalıştırılır ve beklenen maliyeti en düşük yapan miktar önerilir.\n"
            "- **Tahmini neler etkiledi?:** Her girdi tek tek nötr referans değerine (bulutlu hava, normal gün, "
            "üretim = talep) çekilir ve model çıktısındaki kg değişimi ölçülür. "
            "Kırmızı çubuklar israfı artıran, yeşil çubuklar azaltan etkileri gösterir.\n"
            "- **P50 ve P90:** Kantil regresyon modelleriyle medyan ve en olumsuz gün üst sınırı ayrı ayrı hesaplanır."
        )

    # 4. Seçili menü için EPA gıda kurtarma önerileri listesi.
    tema.bosluk_ekle(8)
    kategori_etiketi = KATEGORI_TR.get(sonuc["kategori"], sonuc["kategori"])
    with st.container(border=True):
        tema.kart_basligi_ciz(
            f"Artan yemek için öneriler · {kategori_etiketi}",
            "EPA gıda kurtarma hiyerarşisine göre seçili menü için uygulanabilir adımlar",
            ikon="yaprak",
        )
        oneriler = [oge for oge in KURTARMA_KATALOGU if sonuc["kategori"] in oge["kategoriler"]]
        tema.kurtarma_listesi_ciz(oneriler, sonuc["israf"])
