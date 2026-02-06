@echo off
chcp 65001 >nul
echo ========================================
echo 배포용 EXE 빌드 스크립트 (간단 버전)
echo ========================================
echo.

REM 오늘 날짜로 폴더 생성
for /f "tokens=2 delims==" %%I in ('wmic os get localdatetime /value') do set datetime=%%I
set datefolder=%datetime:~0,8%
set deploy_dir=D:\webhard_uploader_%datefolder%

echo 배포 폴더: %deploy_dir%
echo.

REM 폴더 생성
if not exist "%deploy_dir%" mkdir "%deploy_dir%"

echo [1/4] PyInstaller 설치 확인...
python -m pip install pyinstaller --quiet

echo [2/4] 종속성 설치 확인...
python -m pip install -r requirements.txt --quiet

echo [3/4] 기존 빌드 파일 정리...
if exist "build" rmdir /s /q "build"
if exist "dist" rmdir /s /q "dist"

echo [4/4] PyInstaller로 EXE 빌드...
python -m PyInstaller ^
    --name=WebhardUploader ^
    --onefile ^
    --windowed ^
    --icon=assets\upload_factory_logo.ico ^
    --add-data "assets;assets" ^
    --add-data "app\assets;app\assets" ^
    --add-data "app\qss;app\qss" ^
    --add-data "app\data;app\data" ^
    --hidden-import=selenium ^
    --hidden-import=webdriver_manager ^
    --hidden-import=PySide6 ^
    --hidden-import=pywinauto ^
    --hidden-import=pyautogui ^
    --hidden-import=PIL ^
    --hidden-import=yaml ^
    --collect-all=selenium ^
    --collect-all=webdriver_manager ^
    --collect-all=PySide6 ^
    --collect-submodules=app ^
    --noconfirm ^
    app\__main__.py

if errorlevel 1 (
    echo EXE 빌드 실패!
    pause
    exit /b 1
)

echo 배포 파일 복사 중...
REM EXE 파일 복사
if exist "dist\WebhardUploader.exe" (
    copy /y "dist\WebhardUploader.exe" "%deploy_dir%\"
    echo EXE 파일 복사 완료
)

REM assets 폴더 복사
if exist "assets" (
    xcopy /E /I /Y "assets" "%deploy_dir%\assets\"
    echo assets 폴더 복사 완료
)

REM README 파일 생성
(
echo 웹하드 업로더 배포 버전
echo ========================================
echo.
echo 실행 방법:
echo   WebhardUploader.exe를 더블클릭하여 실행
echo.
echo 배포 날짜: %datefolder%
echo.
) > "%deploy_dir%\README.txt"

echo.
echo ========================================
echo 배포 완료!
echo ========================================
echo 배포 폴더: %deploy_dir%
echo.
pause

