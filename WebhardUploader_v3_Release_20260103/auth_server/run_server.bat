@echo off
chcp 65001 >nul
cd /d %~dp0
echo ========================================
echo Flask 인증 서버 시작
echo ========================================
python app_render.py
pause


