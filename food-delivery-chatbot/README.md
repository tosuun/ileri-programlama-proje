# 🎓 Gazi Üniversitesi - Akıllı Yemek Sipariş Asistanı (AI Chatbot)

> **"Karnım aç" demeniz yeterli, gerisini yapay zeka halleder.**

Bu proje, **İleri Programlama Ders** projesi kapsamında geliştirilmiş, Doğal Dil İşleme (NLP) teknolojilerini kullanan modern bir yemek sipariş otomasyonudur. Standart butonlu sistemlerin aksine, kullanıcıyla **doğal bir sohbet** kurarak sipariş alır.

---

## 🌟 Projenin Temel Yetenekleri

Sıradan bir sipariş uygulamasından farkımız nedir?

### 1. 🧠 Doğal Dil Anlama (NLU) & Dialogflow Entegrasyonu

Kullanıcı robot gibi konuşmak zorunda değil. Sistem şu cümleleri anlayabilir:

- _"Canım çok fena İskender çekti"_ (Sipariş İsteği)
- _"Yanına bir de bol köpüklü Ayran ekle"_ (Siparişi Güncelleme)
- _"Vazgeçtim, Ayran kalsın sadece Şalgam olsun"_ (Ürün Çıkarma/Değiştirme)
- _"Siparişim nerede kaldı?"_ (Durum Sorgulama)

### 2. 🪄 Yazım Hatalarını Düzeltme (Fuzzy Matching)

Kullanıcı yanlış yazsa bile Python backend'imiz (`difflib`) devreye girer ve ne demek istediğini anlar:

- _"Lahmacın"_ ➡️ **Lahmacun**
- _"Iskndr"_ ➡️ **İskender**
- _"Kolaa"_ ➡️ **Kola**

### 3. 💡 Akıllı Öneri Sistemi ( Recommendation Engine)

Sadece sipariş almaz, garson gibi öneride bulunur:

- Biri **Kebap** isterse ➡️ _"Yanına buz gibi bir Şalgam Suyu veya Ayran ister misiniz?"_
- Biri **İskender** isterse ➡️ _"İskenderin üzerine Künefe yemek adettendir, ekleyelim mi?"_
- Biri **Künefe** isterse ➡️ _"Tatlıdan sonra bir Çay ikram edelim mi?"_

### 4. 🛒 Akıllı Sepet Hafızası (Session Management)

Kullanıcı araya başka sorular sıkıştırsa bile (Örn: "Fiyatı ne kadar?") bot sepetteki ürünleri unutmaz. Sohbet sonunda tüm istekleri birleştirip tek bir sipariş fişi oluşturur.

### 5. 👨‍🍳 Canlı Mutfak Paneli (Real-time Dashboard)

Arka planda (Backend) oluşan siparişler anında Mutfak Ekranına düşer.

- **Durum Yönetimi:** Hazırlanıyor ➡️ Yolda ➡️ Teslim Edildi.
- **İstatistik:** Toplam tutar ve sipariş içeriği anlık görüntülenir.

---

## 🏗️ Teknik Mimari

Proje modern bir **Microservice** mantığıyla 4 ana katmandan oluşur:

1.  **AI Katmanı (Google Dialogflow):** Beyin. Kelimeleri intent (niyet) ve entity (varlık) olarak ayıklar.
2.  **Backend (Python FastAPI):** Kas ve İskelet. Dialogflow'dan gelen veriyi işler, veritabanına yazar, mantıksal kararları (öneri vs.) verir.
3.  **Veritabanı (SQLite):** Hafıza. Menü, fiyatlar ve geçmiş siparişleri tutar.
4.  **Frontend (HTML/JS):** Yüz. Kullanıcının botla konuştuğu ve aşçının siparişleri gördüğü arayüz.

---

## 🛠️ Kurulum ve Çalıştırma Rehberi

Bilgisayarınızda Python yüklü olması yeterlidir.

### 1. Gerekli Kütüphaneleri Yükleyin

Terminale şu kodu yapıştırın:

```bash
pip install -r requirements.txt
```

### 2. Veritabanını Hazırlayın

Menüleri ve tabloları oluşturmak için tek seferlik çalıştırın:

```bash
python create_db.py
```

_(Ekranda "Database created" yazısını göreceksiniz)_

### 3. Sunucuyu Başlatın 🚀

Yapay zeka motorunu ateşlemek için:

```bash
python -m uvicorn main:app --reload
```

### 4. Arayüzü Açın

`frontend` klasöründeki **`index.html`** dosyasına çift tıklayın.

---

## 🧪 Test Senaryoları (Hocamız İçin Örnekler)

Sistemi denerken şu akışı izleyebilirsiniz:

1.  **Menü Kontrolü:** _"Menüde neler var?"_
2.  **Sipariş Başlangıcı:** _"Bana bir buçuk Adana lütffen"_ (Lütfen'i yanlış yazsanız da anlar)
3.  **Ek Ekleme:** _"Yanına şalgam da olsun"_
4.  **Fiyat Sorma:** _"Peki İskender ne kadar?"_ (Sepet silinmez, hafızada tutulur)
5.  **Öneri Testi:** _"Künefe alayım"_ (Bot hemen Çay önerecektir)
6.  **Bitiriş:** _"Siparişi tamamla"_
7.  **Sonuç:** Sağ taraftaki Mutfak Ekranına siparişin düştüğünü gözlemleyin.

---

**Geliştiriciler:** [İsminiz / Grubunuz]
**Ders:** İleri Programlama Projesi
**Kurum:** Gazi Üniversitesi
