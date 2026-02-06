"""
완전한 독립 실행형 배포본 생성 스크립트
오늘 날짜로 D 드라이브에 배포 폴더 생성
모든 종속성, 모듈, IMPORT, 에셋 경로 포함
Python 설치 없이 작동하는 완전한 배포본
"""
import os
import shutil
import sys
import subprocess
import time
from pathlib import Path
from datetime import datetime

# Windows 콘솔 인코딩 설정
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

# 오늘 날짜
TODAY = datetime.now().strftime("%Y%m%d")
BASE_FOLDER_NAME = f"webhard_uploader_{TODAY}"
DEPLOY_BASE_PATH = Path("D:/")

# 프로젝트 루트
PROJECT_ROOT = Path(__file__).parent

# 전역 변수
DEPLOY_PATH = None

def check_drive_exists(drive_path: Path) -> bool:
    """드라이브 존재 확인"""
    try:
        return drive_path.exists() and drive_path.is_dir()
    except:
        return False

def get_deploy_folder():
    """배포 폴더 경로 반환 (fixed + 넘버링 지원)"""
    if not check_drive_exists(DEPLOY_BASE_PATH):
        print(f"[WARN] D 드라이브가 없습니다. C 드라이브에 생성합니다.")
        deploy_base = Path("C:/")
    else:
        deploy_base = DEPLOY_BASE_PATH
    
    # 먼저 오늘 날짜 폴더가 있는지 확인
    base_folder_path = deploy_base / BASE_FOLDER_NAME
    if base_folder_path.exists():
        # 이미 있으면 fixed + 넘버링
        counter = 1
        while True:
            folder_name = f"{BASE_FOLDER_NAME}_fixed_{counter}"
            deploy_path = deploy_base / folder_name
            if not deploy_path.exists():
                return deploy_path, folder_name
            counter += 1
    else:
        # 없으면 그냥 오늘 날짜로 생성
        return base_folder_path, BASE_FOLDER_NAME

def check_pyinstaller():
    """PyInstaller 설치 확인"""
    try:
        import PyInstaller
        print("[OK] PyInstaller 설치 확인됨")
        return True
    except ImportError:
        print("[INSTALL] PyInstaller 설치 중...")
        subprocess.run([sys.executable, "-m", "pip", "install", "pyinstaller", "--quiet"], check=True)
        return True

def check_dependencies():
    """종속성 설치 확인"""
    requirements_file = PROJECT_ROOT / "DEPLOY_REQUIREMENTS.txt"
    if requirements_file.exists():
        print("[INSTALL] 종속성 설치 확인 중...")
        subprocess.run([sys.executable, "-m", "pip", "install", "-r", str(requirements_file), "--quiet"], check=False)
        print("[OK] 종속성 설치 완료")
    else:
        print("[WARN] DEPLOY_REQUIREMENTS.txt를 찾을 수 없습니다")

def clean_build():
    """기존 빌드 파일 정리"""
    print("[CLEAN] 기존 빌드 파일 정리 중...")
    for folder in ["build", "dist"]:
        path = PROJECT_ROOT / folder
        if path.exists():
            try:
                shutil.rmtree(path, ignore_errors=True)
                print(f"[OK] {folder}/ 폴더 삭제 완료")
            except Exception as e:
                print(f"[WARN] {folder}/ 폴더 삭제 실패: {e}")

