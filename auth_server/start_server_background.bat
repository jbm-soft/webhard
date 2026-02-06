@echo off
echo Flask 인증 서버를 백그라운드로 시작합니다...
cd /d %~dp0
start /B python app_render.py
echo 서버가 백그라운드에서 실행 중입니다.
echo 종료하려면 작업 관리자에서 Python 프로세스를 종료하세요.
pause


