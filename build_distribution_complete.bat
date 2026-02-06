@echo off
chcp 65001 >nul
echo ========================================
echo 완전한 배포용 EXE 빌드 스크립트
echo ========================================
echo.

REM 오늘 날짜로 폴더 생성
for /f "tokens=2 delims==" %%I in ('wmic os get localdatetime /value') do set datetime=%%I
set datefolder=%datetime:~0,8%
set deploy_dir=D:\webhard_uploader_%datefolder%

echo 배포 폴더: %deploy_dir%
echo.

REM 기존 배포 폴더 삭제
if exist "%deploy_dir%" (
    echo 기존 배포 폴더 삭제 중...
    rmdir /s /q "%deploy_dir%"
)

REM 폴더 생성
mkdir "%deploy_dir%"

echo [1/6] PyInstaller 설치 확인...
python -m pip install pyinstaller --quiet

echo [2/6] 종속성 설치 확인...
python -m pip install -r requirements.txt --quiet

echo [3/6] 기존 빌드 파일 정리...
if exist "build" rmdir /s /q "build"
if exist "dist" rmdir /s /q "dist"
if exist "WebhardUploader.spec" del /q "WebhardUploader.spec" 2>nul

echo [4/6] PyInstaller로 EXE 빌드 (onedir 모드 - 모든 파일 포함)...
python -m PyInstaller ^
    --name=WebhardUploader ^
    --onedir ^
    --windowed ^
    --icon=assets\upload_factory_logo.ico ^
    --add-data "assets;assets" ^
    --add-data "app\assets;app\assets" ^
    --add-data "app\qss;app\qss" ^
    --add-data "app\data;app\data" ^
    --add-data "sites;sites" ^
    --add-data "schemas;schemas" ^
    --add-data "configs;configs" ^
    --add-data "data;data" ^
    --add-data "themes;themes" ^
    --add-data "app\settings.yaml;app" ^
    --hidden-import=selenium ^
    --hidden-import=webdriver_manager ^
    --hidden-import=PySide6 ^
    --hidden-import=pywinauto ^
    --hidden-import=pyautogui ^
    --hidden-import=PIL ^
    --hidden-import=yaml ^
    --hidden-import=psutil ^
    --hidden-import=pyperclip ^
    --hidden-import=win32com.client ^
    --hidden-import=win32api ^
    --hidden-import=win32con ^
    --hidden-import=cv2 ^
    --hidden-import=numpy ^
    --hidden-import=requests ^
    --hidden-import=core ^
    --hidden-import=core.site_config ^
    --hidden-import=core.program_finder ^
    --hidden-import=core.driver_manager ^
    --hidden-import=core.browser ^
    --collect-all=selenium ^
    --collect-all=webdriver_manager ^
    --collect-all=PySide6 ^
    --collect-all=pywinauto ^
    --collect-all=pyautogui ^
    --collect-all=PIL ^
    --collect-all=yaml ^
    --collect-all=cv2 ^
    --collect-all=numpy ^
    --collect-submodules=app ^
    --collect-submodules=core ^
    --noconfirm ^
    app\__main__.py

if errorlevel 1 (
    echo EXE 빌드 실패!
    pause
    exit /b 1
)

echo [5/6] 배포 파일 복사...
REM EXE 및 모든 파일 복사
if exist "dist\WebhardUploader" (
    xcopy /E /I /Y "dist\WebhardUploader\*" "%deploy_dir%\"
    echo EXE 및 모든 종속성 파일 복사 완료
) else (
    echo 빌드 폴더를 찾을 수 없습니다!
    pause
    exit /b 1
)

REM 추가 데이터 파일들 복사 (빌드에 포함되지 않은 것들)
echo 추가 데이터 파일 복사 중...

REM sites 폴더 확인 및 복사
if exist "sites" (
    if not exist "%deploy_dir%\sites" mkdir "%deploy_dir%\sites"
    xcopy /E /I /Y "sites\*" "%deploy_dir%\sites\"
    echo sites 폴더 복사 완료
)

REM schemas 폴더 확인 및 복사
if exist "schemas" (
    if not exist "%deploy_dir%\schemas" mkdir "%deploy_dir%\schemas"
    xcopy /E /I /Y "schemas\*" "%deploy_dir%\schemas\"
    echo schemas 폴더 복사 완료
)

REM configs 폴더 확인 및 복사
if exist "configs" (
    if not exist "%deploy_dir%\configs" mkdir "%deploy_dir%\configs"
    xcopy /E /I /Y "configs\*" "%deploy_dir%\configs\"
    echo configs 폴더 복사 완료
)

REM data 폴더 확인 및 복사
if exist "data" (
    if not exist "%deploy_dir%\data" mkdir "%deploy_dir%\data"
    xcopy /E /I /Y "data\*" "%deploy_dir%\data\"
    echo data 폴더 복사 완료
)

REM themes 폴더 확인 및 복사
if exist "themes" (
    if not exist "%deploy_dir%\themes" mkdir "%deploy_dir%\themes"
    xcopy /E /I /Y "themes\*" "%deploy_dir%\themes\"
    echo themes 폴더 복사 완료
)