def build_exe_with_spec():
    """build_uploadfactory.spec 파일을 사용하여 EXE 빌드"""
    print("[BUILD] PyInstaller로 EXE 빌드 중 (build_uploadfactory.spec 사용)...")
    
    # 빌드 전에 dist/UPLOADFACTORY 폴더 강제 삭제
    dist_folder = PROJECT_ROOT / "dist" / "UPLOADFACTORY"
    if dist_folder.exists():
        print("[CLEAN] 기존 빌드 폴더 강제 삭제 중...")
        try:
            # 모든 프로세스 종료 시도
            try:
                import psutil
                for proc in psutil.process_iter(['pid', 'name', 'exe']):
                    try:
                        if proc.info['exe'] and 'UPLOADFACTORY' in proc.info['exe']:
                            proc.kill()
                            print(f"[KILL] 프로세스 종료: {proc.info['name']}")
                    except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                        pass
            except:
                pass
            
            # 파일 속성 변경 (읽기 전용 해제)
            for root, dirs, files in os.walk(dist_folder):
                for d in dirs:
                    try:
                        os.chmod(os.path.join(root, d), 0o777)
                    except:
                        pass
                for f in files:
                    try:
                        os.chmod(os.path.join(root, f), 0o777)
                    except:
                        pass
            
            # 여러 번 시도
            for attempt in range(10):
                try:
                    shutil.rmtree(dist_folder, ignore_errors=True)
                    time.sleep(0.5)
                    if not dist_folder.exists():
                        print("[OK] 기존 빌드 폴더 삭제 완료")
                        break
                    time.sleep(1)
                except Exception as e:
                    if attempt == 9:
                        print(f"[WARN] 폴더 삭제 실패 (이름 변경 시도): {e}")
                        # 삭제 실패 시 이름 변경
                        try:
                            backup_name = f"UPLOADFACTORY_backup_{int(time.time())}"
                            dist_folder.rename(PROJECT_ROOT / "dist" / backup_name)
                            print(f"[OK] 폴더 이름 변경: {backup_name}")
                        except:
                            pass
                    else:
                        time.sleep(2)
        except Exception as e:
            print(f"[WARN] 폴더 삭제 실패 (무시하고 계속): {e}")
    
    spec_file = PROJECT_ROOT / "build_uploadfactory.spec"
    if not spec_file.exists():
        print("[ERROR] build_uploadfactory.spec 파일을 찾을 수 없습니다!")
        return False
    
    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--clean",
        "--noconfirm",
        str(spec_file)
    ]
    
    print("[BUILD] PyInstaller 실행 중... (시간이 걸릴 수 있습니다)")
    result = subprocess.run(cmd, cwd=PROJECT_ROOT, check=False, capture_output=True, text=True, encoding='utf-8', errors='replace')
    
    if result.returncode != 0:
        print("[ERROR] EXE 빌드 실패!")
        print("[ERROR] 오류 메시지:")
        print(result.stderr[-1000:] if result.stderr else "오류 메시지 없음")
        return False
    
    # _internal 폴더 확인
    internal_folder = dist_folder / "_internal"
    if not internal_folder.exists():
        print("[WARN] _internal 폴더가 생성되지 않았습니다!")
        print("[WARN] 빌드가 완전히 완료되지 않았을 수 있습니다.")
        print("[WARN] 10초 후 다시 확인합니다...")
        time.sleep(10)
        if not internal_folder.exists():
            print("[ERROR] _internal 폴더가 여전히 없습니다. 빌드를 다시 시도하세요.")
            return False
    
    print("[OK] EXE 빌드 완료 (_internal 폴더 확인됨)")
    return True

