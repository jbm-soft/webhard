@echo off
chcp 65001 >nul
echo ========================================
echo 완전한 배포용 EXE 빌드 스크립트 (최종 수정 버전)
echo 모든 의존성 및 모듈 포함 (pywinauto, smartfile_uploader 등)
echo ========================================
echo.

REM 오늘 날짜로 폴더 생성 (YYYYMMDD 형식)
for /f "tokens=2 delims==" %%I in ('wmic os get localdatetime /value') do set datetime=%%I
set datefolder=%datetime:~0,8%

REM 기존 폴더 확인하여 번호 자동 증가
set counter=1
:check_folder
set deploy_dir=D:\UPLOADFACTORY_%datefolder%_%counter%
if exist "%deploy_dir%" (
    set /a counter+=1
    goto check_folder
)

echo 배포 폴더: %deploy_dir%
echo.

REM 폴더 생성
mkdir "%deploy_dir%"

echo [1/8] PyInstaller 설치 확인...
python -m pip install --upgrade pip --quiet
python -m pip install pyinstaller --quiet --upgrade

echo [2/8] 모든 종속성 설치 확인...
python -m pip install -r requirements.txt --quiet --upgrade
python -m pip install pyautogui --quiet --upgrade
python -m pip install pyperclip --quiet --upgrade
python -m pip install opencv-python --quiet --upgrade
python -m pip install numpy --quiet --upgrade
python -m pip install pywin32 --quiet --upgrade

echo [3/8] 기존 빌드 파일 정리...
if exist "build" rmdir /s /q "build"
if exist "dist" rmdir /s /q "dist"
if exist "__pycache__" rmdir /s /q "__pycache__"
for /d /r . %%d in (__pycache__) do @if exist "%%d" rmdir /s /q "%%d"

echo [4/8] PyInstaller로 EXE 빌드 (onedir 모드 - 모든 파일 포함)...
echo 이 작업은 몇 분이 소요될 수 있습니다...
python -m PyInstaller build_uploadfactory.spec --clean --noconfirm

if errorlevel 1 (
    echo.
    echo ========================================
    echo EXE 빌드 실패!
    echo ========================================
    pause
    exit /b 1
)

echo [5/8] 배포 파일 복사...
REM EXE 및 모든 파일 복사
if exist "dist\UPLOADFACTORY" (
    xcopy /E /I /Y "dist\UPLOADFACTORY\*" "%deploy_dir%\" >nul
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
    xcopy /E /I /Y "sites\*" "%deploy_dir%\sites\" >nul
    echo sites 폴더 복사 완료
)

REM schemas 폴더 확인 및 복사
if exist "schemas" (
    if not exist "%deploy_dir%\schemas" mkdir "%deploy_dir%\schemas"
    xcopy /E /I /Y "schemas\*" "%deploy_dir%\schemas\" >nul
    echo schemas 폴더 복사 완료
)

REM configs 폴더 확인 및 복사
if exist "configs" (
    if not exist "%deploy_dir%\configs" mkdir "%deploy_dir%\configs"
    xcopy /E /I /Y "configs\*" "%deploy_dir%\configs\" >nul
    echo configs 폴더 복사 완료
)

REM data 폴더 확인 및 복사
if exist "data" (
    if not exist "%deploy_dir%\data" mkdir "%deploy_dir%\data"
    xcopy /E /I /Y "data\*" "%deploy_dir%\data\" >nul
    echo data 폴더 복사 완료
)

REM themes 폴더 확인 및 복사
if exist "themes" (
    if not exist "%deploy_dir%\themes" mkdir "%deploy_dir%\themes"
    xcopy /E /I /Y "themes\*" "%deploy_dir%\themes\" >nul
    echo themes 폴더 복사 완료
)

REM assets 폴더 확인 및 복사 (이미 포함되었지만 확인)
if exist "assets" (
    if not exist "%deploy_dir%\assets" mkdir "%deploy_dir%\assets"
    xcopy /E /I /Y "assets\*" "%deploy_dir%\assets\" >nul
    echo assets 폴더 복사 완료
)

REM app\data 폴더 확인 및 복사
if exist "app\data" (
    if not exist "%deploy_dir%\app" mkdir "%deploy_dir%\app"
    if not exist "%deploy_dir%\app\data" mkdir "%deploy_dir%\app\data"
    xcopy /E /I /Y "app\data\*" "%deploy_dir%\app\data\" >nul
    echo app\data 폴더 복사 완료
)

REM app\qss 폴더 확인 및 복사
if exist "app\qss" (
    if not exist "%deploy_dir%\app" mkdir "%deploy_dir%\app"
    if not exist "%deploy_dir%\app\qss" mkdir "%deploy_dir%\app\qss"
    xcopy /E /I /Y "app\qss\*" "%deploy_dir%\app\qss\" >nul
    echo app\qss 폴더 복사 완료
)

REM app\settings.yaml 복사
if exist "app\settings.yaml" (
    if not exist "%deploy_dir%\app" mkdir "%deploy_dir%\app"
    copy /y "app\settings.yaml" "%deploy_dir%\app\" >nul
    echo app\settings.yaml 복사 완료
)

echo [6/8] 문서 파일 생성...
python create_docs_fix.py

echo [7/8] 배포 완료 확인...
if exist "%deploy_dir%\UPLOADFACTORY.exe" (
    echo ✅ UPLOADFACTORY.exe 확인 완료
) else (
    echo ❌ UPLOADFACTORY.exe를 찾을 수 없습니다!
)

if exist "%deploy_dir%\_internal" (
    echo ✅ _internal 폴더 확인 완료
) else (
    echo ❌ _internal 폴더를 찾을 수 없습니다!
)

if exist "%deploy_dir%\sites" (
    echo ✅ sites 폴더 확인 완료
) else (
    echo ❌ sites 폴더를 찾을 수 없습니다!
)

if exist "%deploy_dir%\assets" (
    echo ✅ assets 폴더 확인 완료
) else (
    echo ❌ assets 폴더를 찾을 수 없습니다!
)

echo [8/8] 배포 완료!
echo.
echo ========================================
echo 배포 완료!
echo ========================================
echo 배포 폴더: %deploy_dir%
echo.
echo 포함된 내용:
echo   - UPLOADFACTORY.exe (모든 종속성 포함)
echo   - _internal/ (Python 런타임 및 모든 라이브러리)
echo   - sites/ (사이트 설정 파일)
echo   - schemas/ (스키마 파일)
echo   - configs/ (설정 파일 샘플)
echo   - data/ (데이터 파일)
echo   - themes/ (테마 파일)
echo   - assets/ (이미지 및 리소스)
echo   - app/ (앱 데이터 및 설정)
echo   - README.txt (사용 설명서)
echo   - CHANGELOG.txt (변경 이력)
echo.
echo 실행 방법:
echo   %deploy_dir%\UPLOADFACTORY.exe
echo.
echo 다른 컴퓨터에서도 실행 가능합니다!
echo (Python이나 추가 모듈 설치 불필요)
echo.
pause

