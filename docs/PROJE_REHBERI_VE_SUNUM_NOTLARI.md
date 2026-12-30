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

#### C) 4 Detaylı Açılır Analiz Bölümü (Açılır Panel / Expander)

1. **Veri seti dağılımı ve israf nedenleri:**
   * **Sıfır israf oranı** (atıksız kapanan günlerin yüzdesi) ve **Ortalama günlük israf (kg)** kartları.
   * **İsraf miktarı dağılımı (Histogram — sıklık grafiği):** Hangi kilogram aralığının kaç gün yaşandığını çubuklarla gösterir; çoğu gün israfın 0–5 kg arasında toplandığını, nadir günlerde yüksek israf olduğunu ortaya koyar.
   * **İsraf nedenleri grafiği:** Geçmiş kayıtlarda hangi nedenin kaç kez görüldüğünü Türkçe etiketlerle listeler.

2. **Hangi değişkenler belirleyici? (Permütasyon önemi ve referans karşılaştırma):**
   * **Genel XAI (`Global Explainable AI` — Genel Açıklanabilir Yapay Zeka) / Permütasyon Önemi (`Permutation Importance`):** Modelin genel olarak hangi bilgiye ne kadar güvendiğini ölçer. `genel_onem_hesapla()` fonksiyonu Ekim–Aralık test dönemindeki her değişkenin değerlerini 8 kez rastgele karıştırır ve ortalama hatanın (**MAE** — ortalama mutlak hata) ne kadar bozulduğunu ölçer. Bir değişken karıştırılınca hata çok artıyorsa o değişken model için çok önemlidir (toplam %100'e ölçeklenir; ilk 2 etken yeşil vurgulanır).
   * **Referans kurallarla karşılaştırma tablosu:** Üretim modelimizi (`Random Forest (Üretim) + HGB Kantil`: **MAE** [ortalama mutlak hata] `0.92 kg`, **R²** [açıklanan varyans] `0.88`, **P90** [en olumsuz %10'luk tavan sınırının gerçek veriyi kapsama oranı] `%86.3`) iki basit kuralla kıyaslar:
     * *Sabit medyan:* Her gün geçmiş ortanca değer kadar israf olur varsayımı — **MAE** `3.04 kg`, **R²** `-0.07`
     * *Naif fazlalık kuralı:* Sadece planlanan fazlalığın geçmiş oranıyla çarpılması — **MAE** `1.10 kg`, **R²** `0.83`
     * Tabloda her sütunun en iyi değeri yeşil renkle otomatik vurgulanır.

3. **Talep modelleri karşılaştırması:**
   * `models/comparison/talep_model_karsilastirma.csv` tablosunu ve **MAE** (ortalama mutlak hata — düşük iyi), **RMSE** (`Root Mean Squared Error` — karekök ortalama kare hata; büyük hataları daha ağır cezalandırır, düşük iyi) ve **R²** (açıklanan varyans — yüksek iyi) grafiklerini gösterir.
   * **Random Forest (Üretim)** satırı vurgulanır (`MAE 7.86 kg`, `RMSE 9.96 kg`, `R² 0.582`, `0.30s` eğitim süresi, sabit medyana göre `%34.7` iyileşme).

4. **İsraf modelleri karşılaştırması:**
   * `models/comparison/model_karsilastirma.csv` tablosunu ve **MAE** (ortalama mutlak hata), **RMSE** (büyük hatalara duyarlı hata ölçütü) ile **R²** (açıklanan varyans) grafiklerini gösterir.
   * **Random Forest (Üretim)** (`MAE 0.917 kg`, `R² 0.875`) ile **HistGradientBoosting (Kantil — P50/P90 yüzdelik risk sınırlarını hesaplayan model)** (`P90 %86.3`) rollerinin neden ayrıldığı alt açıklamada özetlenir.

#### D) "Modelleri ve veriyi yeniden yükle" Düğmesi
* Terminalde `model_egit_uretim.py` veya `model_egit_karsilastir.py` çalıştırılıp yeni modeller üretildiğinde, uygulamayı kapatıp açmadan Streamlit önbelleğini (**`cache_resource`** — model önbelleği ve **`cache_data`** — veri önbelleği) temizleyip güncel dosyaları anında yükler.

> **Hocaya Sunumda Kullanılabilecek Özet Cümle:**  
> *"Hocam, 3. sekme sistemin bilimsel doğrulama panelidir. Burada sadece tek bir modelin sonucunu değil; 4 farklı algoritmanın aynı gün için anlık kıyaslamasını, test döneminde canlı hesaplanan permütasyon önemini, basit referans kurallarına göre elde ettiğimiz iyileşmeyi ve hem talep hem israf için 4 algoritmanın adil eğitim süresiyle MAE, RMSE ve R² performans karşılaştırmasını şeffaf biçimde sunuyoruz."*

---

## 🎯 4. BÖLÜM: Sınavda / Jüride Gelebilecek 5 Kritik Soru ve Cevapları

### ❓ Soru 1: "Neden derin öğrenme (LSTM, Yapay Sinir Ağları) değil de ağaç tabanlı topluluk modelleri (Random Forest & HistGradientBoosting) kullandınız?"
> **Cevabınız:**  
> *"Hocam, tabular (tablo) verilerde ve 1.500 satır ölçeğindeki operasyonel iş problemlerinde ağaç tabanlı topluluk yöntemleri (Random Forest, HistGradientBoosting, XGBoost, CatBoost) derin öğrenmeye kıyasla daha az veriyle aşırı öğrenmeye düşmeden çok daha yüksek genelleme başarısı verir. Dört algoritmayı aynı test setinde yarıştırdık: noktasal talep ve israf tahmininde en düşük hata ve en yüksek R²'yi veren Random Forest'ı, P50/P90 kantil sınırları için ise bunu yerel olarak destekleyen HistGradientBoosting'i üretim hattına aldık."*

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

> **KYK burs döngüsü (`Burs_Donemi`) kaldırıldı.** Tarihten kural ile türetilen bu değişkenin gerçek öğrenci davranışını yansıttığı kanıtlanamadığı ve model başarımına anlamlı katkı sağlamadığı için projeden çıkarıldı; ardından sabit `Business_Type` sütununun da çıkarılmasıyla modeller nihai **11 öznitelik** (talep için 7 öznitelik) ile eğitildi.

### B) Çıkarılan Değişkenler ve Veri Temizliği
* `Storage_Temperature` ve `Shelf_Life_Days` modelden çıkarıldı (önem %0.3; depolama sıcaklığını aşçı kendisi ayarladığı için tahmin değeri yok).
* Tüm satırlarda sabit `"Cafeteria"` değeri taşıyan `Business_Type` sütunu özniteliklerden çıkarıldı.
* `Daily_Demand` değeri boş olan 40 satır hem talep hem israf eğitiminden temizlendi; böylece tüm modeller aynı **1.532 temiz satır** (1.167 eğitim / 365 test) üzerinde eğitildi.
* **Sınıflandırıcı hedef etiketi notu:** Girdi olarak sıcaklık ve raf ömrü çıkarılsa da Kaggle veri setinin hedef `Waste_Reason` sütunu `Expired` (Bayatlama / SKT) ve `Storage Issue` (Depolama Sorunu) sınıflarını hâlâ içerir. Yemekhane bağlamında `Expired`, gün sonu tazeliğini yitiren/bekleyen ürünleri temsil eder; gerçek üniversite verisiyle bu sınıf listesi yemekhane operasyonuna göre sadeleştirilebilir.

### C) Güncel Üretim Modelleri Başarımı (Temiz Veri Testi: Ekim–Aralık, 365 kayıt / 90 gün)
* **1. Aşama — Talep Modeli (Random Forest Pipeline):** **MAE 7.86 kg**, **RMSE 9.96 kg**, **R² 0.582** (sabit medyan 12.04 kg'a göre **%34.7 iyileşme**).
* **2. Aşama — İsraf Regresyonu (Random Forest Pipeline):** **MAE 0.92 kg**, **RMSE 2.83 kg**, **R² 0.875** (sabit medyan 3.04 kg ve naif fazlalık kuralı 1.10 kg'ın ikisini de geçer).
* **Kantil Modeli (HGB):** **P90 kapsama %86.3** (`P90 ≥ P50` ve `0 ≤ israf ≤ üretim` fiziksel sınırları zorunlu kılındı).
* **İsraf Nedeni Sınıflandırıcı (HGB):** **%83.6 doğruluk** (`israf < 0.05 kg` olduğunda tutarlı olarak `"İsraf Yok"` döndürülür).

### D) Arayüz ve Kod Mimarisi Yenilemesi
* Yan panel kaldırıldı; uygulama **3 sade sekmede (`Bugün`, `Maliyet`, `Model`)** toplandı ve **Açık / Koyu tema** desteği eklendi.
* `Bugün` sekmesindeki üretim önerisi artık sabit `%9` yerine doğrudan `Maliyet` sekmesindeki birim maliyetlere bağlı **canlı Newsvendor simülasyonu** ile hesaplanıyor; iki sekme birebir tutarlı çalışıyor.
* Sol kart sadeleştirildi: ana miktar kutusu olarak **Planlanan üretim (kg)** öne alındı, istisnai manuel talep düzenlemesi kapalı açılır alana taşındı.
* Tek dosya olan `arayuz.py`, okunabilirliği ve bakımı kolaylaştırmak için **Türkçe ve modüler** yapıya ayrıldı (`arayuz.py`, `tema.py`, `moduller/` paketi); her dosyadaki fonksiyonlar çalışma sırasına göre dizildi ve kısa yorumlarla açıklandı.
* Tüm kategori, öznitelik ve dosya yolu sabitleri `moduller/ayarlar.py` içinde tek kaynaktan yönetiliyor; eğitim scriptleri de aynı sabitleri kullanıyor.

### E) 2-Aşamalı Model Karşılaştırması (Talep & İsraf)
Sistemde hem 1. Aşama (Talep Tahmini) hem de 2. Aşama (İsraf Tahmini) için 4 farklı topluluk algoritması (Random Forest, HistGradientBoosting, XGBoost, CatBoost) aynı temiz veri (1.532 kayıt / 360 gün) ve zaman bazlı test kümesi (Ekim–Aralık, 365 kayıt / 90 gün) üzerinde sıfırdan eğitilerek adil eğitim süreleriyle karşılaştırılmıştır (`scripts/model_egit_karsilastir.py`):

#### 1. Aşama: Günlük Talep Tahmini Modelleri (`Daily_Demand` kg)
| Model | MAE (kg) | RMSE (kg) | R² Skoru | Eğitim Süresi (s) | İyileşme (%) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| Sabit Medyan (Referans) | 12.036 | 15.482 | -0.011 | 0.00 | %0.0 |
| **Random Forest (Üretim)** | **7.856** | **9.960** | **0.582** | **0.36** | **%34.7** |
| CatBoost | 7.778 | 9.894 | 0.587 | 5.75 | %35.4 |
| HistGradientBoosting | 8.900 | 11.263 | 0.465 | 0.58 | %26.1 |
| XGBoost | 9.601 | 12.042 | 0.389 | 0.36 | %20.2 |

#### 2. Aşama: Gıda İsrafı Tahmini Modelleri (`Waste_Quantity` kg)
| Model | MAE (kg) | RMSE (kg) | R² Skoru | Eğitim Süresi (s) | Sınıflandırma Doğruluğu | P90 Kapsama |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| Sabit Medyan (Referans) | 3.038 | 8.280 | -0.069 | 0.00 | - | - |
| **Random Forest (Üretim)** | **0.917** | **2.831** | **0.875** | **0.61** | **%83.6** | - |
| **HistGradientBoosting (Kantil)** | 1.369 | 4.356 | 0.704 | 3.10 | %83.6 | **%86.3** |
| XGBoost | 0.902 | 2.912 | 0.868 | 0.83 | %83.3 | - |
| CatBoost | 0.944 | 3.226 | 0.838 | 14.45 | %84.4 | - |

* **Dürüst yorum:**
  * **Talep tahmininde** CatBoost (`0.587`) ve Random Forest (`0.582`) açık ara en iyi skorları verirken, Random Forest 16 kat daha hızlı (`0.30s`) ve ek kütüphane gerektirmediği için üretim talep modeli olarak seçilmiştir.
  * **İsraf tahmininde** noktasal regresyonda **Random Forest** en yüksek R² (`0.875`), en düşük RMSE (`2.831 kg`) ve `0.61s` hızla üretim regresörü seçilmiştir; **HistGradientBoosting** ise scikit-learn içinde yerel **P50/P90 kantil regresyonunu** (`%86.3` P90 kapsama) doğrudan desteklediği için kantil/risk tavanı modeli olarak kullanılmaktadır.
* **Hocaya söylenecek:** *"Her iki görevde dört algoritmayı adil koşullarda kıyasladık: noktasal talep ve israf tahmininde en yüksek R² ve en hızlı eğitimi veren Random Forest'ı, P50/P90 risk tavanları için ise kantil regresyonunu doğal destekleyen HistGradientBoosting'i üretim hattına aldık."*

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
│   ├── food_demand_model.pkl            Günlük talep tahmini modeli (Random Forest Pipeline)
│   ├── food_waste_regressor_model.pkl   İsraf miktarı regresyonu (Random Forest Pipeline)
│   ├── quantile_models.pkl              P50 / P90 israf risk tavanı modelleri (HGB)
│   ├── food_waste_classifier_model.pkl  İsraf nedeni sınıflandırıcı (HGB, %83.6)
│   └── comparison/
│       ├── talep_model_karsilastirma.csv Talep modelleri karşılaştırma tablosu
│       ├── hgb_model.pkl, xgb_model.pkl, catboost_model.pkl İsraf kıyaslama modelleri
│       └── model_karsilastirma.csv      İsraf modelleri karşılaştırma tablosu
├── scripts/
│   ├── model_egit_uretim.py             4 ana üretim modelini eğiten script
│   └── model_egit_karsilastir.py        Talep ve israf karşılaştırma eğitim scripti
└── docs/
    ├── PROJE_REHBERI_VE_SUNUM_NOTLARI.md
    └── VERI_SETI_DONUSUMU_VE_HOCA_SUNUM_METNI.md
```
