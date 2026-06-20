import duckdb
import random
import pandas as pd
import os

PROJE_DIZINI = os.path.dirname(os.path.abspath(__file__))
VERITABANI_DOSYASI = os.path.join(PROJE_DIZINI, "patoloji_veri_sentetik.db")

# Gelişmiş dashboard filtrelerini ve klinik branşları besleyecek zengin vaka havuzu
VAKA_SABLONLARI = [
    # --- MEME LOKALİZASYONU (1-6) ---
    {
        "tani": "İnvaziv duktal karsinom, Nottingham Grade 2. Tümör çapı 2.4 cm. Cerrahi sınırlar tümör serbesttir. Aksiller lenf nodlarında metastaz izlenmedi (0/12).",
        "kod_tanimi": "Meme, sol, mastektomi", "topografi_kodu": "C50.9",
        "morfoloji_kod_tanim": "İnvaziv duktal karsinom", "morfoloji_kod": "8500/3",
        "epkriz": "E-Kaderin ile pozitif, ER: (+, %90 güçlü), PR: (+, %70 orta), Her2: (1+), Ki-67: %25.",
        "makroskobi": "Sol mastektomi materyali. Üst dış kadranda 2.5x2.2 cm boyutlarında, kesit yüzü kirli beyaz renkli, sert kıvamda tümöral lezyon izlendi.",
        "mikroskobi": "Yapılan kesitlerde tubulus oluşumu gösteren, pleomorfik nükleuslu invaziv tümör hücreleri izlendi.", "cinsiyet": "K", "yas_range": (35, 80), "birim": "Genel Cerrahi"
    },
    {
        "tani": "İnvaziv lobüler karsinom, Nottingham Grade 2. Eşlik eden in situ lobüler karsinom (LCIS) odakları mevcuttur. Cerrahi sınırlar serbesttir.",
        "kod_tanimi": "Meme, sağ, parsiyel rezeksiyon", "topografi_kodu": "C50.8",
        "morfoloji_kod_tanim": "İnvaziv lobüler karsinom", "morfoloji_kod": "8520/3",
        "epkriz": "E-Kaderin nükleer ve sitoplazmik ekspresyon kaybı saptanmıştır. ER: (+, %95), PR: (+, %60), Her2: (0), Ki-67: %15.",
        "makroskobi": "Sağ meme parsiyel eksizyon materyali. Kesitinde 1.8 cm çapında, sınırları belirsiz, sert, grimsi beyaz renkli alan.",
        "mikroskobi": "Tek sıralı hücre zincirleri (kızılderili sırası) tarzında infiltrasyon gösteren, küçük, monomorfik malign epitelyal hücreler saptandı.", "cinsiyet": "K", "yas_range": (45, 85), "birim": "Genel Cerrahi"
    },
    {
        "tani": "Meme musinöz karsinomu (Tip B). Tümör çapı 3.1 cm. Cerrahi sınırlar temizdir. Aksiller lenf nodları negatiftir (0/5).",
        "kod_tanimi": "Meme, sol, lumpektomi", "topografi_kodu": "C50.4",
        "morfoloji_kod_tanim": "Musinöz karsinom", "morfoloji_kod": "8480/3",
        "epkriz": "Histomorfolojik olarak geniş müsin gölleri içinde yüzen hafif atipik tümör hücre adaları izlenmiştir. ER ve PR güçlü pozitif, Her2 negatiftir.",
        "makroskobi": "Sol lumpektomi materyali. Kesit yüzeyinde 3.1 cm çapında, iyi sınırlı, jelatinöz kıvamda, parlak gri-pembe renkli kitle.",
        "mikroskobi": "Bol ekstrasellüler müsin birikimi içeren stromada yerleşmiş küçük, üniform nükleuslu neoplastik hücre kümeleri görüldü.", "cinsiyet": "K", "yas_range": (50, 78), "birim": "Genel Cerrahi"
    },
    {
        "tani": "Medüller özellikler gösteren invaziv karsinom. Tümör çapı 2.8 cm. Yoğun lenfoplazmasiter infiltrasyon dikkat çekmektedir.",
        "kod_tanimi": "Meme, sağ, mastektomi", "topografi_kodu": "C50.1",
        "morfoloji_kod_tanim": "Medüller karsinom, NOS", "morfoloji_kod": "8510/3",
        "epkriz": "Triple negatif fenotip (ER: 0, PR: 0, Her2: 0). E-Kaderin pozitif. Yoğun intratümöral lenfosit varlığı (TILs) ile medüller karsinom benzeri morfoloji.",
        "makroskobi": "Sağ mastektomi materyali. Areola arkasında 2.8 cm çapında, yumuşak kıvamda, etsi, sınırlı kitle.",
        "mikroskobi": "Belirgin pleomorfizm ve sık mitoz gösteren, sinsityal tabakalar oluşturan iri malign epitelyal hücreler ile yoğun lenfosit infiltrasyonu izlendi.", "cinsiyet": "K", "yas_range": (30, 65), "birim": "Genel Cerrahi"
    },
    {
        "tani": "Meme tübüler karsinomu. Tümör çapı 0.9 cm. Histolojik Grade 1. Cerrahi sınırlar serbesttir.",
        "kod_tanimi": "Meme, sol, eksizyon", "topografi_kodu": "C50.2",
        "morfoloji_kod_tanim": "Tübüler karsinom", "morfoloji_kod": "8211/3",
        "epkriz": "Tümör kesitlerinde miyoepitel tabakası izlenmemiştir (p63 ve Calponin negatif). ER/PR güçlü pozitif, Ki-67 %3 gibi çok düşük bir orandadır.",
        "makroskobi": "Sol meme üst iç kadran eksizyonu. Kesitinde 0.9 cm çapında, yıldızsı (stellat) görünümlü, sert, gri renkli odak.",
        "mikroskobi": "Tek sıralı küboidal hücrelerle döşeli, köşeli (angüle) tübüllerden oluşan, miyoepitel tabakası içermeyen infiltratif neoplazi.", "cinsiyet": "K", "yas_range": (40, 70), "birim": "Genel Cerrahi"
    },
    {
        "tani": "Metaplastik karsinom, skuamöz komponent içeren tip. Tümör çapı 4.2 cm. Histolojik derece yüksek (Grade 3). Necroz mevcuttur.",
        "kod_tanimi": "Meme, sağ, mastektomi", "topografi_kodu": "C50.9",
        "morfoloji_kod_tanim": "Metaplastik karsinom, NOS", "morfoloji_kod": "8575/3",
        "epkriz": "Geniş skuamöz diferansiyasyon alanları (Pan-CK ve p40 pozitif). ER, PR ve Her2 negatiftir (Triple negatif karsinom sınıfı).",
        "makroskobi": "Sağ mastektomi materyali. Alt dış kadranda 4.2 cm çapında, kesit yüzü kistik dejenerasyon ve nekroz odakları gösteren kirli beyaz kitle.",
        "mikroskobi": "Yüksek dereceli iğsi hücreler ile belirgin keratinizasyon ve atipi gösteren skuamöz karsinom alanlarının birlikteliği saptandı.", "cinsiyet": "K", "yas_range": (45, 82), "birim": "Genel Cerrahi"
    },

    # --- MİDE LOKALİZASYONU (7-12) ---
    {
        "tani": "Adenokarsinom, taşlı yüzük hücreli komponent içeren, zayıf diferansiye (Grade 3). Tümör serozayı aşmıştır (pT4a). Omentum majusta tümör infiltrasyonu izlenmedi.",
        "kod_tanimi": "Mide, subtotal gastrektomi", "topografi_kodu": "C16.9",
        "morfoloji_kod_tanim": "Taşlı yüzük hücreli karsinom", "morfoloji_kod": "8490/3",
        "epkriz": "İmmünohistokimyasal incelemede tümör hücrelerinde Pan-CK güçlü pozitif, Her2: (0) negatif saptanmıştır. Ki-67 proliferasyon indeksi %75'tir.",
        "makroskobi": "Subtotal gastrektomi materyali. Küçük kurvatur yerleşimli, 5.2x4.5 cm boyutlarında, ülserovejetan, mukozal kıvrımları silmiş kitle izlendi.",
        "mikroskobi": "Mide duvar katmanlarında diffüz infiltrasyon gösteren, sitoplazmaları geniş ve musin ile dolu, nükleusu çevreye itilmiş taşlı yüzük hücre morfolojisinde malign tümör hücreleri izlendi.", "cinsiyet": "K", "yas_range": (40, 75), "birim": "Genel Cerrahi"
    },
    {
        "tani": "Adenokarsinom, intestinal tip, orta derecede diferansiye (Grade 2). Tümör muskularis propriayı invaze etmiştir (pT2). Cerrahi sınırlar temizdir.",
        "kod_tanimi": "Mide, total gastrektomi", "topografi_kodu": "C16.3",
        "morfoloji_kod_tanim": "Adenokarsinom, NOS", "morfoloji_kod": "8140/3",
        "epkriz": "Her2: (3+) Güçlü membranöz pozitiflik saptanmıştır (Trastuzumab tedavisine aday vaka). Pan-CK pozitif, CEA aktiftir.",
        "makroskobi": "Total gastrektomi materyali. Antrum yerleşimli 3.5 cm çapında, kenarları kalkık, ortası ülserize kitle.",
        "mikroskobi": "Mide mukozasından başlayıp muskularis propriaya uzanan, atipik kolumnar hücrelerle döşeli düzensiz glandüler yapılar izlendi.", "cinsiyet": "E", "yas_range": (55, 80), "birim": "Genel Cerrahi"
    },
    {
        "tani": "Gastrointestinal Stromal Tümör (GİST). Tümör çapı 5.8 cm. Mitoz sayısı: 4 / 50 BKA. Cerrahi sınırlar serbesttir.",
        "kod_tanimi": "Mide, kama (wedge) rezeksiyon", "topografi_kodu": "C16.2",
        "morfoloji_kod_tanim": "Gastrointestinal stromal tümör", "morfoloji_kod": "8936/3",
        "epkriz": "CD117 (c-kit) ve DOG1 pozitif; CD34 pozitif, S100 ve Desmin negatiftir. Fletcher risk sınıflamasına göre orta riskli gruptadır.",
        "makroskobi": "Mide kama rezeksiyon materyali. Submukoza yerleşimli, 5.8x4.2 cm boyutlarında, iyi sınırlı, etsi kıvamda kanama odakları içeren kitle.",
        "mikroskobi": "İğsi hücrelerin oluşturduğu fasiküler ve girdap benzeri yapılar, hafif nükleer pleomorfizm saptandı.", "cinsiyet": "E", "yas_range": (50, 75), "birim": "Genel Cerrahi"
    },
    {
        "tani": "Mide primer nöroendokrin tümörü, Grade 2 (A tipi mukozal karsinoid). Tümör çapı 1.5 cm. Muskularis propriaya invazedir.",
        "kod_tanimi": "Mide, polipektomi ve eksizyon", "topografi_kodu": "C16.1",
        "morfoloji_kod_tanim": "Nöroendokrin tümör, Grade 2", "morfoloji_kod": "8240/3",
        "epkriz": "Sinaptofizim ve Kromogranin güçlü pozitif. Ki-67 indeksi %8 saptanmıştır (Grade 2). Hipergastrinemi ve kronik atrofik gastrit zemini izlenmiştir.",
        "makroskobi": "Mide korpus yerleşimli, 1.5 cm çapında, üzeri ülsere sesil polipoid lezyon.",
        "mikroskobi": "Tuz-biber kromatinli, uniform nükleuslu, yuvarlak hücrelerin oluşturduğu trabeküler ve insüler tümöral infiltrasyon odakları.", "cinsiyet": "K", "yas_range": (45, 70), "birim": "Genel Cerrahi"
    },
    {
        "tani": "Mide primer malign lenfoması, Marjinal Zon B-Hücreli Lenfoma (MALT Lenfoma). Helikobakter pilori (+) ilişkili.",
        "kod_tanimi": "Mide, endoskopik biyopsi", "topografi_kodu": "C16.9",
        "morfoloji_kod_tanim": "MALT lenfoma", "morfoloji_kod": "9699/3",
        "epkriz": "CD20, CD79a pozitif; CD5, CD10, CD23 ve Cyclin D1 negatiftir. Belirgin lenfoepitelyal lezyonlar saptanmıştır.",
        "makroskobi": "Topluca 0.6 cc hacminde mukoza parçaları. Tümü 2 kasette takibe alındı.",
        "mikroskobi": "Laminapropriada diffüz infiltrasyon oluşturan, sentrosit benzeri küçük neoplastik lenfositler ve gastrik bezlerin invazyonu (lenfoepitelyal lezyon).", "cinsiyet": "E", "yas_range": (40, 75), "birim": "Gastroenteroloji"
    },
    {
        "tani": "Skuamöz hücreli karsinom komponenti içeren adenoskuamöz karsinom. Tümör subserozayı invaze etmiştir. Derecesi yüksek (Grade 3).",
        "kod_tanimi": "Mide, total gastrektomi", "topografi_kodu": "C16.0",
        "morfoloji_kod_tanim": "Adenoskuamöz karsinom", "morfoloji_kod": "8560/3",
        "epkriz": "Glandüler alanlarda Pan-CK ve CEA, skuamöz alanlarda p40 ve p63 nükleer pozitiflik göstermiştir. Her iki komponent de malign karakterdedir.",
        "makroskobi": "Kardiya-özofagus bileşkesi yerleşimli, 4.8 cm çapında, sert, infiltratif ülseröz kitle.",
        "mikroskobi": "Glandüler yapılar oluşturan adenokarsinom alanları ile intrasitoplazmik keratinizasyon gösteren malign skuamöz hücre adalarının birlikteliği.", "cinsiyet": "E", "yas_range": (60, 85), "birim": "Genel Cerrahi"
    },

    # --- KOLON LOKALİZASYONU (13-18) ---
    {
        "tani": "Adenokarsinom, orta derecede diferansiye (Grade 2). Tümör subserozal yağlı dokuyu invaze etmiştir (pT3). Diseke edilen 18 adet lenf nodunun 2 adedinde tümör metastazı saptanmıştır (pN1a).",
        "kod_tanimi": "Kolon, sağ, sağ hemikolektomi", "topografi_kodu": "C18.2",
        "morfoloji_kod_tanim": "Adenokarsinom, NOS", "morfoloji_kod": "8140/3",
        "epkriz": "Mismatch Repair (MMR) protein ekspresyon paneli: MLH1, PMS2, MSH2 ve MSH6 ile nükleer pozitiflik korunmuş olup mikrosatellit instabilite saptanmamıştır (MSS). K-RAS mutasyon analizi için blok yönlendirilmiştir.",
        "makroskobi": "Sağ hemikolektomi materyali. Çekum yerleşimli 4.5x3.8 cm boyutlarında, lümene doğru vejetan, kesit yüzü kirli grimsi beyaz renkli tümöral kitle izlendi.",
        "mikroskobi": "Glandüler yapılar oluşturan, belirgin nükleer atipi ve nükleol belirginliği gösteren, muskularis propriayı aşmış infiltratif epitelyal tümör hücreleri izlendi.", "cinsiyet": "E", "yas_range": (50, 85), "birim": "Genel Cerrahi"
    },
    {
        "tani": "Müsinöz karsinom (Müsinöz komponent > %60). Tümör perikolik yağlı dokuyu infiltre etmiştir (pT3). Lenf nodları negatiftir (0/15).",
        "kod_tanimi": "Kolon, sol, sol hemikolektomi", "topografi_kodu": "C18.6",
        "morfoloji_kod_tanim": "Müsinöz adenokarsinom", "morfoloji_kod": "8480/3",
        "epkriz": "MLH1 ve PMS2 nükleer ekspresyon kaybı izlenmiştir (MSI-High ile uyumlu). BRAF V600E mutasyon analizi önerilir.",
        "makroskobi": "Sol hemikolektomi materyali. Çıkan kolon yerleşimli 6.0 cm çapında, yumuşak, jelatinöz, parlak görünümde infiltratif kitle.",
        "mikroskobi": "Geniş ekstrasellüler müsin havuzları ve bu havuzlar içinde yer yer şeritler ve serbest gruplar oluşturan malign kolumnar hücreler.", "cinsiyet": "K", "yas_range": (45, 80), "birim": "Genel Cerrahi"
    },
    {
        "tani": "Sessiz serrat adenom / polip (SSA/P). Displazi izlenmemiştir. Malignite bulgusu saptanmadı.",
        "kod_tanimi": "Kolon, çekum, polipektomi", "topografi_kodu": "C18.0",
        "morfoloji_kod_tanim": "Serrat adenom", "morfoloji_kod": "8213/0",
        "epkriz": "Kript tabanlarında lateral dallanmalar, L ve T şeklinde genişlemeler (serrat mimari) izlenmiştir. Kompleks displazi ve invazyon saptanmadı.",
        "makroskobi": "0.8 cm çapında kirli sarı renkli sesil polipoid doku parçası. Tümü takibe alındı.",
        "mikroskobi": "Yüzey epiteli ve kriptlerde testere dişi (serrat) görünümü, kript tabanlarında asimetrik dilatasyonlar ve yatay büyüme paternleri saptandı.", "cinsiyet": "K", "yas_range": (35, 70), "birim": "Gastroenteroloji"
    },
    {
        "tani": "Nöroendokrin Karsinom, küçük hücreli tip (Yüksek Dereceli). Tümör subserozayı aşmış, cerrahi sınır komşuluğu göstermektedir.",
        "kod_tanimi": "Rektum, anterior rezeksiyon", "topografi_kodu": "C20.9",
        "morfoloji_kod_tanim": "Küçük hücreli nöroendokrin karsinom", "morfoloji_kod": "8041/3",
        "epkriz": "Sinaptofizim güçlü pozitif, Kromogranin fokal pozitif, CD56 pozitif. Ki-67 indeksi %90 saptanmıştır. Geniş koagülasyon nekrozu izlenmiştir.",
        "makroskobi": "Rektum rezeksiyonu. Anal girimin 8 cm proksimalinde 5.5 cm çapında, ülsere, kırılgan, nekrotik kitle.",
        "mikroskobi": "Dar sitoplazmalı, nükleolleri belirsiz, ezilme artefaktı gösteren, hiperkromatik küçük neoplastik hücrelerin oluşturduğu solid tabakalar.", "cinsiyet": "E", "yas_range": (55, 82), "birim": "Genel Cerrahi"
    },
    {
        "tani": "Medüller karsinom. Tümör yoğun intratümöral ve peritümöral lenfositik infiltrasyon içermektedir. Cerrahi sınırlar salimdir.",
        "kod_tanimi": "Kolon, sağ hemikolektomi", "topografi_kodu": "C18.3",
        "morfoloji_kod_tanim": "Medüller karsinom, NOS", "morfoloji_kod": "8512/3",
        "epkriz": "Calretinin pozitif ekspresyon saptanmıştır (Medüller karsinom için karakteristik özellik). MSH2 ve MSH6 nükleer pozitif, MLH1 negatiftir.",
        "makroskobi": "Çıkan kolon yerleşimli, 7.2 cm çapında, ekzofitik, etsi, sınırları belirgin, pembe-gri kitle.",
        "mikroskobi": "Gland yapısı oluşturmayan, sinsityal tabakalar halinde dizilen, veziküle nükleuslu iri hücreler ve aralarında çok yoğun lenfosit toplulukları saptandı.", "cinsiyet": "K", "yas_range": (60, 90), "birim": "Genel Cerrahi"
    },
    {
        "tani": "Taşlı yüzük hücreli karsinom (Diffüz infiltratif tip). Tümör kolon duvarını katetmiş, perikolik yağa uzanmaktadır. Çok sayıda lenf nodu metastazı mevcuttur.",
        "kod_tanimi": "Kolon, transvers hemikolektomi", "topografi_kodu": "C18.4",
        "morfoloji_kod_tanim": "Taşlı yüzük hücreli karsinom", "morfoloji_kod": "8490/3",
        "epkriz": "Pan-CK ve CK20 güçlü pozitif, E-Kaderin negatiftir. Agresif seyirli, lenfanjitis karsinomatoza ile uyumlu infiltrasyon paterni.",
        "makroskobi": "Transvers kolon segmenti. Duvarı diffüz olarak kalınlaşmış, lümeni daraltmış, sert, linitisplastika benzeri infiltrasyon sahası.",
        "mikroskobi": "Tek tek veya küçük gruplar halinde dağılmış, sitoplazması intrastoplazmik musin vakuolü ile genişlemiş, nükleusu kenara itilmiş taşlı yüzük hücreleri.", "cinsiyet": "E", "yas_range": (35, 65), "birim": "Genel Cerrahi"
    },

    # --- AKCİĞER LOKALİZASYONU (19-24) ---
    {
        "tani": "Adenokarsinom, asiner patern ağırlıklı, orta derecede diferansiye (Grade 2). Plevral invazyon mevcuttur (PL1). Bronşiyal cerrahi sınır salimdir. Diseke edilen 7 adet hiler lenf nodunda metastaz saptanmadı (0/7).",
        "kod_tanimi": "Akciğer, sol üst lob, lobektomi", "topografi_kodu": "C34.1",
        "morfoloji_kod_tanim": "Adenokarsinom, NOS", "morfoloji_kod": "8140/3",
        "epkriz": "İmmünohistokimyasal profil: TTF-1 ve Napsin-A pozitif; p40 ve sitokeratin 5/6 (CK5/6) negatiftir. Bu bulgular primer akciğer adenokarsinomu tanısını desteklemektedir. EGFR mutasyon analizi ve ALK/ROS1 bakılması amacıyla doku moleküler patolojiye yönlendirilmiştir.",
        "makroskobi": "Sol üst lobektomi materyali. Parankim kesitinde plevranın hemen altında yerleşimli, 3.2 cm çapında, düzensiz sınırlı, grimsi antrakotik renkli tümöral kitle izlendi.",
        "mikroskobi": "Pleomorfik nükleuslu, belirgin nükleollü küboidal/kolumnar hücrelerin oluşturduğu glandüler ve asiner yapılar ile plevral elastik lamina invazyonu saptandı.", "cinsiyet": "E", "yas_range": (45, 78), "birim": "Göğüs Cerrahisi"
    },
    {
        "tani": "Skuamöz hücreli karsinom, keratinize tip, orta derecede diferansiye (Grade 2). Cerrahi sınırlar salimdir.",
        "kod_tanimi": "Akciğer, sağ alt lobektomi", "topografi_kodu": "C34.3",
        "morfoloji_kod_tanim": "Skuamöz hücreli karsinom, NOS", "morfoloji_kod": "8070/3",
        "epkriz": "p40, p63 ve CK5/6 güçlü nükleer/sitoplazmik pozitiflik göstermiştir. TTF-1 ve Napsin-A negatiftir. Skuamöz diferansiyasyon kesinleşmiştir.",
        "makroskobi": "Sağ alt lob. Ana bronş lümenini dolduran, 4.0 cm çapında, gri-beyaz renkli, yer yer kazeifiye nekroz içeren ülsere kitle.",
        "mikroskobi": "Geniş sitoplazmalı hücrelerden oluşan kordonlar, hücreler arası köprüler (dezmozomlar) ve belirgin keratin boynuzları/incileri izlendi.", "cinsiyet": "E", "yas_range": (50, 80), "birim": "Göğüs Cerrahisi"
    },
    {
        "tani": "Küçük hücreli akciğer karsinomu. Bronşiyal marjin, lenfanjitis karsinomatoza ile uyumlu malign hücre infiltrasyonu göstermektedir.",
        "kod_tanimi": "Akciğer, sol alt lob, rezeksiyon", "topografi_kodu": "C34.3",
        "morfoloji_kod_tanim": "Küçük hücreli karsinom", "morfoloji_kod": "8041/3",
        "epkriz": "CD56, Sinaptofizim ve TTF-1 pozitif; Kromogranin fokal zayıf reaktiftir. Ki-67 indeksi %95 saptanmıştır. Azzopardi efekti (damar duvarlarında DNA birikimi) izlenmiştir.",
        "makroskobi": "Sol alt lob parankimi. Merkez yerleşimli, 5.2 cm çapında, infiltratif sınırlı, yumuşak, krem-gri renkli, yaygın nekrotik kitle.",
        "mikroskobi": "Dar sitoplazmalı, nükleol içermeyen, hiperkromatik nükleuslu, kalıplanma (molding) gösteren küçük neoplastik hücre tabakaları saptandı.", "cinsiyet": "E", "yas_range": (55, 85), "birim": "Göğüs Cerrahisi"
    },
    {
        "tani": "Tipik Karsinoid Tümör (Nöroendokrin Tümör, Grade 1). Tümör çapı 1.8 cm. Mitoz saptanmadı. Nekroz izlenmedi.",
        "kod_tanimi": "Akciğer, bronşiyal biyopsi ve segmentektomi", "topografi_kodu": "C34.0",
        "morfoloji_kod_tanim": "Tipik karsinoid", "morfoloji_kod": "8240/3",
        "epkriz": "Sinaptofizim, Kromogranin-A ve CD56 güçlü difüz pozitif. Ki-67 proliferasyon indeksi %1'dir. Mitoz ve nekroz yokluğu ile tipik karsinoid.",
        "makroskobi": "Segmentektomi materyali. Bronş lümeni içine doğru ekzofitik büyüme gösteren, 1.8 cm çapında, düzgün sınırlı, pembe-sarı renkli polipoid kitle.",
        "mikroskobi": "İnce vasküler stroma ile ayrılmış, tuz-biber nükleer kromatinli, üniform küçük yuvarlak hücrelerin oluşturduğu organoid ve adasal büyüme paternleri saptandı.", "cinsiyet": "K", "yas_range": (30, 60), "birim": "Göğüs Cerrahisi"
    },
    {
        "tani": "Atipik Karsinoid Tümör (Nöroendokrin Tümör, Grade 2). Tümör çapı 2.5 cm. Mitoz sayısı: 4 / 10 BKA. Fokal punktat nekroz alanları mevcuttur.",
        "kod_tanimi": "Akciğer, sağ üst lobektomi", "topografi_kodu": "C34.1",
        "morfoloji_kod_tanim": "Atipik karsinoid", "morfoloji_kod": "8249/3",
        "epkriz": "Nöroendokrin markerlar pozitif. Ki-67 indeksi %12 saptanmıştır. Mitoz sayısı ve nekroz varlığı ile tipik karsinoidden ayrılır.",
        "makroskobi": "Sağ üst lob parankimi. Periferik yerleşimli, 2.5 cm çapında, lobüle sınırlı, gri-kahverengi kitle odakları.",
        "mikroskobi": "Organoid mimariyi koruyan ancak yer yer nükleer atipi, pleomorfizm, küçük punktat nekrozlar ve artmış mitotik aktivite gösteren nöroendokrin hücre infiltrasyonu.", "cinsiyet": "K", "yas_range": (40, 72), "birim": "Göğüs Cerrahisi"
    },
    {
        "tani": "Büyük hücreli nöroendokrin karsinom (LCNEC). Yüksek dereceli malignite. Geniş harabiyet ve nekroz odakları izlenmiştir.",
        "kod_tanimi": "Akciğer, sol akciğer, pnömonektomi", "topografi_kodu": "C34.9",
        "morfoloji_kod_tanim": "Büyük hücreli nöroendokrin karsinom", "morfoloji_kod": "8013/3",
        "epkriz": "Hücreler iri morfolojidedir ancak nöroendokrin markerlar (Sinaptofizim, CD56) pozitiftir. TTF-1 fokal reaktiftir. Ki-67 proliferasyon oranı %60'tır.",
        "makroskobi": "Sol pnömonektomi materyali. Akciğer parankimini büyük oranda harap eden, 8.5 cm boyutlarında, kavitasyonlu, gri-sarı renkli kitle.",
        "mikroskobi": "Kaba kromatinli, belirgin nükleollü, geniş sitoplazmalı iri hücrelerin oluşturduğu trabeküler ve palizatlanan kitle adaları ile yaygın nekroz sahaları.", "cinsiyet": "E", "yas_range": (55, 80), "birim": "Göğüs Cerrahisi"
    },

    # --- BEYİN / MSS LOKALİZASYONU (25-30) ---
    {
        "tani": "Glioblastom (Glioblastoma, IDH-wildtype, WHO Grade 4).",
        "kod_tanimi": "Beyin, sağ temporal, kraniyotomi eksizyon", "topografi_kodu": "C71.2",
        "morfoloji_kod_tanim": "Glioblastom, NOS", "morfoloji_kod": "9440/3",
        "epkriz": "İmmünohistokimyasal çalışmada tümör hücrelerinde GFAP ile güçlü diffüz pozitiflik saptanmıştır. IDH1 R132H mutasyonu negatiftir (wild-type). ATRX korunmuştur. p53 aberran ekspresyon göstermiştir. Ki-67 indeksi yaklaşık %40 saptanmıştır.",
        "makroskobi": "Topluca 3x2.5 cc hacminde, kirli beyaz-pembe renkli, yer yer yumuşak kıvamda, hemoraji ve nekroz içeren doku parçaları. Tümü takibe alındı.",
        "mikroskobi": "Belirgin pleomorfizm gösteren atipik astrositer tümör hücrelerinin infiltrasyonu izlendi. Dokuda geniş coğrafi nekroz alanları, nekroz çevresinde tümör hücrelerinin palizatlanması (pseudopalisading) ve belirgin mikrovasküler proliferasyon odakları saptandı.", "cinsiyet": "E", "yas_range": (45, 80), "birim": "Beyin Cerrahisi"
    },
    {
        "tani": "Menenjiyom (Meningioma, WHO Grade 1, Meningotelyal tip). Beyin parankim invazyonu saptanmadı.",
        "kod_tanimi": "Beyin zarı, dura, parasagittal kitle eksizyonu", "topografi_kodu": "C70.0",
        "morfoloji_kod_tanim": "Meningotelyal menenjiyom", "morfoloji_kod": "9531/0",
        "epkriz": "EMA ve Vimentin pozitif, Progesteron Reseptörü (PR) pozitif saptanmıştır. Ki-67 indeksi %2'dir. Benign gidişli meningotelyal tümör ile uyumludur.",
        "makroskobi": "Dura tabanına yapışık, 4.0x3.5 cm boyutlarında, gri-pembe renkli, sert, lobüle kitle.",
        "mikroskobi": "Sitoselüler sınırları belirsiz, sitoplazmaları geniş hücrelerin oluşturduğu konsantrik girdap (whorl) mimarisi ve psammom cisimcikleri saptandı.", "cinsiyet": "K", "yas_range": (40, 75), "birim": "Beyin Cerrahisi"
    },
    {
        "tani": "Oligodendrogliyom, IDH-mutant ve 1p/19q-kodelete (WHO Grade 2).",
        "kod_tanimi": "Beyin, sol frontal, eksizyon", "topografi_kodu": "C71.1",
        "morfoloji_kod_tanim": "Oligodendrogliyom, NOS", "morfoloji_kod": "9450/3",
        "epkriz": "IDH1 R132H pozitif, ATRX korunmuş nükleer ekspresyon gösterdi. P53 negatiftir. Moleküler olarak 1p/19q kodelesyonu saptanmış olup oligodendrogliyom ile tam uyumludur.",
        "makroskobi": "Topluca 2.5 cc hacminde gri-beyaz renkli, jelatinöz, yumuşak parankim parçaları.",
        "mikroskobi": "Yuvarlak üniform nükleuslu, nükleus etrafında berrak halesi olan (sahanda yumurta görünümü) tümör hücreleri ve tavuk teli (chicken-wire) benzeri ince kapiller vasküler ağ saptandı.", "cinsiyet": "E", "yas_range": (35, 60), "birim": "Beyin Cerrahisi"
    },
    {
        "tani": "Pilositik Astrositom (WHO Grade 1). Malignite kriterleri izlenmemiştir.",
        "kod_tanimi": "Serebellum, beyincik, kitle eksizyonu", "topografi_kodu": "C71.6",
        "morfoloji_kod_tanim": "Pilositik astrositom", "morfoloji_kod": "9421/1",
        "epkriz": "GFAP pozitif, S100 pozitif. Ki-67 proliferasyon oranı %1'dir. Rosenthal lifleri ve granüler cisimcikler histomorfolojiyi doğrulamaktadır.",
        "makroskobi": "Serebelluma ait kistik materyal parçasında 1.5 cm boyutlarında duvar nodülü (mural nodül) izlendi.",
        "mikroskobi": "Bifazik yerleşim gösteren; saç benzeri ince uzantıları olan iğsi pilositer hücreler, mikrokistik alanlar, parlak eozinofilik Rosenthal lifleri.", "cinsiyet": "K", "yas_range": (5, 25), "birim": "Beyin Cerrahisi"
    },
    {
        "tani": "Medulloblastom, klasik tip (WHO Grade 4). Sık atipik mitoz ve apoptozis odakları.",
        "kod_tanimi": "Serebellum, posterior fossa eksizyonu", "topografi_kodu": "C71.6",
        "morfoloji_kod_tanim": "Medulloblastom, NOS", "morfoloji_kod": "9470/3",
        "epkriz": "Synaptophysin fokal pozitif, CD56 pozitif, Neu-N fokal aktiftir. Ki-67 proliferasyon indeksi %65 saptanmıştır. Çocukluk çağı embryonal tümörü.",
        "makroskobi": "Dördüncü ventrikül yerleşimli, 3.5 cm çapında, kırılgan, grimsi pembe renkli, yumuşak tümör dokuları.",
        "mikroskobi": "Dar sitoplazmalı, hiperkromatik nükleuslu küçük yuvarlak mavi hücrelerin oluşturduğu tabakalar ve Homer-Wright rozetleri saptandı.", "cinsiyet": "E", "yas_range": (3, 18), "birim": "Beyin Cerrahisi"
    },
    {
        "tani": "Ependimom, klasik tip (WHO Grade 2). Beyin omurilik sıvısı (BOS) takibi önerilir.",
        "kod_tanimi": "Beyin, dördüncü ventrikül eksizyonu", "topografi_kodu": "C71.7",
        "morfoloji_kod_tanim": "Ependimom, NOS", "morfoloji_kod": "9391/3",
        "epkriz": "GFAP pozitif, EMA ile karakteristik 'noktasal/ring-like' sitoplazmik pozitiflik saptanmıştır. Ki-67 oranı %5 civarındadır.",
        "makroskobi": "Ventrikül içi yerleşimli, 2.2 cm çapında, papiller ve granüler yüzeyli, gri renkli doku parçaları.",
        "mikroskobi": "Kan damarları etrafında nükleussuz zonlar oluşturan perivasküler pseudorozetler ve epandimal rozet yapıları içeren uniform neoplastik hücre proliferasyonu.", "cinsiyet": "K", "yas_range": (10, 45), "birim": "Beyin Cerrahisi"
    },

    # --- DERİ / CİLT LOKALİZASYONU (31-36) ---
    {
        "tani": "Malign Melanom. Breslow tümör kalınlığı: 2.4 mm, Clark Seviyesi: IV. Ülserasyon: Mevcuttur (+). Mitoz: 6/mm2. Yakın cerrahi sınır serbesttir (0.4 cm).",
        "kod_tanimi": "Deri, sırt, geniş eksizyon", "topografi_kodu": "C44.5",
        "morfoloji_kod_tanim": "Malign melanom, NOS", "morfoloji_kod": "8720/3",
        "epkriz": "Tümör hücrelerinde S100, Melan-A, SOX10 bit HMB45 ile güçlü diffüz sitoplazmik pozitiflik saptanmıştır. Pan-CK negatiftir. BRAF V600 mutasyon analizi için patoloji bloğu moleküler laboratuvara yönlendirilmiştir.",
        "makroskobi": "Sırt bölgesine ait cilt-cilt altı eksizyon materyali. Cilt yüzeyinde 1.8x1.2 cm boyutlarında, düzensiz sınırlı, siyah-kahverengi renk alacası gösteren, üzeri hafif ülserize nodüler lezyon izlendi.",
        "mikroskobi": "Atipik melanositlerin dermis içinde yuvalar ve düzensiz tabakalar halinde infiltrasyonu izlendi. Hücrelerde belirgin pleomorfizm, iri nükleol ve intrasitoplazmik melanin pigmenti dikkati çekti.", "cinsiyet": "E", "yas_range": (30, 70), "birim": "Dermatoloji"
    },
    {
        "tani": "Bazal Hücreli Karsinom, nodüler tip. Derin ve lateral cerrahi sınırlar tümör serbesttir.",
        "kod_tanimi": "Deri, burun kanadı, eksizyon", "topografi_kodu": "C44.3",
        "morfoloji_kod_tanim": "Bazal hücreli karsinom, NOS", "morfoloji_kod": "8090/3",
        "epkriz": "Histomorfolojik bulgular bütünüyle nodüler tip bazal hücreli karsinom ile uyumlu olup cerrahi sınırlar salimdir.",
        "makroskobi": "Burun bölgesinden alınan 1.1 cm çapında cilt elipsi. Merkezinde 0.4 cm çapında incimsi, nodüler lezyon.",
        "mikroskobi": "Dermise uzanan bazaloid hücre adaları, adaların periferinde hücrelerde dik palizatlanma ve tümör adaları çevresinde stroma retraksiyonu görüldü.", "cinsiyet": "E", "yas_range": (50, 85), "birim": "Dermatoloji"
    },
    {
        "tani": "Skuamöz Hücreli Karsinom (Deri), akantolitik varyant, orta derecede diferansiye. Derin cerrahi sınıra tümör mesafesi 0.3 cm'dir.",
        "kod_tanimi": "Deri, skalp (saçlı deri), eksizyon", "topografi_kodu": "C44.4",
        "morfoloji_kod_tanim": "Skuamöz hücreli karsinom, NOS", "morfoloji_kod": "8070/3",
        "epkriz": "p40 ve p63 nükleer pozitif, CK5/6 güçlü sitoplazmik pozitiftir. Tümör hücrelerinde yer yer kohezyon kaybı (akantoliz) izlenmiştir.",
        "makroskobi": "Saçlı deri bölgesine ait 2.5 cm çapında ülsere, krutlu, sert tabanlı lezyon içeren cilt eksizyonu.",
        "mikroskobi": "Dermise infiltrasyon gösteren, geniş eozinofilik sitoplazmalı atipik skuamöz epitel hücre adaları ve hücrelerin ortasında akantolitik yarıklar.", "cinsiyet": "E", "yas_range": (60, 90), "birim": "Dermatoloji"
    },
    {
        "tani": "Atipik fibrokzantom (AFX). Tümör cerrahi sınırlarına en yakın 0.2 cm mesafenedir.",
        "kod_tanimi": "Deri, baş-boyun, eksizyon", "topografi_kodu": "C44.3",
        "morfoloji_kod_tanim": "Atipik fibrokzantom", "morfoloji_kod": "8830/1",
        "epkriz": "İmmünohistokimyasal incelemede iğsi atipik hücreler CD10 ve SMA ile pozitif; Cytokeratin, S100, SOX10, p40 ve Desmin ile negatif saptanmıştır.",
        "makroskobi": "Cilt-cilt altı eksizyon materyali. Cilt yüzeyinde 1.5 cm çapında, ülserize, nodüler lezyon izlendi.",
        "mikroskobi": "Dermiste yerleşimli, belirgin pleomorfizm gösteren, atipik mitozlar içeren histiyositoid ve iğsi hücrelerin oluşturduğu tümöral infiltrasyon izlendi.", "cinsiyet": "E", "yas_range": (60, 90), "birim": "Dermatoloji"
    },
    {
        "tani": "Merkel Hücreli Karsinom. Nöroendokrin karsinom infiltrasyonu subkutanöz yağ dokusuna uzanmaktadır. Vasküler invazyon mevcuttur.",
        "kod_tanimi": "Deri, yanak, eksizyon biyopsisi", "topografi_kodu": "C44.3",
        "morfoloji_kod_tanim": "Merkel hücreli karsinom", "morfoloji_kod": "8247/3",
        "epkriz": "Cytokeratin 20 (CK20) ile tipik 'noktasal/paranükleer dot-like' pozitiflik saptanmıştır. Sinaptofizim pozitif, TTF-1 ve CK7 negatiftir. Agresif seyirli nöroendokrin tümör.",
        "makroskobi": "Yanak bölgesinden 2.0 cm çapında mor-kırmızı renkli hızlı büyüyen nodüler cilt lezyonu.",
        "mikroskobi": "Dermisi dolduran, dar sitoplazmalı, ince granüler kromatinli küçük yuvarlak hücrelerin oluşturduğu solid tabakalar ve sık mitoz-apoptozis.", "cinsiyet": "K", "yas_range": (65, 92), "birim": "Dermatoloji"
    },
    {
        "tani": "Dermatofibrosarkoma Protuberans (DFSP). Tümör derin subkutan yağ dokusuna parmaksı çıkıntılarla infiltre olmuştur.",
        "kod_tanimi": "Deri, gövde, geniş eksizyon", "topografi_kodu": "C44.5",
        "morfoloji_kod_tanim": "Dermatofibrosarkoma protuberans", "morfoloji_kod": "8832/3",
        "epkriz": "CD34 ile güçlü diffüz pozitiflik saptanmıştır. S100 ve Desmin negatiftir. Fibrosarkomatöz transformasyon alanı izlenmemiştir.",
        "makroskobi": "Gövde cildinde 4.5 cm boyutlarında, üzeri nodüler yapıda, sert, fibrotik görünümde kitle.",
        "mikroskobi": "Dermiste yerleşimli, santral bir odak etrafında girdaplar oluşturan (storiform patern) üniform iğsi hücrelerin yağ dokusuna uzanımı (bal peteği görünümü).", "cinsiyet": "K", "yas_range": (30, 55), "birim": "Dermatoloji"
    },

    # --- MESANE LOKALİZASYONU (37-41) ---
    {
        "tani": "Ürotelyal karsinom, non-invaziv, yüksek dereceli (High Grade Ta). Lamina propria invazyonu saptanmadı.",
        "kod_tanimi": "Mesane, TUR-M", "topografi_kodu": "C67.9",
        "morfoloji_kod_tanim": "Papiller ürotelyal karsinom, yüksek dereceli", "morfoloji_kod": "8120/3",
        "epkriz": "Kesitlerde muskularis propria (detrusor kası) tabakası izlenmiş olup tümör infiltrasyonu saptanmamıştır (Kas tabakası negatif).",
        "makroskobi": "Topluca 2.5 cc hacminde kirli beyaz-kahverengi renkte TUR materyali.",
        "mikroskobi": "Belirgin nükleer atipi, polarite kaybı ve sık mitoz gösteren atipik ürotelyal hücrelerin oluşturduğu papiller yapılar saptandı.", "cinsiyet": "E", "yas_range": (55, 80), "birim": "Üroloji"
    },
    {
        "tani": "Ürotelyal karsinom, invaziv, düşük dereceli (Low Grade pT1). Tümör lamina propriayı invaze etmiştir. Kas tabakası tümör serbesttir.",
        "kod_tanimi": "Mesane, TUR-M rezeksiyon", "topografi_kodu": "C67.4",
        "morfoloji_kod_tanim": "Papiller ürotelyal karsinom, düşük dereceli", "morfoloji_kod": "8120/3",
        "epkriz": "Tümör hücreleri lamina propria bağ dokusu içinde küçük odaklar halinde invazyon yapmıştır. Muskularis propria lifleri korunmuştur.",
        "makroskobi": "Topluca 1.5 cc hacminde pembe-kahverengi kırılgan dokular.",
        "mikroskobi": "Hafif mimari ve nükleer atipi gösteren, kalınlaşmış ürotelyum içeren düzgün papiller yapılar ve lamina propria invazyonu.", "cinsiyet": "E", "yas_range": (50, 75), "birim": "Üroloji"
    },
    {
        "tani": "Mesane skuamöz hücreli karsinomu, saf tip, keratinize (pT3). Yaygın tümör nekrozu mevcuttur.",
        "kod_tanimi": "Mesane, radikal sistektomi", "topografi_kodu": "C67.9",
        "morfoloji_kod_tanim": "Skuamöz hücreli karsinom, NOS", "morfoloji_kod": "8070/3",
        "epkriz": "p40 ve p63 güçlü pozitif; GATA3 negatiftir. Kronik şistozomiyazis veya kronik irritasyon öyküsü ile ilişkili saf skuamöz karsinom.",
        "makroskobi": "Radikal sistektomi. Mesane tabanını dolduran 6.5 cm çapında, sert, ülsere, nekrotik kitle. Mesane dışı yağlı dokuya uzanım mevcuttur.",
        "mikroskobi": "Geniş keratinizasyon alanları, keratin incileri ve mesane duvar kas katmanlarını harap eden infiltratif malign skuamöz epitelyal adalar.", "cinsiyet": "E", "yas_range": (45, 70), "birim": "Üroloji"
    },
    {
        "tani": "Ürotelyal karsinom, plazmasitoid varyant (Yüksek Dereceli, pT2). Oldukça agresif histolojik tip.",
        "kod_tanimi": "Mesane, radikal sistektomi", "topografi_kodu": "C67.5",
        "morfoloji_kod_tanim": "Ürotelyal karsinom, infiltratif", "morfoloji_kod": "8120/3",
        "epkriz": "GATA3 pozitif, CD138 fokal pozitif, E-Kaderin negatiftir (Plazmasitoid varyantın diskohezif doğası ile uyumlu). Muskularis propria infiltrasyonu aktiftir.",
        "makroskobi": "Mesane boynu yerleşimli, mukozayı diffüz kalınlaştırmış, belirgin kitle oluşturmayan infiltratif sertleşme sahası.",
        "mikroskobi": "Plazma hücresini andıran, nükleusu kenara itilmiş, ekzantrik yerleşimli diskohezif malign hücrelerin tek tek ve kordonlar halinde kas invazyonu.", "cinsiyet": "K", "yas_range": (60, 85), "birim": "Üroloji"
    },
    {
        "tani": "Mesane primer adenokarsinomu, enterik tip (pT2). Tümör detrusor kas tabakasına infiltredir.",
        "kod_tanimi": "Mesane, parsiyel sistektomi", "topografi_kodu": "C67.7",
        "morfoloji_kod_tanim": "Adenokarsinom, NOS", "morfoloji_kod": "8140/3",
        "epkriz": "CDX2 ve CK20 pozitif, GATA3 negatiftir. Urankus artığı veya enterik metaplazi kaynaklı primer mesane adenokarsinomu.",
        "makroskobi": "Mesane kubbesi (dom) yerleşimli, 3.0 cm çapında, mukoid kesit yüzeyine sahip ülsere kitle odakları.",
        "mikroskobi": "Kolon adenokarsinomunu andıran, musin üreten silindirik atipik hücrelerle döşeli düzensiz gland yapılarının kas tabakasına infiltrasyonu.", "cinsiyet": "E", "yas_range": (40, 68), "birim": "Üroloji"
    },

    # --- LARİNKS LOKALİZASYONU (42-45) ---
    {
        "tani": "Skuamöz hücreli karsinom, keratinize tip, orta derecede diferansiye (Grade 2). Tümör subglottik mesafeye uzanmaktadır. Cerrahi sınırlar temizdir.",
        "kod_tanimi": "Larinks, total larinjektomi", "topografi_kodu": "C32.0",
        "morfoloji_kod_tanim": "Skuamöz hücreli karsinom, keratinize", "morfoloji_kod": "8071/3",
        "epkriz": "Tümör hücrelerinde Pan-CK, p40 ve p63 ile güçlü pozitiflik saptanmıştır. Histomorfoloji larinksin klasik keratinize skuamöz karsinomu ile uyumludur.",
        "makroskobi": "Total larinjektomi materyali. Sağ vokal kord yerleşimli, 2.3x1.5 cm boyutlarında, ülserovejetan, lümeni daraltan kirli beyaz renkli kitle izlendi.",
        "mikroskobi": "Stroma içinde infiltrasyon gösteren atipik skuamöz epitel hücre adaları ve bu adaların merkezinde belirgin keratin incileri izlendi.", "cinsiyet": "E", "yas_range": (50, 80), "birim": "Kulak Burun Boğaz"
    },
    {
        "tani": "Verrukoz karsinom (WHO Grade 1). Cerrahi sınırlar tümör serbesttir. Oldukça iyi diferansiye varyant.",
        "kod_tanimi": "Larinks, parsiyel larinjektomi", "topografi_kodu": "C32.1",
        "morfoloji_kod_tanim": "Verrukoz karsinom, NOS", "morfoloji_kod": "8051/3",
        "epkriz": "Histolojik olarak atipi minimaldir ancak tümör 'itici' cerrahi sınırlarla (pushing border) derin dokulara ilerlemektedir. Sıklıkla siğil benzeri büyüme gösterir.",
        "makroskobi": "Sol vokal kord üzerinde ekzofitik, siğil benzeri papiller, beyaz renkli, 1.5 cm boyutlarında hiperkeratotik kitle.",
        "mikroskobi": "Belirgin atipi ve anaplazi göstermeyen, iyi diferansiye stratifiye skuamöz epitelin geniş akantotik kordonlar halinde aşağıya doğru itici büyümesi saptandı.", "cinsiyet": "E", "yas_range": (55, 78), "birim": "Kulak Burun Boğaz"
    },
    {
        "tani": "Larinks nöroendokrin karsinomu, atipik karsinoid sınıfı (Grade 2). Supraglottik yerleşim.",
        "kod_tanimi": "Larinks, supraglottik larinjektomi", "topografi_kodu": "C32.1",
        "morfoloji_kod_tanim": "Atipik karsinoid", "morfoloji_kod": "8249/3",
        "epkriz": "Sinaptofizim ve Kromogranin güçlü pozitif, CT (Kalsitonin) negatiftir. Mitoz sayısı: 3/10 BKA, nekroz odakları mevcuttur.",
        "makroskobi": "Epiglot tabanında yerleşimli, 2.0 cm çapında, mukoza ile örtülü, düzgün sınırlı, sert, sarı-kahverengi submukozal kitle.",
        "mikroskobi": "Organoid büyüme paterni gösteren, tuz-biber kromatinli, fokal nükleer atipi ve punktat nekroz sahaları içeren hücre proliferasyonu saptandı.", "cinsiyet": "E", "yas_range": (45, 72), "birim": "Kulak Burun Boğaz"
    },
    {
        "tani": "İğsi hücreli (sarkomatoid) skuamöz hücreli karsinom. Yüksek dereceli malignite (Grade 3).",
        "kod_tanimi": "Larinks, total larinjektomi", "topografi_kodu": "C32.0",
        "morfoloji_kod_tanim": "Skuamöz hücreli karsinom, iğsi hücreli", "morfoloji_kod": "8074/3",
        "epkriz": "İğsi hücre gruplarında Pan-CK ve p40 fokal pozitif, Vimentin güçlü pozitiftir. Gerçek sarkomlardan ayrımı epitelyal markerlar ile yapılmıştır.",
        "makroskobi": "Glottik bölgede lümeni kapatan, polipektomi öyküsü olan, 3.8 cm boyutlarında, saplı, polipoid, hemorojik kitle.",
        "mikroskobi": "Sarkom benzeri pleomorfik iğsi hücre demetleri ve üstteki epidermiste yer yer karsinoma in situ (CIS) alanlarının birlikteliği.", "cinsiyet": "E", "yas_range": (50, 85), "birim": "Kulak Burun Boğaz"
    },

    # --- YUMUŞAK DOKU LOKALİZASYONU (46-50) ---
    {
        "tani": "Yüksek Dereceli Pleomorfik Sarkom (Undifferentiated Pleomorphic Sarcoma - UPS). Tümör fasyayı invaze etmiştir.",
        "kod_tanimi": "Yumuşak doku, uyluk, kitle eksizyonu", "topografi_kodu": "C49.2",
        "morfoloji_kod_tanim": "Pleomorfik sarkom", "morfoloji_kod": "8802/3",
        "epkriz": "İmmünohistokimyasal incelemede iğsi ve pleomorfik malign hücrelerde CD10 ve Vimentin pozitif; Cytokeratin, S100, Desmin, Myogenin negatiftir.",
        "makroskobi": "Sol uyluk yerleşimli derin yumuşak doku eksizyon materyali. Kesitinde 6.5x5.0 cm boyutlarında, lobüle sınırlı, etsi kıvamda sarımsı nekroz odakları içeren kitle izlendi.",
        "mikroskobi": "Belirgin derecede pleomorfik, dev nükleuslu, bizar morfolojide hücreler ve iğsi hücrelerin oluşturduğu düzensiz fasiküller izlendi. Sık atipik mitoz ve nekroz alanları dikkati çekti.", "cinsiyet": "K", "yas_range": (55, 90), "birim": "Ortopedi"
    },
    {
        "tani": "Malign Periferik Sinir Kılıfı Tümörü (MPNST). Nörofibromatozis Tip 1 (NF1) zeminli vaka.",
        "kod_tanimi": "Yumuşak doku, kol, kitle eksizyonu", "topografi_kodu": "C49.1",
        "morfoloji_kod_tanim": "Malign periferik sinir kılıfı tümörü", "morfoloji_kod": "9540/3",
        "epkriz": "S100 fokal zayıf pozitif, H3K27me3 ekspresyon kaybı saptanmıştır. Kas ve vasküler invazyon mevcuttur. Yüksek dereceli mezenkimal malignite.",
        "makroskobi": "Sağ kolda brakial pleksus trasesinde yerleşimli, 5.5 cm çapında, düzensiz sınırlı, balık eti kıvamında, kanamalı kitle.",
        "mikroskobi": "Hipersellüler ve hiposellüler alanların ardışık geçişleri (mermer görünümü), dalgalı nükleuslu atipik iğsi hücre fasikülleri saptandı.", "cinsiyet": "E", "yas_range": (25, 55), "birim": "Ortopedi"
    },
    {
        "tani": "Miksoid Liposarkom. Tümör kesitlerinde yuvarlak hücre komponenti < %5 saptanmıştır (Düşük Dereceli). Cerrahi sınır temizdir.",
        "kod_tanimi": "Yumuşak doku, uyluk derin, eksizyon", "topografi_kodu": "C49.2",
        "morfoloji_kod_tanim": "Miksoid liposarkom", "morfoloji_kod": "8852/3",
        "epkriz": "MDM2 amplifikasyonu negatiftir (Dediferansiye liposarkomdan ayrım). DDIT3 (CHOP) gen rearanjmanı analizi için blok yönlendirilmiştir.",
        "makroskobi": "Sol uyluk intramuskuler yerleşimli, 12.0x8.5 cm boyutlarında, iyi sınırlı, lobüle, jelatinöz ve yağsı alanlar içeren büyük kitle.",
        "mikroskobi": "Bol miksoid stroma içinde dağılmış küçük üniform iğsi-yıldızsı hücreler, immatür lipoblastlar ve tipik 'karga ayağı' (crow's foot) benzeri dallanan kapiller ağ.", "cinsiyet": "K", "yas_range": (35, 65), "birim": "Ortopedi"
    },
    {
        "tani": "Sinovyal Sarkom, monofazik fibröz tip. Tümör komşu kemik korteksine yapışıklık göstermektedir.",
        "kod_tanimi": "Yumuşak doku, diz çevresi, kitle rezeksiyonu", "topografi_kodu": "C49.2",
        "morfoloji_kod_tanim": "Sinovyal sarkom, NOS", "morfoloji_kod": "9040/3",
        "epkriz": "TLE1 ile güçlü difüz nükleer pozitiflik, BCL2 pozitif, Keratin (Pan-CK) ve EMA ile fokal hücresel pozitiflik saptanmıştır. t(X;18) / SS18-SSX füzyon analizi önerilir.",
        "makroskobi": "Sol diz eklemi komşuluğunda, 5.0 cm çapında, multilobüle, kalsifikasyon ve kurut odakları içeren sert kitle.",
        "mikroskobi": "Dar stroma içinde yoğun, üniform, koyu nükleuslu iğsi hücrelerin oluşturduğu hücresel tabakalar ve yer yer kalsifikasyon sahaları.", "cinsiyet": "E", "yas_range": (20, 48), "birim": "Ortopedi"
    },
    {
        "tani": "Epitelyoid Sarkom, proksimal tip. Oldukça agresif gidişli varyant. Cerrahi sınırlarda tümör izlenmiştir.",
        "kod_tanimi": "Yumuşak doku, kasık, kitle eksizyonu", "topografi_kodu": "C49.5",
        "morfoloji_kod_tanim": "Epitelyoid sarkom", "morfoloji_kod": "8804/3",
        "epkriz": "INI1 (SMARCB1) nükleer ekspresyon kaybı izlenmiştir (Epitelyoid sarkom için tanısal). Pan-CK, EMA ve CD34 pozitif; S100 negatiftir.",
        "makroskobi": "Pelvik-kasık yerleşimli, 6.8 cm boyutlarında, çok odaklı nodüler büyüme gösteren, merkezinde geniş nekroz ve ülserasyon barındıran sert kitle materyali.",
        "mikroskobi": "Geniş eozinofilik sitoplazmalı, karsinom hücrelerini taklit eden büyük epitelyoid malign hücrelerin santral nekroz etrafında nodüler palizatlanması saptandı.", "cinsiyet": "E", "yas_range": (30, 60), "birim": "Ortopedi"
    }
]DOKTORLAR = ["Prof. Dr. Tarık Yılmaz", "Doç. Dr. Aslı Demir", "Uzm. Dr. Murat Kaya", "Dr. Deniz Çelik"]
IMZALAR = ["T.Y.", "A.D.", "M.K.", "D.Ç."]
ISTEYEN_HOCALAR = ["Dr. Hakan Öz", "Dr. Eser Aydın", "Dr. Burak Şahin"]
HASTA_ADLARI = ["Can", "Kerem", "Selin", "Ece", "Mert", "İpek", "Oğuz", "Derya", "Bora", "Melis"]
HASTA_SOYADLARI = ["Yılmaz", "Kaya", "Demir", "Çelik", "Şahin", "Yıldız", "Öztürk", "Aydın", "Özdemir"]

