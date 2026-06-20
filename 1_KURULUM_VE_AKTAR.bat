@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo ================================================
echo   Patoloji Veritabanı - Kurulum ve Hazırlık
echo ================================================
echo.

echo [1/3] Python kontrol ediliyor...
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo HATA: Python bulunamadı! Lütfen Python yükleyip PATH'e ekleyin.
    pause
    exit /b 1
)
python --version
echo.

echo [2/3] Gerekli bağımlılık kütüphaneleri yükleniyor...
python -m pip install duckdb pandas openpyxl xlrd --quiet
if %errorlevel% neq 0 (
    echo HATA: Kütüphaneler yüklenemedi. İnternet bağlantısını kontrol edin.
    pause
    exit /b 1
)
echo Bağımlılıklar hazır.
echo.

echo [3/3] Veritabanı yapılandırılıyor...
if exist "generate_synthetic_data.py" (
    echo Demo gösterimi için SENTETİK veri tabanı üretiliyor...
    python generate_synthetic_data.py
) else (
    echo HATA: 'generate_synthetic_data.py' dosyası bu klasörde bulunamadı!
    echo Lütfen dosya adını ve uzantısını kontrol edin.
)

echo.
echo ================================================
echo İşlem tamamlandı.
echo ================================================
pause