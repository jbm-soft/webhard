# 코드 리뷰 및 개선 사항 정리

## 📋 전체 구조 검토

### ✅ 잘 구현된 부분

1. **모듈화된 구조**
   - `app/uploader/`: 업로더 어댑터 분리 (BaseUploader 인터페이스)
   - `app/tabs/`: 각 탭별 기능 분리
   - `core/`: 핵심 유틸리티 분리

2. **설정 관리**
   - YAML 기반 설정 파일들 (`sites.yaml`, `accounts.yaml`, `upload_info.yaml` 등)
   - 중앙 집중식 설정 관리 (`core/site_config.py`)

3. **네이티브 프로그램 지원**
   - pywinauto 기반 자동화
   - 프로그램 경로 자동 탐색 (`core/program_finder.py`)
   - 수동 경로 설정 지원 ("프로그램 위치" 탭)

---

## ⚠️ 개선이 필요한 부분

### 1. 에러 처리 및 로깅

#### 문제점:
- **일부 예외 처리 부족**: `except: pass` 패턴 사용
- **로깅 일관성 부족**: 일부는 `logger`, 일부는 `print()`, 일부는 `self.step.emit()`
- **에러 메시지 불명확**: 사용자에게 친화적이지 않은 기술적 메시지

#### 개선 방안:
```python
# ❌ 나쁜 예
try:
    do_something()
except:
    pass

# ✅ 좋은 예
try:
    do_something()
except SpecificException as e:
    logger.warning(f"작업 실패 (무시 가능): {e}", exc_info=True)
except Exception as e:
    logger.error(f"예상치 못한 오류: {e}", exc_info=True)
    raise
```

**필요한 작업:**
- [ ] 통합 로깅 시스템 구축 (`app/common/logger.py` 활용)
- [ ] 모든 `except: pass` 제거 및 적절한 예외 처리
- [ ] 사용자 친화적 에러 메시지 매핑
- [ ] 에러 로그 파일 저장 기능

---

### 2. 설정 검증 및 기본값

#### 문제점:
- **설정 파일 검증 부족**: YAML 파일이 손상되거나 형식이 잘못되면 프로그램 크래시
- **기본값 부재**: 필수 설정이 없을 때 명확한 안내 없음

#### 개선 방안:
```python
# 설정 검증 함수 추가
def validate_sites_yaml(data):
    """sites.yaml 검증"""
    if not isinstance(data, list):
        raise ValueError("sites.yaml은 리스트 형식이어야 합니다")
    for site in data:
        required_keys = ['key', 'name', 'url']
        for key in required_keys:
            if key not in site:
                raise ValueError(f"사이트 설정에 필수 키 '{key}'가 없습니다")
    return True
```

**필요한 작업:**
- [ ] 각 YAML 파일에 대한 검증 함수 추가
- [ ] 기본값 설정 파일 (`defaults.yaml`) 생성
- [ ] 설정 파일 손상 시 복구 메커니즘
- [ ] 설정 마이그레이션 지원 (버전 업그레이드 시)

---

### 3. 업로더 어댑터 일관성

#### 문제점:
- **구현 수준 불일치**: 일부 업로더는 완전 구현, 일부는 미완성
- **에러 처리 패턴 불일치**: 각 업로더마다 다른 방식
- **로깅 방식 불일치**: 일부는 logger, 일부는 step.emit

#### 개선 방안:
```python
# BaseUploader에 공통 메서드 추가
class BaseUploader(ABC):
    def _safe_click(self, control, timeout=3):
        """안전한 클릭 래퍼"""
        try:
            control.wait("exists enabled visible", timeout=timeout)
            control.click_input()
            return True
        except Exception as e:
            self.logger.warning(f"클릭 실패: {e}")
            return False
    
    def _safe_set_text(self, control, text, timeout=3):
        """안전한 텍스트 설정 래퍼"""
        try:
            control.wait("exists enabled visible", timeout=timeout)
            control.set_edit_text(text)
            return True
        except Exception as e:
            self.logger.warning(f"텍스트 설정 실패: {e}")
            return False
```

**필요한 작업:**
- [ ] BaseUploader에 공통 헬퍼 메서드 추가
- [ ] 모든 업로더의 에러 처리 패턴 통일
- [ ] 업로더별 테스트 케이스 작성
- [ ] 업로더 상태 모니터링 개선

---

### 4. UI/UX 개선

