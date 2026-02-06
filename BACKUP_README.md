# 프로젝트 백업 시스템

Git처럼 프로젝트를 자동으로 백업하는 시스템입니다.

## 방법 1: Git 사용 (권장)

### 초기 설정
```bash
setup_git.bat
```

### 사용 방법
```bash
# 파일 수정 후
git add .
git commit -m "변경 내용 설명"

# 상태 확인
git status

# 이전 버전 보기
git log

# 특정 버전으로 되돌리기
git checkout [커밋해시]
```

## 방법 2: 자동 백업 (파일 변경 감지)

### 설치
```bash
pip install watchdog
```

### 실행
```bash
python auto_backup.py
```

- 파일이 수정되면 자동으로 `backups/backup_YYYYMMDD_HHMMSS/` 폴더에 백업됩니다.
- Ctrl+C로 종료할 수 있습니다.

## 방법 3: 수동 백업 (전체 프로젝트)

### 실행
```bash
backup.bat
```

또는

```bash
python manual_backup.py
```

- 프로젝트 전체를 `D:/UPLOADFACTORY_BACKUPS/backup_YYYYMMDD_HHMMSS/`에 백업합니다.
- 백업에서 제외되는 항목:
  - `__pycache__`, `*.pyc` (Python 캐시)
  - `build/`, `dist/` (빌드 파일)
  - `chrome_profile/` (Chrome 프로필)
  - `logs/` (로그 파일)
  - `backups/` (백업 폴더 자체)

## 백업 위치

- **자동 백업**: `프로젝트/backups/backup_YYYYMMDD_HHMMSS/`
- **수동 백업**: `D:/UPLOADFACTORY_BACKUPS/backup_YYYYMMDD_HHMMSS/`

## 복원 방법

1. 백업 폴더를 찾습니다.
2. 필요한 파일을 원래 위치로 복사합니다.
3. 또는 전체 백업 폴더를 새 위치에 복사하여 사용합니다.

## 권장 사항

- **Git 사용**: 코드 버전 관리에 가장 적합합니다.
- **자동 백업**: 실시간으로 파일 변경을 추적하고 싶을 때 사용합니다.
- **수동 백업**: 중요한 변경 전후에 수동으로 백업하고 싶을 때 사용합니다.

