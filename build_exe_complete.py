"""
완전한 EXE 빌드 및 배포 스크립트
오늘 날짜로 폴더를 생성하고 모든 모듈과 종속성을 포함하여 배포
"""
import os
import shutil
import sys
from pathlib import Path
from datetime import datetime
import subprocess

# Windows 콘솔 인코딩 설정
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

# 오늘 날짜로 폴더 생성 (넘버링 지원)
TODAY = datetime.now().strftime("%Y%m%d")
BASE_FOLDER_NAME = f"webhard_uploader_{TODAY}_fixed"
DEPLOY_BASE_PATH = Path("D:/")

def get_next_deploy_folder():
    """넘버링된 배포 폴더 경로 반환"""
    counter = 1
    while True:
        folder_name = f"{BASE_FOLDER_NAME}_{counter}"
        deploy_path = DEPLOY_BASE_PATH / folder_name
        if not deploy_path.exists():
            return deploy_path, folder_name
        counter += 1

# 프로젝트 루트
PROJECT_ROOT = Path(__file__).parent

# 전역 변수 (deploy_files에서 설정됨)
DEPLOY_PATH = None

def check_pyinstaller():
    """PyInstaller 설치 확인"""
    try:
        import PyInstaller
        print("[OK] PyInstaller 설치 확인됨")
        return True
    except ImportError:
        print("[INSTALL] PyInstaller 설치 중...")
        subprocess.run([sys.executable, "-m", "pip", "install", "pyinstaller"], check=True)
        return True

def check_dependencies():
    """종속성 설치 확인"""
    requirements_file = PROJECT_ROOT / "DEPLOY_REQUIREMENTS.txt"
    if requirements_file.exists():
        print("[INSTALL] 종속성 설치 확인 중...")
        subprocess.run([sys.executable, "-m", "pip", "install", "-r", str(requirements_file), "--quiet"], check=False)
    else:
        print("[WARN] DEPLOY_REQUIREMENTS.txt를 찾을 수 없습니다")

def clean_build():
    """기존 빌드 파일 정리"""
    print("[CLEAN] 기존 빌드 파일 정리 중...")
    for folder in ["build", "dist"]:
        path = PROJECT_ROOT / folder
        if path.exists():
            shutil.rmtree(path, ignore_errors=True)
    
    spec_file = PROJECT_ROOT / "WebhardUploader.spec"
    if spec_file.exists():
        spec_file.unlink()

def build_exe():
    """PyInstaller로 EXE 빌드"""
    print("[BUILD] PyInstaller로 EXE 빌드 중...")
    
    # PyInstaller 명령어 구성
    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--name=WebhardUploader",
        "--onedir",
        "--windowed",
        f"--icon={PROJECT_ROOT / 'assets' / 'upload_factory_logo.ico'}",
        "--add-data", f"assets;assets",
        "--add-data", f"app\\assets;app\\assets",
        "--add-data", f"app\\qss;app\\qss",
        "--add-data", f"app\\data;app\\data",
        "--add-data", f"sites;sites",
        "--add-data", f"schemas;schemas",
        "--add-data", f"configs;configs",
        "--add-data", f"data;data",
        "--add-data", f"themes;themes",
        "--add-data", f"app\\settings.yaml;app",
        "--add-data", f"yesfile_image_uploader.py;.",
        "--add-data", f"filemong_file_uploader.py;.",
        "--add-data", f"native_uploader_admin.py;.",
        "--add-data", f"close_megafile_dialog_admin.py;.",
        "--exclude-module=tkinter",
        "--exclude-module=Tkinter",
        "--hidden-import=selenium",
        "--hidden-import=webdriver_manager",
        "--hidden-import=PySide6",
        "--hidden-import=pywinauto",
        "--hidden-import=pyautogui",
        "--hidden-import=PIL",
        "--hidden-import=yaml",
        "--hidden-import=psutil",
        "--hidden-import=pyperclip",
        "--hidden-import=win32com.client",
        "--hidden-import=win32api",
        "--hidden-import=win32con",
        "--hidden-import=win32gui",
        "--hidden-import=win32clipboard",
        "--hidden-import=cv2",
        "--hidden-import=numpy",
        "--hidden-import=requests",
        "--hidden-import=core",
        "--hidden-import=core.site_config",
        "--hidden-import=core.program_finder",
        "--hidden-import=core.driver_manager",
        "--hidden-import=core.browser",
        "--hidden-import=app",
        "--hidden-import=app.tabs",
        "--hidden-import=app.tabs.upload_test_tab",
        "--hidden-import=app.tabs.smartfile_uploader",
        "--hidden-import=app.tabs.settings_b_tab",
        "--hidden-import=app.core",
        "--hidden-import=app.core.site_config",
        "--hidden-import=app.sites",
        "--hidden-import=app.uploader",
        "--hidden-import=app.uploader.bigfile_uploader",
        "--hidden-import=app.uploader.filecity_uploader",
        "--hidden-import=app.uploader.me2disk_uploader",
        "--hidden-import=app.uploader.filecast_uploader",
        "--hidden-import=app.uploader.base_uploader",
        "--collect-all=selenium",
        "--collect-all=webdriver_manager",
        "--collect-all=PySide6",
        "--collect-all=pywinauto",
        "--collect-all=pyautogui",
        "--collect-all=PIL",
        "--collect-all=yaml",
        "--collect-all=cv2",
        "--collect-all=numpy",
        "--collect-all=psutil",
        "--collect-submodules=app",
        "--collect-submodules=app.uploader",
        "--collect-submodules=app.tabs",
        "--collect-submodules=app.core",
        "--collect-submodules=core",
        "--noconfirm",
        str(PROJECT_ROOT / "app" / "__main__.py")
    ]
    
    result = subprocess.run(cmd, cwd=PROJECT_ROOT, check=False)
    if result.returncode != 0:
        print("[ERROR] EXE 빌드 실패!")
        return False
    
    print("[OK] EXE 빌드 완료")
    return True

