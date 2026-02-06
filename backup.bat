@echo off
chcp 65001 >nul
echo ========================================
echo UPLOADFACTORY 프로젝트 백업
echo ========================================
echo.

python manual_backup.py

if errorlevel 1 (
    echo.
    echo [오류] 백업 실패
    pause
    exit /b 1
)

echo.
pause