def sentetik_veri_uret(vaka_sayisi=10000):
    print(f"-> {vaka_sayisi} adet tamamen jenerik sentetik patoloji raporu üretiliyor...")
    protokol_havuzu = [f"PRT-{random.randint(100000, 999999)}" for _ in range(int(vaka_sayisi * 0.85))]
    
    rows = []
    for i in range(vaka_sayisi):
        sablon = random.choice(VAKA_SABLONLARI)
        yil = random.randint(2015, 2026)
        sira = i + 1
        protokol = random.choice(protokol_havuzu) if i > 500 and random.random() < 0.15 else f"PRT-{random.randint(100000, 999999)}"
        doc_idx = random.randint(0, len(DOKTORLAR)-1)
        
        rows.append({
            "sira_no": str(sira),
            "defter_no": f"{random.randint(1, 25000)}/{str(yil)[2:]}",
            "protokol_no": protokol,
            "hasta_adi": random.choice(HASTA_ADLARI),
            "hasta_soyadi": random.choice(HASTA_SOYADLARI),
            "cinsiyet": sablon["cinsiyet"],
            "yas": str(random.randint(sablon["yas_range"][0], sablon["yas_range"][1])),
            "tani": sablon["tani"],
            "epkriz": sablon["epkriz"],
            "doktor": DOKTORLAR[doc_idx],
            "imza": IMZALAR[doc_idx],
            "isteyen_doktor": random.choice(ISTEYEN_HOCALAR),
            "hizmet_birimi": sablon["birim"],
            "on_tani": "Malignite Şüphesi" if "/3" in sablon["morfoloji_kod"] else "Rutin Takip",
            "ihc_antikor": "GATA3, CK7" if "PRNRP" in sablon["tani"] else "ER, PR, Her2",
            "ihc_klonu": "Klonal", "hk_antikor": "—",
            "mikroskobi": sablon["mikroskobi"], "makroskobi": sablon["makroskobi"],
            "ek_rapor": "—" if random.random() > 0.1 else "Ek Rapor Notu: Tümör moleküler panel için yönlendirildi.",
            "numune_onay": "Onaylandı", "teslim_suresi": "5 Gün",
            "morfoloji_kod_tanim": sablon["morfoloji_kod_tanim"], "morfoloji_kod": sablon["morfoloji_kod"],
            "kod_tanimi": sablon["kod_tanimi"], "topografi_kodu": sablon["topografi_kodu"],
            "preparat_durumu": "Arşivde", "rapor_onay": "Onaylandı", "sgk": "Devlet",
            "yil": yil
        })
        
    df = pd.DataFrame(rows)
    con = duckdb.connect(VERITABANI_DOSYASI)
    con.execute("DROP TABLE IF EXISTS raporlar")
    con.execute("CREATE TABLE raporlar AS SELECT * FROM df")
    
    con.execute("CREATE INDEX idx_tani     ON raporlar(tani)")
    con.execute("CREATE INDEX idx_yil      ON raporlar(yil)")
    con.execute("CREATE INDEX idx_hizmet   ON raporlar(hizmet_birimi)")
    con.execute("CREATE INDEX idx_protokol ON raporlar(protokol_no)")
    
    total = con.execute("SELECT COUNT(*) FROM raporlar").fetchone()[0]
    con.close()
    print(f"✔ Sentetik veritabanı hazırlandı! Toplam kayıt: {total:,}")

if __name__ == "__main__":
    sentetik_veri_uret()