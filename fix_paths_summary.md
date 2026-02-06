# 경로 처리 수정 요약

## 문제점
배포 폴더에서 실행할 때 터미널에서 실행하는 것과 기능 동작 차이가 발생하는 이유:
1. **상대 경로 문제**: `Path("logs")`, `Path("assets")` 같은 상대 경로는 작업 디렉토리에 의존
2. **__file__ 경로 문제**: `Path(__file__).resolve().parents[N]` 같은 경로는 EXE에서 다르게 동작
3. **작업 디렉토리 차이**: EXE 실행 시 작업 디렉토리가 다를 수 있음

## 수정 사항

### 1. BASE_DIR 전역 변수 추가
- `app/tabs/upload_test_tab.py`: BASE_DIR 추가
- `app/tabs/login_check_tab.py`: BASE_DIR 추가
- PyInstaller EXE 환경 감지: `getattr(sys, 'frozen', False)`

### 2. 경로 수정
- `Path("logs")` → `BASE_DIR / "logs"`
- `Path("assets")` → `BASE_DIR / "assets"`
- `Path(__file__).resolve().parents[N]` → `BASE_DIR`
- `os.path.join("assets", ...)` → `BASE_DIR / "assets" / ...`

### 3. 수정된 파일
- `app/tabs/upload_test_tab.py`
- `app/tabs/login_check_tab.py`

## 다음 단계
1. 배포 폴더 재생성
2. 테스트하여 경로 문제 해결 확인

