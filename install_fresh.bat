@echo off
REM ============================================
REM ECO2 Monitoring System - Шинэ суулгалт
REM ============================================

echo ==========================================
echo Edge Data Monitoring - Шинэ суулгалт
echo ==========================================
echo.

REM Database тохиргоо
set DB_HOST=localhost
set DB_PORT=3307
set DB_USER=root
set DB_PASS=Test#123
set DB_NAME=eco2

REM MySQL холболт шалгах
echo MySQL холболт шалгаж байна...
mysql -h %DB_HOST% -P %DB_PORT% -u %DB_USER% -p%DB_PASS% -e "SELECT 1" >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] MySQL холбогдох алдаа. Тохиргоог шалгана уу.
    pause
    exit /b 1
)
echo [OK] MySQL холбогдлоо
echo.

REM Анхааруулга
echo ==========================================
echo АНХААРУУЛГА: Энэ нь хуучин '%DB_NAME%' database-ийг
echo устгаад шинээр үүсгэнэ!
echo ==========================================
echo.
set /p confirm="Үргэлжлүүлэх үү? (yes/no): "

if /i not "%confirm%"=="yes" (
    echo Цуцлагдлаа.
    pause
    exit /b 0
)

REM Хуучин database устгах
echo.
echo Хуучин database устгаж байна...
mysql -h %DB_HOST% -P %DB_PORT% -u %DB_USER% -p%DB_PASS% -e "DROP DATABASE IF EXISTS %DB_NAME%;" 2>nul
echo [OK] Хуучин database устгагдлаа
echo.

REM Шинэ schema суулгах
echo Шинэ database schema суулгаж байна...
mysql -h %DB_HOST% -P %DB_PORT% -u %DB_USER% -p%DB_PASS% < dbmigrate\schema.sql 2>nul

if %errorlevel% equ 0 (
    echo [OK] Database schema амжилттай суулгагдлаа
) else (
    echo [ERROR] Database schema суулгахад алдаа гарлаа
    pause
    exit /b 1
)

REM Шалгах
echo.
echo Database шалгаж байна...
for /f "skip=1" %%i in ('mysql -h %DB_HOST% -P %DB_PORT% -u %DB_USER% -p%DB_PASS% %DB_NAME% -e "SHOW TABLES;" 2^>nul ^| find /c /v ""') do set TABLE_COUNT=%%i
echo [OK] %TABLE_COUNT% tables үүсгэгдлээ

for /f "skip=1" %%i in ('mysql -h %DB_HOST% -P %DB_PORT% -u %DB_USER% -p%DB_PASS% %DB_NAME% -e "SELECT COUNT(*) FROM users;" 2^>nul') do set USER_COUNT=%%i
echo [OK] %USER_COUNT% хэрэглэгч бүртгэгдлээ

for /f "skip=1" %%i in ('mysql -h %DB_HOST% -P %DB_PORT% -u %DB_USER% -p%DB_PASS% %DB_NAME% -e "SELECT COUNT(*) FROM sensor_types;" 2^>nul') do set SENSOR_COUNT=%%i
echo [OK] %SENSOR_COUNT% sensor төрөл бүртгэгдлээ

REM Дүгнэлт
echo.
echo ==========================================
echo Суулгалт амжилттай дууслаа!
echo.
echo Анхдагч нэвтрэх мэдээлэл:
echo   Username: admin
echo   Password: admin123
echo.
echo ⚠️  Production орчинд нууц үгийг заавал солино уу!
echo.
echo Backend ажиллуулах:
echo   cd backend
echo   python main.py
echo.
echo Frontend ажиллуулах:
echo   cd frontend
echo   npm run dev
echo ==========================================
echo.
pause
