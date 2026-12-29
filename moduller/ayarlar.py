"""
Proje sabitleri, dosya yolları ve Türkçe etiket sözlükleri.
Tüm modüller ve eğitim scriptleri bu dosyadan beslenir.
"""
import os

# ==============================================================================
# 1. DİZİN VE MODEL DOSYA YOLLARI
# ==============================================================================
# Proje kök klasörünü ve alt klasörleri tanımla.
ANA_DIZIN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VERI_DIZINI = os.path.join(ANA_DIZIN, "data")
MODEL_DIZINI = os.path.join(ANA_DIZIN, "models")
KARSILASTIRMA_DIZINI = os.path.join(MODEL_DIZINI, "comparison")

# Ana üretim modellerinin dosya adları.
URETIM_MODEL_DOSYALARI = {
    "talep": "food_demand_model.pkl",
    "regresor": "food_waste_regressor_model.pkl",
    "siniflandirici": "food_waste_classifier_model.pkl",
    "kantiller": "quantile_models.pkl",
}

# Kıyaslama için eğitilen ek modellerin dosya adları.
KARSILASTIRMA_MODEL_DOSYALARI = {
    "RandomForest": "rf_model.pkl",
    "XGBoost": "xgb_model.pkl",
    "CatBoost": "catboost_model.pkl",
}

# ==============================================================================
# 2. MODEL ÖZNİTELİK VE KATEGORİ SABİTLERİ
# ==============================================================================
# Yemekhane işletme türü (veri setiyle uyumlu sabit değer).
ISLETME_TURU = "Cafeteria"

# Kategorik sütunların izin verilen değer listeleri.
KATEGORI_DEGERLERI = {
    "Business_Type": ["Cafeteria", "Cloud Kitchen", "Restaurant", "Supermarket"],
    "Food_Category": ["Bakery", "Dairy", "Fruits", "Meat", "Prepared Food", "Vegetables"],
    "Campus_Event": ["No", "Yes"],
    "Weather": ["Cloudy", "Hot", "Rainy", "Sunny"],
}
KATEGORIK_SUTUNLAR = list(KATEGORI_DEGERLERI.keys())

# Talep tahmin modelinin kullandığı giriş sütunları.
TALEP_OZNITELIKLERI = [
    "Business_Type", "Food_Category", "Campus_Event", "Weather",
    "DayOfWeek", "Month", "IsWeekend", "Is_Friday",
]

# İsraf regresyon ve sınıflandırma modellerinin giriş sütunları.
ISRAF_OZNITELIKLERI = [
    "Business_Type", "Food_Category", "Campus_Event", "Weather",
    "Purchase_Quantity", "Daily_Demand", "Planned_Surplus", "Order_Cover",
    "DayOfWeek", "Month", "IsWeekend", "Is_Friday",
]

# ==============================================================================
# 3. TÜRKÇE ETİKET EŞLEMELERİ
# ==============================================================================
# Menü kategorilerinin arayüzdeki Türkçe adları ve ters sözlüğü.
KATEGORI_TR = {
    "Prepared Food": "Sıcak Yemek / Günün Menüsü",
    "Bakery": "Ekmek & Fırın Ürünleri",
    "Meat": "Et, Tavuk & Balık Menüsü",
    "Dairy": "Süt & Yoğurt / Ayran",
    "Vegetables": "Sebze Yemeği & Salata Barı",
    "Fruits": "Meyve & Tatlı",
}
TR_KATEGORI = {v: k for k, v in KATEGORI_TR.items()}

# Hava durumu değerlerinin Türkçe adları ve ters sözlüğü.
HAVA_TR = {
    "Sunny": "Güneşli",
    "Cloudy": "Bulutlu",
    "Rainy": "Yağmurlu",
    "Hot": "Çok Sıcak",
}
TR_HAVA = {v: k for k, v in HAVA_TR.items()}

# Sınıflandırma modelinin israf nedeni sınıfları için Türkçe karşılıklar.
NEDEN_TR = {
    "No Waste": "İsraf Yok",
    "Overproduction": "Fazla Üretim",
    "Low Demand": "Düşük Talep",
    "Expired": "Bayatlama / SKT",
    "Storage Issue": "Depolama Sorunu",
}

