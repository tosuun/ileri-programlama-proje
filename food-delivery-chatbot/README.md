# 🎓 Gazi Üniversitesi - Yemek Sipariş Chatbot Projesi

Bu proje, **Gazi Üniversitesi** öğrencileri ve personeli için geliştirilmiş yapay zeka destekli bir yemek sipariş asistanıdır. Kullanıcıların doğal dilde ("Karnım çok aç, bir İskender gönder") sipariş vermesini sağlar ve mutfak ekibi için anlık bir yönetim paneli sunar.

## 🚀 Özellikler

- **yapay Zeka (NLP):** "1 Adana, 2 Ayran" gibi karışık siparişleri tek seferde anlar.
- **Akıllı Öneri Sistemi:** Kebap isteyene Şalgam, Tatlı isteyene Çay önerir.
- **Hata Toleransı:** "Lahmacın" gibi yanlış yazımları otomatik düzeltir.
- **Gazi Temalı Arayüz:** Üniversitemizin renkleriyle (Mavi/Lacivert) tasarlanmış modern bir Web Arayüzü.
- **Canlı Mutfak Ekranı:** Gelen siparişleri anlık görür, "Yola Çıkar" veya "Teslim Et" diyebilirsiniz.
- **Sipariş Silme:** Hatalı siparişleri mutfak ekranından tek tıkla silebilirsiniz.

---

## 🛠️ Kurulum (Sıfırdan Başlayanlar İçin)

Projenin çalışması için bilgisayarınızda **Python** yüklü olmalıdır.

### 1. Dosyaları İndirin

Proje klasörünü bilgisayarınıza indirin veya `git clone` ile çekin.
Klasörün içine girin:

```bash
cd food-delivery-chatbot
```

### 2. Gerekli Kütüphaneleri Yükleyin

Terminali açın ve şu komutu yapıştırın:

```bash
pip install -r requirements.txt
```

_(Bu işlem FastAPI, Uvicorn, SQLite gibi gerekli araçları yükler.)_

### 3. Veritabanını Oluşturun

Menü ve sipariş tablolarını oluşturmak için şu komutu çalıştırın:

```bash
python create_db.py
```

_Ekranda "Database created and seeded successfully" yazısını görmelisiniz._

---

## ▶️ Projeyi Çalıştırma

Projeyi her başlatmak istediğinizde sadece şu adımı yapmanız yeterlidir:

### 1. Sunucuyu Başlatın

Terminalde şu komutu yazın ve Enter'a basın:

```bash
python -m uvicorn main:app --reload
```

Terminalde `Application startup complete` yazısını gördüğünüzde sunucu hazırdır.

### 2. Arayüzü Açın

Bilgisayarınızda `frontend` klasörüne gidin ve **`index.html`** dosyasına çift tıklayın (Tarayıcıda açılacaktır).

---

## 🧪 Nasıl Kullanılır?

Karşınıza iki bölümlü bir ekran gelecek:

1.  **Sol Taraf (Sohbet Simülatörü):**

    - Sanki bir müşteriymiş gibi buraya yazın:
    - _"Menüde neler var?"_
    - _"Fiyatlar nasıl?"_
    - _"Bana 2 tane Lahmacun, 1 tane de Ayran ekle"_
    - _"Siparişi tamamla"_
    - _"Vazgeçtim iptal et"_

2.  **Sağ Taraf (Mutfak Ekranı):**
    - Sipariş tamamlandığında buraya düşer.
    - **🛵 Yola Çıkar:** Sipariş durumunu değiştirir.
    - **✅ Teslim Et:** Siparişi kapatır.
    - **🗑️ Sil:** Siparişi iptal eder.

---

## 🔧 Geliştiriciler İçin Notlar

- **Backend:** `main.py` (FastAPI framework)
- **Veritabanı:** `db_helper.py` (SQLite veritabanı işlemleri)
- **Frontend:** `frontend/script.js` (Simülasyon ve API bağlantısı)
- **Dialogflow Entegrasyonu:** Gerçek bir Dialogflow ajanına bağlamak için `dialogflow_guide.md` dosyasını okuyun.

---

## ☁️ Dialogflow Entegrasyonu (İsteğe Bağlı)

Botunuzu sadece yerel simülatörle değil, gerçek Dialogflow (Google) altyapısıyla kullanmak isterseniz:

### 1. Dış Dünyaya Açılın (Ngrok)

Dialogflow'un sizin bilgisayarınızdaki koda erişebilmesi için `ngrok` kullanmalısınız.

1.  Yeni bir terminal açın.
2.  Şu komutu yazın:
    ```bash
    ngrok http 8000
    ```
3.  Ekranda çıkan **Forwarding** adresini kopyalayın (Örn: `https://a1b2-c3d4.ngrok-free.app`).

### 2. Dialogflow Ayarları

1.  [Dialogflow Console](https://dialogflow.cloud.google.com/) adresine gidin.
2.  Sol menüden **Fulfillment** sekmesine tıklayın.
3.  **Enabled** butonunu açın.
4.  **URL** kısmına kopyaladığınız ngrok adresini yapıştırın ve sonuna `/` eklediğinizden emin olun (Örn: `https://a1b2-c3d4.ngrok-free.app/`).
5.  En alttan **Save** butonuna basın.

### 3. Varlıkları (Entities) Yükleyin

Menüdeki yemekleri (Lahmacun, Kebap vb.) Dialogflow'a tanıtmak için proje klasöründeki `food_items.csv` dosyasını Dialogflow > Entities > Upload bölümünden yükleyebilirsiniz.

**Hazırlayan:** [İsminiz / Grubunuz]
**Ders:** İleri Programlama Projesi
**Kurum:** Gazi Üniversitesi
