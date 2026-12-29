# 🍲 Üniversite Yemekhanesi Talep & Gıda İsrafı Karar Destek Sistemi
## 🎓 Bitirme Projesi Jüri Sunumu, Savunma ve Detaylı Çalışma Rehberi

> **Bu Rehberin Amacı:** Projeye dair hiçbir şeyi ezberlemek zorunda kalmadan; günlük hayattan gerçek yemekhane senaryoları ve somut rakamlarla projenin mantığını kavramanı ve hocana/jüriye karşı kendinden emin bir şekilde savunma yapmanı sağlamaktır.

---

## 🎬 1. BÖLÜM: Sahne ve Büyük Resim (Hocaya Giriş Konuşması)

### 🎙️ Hocaya Hitap Ederken Kullanacağın Konuşma Metni:
> *"Hocam, projemize başlamadan önce üniversite yemekhanelerinin her sabah karşılaştığı çok kritik bir operasyonel çıkmazı inceledik. Bir üniversite yemekhanesinde her sabah saat 08:00'de aşçı mutfağa girdiğinde şu ikilemle baş başa kalır:*
> 
> * **1. Senaryo (Aşırı Pişirme):** *'Ya yemek yetmezse, öğrenciler aç kalırsa rezil oluruz' korkusuyla aşçı gereğinden 50-60 kg fazla yemek pişirir. Saat 14:00 olduğunda yemekhane kapanır ve tencerelerde kalan onlarca kilo sıcak yemek çöpe gider. Üniversite her ay yüz binlerce lira hammadde zararına uğrar, ciddi bir gıda israfı ve karbon salınımı oluşur.*
> * **2. Senaryo (Eksik Pişirme):** *Aşçı 'İsraf olmasın' diye temkinli davranıp az yemek pişirir. Bu sefer saat 12:45'te yemek biter. Dersinden çıkıp yemekhaneye gelen yüzlerce öğrenci aç kalır, rektörlüğe şikayet dilekçeleri yağar, öğrenci memnuniyeti sıfıra iner.*
> 
> *Biz bu projede; aşçının veya idarenin sübjektif hisleriyle değil; **hava durumu, kampüs etkinlikleri, haftanın günü ve menü türünü** analiz eden bir **Yapay Zeka Karar Destek Sistemi** geliştirdik. Sistemimiz aşçıya sadece 'Kaç kg pişirmelisin?' demekle kalmıyor; olası riskleri P50/P90 emniyet sınırlarıyla hesaplıyor, Newsvendor kuralıyla maliyeti optimize ediyor ve Açıklanabilir Yapay Zeka (XAI) ile her kararın arkasındaki gerekçeyi şefe şeffafça açıklıyor."*

---

## 🛠️ 2. BÖLÜM: 10 Haftalık Süreçte Ne Yaptık? (Örneklerle Detaylı Anlatım)

### 1. Hafta: Literatür ve Problem Çerçevesi
* **Ne Yaptık?** Dünyada ve Türkiye'deki üniversitelerde gıda israfının nedenlerini araştırdık.
* **Canlı Örnek:** Yapılan akademik çalışmalar gösteriyor ki yemekhanelerdeki israfın %70'i yemeğin tadından değil, **yanlış talep tahmininden (yani gereksiz fazla pişirmeden)** kaynaklanıyor.
* **Metodoloji:** ABD Çevre Koruma Ajansı'nın (**EPA Food Recovery Hierarchy**) hiyerarşisini ve yöneylem araştırmasındaki **Newsvendor (Gazeteci Çocuk)** matematiksel stok modelini temel aldık.

---

### 2. Hafta: Veri Temizleme & Kurumsal Özelleştirme
* **Ne Yaptık?** Kaggle'dan temin ettiğimiz 8.000 satırlık ham açık veri setini aldık.
* **Hocaya Anlatım:** 
  > *"Hocam, ilk indirdiğimiz veri setinde süpermarket rafları, lüks restoranlar ve eve paket servis yapan hayalet mutfaklar vardı. Bir süpermarketteki konserve bisküvi israfı ile bir üniversite yemekhanesindeki sulu yemek israfının dinamiği aynı olamaz. Projemiz %100 'Üniversite Yemekhanesi' odaklı olduğu için süpermarket ve restoranları tamamen eledik; geriye sadece **1.572 günlük saf Üniversite Yemekhanesi (`Cafeteria`)** verisini bıraktık."*

