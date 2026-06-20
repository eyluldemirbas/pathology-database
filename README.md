# 📊 Patoloji Veri Havuzu & Dashboard Sorgu Sistemi

Bu proje; yüksek hacimli patoloji kliniklerinin ham ve yapılandırılmamış (unstructured) arşiv verilerini analitik bir veri tabanına dönüştürmek, saliseler içinde sorgulamak ve popülasyon bazlı dinamik istatistikler üretmek amacıyla geliştirilmiş **açık kaynak kodlu ve taşınabilir (on-premise)** bir klinik enformatik aracıdır.

Sistem, internet bağlantısına ihtiyaç duymadan tamamen yerel bilgisayarınızda (`localhost`) çalışır ve KVKK regülasyonlarına %100 tam uyum sağlar.

## ✨ Özellikler

- **Saliselik Büyük Veri Sorgulama:** Sütun tabanlı (column-oriented) DuckDB mimarisi ile yüz binlerce satırda anlık metin arama.
- **Gelişmiş Filtreleme:** Tanı, epikriz, makroskobi ve mikroskobi metinlerinde mantıksal operatörler (`VE`, `VEYA`, `HARİÇ`) ile çok katmanlı arama.
- **Dinamik Popülasyon Analitiği:** Filtreleme sonuçlarına göre anlık medyan yaş, ortalama yaş, cinsiyet oranları ve en sık görülen lokalizasyon analizleri.
- **Kronolojik Hasta Takibi:** Aynı protokole sahip hastaların geçmiş arşiv raporlarının (mükerrer biyopsiler) tek tıkla kronolojik dökümü.
- **Veri Güvenliği (KVKK):** Veriler hiçbir bulut sistemine gönderilmez, izole ve yerel döngüde işlenir.

## 🛠️ Sistem Mimarisi

Sistem bileşenleri aşağıdaki tak-çalıştır teknolojilerden oluşmaktadır:
- **Veri Tabanı:** DuckDB (Embedded Analytical Database)
- **Arka Plan (Backend):** Python (Native HTTP Server)
- **Ön Yüz (Frontend):** Vanilla JS, CSS3, HTML5 (Modern, hafif ve duyarlı tasarım)

## 📦 Kurulum ve Çalıştırma

Projenin bilgisayarınızda çalışabilmesi için minimum **Python 3.x** yüklü olmalıdır.

1. **Bağımlılıkları Kurun ve Veri Tabanını Hazırlayın:**
   Projeyi indirdikten sonra klasör içindeki `1_KURULUM_VE_AKTAR.bat` dosyasına çift tıklayın. Bu adım kütüphaneleri yükleyecek ve demo gösterimi için otomatik olarak **15.000 adet sentetik patoloji raporu** üretecektir.
   
2. **Dashboard'u Başlatın:**
   `2_DASHBOARD_AC.bat` dosyasını çalıştırın. Tarayıcınız otomatik olarak `http://localhost:8765` adresinde açılacaktır.
Not: Sisteme yüklenecek dosyaların konumlarının import_to_duckdb dosyasında konumlarının belirtilmesi gerekmektedir. Sistem, bu dosyaları tespit edemediği takdirde otomatik olarak, sistemi veriler olmadan denemenizi sağlayan sentetik bir veritabanı oluşturur.

## 📄 Lisans

Bu proje [MIT Lisansı](LICENSE) altında lisanslanmıştır. Tamamen ücretsiz olarak kişisel veya kurumsal arşivler için özelleştirilebilir, geliştirilebilir ve dağıtılabilir.
