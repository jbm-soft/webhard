"""
자동 백업 스크립트
파일 변경 시 자동으로 백업을 생성합니다.
"""
import os
import shutil
import time
from datetime import datetime
from pathlib import Path
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

# 백업 설정
PROJECT_ROOT = Path(__file__).parent
BACKUP_DIR = PROJECT_ROOT / "backups"
IGNORE_PATTERNS = [
    "__pycache__", ".pyc", ".pyo", ".pyd",
    "build", "dist", ".git", "chrome_profile",
    "logs", "*.log", "*.tmp", "*.temp",
    "backups", ".spec"
]


class BackupHandler(FileSystemEventHandler):
    """파일 변경 감지 및 백업 처리"""
    
    def __init__(self):
        self.last_backup_time = {}
        self.backup_cooldown = 5  # 5초마다 한 번씩만 백업
        
    def should_ignore(self, path: Path) -> bool:
        """백업에서 제외할 파일/폴더인지 확인"""
        path_str = str(path)
        for pattern in IGNORE_PATTERNS:
            if pattern in path_str:
                return True
        return False
    
    def create_backup(self, file_path: Path):
        """파일 변경 시 백업 생성"""
        if self.should_ignore(file_path):
            return
        
        # 쿨다운 체크
        now = time.time()
        if file_path in self.last_backup_time:
            if now - self.last_backup_time[file_path] < self.backup_cooldown:
                return
        
        self.last_backup_time[file_path] = now
        
        try:
            # 백업 폴더 생성
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_folder = BACKUP_DIR / f"backup_{timestamp}"
            backup_folder.mkdir(parents=True, exist_ok=True)
            
            # 상대 경로 계산
            try:
                rel_path = file_path.relative_to(PROJECT_ROOT)
            except ValueError:
                return  # 프로젝트 외부 파일
            
            backup_path = backup_folder / rel_path
            backup_path.parent.mkdir(parents=True, exist_ok=True)
            
            # 파일 복사
            if file_path.is_file():
                shutil.copy2(file_path, backup_path)
                print(f"[백업] {rel_path} -> {backup_folder.name}")
            
        except Exception as e:
            print(f"[오류] 백업 실패: {file_path} - {e}")
    
    def on_modified(self, event):
        """파일 수정 감지"""
        if not event.is_directory:
            self.create_backup(Path(event.src_path))
    
    def on_created(self, event):
        """파일 생성 감지"""
        if not event.is_directory:
            self.create_backup(Path(event.src_path))


def start_auto_backup():
    """자동 백업 시작"""
    print("=" * 50)
    print("자동 백업 시스템 시작")
    print("=" * 50)
    print(f"프로젝트 경로: {PROJECT_ROOT}")
    print(f"백업 폴더: {BACKUP_DIR}")
    print(f"감시 중... (Ctrl+C로 종료)")
    print("=" * 50)
    
    # 백업 폴더 생성
    BACKUP_DIR.mkdir(exist_ok=True)
    
    # 파일 시스템 감시 시작
    event_handler = BackupHandler()
    observer = Observer()
    observer.schedule(event_handler, str(PROJECT_ROOT), recursive=True)
    observer.start()
    
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()
        print("\n[종료] 자동 백업 시스템을 종료합니다...")
    
    observer.join()


if __name__ == "__main__":
    try:
        from watchdog.observers import Observer
        from watchdog.events import FileSystemEventHandler
    except ImportError:
        print("[오류] watchdog 라이브러리가 설치되지 않았습니다.")
        print("설치 명령: pip install watchdog")
        exit(1)
    
    start_auto_backup()