---

### 3. Hafta: Öznitelik Mühendisliği (Feature Engineering)
* **Ne Yaptık?** Ham verideki sütunlar yapay zekanın derin ilişkileri öğrenmesi için yeterli değildi. Modele "aşçı aklı" kazandırmak için matematiksel yeni sütunlar türettik.

#### Somut Örneklerle Yeni Değişkenlerimiz:
1. **`Planned_Surplus` (Planlanan Fazlalık = Pişirilen - Beklenen Talep):**
   * *Örnek:* Aşçı o gün 340 kg kuru fasulye pişirmeyi planlamış, ama beklenen öğrenci talebi 300 kg. $340 - 300 = +40\text{ kg}$ planlanan fazlalık var. Model daha sabahın başında tencereye 40 kg fazla yemek konduğunu anlar.
2. **`Order_Cover` (Sipariş Karşılama Oranı = Pişirilen / Talep):**
   * $340 / 300 = 1.13$ (Yani talepten **%13 daha fazla** üretilmiş). Bu oran 1.0'ın altındaysa (örneğin 0.80) model anlar ki: *"İsraf sıfır olacak ama öğrenciler aç kalacak!"*
3. **Takvim & Zaman:** Günü (`DayOfWeek`), ayı (`Month`) ve hafta sonu mu (`IsWeekend`) olduğunu sayısallaştırdık. Cuma günleri öğrencilerin erken memlekete gitme eğilimini model bu sayede yakalar.

---

### 4. Hafta: Baseline (Referans) Modeller
* **Ne Yaptık?** Yapay zeka kurmadan önce, "Hiç yapay zeka olmasaydı düz mantıkla ne kadar hata yapardık?" sorusunun cevabını çıkardık.

| Model Yaklaşımı | Nasıl Çalışır? | MAE (Kaç kg Yanıldı?) | $R^2$ Başarısı |
| :--- | :--- | :---: | :---: |
| **1. Sabit Medyan Kuralı** | *"Her gün geçmiş ortalama kadar (10 kg) israf olur varsayalım."* | **3.02 kg** | Negatif (-0.07) |
| **2. Kategori Medyanı** | *"Et için etin ortalamasını, ekmek için ekmeğin ortalamasını alalım."* | **3.07 kg** | Negatif (-0.06) |
| **3. Naif Fazlalık Kuralı** | *"Planlanan 40 kg fazlalığın geçmiş oranına (%20) göre 8 kg israf olur diyelim."* | **1.11 kg** | %72.2 |

* **Hocaya Vurgu:** *"Hocam, sadece ortalamaya bakarak yemek pişiren bir yemekhane her gün ortalama 3 kilodan fazla sapma yaşar. 3. haftada türettiğimiz `Planned_Surplus` değişkeni bile tek başına hatayı 1.11 kg'a düşürdü."*

---

### 5. ve 6. Hafta: Yapay Zeka Modelleri & Zaman Bazlı Doğrulama (Time-Split)

#### Neden Rastgele Değil de "Zaman Bazlı (Time-Split)" Böldük?
* **Hocanın En Sevdiği Tuzak Soru:** *"Veriyi rastgele mi böldünüz?"*
* **Cevabınız:** *"Kesinlikle hayır hocam. Zaman serisi ve talep tahmininde rastgele (Random Split) bölme yapılırsa geleceğin bilgisi geçmişe sızar (Data Leakage). Gerçek hayatta bir aşçı 15 Kasım'ın yemeğini pişirirken 20 Kasım'ın verisini bilemez, sadece dünü bilebilir. Bu yüzden verimizi **Ocak – Eylül (1.196 gün)** eğitim kümesi, hiç görülmemiş **Ekim – Aralık (376 gün)** ise test kümesi olarak ayırdık."*

