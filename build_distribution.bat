@echo off
chcp 65001 >nul
echo ========================================
echo 배포용 EXE 빌드 스크립트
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
if not exist "%deploy_dir%\dist" mkdir "%deploy_dir%\dist"
if not exist "%deploy_dir%\build" mkdir "%deploy_dir%\build"

echo [1/5] PyInstaller 설치 확인...
python -m pip install pyinstaller --quiet
if errorlevel 1 (
    echo PyInstaller 설치 실패!
    pause
    exit /b 1
)

echo [2/5] 종속성 설치 확인...
python -m pip install -r requirements.txt --quiet
if errorlevel 1 (
    echo 종속성 설치 실패!
    pause
    exit /b 1
)

echo [3/5] 기존 빌드 파일 정리...
if exist "build" rmdir /s /q "build"
if exist "dist" rmdir /s /q "dist"
if exist "*.spec" del /q "*.spec" 2>nul

echo [4/5] PyInstaller로 EXE 빌드...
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
    --hidden-import=opencv-python ^
    --hidden-import=PIL ^
    --hidden-import=yaml ^
    --hidden-import=psutil ^
    --hidden-import=pyperclip ^
    --hidden-import=win32com.client ^
    --hidden-import=win32api ^
    --hidden-import=win32con ^
    --collect-all=selenium ^
    --collect-all=webdriver_manager ^
    --collect-all=PySide6 ^
    --collect-all=pywinauto ^
    --collect-all=pyautogui ^
    --collect-all=PIL ^
    --collect-all=yaml ^
    --collect-submodules=app ^
    --noconfirm ^
    app\__main__.py

if errorlevel 1 (
    echo EXE 빌드 실패!
    pause
    exit /b 1
)

echo [5/5] 배포 파일 복사...
REM EXE 파일 복사
if exist "dist\WebhardUploader.exe" (
    copy /y "dist\WebhardUploader.exe" "%deploy_dir%\"
    echo EXE 파일 복사 완료
) else (
    echo EXE 파일을 찾을 수 없습니다!
    pause
    exit /b 1
)

REM assets 폴더 복사
if exist "assets" (
    xcopy /E /I /Y "assets" "%deploy_dir%\assets\"
    echo assets 폴더 복사 완료
)

REM 설정 파일 샘플 복사
if exist "configs" (
    xcopy /E /I /Y "configs" "%deploy_dir%\configs\"
    echo configs 폴더 복사 완료
)

REM README 파일 생성
(
echo 웹하드 업로더 배포 버전
echo ========================================
echo.
echo 실행 방법:
echo   1. WebhardUploader.exe를 더블클릭하여 실행
echo   2. 종속성 설치 없이 바로 실행 가능합니다
echo.
echo 주의사항:
echo   - Chrome 브라우저가 설치되어 있어야 합니다
echo   - Windows 10 이상에서 실행 가능합니다
echo   - 최초 실행 시 Chrome 드라이버가 자동으로 다운로드됩니다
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
echo 다음 파일들을 확인하세요:
echo   - WebhardUploader.exe
echo   - assets\ 폴더
echo   - configs\ 폴더
echo   - README.txt
echo.
pause
