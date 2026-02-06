"""
D 드라이브 배포 폴더 생성 스크립트
독립적으로 실행 가능한 배포 패키지 생성
"""
import os
import shutil
import sys
from pathlib import Path
from datetime import datetime

# Windows 콘솔 인코딩 설정
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

# 배포 날짜 (넘버링 증가)
DEPLOY_DATE = "20260104"
DEPLOY_FOLDER = f"webhard_uploader_{DEPLOY_DATE}"
DEPLOY_PATH = Path("D:/") / DEPLOY_FOLDER

# 복사할 디렉토리 목록
DIRS_TO_COPY = [
    "app",
    "assets",
    "sites",
    "configs",
    "schemas",
    "themes",
]

# 복사할 파일 목록
FILES_TO_COPY = [
    "requirements.txt",
    "yesfile_image_uploader.py",
    "filemong_file_uploader.py",
    "README.md",
    "SETUP.md",
    "run_app.bat",
    "run.bat",
    "PATCHNOTES_20260103.md",
    "사용설명서_상세_20260103.md",
    "DEPLOY_REQUIREMENTS.txt",
]

# 제외할 디렉토리/파일 패턴
EXCLUDE_PATTERNS = [
    "__pycache__",
    "*.pyc",
    "*.pyo",
    ".git",
    ".gitignore",
    "*.log",
    "logs",
    "dist",
    "build",
    "backups",
    "chrome_profile",
    "test_upload_structure",
    ".pytest_cache",
    "*.spec",
    "*.db",
    "*.db-journal",
    "auth_server",  # 배포에는 불필요
]

def should_exclude(path_str: str) -> bool:
    """제외할 경로인지 확인"""
    for pattern in EXCLUDE_PATTERNS:
        if pattern in path_str:
            return True
    return False

def copy_directory(src: Path, dst: Path):
    """디렉토리 복사 (제외 패턴 적용)"""
    if not src.exists():
        print(f"[WARN] 경로 없음: {src}")
        return
    
    copied_count = 0
    for root, dirs, files in os.walk(src):
        # 제외할 디렉토리 제거
        dirs[:] = [d for d in dirs if not should_exclude(os.path.join(root, d))]
        
        # 상대 경로 계산
        rel_path = os.path.relpath(root, src)
        dst_dir = dst / rel_path if rel_path != "." else dst
        dst_dir.mkdir(parents=True, exist_ok=True)
        
        # 파일 복사
        for file in files:
            if should_exclude(file):
                continue
            src_file = Path(root) / file
            dst_file = dst_dir / file
            try:
                shutil.copy2(src_file, dst_file)
                copied_count += 1
            except Exception as e:
                print(f"[FAIL] 복사 실패: {src_file} - {e}")
    
    print(f"[OK] {copied_count}개 파일 복사 완료")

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

def create_readme(deploy_path: Path):
    """README 파일 생성"""
    readme_content = f"""================================================================================
  Webhard Uploader v3 - 독립 실행 배포 패키지
  Release Date: 2026년 1월 3일
  Version: v3.0.0
================================================================================

📦 배포 내용
-----------
이 패키지는 Python이 설치된 모든 Windows 컴퓨터에서 독립적으로 실행 가능합니다.

✅ 모든 사이트가 정상 작동합니다!
✅ 예스파일, 파일몽 완벽 자동화 구현
✅ 다중 파일 업로드 지원
✅ 안정성 및 성능 대폭 개선

🚀 빠른 시작
-----------

1. Python 설치 확인
   python --version
   (Python 3.8 이상 필요)

2. 의존성 설치
   pip install -r DEPLOY_REQUIREMENTS.txt

3. 계정 정보 설정
   sites/accounts.yaml 파일을 생성하고 계정 정보 입력

4. 프로그램 실행
   python -m app
   또는
   run_app.bat 더블클릭

📋 포함된 파일
--------------
- app/                    : 메인 애플리케이션 코드
- assets/                 : 이미지 및 리소스 파일
- sites/                  : 사이트 설정 파일
- yesfile_image_uploader.py : 예스파일 이미지 첨부 스크립트
- filemong_file_uploader.py : 파일몽 파일 첨부 스크립트
- DEPLOY_REQUIREMENTS.txt : 배포용 의존성 (모든 모듈 포함)
- PATCHNOTES_20260103.md  : 상세 패치노트
- 사용설명서_상세_20260103.md : 상세 사용설명서

🔧 주요 기능
-----------
✅ 예스파일: 이미지/파일 첨부 완전 자동화
✅ 파일몽: 네이티브 다이얼로그 완전 자동화
✅ 빅파일, 파일시티, 미투디스크, 파일캐스트: 다중 파일 업로드 지원
✅ 모든 웹 기반 사이트: 안정적인 업로드 지원

⚠️ 주의사항
-----------
- Windows 10 이상 필요
- Google Chrome 브라우저 필요
- 예스파일/파일몽 사용 시 관리자 권한 요청이 나타날 수 있습니다 (정상 동작)
- Python 3.8 이상이 설치되어 있어야 합니다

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
    
    readme_path = deploy_path / "README_배포.txt"
    with open(readme_path, 'w', encoding='utf-8') as f:
        f.write(readme_content)
    print(f"[OK] README 파일 생성: {readme_path}")

def main():
    """메인 함수"""
    base_dir = Path.cwd()
    
    # D 드라이브 확인
    if not Path("D:/").exists():
        print("[ERROR] D 드라이브가 존재하지 않습니다!")
        print("C 드라이브에 배포 폴더를 생성합니다...")
        deploy_path = Path("C:/") / DEPLOY_FOLDER
    else:
        deploy_path = DEPLOY_PATH
    
    # 기존 배포 폴더 삭제
    if deploy_path.exists():
        print(f"[DELETE] 기존 배포 폴더 삭제: {deploy_path}")
        shutil.rmtree(deploy_path)
    
    # 배포 폴더 생성
    deploy_path.mkdir(parents=True, exist_ok=True)
    print(f"[CREATE] 배포 폴더 생성: {deploy_path}")
    
    # 디렉토리 복사
    for dir_name in DIRS_TO_COPY:
        src_dir = base_dir / dir_name
        if src_dir.exists():
            dst_dir = deploy_path / dir_name
            print(f"\n[DIR] 디렉토리 복사: {dir_name}")
            copy_directory(src_dir, dst_dir)
        else:
            print(f"[WARN] 디렉토리 없음: {dir_name}")
    
    # 파일 복사
    print(f"\n[FILE] 파일 복사:")
    for file_name in FILES_TO_COPY:
        src_file = base_dir / file_name
        if src_file.exists():
            dst_file = deploy_path / file_name
            try:
                shutil.copy2(src_file, dst_file)
                print(f"[OK] 복사: {file_name}")
            except Exception as e:
                print(f"[FAIL] 복사 실패: {file_name} - {e}")
        else:
            print(f"[WARN] 파일 없음: {file_name}")
    
    # README 파일 생성
    print(f"\n[README] README 파일 생성...")
    create_readme(deploy_path)
    
    print(f"\n[SUCCESS] 배포 폴더 생성 완료!")
    print(f"[PATH] {deploy_path}")
    print(f"[SIZE] 배포 폴더 크기: {get_folder_size(deploy_path) / (1024*1024):.2f} MB")
    print(f"\n[INFO] 이제 다른 컴퓨터에서도 이 폴더를 복사하여 사용할 수 있습니다!")
    print(f"[INFO] 단, Python 3.8 이상과 Chrome 브라우저가 설치되어 있어야 합니다.")

if __name__ == "__main__":
    main()

