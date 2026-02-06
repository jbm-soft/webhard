@echo off
chcp 65001 >nul
echo ========================================
echo 완전한 배포용 EXE 빌드 스크립트 (최종 버전)
echo 모든 의존성 및 모듈 포함
echo ========================================
echo.

REM 오늘 날짜로 폴더 생성 (YYYYMMDD 형식)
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

echo [1/7] PyInstaller 설치 확인...
python -m pip install --upgrade pip --quiet
python -m pip install pyinstaller --quiet --upgrade

echo [2/7] 모든 종속성 설치 확인...
python -m pip install -r requirements.txt --quiet --upgrade
python -m pip install pyautogui --quiet --upgrade
python -m pip install pyperclip --quiet --upgrade
python -m pip install opencv-python --quiet --upgrade
python -m pip install numpy --quiet --upgrade
python -m pip install win32com --quiet --upgrade

echo [3/7] 기존 빌드 파일 정리...
if exist "build" rmdir /s /q "build"
if exist "dist" rmdir /s /q "dist"
if exist "__pycache__" rmdir /s /q "__pycache__"
for /d /r . %%d in (__pycache__) do @if exist "%%d" rmdir /s /q "%%d"

echo [4/7] PyInstaller로 EXE 빌드 (onedir 모드 - 모든 파일 포함)...
echo 이 작업은 몇 분이 소요될 수 있습니다...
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
    --hidden-import=selenium.webdriver ^
    --hidden-import=selenium.webdriver.chrome ^
    --hidden-import=selenium.webdriver.chrome.service ^
    --hidden-import=selenium.webdriver.common.by ^
    --hidden-import=selenium.webdriver.support.ui ^
    --hidden-import=selenium.webdriver.support.expected_conditions ^
    --hidden-import=selenium.webdriver.common.action_chains ^
    --hidden-import=selenium.webdriver.common.keys ^
    --hidden-import=webdriver_manager ^
    --hidden-import=webdriver_manager.chrome ^
    --hidden-import=PySide6 ^
    --hidden-import=PySide6.QtCore ^
    --hidden-import=PySide6.QtGui ^
    --hidden-import=PySide6.QtWidgets ^
    --hidden-import=pywinauto ^
    --hidden-import=pywinauto.application ^
    --hidden-import=pywinauto.findwindows ^
    --hidden-import=pywinauto.keyboard ^
    --hidden-import=pywinauto.Desktop ^
    --hidden-import=pywinauto.timings ^
    --hidden-import=pywinauto.controls ^
    --hidden-import=pywinauto.controls.win32_controls ^
    --hidden-import=pywinauto.controls.uia_controls ^
    --hidden-import=pyautogui ^
    --hidden-import=PIL ^
    --hidden-import=PIL.Image ^
    --hidden-import=PIL.ImageTk ^
    --hidden-import=PIL.ImageDraw ^
    --hidden-import=PIL.ImageFont ^
    --hidden-import=yaml ^
    --hidden-import=psutil ^
    --hidden-import=pyperclip ^
    --hidden-import=win32com.client ^
    --hidden-import=win32api ^
    --hidden-import=win32con ^
    --hidden-import=win32gui ^
    --hidden-import=win32process ^
    --hidden-import=pythoncom ^
    --hidden-import=pywintypes ^
    --hidden-import=cv2 ^
    --hidden-import=cv2.cv2 ^
    --hidden-import=numpy ^
    --hidden-import=numpy.core ^
    --hidden-import=numpy.core._multiarray_umath ^
    --hidden-import=requests ^
    --hidden-import=core ^
    --hidden-import=core.site_config ^
    --hidden-import=core.program_finder ^
    --hidden-import=core.driver_manager ^
    --hidden-import=core.browser ^
    --hidden-import=app ^
    --hidden-import=app.tabs ^
    --hidden-import=app.tabs.upload_test_tab ^
    --hidden-import=app.tabs.smartfile_uploader ^
    --hidden-import=app.tabs.upload_status_tab ^
    --hidden-import=app.tabs.login_check_tab ^
    --hidden-import=app.tabs.accounts_tab ^
    --hidden-import=app.tabs.webhard_list_tab ^
    --hidden-import=app.tabs.settings_a_tab ^
    --hidden-import=app.tabs.settings_b_tab ^
    --hidden-import=app.tabs.program_paths_tab ^
    --hidden-import=app.tabs.help_tab ^
    --hidden-import=app.core ^
    --hidden-import=app.core.license_check ^
    --hidden-import=app.core.upload_history ^
    --hidden-import=app.ui ^
    --hidden-import=app.ui.splash_screen ^
    --hidden-import=app.standalone_ui ^
    --hidden-import=app.utils ^
    --hidden-import=app.utils.site_loader ^
    --collect-all=selenium ^
    --collect-all=webdriver_manager ^
    --collect-all=PySide6 ^
    --collect-all=pywinauto ^
    --collect-all=pyautogui ^
    --collect-all=PIL ^
    --collect-all=yaml ^
    --collect-all=cv2 ^
    --collect-all=numpy ^
    --collect-all=requests ^
    --collect-all=psutil ^
    --collect-all=pyperclip ^
    --collect-all=win32com ^
    --collect-all=win32api ^
    --collect-submodules=app ^
    --collect-submodules=core ^
    --noconfirm ^
    app\__main__.py

