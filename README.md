# 🍽️ Yemekhane Talep & Gıda İsrafı Tahmin ve Karar Destek Sistemi

Bu proje, üniversite/kurum yemekhanelerinde oluşan gıda israfını en aza indirmek ve günlük porsiyon talebini doğru tahmin etmek amacıyla makine öğrenmesi modelleriyle desteklenmiş etkileşimli bir karar destek sistemidir.

## 🚀 Özellikler
- **2 Aşamalı Talep ve İsraf Tahmini (`Bugün`):** Random Forest talep tahmini, `Maliyet` sekmesiyle senkron canlı Newsvendor üretim önerisi, fiziksel sınır garantili (`0 ≤ israf ≤ üretim`, `P90 ≥ P50`) israf/kantil tahmini, neden sınıflandırması, yerel XAI ve EPA gıda kurtarma önerileri.
- **Maliyet Optimizasyonu (`Maliyet`):** Fazla/eksik üretim birim maliyetlerine göre 1.000 senaryolu Monte Carlo Newsvendor simülasyonu (değişiklikler `Bugün` sekmesine anında yansır).
- **Model Başarımı ve Kıyaslama (`Model`):** Veri seti analizi, permütasyon önemi ve 4 algoritmanın (Random Forest, HistGradientBoosting, XGBoost, CatBoost) adil eğitim süreleriyle karşılaştırması.
- **Modern Arayüz:** Açık/koyu tema destekli, modüler Türkçe kod yapısına sahip Streamlit ve Plotly arayüzü.

## 🛠️ Kurulum

1. Depoyu klonlayın:
```bash
git clone https://github.com/SeyitAltintas/BitirmeProjesi.git
cd BitirmeProjesi
```

2. Gerekli kütüphaneleri yükleyin:
```bash
pip install -r requirements.txt
```

3. Uygulamayı çalıştırın:
```bash
streamlit run arayuz.py
```
*(Windows kullanıcıları doğrudan `baslat.bat` dosyasını çalıştırabilir.)*

## 📁 Proje Yapısı
```
arayuz.py                    Ana uygulama giriş noktası (3 sekme: Bugün, Maliyet, Model)
tema.py                      Açık/koyu tema CSS'i, kart bileşenleri, SVG ikonlar ve Plotly grafikleri
baslat.bat                   Windows için hızlı başlatma
requirements.txt             Bağımlılıklar
moduller/                    Modüler uygulama paketi (çalışma sırasına göre dizili)
├── ayarlar.py               Dosya yolları, kategori/öznitelik sabitleri, Türkçe etiketler, EPA kataloğu
├── veri_yukleyici.py        Önbellekli model (.pkl) ve veri (CSV) yükleme
├── analiz.py                Talep/israf tahmini, yerel XAI, Newsvendor simülasyonu ve permütasyon önemi
├── sekme_bugun.py           1. Sekme: Günlük koşullar, tahmin, XAI ve kurtarma önerileri
├── sekme_maliyet.py         2. Sekme: Birim maliyetler ve optimum üretim eğrisi
└── sekme_model.py           3. Sekme: Başarım metrikleri, çoklu model kıyaslaması ve veri analizi
data/                        Ham (Kaggle) ve işlenmiş yemekhane veri setleri
models/                      Üretim modelleri (.pkl); models/comparison/ içinde HGB, XGBoost, CatBoost
scripts/                     Üretim (`model_egit_uretim.py`) ve karşılaştırma (`model_egit_karsilastir.py`) eğitim scriptleri
docs/                        Proje rehberi ve sunum notları
```
- Üretim modellerini yeniden eğitmek için: `python scripts/model_egit_uretim.py`
- Model karşılaştırmasını yeniden üretmek için: `python scripts/model_egit_karsilastir.py`

---

## 👥 Ekip Olarak Ortak Çalışma Rehberi (Adım Adım)

Bu bölüm, projeyi iki veya daha fazla kişi geliştirirken kodların karışmaması ve senkronize kalınması için hazırlanmıştır.

### 1. Adım: Arkadaşı Depoya Ortak (Collaborator) Olarak Ekleme *(Tek Seferlik)*
Arkadaşınızın kod gönderebilmesi (`git push`) için depoya yazma izninin olması gerekir:
1. **Seyit (Depo Sahibi):** GitHub'da depoya gidin: [github.com/SeyitAltintas/BitirmeProjesi](https://github.com/SeyitAltintas/BitirmeProjesi)
2. Yukarıdaki sekmelerden **Settings** > sol menüden **Collaborators** seçeneğine tıklayın.
3. **Add people** butonuna basarak arkadaşınızın GitHub kullanıcı adını veya e-postasını yazıp davet gönderin.
4. **Arkadaşı:** E-postasına gelen bağlantıdan veya GitHub bildirimlerinden **Accept Invitation** (Daveti Kabul Et) butonuna tıklamalıdır.