def deploy_files():
    """배포 폴더에 파일 복사"""
    # 넘버링된 폴더 경로 가져오기
    deploy_path, folder_name = get_next_deploy_folder()
    print(f"[DEPLOY] 배포 폴더 생성: {deploy_path}")
    
    deploy_path.mkdir(parents=True, exist_ok=True)
    
    # 전역 변수로 설정 (create_readme에서 사용)
    global DEPLOY_PATH
    DEPLOY_PATH = deploy_path
    
    # EXE 및 _internal 폴더 복사
    dist_folder = PROJECT_ROOT / "dist" / "WebhardUploader"
    if not dist_folder.exists():
        print("[ERROR] 빌드 폴더를 찾을 수 없습니다!")
        return False
    
    print("[COPY] EXE 및 종속성 파일 복사 중...")
    shutil.copytree(dist_folder, DEPLOY_PATH, dirs_exist_ok=True)
    
    # 추가 데이터 파일 복사
    additional_folders = ["sites", "schemas", "configs", "data", "themes", "assets"]
    for folder in additional_folders:
        src = PROJECT_ROOT / folder
        if src.exists():
            dst = DEPLOY_PATH / folder
            if dst.exists():
                shutil.rmtree(dst, ignore_errors=True)
            shutil.copytree(src, dst, ignore=shutil.ignore_patterns('__pycache__', '*.pyc', '.git'))
            print(f"[COPY] {folder}/ 폴더 복사 완료")
    
    # app 폴더의 일부 파일 복사
    app_folders = ["app/data", "app/qss"]
    for folder in app_folders:
        src = PROJECT_ROOT / folder
        if src.exists():
            dst = DEPLOY_PATH / folder
            dst.parent.mkdir(parents=True, exist_ok=True)
            if dst.exists():
                shutil.rmtree(dst, ignore_errors=True)
            shutil.copytree(src, dst, ignore=shutil.ignore_patterns('__pycache__', '*.pyc'))
            print(f"[COPY] {folder}/ 폴더 복사 완료")
    
    # app/settings.yaml 복사
    settings_file = PROJECT_ROOT / "app" / "settings.yaml"
    if settings_file.exists():
        dst = DEPLOY_PATH / "app" / "settings.yaml"
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(settings_file, dst)
        print("[COPY] app/settings.yaml 복사 완료")
    
    # 루트 파일 복사
    root_files = [
        "yesfile_image_uploader.py",
        "filemong_file_uploader.py",
        "native_uploader_admin.py",
        "close_megafile_dialog_admin.py",
        "close_popup.py"
    ]
    for file in root_files:
        src = PROJECT_ROOT / file
        if src.exists():
            shutil.copy2(src, DEPLOY_PATH / file)
            print(f"[COPY] {file} 복사 완료")
    
    # 문서 파일 복사
    doc_files = [
        "PATCHNOTES_20260103.md",
        "사용설명서_상세_20260103.md",
        "README.md"
    ]
    for file in doc_files:
        src = PROJECT_ROOT / file
        if src.exists():
            shutil.copy2(src, DEPLOY_PATH / file)
            print(f"[COPY] {file} 복사 완료")
    
    return True

