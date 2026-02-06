@echo off
chcp 65001 >nul
echo ========================================
echo UPLOADFACTORY EXE 빌드 스크립트
echo ========================================
echo.

REM PyInstaller 설치 확인
python -c "import PyInstaller" 2>nul
if errorlevel 1 (
    echo [오류] PyInstaller가 설치되지 않았습니다.
    echo 설치 중...
    pip install pyinstaller
    if errorlevel 1 (
        echo [오류] PyInstaller 설치 실패
        pause
        exit /b 1
    )
)

echo.
echo [1/4] 기존 빌드 파일 정리...
if exist "dist\UPLOADFACTORY" rmdir /s /q "dist\UPLOADFACTORY"
if exist "build\UPLOADFACTORY" rmdir /s /q "build\UPLOADFACTORY"
if exist "UPLOADFACTORY.exe" del /q "UPLOADFACTORY.exe"
if exist "UPLOADFACTORY.spec" del /q "UPLOADFACTORY.spec"

echo.
echo [2/4] 아이콘 파일 확인...
if exist "assets\upload_factory_logo.ico" (
    echo [확인] 아이콘 파일 발견: assets\upload_factory_logo.ico
) else (
    echo [경고] upload_factory_logo.ico 파일이 없습니다.
    echo PNG 파일이 있으면 자동으로 변환을 시도합니다...
    if exist "assets\upload_factory_logo.png" (
        echo [정보] PNG 파일 발견, ICO 변환 시도...
        python -c "from PIL import Image; img = Image.open('assets/upload_factory_logo.png'); img.save('assets/upload_factory_logo.ico', format='ICO', sizes=[(256,256), (128,128), (64,64), (32,32), (16,16)])" 2>nul
        if exist "assets\upload_factory_logo.ico" (
            echo [성공] ICO 파일 변환 완료
        ) else (
            echo [경고] ICO 변환 실패, 아이콘 없이 빌드합니다...
        )
    ) else (
        echo [경고] 아이콘 파일을 찾을 수 없습니다. 아이콘 없이 빌드합니다...
    )
)

echo.
echo [3/4] 빌드 스펙 파일 확인...
if not exist "build_uploadfactory.spec" (
    echo [오류] build_uploadfactory.spec 파일이 없습니다.
    pause
    exit /b 1
)

echo.
echo [4/4] PyInstaller로 빌드 시작...
echo 이 작업은 몇 분이 소요될 수 있습니다...
echo 빌드 중에는 창을 닫지 마세요...
echo.

pyinstaller build_uploadfactory.spec --clean --noconfirm

if errorlevel 1 (
    echo.
    echo [오류] 빌드 실패
    echo 오류 메시지를 확인하세요.
    pause
    exit /b 1
)

echo.
echo ========================================
echo 빌드 완료!
echo ========================================
echo.
echo 실행 파일 위치: dist\UPLOADFACTORY\UPLOADFACTORY.exe
echo.
echo 빌드된 파일을 다른 컴퓨터에서 실행하려면:
echo dist\UPLOADFACTORY 폴더 전체를 복사하세요.
echo.
echo 관리자 권한으로 실행됩니다.
echo.
pause