#### 문제점:
- **진행 상태 피드백 부족**: 긴 작업 시 진행률 표시 없음
- **취소 기능 부재**: 업로드 중 취소 불가
- **재시도 메커니즘 부족**: 실패 시 자동 재시도 없음

#### 개선 방안:
```python
# 진행률 표시 추가
class UploadWorker(QThread):
    progress = Signal(int)  # 0-100
    
    def run(self):
        total = len(self.files)
        for i, file in enumerate(self.files):
            # 업로드 진행
            self.progress.emit(int((i + 1) / total * 100))
```

**필요한 작업:**
- [ ] 업로드 진행률 표시 (ProgressBar)
- [ ] 작업 취소 기능 (QThread 중단)
- [ ] 자동 재시도 메커니즘 (설정 가능한 횟수)
- [ ] 배치 업로드 일시정지/재개 기능

---

### 5. 성능 최적화

#### 문제점:
- **불필요한 대기 시간**: `time.sleep()` 사용이 과도함
- **동기적 처리**: 여러 사이트 업로드 시 순차 처리
- **메모리 관리**: 대용량 파일 처리 시 메모리 누수 가능성

#### 개선 방안:
```python
# 비동기 업로드 지원
async def upload_to_multiple_sites(sites, files):
    tasks = [upload_to_site(site, files) for site in sites]
    results = await asyncio.gather(*tasks, return_exceptions=True)
    return results

# 스마트 대기 시간
def smart_wait(condition, timeout=10, check_interval=0.1):
    """조건이 만족될 때까지 대기 (폴링)"""
    start = time.time()
    while time.time() - start < timeout:
        if condition():
            return True
        time.sleep(check_interval)
    return False
```

**필요한 작업:**
- [ ] 불필요한 `time.sleep()` 제거 및 조건 기반 대기로 교체
- [ ] 병렬 업로드 지원 (여러 사이트 동시 업로드)
- [ ] 메모리 프로파일링 및 최적화
- [ ] 대용량 파일 스트리밍 업로드

---

### 6. 보안

#### 문제점:
- **계정 정보 평문 저장**: `accounts.yaml`에 비밀번호 평문 저장
- **로그에 민감 정보 노출**: 비밀번호가 로그에 출력될 가능성

#### 개선 방안:
```python
# 비밀번호 암호화
from cryptography.fernet import Fernet

class SecureAccountManager:
    def __init__(self):
        self.key = self._load_or_generate_key()
        self.cipher = Fernet(self.key)
    
    def save_password(self, site, password):
        encrypted = self.cipher.encrypt(password.encode())
        # 암호화된 비밀번호 저장
    
    def load_password(self, site):
        encrypted = self._load_encrypted(site)
        return self.cipher.decrypt(encrypted).decode()
```

**필요한 작업:**
- [ ] 비밀번호 암호화 저장 (Fernet 또는 OS 키체인)
- [ ] 로그에서 민감 정보 필터링
- [ ] 설정 파일 권한 검증 (다른 사용자 읽기 불가)
- [ ] 세션 토큰 안전한 저장

---

### 7. 테스트 가능성

#### 문제점:
- **단위 테스트 부재**: 테스트 코드 없음
- **모킹 어려움**: 하드코딩된 의존성
- **통합 테스트 부재**: 전체 플로우 테스트 없음

#### 개선 방안:
```python
# 의존성 주입
class LoginWorker:
    def __init__(self, driver_factory=None, account_loader=None):
        self.driver_factory = driver_factory or ChromeDriverFactory()
        self.account_loader = account_loader or load_accounts_yaml

# 단위 테스트 예시
def test_login_worker():
    mock_driver = MockWebDriver()
    mock_accounts = {"site": ["user", "pass"]}
    worker = LoginWorker(
        driver_factory=lambda: mock_driver,
        account_loader=lambda: mock_accounts
    )
    assert worker.login("site") == True
```

**필요한 작업:**
- [ ] 핵심 로직에 대한 단위 테스트 작성
- [ ] 의존성 주입 패턴 적용
- [ ] 통합 테스트 시나리오 작성
- [ ] CI/CD 파이프라인 구축

---

### 8. 문서화

#### 문제점:
- **API 문서 부재**: 함수/클래스 docstring 불완전
- **사용자 가이드 부재**: 초보자를 위한 설명 없음
- **개발자 가이드 부재**: 새로운 업로더 추가 방법 안내 없음

