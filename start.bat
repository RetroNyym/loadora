@echo off
echo ============================================
echo LOADORA - Baslatiliyor...
echo ============================================
echo.

REM Backend'i baslat
echo [1/2] Backend baslatiliyor...
cd backend
start "LOADORA Backend" cmd /k "uvicorn main:app --reload --port 8000"
cd ..

REM Frontend'i baslat
echo [2/2] Frontend baslatiliyor...
start "LOADORA Frontend" cmd /k "npm start"

echo.
echo ============================================
echo LOADORA baslatildi!
echo Backend: http://localhost:8000
echo API Docs: http://localhost:8000/docs
echo ============================================
pause
