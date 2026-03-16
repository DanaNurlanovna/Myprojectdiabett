@echo off
echo ==========================================
echo  Қант Диабетін Диагностикалау Қосымшасы
echo ==========================================
echo.

echo Қосымша іске қосылуда...
echo Браузерді ашыңыз: http://localhost:8501
echo.
echo Тоқтату үшін: Ctrl+C
echo.

REM Отключаем SSLKEYLOGFILE для избежания проблем с OneDrive
set SSLKEYLOGFILE=
python run_streamlit.py

pause
