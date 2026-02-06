@echo off
chcp 65001 >nul
echo ========================================
echo 완전한 EXE 빌드 및 배포 스크립트
echo ========================================
echo.

cd /d %~dp0

python build_deployment_fixed.py

pause