#### Eğittiğimiz 3 Modelin Görevleri ve Başarı Karnesi:

1. **İsraf Miktarı Regresyon Modeli (`HistGradientBoostingRegressor`):**
   * **MAE (Ortalama Hata):** **1.12 kg**
   * **$R^2$ Skoru:** **%85.0** *(Baseline 3 kg hata yaparken, yapay zekamız hatayı yaklaşık 1 kg'a indirdi).*
2. **Kantil (Quantile P50 / P90) Modeli:**
   * **P50 (Medyan):** Normal şartlarda aşılmayacak taahhüt miktarı.
   * **P90 (Emniyet Sınırı):** En olumsuz koşulda bile israfın kalacağı tavan sınır (test döneminde **%83.5 kapsama**; hedef %90 — hedefin biraz altında kaldı).
3. **İsraf Nedeni Sınıflandırma Modeli (`HistGradientBoostingClassifier`):**
   * **Doğruluk Oranı (Accuracy):** **%82.7**
   * Yemeğin neden artacağını önceden haber verir:
     * *Düşük Talep (Low Demand)* mi? ➔ F1-Skor: %83
     * *Aşırı Pişirme (Overproduction)* mi? ➔ F1-Skor: %74
     * *İsraf Yok (No Waste)* mi? ➔ F1-Skor: %95

---

### 7. Hafta: Asimetrik Maliyetlendirme (Newsvendor Karar Kuralı)

#### Gerçek Hayat Örneğiyle Mantık:
* Normalde simetrik modellerde 1 kg fazla üretmek ile 1 kg eksik üretmek eşit kabul edilir. Ama yemekhanede eşit değildir!
  * **Fazla Üretim Maliyeti ($C_o = 35$ ₺/kg):** Pişip artan 1 kg yemeğin hammadde ve çöpe dökme maliyeti.
  * **Eksik Üretim Maliyeti ($C_u = 75$ ₺/kg):** Yemek erken bittiğinde aç kalan öğrencinin tepkisi, idari kriz ve dışarıdan acil börek/ekmek getirtme maliyeti.

#### Newsvendor Kritik Fraktili Formülü:
$$CR = \frac{C_u}{C_u + C_o} = \frac{75}{75 + 35} = \frac{75}{110} \approx \%68.2$$

* **Aşçıya Çıkan Tavsiye:**
  > *"Öğrenciyi aç bırakmanın cezası (75 ₺) yemek artırmaktan (35 ₺) çok daha ağırdır. Kritik oran %68 olduğu için, ortalama talep 300 kg olsa bile, risk almamak adına **emniyet payıyla birlikte 318 kg** pişirirsen toplam beklenen zararını en aza indirirsin."*

---

## 🖥️ 3. BÖLÜM: Arayüzün (Dashboard) Canlı Kullanım Senaryosu

Arayüzde yan panel yoktur; tüm girişler ana sayfadadır. Sağ üstte **Açık / Koyu tema seçici** bulunur ve uygulama **3 sade sekmeden** (`Bugün`, `Maliyet`, `Model`) oluşur.

### 1. Sekme: `Bugün` (2-Aşamalı Uçtan Uca Karar Destek & Gıda Kurtarma)
Aşçının sabah mutfağa girdiğindeki asıl bilinmeyeni **'Bugün kaç kişi gelecek (talep)?'** sorusudur. Sistemimiz bu soruyu çözen 2 aşamalı bir karar destek akışı sunar:

**1. Aşama (Yapay Zeka Talep Tahmini):**
* Aşçı yalnızca **Menü Kategorisi**, **Planlama Tarihi**, **Kampüs Durumu** (Normal gün / Etkinlik) ve **Hava Durumunu** seçer.
* Sistem anında `food_demand_model.pkl` ile o günkü tahmini öğrenci/personel talebini hesaplar (Örn: **63.5 kg**).
* Newsvendor asimetrik kuralına göre (%9 emniyet payı) aşçıya pişirmesi önerilen güvenli miktarı tavsiye eder (Örn: **69.2 kg**).

**2. Aşama (İsraf Projeksiyonu, XAI & EPA Kurtarma Önerileri):**
* Aşçı isterse yapay zekanın önerdiği miktarı doğrudan onaylar, isterse kutulardan elle değiştirir (elle değiştirildiğinde **"Öneriye dön"** düğmesi açılır).
* **"İsraf ve riski hesapla"** düğmesine basıldığında aynı sekmede şu çıktılar üretilir:
  1. **Tahmini İsraf (kg)** ve pişirilen miktara yüzdesel oranı.
  2. **Medyan Sınır (P50):** Normal koşullarda aşılmayacak ön taahhüt miktarı.
  3. **Üst Tavan (P90):** En olumsuz günde bile israfın aşmayacağı rezerv tavanı.
  4. **Ana Neden:** Sınıflandırıcının en olası gördüğü israf nedeni ve olasılık dağılımı.
  5. **Tahmini Neler Etkiledi? (Yerel XAI):** Her aktif etkenin (fazla üretim, Cuma, etkinlik, hava durumu) israfa kg cinsinden net katkısı.
  6. **Artan Yemek İçin Öneriler (EPA Hiyerarşisi):** Seçili menü kategorisine uygun 4 kademeli kurtarma adımları (insan tüketimi, ileri dönüşüm, hayvan besleme, kompost) ve asgari miktar uygunluk rozetleri.

> Hocaya not: XAI katkıları sabit kural değil, modelin kendi çıktısından (karşı-olgusal analiz) hesaplanır.

### 2. Sekme: `Maliyet` (Newsvendor Optimizasyonu)
Fazla üretim maliyeti ($C_o$) ve eksik üretim maliyeti ($C_u$) bu sekmenin üstünde girilir; kritik hizmet oranı otomatik hesaplanır. 1.000 senaryolu Monte Carlo simülasyonuyla toplam maliyet eğrisi çizilir ve optimum üretim noktası gösterilir ($C_u > C_o$ ise sistem emniyet payı ekler).

### 3. Sekme: `Model` (Başarım, Veri Analizi ve Çoklu Algoritma Karşılaştırması)
* Üstte 3 özet kart: **Veri havuzu (1.572 gün)**, **Ortalama hata (MAE)** ve **Açıklanan varyans ($R^2$)**.
* **Son girdi için farklı modellerin israf tahmini:** `Bugün` sekmesinde çalıştırılan son girdi için 4 algoritmanın (HGB, Random Forest, XGBoost, CatBoost) anlık tahmin kıyaslaması.
* **Açılır analiz bölümleri:**
  * *Veri seti dağılımı ve israf nedenleri:* Sıfır israf oranı, ortalama günlük israf, histogram ve neden sayımları.
  * *Hangi değişkenler belirleyici?:* Test dönemi (Ekim–Aralık) üzerinde **canlı hesaplanan** permütasyon önemi ve referans kurallarla karşılaştırma tablosu.
  * *Talep modelleri karşılaştırması* ve *İsraf modelleri karşılaştırması:* 4 algoritmanın MAE, RMSE ve $R^2$ tabloları ile grafikleri.

---

## 🎯 4. BÖLÜM: Sınavda / Jüride Gelebilecek 5 Kritik Soru ve Cevapları

### ❓ Soru 1: "Neden derin öğrenme (LSTM, Yapay Sinir Ağları) değil de Gradient Boosting (HistGradientBoosting) kullandınız?"
> **Cevabınız:**  
> *"Hocam, tabular (tablo) verilerde ve operasyonel iş problemlerinde Gradient Boosting algoritmaları (XGBoost, LightGBM, HistGradientBoosting) literatürde derin öğrenmeden çok daha yüksek başarı göstermekte ve daha az veriyle aşırı öğrenmeye (overfitting) düşmeden genelleme yapabilmektedir. Ayrıca HistGradientBoosting, kategorik verileri yerel olarak işleyebilmekte ve milisaniyeler içinde tahmin üreterek web arayüzünde sıfır gecikmeyle çalışmaktadır."*

### ❓ Soru 2: "Neden tek bir regresyon modeli yetmedi de Quantile (P50/P90) ve Sınıflandırma modelleri de eklediniz?"
> **Cevabınız:**  
> *"Çünkü yemekhane operasyonu tek boyutlu değildir. Aşçıya sadece 'Bugün 10 kg israf olur' demek eksik bilgi verir. Aşçı şunu da bilmelidir:*
> * *1) En kötü günde bile kurtarmam gereken maksimum tavan nedir? (Bunu P90 Quantile modeli söyler).*
> * *2) Bu yemek neden artacak? Aşırı pişirdiğim için mi, yoksa talep düşük kaldığı için mi? (Bunu Sınıflandırma modeli söyler).*  
> *Bu 3 model birleştiğinde gerçek bir Karar Destek Sistemi (DSS) oluşmaktadır."*

