# 로컬 설치 및 실행 가이드

## 필수 요구사항

### 1. Python 버전
- **Python 3.8 이상** (권장: Python 3.10 이상)
- 확인 방법:
  ```bash
  python --version
  # 또는
  python3 --version
  ```

### 2. 필수 패키지 설치

프로젝트 루트 디렉토리에서 다음 명령 실행:

```bash
pip install -r requirements.txt
```

또는 개별 설치:

```bash
pip install PySide6>=6.6
pip install selenium>=4.21.0
pip install webdriver-manager>=4.0.2
pip install PyYAML>=6.0.1
pip install opencv-python>=4.8.0
pip install Pillow>=10.0.0
pip install pywinauto>=0.6.8
```

### 3. Chrome 브라우저

Selenium이 Chrome을 사용하므로 **Google Chrome**이 설치되어 있어야 합니다.

- Chrome이 설치되어 있지 않으면: https://www.google.com/chrome/
- `webdriver-manager`가 자동으로 ChromeDriver를 다운로드하므로 별도 설치 불필요

### 4. 설정 파일 준비

#### 필수 설정 파일

1. **`sites/accounts.yaml`** - 사이트별 계정 정보
   ```yaml
   메가파일:
     - "아이디"
     - "비밀번호"
   빅파일:
     - "아이디"
     - "비밀번호"
   # ... 기타 사이트
   ```

2. **`sites/sites.yaml`** - 사이트 설정 (이미 포함되어 있음)

3. **`sites/upload_info.yaml`** - 업로드 정보 (이미 포함되어 있음)

#### 선택적 설정 파일

- `sites/program_paths.yaml` - 네이티브 프로그램 경로 (자동 탐색 가능)
- `sites/site_categories.yaml` - 사이트별 카테고리 설정
- `sites/favorites.yaml` - 즐겨찾기

## 실행 방법

### 콘솔에서 실행

```bash
python -m app
```

또는

```bash
python app/__main__.py
```

### Windows에서 실행

```cmd
python -m app
```

## 네이티브 프로그램 (선택사항)

네이티브 업로드 프로그램을 사용하려면 다음 프로그램들이 설치되어 있어야 합니다:

1. **빅파일**: `BigFileUploader.exe` 또는 `BigFileUploadAuto.exe`
   - 기본 경로: `C:\Users\<사용자명>\AppData\Local\BigFile\`
   
2. **파일시티**: `FileCity Smart Uploader`
   - 기본 경로: `C:\Program Files (x86)\FileCity Smart Upload\FileCitySU.exe`
   
3. **미투디스크**: `Me2disk Smart Uploader`
   - 기본 경로: `C:\Program Files (x86)\Me2disk Smart Upload\Me2diskSU.exe`
   
4. **파일캐스트**: `FileCast Smart Uploader`
   - 기본 경로: `C:\Program Files (x86)\FileCast Smart Upload\FileCastSU.exe`

> **참고**: 프로그램 경로는 "프로그램 위치" 탭에서 수동으로 설정할 수 있으며, 자동 탐색도 지원합니다.

## 문제 해결

### 1. `ModuleNotFoundError` 발생 시

```bash
# 가상환경 활성화 확인
# Windows:
venv\Scripts\activate

# Linux/Mac:
source venv/bin/activate

# requirements.txt 재설치
pip install -r requirements.txt
```

### 2. ChromeDriver 오류

- Chrome 브라우저가 최신 버전인지 확인
- `webdriver-manager`가 자동으로 맞는 버전을 다운로드합니다
- 수동 설치가 필요한 경우: https://chromedriver.chromium.org/

### 3. `pywinauto` 오류 (네이티브 프로그램 사용 시)

```bash
pip install --upgrade pywinauto
```

### 4. 권한 오류 (네이티브 프로그램 실행 시)

- 일부 프로그램은 관리자 권한이 필요할 수 있습니다
- 프로그램을 관리자 권한으로 실행하거나
- UAC 설정을 확인하세요

### 5. 한글 인코딩 오류

- Windows에서 콘솔 인코딩 설정:
  ```cmd
  chcp 65001
  ```

## 개발 환경 설정 (선택사항)

### 가상환경 사용 (권장)

```bash
# 가상환경 생성
python -m venv venv

# 가상환경 활성화
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# 패키지 설치
pip install -r requirements.txt
```

### IDE 설정

- **VS Code**: Python 확장 설치
- **PyCharm**: 프로젝트 인터프리터를 가상환경으로 설정

## 체크리스트

실행 전 확인:

- [ ] Python 3.8+ 설치됨
- [ ] `pip install -r requirements.txt` 실행 완료
- [ ] Chrome 브라우저 설치됨
- [ ] `sites/accounts.yaml`에 계정 정보 입력됨
- [ ] (선택) 네이티브 프로그램 설치 및 경로 설정

## 빠른 시작

```bash
# 1. 프로젝트 클론/다운로드
cd webhard-uploader-v3

# 2. 패키지 설치
pip install -r requirements.txt

# 3. 계정 정보 설정
# sites/accounts.yaml 파일 편집

# 4. 실행
python -m app
```

## 추가 정보

- 로그 파일: `logs/` 디렉토리
- 설정 파일: `sites/` 디렉토리
- 자세한 사용법: `README.md` 참고

