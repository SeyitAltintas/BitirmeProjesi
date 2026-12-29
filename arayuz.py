"""
Ana giriş dosyası.
Streamlit arayüzünü başlatır ve 3 sekmeyi sırayla çizer.
"""
import os
import sys
import warnings

# Gereksiz kütüphane uyarılarını gizle.
warnings.filterwarnings("ignore")

# Dosya doğrudan python ile açılırsa Streamlit üzerinden yeniden başlat.
if __name__ == "__main__" and not os.environ.get("STREAMLIT_RUNNING"):
    try:
        from streamlit.web import cli as stcli
        os.environ["STREAMLIT_RUNNING"] = "1"
        sys.argv = ["streamlit", "run", os.path.abspath(__file__)]
        sys.exit(stcli.main())
    except Exception:
        pass

# Arayüz, tema, veri yükleme ve sekme modüllerini içe aktar.
import streamlit as st
import tema
from moduller.sekme_bugun import bugun_sekmesini_ciz
from moduller.sekme_maliyet import maliyet_sekmesini_ciz
from moduller.sekme_model import model_sekmesini_ciz
from moduller.veri_yukleyici import (
    model_degisiklik_zamanlarini_al,
    modelleri_yukle,
    veri_setini_yukle,
)


def baslat():
    """Uygulamanın ana çalışma akışını sırayla yürütür."""
    # 1. Sayfa ayarını, tema seçiciyi ve CSS stillerini yükle.
    aktif_tema = tema.sayfa_ve_temayi_kur()

    # 2. Eğitilmiş modelleri ve geçmiş veri setini belleğe al.
    modeller = modelleri_yukle(model_degisiklik_zamanlarini_al())
    veri_seti = veri_setini_yukle()

    # 3. Üç ana sekmeyi oluştur.
    sekme_bugun, sekme_maliyet, sekme_model = st.tabs(["Bugün", "Maliyet", "Model"])

    # 4. Bugün sekmesini çiz ve seçili talebi al.
    with sekme_bugun:
        beklenen_talep = bugun_sekmesini_ciz(modeller, aktif_tema)

    # 5. Maliyet sekmesini beklenen talep ile çiz.
    with sekme_maliyet:
        maliyet_sekmesini_ciz(beklenen_talep, aktif_tema)

    # 6. Model başarım ve karşılaştırma sekmesini çiz.
    with sekme_model:
        model_sekmesini_ciz(veri_seti, aktif_tema)


# Uygulamayı başlat.
baslat()