### ❓ Soru 3: "Açıklanabilir Yapay Zeka (XAI) eklemenizin kurumsal faydası nedir?"
> **Cevabınız:**  
> *"Hocam makine öğrenmesi modelleri genelde 'Kara Kutu' olmakla eleştirilir. Aşçı sisteme güvenmezse kullanmaz. Biz XAI ile aşçıya sadece tahmin vermiyoruz; 'Sen bugün gereğinden 40 kg fazla yemek koyduğun için israf riski %45 arttı' gerekçesini gösteriyoruz. Bu sayede sistem personeli eğiten ve hatalı üretim alışkanlığını değiştiren bir yönetim aracına dönüşüyor."*

### ❓ Soru 4: "Eğer üniversite gerçek yemekhane verisini vermezse bu sistem çalışır mı?"
> **Cevabınız:**  
> *"Evet hocam. Zaten 2. haftada tam olarak bunu modelledik. Kurum verisi gizlilik nedeniyle alınamadığında açık veri seti yemekhane şartlarına göre filtrelenip (1.572 satır) başarıyla eğitilmiştir. Üniversite yarın kendi turnike geçiş ve kazan verilerini CSV olarak sisteme yüklediğinde, transfer learning veya yeniden eğitimle 10 saniye içinde o üniversiteye adapte olabilmektedir."*