# Permütasyon önemi grafiğinde özniteliklerin gruplanma biçimi.
OZNITELIK_GRUPLARI = {
    "Planlanan fazlalık": ["Planned_Surplus"],
    "Pişirilen miktar": ["Purchase_Quantity"],
    "Öğrenci talebi": ["Daily_Demand"],
    "Sipariş karşılama oranı": ["Order_Cover"],
    "Cuma & takvim": ["Is_Friday", "DayOfWeek", "IsWeekend", "Month"],
    "Kampüs etkinliği": ["Campus_Event"],
    "Hava durumu": ["Weather"],
    "Menü kategorisi": ["Food_Category", "Business_Type"],
}

# ==============================================================================
# 4. EPA GIDA KURTARMA KATALOĞU
# ==============================================================================
# Artan yemekler için kategoriye ve miktara göre önerilen kurtarma adımları.
KURTARMA_KATALOGU = [
    {
        "kademe": "1. İnsan Tüketimi",
        "eylem": "Kampüs İçi Askıda Yemek & Gece Yurt Dağıtımı",
        "kategoriler": ["Prepared Food", "Bakery"],
        "asgari_miktar": 5,
        "detay": "Kalan temiz sıcak yemekler hijyenik porsiyonlanıp sınav dönemindeki kütüphane öğrencilerine ve yurtlara ulaştırılır.",
        "fayda": "Öğrenci refahı ve doğrudan sıfır gıda kaybı.",
    },
    {
        "kademe": "1. İnsan Tüketimi",
        "eylem": "Belediye Aşevi & Yerel Gıda Bankası Transferi",
        "kategoriler": ["Bakery", "Fruits", "Vegetables", "Dairy", "Prepared Food"],
        "asgari_miktar": 15,
        "detay": "Sözleşmeli sivil toplum kuruluşları ile anlık bildirimle ihtiyaç sahiplerine soğuk zincirli transfer sağlanır.",
        "fayda": "Toplumsal dayanışma ve israfı önleme.",
    },
    {
        "kademe": "2. İleri Dönüşüm",
        "eylem": "Ertesi Gün 'Şefin Spesiyali' Menüsü",
        "kategoriler": ["Meat", "Vegetables", "Fruits", "Dairy"],
        "asgari_miktar": 8,
        "detay": "Mutfak şefi, artan taze sebze ve et bileşenleriyle ertesi günün çorba veya fırın güveç menüsünü zenginleştirir.",
        "fayda": "Yeni hammadde alım maliyetini %30 azaltır.",
    },
    {
        "kademe": "2. İleri Dönüşüm",
        "eylem": "Kruton Ekmek & Meyve Kompostosu",
        "kategoriler": ["Fruits", "Bakery"],
        "asgari_miktar": 4,
        "detay": "Kalan ekmekler fırınlanıp çorbalık kruton yapılır; meyveler tatlı veya kompostoya dönüştürülür.",
        "fayda": "Raf ömrünü güvenle uzatma.",
    },
    {
        "kademe": "3. Hayvan Besleme",
        "eylem": "Kampüs Sokak Hayvanları & Barınak Paylaşımı",
        "kategoriler": ["Meat", "Prepared Food", "Dairy"],
        "asgari_miktar": 5,
        "detay": "Uygun et ve süt ürünleri kampüs hayvan besleme odaklarına ve yerel barınaklara teslim edilir.",
        "fayda": "Hayvan dostlarımıza düzenli taze besin kaynağı.",
    },
    {
        "kademe": "4. Kompost & Sıfır Atık",
        "eylem": "Üniversite Kompost Ünitesi & Organik Gübre",
        "kategoriler": ["Vegetables", "Fruits", "Bakery", "Dairy", "Meat", "Prepared Food"],
        "asgari_miktar": 2,
        "detay": "Tüketime uygun olmayan organik atıklar kompost makinesine aktarılarak kampüs bahçelerinde organik gübreye dönüştürülür.",
        "fayda": "Döngüsel ekonomi ve sıfır çöp sahası atığı.",
    },
]
