import duckdb
import pandas as pd
import os
import sys

PROJE_DIZINI = os.path.dirname(os.path.abspath(__file__))
EXCEL_KLASORU = os.path.join(PROJE_DIZINI, "2015-2025_ARASI_TUM_RAPORLAR")
VERITABANI_DOSYASI = os.path.join(PROJE_DIZINI, "patoloji_veri_sentetik.db")

DOSYALAR = [
    {"dosya": "2015.XLS", "yil": 2015},
    {"dosya": "2016.XLS", "yil": 2016},
    {"dosya": "2017.XLS", "yil": 2017},
    {"dosya": "2018.XLS", "yil": 2018},
    {"dosya": "2019.XLS", "yil": 2019},
    {"dosya": "2020.XLS", "yil": 2020},
    {"dosya": "2021.XLS", "yil": 2021},
    {"dosya": "2022_1.XLS", "yil": 2022},
    {"dosya": "2022_2.XLS", "yil": 2022},
    {"dosya": "2023_1.XLS", "yil": 2023},
    {"dosya": "2023_2.XLS", "yil": 2023},
    {"dosya": "2024_1.XLS", "yil": 2024},
    {"dosya": "2024_2.XLS", "yil": 2024},
    {"dosya": "2025.XLS", "yil": 2025}
]

def excel_oku(dosya_yolu, yil):
    try:
        # Eski .XLS dosyalarını pywin32 olmadan okumak için en esnek yöntem
        engine = 'xlrd' if dosya_yolu.lower().endswith('.xls') else 'openpyxl'
        df = pd.read_excel(dosya_yolu, engine=engine, dtype=str)
        df['yil'] = int(yil)
        return df
    except Exception as e:
        print(f"  HATA: {dosya_yolu} okunurken hata oluştu: {e}")
        return None

def main():
    print("="*55)
    print("  Patoloji Veritabanı — Excel Veri Aktarım Sihirbazı")
    print("="*55)
    
    if not os.path.exists(EXCEL_KLASORU):
        print(f"\nHata: Excel klasörü bulunamadı: {EXCEL_KLASORU}")
        input("Devam etmek için Enter'a basın...")
        sys.exit(1)

    tum_veriler = []
    for i, kayit in enumerate(DOSYALAR, 1):
        dosya_yolu = os.path.join(EXCEL_KLASORU, kayit["dosya"])
        if not os.path.exists(dosya_yolu):
            continue
        print(f"[{i}/{len(DOSYALAR)}] {kayit['dosya']} işleniyor...")
        df = excel_oku(dosya_yolu, kayit["yil"])
        if df is not None:
            tum_veriler.append(df)

    if not tum_veriler:
        print("HATA: Okunacak Excel dosyası bulunamadı.")
        input("Çıkmak için Enter'a basın...")
        sys.exit(1)

    print(f"\nTüm arşiv verileri birleştiriliyor...")
    birlesik = pd.concat(tum_veriler, ignore_index=True)
    print(f"   Toplam Ham Kayıt Satırı: {len(birlesik):,}")

    print(f"Veritabanına yazılıyor...")
    con = duckdb.connect(VERITABANI_DOSYASI)
    con.execute("DROP TABLE IF EXISTS raporlar")
    con.execute("CREATE TABLE raporlar AS SELECT * FROM birlesik")
    con.execute("CREATE INDEX IF NOT EXISTS idx_tani     ON raporlar(tani)")
    con.execute("CREATE INDEX IF NOT EXISTS idx_yil      ON raporlar(yil)")
    con.execute("CREATE INDEX IF NOT EXISTS idx_hizmet   ON raporlar(hizmet_birimi)")
    con.execute("CREATE INDEX IF NOT EXISTS idx_protokol ON raporlar(protokol_no)")
    
    toplam = con.execute("SELECT COUNT(*) FROM raporlar").fetchone()[0]
    con.close()
    
    print(f"\n✔ Aktarım başarıyla tamamlandı! Toplam kayıt: {toplam:,}")
    print(f"Oluşturulan Dosya: {VERITABANI_DOSYASI}\n")

if __name__ == "__main__":
    main()