---

### 2. Adım: Arkadaşın Projeyi Bilgisayarına İndirmesi *(Tek Seferlik)*
Arkadaşınız bilgisayarında bir klasör açıp (örneğin Masaüstü) terminal/komut satırında şu komutları çalıştırır:

```bash
# 1. Depoyu bilgisayara klonlayın (indirin)
git clone https://github.com/SeyitAltintas/BitirmeProjesi.git

# 2. Proje klasörünün içine girin
cd BitirmeProjesi

# 3. Gerekli Python kütüphanelerini kurun
pip install -r requirements.txt

# 4. Projeyi çalıştırıp test edin
streamlit run arayuz.py
```

---

### 3. Adım: Günlük Çalışma Döngüsü (Altın Kurallar)

#### ⚠️ Kural 1: Kod Yazmaya Başlamadan Önce HER ZAMAN Çekin!
Arkadaşınız bir şey yüklemiş olabilir. Bilgisayarınızdaki kodun güncel olduğundan emin olmak için kod yazmaya başlamadan önce terminalde mutlaka şunu çalıştırın:
```bash
git pull
```

#### 🚀 Kural 2: Kodunuzu Yazdıktan Sonra GitHub'a Gönderme
Kodunuzu yazdınız, test ettiniz ve çalıştığından emin oldunuz. Sırasıyla şu 3 komutu verin:
```bash
# 1. Yapılan tüm değişiklikleri ekleyin
git add .

# 2. Ne yaptığınızı anlatan bir mesaj ile kaydedin
git commit -m "Arayuze yeni filtreleme butonu eklendi"

# 3. GitHub'a yukleyin
git push
```

---

### 4. Adım: Daha Güvenli Çalışma Yöntemi (Branch / Dal Kullanımı)
İkiniz aynı anda farklı dosyalar üzerinde çalışırken birbirinizin kodunu ezmemek için **Branch (Dal)** açarak çalışmanız önerilir:

1. **Yeni bir dal açın ve o dala geçin:**
   ```bash
   git checkout -b ozellik-grafikler
   ```
2. **Kodlarınızı yazın, kaydedin ve commit edin:**
   ```bash
   git add .
   git commit -m "Grafik tasarimi yenilendi"
   ```
3. **Kendi dalınızı GitHub'a gönderin:**
   ```bash
   git push origin ozellik-grafikler
   ```
4. **GitHub'da Birleştirme (Pull Request):**
   - GitHub'a girdiğinizde sarı bir bildirimle **"Compare & pull request"** butonu görürsünüz.
   - Bu butona basıp birleştirme isteği açın. Diğer kişi kodu inceleyip **"Merge pull request"** diyerek ana koda (`main`) ekler.
5. **Ana dala geri dönmek ve güncel hali almak için:**
   ```bash
   git checkout main
   git pull
   ```

---

### 5. Adım: Çakışma (Merge Conflict) Olursa Ne Yapmalı?
İkiniz de aynı dosyanın aynı satırını değiştirip göndermeye çalışırsanız Git `CONFLICT (content)` uyarısı verir.

**Çözümü çok basittir:**
1. VS Code'da çakışan dosyayı açtığınızda Git size şu seçenekleri sunar:
   - *Accept Current Change* (Sizin yazdığınız kalsın)
   - *Accept Incoming Change* (Arkadaşınızın yazdığı kalsın)
   - *Accept Both Changes* (Her ikisi de kalsın)
2. Doğru olanı seçip dosyayı kaydedin.
3. Ardından tekrar:
   ```bash
   git add .
   git commit -m "Cakisma cozuldu"
   git push
   ```

---

### 📋 Hızlı Komut Özeti (Cheat Sheet)

| Komut | Ne İşe Yarar? |
|---|---|
| `git pull` | GitHub'daki en güncel kodları bilgisayarınıza indirir. |
| `git status` | Hangi dosyalarda değişiklik yaptığınızı listeler. |
| `git add .` | Değiştirdiğiniz dosyaları göndermeye hazırlar. |
| `git commit -m "mesaj"` | Değişiklikleri yerel olarak onaylar ve etiketler. |
| `git push` | Commit edilmiş kodları GitHub'a yükler. |
| `git checkout -b <dal-adi>` | Yeni bir çalışma dalı (branch) açar. |
| `git checkout main` | Ana dala geri döner. |