#### 개선 방안:
```python
# 상세한 docstring
class BaseUploader(ABC):
    """
    웹하드 업로더 기본 클래스
    
    모든 업로더 어댑터는 이 클래스를 상속받아 구현해야 합니다.
    
    Example:
        >>> config = {
        ...     "title": "제목",
        ...     "files": ["file1.mp4"],
        ... }
        >>> uploader = MyUploader(config)
        >>> result = uploader.run()
        >>> print(result.status)
    
    Attributes:
        config (Dict[str, Any]): 업로드 설정
        status (UploadStatus): 현재 업로드 상태
        result (Optional[UploadResult]): 업로드 결과
    """
```

**필요한 작업:**
- [ ] 모든 공개 API에 docstring 추가
- [ ] 사용자 매뉴얼 작성 (README.md)
- [ ] 개발자 가이드 작성 (DEVELOPMENT.md)
- [ ] 업로더 추가 가이드 작성

---

### 9. 코드 품질

#### 문제점:
- **중복 코드**: 여러 파일에 유사한 로직 반복
- **매직 넘버**: 하드코딩된 숫자 값들
- **긴 함수**: 일부 함수가 너무 길어 가독성 저하

#### 개선 방안:
```python
# 상수 정의
class UploadConstants:
    DEFAULT_TIMEOUT = 10
    FILE_DIALOG_TIMEOUT = 5
    PAGE_LOAD_TIMEOUT = 25
    MAX_RETRY_COUNT = 3
    RETRY_DELAY = 2

# 함수 분리
def _upload_to_site(self, site_key, files):
    """너무 긴 함수를 작은 함수로 분리"""
    if not self._prepare_upload(site_key):
        return False
    if not self._select_files(files):
        return False
    if not self._fill_metadata():
        return False
    return self._submit_upload()
```

**필요한 작업:**
- [ ] 공통 유틸리티 함수 추출
- [ ] 매직 넘버를 상수로 정의
- [ ] 긴 함수 분리 (단일 책임 원칙)
- [ ] 코드 포매터 적용 (black, isort)

---

### 10. 기능 완성도

#### 미완성 기능:
- [ ] **업로드 내역 파싱**: `upload_history_worker.py`의 파싱 로직 미구현
- [ ] **스냅샷 생성**: OpenCV를 사용한 비디오 스냅샷 생성 미구현
- [ ] **카테고리 매핑**: 사이트 간 카테고리 자동 매핑 불완전
- [ ] **업로드 스케줄링**: 예약 업로드 기능 없음

#### 개선 방안:
```python
# 업로드 내역 파싱 구현
def _parse_megafile_history(self, driver):
    """메가파일 업로드 내역 파싱"""
    items = driver.find_elements(By.CSS_SELECTOR, ".upload-item")
    history = []
    for item in items:
        title = item.find_element(By.CSS_SELECTOR, ".title").text
        status = item.find_element(By.CSS_SELECTOR, ".status").text
        history.append({"title": title, "status": status})
    return history

# 스냅샷 생성 구현
def generate_video_snapshots(video_path, count=4, cols=2, rows=2):
    """비디오에서 스냅샷 생성"""
    import cv2
    cap = cv2.VideoCapture(video_path)
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    # ... 구현
```

**필요한 작업:**
- [ ] 각 사이트별 업로드 내역 파싱 로직 구현
- [ ] 비디오 스냅샷 생성 기능 구현
- [ ] 카테고리 매핑 알고리즘 개선
- [ ] 스케줄러 기능 추가 (APScheduler)

---

## 🔧 즉시 수정 가능한 개선 사항

### 우선순위 높음 (High Priority)

1. **에러 처리 개선**
   - 모든 `except: pass` 제거
   - 구체적인 예외 타입 지정
   - 에러 로깅 추가

2. **로깅 통일**
   - `print()` → `logger`로 변경
   - 로그 레벨 적절히 설정
   - 로그 파일 저장

3. **설정 검증**
   - YAML 파일 검증 함수 추가
   - 기본값 제공
   - 에러 메시지 개선

### 우선순위 중간 (Medium Priority)

4. **UI 개선**
   - 진행률 표시
   - 취소 기능
   - 재시도 버튼

5. **성능 최적화**
   - 불필요한 sleep 제거
   - 조건 기반 대기로 변경

6. **보안 강화**
   - 비밀번호 암호화
   - 로그 필터링

### 우선순위 낮음 (Low Priority)

7. **테스트 코드**
   - 단위 테스트 작성
   - 통합 테스트 작성

8. **문서화**
   - API 문서
   - 사용자 가이드

9. **코드 리팩토링**
   - 중복 코드 제거
   - 함수 분리

