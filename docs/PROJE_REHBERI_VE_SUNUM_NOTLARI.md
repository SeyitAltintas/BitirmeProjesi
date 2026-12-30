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
  > *"Hocam, ilk indirdiğimiz veri setinde süpermarket rafları, lüks restoranlar ve eve paket servis yapan hayalet mutfaklar vardı. Bir süpermarketteki konserve bisküvi israfı ile bir üniversite yemekhanesindeki sulu yemek israfının dinamiği aynı olamaz. Projemiz %100 'Üniversite Yemekhanesi' odaklı olduğu için süpermarket ve restoranları tamamen eledik; geriye sadece **1 yıllık (360 gün) 1.572 menü kaydından oluşan saf Üniversite Yemekhanesi (`Cafeteria`)** verisini bıraktık."*

---

### 3. Hafta: Öznitelik Mühendisliği (Feature Engineering)
* **Ne Yaptık?** Ham verideki sütunlar yapay zekanın derin ilişkileri öğrenmesi için yeterli değildi. Modele "aşçı aklı" kazandırmak için matematiksel yeni sütunlar türettik.

#### Somut Örneklerle Yeni Değişkenlerimiz:
1. **`Planned_Surplus` (Planlanan Fazlalık = Pişirilen - Beklenen Talep):**
   * *Örnek:* Aşçı o gün 340 kg kuru fasulye pişirmeyi planlamış, ama beklenen öğrenci talebi 300 kg. `340 - 300 = +40 kg` planlanan fazlalık var. Model daha sabahın başında tencereye 40 kg fazla yemek konduğunu anlar.
2. **`Order_Cover` (Sipariş Karşılama Oranı = Pişirilen / Talep):**
   * `340 / 300 = 1.13` (Yani talepten **%13 daha fazla** üretilmiş). Bu oran 1.0'ın altındaysa (örneğin 0.80) model anlar ki: *"İsraf sıfır olacak ama öğrenciler aç kalacak!"*
3. **Takvim & Zaman:** Günü (`DayOfWeek`), ayı (`Month`) ve hafta sonu mu (`IsWeekend`) olduğunu sayısallaştırdık. Cuma günleri öğrencilerin erken memlekete gitme eğilimini model bu sayede yakalar.

---

### 4. Hafta: Baseline (Referans) Modeller
* **Ne Yaptık?** Yapay zeka kurmadan önce, "Hiç yapay zeka olmasaydı düz mantıkla ne kadar hata yapardık?" sorusunun cevabını çıkardık.

| Model Yaklaşımı | Nasıl Çalışır? | MAE (Kaç kg Yanıldı?) | R² Başarısı |
| :--- | :--- | :---: | :---: |
| **1. Sabit Medyan Kuralı** | *"Her gün geçmiş medyan kadar israf olur varsayalım."* | **3.04 kg** | Negatif (-0.07) |
| **2. Naif Fazlalık Kuralı** | *"Planlanan fazlalığın geçmiş oranına göre israf olur diyelim."* | **1.10 kg** | %83.0 |

* **Hocaya Vurgu:** *"Hocam, sadece ortalamaya bakarak yemek pişiren bir yemekhane her gün ortalama 3 kilodan fazla sapma yaşar. 3. haftada türettiğimiz `Planned_Surplus` değişkeni tek başına hatayı 1.10 kg'a düşürdü; Random Forest modelimiz ise bunu 0.92 kg'a indirip R²'yi %87.5'e çıkardı."*

---

### 5. ve 6. Hafta: Yapay Zeka Modelleri & Zaman Bazlı Doğrulama (Time-Split)

#### Neden Rastgele Değil de "Zaman Bazlı (Time-Split)" Böldük?
* **Hocanın En Sevdiği Tuzak Soru:** *"Veriyi rastgele mi böldünüz?"*
* **Cevabınız:** *"Kesinlikle hayır hocam. Zaman serisi ve talep tahmininde rastgele (Random Split) bölme yapılırsa geleceğin bilgisi geçmişe sızar (Data Leakage). Gerçek hayatta bir aşçı 15 Kasım'ın yemeğini pişirirken 20 Kasım'ın verisini bilemez, sadece dünü bilebilir. Bu yüzden eksik talepli 40 satırı temizledikten sonra kalan **1.532 temiz menü kaydını (360 gün)** **Ocak – Eylül (1.167 kayıt / 270 gün)** eğitim kümesi, hiç görülmemiş **Ekim – Aralık (365 kayıt / 90 gün)** ise test kümesi olarak ayırdık."*

