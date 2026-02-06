@echo off
:: 관리자 권한으로 python -m app 실행

:: 관리자 권한 확인
net session >nul 2>&1
if %errorLevel% == 0 (
    echo [관리자 권한 확인됨] python -m app 실행 중...
    python -m app
) else (
    echo [관리자 권한 필요] 권한 상승 중...
    :: PowerShell을 사용하여 관리자 권한으로 python -m app 실행
    powershell -Command "Start-Process cmd -ArgumentList '/c cd /d \"%CD%\" && python -m app' -Verb RunAs"
)

