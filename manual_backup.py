"""
수동 백업 스크립트
프로젝트 전체를 타임스탬프와 함께 백업합니다.
"""
import os
import shutil
from datetime import datetime
from pathlib import Path

# 설정
PROJECT_ROOT = Path(__file__).parent
BACKUP_BASE = Path("D:/UPLOADFACTORY_BACKUPS")  # D 드라이브 백업 폴더
IGNORE_PATTERNS = [
    "__pycache__", ".pyc", ".pyo", ".pyd",
    "build", "dist", ".git", "chrome_profile",
    "logs", "*.log", "*.tmp", "*.temp",
    "backups", ".spec", "node_modules"
]


def should_ignore(path: Path) -> bool:
    """백업에서 제외할 파일/폴더인지 확인"""
    path_str = str(path)
    for pattern in IGNORE_PATTERNS:
        if pattern in path_str:
            return True
    return False


def create_backup():
    """프로젝트 전체 백업 생성"""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_folder = BACKUP_BASE / f"backup_{timestamp}"
    
    print("=" * 60)
    print("프로젝트 백업 시작")
    print("=" * 60)
    print(f"원본: {PROJECT_ROOT}")
    print(f"백업: {backup_folder}")
    print("=" * 60)
    
    # 백업 폴더 생성
    backup_folder.mkdir(parents=True, exist_ok=True)
    
    copied_files = 0
    skipped_files = 0
    
    # 프로젝트 파일 복사
    for root, dirs, files in os.walk(PROJECT_ROOT):
        # 백업에서 제외할 디렉토리 필터링
        dirs[:] = [d for d in dirs if not should_ignore(Path(root) / d)]
        
        for file in files:
            src_path = Path(root) / file
            
            if should_ignore(src_path):
                skipped_files += 1
                continue
            
            try:
                # 상대 경로 계산
                rel_path = src_path.relative_to(PROJECT_ROOT)
                dst_path = backup_folder / rel_path
                
                # 디렉토리 생성
                dst_path.parent.mkdir(parents=True, exist_ok=True)
                
                # 파일 복사
                shutil.copy2(src_path, dst_path)
                copied_files += 1
                
                if copied_files % 100 == 0:
                    print(f"진행 중... {copied_files}개 파일 복사됨")
                    
            except Exception as e:
                print(f"[오류] {src_path} 복사 실패: {e}")
                skipped_files += 1
    
    print("=" * 60)
    print("백업 완료!")
    print(f"복사된 파일: {copied_files}개")
    print(f"건너뛴 파일: {skipped_files}개")
    print(f"백업 위치: {backup_folder}")
    print("=" * 60)


if __name__ == "__main__":
    try:
        create_backup()
    except KeyboardInterrupt:
        print("\n[취소] 백업이 취소되었습니다.")
    except Exception as e:
        print(f"\n[오류] 백업 중 오류 발생: {e}")
        import traceback
        traceback.print_exc()