if errorlevel 1 (
    echo.
    echo ========================================
    echo EXE 빌드 실패!
    echo ========================================
    pause
    exit /b 1
)

echo [5/7] 배포 파일 복사...
REM EXE 및 모든 파일 복사
if exist "dist\WebhardUploader" (
    xcopy /E /I /Y "dist\WebhardUploader\*" "%deploy_dir%\" >nul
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

echo [6/7] 문서 파일 생성...
REM README.txt 생성
(
echo ========================================
echo                    웹하드 업로더 (Webhard Uploader)
echo                    버전 3.0 - 배포 버전
echo                    배포일: %datefolder%
echo ========================================
echo.
echo 목차
echo ----
echo 1. 프로그램 소개
echo 2. 시스템 요구사항
echo 3. 설치 및 실행 방법
echo 4. 주요 기능
echo 5. 사용 방법
echo 6. 패치 노트
echo 7. 문제 해결
echo 8. 기술 지원
echo.
echo ========================================
echo 1. 프로그램 소개
echo ========================================
echo.
echo 웹하드 업로더는 여러 웹하드 사이트에 자동으로 파일을 업로드하는 
echo 전문적인 배치 업로드 도구입니다.
echo.
echo 주요 특징:
echo   ✓ 다중 사이트 동시 업로드 지원
echo   ✓ 자동 로그인 및 세션 관리
echo   ✓ 이미지 자동 첨부 및 스냅샷 생성
echo   ✓ 드래그 앤 드롭 파일 선택
echo   ✓ 업로드 진행 상황 실시간 모니터링
echo   ✓ 업로드 이력 관리
echo   ✓ 사이트별 계정 관리
echo   ✓ 자동 카테고리 선택
echo   ✓ 중복 파일 건너뛰기
echo   ✓ 오류 발생 시 자동 재시도
echo.
echo 지원 사이트:
echo   - 메가파일 (Megafile)
echo   - 예스파일 (Yesfile)
echo   - 파일몽 (Filemong)
echo   - 싸다파일 (Ssadafile)
echo   - 빅파일 (Bigfile)
echo   - 파일시티 (Filecity)
echo   - 파일캐스트 (Filecast)
echo   - 미투디스크 (Me2disk)
echo   - 스마트파일 (Smartfile)
echo   - 파일조 (Filejo)
echo   - 파일썬 (Filesun)
echo   - 쉐어박스 (Sharebox)
echo   - 기타 주요 웹하드 사이트
echo.
echo ========================================
echo 2. 시스템 요구사항
echo ========================================
echo.
echo 최소 사양:
echo   - 운영체제: Windows 10 이상 (64비트)
echo   - 프로세서: Intel Core i3 이상 또는 동급 AMD 프로세서
echo   - 메모리: 2GB RAM 이상
echo   - 디스크 공간: 1GB 이상의 여유 공간
echo   - 인터넷 연결: 안정적인 광대역 인터넷 연결
echo.
echo 필수 소프트웨어:
echo   - Google Chrome 브라우저 (최신 버전 권장)
echo     * Chrome이 설치되어 있지 않으면 프로그램이 정상 작동하지 않습니다.
echo     * Chrome 드라이버는 최초 실행 시 자동으로 다운로드됩니다.
echo.
echo 권장 사양:
echo   - 운영체제: Windows 11
echo   - 프로세서: Intel Core i5 이상
echo   - 메모리: 4GB RAM 이상
echo   - 디스크 공간: 2GB 이상의 여유 공간
echo   - 인터넷 연결: 10Mbps 이상의 안정적인 연결
echo.
echo ========================================
echo 3. 설치 및 실행 방법
echo ========================================
echo.
echo 설치:
echo   이 프로그램은 별도의 설치 과정이 필요 없습니다.
echo   배포 폴더 전체를 원하는 위치로 복사하기만 하면 됩니다.
echo.
echo 실행:
echo   1. 배포 폴더로 이동합니다.
echo   2. "WebhardUploader.exe" 파일을 더블클릭하여 실행합니다.
echo   3. 최초 실행 시 Chrome 드라이버가 자동으로 다운로드됩니다.
echo      (인터넷 연결 필요, 약 1-2분 소요)
echo.
echo 중요 사항:
echo   ⚠ 모든 폴더와 파일은 EXE 파일과 같은 위치에 있어야 합니다.
echo   ⚠ 폴더 구조를 변경하거나 파일을 삭제하면 프로그램이 작동하지 않을 수 있습니다.
echo   ⚠ 프로그램 실행 시 Windows Defender나 백신 프로그램에서 경고가 나올 수 있습니다.
echo     이는 정상적인 현상이며, 프로그램을 신뢰할 수 있는 항목으로 추가하시면 됩니다.
echo.
echo ========================================
echo 4. 주요 기능
echo ========================================
echo.
echo 4.1 웹하드 목록 관리
echo   - 지원하는 모든 웹하드 사이트 목록 확인
echo   - 사이트별 활성화/비활성화 설정
echo   - 사이트별 업로드 우선순위 설정
echo.
echo 4.2 계정 관리
echo   - 각 사이트별 계정 정보 저장 및 관리
echo   - 자동 로그인 기능
echo   - 로그인 상태 확인
echo.
echo 4.3 업로드 기능
echo   - 드래그 앤 드롭으로 파일/폴더 선택
echo   - 여러 파일 동시 업로드
echo   - 사이트별 자동 제목 생성
echo   - 자동 카테고리 선택
echo   - 이미지 자동 첨부
echo   - 스냅샷 자동 생성
echo   - 중복 파일 자동 건너뛰기
echo   - 업로드 간격 설정
echo   - 오류 발생 시 자동 재시도
echo.
echo 4.4 업로드 현황
echo   - 실시간 업로드 진행 상황 모니터링
echo   - 업로드 성공/실패 통계
echo   - 업로드 이력 조회
echo   - 업로드 로그 확인
echo.
echo 4.5 설정
echo   - 업로드 간격 설정
echo   - 재시도 횟수 설정
echo   - 중복 파일 처리 정책 설정
echo   - 이미지 처리 옵션 설정
echo   - 스냅샷 생성 옵션 설정
echo.
echo 4.6 프로그램 위치 설정
echo   - 네이티브 업로더 프로그램 경로 설정
echo   - 자동 프로그램 탐지 기능
echo.
echo ========================================
echo 5. 사용 방법
echo ========================================
echo.
echo 5.1 첫 실행 시 설정
echo.
echo   1. 계정 관리 탭에서 각 사이트별 계정 정보를 입력합니다.
echo      - 사이트별로 ID와 비밀번호를 입력합니다.
echo      - "저장" 버튼을 클릭하여 계정 정보를 저장합니다.
echo.
echo   2. 로그인 점검 탭에서 각 사이트의 로그인 상태를 확인합니다.
echo      - "로그인 점검" 버튼을 클릭하여 로그인을 테스트합니다.
echo      - 로그인에 성공하면 해당 사이트가 활성화됩니다.
echo.
echo   3. 설정 탭에서 업로드 옵션을 설정합니다.
echo      - 업로드 간격: 각 업로드 사이의 대기 시간 (초)
echo      - 재시도 횟수: 실패 시 재시도할 횟수
echo      - 중복 파일 처리: 건너뛰기 / 덮어쓰기 / 새 파일명
echo      - 이미지 처리 옵션 설정
echo.
echo 5.2 파일 업로드
echo.
echo   1. 업로드 탭으로 이동합니다.
echo.
echo   2. 업로드할 파일 또는 폴더를 드래그 앤 드롭합니다.
echo      - 여러 파일/폴더를 동시에 선택할 수 있습니다.
echo      - 파일 목록이 표시됩니다.
echo.
echo   3. 업로드할 사이트를 선택합니다.
echo      - 웹하드 목록에서 체크박스를 클릭하여 선택합니다.
echo      - 여러 사이트를 동시에 선택할 수 있습니다.
echo.
echo   4. 제목을 입력합니다 (선택사항).
echo      - 제목을 입력하지 않으면 파일명이 제목으로 사용됩니다.
echo      - 폴더를 업로드하는 경우 폴더명이 제목으로 사용됩니다.
echo.
echo   5. 카테고리를 선택합니다 (선택사항).
echo      - 각 사이트별로 카테고리를 선택할 수 있습니다.
echo      - 카테고리를 선택하지 않으면 기본 카테고리가 사용됩니다.
echo.
echo   6. "업로드 시작" 버튼을 클릭합니다.
echo      - 업로드가 시작되면 진행 상황이 실시간으로 표시됩니다.
echo      - 업로드 현황 탭에서 상세한 진행 상황을 확인할 수 있습니다.
echo.
echo ========================================
echo 6. 패치 노트
echo ========================================
echo.
echo 버전 3.0 (%datefolder%)
echo ---------------------
echo.
echo [주요 개선사항]
echo   ✓ 완전한 독립 실행형 배포 버전 (모든 종속성 포함)
echo   ✓ EXE 실행 시 경로 문제 해결 (PyInstaller 호환성 개선)
echo   ✓ 모든 사이트 설정 파일 및 데이터 파일 포함
echo   ✓ 이미지 인식 기능 개선 (예스파일, 파일몽 등)
echo   ✓ 파일 업로드 자동화 개선 (JavaScript 주입 방식)
echo.
echo [버그 수정]
echo   ✓ EXE 실행 시 사이트별 아이디가 표시되지 않던 문제 해결
echo   ✓ EXE 실행 시 설정 파일을 찾지 못하던 문제 해결
echo   ✓ 이미지 인식 실패 문제 개선 (절대 경로 사용, grayscale 옵션 조정)
echo   ✓ 예스파일 이미지 첨부 창 포커스 문제 해결
echo   ✓ 싸다파일 임시 비활성화 제거
echo   ✓ 스마트파일 모듈 import 오류 수정
echo   ✓ pywinauto 관련 오류 메시지 개선
echo   ✓ 파일조 로그인 시 아이디 입력 문제 수정
echo   ✓ 파일몽 팝업 핸들 감지 타임아웃 개선
echo.
echo [기능 개선]
echo   ✓ 예스파일 이미지 첨부 프로세스 개선
echo     - 이미지 인식 기반 버튼 클릭
echo     - 파일 다이얼로그 자동 처리
echo     - 등록 버튼 자동 클릭
echo   ✓ 파일몽 파일 첨부 방식 변경
echo     - JavaScript 주입 방식으로 변경
echo     - 파일 경로, 크기, MD5 해시 자동 주입
echo   ✓ 싸다파일 파일 첨부 방식 변경
echo     - JavaScript 주입 방식으로 변경
echo     - 파일 정보 자동 주입
echo     - 내용 입력 필드 자동 감지 및 이미지 삽입
echo   ✓ 모든 사이트 업로드 오류 처리 개선
echo     - 오류 발생 시에도 다음 사이트로 진행
echo     - 오류 정보를 메모에 기록
echo     - 업로드 간격 시간 준수
echo   ✓ 이미지 인식 재시도 기능 추가
echo     - 최대 3회까지 자동 재시도
echo     - 다양한 confidence 레벨로 시도
echo   ✓ 팝업 허용 자동 처리 추가
echo     - 파일썬, 예스파일에서 팝업 허용 자동 클릭
echo     - 게시물 확인 버튼 자동 클릭
echo.
echo [기술 개선]
echo   ✓ PyInstaller 빌드 스크립트 개선
echo     - onedir 모드로 변경 (모든 파일 포함)
echo     - 모든 데이터 파일 자동 복사
echo     - 경로 처리 로직 개선 (EXE 실행 시)
echo   ✓ 경로 처리 개선
echo     - PyInstaller 빌드 환경 감지
echo     - EXE 실행 시 올바른 경로 사용
echo     - 모든 설정 파일 경로 수정
echo   ✓ 이미지 인식 개선
echo     - _click_by_image 함수 개선
echo     - 절대 경로 사용
echo     - 이미지 파일 존재 확인 로그 추가
echo     - grayscale=False로 변경
echo     - OpenCV 예외 처리 개선
echo.
echo ========================================
echo 7. 문제 해결
echo ========================================
echo.
echo 7.1 프로그램이 실행되지 않는 경우
echo.
echo   증상: WebhardUploader.exe를 더블클릭해도 아무 반응이 없거나 오류가 발생합니다.
echo.
echo   해결 방법:
echo     1. Windows 10 이상인지 확인하세요.
echo     2. Chrome 브라우저가 설치되어 있는지 확인하세요.
echo     3. 백신 프로그램에서 프로그램을 차단했는지 확인하세요.
echo        - Windows Defender: 제외 목록에 추가
echo        - 기타 백신: 신뢰할 수 있는 프로그램으로 추가
echo     4. 관리자 권한으로 실행해 보세요.
echo     5. 배포 폴더의 모든 파일이 있는지 확인하세요.
echo        - _internal 폴더가 있는지 확인
echo        - sites 폴더가 있는지 확인
echo        - assets 폴더가 있는지 확인
echo.
echo 7.2 사이트별 아이디가 표시되지 않는 경우
echo.
echo   증상: 계정 관리 탭에서 사이트별 아이디가 표시되지 않습니다.
echo.
echo   해결 방법:
echo     1. sites\accounts.yaml 파일이 있는지 확인하세요.
echo     2. sites 폴더가 EXE와 같은 위치에 있는지 확인하세요.
echo     3. accounts.yaml 파일의 형식이 올바른지 확인하세요.
echo     4. 프로그램을 재시작해 보세요.
echo.
echo 7.3 이미지 인식이 안 되는 경우
echo.
echo   증상: 예스파일이나 파일몽에서 이미지 버튼을 찾지 못합니다.
echo.
echo   해결 방법:
echo     1. assets 폴더가 EXE와 같은 위치에 있는지 확인하세요.
echo     2. assets 폴더에 yesfile_1.png, yesfile_2.png, filemong.png 파일이 있는지 확인하세요.
echo     3. 화면 해상도/DPI 설정을 확인하세요.
echo        - Windows 설정 ^> 시스템 ^> 디스플레이
echo        - 배율이 100%%, 125%%, 150%% 등으로 설정되어 있을 수 있습니다.
echo        - 100%%로 설정하면 인식률이 향상될 수 있습니다.
echo     4. 화면을 최소화하지 말고 전체 화면으로 실행하세요.
echo     5. 다른 창이 이미지 인식 영역을 가리지 않도록 하세요.
echo.
echo 7.4 업로드가 실패하는 경우
echo.
echo   증상: 파일 업로드가 실패하거나 오류가 발생합니다.
echo.
echo   해결 방법:
echo     1. 인터넷 연결을 확인하세요.
echo     2. Chrome 브라우저가 최신 버전인지 확인하세요.
echo     3. 해당 사이트의 로그인 상태를 확인하세요.
echo        - 로그인 점검 탭에서 로그인을 테스트하세요.
echo     4. 계정 정보가 올바른지 확인하세요.
echo        - 계정 관리 탭에서 계정 정보를 확인하고 수정하세요.
echo     5. 업로드 로그를 확인하세요.
echo        - 업로드 현황 탭에서 오류 메시지를 확인하세요.
echo        - 로그 파일을 확인하세요 (프로그램 실행 폴더의 logs 폴더)
echo     6. 파일 크기 제한을 확인하세요.
echo        - 일부 사이트는 파일 크기 제한이 있을 수 있습니다.
echo     7. 업로드 간격을 늘려보세요.
echo        - 설정 탭에서 업로드 간격을 30초 이상으로 설정해 보세요.
echo.
echo ========================================
echo 8. 기술 지원
echo ========================================
echo.
echo 문제가 발생하거나 도움이 필요한 경우:
echo.
echo   1. 로그 파일 확인
echo      - 프로그램 실행 폴더의 logs 폴더를 확인하세요.
echo      - 오류 메시지가 기록되어 있을 수 있습니다.
echo.
echo   2. 업로드 현황 탭 확인
echo      - 업로드 현황 탭에서 오류 메시지를 확인하세요.
echo      - 각 업로드 항목의 상태를 확인하세요.
echo.
echo   3. 문제 보고 시 포함할 정보
echo      - Windows 버전
echo      - Chrome 버전
echo      - 오류 메시지 (있다면)
echo      - 로그 파일 (logs 폴더 내)
echo      - 문제가 발생한 사이트
echo      - 재현 단계
echo.
echo ========================================
echo                    감사합니다!
echo                    웹하드 업로더를 사용해 주셔서 감사합니다.
echo ========================================
) > "%deploy_dir%\README.txt"

REM CHANGELOG.txt 생성
(
echo ========================================
echo                    웹하드 업로더 변경 이력
echo                    (Changelog)
echo ========================================
echo.
echo 버전 3.0 (%datefolder%)
echo ======================
echo.
echo [주요 변경사항]
echo   • 완전한 독립 실행형 배포 버전으로 전환
echo     - 모든 Python 종속성 포함
echo     - PyInstaller onedir 모드 사용
echo     - 추가 설치 없이 바로 실행 가능
echo.
echo [버그 수정]
echo   • EXE 실행 시 사이트별 아이디가 표시되지 않던 문제 해결
echo   • EXE 실행 시 설정 파일을 찾지 못하던 문제 해결
echo   • 이미지 인식 실패 문제 개선
echo   • 예스파일 이미지 첨부 창 포커스 문제 해결
echo   • 싸다파일 임시 비활성화 제거
echo   • 스마트파일 모듈 import 오류 수정
echo   • pywinauto 관련 오류 메시지 개선
echo   • 파일조 로그인 시 아이디 입력 문제 수정
echo   • 파일몽 팝업 핸들 감지 타임아웃 개선
echo.
echo [기능 개선]
echo   • 예스파일 이미지 첨부 프로세스 개선
echo   • 파일몽 파일 첨부 방식 변경 (JavaScript 주입)
echo   • 싸다파일 파일 첨부 방식 변경 (JavaScript 주입)
echo   • 모든 사이트 업로드 오류 처리 개선
echo   • 이미지 인식 재시도 기능 추가
echo   • 팝업 허용 자동 처리 추가
echo.
echo [기술 개선]
echo   • PyInstaller 빌드 스크립트 개선
echo   • 경로 처리 개선
echo   • 이미지 인식 개선
echo.
) > "%deploy_dir%\CHANGELOG.txt"

echo [7/7] 배포 완료!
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
echo   - README.txt (사용 설명서)
echo   - CHANGELOG.txt (변경 이력)
echo.
echo 실행 방법:
echo   %deploy_dir%\WebhardUploader.exe
echo.
echo 다른 컴퓨터에서도 실행 가능합니다!
echo (Python이나 추가 모듈 설치 불필요)
echo.
pause