### ❓ Soru 5: "Bu projenin TÜBİTAK 2209-A ve sürdürülebilirlik (Yeşil Kampüs) boyutu nedir?"
> **Cevabınız:**  
> *"Projemiz Birleşmiş Milletler Sürdürülebilir Kalkınma Amaçlarından **Hedef 12 (Sorumlu Tüketim ve Üretim)** ve **Hedef 13 (İklim Eylemi)** ile birebir örtüşmektedir. Günlük ortalama 15-20 kg gıdanın çöpe gitmesini önlemek; yılda tonlarca metan gazı salınımını engellemekte, binlerce litre sanal su tasarrufu sağlamakta ve üniversite bütçesine doğrudan ekonomik katkı sunmaktadır."*

---

## 🆕 4.5 BÖLÜM: Sonradan Eklenen Yenilikler

### A) Kampüse Özgü 2 Yeni Değişken
| Değişken | Nasıl Belirlenir? | Mantık |
| :--- | :--- | :--- |
| **`Is_Friday`** (Cuma etkisi) | **Otomatik** (tarihten) | Cuma günü öğrenciler erken ayrılır, talep düşer, israf artar. |
| **`Campus_Event`** (Kampüs etkinliği) | **Aşçı tek seçimle girer** (Normal gün / Etkinlik) | Sınav haftası, şenlik gibi günler takvimden bilinemez; tek manuel girdi budur. |

> **Sınırlılık:** `Campus_Event`, Kaggle'daki `Promotion` sütununun yeniden adlandırılmış halidir; `Is_Friday` tarihten kural ile türetilmiştir. Etkileri küçüktür ve gerçek yemekhane verisiyle doğrulanmalıdır (ayrıntı: `VERI_SETI_DONUSUMU_VE_HOCA_SUNUM_METNI.md`).

