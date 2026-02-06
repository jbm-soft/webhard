@echo off
setlocal enabledelayedexpansion
chcp 65001 >nul
echo ========================================
echo 완전한 배포용 EXE 빌드 스크립트 (D 드라이브)
echo ========================================
echo.

REM 오늘 날짜로 폴더 생성
for /f "tokens=2 delims==" %%I in ('wmic os get localdatetime /value') do set datetime=%%I
set datefolder=%datetime:~0,8%
set deploy_dir=D:\webhard_uploader_%datefolder%_v3

echo 배포 폴더: %deploy_dir%
echo.

REM 기존 배포 폴더 삭제 (EXE가 실행 중이면 종료 시도)
if exist "%deploy_dir%\WebhardUploader.exe" (
    echo 기존 EXE 실행 중인지 확인 중...
    taskkill /F /IM WebhardUploader.exe >nul 2>&1
    timeout /t 2 /nobreak >nul
)

REM 기존 배포 폴더 삭제 (재시도 로직)
if exist "%deploy_dir%" (
    echo 기존 배포 폴더 삭제 중...
    REM 여러 번 시도
    for /L %%i in (1,1,5) do (
        rmdir /s /q "%deploy_dir%" >nul 2>&1
        if not exist "%deploy_dir%" goto deleted
        timeout /t 1 /nobreak >nul
    )
    :deleted
    if exist "%deploy_dir%" (
        echo 경고: 일부 파일이 사용 중이어서 삭제하지 못했습니다. 수동으로 삭제해주세요.
    )
)

REM 폴더 생성
if not exist "%deploy_dir%" mkdir "%deploy_dir%"

echo [1/7] PyInstaller 설치 확인...
python -m pip install pyinstaller --quiet

echo [2/7] 종속성 설치 확인...
python -m pip install -r DEPLOY_REQUIREMENTS.txt --quiet

echo [3/7] 기존 빌드 파일 정리...
if exist "build" rmdir /s /q "build"
if exist "dist" rmdir /s /q "dist"
if exist "WebhardUploader.spec" del /q "WebhardUploader.spec" 2>nul

echo [4/7] PyInstaller로 EXE 빌드 (onedir 모드 - 모든 파일 포함)...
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
    --add-data "yesfile_image_uploader.py;." ^
    --add-data "filemong_file_uploader.py;." ^
    --add-data "native_uploader_admin.py;." ^
    --add-data "close_megafile_dialog_admin.py;." ^
    --exclude-module=tkinter ^
    --exclude-module=Tkinter ^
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
    --hidden-import=win32gui ^
    --hidden-import=win32clipboard ^
    --hidden-import=cv2 ^
    --hidden-import=numpy ^
    --hidden-import=requests ^
    --hidden-import=core ^
    --hidden-import=core.site_config ^
    --hidden-import=core.program_finder ^
    --hidden-import=core.driver_manager ^
    --hidden-import=core.browser ^
    --hidden-import=app ^
    --hidden-import=app.tabs ^
    --hidden-import=app.tabs.upload_test_tab ^
    --hidden-import=app.tabs.settings_b_tab ^
    --hidden-import=app.core ^
    --hidden-import=app.core.site_config ^
    --hidden-import=app.sites ^
    --hidden-import=app.uploader ^
    --hidden-import=app.uploader.bigfile_uploader ^
    --hidden-import=app.uploader.filecity_uploader ^
    --hidden-import=app.uploader.me2disk_uploader ^
    --hidden-import=app.uploader.filecast_uploader ^
    --hidden-import=app.uploader.base_uploader ^
    --collect-all=selenium ^
    --collect-all=webdriver_manager ^
    --collect-all=PySide6 ^
    --collect-all=pywinauto ^
    --collect-all=pyautogui ^
    --collect-all=PIL ^
    --collect-all=yaml ^
    --collect-all=cv2 ^
    --collect-all=numpy ^
    --collect-all=psutil ^
    --collect-submodules=app ^
    --collect-submodules=app.uploader ^
    --collect-submodules=app.tabs ^
    --collect-submodules=app.core ^
    --collect-submodules=core ^
    --noconfirm ^
    app\__main__.py

if errorlevel 1 (
    echo EXE 빌드 실패!
    pause
    exit /b 1
)

