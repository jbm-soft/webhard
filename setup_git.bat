@echo off
chcp 65001 >nul
echo ========================================
echo Git 초기화 및 첫 커밋
echo ========================================
echo.

REM Git 설치 확인
git --version >nul 2>&1
if errorlevel 1 (
    echo [오류] Git이 설치되지 않았습니다.
    echo Git을 설치해주세요: https://git-scm.com/download/win
    pause
    exit /b 1
)

echo [1/4] Git 저장소 초기화...
git init
if errorlevel 1 (
    echo [오류] Git 초기화 실패
    pause
    exit /b 1
)

echo.
echo [2/4] .gitignore 파일 확인...
if not exist ".gitignore" (
    echo [경고] .gitignore 파일이 없습니다.
) else (
    echo [확인] .gitignore 파일 발견
)

echo.
echo [3/4] 모든 파일 추가...
git add .
if errorlevel 1 (
    echo [오류] 파일 추가 실패
    pause
    exit /b 1
)

echo.
echo [4/4] 첫 커밋 생성...
git commit -m "Initial commit - UPLOADFACTORY 프로젝트"
if errorlevel 1 (
    echo [경고] 커밋 실패 (파일이 없거나 변경사항이 없을 수 있음)
)

echo.
echo ========================================
echo Git 설정 완료!
echo ========================================
echo.
echo 사용 방법:
echo   1. 파일 수정 후: git add .
echo   2. 커밋: git commit -m "변경 내용 설명"
echo   3. 상태 확인: git status
echo   4. 이전 버전 보기: git log
echo   5. 이전 버전으로 되돌리기: git checkout [커밋해시]
echo.
pause