---

## 📊 코드 메트릭

### 현재 상태:
- **총 파일 수**: ~50개
- **코드 라인 수**: ~10,000+ 라인
- **테스트 커버리지**: 0%
- **문서화율**: ~30%

### 목표:
- **테스트 커버리지**: 70% 이상
- **문서화율**: 90% 이상
- **코드 복잡도**: 낮음 (Cyclomatic Complexity < 10)

---

## 🎯 다음 단계 액션 아이템

1. [ ] 에러 처리 전면 개선 (1주)
2. [ ] 로깅 시스템 통일 (3일)
3. [ ] 설정 검증 추가 (2일)
4. [ ] UI 진행률 표시 추가 (3일)
5. [ ] 업로드 내역 파싱 구현 (1주)
6. [ ] 비밀번호 암호화 (2일)
7. [ ] 단위 테스트 작성 (2주)
8. [ ] 문서화 완성 (1주)

---

## 📝 참고 사항

- 모든 개선 사항은 기존 기능을 깨뜨리지 않는 범위에서 진행
- 큰 변경은 별도 브랜치에서 진행 후 테스트
- 사용자 피드백을 반영하여 우선순위 조정

---

## 🔍 추가 발견된 구체적 문제점

### 1. 업로드 내역 파싱 미구현

**파일**: `app/tabs/upload_history_worker.py`

**문제**:
- `_parse_megafile_history()`, `_parse_smartfile_history()` 등이 placeholder만 있음
- 실제 HTML 파싱 로직이 없어 업로드 상태를 확인할 수 없음

**해결 방안**:
```python
def _parse_megafile_history(self, driver):
    """메가파일 업로드 내역 파싱"""
    try:
        # "올린자료" 페이지의 테이블 또는 리스트 파싱
        items = driver.find_elements(By.CSS_SELECTOR, ".upload-item, tr.upload-row")
        history = []
        for item in items:
            try:
                title_elem = item.find_element(By.CSS_SELECTOR, ".title, td.title")
                status_elem = item.find_element(By.CSS_SELECTOR, ".status, td.status")
                title = title_elem.text.strip()
                status = status_elem.text.strip()
                history.append({
                    "title": title,
                    "status": status,
                    "site": "메가파일"
                })
            except:
                continue
        return history
    except Exception as e:
        logger.error(f"메가파일 내역 파싱 실패: {e}")
        return []
```

### 2. 스냅샷 생성 기능 미완성

**파일**: `app/tabs/upload_test_tab.py` (line 40-110)

**문제**:
- `create_video_snapshot_grid()` 함수는 있지만 실제 업로드에 연결되지 않음
- 스냅샷이 생성되어도 업로드 폼에 자동 첨부되지 않음

**해결 방안**:
```python
# 업로드 워커에서 스냅샷 생성 및 첨부
def _generate_and_attach_snapshot(self, video_path, cols, rows):
    """비디오에서 스냅샷 생성 후 업로드 폼에 첨부"""
    snapshot_path = create_video_snapshot_grid(video_path, cols, rows)
    if snapshot_path and Path(snapshot_path).exists():
        # 메가파일의 경우 이미지 첨부 필드에 추가
        # 다른 사이트도 각각의 이미지 첨부 방식에 맞춰 처리
        return snapshot_path
    return None
```

### 3. 중복된 로거 인스턴스

**문제**:
- 여러 파일에 `get_logger()` 함수가 중복 정의됨
- 로거 설정이 일관되지 않음

**해결 방안**:
- `app/common/logger.py`를 단일 진입점으로 통일
- 다른 파일의 로거 정의 제거

### 4. 하드코딩된 경로 및 설정

**문제**:
- 여러 파일에 하드코딩된 경로 (`"logs/"`, `"debug_dumps/"` 등)
- 설정 파일 경로가 여러 곳에 분산

**해결 방안**:
```python
# core/paths.py에 통합
class Paths:
    BASE = Path(__file__).resolve().parents[1]
    LOGS = BASE / "logs"
    DEBUG = BASE / "debug_dumps"
    CONFIG = BASE / "sites"
    
    @classmethod
    def ensure_dirs(cls):
        cls.LOGS.mkdir(exist_ok=True)
        cls.DEBUG.mkdir(exist_ok=True)
```

### 5. 예외 처리 패턴 불일치

**발견된 패턴**:
- `except: pass` (337개 발견)
- `except Exception as e:` (적절한 처리)
- `except SpecificException:` (좋은 패턴)