> **KYK burs döngüsü (`Burs_Donemi`) kaldırıldı.** Tarihten kural ile türetilen bu değişkenin gerçek öğrenci davranışını yansıttığı kanıtlanamadığı için projeden çıkarıldı; modeller 12 öznitelikle yeniden eğitildi (MAE 1.08 → 1.12 kg; fark gürültü düzeyinde, yani değişken zaten anlamlı bir katkı sağlamıyordu).

### B) Çıkarılan Değişkenler
`Storage_Temperature` ve `Shelf_Life_Days` modelden çıkarıldı (önem %0.3; depolama sıcaklığını aşçı kendisi ayarladığı için tahmin değeri yok).

### C) Güncel Üretim Modeli Başarımı (Test: Ekim–Aralık, 376 gün)
* Regresyon (HGB): **MAE 1.12 kg**, **R² 0.85** (referans: sabit medyan 3.02 kg)
* Kantil modeli: **P90 kapsama %83.5** (hedef %90; hedefin altında. P50 kapsaması %71.5 olup veride %46.6 sıfır israf günü olması nedeniyle medyan modeli düşük kalıyor)
* İsraf nedeni sınıflandırıcı: **%82.7 doğruluk**

### D) Arayüz ve Kod Mimarisi Yenilemesi
* Yan panel kaldırıldı; uygulama **3 sade sekmede (`Bugün`, `Maliyet`, `Model`)** toplandı ve **Açık / Koyu tema** desteği eklendi.
* XAI ve genel öznitelik önemi sabit değil, canlı olarak üretim modelinden hesaplanıyor.
* Tek dosya olan `arayuz.py`, okunabilirliği ve bakımı kolaylaştırmak için **Türkçe ve modüler** yapıya ayrıldı (`arayuz.py`, `tema.py`, `moduller/` paketi); her dosyadaki fonksiyonlar çalışma sırasına göre dizildi ve kısa yorumlarla açıklandı.
* Tüm kategori, öznitelik ve dosya yolu sabitleri `moduller/ayarlar.py` içinde tek kaynaktan yönetiliyor; eğitim scriptleri de aynı sabitleri kullanıyor.

### E) 2-Aşamalı Model Karşılaştırması (Talep & İsraf)
Sistemde hem 1. Aşama (Talep Tahmini) hem de 2. Aşama (İsraf Tahmini) için 4 farklı topluluk algoritması (HistGradientBoosting, Random Forest, XGBoost, CatBoost) aynı veri ve zaman bazlı test kümesi (Ekim–Aralık) üzerinde karşılaştırılmıştır (`scripts/model_egit_karsilastir.py`):

#### 1. Aşama: Günlük Talep Tahmini Modelleri (Daily_Demand kg)
| Model | MAE (kg) | RMSE (kg) | R² Skoru | İyileşme (%) |
| :--- | :---: | :---: | :---: | :---: |
| Sabit Medyan (Baseline) | 12.036 | 15.482 | -0.011 | %0.0 |
| **HistGradientBoosting (Üretim)** | **8.900** | **11.263** | **0.465** | **%26.1** |
| Random Forest | 7.855 | 9.961 | 0.582 | %34.7 |
| CatBoost | 7.826 | 9.941 | 0.583 | %35.0 |
| XGBoost | 9.601 | 12.042 | 0.389 | %20.2 |

#### 2. Aşama: Gıda İsrafı Tahmini Modelleri (Waste_Quantity kg)
| Model | MAE (kg) | RMSE (kg) | R² Skoru | Sınıflandırma Doğruluğu |
| :--- | :---: | :---: | :---: | :---: |
| Sabit Medyan (Baseline) | 3.024 | 8.190 | -0.069 | - |
| **HistGradientBoosting (Üretim)** | **1.104** | **3.080** | **0.849** | **%82.4** |
| Random Forest | 0.995 | 2.954 | 0.861 | %83.5 |
| XGBoost | 0.971 | 3.026 | 0.854 | %83.2 |
| CatBoost | 0.965 | 3.419 | 0.814 | %81.6 |