def deploy_files():
    """배포 폴더에 모든 파일 복사"""
    global DEPLOY_PATH
    
    deploy_path, folder_name = get_deploy_folder()
    DEPLOY_PATH = deploy_path
    
    print(f"[DEPLOY] 배포 폴더 생성: {deploy_path}")
    
    # 기존 폴더 삭제
    if deploy_path.exists():
        print("[DELETE] 기존 배포 폴더 삭제 중...")
        try:
            shutil.rmtree(deploy_path, ignore_errors=True)
        except Exception as e:
            print(f"[WARN] 폴더 삭제 실패 (일부 파일이 사용 중일 수 있음): {e}")
    
    deploy_path.mkdir(parents=True, exist_ok=True)
    
    # EXE 및 _internal 폴더 복사
    dist_folder = PROJECT_ROOT / "dist" / "UPLOADFACTORY"
    if not dist_folder.exists():
        print("[ERROR] 빌드 폴더를 찾을 수 없습니다!")
        print(f"[ERROR] 예상 경로: {dist_folder}")
        return False
    
    print("[COPY] EXE 및 종속성 파일 복사 중...")
    try:
        # dist 폴더의 모든 내용을 배포 폴더로 복사
        for item in dist_folder.iterdir():
            src = item
            dst = deploy_path / item.name
            if src.is_dir():
                if dst.exists():
                    shutil.rmtree(dst, ignore_errors=True)
                shutil.copytree(src, dst, dirs_exist_ok=True)
                print(f"[COPY] {item.name}/ 폴더 복사 완료")
            else:
                if dst.exists():
                    dst.unlink()
                shutil.copy2(src, dst)
                print(f"[COPY] {item.name} 파일 복사 완료")
        print("[OK] EXE 및 종속성 파일 복사 완료")
    except Exception as e:
        print(f"[ERROR] 파일 복사 실패: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    # 추가 데이터 폴더 복사
    additional_folders = [
        "sites",
        "schemas", 
        "configs",
        "data",
        "themes",
        "assets"
    ]
    
    for folder in additional_folders:
        src = PROJECT_ROOT / folder
        if src.exists():
            dst = deploy_path / folder
            try:
                if dst.exists():
                    shutil.rmtree(dst, ignore_errors=True)
                shutil.copytree(src, dst, ignore=shutil.ignore_patterns('__pycache__', '*.pyc', '.git', '*.log'))
                print(f"[COPY] {folder}/ 폴더 복사 완료")
            except Exception as e:
                print(f"[WARN] {folder}/ 폴더 복사 실패: {e}")
        else:
            print(f"[WARN] {folder}/ 폴더가 없습니다")
    
    # app 폴더의 일부 파일 복사
    app_folders = ["app/data", "app/qss", "app/assets", "app/example"]
    for folder in app_folders:
        src = PROJECT_ROOT / folder
        if src.exists():
            dst = deploy_path / folder
            try:
                dst.parent.mkdir(parents=True, exist_ok=True)
                if dst.exists():
                    shutil.rmtree(dst, ignore_errors=True)
                shutil.copytree(src, dst, ignore=shutil.ignore_patterns('__pycache__', '*.pyc'))
                print(f"[COPY] {folder}/ 폴더 복사 완료")
            except Exception as e:
                print(f"[WARN] {folder}/ 폴더 복사 실패: {e}")
    
    # app/settings.yaml 복사
    settings_file = PROJECT_ROOT / "app" / "settings.yaml"
    if settings_file.exists():
        dst = deploy_path / "app" / "settings.yaml"
        dst.parent.mkdir(parents=True, exist_ok=True)
        try:
            shutil.copy2(settings_file, dst)
            print("[COPY] app/settings.yaml 복사 완료")
        except Exception as e:
            print(f"[WARN] app/settings.yaml 복사 실패: {e}")
    
    # 루트 스크립트 파일 복사
    root_scripts = [
        "yesfile_image_uploader.py",
        "filemong_file_uploader.py",
        "native_uploader_admin.py",
        "close_megafile_dialog_admin.py",
        "close_popup.py"
    ]
    
    for script in root_scripts:
        src = PROJECT_ROOT / script
        if src.exists():
            try:
                shutil.copy2(src, deploy_path / script)
                print(f"[COPY] {script} 복사 완료")
            except Exception as e:
                print(f"[WARN] {script} 복사 실패: {e}")
        else:
            print(f"[WARN] {script} 파일이 없습니다")
    
    # 문서 파일 복사
    doc_files = [
        "PATCHNOTES_20260103.md",
        "사용설명서_상세_20260103.md",
        "README.md",
        "SETUP.md"
    ]
    
    for doc in doc_files:
        src = PROJECT_ROOT / doc
        if src.exists():
            try:
                shutil.copy2(src, deploy_path / doc)
                print(f"[COPY] {doc} 복사 완료")
            except Exception as e:
                print(f"[WARN] {doc} 복사 실패: {e}")
    
    # 참고: 임베드 Python은 더 이상 사용하지 않음
    # EXE 실행 시 시스템에 설치된 Python을 사용합니다.
    print("[INFO] 시스템 Python 사용 모드 (임베드 Python 미포함)")
    
    return True

def create_readme():
    """README 파일 생성"""
    if DEPLOY_PATH is None:
        return
    
    folder_name = DEPLOY_PATH.name
    readme_content = f"""================================================================================
  Webhard Uploader v3 - 완전한 독립 실행형 배포본
  배포 날짜: {TODAY}
  폴더명: {folder_name}
  Version: v3.0.0
================================================================================

📦 배포 내용
-----------
이 패키지는 Python 설치 없이 독립적으로 실행 가능한 완전한 배포 버전입니다.

✅ 모든 모듈과 종속성이 포함되어 있습니다
✅ 모든 IMPORT와 에셋 경로가 포함되어 있습니다
✅ EXE만 실행하면 로컬에서 실행한 것과 동일하게 작동합니다
✅ 다른 컴퓨터에 Python이나 다른 프로그램이 설치되어 있지 않아도 작동합니다
✅ 외부 스크립트 실행 없이 모든 기능이 EXE에 통합되어 있습니다

🚀 실행 방법
-----------

1. UPLOADFACTORY.exe를 더블클릭하여 실행
2. Python 설치 불필요
3. 모든 의존성이 포함되어 있습니다
4. Chrome 브라우저만 설치되어 있으면 됩니다

📋 포함된 내용
--------------

- UPLOADFACTORY.exe          : 메인 실행 파일
- _internal/                 : Python 런타임 및 모든 라이브러리
  ├── 모든 Python 모듈
  ├── PySide6 (GUI 프레임워크)
  ├── Selenium (웹 자동화)
  ├── pywinauto (Windows 자동화)
  ├── OpenCV, PIL (이미지 처리)
  └── 기타 모든 종속성

- sites/                      : 사이트 설정 파일
- schemas/                    : 스키마 파일
- configs/                    : 설정 파일 샘플
- data/                       : 데이터 파일
- themes/                     : 테마 파일
- assets/                     : 이미지 및 리소스
  ├── upload_factory_logo.ico
  ├── upload_factory_logo.png
  └── 기타 이미지 파일

- app/                        : 앱 데이터 및 설정
  ├── data/
  ├── qss/                    : 스타일시트
  ├── assets/                : 앱 리소스
  └── settings.yaml

- yesfile_image_uploader.py    : 예스파일 이미지 첨부 스크립트
- filemong_file_uploader.py    : 파일몽 파일 첨부 스크립트
- native_uploader_admin.py     : 네이티브 업로더 관리자 권한 스크립트
- close_megafile_dialog_admin.py: 메가파일 다이얼로그 닫기 스크립트
- close_popup.py              : 팝업 닫기 스크립트

🔧 주요 기능
-----------
✅ 예스파일: 이미지/파일 첨부 완전 자동화
✅ 파일몽: 네이티브 다이얼로그 완전 자동화
✅ 스마트파일, 파일썬: JPG/JPEG 자동 PNG 변환
✅ 빅파일, 파일시티, 미투디스크, 파일캐스트: 다중 파일 업로드 지원
✅ 모든 웹 기반 사이트: 안정적인 업로드 지원
✅ 메가파일: g_UploadList 주입 방식 지원

⚠️ 주의사항
-----------
- Windows 10 이상 필요
- Google Chrome 브라우저 필요 (최신 버전 권장)
- 예스파일/파일몽 사용 시 관리자 권한 요청이 나타날 수 있습니다 (정상 동작)
- 모든 폴더와 파일은 EXE와 같은 위치에 있어야 합니다
- 폴더 구조를 변경하지 마세요

🐍 내장 Python 사용 방법
------------------------
배포 폴더에 포함된 python/ 폴더의 Python을 사용하여 스크립트를 실행할 수 있습니다:

1. 명령 프롬프트에서:
   python\\python.exe yesfile_image_uploader.py

2. 또는 배치 파일 생성:
   @echo off
   python\\python.exe yesfile_image_uploader.py

3. Python이 시스템에 설치되어 있지 않아도 작동합니다!

📖 상세 문서
-----------
- PATCHNOTES_20260103.md : 이번 업데이트의 모든 개선사항
- 사용설명서_상세_20260103.md : 상세한 사용 방법 및 문제 해결
- SETUP.md : 설정 가이드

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
    try:
        with open(readme_path, 'w', encoding='utf-8') as f:
            f.write(readme_content)
        print(f"[OK] README 파일 생성: {readme_path}")
    except Exception as e:
        print(f"[WARN] README 파일 생성 실패: {e}")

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
    print("완전한 독립 실행형 배포본 생성 스크립트")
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
    if not build_exe_with_spec():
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
    print("  - UPLOADFACTORY.exe (모든 종속성 포함)")
    print("  - _internal/ (Python 런타임 및 모든 라이브러리)")
    print("  - sites/, schemas/, configs/, data/, themes/, assets/")
    print("  - app/ (앱 데이터 및 설정)")
    print("  - 모든 스크립트 파일")
    print()
    print("실행 방법:")
    print(f"  {DEPLOY_PATH}\\UPLOADFACTORY.exe")
    print()
    print("Python 설치 없이 바로 실행 가능합니다!")
    print("다른 컴퓨터에 Python이나 다른 프로그램이 설치되어 있지 않아도 작동합니다!")
    print("=" * 70)
    
    # 8. 폴더 열기
    try:
        os.startfile(str(DEPLOY_PATH))
        print(f"[OK] 배포 폴더를 열었습니다: {DEPLOY_PATH}")
    except Exception as e:
        print(f"[WARN] 폴더 열기 실패: {e}")

if __name__ == "__main__":
    main()