**개선 필요**:
- 모든 `except: pass`를 구체적인 예외 처리로 변경
- 예외 발생 시 최소한 로그는 남기기

### 6. 메모리 누수 가능성

**문제**:
- Selenium WebDriver가 제대로 종료되지 않는 경우
- 대용량 파일 처리 시 메모리 해제 미흡

**해결 방안**:
```python
# Context Manager 패턴 사용
class WebDriverContext:
    def __init__(self, headless=False):
        self.driver = None
        self.headless = headless
    
    def __enter__(self):
        self.driver = self._create_driver()
        return self.driver
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        if self.driver:
            try:
                self.driver.quit()
            except:
                pass
        return False

# 사용 예시
with WebDriverContext(headless=True) as driver:
    # 작업 수행
    pass
```

### 7. 설정 파일 검증 부재

**문제**:
- YAML 파일이 손상되면 프로그램이 크래시
- 필수 필드 누락 시 명확한 에러 메시지 없음

**해결 방안**:
```python
# core/config_validator.py
from cerberus import Validator

SITES_SCHEMA = {
    'key': {'type': 'string', 'required': True},
    'name': {'type': 'string', 'required': True},
    'url': {'type': 'string', 'required': True},
    'username_selector': {'type': 'string'},
    'password_selector': {'type': 'string'},
    'submit_selector': {'type': 'string'},
}

def validate_sites_yaml(data):
    v = Validator(SITES_SCHEMA)
    for i, site in enumerate(data):
        if not v.validate(site):
            raise ValueError(f"사이트 {i+1}번째 항목 검증 실패: {v.errors}")
    return True
```

### 8. UI 스레드 안전성

**문제**:
- QThread에서 UI 업데이트 시 직접 접근
- `blockSignals()` 사용이 일관되지 않음

**해결 방안**:
- 모든 UI 업데이트는 Signal/Slot 사용
- `QMetaObject.invokeMethod()` 또는 `QTimer.singleShot()` 활용

### 9. 파일 경로 처리

**문제**:
- Windows 경로와 Unix 경로 혼용
- 상대 경로와 절대 경로 처리 불일치

**해결 방안**:
```python
from pathlib import Path

def normalize_path(path_str):
    """경로 정규화"""
    path = Path(path_str)
    if not path.is_absolute():
        path = Path.cwd() / path
    return path.resolve()
```

### 10. 의존성 관리

**문제**:
- `requirements.txt`에 버전 범위가 넓음
- 선택적 의존성 (cv2, PIL) 처리 불완전

**해결 방안**:
```python
# requirements.txt를 분리
# requirements-core.txt (필수)
# requirements-optional.txt (선택)
# requirements-dev.txt (개발용)

# 런타임에 선택적 의존성 확인
try:
    import cv2
    HAS_CV2 = True
except ImportError:
    HAS_CV2 = False
    logger.warning("OpenCV가 설치되지 않았습니다. 스냅샷 기능이 비활성화됩니다.")
```

---

## 🚨 긴급 수정 필요 사항

### 1. 보안 취약점
- **비밀번호 평문 저장**: 즉시 암호화 필요
- **로그에 민감 정보 노출**: 필터링 필요

### 2. 크래시 위험
- **설정 파일 검증 부재**: YAML 손상 시 크래시
- **예외 처리 부족**: 예상치 못한 상황에서 크래시

### 3. 사용자 경험
- **진행률 표시 없음**: 긴 작업 시 사용자 혼란
- **취소 불가**: 잘못된 작업 시작 시 중단 불가

---

## 📈 성능 개선 제안

### 1. 병렬 처리
- 여러 사이트 동시 업로드
- 로그인 점검 병렬화

### 2. 캐싱
- 로그인 세션 캐싱
- 사이트 설정 캐싱

### 3. 지연 로딩
- 탭 전환 시에만 컴포넌트 로드
- 대용량 데이터 지연 로드

---

## 🎓 학습 및 개선 제안

### 1. 디자인 패턴 적용
- **Factory Pattern**: 업로더 생성
- **Strategy Pattern**: 로그인 전략
- **Observer Pattern**: 상태 변경 알림

### 2. 아키텍처 개선
- **MVC/MVP 패턴**: UI와 로직 분리
- **Repository Pattern**: 데이터 접근 추상화

### 3. 코드 품질 도구
- **Black**: 코드 포매팅
- **Pylint/Flake8**: 린팅
- **MyPy**: 타입 체킹
- **Pytest**: 테스트 프레임워크