def create_readme():
    """README 파일 생성"""
    folder_name = DEPLOY_PATH.name
    readme_content = f"""================================================================================
  Webhard Uploader v3 - 완전한 배포 버전 (EXE)
  배포 날짜: {TODAY}
  폴더명: {folder_name}
  Version: v3.0.0
================================================================================

📦 배포 내용
-----------
이 패키지는 Python 설치 없이 독립적으로 실행 가능한 완전한 배포 버전입니다.

✅ 모든 모듈과 종속성이 포함되어 있습니다
✅ EXE만 실행하면 로컬에서 실행한 것과 동일하게 작동합니다
✅ 경로 문제가 모두 해결되었습니다

🚀 실행 방법
-----------

1. WebhardUploader.exe를 더블클릭하여 실행
2. Python 설치 불필요
3. 모든 의존성이 포함되어 있습니다

📋 포함된 내용
--------------
- WebhardUploader.exe          : 메인 실행 파일
- _internal/                    : Python 런타임 및 모든 라이브러리
- sites/                        : 사이트 설정 파일
- schemas/                      : 스키마 파일
- configs/                      : 설정 파일 샘플
- data/                         : 데이터 파일
- themes/                       : 테마 파일
- assets/                       : 이미지 및 리소스
- app/                          : 앱 데이터 및 설정
  ├── data/
  ├── qss/
  └── settings.yaml
- yesfile_image_uploader.py     : 예스파일 이미지 첨부 스크립트
- filemong_file_uploader.py     : 파일몽 파일 첨부 스크립트
- native_uploader_admin.py      : 네이티브 업로더 관리자 권한 스크립트
- close_megafile_dialog_admin.py: 메가파일 다이얼로그 닫기 스크립트

🔧 주요 기능
-----------
✅ 예스파일: 이미지/파일 첨부 완전 자동화
✅ 파일몽: 네이티브 다이얼로그 완전 자동화
✅ 스마트파일, 파일썬: JPG/JPEG 자동 PNG 변환
✅ 빅파일, 파일시티, 미투디스크, 파일캐스트: 다중 파일 업로드 지원
✅ 모든 웹 기반 사이트: 안정적인 업로드 지원

⚠️ 주의사항
-----------
- Windows 10 이상 필요
- Google Chrome 브라우저 필요
- 예스파일/파일몽 사용 시 관리자 권한 요청이 나타날 수 있습니다 (정상 동작)
- 모든 폴더와 파일은 EXE와 같은 위치에 있어야 합니다

📖 상세 문서
-----------
- PATCHNOTES_20260103.md : 이번 업데이트의 모든 개선사항
- 사용설명서_상세_20260103.md : 상세한 사용 방법 및 문제 해결

📞 지원
------
문제가 발생하면 다음을 확인하세요:
1. logs/ 폴더의 로그 파일 (프로그램 실행 후 생성됨)
2. 사용설명서_상세_20260103.md의 문제 해결 섹션
3. PATCHNOTES_20260103.md의 버그 수정 내역

================================================================================
Happy Uploading! 🎉
================================================================================
"""
    
    readme_path = DEPLOY_PATH / "README_배포.txt"
    with open(readme_path, 'w', encoding='utf-8') as f:
        f.write(readme_content)
    print(f"[OK] README 파일 생성: {readme_path}")

def get_folder_size(folder_path: Path) -> int:
    """폴더 크기 계산 (바이트)"""
    total = 0
    for dirpath, dirnames, filenames in os.walk(folder_path):
        for filename in filenames:
            filepath = os.path.join(dirpath, filename)
            try:
                total += os.path.getsize(filepath)
            except:
                pass
    return total

def main():
    """메인 함수"""
    print("=" * 70)
    print("완전한 EXE 빌드 및 배포 스크립트")
    print("=" * 70)
    print()
    
    # 1. PyInstaller 확인
    if not check_pyinstaller():
        print("[ERROR] PyInstaller 설치 실패!")
        return
    
    # 2. 종속성 확인
    check_dependencies()
    
    # 3. 기존 빌드 정리
    clean_build()
    
    # 4. EXE 빌드
    if not build_exe():
        print("[ERROR] EXE 빌드 실패!")
        return
    
    # 5. 배포 파일 복사
    if not deploy_files():
        print("[ERROR] 배포 파일 복사 실패!")
        return
    
    # 6. README 생성
    create_readme()
    
    # 7. 완료 메시지
    print()
    print("=" * 70)
    print("배포 완료!")
    print("=" * 70)
    folder_name = DEPLOY_PATH.name
    print(f"배포 폴더: {DEPLOY_PATH}")
    print(f"폴더명: {folder_name}")
    print(f"폴더 크기: {get_folder_size(DEPLOY_PATH) / (1024*1024):.2f} MB")
    print()
    print("포함된 내용:")
    print("  - WebhardUploader.exe (모든 종속성 포함)")
    print("  - _internal/ (Python 런타임 및 모든 라이브러리)")
    print("  - sites/, schemas/, configs/, data/, themes/, assets/")
    print("  - app/ (앱 데이터 및 설정)")
    print("  - 모든 스크립트 파일")
    print()
    print("실행 방법:")
    print(f"  {DEPLOY_PATH}\\WebhardUploader.exe")
    print()
    print("Python 설치 없이 바로 실행 가능합니다!")
    print("=" * 70)

if __name__ == "__main__":
    main()