REM assets 폴더 확인 및 복사 (이미 포함되었지만 확인)
if exist "assets" (
    if not exist "%deploy_dir%\assets" mkdir "%deploy_dir%\assets"
    xcopy /E /I /Y "assets\*" "%deploy_dir%\assets\"
    echo assets 폴더 복사 완료
)

REM app\data 폴더 확인 및 복사
if exist "app\data" (
    if not exist "%deploy_dir%\app" mkdir "%deploy_dir%\app"
    if not exist "%deploy_dir%\app\data" mkdir "%deploy_dir%\app\data"
    xcopy /E /I /Y "app\data\*" "%deploy_dir%\app\data\"
    echo app\data 폴더 복사 완료
)

REM app\qss 폴더 확인 및 복사
if exist "app\qss" (
    if not exist "%deploy_dir%\app" mkdir "%deploy_dir%\app"
    if not exist "%deploy_dir%\app\qss" mkdir "%deploy_dir%\app\qss"
    xcopy /E /I /Y "app\qss\*" "%deploy_dir%\app\qss\"
    echo app\qss 폴더 복사 완료
)

REM app\settings.yaml 복사
if exist "app\settings.yaml" (
    if not exist "%deploy_dir%\app" mkdir "%deploy_dir%\app"
    copy /y "app\settings.yaml" "%deploy_dir%\app\"
    echo app\settings.yaml 복사 완료
)

echo [6/6] README 파일 생성...
(
echo 웹하드 업로더 배포 버전 (완전 버전)
echo ========================================
echo.
echo 배포 날짜: %datefolder%
echo.
echo ========================================
echo 실행 방법
echo ========================================
echo.
echo 1. WebhardUploader.exe를 더블클릭하여 실행
echo 2. 종속성 설치 없이 바로 실행 가능합니다
echo.
echo ========================================
echo 시스템 요구사항
echo ========================================
echo.
echo - Windows 10 이상
echo - Chrome 브라우저 (최신 버전 권장)
echo - 최소 2GB RAM
echo - 약 1GB 이상의 디스크 공간
echo.
echo ========================================
echo 폴더 구조
echo ========================================
echo.
echo webhard_uploader_%datefolder%/
echo ├── WebhardUploader.exe     (메인 실행 파일)
echo ├── _internal/               (Python 런타임 및 라이브러리)
echo ├── sites/                   (사이트 설정 파일)
echo ├── schemas/                 (스키마 파일)
echo ├── configs/                 (설정 파일 샘플)
echo ├── data/                    (데이터 파일)
echo ├── themes/                  (테마 파일)
echo ├── assets/                  (이미지 및 리소스)
echo ├── app/                     (앱 데이터)
echo │   ├── data/
echo │   ├── qss/
echo │   └── settings.yaml
echo └── README.txt              (이 파일)
echo.
echo ========================================
echo 주의사항
echo ========================================
echo.
echo 1. 최초 실행 시 Chrome 드라이버가 자동으로 다운로드됩니다
echo    (인터넷 연결 필요)
echo.
echo 2. 프로그램 실행 시 Windows Defender나 백신 프로그램에서
echo    경고가 나올 수 있습니다. 이는 정상적인 현상입니다.
echo.
echo 3. 모든 폴더와 파일은 EXE와 같은 위치에 있어야 합니다.
echo    폴더 구조를 변경하지 마세요.
echo.
echo 4. sites 폴더의 설정 파일을 수정하면 사이트별 설정이 변경됩니다.
echo.
echo ========================================
echo 문제 해결
echo ========================================
echo.
echo 1. 프로그램이 실행되지 않는 경우:
echo    - Windows 10 이상인지 확인
echo    - Chrome 브라우저가 설치되어 있는지 확인
echo    - 백신 프로그램에서 차단되었는지 확인
echo.
echo 2. 사이트별 아이디가 안 보이는 경우:
echo    - sites\accounts.yaml 파일이 있는지 확인
echo    - sites 폴더가 EXE와 같은 위치에 있는지 확인
echo.
echo 3. 이미지 인식이 안 되는 경우:
echo    - assets 폴더가 EXE와 같은 위치에 있는지 확인
echo    - 화면 해상도/DPI 설정 확인
echo.
echo 4. 업로드가 실패하는 경우:
echo    - 인터넷 연결 확인
echo    - Chrome 브라우저가 최신 버전인지 확인
echo    - 로그 파일 확인 (프로그램 실행 폴더의 logs 폴더)
echo.
echo ========================================
) > "%deploy_dir%\README.txt"

echo.
echo ========================================
echo 배포 완료!
echo ========================================
echo 배포 폴더: %deploy_dir%
echo.
echo 포함된 내용:
echo   - WebhardUploader.exe (모든 종속성 포함)
echo   - _internal/ (Python 런타임 및 모든 라이브러리)
echo   - sites/ (사이트 설정 파일)
echo   - schemas/ (스키마 파일)
echo   - configs/ (설정 파일 샘플)
echo   - data/ (데이터 파일)
echo   - themes/ (테마 파일)
echo   - assets/ (이미지 및 리소스)
echo   - app/ (앱 데이터 및 설정)
echo.
echo 실행 방법:
echo   %deploy_dir%\WebhardUploader.exe
echo.
pause