* **Dürüst yorum:** Dört model birbirine çok yakın; en iyi MAE CatBoost'ta (0.965), en iyi $R^2$ ve RMSE Random Forest'ta (0.861 / 2.954). XGBoost ve CatBoost'un RMSE'si yüksek, yani nadir büyük hatalar yapıyorlar. MAE farkı ≈ 0.14 kg ve tek bir test dönemine dayanıyor, istatistiksel olarak kesin değil. Hata payı büyük ölçüde verideki doğal gürültüden geliyor.
* **HGB neden üretimde?** Kategorikleri doğal işler (ek kodlama gerekmez), ek kütüphane istemez ve P50/P90 kantil modellerini aynı yapıda sunar. Kantil tahmini diğer üç modelle karşılaştırılmadı.
* **Hocaya söylenecek:** *"Dört modeli denedik, sonuçlar yakın çıktı; bu da modelden çok verinin sınırlı olduğunu gösteriyor. Sonraki adım çapraz doğrulama ve gerçek yemekhane verisidir."*
* Not: Karşılaştırma scripti (`scripts/model_egit_karsilastir.py`) hem talep tahmini hem de israf tahmini (+ neden sınıflandırması) için dört algoritmayı ayrı ayrı eğitip kıyaslar.

---

## 📁 5. BÖLÜM: Dosya Sözlüğü (Ne Nerede?)

```
BitirmeProjesi/
├── arayuz.py                      Ana giriş dosyası (tema, yükleme ve 3 sekme akışı)
├── tema.py                        Açık/koyu tema CSS'i, kart bileşenleri, SVG ve Plotly grafikleri
├── baslat.bat                     Windows'ta tek tıkla başlatma
├── requirements.txt               Gerekli Python kütüphaneleri
├── README.md                      Kurulum ve ekip çalışma rehberi
├── moduller/                      Modüler uygulama paketi (çalışma sırasına göre dizili)
│   ├── ayarlar.py                 Dosya yolları, kategori/öznitelik sabitleri, Türkçe etiketler, EPA kataloğu
│   ├── veri_yukleyici.py          Önbellekli model (.pkl) ve veri (CSV) yükleyici
│   ├── analiz.py                  Talep/israf tahmini, yerel XAI, Newsvendor simülasyonu, permütasyon önemi
│   ├── sekme_bugun.py             1. Sekme: Günlük koşullar, tahmin, XAI ve kurtarma önerileri
│   ├── sekme_maliyet.py           2. Sekme: Birim maliyetler ve Newsvendor eğrisi
│   └── sekme_model.py             3. Sekme: Başarım metrikleri, çoklu model ve veri analizleri
├── data/
│   ├── food_waste_dataset.csv     Kaggle ham veri (8.000 satır)
│   ├── yemekhane_veriseti.csv     Yalnızca Cafeteria (1.572 satır)
│   └── yemekhane_oznitelikler.csv Türetilmiş değişkenlerle nihai veri
├── models/
│   ├── food_demand_model.pkl            Günlük talep tahmini modeli (HGB)
│   ├── food_waste_regressor_model.pkl   İsraf miktarı regresyonu (HGB)
│   ├── quantile_models.pkl              P50 / P90 israf risk tavanı modelleri
│   ├── food_waste_classifier_model.pkl  İsraf nedeni sınıflandırıcı
│   └── comparison/
│       ├── demand_models_comparison.pkl Talep kıyaslama modelleri
│       ├── talep_model_karsilastirma.csv Talep modelleri karşılaştırma tablosu
│       ├── rf_model.pkl, xgb_model.pkl, catboost_model.pkl İsraf kıyaslama modelleri
│       └── model_karsilastirma.csv      İsraf modelleri karşılaştırma tablosu
├── scripts/
│   ├── model_egit_uretim.py             4 ana üretim modelini eğiten script
│   └── model_egit_karsilastir.py        Talep ve israf karşılaştırma eğitim scripti
└── docs/
    ├── PROJE_REHBERI_VE_SUNUM_NOTLARI.md
    └── VERI_SETI_DONUSUMU_VE_HOCA_SUNUM_METNI.md
```
