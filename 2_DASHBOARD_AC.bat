@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo ================================================
echo   Patoloji Veritabanı - Dashboard Başlatılıyor
echo ================================================
echo.
echo Tarayıcınız otomatik olarak açılacak...
echo Kapatmak için bu pencereyi kapatın (Ctrl+C).
echo.
python dashboard_server.py
pause