# 웹하드 업로더 배포 가이드

## 📋 목차
1. [배포 전 체크리스트](#배포-전-체크리스트)
2. [종속성 및 모듈 구조](#종속성-및-모듈-구조)
3. [배포 스크립트 실행](#배포-스크립트-실행)
4. [문제 해결](#문제-해결)
5. [AI 인수인계 정보](#ai-인수인계-정보)

---

## 배포 전 체크리스트

### ✅ 필수 확인사항
- [ ] Python 3.12 환경 확인
- [ ] 모든 종속성 패키지 설치 확인
- [ ] 라이센스 만료일 확인 (`app/core/license_check.py`)
- [ ] 타임아웃 설정 확인 (`app/tabs/upload_test_tab.py`)
- [ ] COM 초기화 코드 확인 (`app/__main__.py`)

### 📦 핵심 종속성 패키지
```
selenium
webdriver-manager
PySide6
pywinauto
pyautogui
PIL (Pillow)
pyyaml
psutil
pyperclip
pywin32
opencv-python (cv2)
numpy
requests
comtypes
```

---

## 종속성 및 모듈 구조

### 1. 루트 레벨 모듈 (반드시 포함)

#### 📄 업로더 모듈
- `yesfile_image_uploader.py` - 예스파일 이미지 첨부 자동화
- `filemong_file_uploader.py` - 파일몽 파일 첨부 자동화
- `close_megafile_dialog_admin.py` - 메가파일 다이얼로그 닫기
- `native_uploader_admin.py` - 네이티브 업로더 관리자 권한 실행

### 2. 데이터 폴더 (반드시 포함)

#### 📁 필수 폴더 구조
```
assets/               # 아이콘, 이미지 템플릿 파일
  - mega_close.png   # 메가파일 닫기 버튼 템플릿
  - yesfile_1.png    # 예스파일 이미지 추가 버튼
  - yesfile_2.png    # 예스파일 등록하기 버튼
  - filemong1.png    # 파일몽 버튼 1
  - filemong2.png    # 파일몽 버튼 2
  - filemong3.png    # 파일몽 버튼 3
  - filemong4.png    # 파일몽 버튼 4
  - upload_factory_logo.ico

sites/                # 사이트 설정
configs/              # 사용자 설정
schemas/              # 설정 스키마
data/                 # 앱 데이터
themes/               # UI 테마

app/
  - data/            # 앱 런타임 데이터
  - qss/             # Qt 스타일시트
  - assets/          # 앱 에셋
  - settings.yaml    # 앱 설정
  - sites/
    - config.yaml    # 사이트 설정
```

### 3. COM 초기화 문제 해결

#### ⚠️ 핵심 문제: comtypes COM 초기화 충돌

**증상:**
```
OSError: [WinError -2147417850] 스레드 모드가 설정된 후에는 바꿀 수 없습니다
```

**원인:**
- `pywinauto` → `comtypes` import 시 자동 COM 초기화
- 이미 다른 모드로 COM이 초기화된 상태에서 충돌

**해결 방법 (app/__main__.py):**
```python
# comtypes import 전에 COM 초기화
if sys.platform == 'win32':
    try:
        import ctypes
        # comtypes의 자동 초기화 비활성화
        try:
            import comtypes
            comtypes.CoInitialize = lambda: None
            comtypes.CoInitializeEx = lambda x: None
        except:
            pass
        # STA 모드 강제 초기화
        ctypes.windll.ole32.CoInitialize(None)
    except Exception:
        pass
```

### 4. PyInstaller Hidden Imports

#### 🔍 필수 Hidden Imports
```python
# Windows 관련
"--hidden-import=win32com",
"--hidden-import=win32com.client",
"--hidden-import=win32api",
"--hidden-import=win32con",
"--hidden-import=win32gui",
"--hidden-import=win32clipboard",
"--hidden-import=comtypes",          # ⭐ 중요!
"--hidden-import=comtypes.client",   # ⭐ 중요!

# Selenium
"--hidden-import=selenium",
"--hidden-import=selenium.webdriver",
"--hidden-import=selenium.webdriver.chrome",

# GUI
"--hidden-import=PySide6",
"--hidden-import=PySide6.QtCore",
"--hidden-import=PySide6.QtGui",
"--hidden-import=PySide6.QtWidgets",

# 자동화
"--hidden-import=pywinauto",
"--hidden-import=pyautogui",
"--hidden-import=cv2",
"--hidden-import=numpy",

# 프로젝트 모듈
"--hidden-import=app.tabs.upload_test_tab",
"--hidden-import=app.uploader",
"--hidden-import=app.core.license_check",
```

#### 🔧 Collect All (전체 하위 모듈 포함)
```python
"--collect-all=selenium",
"--collect-all=webdriver_manager",
"--collect-all=PySide6",
"--collect-all=pywinauto",
"--collect-all=comtypes",  # ⭐ 중요!
```

---

## 배포 스크립트 실행

### 1. 배포 명령어
```bash
cd c:\webhard-uploader-v3
python build_deployment_fixed.py
```

### 2. 배포 프로세스

#### 📝 단계별 진행
1. **의존성 체크** - PyInstaller 및 필수 패키지 확인
2. **빌드 정리** - 기존 build, dist 폴더 삭제
3. **EXE 빌드** - PyInstaller로 실행 파일 생성
4. **파일 배포** - D:\webhard-uploader-deploy\YYYYMMDD_fixed_N 폴더에 복사
5. **README 생성** - 사용자 가이드 자동 생성
6. **완료** - 배포 폴더 자동으로 열림

#### ⏱️ 예상 소요 시간
- 전체 빌드: 약 5-10분
- 배포 폴더 크기: 약 300-500MB

### 3. 배포 후 확인사항

#### ✅ 필수 확인
1. **WebhardUploader.exe** 실행 가능 여부
2. **_internal/** 폴더 존재 확인
3. **assets/** 폴더 내 이미지 파일 확인
4. **sites/**, **configs/** 폴더 확인
5. 드래그 앤 드롭 기능 테스트
6. 각 사이트 로그인 및 업로드 테스트

---

## 문제 해결

### 🐛 자주 발생하는 오류

#### 1. COM 초기화 오류
```
OSError: [WinError -2147417850] 스레드 모드가 설정된 후에는 바꿀 수 없습니다
```
**해결:** `app/__main__.py`의 COM 초기화 코드 확인 및 comtypes 비활성화

#### 2. 모듈 import 오류
```
ModuleNotFoundError: No module named 'XXX'
```
**해결:** `build_deployment_fixed.py`에 hidden-import 추가

#### 3. 템플릿 이미지 찾을 수 없음
```
FileNotFoundError: [Errno 2] No such file or directory: 'assets/yesfile_1.png'
```
**해결:** `--add-data` 명령어로 assets 폴더 추가 확인

#### 4. 드래그 앤 드롭 작동 안 함
**해결:** COM STA 모드 초기화 확인

---

## AI 인수인계 정보

### 📌 핵심 파일 위치

#### 1. 메인 엔트리포인트
- **파일:** `app/__main__.py`
- **역할:** COM 초기화, 메인 UI 시작
- **중요:** 반드시 맨 위에서 COM 초기화 필요

#### 2. 업로드 로직
- **파일:** `app/tabs/upload_test_tab.py` (16,831줄)
- **역할:** 모든 사이트 업로드 처리
- **타임아웃 설정 위치:**
  - 1778라인: 예스파일 페이지 로드 타임아웃 (4초)
  - 1779라인: 예스파일 스크립트 타임아웃 (3초)
  - 1781라인: 기타 사이트 페이지 로드 타임아웃 (8초)
  - 1782라인: 기타 사이트 스크립트 타임아웃 (5초)

#### 3. 이미지 업로더 모듈
- **파일:** `yesfile_image_uploader.py`
- **역할:** 예스파일 이미지 첨부 자동화
- **의존성:** pywinauto, cv2, pyautogui, win32gui

#### 4. 파일 업로더 모듈
- **파일:** `filemong_file_uploader.py`
- **역할:** 파일몽 파일 첨부 자동화
- **의존성:** pywinauto, cv2, win32gui

#### 5. 라이센스 관리
- **파일:** `app/core/license_check.py`
- **현재 설정:** 2026년 1월 25일까지
- **수정 라인:** 25라인 `LICENSE_EXPIRY_DATE`

#### 6. 배포 스크립트
- **파일:** `build_deployment_fixed.py`
- **역할:** PyInstaller 실행 및 배포 폴더 생성
- **출력 위치:** `D:\webhard-uploader-deploy\YYYYMMDD_fixed_N\`

### 🔧 수정 시 주의사항

#### 새 모듈 추가 시
1. `build_deployment_fixed.py`에 `--hidden-import` 추가
2. `--collect-submodules` 추가 (하위 모듈 많은 경우)
3. `--collect-all` 추가 (바이너리 파일 포함 시)

#### 새 에셋 추가 시
1. `build_deployment_fixed.py`의 `--add-data` 섹션에 추가
2. 형식: `"소스경로;대상경로"`
3. 예: `"--add-data", "assets/new_icon.png;assets"`

#### COM 관련 라이브러리 사용 시
1. `app/__main__.py`에서 COM 초기화 먼저 확인
2. `comtypes` 자동 초기화 비활성화 적용
3. PyInstaller hidden import에 추가

### 📊 성능 최적화 포인트

#### 타임아웃 설정 기준 (3초 이상 확인 필요)
```python
# 예스파일 (빠른 로그인)
set_page_load_timeout(4)    # 페이지 로드
set_script_timeout(3)       # 스크립트 실행

# 기타 사이트
set_page_load_timeout(8)    # 페이지 로드
set_script_timeout(5)       # 스크립트 실행
```

#### 대기 시간 최적화 영역
- 로그인 완료 후 대기
- 파일 업로드 버튼 클릭 후 대기
- 이미지 추가 완료 후 대기
- 파일 선택창 열림 대기

### 🎯 테스트 체크리스트

#### 기능 테스트
- [ ] 드래그 앤 드롭 파일 추가
- [ ] 각 사이트 로그인
- [ ] 파일 업로드
- [ ] 이미지 업로드
- [ ] 폴더 업로드
- [ ] 카테고리 선택
- [ ] 업로드 진행 상황 표시

#### 성능 테스트
- [ ] 로그인 속도 (5초 이내)
- [ ] 페이지 로드 속도 (10초 이내)
- [ ] 대용량 파일 업로드 (1GB 이상)
- [ ] 다중 파일 업로드
- [ ] 장시간 실행 안정성

---

## 버전 관리

### 현재 배포 정보
- **배포 날짜:** 2026-01-22
- **버전 번호:** 20260122_fixed_1
- **라이센스 만료:** 2026-01-25
- **Python 버전:** 3.12.0
- **PyInstaller 버전:** 6.3.0

### 변경 이력
```
2026-01-22:
- COM 초기화 문제 해결 (comtypes 충돌)
- 타임아웃 최적화 (예스파일: 4초/3초, 기타: 8초/5초)
- 라이센스 2026-01-25로 설정
- 배포 가이드 문서 작성

2026-01-18:
- 예스파일 프로필 설정 추가 (Profile 1)
- 로컬 네트워크 액세스 허용 설정 적용

2026-01-09:
- 파일몽 딜레이 최적화
- 파일캐스트 렉 문제 해결
```

---

## 📞 지원 및 문의

### 문제 발생 시
1. **로그 확인:** `logs/` 폴더 내 로그 파일
2. **디버그 모드:** 환경 변수 `DEBUG=1` 설정
3. **오류 스크린샷:** `logs/yesfile_debug/`, `logs/filemong_uploader/` 확인

### 개발 환경 설정
```bash
# 가상환경 생성
python -m venv .venv

# 가상환경 활성화
.venv\Scripts\activate

# 종속성 설치
pip install -r requirements.txt

# 개발 모드 실행
python -m app
```

---

**마지막 업데이트:** 2026-01-22  
**작성자:** AI Assistant  
**문서 버전:** 1.0