#### Eğittiğimiz 4 Üretim Modelinin Görevleri ve Başarı Karnesi:

1. **Günlük Talep Tahmin Modeli (`RandomForestRegressor` Pipeline):**
   * **MAE:** **7.86 kg** *(Sabit medyan 12.04 kg'a göre %34.7 iyileşme)* · **R²:** **%58.2**
2. **İsraf Miktarı Regresyon Modeli (`RandomForestRegressor` Pipeline):**
   * **MAE (Ortalama Hata):** **0.92 kg** · **RMSE:** **2.83 kg**
   * **R² Skoru:** **%87.5** *(Hem sabit medyandan [3.04 kg] hem de naif fazlalık kuralından [1.10 kg] açıkça daha başarılı).*
3. **Kantil (Quantile P50 / P90) Modeli (`HistGradientBoostingRegressor`):**
   * **P50 (Medyan):** Normal şartlarda aşılmayacak taahhüt miktarı.
   * **P90 (Emniyet Sınırı):** En olumsuz koşulda bile israfın kalacağı tavan sınır (test döneminde **%86.3 kapsama**; hedef %90'a oldukça yakın).
4. **İsraf Nedeni Sınıflandırma Modeli (`HistGradientBoostingClassifier`):**
   * **Doğruluk Oranı (Accuracy):** **%83.6**
   * Yemeğin neden artacağını (Fazla Üretim, Düşük Talep, İsraf Yok vb.) önceden haber verir.

---

### 7. Hafta: Asimetrik Maliyetlendirme (Newsvendor Karar Kuralı)

#### Gerçek Hayat Örneğiyle Mantık:
* Normalde simetrik modellerde 1 kg fazla üretmek ile 1 kg eksik üretmek eşit kabul edilir. Ama yemekhanede eşit değildir!
  * **Fazla Üretim Maliyeti (Cₒ = 35 ₺/kg):** Pişip artan 1 kg yemeğin hammadde ve çöpe dökme maliyeti.
  * **Eksik Üretim Maliyeti (Cᵤ = 75 ₺/kg):** Yemek erken bittiğinde aç kalan öğrencinin tepkisi, idari kriz ve dışarıdan acil börek/ekmek getirtme maliyeti.

#### Newsvendor Kritik Fraktili Formülü:
```text
CR = Cᵤ / (Cᵤ + Cₒ) = 75 / (75 + 35) = 75 / 110 ≈ %68.2
```

* **Aşçıya Çıkan Tavsiye:**
  > *"Öğrenciyi aç bırakmanın cezası (75 ₺) yemek artırmaktan (35 ₺) çok daha ağırdır. Kritik oran %68 olduğu için, ortalama talep 300 kg olsa bile, risk almamak adına **emniyet payıyla birlikte 318 kg** pişirirsen toplam beklenen zararını en aza indirirsin."*

---

## 🖥️ 3. BÖLÜM: Arayüzün (Dashboard) Canlı Kullanım Senaryosu

Arayüzde yan panel yoktur; tüm girişler ana sayfadadır. Sağ üstte **Açık / Koyu tema seçici** bulunur ve uygulama **3 sade sekmeden** (`Bugün`, `Maliyet`, `Model`) oluşur.

### 1. Sekme: `Bugün` (2-Aşamalı Uçtan Uca Karar Destek & Gıda Kurtarma)
Aşçının sabah mutfağa girdiğindeki asıl bilinmeyeni **'Bugün kaç kişi gelecek (talep)?'** sorusudur. Sistemimiz bu soruyu çözen 2 aşamalı bir karar destek akışı sunar:

**1. Aşama (Yapay Zeka Talep Tahmini — Random Forest):**
* Aşçı yalnızca **Menü Kategorisi**, **Planlama Tarihi**, **Kampüs Durumu** (Normal gün / Etkinlik) ve **Hava Durumunu** seçer.
* Sistem anında `food_demand_model.pkl` (Random Forest Pipeline) ile o günkü tahmini öğrenci/personel talebini hesaplar (Örn: **63.7 kg**).
* `Maliyet` sekmesindeki birim maliyetlere göre 1.000 senaryolu Newsvendor simülasyonunu canlı çalıştırarak aşçıya en düşük maliyetli üretim miktarını önerir (Örn: **66.9 kg**).

**2. Aşama (İsraf Projeksiyonu, XAI & EPA Kurtarma Önerileri):**
* Sol kartta ana miktar kutusu olarak **Planlanan üretim (kg)** yer alır (yapay zeka önerisi otomatik dolar). Aşçı isterse kazan kapasitesine göre elle değiştirir; ani misafir grubu gibi istisnalarda kapalı duran **"Özel durum: tahmini talebi elle düzenle"** alanından talebi de güncelleyebilir.
* **"İsraf ve riski hesapla"** düğmesine basıldığında aynı sekmede şu çıktılar üretilir:
  1. **Tahmini İsraf (kg)** ve pişirilen miktara yüzdesel oranı (fiziksel sınır `[0, üretim]` içinde).
  2. **Medyan Sınır (P50):** Normal koşullarda aşılmayacak ön taahhüt miktarı.
  3. **Üst Tavan (P90):** En olumsuz günde bile israfın aşmayacağı rezerv tavanı (`P90 ≥ P50` garantili).
  4. **Ana Neden:** %83.6 doğruluklu sınıflandırıcının en olası gördüğü israf nedeni ve olasılık dağılımı.
  5. **Tahmini Neler Etkiledi? (Yerel XAI):** Her aktif etkenin (fazla üretim, Cuma, etkinlik, hava durumu) israfa kg cinsinden net katkısı.
  6. **Artan Yemek İçin Öneriler (EPA Hiyerarşisi):** Seçili menü kategorisine uygun 4 kademeli kurtarma adımları (insan tüketimi, ileri dönüşüm, hayvan besleme, kompost) ve asgari miktar uygunluk rozetleri.

> Hocaya not: XAI katkıları sabit kural değil, modelin kendi çıktısından (karşı-olgusal analiz) hesaplanır.

### 2. Sekme: `Maliyet` (Newsvendor Optimizasyonu ve 1.000 Senaryolu Simülasyon)

Bu sekme, *"Yapay zeka talebi 63.7 kg tahmin etti; peki gerçekten tam 63.7 kg mı pişirmeliyiz, yoksa daha fazla mı ya da daha az mı?"* sorusuna **ekonomik ve matematiksel** cevap verir.

#### A) Arka Plandaki Mantık: Newsvendor (Gazeteci Çocuk) Modeli
* Yemekhanedeki sıcak yemek, tıpkı günlük gazete gibi **tek günlük (bozulabilir)** bir üründür; akşam artan yemek ertesi gün satılamaz.
* Üstelik yemekhanede **fazla pişirmek** ile **eksik pişirmek** aynı ağırlıkta değildir:
  * **Fazla üretim maliyeti (Cₒ, varsayılan `35 ₺/kg`):** Pişip artan 1 kg yemeğin hammadde, enerji ve çöpe gitme/bertaraf maliyetidir.
  * **Eksik üretim maliyeti (Cᵤ, varsayılan `75 ₺/kg`):** Yemek erken bittiğinde aç kalan öğrencinin memnuniyetsizliği, idari şikayet ve acil dışarıdan takviye maliyetidir.

#### B) Ekrandaki Üst Kart: Birim Maliyet Parametreleri ve Kritik Hizmet Oranı
Kullanıcı sekmenin üstündeki kartta iki birim maliyeti (`Fazla üretim maliyeti` ve `Eksik üretim maliyeti`) istediği gibi değiştirebilir. Sağ sütunda sistem otomatik olarak **Kritik Hizmet Oranı (CR)** değerini hesaplar:

```text
CR = Cᵤ / (Cᵤ + Cₒ)
```

* **Örnek (Varsayılan `35 ₺` ve `75 ₺`):** `CR = 75 / (75 + 35) = %68.2` → *"Gelen talebi en az %68.2 olasılıkla karşılayacak düzeyde üretim yapmalısın."*
* **Canlı Senkronizasyon:** Bu sekmede birim maliyetler değiştirildiği an (`st.session_state["fazla_maliyet"]`, `st.session_state["eksik_maliyet"]`), 1. sekmedeki (`Bugün`) önerilen üretim miktarı ve emniyet payı rozeti de **anında** yeni maliyetlere göre güncellenir.

#### C) 1.000 Senaryolu Monte Carlo Simülasyonu Nasıl Çalışır? (`moduller/analiz.py`)
`maliyet_simulasyonu_yap()` fonksiyonu her değişiklikte şu 4 adımı milisaniyeler içinde çalıştırır:
1. **Beklenen talebi alır:** `Bugün` sekmesindeki tahmini/seçili beklenen talep (ortalama `μ`, örn. `63.7 kg`) merkeze alınır.
2. **Belirsizlik senaryoları üretir:** Gerçek talebin her gün tam `μ` gelmeyeceği bilinir. Ortalama talep etrafında **%12 standart sapma** (`σ = 0.12 × μ`) ile normal dağılımdan **1.000 adet olası gün sonu talep senaryosu** (`D₁, D₂, ..., D₁₀₀₀`) üretilir (negatif değerler 0'a kırpılır).
3. **141 farklı üretim miktarını test eder:** `0.7 × μ` ile `1.4 × μ` arasında 141 aday üretim miktarı (`Q`) için 1.000 senaryonun tamamında şu iki kayıp hesaplanıp ortalaması alınır:
   * **Fazla üretim kaybı:** `max(0, Q - Dᵢ) × Cₒ`
   * **Eksik üretim kaybı:** `max(0, Dᵢ - Q) × Cᵤ`
   * **Toplam beklenen maliyet:** `Fazla kayıp + Eksik kayıp`
4. **Optimum noktayı seçer:** Toplam beklenen maliyeti en küçük yapan `Q*` değeri (**Optimum üretim miktarı**) seçilir.

#### D) Grafik Nasıl Okunur?
* **Koyu ana çizgi (Toplam beklenen maliyet):** "U" (çanak) biçimindedir; bu çanağın en dip noktası en ekonomik üretim miktarıdır.
* **Gri çizgi (Fazla üretim kaybı):** Üretim miktarı arttıkça sağa doğru yükselir.
* **Kırmızı çizgi (Eksik üretim kaybı):** Üretim miktarı azaldıkça sola doğru hızla yükselir.
* **Kesikli yeşil dikey çizgi (`Optimum`):** En düşük toplam maliyeti veren önerilen üretim noktasıdır (örn. `66.9 kg`).
* **Noktalı gri dikey çizgi (`Beklenen talep`):** Yapay zekanın tahmin ettiği ortalama taleptir (örn. `63.7 kg`).

#### E) Maliyet Dengesine Göre 3 Senaryo
| Maliyet Durumu | Sistemin Kararı | Neden? |
| :--- | :--- | :--- |
| **Cᵤ > Cₒ** *(örn. 75 ₺ > 35 ₺)* | **Talepten fazla üret** (`+%5.0` emniyet payı) | Öğrenciyi aç bırakmak israftan daha pahalıdır. |
| **Cₒ > Cᵤ** *(örn. 100 ₺ > 20 ₺)* | **Talepten az üret** (temkinli üretim) | Yemeğin artması eksik kalmasından daha pahalıdır. |
| **Cᵤ = Cₒ** *(örn. 50 ₺ = 50 ₺)* | **Tam talep düzeyinde üret** | İki risk eşit ağırlıktadır. |

> **Hocaya Sunumda Kullanılabilecek Özet Cümle:**  
> *"Hocam, 2. sekmede yapay zekanın tahmin ettiği talep etrafında %12 belirsizlikle 1.000 olası gün senaryosu simüle ediyoruz. Aşçı veya idare fazla ve eksik üretimin kilogram maliyetini girdiğinde, sistem U biçimli toplam maliyet eğrisinin en dip noktasını bularak en düşük beklenen zararı veren optimum pişirme miktarını canlı olarak hesaplıyor ve 1. sekmedeki öneriyi otomatik güncelliyor."*

### 3. Sekme: `Model` (Başarım, Veri Analizi ve Çoklu Algoritma Karşılaştırması)

Bu sekme, *"Bu yapay zeka modellerine neden güvenmeliyim, hangi verilere dayanıyorlar ve neden bu algoritmalar seçildi?"* sorusuna **şeffaf ve bilimsel** kanıt sunar (`moduller/sekme_model.py`).

#### A) Üstteki 3 Özet Kart (Genel Karne)
1. **Veri havuzu (`1.572 kayıt`):** Alt notta `360 gün · 1.532 temiz kayıt` bilgisini gösterir. Her günde birden fazla menü kategorisi (Sıcak Yemek, Et, Ekmek, Sebze vb.) bulunduğu için 1 yıllık (360 gün) veride toplam 1.572 kayıt yer alır; 40 eksik satır elenerek 1.532 temiz kayıtla eğitim yapılır.
2. **Ortalama Mutlak Hata — MAE (`Mean Absolute Error`, `0.92 kg`):** Tahmin ile gerçek değer arasındaki ortalama kilogram farkıdır; **ne kadar düşükse model o kadar isabetlidir.** Ekim–Aralık test döneminde üretim israf modelinin (Random Forest) ortalama 0.92 kg yanıldığını gösterir (`model_karsilastirma.csv` dosyasından canlı okunur).
3. **Açıklanan Varyans — R² (`R-kare / Belirlilik Katsayısı`, `0.88`):** Modelin gerçek verideki değişimin yüzde kaçını açıklayabildiğini ölçer (`0` ile `1` arası; `1`'e ne kadar yakınsa o kadar iyi, `0`'ın altı başarısızdır). `0.88` değeri, israftaki değişimin yaklaşık **%88'inin** model tarafından doğru yakalandığını gösterir.

#### B) "Son Girdi İçin Farklı Modellerin İsraf Tahmini" Kartı
* `Bugün` sekmesinde **"İsraf ve riski hesapla"** düğmesine basıldığında, aynı günün koşulları aynı anda **4 farklı makine öğrenmesi algoritmasına** sorulur:
  1. **Random Forest (Rastgele Orman — üretim):** Yüzlerce karar ağacının ortalamasını alır; gürültüye dayanıklı ve dengelidir *(yeşil vurgu ile öne çıkarılır)*.
  2. **HistGradientBoosting (Hızlı Gradyan Artırma):** Önceki ağacın hatasını bir sonraki ağaçla düzeltir; kantil sınırlarını doğrudan destekler.
  3. **XGBoost (Aşırı Gradyan Artırma):** Literatürde sık kullanılan yüksek performanslı gradyan artırma algoritmasıdır.
  4. **CatBoost:** Kategorik (metin) verileri otomatik işleyen gradyan artırma algoritmasıdır.
* Dört modelin tahmini yatay çubuk grafikte yan yana gösterilir. Modellerin birbirine yakın değerler üretmesi, tahminin tek bir algoritmanın tesadüfü değil tutarlı bir örüntü olduğunu kanıtlar.
* Henüz tahmin çalıştırılmadıysa kullanıcıyı `Bugün` sekmesine yönlendiren bilgilendirme kutusu görünür.

#### C) 3 Detaylı Açılır Analiz Bölümü (Açılır Panel / Expander)

1. **Veri seti dağılımı ve israf nedenleri:**
   * **Sıfır israf oranı** (atıksız kapanan günlerin yüzdesi) ve **Ortalama günlük israf (kg)** kartları.
   * **İsraf miktarı dağılımı (Histogram — sıklık grafiği):** Hangi kilogram aralığının kaç gün yaşandığını çubuklarla gösterir; çoğu gün israfın 0–5 kg arasında toplandığını, nadir günlerde yüksek israf olduğunu ortaya koyar.
   * **İsraf nedenleri grafiği:** Geçmiş kayıtlarda hangi nedenin kaç kez görüldüğünü Türkçe etiketlerle listeler.

2. **Talep modelleri karşılaştırması:**
   * `models/comparison/talep_model_karsilastirma.csv` tablosunu ve **MAE** (ortalama mutlak hata — düşük iyi), **RMSE** (`Root Mean Squared Error` — karekök ortalama kare hata; büyük hataları daha ağır cezalandırır, düşük iyi) ve **R²** (açıklanan varyans — yüksek iyi) grafiklerini gösterir.
   * **Random Forest (Üretim)** satırı vurgulanır (`MAE 7.86 kg`, `RMSE 9.96 kg`, `R² 0.582`, `0.30s` eğitim süresi, sabit medyana göre `%34.7` iyileşme).

3. **İsraf modelleri karşılaştırması:**
   * `models/comparison/model_karsilastirma.csv` tablosunu ve **MAE** (ortalama mutlak hata), **RMSE** (büyük hatalara duyarlı hata ölçütü) ile **R²** (açıklanan varyans) grafiklerini gösterir.
   * **Random Forest (Üretim)** (`MAE 0.917 kg`, `R² 0.875`) ile **HistGradientBoosting (Kantil — P50/P90 yüzdelik risk sınırlarını hesaplayan model)** (`P90 %86.3`) rollerinin neden ayrıldığı alt açıklamada özetlenir.

#### D) "Modelleri ve veriyi yeniden yükle" Düğmesi
* Terminalde `model_egit_uretim.py` veya `model_egit_karsilastir.py` çalıştırılıp yeni modeller üretildiğinde, uygulamayı kapatıp açmadan Streamlit önbelleğini (**`cache_resource`** — model önbelleği ve **`cache_data`** — veri önbelleği) temizleyip güncel dosyaları anında yükler.

> **Hocaya Sunumda Kullanılabilecek Özet Cümle:**  
> *"Hocam, 3. sekme sistemin bilimsel doğrulama panelidir. Burada sadece tek bir modelin sonucunu değil; 4 farklı algoritmanın aynı gün için anlık kıyaslamasını ve hem talep hem israf için 4 algoritmanın adil eğitim süresiyle MAE, RMSE ve R² performans karşılaştırmasını şeffaf biçimde sunuyoruz."*

---

## 🌟 4. BÖLÜM: Bu Projenin Diğer Projelerden Farkı (Hocaya Kısa Sunum)

### ✅ Öne Çıkan 5 Farkımız
1. **Sıfır donanım maliyeti:** Winnow, Orbisk ve Leanpath gibi ticari sistemler pahalı kamera ve akıllı terazi donanımı gerektirir; bizim sistemimiz %100 yazılım tabanlı, açık kaynak ve ücretsizdir.
2. **2 aşamalı proaktif karar akışı:** Çoğu proje çöpe atıldıktan sonra ölçüm yapar veya kullanıcıdan talep girmesini ister; biz yemek pişirilmeden önce **talebi tahmin edip (Random Forest)** ardından israf riskini hesaplıyoruz.
3. **Asimetrik maliyet optimizasyonu (Newsvendor):** Eksik kalma (75 ₺/kg) ile fazla pişirme (35 ₺/kg) maliyetlerini eşit saymak yerine 1.000 senaryolu canlı simülasyonla en düşük maliyetli üretim miktarını buluyoruz.
4. **Tek sayı değil, tam risk ve açıklama paketi:** Noktasal israf tahmininin yanında **P50/P90 risk tavanları**, **israf nedeni sınıflandırması** ve **Yerel XAI** (kararın kg cinsinden gerekçesi) sunuyoruz.
5. **Tahminde durmayıp aksiyon üretmesi:** Artacak yemek için **EPA Gıda Kurtarma Hiyerarşisine** göre menüye ve miktara özel kurtarma adımları öneriyoruz.

### ⚠️ Dürüst Sınırlılıklar (Gelecek Çalışmalar)
* Gerçek üniversite turnike/kazan verisi yerine Kaggle'dan yemekhane olarak filtrelenmiş açık veri (360 gün / 1.532 temiz kayıt) kullanıldı; kurum verisi bağlandığında saniyeler içinde yeniden eğitilebilir.
* Yemek bazlı popülerlik puanı, kamera/terazi IoT entegrasyonu ve otomatik Meteoroloji/Akademik Takvim API bağlantısı sonraki sürüme bırakıldı.

### 🎙️ Hocaya Hazır 30 Saniyelik Özet
> *"Hocam, ticari sistemler (Winnow, Leanpath) yüksek maliyetli kamera ve terazi donanımıyla servis sonrası atığı ölçerken, standart akademik çalışmalar da genelde tek bir regresyon tahminiyle sınırlı kalıyor. Biz sıfır donanım maliyetiyle **üretim öncesi** 2 aşamalı talep-israf tahmini, 1.000 senaryolu Newsvendor maliyet optimizasyonu, P50/P90 risk sınırları, Yerel XAI açıklaması ve EPA kurtarma planını tek bir modüler yazılımda birleştirdik. Mevcut temel sınırımız gerçek üniversite turnike verisinin olmaması; ancak mimarimiz kurumun kendi CSV verisi bağlandığında saniyeler içinde adapte olabilecek şekilde tasarlandı."*