echo [5/7] 배포 파일 복사...
REM EXE 및 모든 파일 복사 (재시도 로직)
if not exist "dist\WebhardUploader" (
    echo 빌드 폴더를 찾을 수 없습니다!
    echo dist\WebhardUploader 폴더가 존재하지 않습니다.
    pause
    exit /b 1
)

REM 여러 번 시도
set copy_success=0
for /L %%i in (1,1,5) do (
    xcopy /E /I /Y "dist\WebhardUploader\*" "%deploy_dir%\" >nul 2>&1
    if exist "%deploy_dir%\WebhardUploader.exe" (
        set copy_success=1
        goto copy_done
    )
    timeout /t 1 /nobreak >nul
)
:copy_done
if !copy_success!==1 (
    echo EXE 및 모든 종속성 파일 복사 완료
) else (
    echo 경고: 일부 파일 복사 실패. 재시도 중...
    timeout /t 2 /nobreak >nul
    xcopy /E /I /Y "dist\WebhardUploader\*" "%deploy_dir%\" >nul
    if exist "%deploy_dir%\WebhardUploader.exe" (
        echo 복사 재시도 완료
    ) else (
        echo 오류: 파일 복사에 실패했습니다.
        pause
        exit /b 1
    )
)

REM 추가 데이터 파일들 복사 (빌드에 포함되지 않은 것들)
echo [6/7] 추가 데이터 파일 복사 중...

