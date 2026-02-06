"""
배포 폴더 생성 스크립트
오늘 날짜로 배포 폴더를 생성하고 모든 필요한 파일을 복사합니다.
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

# 배포 날짜
DEPLOY_DATE = "20260103"
DEPLOY_FOLDER = f"WebhardUploader_v3_Release_{DEPLOY_DATE}"

# 복사할 디렉토리 목록
DIRS_TO_COPY = [
    "app",
    "assets",
    "sites",
    "configs",
    "schemas",
    "themes",
    "auth_server",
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
        print(f"⚠️  경로 없음: {src}")
        return
    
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
                print(f"[OK] 복사: {src_file.relative_to(Path.cwd())} -> {dst_file.name}")
            except Exception as e:
                print(f"[FAIL] 복사 실패: {src_file} - {e}")

def main():
    """메인 함수"""
    base_dir = Path.cwd()
    deploy_path = base_dir / DEPLOY_FOLDER
    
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
    
    print(f"\n[SUCCESS] 배포 폴더 생성 완료: {deploy_path}")
    print(f"[SIZE] 배포 폴더 크기: {get_folder_size(deploy_path) / (1024*1024):.2f} MB")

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

if __name__ == "__main__":
    main()

