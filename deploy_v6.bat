@echo off
chcp 65001 >nul
cd /d C:\webhard-uploader-v6
python build_deployment_fixed.py
pause