REM sites 폴더 확인 및 복사 (재시도)
if exist "sites" (
    if not exist "%deploy_dir%\sites" mkdir "%deploy_dir%\sites"
    for /L %%i in (1,1,3) do (
        xcopy /E /I /Y "sites\*" "%deploy_dir%\sites\" >nul 2>&1
        if errorlevel 0 goto sites_done
        timeout /t 1 /nobreak >nul
    )
    :sites_done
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

REM yesfile_image_uploader.py 복사 (재시도)
if exist "yesfile_image_uploader.py" (
    for /L %%i in (1,1,3) do (
        copy /y "yesfile_image_uploader.py" "%deploy_dir\" >nul 2>&1
        if errorlevel 0 goto yesfile_done
        timeout /t 1 /nobreak >nul
    )
    :yesfile_done
    echo yesfile_image_uploader.py 복사 완료
)

REM filemong_file_uploader.py 복사 (재시도)
if exist "filemong_file_uploader.py" (
    for /L %%i in (1,1,3) do (
        copy /y "filemong_file_uploader.py" "%deploy_dir\" >nul 2>&1
        if errorlevel 0 goto filemong_done
        timeout /t 1 /nobreak >nul
    )
    :filemong_done
    echo filemong_file_uploader.py 복사 완료
)

REM native_uploader_admin.py 복사 (재시도)
if exist "native_uploader_admin.py" (
    for /L %%i in (1,1,3) do (
        copy /y "native_uploader_admin.py" "%deploy_dir\" >nul 2>&1
        if errorlevel 0 goto native_done
        timeout /t 1 /nobreak >nul
    )
    :native_done
    echo native_uploader_admin.py 복사 완료
)

REM close_megafile_dialog_admin.py 복사 (재시도)
if exist "close_megafile_dialog_admin.py" (
    for /L %%i in (1,1,3) do (
        copy /y "close_megafile_dialog_admin.py" "%deploy_dir\" >nul 2>&1
        if errorlevel 0 goto close_megafile_done
        timeout /t 1 /nobreak >nul
    )
    :close_megafile_done
    echo close_megafile_dialog_admin.py 복사 완료
)

REM 문서 파일 복사
if exist "PATCHNOTES_20260103.md" (
    copy /y "PATCHNOTES_20260103.md" "%deploy_dir\" >nul
    echo PATCHNOTES_20260103.md 복사 완료
)

if exist "사용설명서_상세_20260103.md" (
    copy /y "사용설명서_상세_20260103.md" "%deploy_dir\" >nul
    echo 사용설명서_상세_20260103.md 복사 완료
)

echo [7/7] README 파일 생성...
(
echo 웹하드 업로더 배포 버전 (완전 버전 - EXE - Fixed)
echo ========================================
echo.
echo 배포 날짜: %datefolder%
echo 버전: v3.0.0 (Fixed)
echo.
echo ========================================
echo 실행 방법
echo ========================================
echo.
echo 1. WebhardUploader.exe를 더블클릭하여 실행
echo 2. Python 설치 없이 바로 실행 가능합니다
echo 3. 모든 의존성이 포함되어 있습니다
echo.
echo ========================================
echo 시스템 요구사항
echo ========================================
echo.
echo - Windows 10 이상
echo - Chrome 브라우저 (최신 버전 권장)
echo - 최소 2GB RAM
echo - 약 500MB 이상의 디스크 공간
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
echo ├── yesfile_image_uploader.py (예스파일 이미지 첨부 스크립트)
echo ├── filemong_file_uploader.py (파일몽 파일 첨부 스크립트)
echo ├── native_uploader_admin.py (네이티브 업로더 관리자 권한 스크립트)
echo ├── PATCHNOTES_20260103.md   (패치노트)
echo ├── 사용설명서_상세_20260103.md (사용설명서)
echo └── README.txt               (이 파일)
echo.
echo ========================================
echo 주요 기능
echo ========================================
echo.
echo ✅ 예스파일: 이미지/파일 첨부 완전 자동화
echo ✅ 파일몽: 네이티브 다이얼로그 완전 자동화
echo ✅ 빅파일, 파일시티, 미투디스크, 파일캐스트: 다중 파일 업로드 지원
echo ✅ 모든 웹 기반 사이트: 안정적인 업로드 지원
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
echo    (신뢰할 수 있는 출처에서 다운로드한 경우 허용하세요)
echo.
echo 3. 모든 폴더와 파일은 EXE와 같은 위치에 있어야 합니다.
echo    폴더 구조를 변경하지 마세요.
echo.
echo 4. sites 폴더의 accounts.yaml 파일에 계정 정보를 입력해야 합니다.
echo.
echo 5. 예스파일/파일몽 사용 시 관리자 권한 요청이 나타날 수 있습니다.
echo    (이미지/파일 첨부용 스크립트 실행 시)
echo.
echo ========================================
echo 문제 해결
echo ========================================
echo.
echo 1. 프로그램이 실행되지 않는 경우:
echo    - Windows 10 이상인지 확인
echo    - Chrome 브라우저가 설치되어 있는지 확인
echo    - 백신 프로그램에서 차단되었는지 확인
echo    - _internal 폴더가 있는지 확인
echo.
echo 2. 사이트별 아이디가 안 보이는 경우:
echo    - sites\accounts.yaml 파일이 있는지 확인
echo    - sites 폴더가 EXE와 같은 위치에 있는지 확인
echo    - accounts.yaml 파일 형식이 올바른지 확인
echo.
echo 3. 이미지 인식이 안 되는 경우:
echo    - assets 폴더가 EXE와 같은 위치에 있는지 확인
echo    - assets\yesfile_1.png, yesfile_2.png 파일 확인
echo    - assets\filemong1.png ~ filemong5.png 파일 확인
echo    - 화면 해상도/DPI 설정 확인
echo.
echo 4. 업로드가 실패하는 경우:
echo    - 인터넷 연결 확인
echo    - Chrome 브라우저가 최신 버전인지 확인
echo    - 로그 파일 확인 (프로그램 실행 폴더의 logs 폴더)
echo    - PATCHNOTES_20260103.md의 버그 수정 내역 확인
echo.
echo 5. 관리자 권한 요청이 계속 나타나는 경우:
echo    - yesfile_image_uploader.py 파일이 있는지 확인
echo    - filemong_file_uploader.py 파일이 있는지 확인
echo    - native_uploader_admin.py 파일이 있는지 확인
echo    - Windows 보안 설정 확인
echo.
echo ========================================
echo 지원
echo ========================================
echo.
echo 문제가 발생하면 다음을 확인하세요:
echo - logs/ 폴더의 로그 파일
echo - 사용설명서_상세_20260103.md의 문제 해결 섹션
echo - PATCHNOTES_20260103.md의 버그 수정 내역
echo.
echo ========================================
echo Happy Uploading! 🎉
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
echo   - yesfile_image_uploader.py (예스파일 스크립트)
echo   - filemong_file_uploader.py (파일몽 스크립트)
echo   - native_uploader_admin.py (네이티브 업로더 스크립트)
echo   - PATCHNOTES_20260103.md (패치노트)
echo   - 사용설명서_상세_20260103.md (사용설명서)
echo.
echo 실행 방법:
echo   %deploy_dir%\WebhardUploader.exe
echo.
echo Python 설치 없이 바로 실행 가능합니다!
echo.
pause

