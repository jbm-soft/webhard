import traceback, time, os, json, sys
from pathlib import Path

# 프로젝트 루트 경로 찾기 (공통 헬퍼 사용)
try:
    from app.utils.path_helper import BASE_DIR
except ImportError:
    # fallback: 직접 찾기
    if getattr(sys, 'frozen', False):
        BASE_DIR = Path(sys.executable).parent
    else:
        # sites 폴더를 찾을 때까지 상위로 이동
        current = Path(__file__).resolve()
        for _ in range(10):
            if (current / "sites").exists():
                BASE_DIR = current
                break
            parent = current.parent
            if parent == current:
                BASE_DIR = current.parents[1]  # 기본값
                break
            current = parent
        else:
            BASE_DIR = Path(__file__).resolve().parents[1]
from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QTextEdit, QComboBox, QCheckBox, QProgressBar
from PySide6.QtCore import Signal, Qt, QThread
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import NoSuchElementException, WebDriverException, TimeoutException, UnexpectedAlertPresentException, ElementNotInteractableException
from webdriver_manager.chrome import ChromeDriverManager

from core.site_config import load_sites_yaml, load_accounts_yaml

# ===== 성능 상수 (최적화) =====
PAGE_LOAD_TIMEOUT = 15  # 페이지 로드 타임아웃 (20 -> 15로 단축)
SCRIPT_TIMEOUT = 10  # JavaScript 실행 타임아웃 (12 -> 10으로 단축)
INITIAL_PAGE_WAIT = 0.3  # 초기 페이지 로드 대기 (1.2 -> 0.3으로 단축)
MODAL_WAIT = 0.3  # 모달/팝업 대기 (1.5 -> 0.3으로 단축)
ELEMENT_WAIT = 1.5  # 요소 검색 대기 (2 -> 1.5로 단축)
IFRAME_ATTEMPT = 2  # iframe 전환 시도 횟수
LOGIN_PROCESS_WAIT = 0.5  # 로그인 처리 대기 (0.8 -> 0.5로 단축)
SUCCESS_WINDOW_WAIT = 3  # 성공 시 창 유지 시간

# ===== 사이트별 특수 설정 =====
member_only_urls = {
    "파일캐스트": "https://filecast.co.kr/www/contents/#!/11/1101/1/",
    "파일스타": "https://filestar.co.kr/me_seller_contents/clist",
    "싸다파일": "https://ssadafile.com/charge/"
}

popup_selectors = {
    "파일캐스트": [
        "#fcLoginModalSns",
        ".fc-web-login-form-modal.in",
        ".modal.fc-web-login-form-modal",
        ".modal.show",
        ".modal.in",
        "#fcLoginModal",
        ".modal"
    ],
    "파일스타": [
        "#disk-pc-login-modal",
        ".modal.show",
        ".modal"
    ],
    "싸다파일": [
        "#LoginLayer",
        ".popup",
        ".layer_popup"
    ]
}

def _switch_to_iframe(driver, try_all=False):
    """iframe이 있으면 전환 시도 (강화 버전)"""
    try:
        driver.switch_to.default_content()
        frames = driver.find_elements(By.TAG_NAME, "frame")
        iframes = driver.find_elements(By.TAG_NAME, "iframe")
        all_frames = frames + iframes
        
        if not all_frames:
            return False
        
        # 1. 이름으로 찾기 (우선순위: main > Main > MAIN > 기타)
        frame_names = ['main', 'Main', 'MAIN', 'content', 'Content', 'CONTENT', 'body', 'Body']
        for name in frame_names:
            try:
                driver.switch_to.default_content()
                driver.switch_to.frame(name)
                time.sleep(0.3)
                # frame 내부에 요소가 있는지 확인
                test_elements = driver.find_elements(By.TAG_NAME, "input")
                if test_elements:
                    return True
            except:
                driver.switch_to.default_content()
                continue
        
        # 2. ID로 찾기
        for frame in all_frames:
            try:
                frame_id = frame.get_attribute('id')
                if frame_id and ('main' in frame_id.lower() or 'content' in frame_id.lower()):
                    driver.switch_to.default_content()
                    driver.switch_to.frame(frame_id)
                    time.sleep(0.3)
                    test_elements = driver.find_elements(By.TAG_NAME, "input")
                    if test_elements:
                        return True
            except:
                driver.switch_to.default_content()
                continue
        
        # 3. 모든 frame 시도 (try_all=True일 때만)
        if try_all:
            for i, frame in enumerate(all_frames):
                try:
                    driver.switch_to.default_content()
                    driver.switch_to.frame(i)
                    time.sleep(0.3)
                    test_elements = driver.find_elements(By.TAG_NAME, "input")
                    if test_elements:
                        return True
                except:
                    driver.switch_to.default_content()
                    continue
        else:
            # 첫 번째 frame만 시도
            try:
                driver.switch_to.default_content()
                driver.switch_to.frame(0)
                time.sleep(0.3)
                return True
            except:
                driver.switch_to.default_content()
        
        return False
    except:
        driver.switch_to.default_content()
        return False

def _scroll_to_element(driver, element):
    """요소가 보이도록 스크롤"""
    try:
        driver.execute_script("arguments[0].scrollIntoView({behavior: 'smooth', block: 'center'});", element)
        time.sleep(0.3)
    except:
        pass

def _make_element_visible(driver, element):
    """요소를 보이게 만들기 (display, visibility 등)"""
    try:
        driver.execute_script("""
            var el = arguments[0];
            el.style.display = '';
            el.style.visibility = 'visible';
            el.style.opacity = '1';
            // 부모 요소도 보이게
            var parent = el.parentElement;
            while (parent && parent !== document.body) {
                parent.style.display = '';
                parent.style.visibility = 'visible';
                parent.style.opacity = '1';
                parent = parent.parentElement;
            }
        """, element)
        time.sleep(0.2)
    except:
        pass

def _first(driver, selectors, wait_time=5, try_all_contexts=False):
    """셀렉터로 요소 찾기 (강화 버전 - 여러 컨텍스트에서 시도)"""
    if not selectors: return None
    
    wait = WebDriverWait(driver, wait_time)
    
    # 현재 컨텍스트에서 먼저 시도
    for sel in selectors:
        try:
            el = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, sel)))
            if el:
                _make_element_visible(driver, el)
                _scroll_to_element(driver, el)
                return el
        except Exception:
            continue
    
    # 여러 컨텍스트에서 시도 (try_all_contexts=True일 때)
    if try_all_contexts:
        # iframe에서 시도
        try:
            if _switch_to_iframe(driver, try_all=True):
                for sel in selectors:
                    try:
                        el = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, sel)))
                        if el:
                            _make_element_visible(driver, el)
                            _scroll_to_element(driver, el)
                            return el
                    except Exception:
                        continue
        except:
            pass
        
        # default_content로 복귀
        try:
            driver.switch_to.default_content()
        except:
            pass
    
    return None

def _js_set_value(driver, element, value):
    """JavaScript로 입력 필드에 값 설정"""
    try:
        driver.execute_script("""
            var el = arguments[0];
            var val = arguments[1];
            el.value = val;
            el.dispatchEvent(new Event('input', {bubbles: true}));
            el.dispatchEvent(new Event('change', {bubbles: true}));
        """, element, value)
        return True
    except:
        return False

def _js_click(driver, element):
    """JavaScript로 요소 클릭"""
    try:
        driver.execute_script("arguments[0].click();", element)
        return True
    except:
        return False

def _find_by_placeholder(driver, placeholders):
    """플레이스홀더로 입력 필드 찾기"""
    for ph in placeholders:
        try:
            # XPath로 placeholder 속성 검색
            el = driver.find_element(By.XPATH, f"//input[@placeholder='{ph}'] | //input[contains(@placeholder, '{ph}')]")
            if el: return el
        except:
            pass
    return None

def _click_login_button_to_open_popup(driver, site_config=None, site_key=''):
    """로그인 버튼을 클릭해서 팝업/모달 열기"""
    
    # 사이트별 특수 처리
    if site_key == "파일캐스트":
        # 파일캐스트 모달 확인 (#fcLoginModalSns 우선)
        try:
            WebDriverWait(driver, 3).until(
                EC.any_of(
                    EC.presence_of_element_located((By.ID, "fcLoginModalSns")),
                    EC.presence_of_element_located((By.CSS_SELECTOR, ".fc-web-login-form-modal.in")),
                    EC.presence_of_element_located((By.CSS_SELECTOR, ".modal.show, .modal.in, #fcLoginModal"))
                )
            )
            return True
        except:
            pass
        
        # 모달이 없으면 버튼 클릭 시도
        try:
            # 방법 1: CSS Selector (우선)
            btn = driver.find_element(By.CSS_SELECTOR, "div#fcMemberLoginNonOk a.btn_login")
            _js_click(driver, btn)
            time.sleep(MODAL_WAIT)
            # 모달 확인
            try:
                WebDriverWait(driver, 3).until(
                    EC.any_of(
                        EC.presence_of_element_located((By.ID, "fcLoginModalSns")),
                        EC.presence_of_element_located((By.CSS_SELECTOR, ".fc-web-login-form-modal.in")),
                        EC.presence_of_element_located((By.CSS_SELECTOR, ".modal.show, .modal.in, #fcLoginModal"))
                    )
                )
                return True
            except:
                pass
            return True
        except:
            pass
        
        # 방법 2: XPath (제미나이 제안)
        try:
            btn = driver.find_element(By.XPATH, "//div[@id='fcMemberLoginNonOk']//a[contains(text(), '파일 캐스트 로그인')]")
            _js_click(driver, btn)
            time.sleep(MODAL_WAIT)
            return True
        except:
            pass
        
        # 방법 3: GO_MENU JavaScript 함수 직접 호출 (폴백)
        try:
            result = driver.execute_script("""
                if (typeof GO_MENU === 'function') {
                    GO_MENU('login', 'search');
                    return true;
                }
                return false;
            """)
            if result:
                time.sleep(MODAL_WAIT)
                return True
        except:
            pass
    
    if site_key == "파일스타":
        # 제미나이 제안: span.btn-disk-login 또는 XPath 사용
        try:
            # 방법 1: CSS Selector (우선)
            login_btn = driver.find_element(By.CSS_SELECTOR, "span.btn-disk-login")
            _js_click(driver, login_btn)
            time.sleep(MODAL_WAIT)
            # 모달 확인
            try:
                WebDriverWait(driver, 3).until(
                    EC.visibility_of_element_located((By.ID, "disk-pc-login-modal"))
                )
                return True
            except:
                pass
            return True
        except:
            pass
        
        # 방법 2: XPath (제미나이 제안)
        try:
            login_btn = driver.find_element(By.XPATH, "//span[contains(@class, 'btn-disk-login') and text()='로그인']")
            _js_click(driver, login_btn)
            time.sleep(MODAL_WAIT)
            return True
        except:
            pass
    
    if site_key == "싸다파일":
        # 제미나이 제안: #btnlogin ID 사용 (가장 확실한 방법)
        try:
            login_btn = driver.find_element(By.ID, "btnlogin")
            _js_click(driver, login_btn)
            time.sleep(MODAL_WAIT)
            # 로그인 레이어 확인
            try:
                WebDriverWait(driver, 3).until(
                    EC.presence_of_element_located((By.ID, "LoginLayer"))
                )
                return True
            except:
                pass
            return True
        except:
            pass
        
        # 폴백: CSS Selector
        try:
            login_btn = driver.find_element(By.CSS_SELECTOR, "a#btnlogin")
            _js_click(driver, login_btn)
            time.sleep(MODAL_WAIT)
            return True
        except:
            pass
    
    # 일반 처리
    login_button_selectors = []
    if site_config and site_config.get('selectors', {}).get('login_button'):
        login_button_selectors = site_config['selectors']['login_button']
    
    login_button_selectors.extend([
        "a#btnlogin", ".btn-disk-login", "button.login", ".btn-login", 
        "a[onclick*='login']", "button[onclick*='login']"
    ])
    
    for sel in login_button_selectors:
        try:
            btn = driver.find_element(By.CSS_SELECTOR, sel)
            if btn and btn.is_displayed():
                _js_click(driver, btn)
                time.sleep(1.5)
                return True
        except:
            continue
    
    # XPath 텍스트 검색
    xpath_patterns = [
        "//a[contains(text(), '로그인')]",
        "//button[contains(text(), '로그인')]",
        "//span[contains(text(), '로그인') and contains(@class, 'btn')]"
    ]
    
    for xpath in xpath_patterns:
        try:
            btn = driver.find_element(By.XPATH, xpath)
            if btn and btn.is_displayed():
                _js_click(driver, btn)
                time.sleep(1.5)
                return True
        except:
            continue
    
    return False

def _heuristic_login(driver):
    """휴리스틱 방식으로 로그인 필드 찾기 (강화 버전)"""
    wait = WebDriverWait(driver, 3)
    pw = None
    user = None
    submit = None
    
    # 1. 플레이스홀더로 비밀번호 필드 찾기 (더 많은 패턴)
    pw_placeholders = [
        "비밀번호를 입력하세요", "비밀번호 입력하세요", "비밀번호", "비밀번호 입력", "비밀번호를 입력",
        "패스워드", "password", "Password", "PASSWORD", "pw", "PW"
    ]
    pw = _find_by_placeholder(driver, pw_placeholders)
    
    # 2. 일반 비밀번호 필드 찾기 (더 많은 셀렉터 - 이미지 기반 추가)
    if not pw:
        pw_selectors = [
            # 이미지 기반 셀렉터 (우선순위 높음)
            "input#login_user_pass",  # 파일스타
            "input#userPw",  # 싸다파일
            "input[name='tmpuser-Pass']",  # 싸다파일
            # 일반 셀렉터
            "input[type='password']",
            "input[name*='pass']",
            "input[name*='pw']",
            "input[id*='pass']",
            "input[id*='pw']",
            "input[id*='Pass']",  # 대소문자 구분
            "input[class*='pass']",
            "input[class*='pw']"
        ]
        for sel in pw_selectors:
            try:
                pw = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, sel)))
                if pw:
                    _make_element_visible(driver, pw)
                    _scroll_to_element(driver, pw)
                    break
            except:
                continue
    
    # 3. 플레이스홀더로 사용자명 필드 찾기 (더 많은 패턴)
    user_placeholders = [
        "아이디 입력하세요", "아이디 입력 하세요", "아이디", "아이디 입력", "아이디를 입력하세요", "아이디를 입력",
        "ID", "id", "이메일", "이메일주소", "이메일을 입력하세요", "이메일을 입력",
        "email", "Email", "사용자명", "username", "Username"
    ]
    user = _find_by_placeholder(driver, user_placeholders)
    
    # 4. 같은 form 내의 text/email input 찾기
    if pw and not user:
        try:
            form = pw.find_element(By.XPATH, "./ancestor::form")
            user_selectors = [
                # 사이트별 우선순위 셀렉터 (이미지 기반)
                "input#user_id",  # 쉐어박스 (우선)
                "input[name='user_id']",  # 쉐어박스
                "input#login_user_email",  # 파일스타
                "input[name='mb_id']",  # 파일조 (우선)
                # 일반 셀렉터 (회원가입 필드 제외)
                "input[type='text']:not([id*='join']):not([name*='join'])",
                "input[type='email']:not([id*='join']):not([name*='join'])",
                "input[name*='id']:not([name*='join'])",
                "input[name*='user']:not([name*='join'])",
                "input[name*='login']:not([name*='join'])",
                "input[name*='email']:not([name*='join'])",
                "input[id*='id']:not([id*='join'])",
                "input[id*='user']:not([id*='join'])"
            ]
            for sel in user_selectors:
                try:
                    user = form.find_element(By.CSS_SELECTOR, sel)
                    if user:
                        # 회원가입 필드 제외 확인
                        user_id = user.get_attribute('id') or ''
                        user_name = user.get_attribute('name') or ''
                        if 'join' in user_id.lower() or 'join' in user_name.lower():
                            continue
                        _make_element_visible(driver, user)
                        _scroll_to_element(driver, user)
                        break
                except:
                    continue
        except:
            pass
    
    # 5. 일반 text/email input 찾기 (비밀번호 필드 근처, 회원가입 필드 제외)
    if not user:
        user_selectors = [
            # 사이트별 우선순위 셀렉터 (이미지 기반)
            "input#user_id",  # 쉐어박스 (우선)
            "input[name='user_id']",  # 쉐어박스
            "input#login_user_email",  # 파일스타
            "input[name='mb_id']",  # 파일조 (우선)
            # 일반 셀렉터 (회원가입 필드 제외)
            "input[type='text']:not([id*='join']):not([name*='join']):not([id*='search']):not([name*='search'])",
            "input[type='email']:not([id*='join']):not([name*='join'])",
            "input[name*='id']:not([name*='join']):not([name*='search'])",
            "input[name*='user']:not([name*='join'])",
            "input[name*='login']:not([name*='join'])",
            "input[id*='id']:not([id*='join']):not([id*='search'])",
            "input[id*='user']:not([id*='join'])"
        ]
        for sel in user_selectors:
            try:
                user = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, sel)))
                if user:
                    # 회원가입 필드 및 검색창 제외 확인
                    user_id = user.get_attribute('id') or ''
                    user_name = user.get_attribute('name') or ''
                    user_class = user.get_attribute('class') or ''
                    if any(keyword in (user_id + user_name + user_class).lower() for keyword in ['join', 'search', '검색']):
                        continue
                    _make_element_visible(driver, user)
                    _scroll_to_element(driver, user)
                    break
            except:
                continue
    
    # 6. 제출 버튼 찾기 (더 많은 패턴)
    submit_selectors = [
        "button[type='submit']",
        "input[type='submit']",
        "input[type='image']",
        "button.login",
        "input.login",
        ".btn-login",
        "[name='login']",
        "button[onclick*='login']",
        "a[onclick*='login']",
        "button:contains('로그인')",
        "a:contains('로그인')",
        "input.loginbt",
        ".loginbt"
    ]
    
    for q in submit_selectors:
        try:
            if 'contains' in q:
                submit = driver.find_element(By.XPATH, "//button[contains(text(), '로그인')] | //a[contains(text(), '로그인')]")
            else:
                submit = driver.find_element(By.CSS_SELECTOR, q)
            if submit:
                _make_element_visible(driver, submit)
                _scroll_to_element(driver, submit)
                break
        except:
            pass
    
    return user, pw, submit

def _check_login_success(driver, site_key):
    """로그인 성공 여부 확인"""
    success_indicators = [
        "로그아웃", "logout", "Logout", "마이페이지", "내정보", 
        "포인트", "point", "Point", "충전", "받은자료"
    ]
    
    try:
        html = driver.page_source.lower()
        for indicator in success_indicators:
            if indicator.lower() in html:
                return True, f"'{indicator}' 텍스트 감지"
    except:
        pass
    
    # 로그인 폼이 사라졌는지 확인
    try:
        login_forms = driver.find_elements(By.CSS_SELECTOR, "form[name*='login'], form[id*='login'], input[type='password']")
        if len(login_forms) == 0:
            return True, "로그인 폼 사라짐"
    except:
        pass
    
    return False, "성공 지표 없음"

class LoginWorker(QThread):
    step = Signal(str)
    progress = Signal(int, int)  # current, total
    done = Signal()
    def __init__(self, sites, headless=False, parent=None):
        super().__init__(parent)
        self._sites = sites
        self._headless = headless
        self._stop = False
        self._success_methods_file = BASE_DIR / "logs" / "login_success_methods.json"
        
    def stop(self):
        self._stop = True
    
    def _load_success_method(self, site_key):
        """저장된 성공 방식 로드"""
        try:
            if self._success_methods_file.exists():
                import json
                with open(self._success_methods_file, "r", encoding="utf-8") as f:
                    methods = json.load(f)
                    return methods.get(site_key)
        except Exception:
            pass
        return None
    
    def _save_success_method(self, site_key, method_data):
        """성공 방식 저장"""
        try:
            self._success_methods_file.parent.mkdir(exist_ok=True)
            
            methods = {}
            if self._success_methods_file.exists():
                with open(self._success_methods_file, "r", encoding="utf-8") as f:
                    methods = json.load(f)
            
            method_data['timestamp'] = time.strftime('%Y-%m-%d %H:%M:%S')
            methods[site_key] = method_data
            
            with open(self._success_methods_file, "w", encoding="utf-8") as f:
                json.dump(methods, f, ensure_ascii=False, indent=2)
        except Exception as e:
            self.step.emit(f"[{site_key}] 성공 방식 저장 실패: {str(e)}")
    
    def _save_login_log(self, site_key, url, success, success_msg, alert_text, input_method_user, input_method_pw, page_source=""):
        """로그인 결과 로그 저장"""
        try:
            log_dir = BASE_DIR / "logs"
            log_dir.mkdir(exist_ok=True)
            
            # JSONL 로그
            log_file = log_dir / f"login_check_{time.strftime('%Y%m%d')}.jsonl"
            log_data = {
                "site": site_key,
                "url": url,
                "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
                "success": success,
                "success_message": success_msg,
                "alert": alert_text,
                "headless": self._headless,
                "input_method_user": input_method_user,
                "input_method_pw": input_method_pw
            }
            
            with open(log_file, "a", encoding="utf-8") as f:
                f.write(json.dumps(log_data, ensure_ascii=False) + "\n")
            
            # 성공 시 상세 로그
            if success and page_source:
                success_file = log_dir / f"login_success_{site_key}_{time.strftime('%Y%m%d_%H%M%S')}.txt"
                with open(success_file, "w", encoding="utf-8") as f:
                    f.write(f"사이트: {site_key}\n")
                    f.write(f"URL: {url}\n")
                    f.write(f"시간: {log_data['timestamp']}\n")
                    f.write(f"성공 메시지: {success_msg}\n")
                    f.write(f"알럿: {alert_text or '없음'}\n")
                    f.write(f"\n=== 페이지 소스 일부 ===\n")
                    f.write(page_source[:5000])
        except Exception as e:
            self.step.emit(f"[{site_key}] 로그 저장 실패: {str(e)}")
    
    def run(self):
        total = len(self._sites)
        for idx, s in enumerate(self._sites, start=1):
            if self._stop: break
            site_key = s.get('key','')
            url = s.get('url','')
            
            # 회원 전용 링크가 있으면 그것을 사용, 없으면 기본 URL 사용
            target_url = member_only_urls.get(site_key, url)
            
            self.step.emit(f"[{site_key}] 시작: {target_url}")
            if site_key in member_only_urls:
                self.step.emit(f"[{site_key}] 회원 전용 링크 사용 (로그인 팝업 자동 열림)")
            
            driver = None
            try:
                opt = Options()
                if self._headless:
                    opt.add_argument("--headless=new")
                opt.add_argument("--disable-gpu")
                opt.add_argument("--no-sandbox")
                opt.add_argument("--disable-dev-shm-usage")
                opt.add_argument("--disable-extensions")
                opt.add_argument("--disable-blink-features=AutomationControlled")
                opt.page_load_strategy = "eager"
                service = Service(ChromeDriverManager().install())
                driver = webdriver.Chrome(service=service, options=opt)
                driver.set_page_load_timeout(PAGE_LOAD_TIMEOUT)
                driver.set_script_timeout(SCRIPT_TIMEOUT)
                driver.get(target_url)
                time.sleep(INITIAL_PAGE_WAIT)
                
                # 회원 전용 링크로 이동한 경우 추가 대기
                if site_key in member_only_urls:
                    time.sleep(MODAL_WAIT)  # 팝업 자동 열리기 대기

                # Handle alert if exists (여러 번 시도)
                for alert_attempt in range(3):
                    try:
                        alert = driver.switch_to.alert
                        alert_text = alert.text
                        alert.accept()
                        self.step.emit(f"[{site_key}] 알럿 감지 → 확인 처리: {alert_text[:50]}")
                        time.sleep(0.5)
                    except Exception:
                        break

                # New window handling
                try:
                    if len(driver.window_handles)>1:
                        driver.switch_to.window(driver.window_handles[-1])
                        self.step.emit(f"[{site_key}] 새 창 전환 처리")
                        time.sleep(0.5)
                except Exception:
                    pass

                # iframe 처리
                iframe_switched = False
                for attempt in range(IFRAME_ATTEMPT):
                    if _switch_to_iframe(driver, try_all=(attempt > 0)):
                        iframe_switched = True
                        self.step.emit(f"[{site_key}] iframe 전환 성공")
                        break
                
                if not iframe_switched:
                    driver.switch_to.default_content()
                
                time.sleep(0.3)

                accs = load_accounts_yaml()
                uid, pw = accs.get(site_key, ["",""])
                if not uid or not pw:
                    raise RuntimeError(f"계정 정보가 없습니다. (ID: {uid}, PW: {'있음' if pw else '없음'})")
                
                # 파일스타: 이메일에서 @ 이전 부분만 사용
                if site_key == "파일스타" and "@" in uid:
                    uid = uid.split("@")[0]
                    self.step.emit(f"[{site_key}] 이메일에서 아이디 부분만 사용: {uid}")

                # 입력 방법 추적 변수 초기화
                input_method_user = "일반"
                input_method_pw = "일반"

                sels = s.get('selectors',{})
                
                # 저장된 성공 방식 로드
                success_method = self._load_success_method(site_key)
                if success_method:
                    self.step.emit(f"[{site_key}] 저장된 성공 방식 사용: {success_method.get('method', 'unknown')}")
                
                # 팝업 로그인이 필요한 사이트: 회원 전용 링크로 이미 이동했으므로 팝업 확인만
                if site_key in ["파일캐스트", "파일스타", "싸다파일"]:
                    self.step.emit(f"[{site_key}] 로그인 팝업 자동 열림 확인 중...")
                    
                    # 팝업/모달이 열렸는지 확인 (여러 패턴 시도)
                    popup_found = False
                    selectors = popup_selectors.get(site_key, [])
                    for sel in selectors:
                        try:
                            WebDriverWait(driver, 5).until(
                                EC.presence_of_element_located((By.CSS_SELECTOR, sel))
                            )
                            self.step.emit(f"[{site_key}] ✅ 로그인 팝업 확인: {sel}")
                            popup_found = True
                            break
                        except:
                            continue
                    
                    if not popup_found:
                        self.step.emit(f"[{site_key}] ⚠️ 팝업 자동 열림 확인 실패, 수동 클릭 시도")
                        _click_login_button_to_open_popup(driver, s, site_key)
                        time.sleep(MODAL_WAIT)
                
                if site_key == "메가파일":
                    # 메가파일은 로그인 폼을 직접 열어야 할 수 있음
                    try:
                        # iframe 전환 (메가파일은 main frame 사용)
                        driver.switch_to.default_content()
                        try:
                            driver.switch_to.frame('main')
                            self.step.emit(f"[{site_key}] main frame 전환 성공")
                        except:
                            try:
                                driver.switch_to.frame(0)
                                self.step.emit(f"[{site_key}] 첫 번째 frame 전환 성공")
                            except:
                                self.step.emit(f"[{site_key}] frame 전환 실패")
                        
                        # 로그인 폼 표시 및 초기화
                        driver.execute_script("""
                            // 로그인 폼 표시
                            var f = document.getElementById('login_form') || document.querySelector('form[name="login_form"]') || document.querySelector('form#login_form');
                            if (f) {
                                if (getComputedStyle(f).display === 'none') {
                                    f.style.display = '';
                                }
                                var topLogin = document.getElementById('top_login');
                                if (topLogin && getComputedStyle(topLogin).display === 'none') {
                                    topLogin.style.display = '';
                                }
                            }
                            
                            // 팝업 숨기기
                            var pop = document.getElementById('layerLoginpop');
                            if (pop) pop.style.display = 'none';
                            
                            // 사이트 선택 드롭다운 설정
                            var siteSelect = document.getElementById('loginsite') || document.querySelector('select[name="site"]');
                            if (siteSelect) {
                                siteSelect.value = 'megafile.co.kr';
                                var ev = new Event('change', {bubbles: true});
                                siteSelect.dispatchEvent(ev);
                            }
                        """)
                        time.sleep(0.5)  # 폼 초기화 대기 (최적화)
                    except Exception as e:
                        self.step.emit(f"[{site_key}] 메가파일 초기화 오류: {str(e)}")
                
                # 로그인 필드 찾기 (최적화된 순서)
                uel = pel = bel = None
                
                # 1. 저장된 성공 방식 우선
                if success_method and success_method.get('selectors'):
                    saved_sels = success_method['selectors']
                    uel = _first(driver, saved_sels.get('username'), try_all_contexts=True)
                    pel = _first(driver, saved_sels.get('password'), try_all_contexts=True)
                    bel = _first(driver, saved_sels.get('submit'), try_all_contexts=True)
                
                # 2. 기본 셀렉터 시도
                if not (uel and pel):
                    uel = uel or _first(driver, sels.get('username'), try_all_contexts=True)
                    pel = pel or _first(driver, sels.get('password'), try_all_contexts=True)
                    bel = bel or _first(driver, sels.get('submit'), try_all_contexts=True)

                # 3. 휴리스틱 폴백
                if not (uel and pel):
                    hu, hp, hs = _heuristic_login(driver)
                    uel = uel or hu
                    pel = pel or hp
                    bel = bel or hs

                # 4. 팝업 열기 시도 (아직 필드를 못 찾았고, 팝업 사이트가 아닌 경우)
                if not (uel and pel) and site_key not in ["파일캐스트", "파일스타", "싸다파일"]:
                    if _click_login_button_to_open_popup(driver, s, site_key):
                        time.sleep(MODAL_WAIT)
                        driver.switch_to.default_content()
                        _switch_to_iframe(driver, try_all=True)
                        
                        uel = _first(driver, sels.get('username'), try_all_contexts=True)
                        pel = _first(driver, sels.get('password'), try_all_contexts=True)
                        bel = _first(driver, sels.get('submit'), try_all_contexts=True)
                        
                        if not (uel and pel):
                            hu, hp, hs = _heuristic_login(driver)
                            uel = uel or hu
                            pel = pel or hp
                            bel = bel or hs

                if not (uel and pel):
                    # 디버그 스크린샷 저장
                    try:
                        debug_dir = BASE_DIR / "logs"
                        debug_dir.mkdir(exist_ok=True)
                        driver.save_screenshot(str(debug_dir / f"{site_key}_no_fields.png"))
                        with open(debug_dir / f"{site_key}_no_fields.html", "w", encoding="utf-8") as f:
                            f.write(driver.page_source)
                        self.step.emit(f"[{site_key}] 디버그 파일 저장: logs/{site_key}_no_fields.png")
                    except:
                        pass
                    raise RuntimeError("로그인 입력창을 찾지 못했습니다 (selector 보정 필요)")

                # 입력 시도 (일반 방식 먼저, 실패 시 JavaScript)
                try:
                    uel.clear()
                    uel.send_keys(uid)
                    # 입력 확인
                    if uel.get_attribute('value') != uid:
                        raise Exception("입력값 불일치")
                except (ElementNotInteractableException, Exception) as e:
                    self.step.emit(f"[{site_key}] 일반 입력 실패 → JavaScript 입력 시도")
                    input_method_user = "JavaScript"
                    if not _js_set_value(driver, uel, uid):
                        raise RuntimeError("사용자명 입력 실패")
                    time.sleep(0.3)
                    # JavaScript 입력 후 값 확인
                    actual_value = driver.execute_script("return arguments[0].value;", uel)
                    if actual_value != uid:
                        # 다시 시도
                        _js_set_value(driver, uel, uid)
                        time.sleep(0.3)

                try:
                    pel.clear()
                    pel.send_keys(pw)
                    # 입력 확인
                    if pel.get_attribute('value') != pw:
                        raise Exception("입력값 불일치")
                except (ElementNotInteractableException, Exception) as e:
                    self.step.emit(f"[{site_key}] 일반 입력 실패 → JavaScript 입력 시도")
                    input_method_pw = "JavaScript"
                    if not _js_set_value(driver, pel, pw):
                        raise RuntimeError("비밀번호 입력 실패")
                    time.sleep(0.3)
                    # JavaScript 입력 후 값 확인
                    actual_value = driver.execute_script("return arguments[0].value;", pel)
                    if actual_value != pw:
                        # 다시 시도
                        _js_set_value(driver, pel, pw)
                        time.sleep(0.3)

                time.sleep(0.3)

                # 제출 시도 (메가파일 특수 처리)
                submitted = False
                submit_method = None
                
                if site_key == "메가파일":
                    # 메가파일은 check_loginform 함수를 통해 암호화 처리
                    try:
                        # form 찾기 (여러 방법 시도)
                        form = None
                        for form_sel in ["form#login_form", "form[name='login_form']", "form[name=\"login_form\"]"]:
                            try:
                                form = driver.find_element(By.CSS_SELECTOR, form_sel)
                                break
                            except:
                                continue
                        
                        if not form:
                            # JavaScript로 form 찾기
                            form = driver.execute_script("""
                                return document.getElementById('login_form') || 
                                       document.querySelector('form[name="login_form"]') || 
                                       document.querySelector('form#login_form') ||
                                       document.forms['login_form'];
                            """)
                        
                        if form:
                            # 메가파일 로그인 처리 (입력값 확인 후 제출)
                            driver.execute_script("""
                                var f = arguments[0];
                                var uid = arguments[1];
                                var pw = arguments[2];
                                
                                // 입력 필드 확인 및 값 설정
                                var idEl = f.querySelector('input[name="loginid"]') || f.querySelector('input.loginid');
                                var pwEl = f.querySelector('input[name="passwd"]') || f.querySelector('input.loginpw');
                                
                                if (idEl && idEl.value !== uid) {
                                    idEl.value = uid;
                                    idEl.dispatchEvent(new Event('input', {bubbles: true}));
                                    idEl.dispatchEvent(new Event('change', {bubbles: true}));
                                }
                                
                                if (pwEl && pwEl.value !== pw) {
                                    pwEl.value = pw;
                                    pwEl.dispatchEvent(new Event('input', {bubbles: true}));
                                    pwEl.dispatchEvent(new Event('change', {bubbles: true}));
                                }
                                
                                // 사이트 선택 확인
                                var siteSelect = f.querySelector('#loginsite') || f.querySelector('select[name="site"]');
                                if (siteSelect && siteSelect.value !== 'megafile.co.kr') {
                                    siteSelect.value = 'megafile.co.kr';
                                    siteSelect.dispatchEvent(new Event('change', {bubbles: true}));
                                }
                                
                                // click_check 설정
                                var clickCheck = f.querySelector('input[name="click_check"]');
                                if (clickCheck) {
                                    clickCheck.value = '1';
                                }
                                
                                // 입력값 재확인
                                if (!idEl || !idEl.value || !pwEl || !pwEl.value) {
                                    console.error('입력값이 없습니다');
                                    return false;
                                }
                                
                                // check_loginform 함수 호출 (암호화 처리)
                                if (typeof check_loginform === 'function') {
                                    var result = check_loginform(f);
                                    if (result !== false) {
                                        f.submit();
                                        return true;
                                    }
                                    return false;
                                } else {
                                    // check_loginform이 없으면 직접 submit
                                    f.submit();
                                    return true;
                                }
                            """, form, uid, pw)
                            
                            submitted = True
                            submit_method = "check_loginform"
                            self.step.emit(f"[{site_key}] 메가파일 특수 처리: check_loginform 호출")
                            time.sleep(0.3)  # 제출 처리 대기 (최적화)
                        else:
                            self.step.emit(f"[{site_key}] 메가파일 form을 찾을 수 없음 → 일반 방식 시도")
                    except Exception as e:
                        self.step.emit(f"[{site_key}] 메가파일 특수 처리 실패: {str(e)} → 일반 방식 시도")
                        import traceback
                        self.step.emit(f"[{site_key}] 상세 오류: {traceback.format_exc()[:200]}")
                
                if not submitted:
                    if bel:
                        try:
                            if _js_click(driver, bel):
                                submitted = True
                                submit_method = "js_click"
                                self.step.emit(f"[{site_key}] JavaScript 클릭 성공")
                            else:
                                bel.click()
                                submitted = True
                                submit_method = "normal_click"
                                self.step.emit(f"[{site_key}] 일반 클릭 성공")
                        except Exception as e:
                            self.step.emit(f"[{site_key}] 클릭 실패: {str(e)} → form submit 시도")
                            try:
                                form = pel.find_element(By.XPATH, "./ancestor::form")
                                driver.execute_script("arguments[0].submit();", form)
                                submitted = True
                                submit_method = "form_submit"
                            except:
                                pass
                    else:
                        # submit 버튼이 없으면 form submit 시도
                        try:
                            form = pel.find_element(By.XPATH, "./ancestor::form")
                            driver.execute_script("arguments[0].submit();", form)
                            submitted = True
                            submit_method = "form_submit"
                            self.step.emit(f"[{site_key}] form submit 성공")
                        except Exception as e:
                            self.step.emit(f"[{site_key}] form submit 실패: {str(e)}")

                if not submitted:
                    raise RuntimeError("로그인 제출 실패")

                time.sleep(LOGIN_PROCESS_WAIT)

                # 알럿 처리
                alert_text = None
                alert_has_error = False
                try:
                    alert = driver.switch_to.alert
                    alert_text = alert.text
                    
                    # 알럿에 오류 메시지가 포함되어 있는지 확인
                    error_keywords = [
                        "입력되지 않았습니다", "입력되지 않았", "입력하세요", "입력해주세요",
                        "틀렸습니다", "틀렸", "오류", "실패", "실패했습니다",
                        "없습니다", "없는", "찾을 수 없", "일치하지 않",
                        "잘못", "확인", "다시", "재시도"
                    ]
                    alert_lower = alert_text.lower()
                    for keyword in error_keywords:
                        if keyword in alert_lower:
                            alert_has_error = True
                            self.step.emit(f"[{site_key}] ⚠️ 알럿에 오류 메시지 감지: '{keyword}'")
                            break
                    
                    alert.accept()
                    self.step.emit(f"[{site_key}] 로그인 후 알럿: {alert_text}")
                except:
                    pass

                # 알럿에 오류가 있으면 즉시 실패 처리
                if alert_has_error:
                    self.step.emit(f"[{site_key}] ❌ 로그인 실패: 알럿 오류 메시지 감지")
                    success, success_msg = False, "알럿 오류 메시지"
                else:
                    # 로그인 성공 여부 확인
                    success, success_msg = _check_login_success(driver, site_key)
                
                # 로그 저장
                self._save_login_log(site_key, url, success, success_msg, alert_text, input_method_user, input_method_pw, driver.page_source if success else "")

                if success:
                    self.step.emit(f"[{site_key}] ✅ 로그인 성공! ({success_msg})")
                    
                    # 성공 방식 저장
                    self._save_success_method(site_key, {
                        "selectors": {"username": sels.get('username'), "password": sels.get('password'), "submit": sels.get('submit')},
                        "input_method_user": input_method_user,
                        "input_method_pw": input_method_pw,
                        "submit_method": submit_method,
                        "iframe_used": iframe_switched
                    })
                    
                    # 창 유지
                    if not self._headless:
                        time.sleep(SUCCESS_WINDOW_WAIT)
                else:
                    self.step.emit(f"[{site_key}] ⚠️ 로그인 결과 불명확 ({success_msg})")

            except UnexpectedAlertPresentException as e:
                self.step.emit(f"[{site_key}] 실패: 예기치 못한 알럿 ( {str(e)} )")
            except TimeoutException as e:
                self.step.emit(f"[{site_key}] 실패: 타임아웃 ( {str(e)} )")
            except WebDriverException as e:
                self.step.emit(f"[{site_key}] 실패: WebDriver 오류 ( {str(e)} )")
            except Exception as e:
                self.step.emit(f"[{site_key}] 실패: {e.__class__.__name__} — {str(e)}")
                self.step.emit(traceback.format_exc())
            finally:
                try:
                    if driver: driver.quit()
                except Exception:
                    pass
                self.progress.emit(idx, total)
        self.done.emit()

class LoginCheckTab(QWidget):
    def __init__(self, site_keys, parent=None):
        super().__init__(parent)
        self._sites_all = load_sites_yaml()
        self._site_index = {s.get('key'): s for s in self._sites_all if s.get('key')}
        if not self._site_index:
            print(f"[DEBUG] 사이트 로드 실패: sites.yaml에서 {len(self._sites_all)}개 항목 발견")
            if self._sites_all:
                print(f"[DEBUG] 첫 번째 사이트 샘플: {self._sites_all[0]}")
        else:
            print(f"[DEBUG] 사이트 로드 성공: {len(self._site_index)}개 사이트")
            print(f"[DEBUG] 사이트 키 예시: {list(self._site_index.keys())[:3]}")
        v=QVBoxLayout(self)

        row=QHBoxLayout()
        row.addWidget(QLabel("사이트"))
        self.siteCombo=QComboBox()
        if site_keys:
            self.siteCombo.addItems(site_keys)
        elif self._site_index:
            # site_keys가 비어있으면 _site_index에서 가져오기
            self.siteCombo.addItems(list(self._site_index.keys()))
        row.addWidget(self.siteCombo, 1)
        self.chkHeadless=QCheckBox("헤드리스(빠름)"); self.chkHeadless.setChecked(True); row.addWidget(self.chkHeadless)
        self.btnOne=QPushButton("로그인 점검");
        self.btnAll=QPushButton("사이트 전체 점검");
        self.btnStop=QPushButton("중지");
        row.addWidget(self.btnOne); row.addWidget(self.btnAll); row.addWidget(self.btnStop)
        v.addLayout(row)

        self.bar=QProgressBar(); self.bar.setRange(0,100); self.bar.setValue(0); v.addWidget(self.bar)
        self.log=QTextEdit(); self.log.setReadOnly(True); v.addWidget(self.log,1)

        self.worker=None
        self.btnOne.clicked.connect(self._on_one)
        self.btnAll.clicked.connect(self._on_all)
        self.btnStop.clicked.connect(self._on_stop)

    def _attach_worker(self, sites):
        if self.worker and self.worker.isRunning():
            self.log.append("진행 중인 작업을 먼저 중지하세요."); return
        if not sites or len(sites) == 0:
            self.log.append(f"[오류] 처리할 사이트가 없습니다. (전달된 사이트 수: {len(sites) if sites else 0})")
            self.log.append(f"[DEBUG] _site_index 크기: {len(self._site_index)}, _sites_all 크기: {len(self._sites_all)}")
            if self._site_index:
                self.log.append(f"[DEBUG] 사용 가능한 사이트 키: {list(self._site_index.keys())[:5]}...")
            return
        self.worker = LoginWorker(sites, headless=self.chkHeadless.isChecked())
        self.worker.step.connect(self._on_step)
        self.worker.progress.connect(self._on_prog)
        self.worker.done.connect(self._on_done)
        self.bar.setValue(0)
        self.worker.start()
        self.log.append(f"[작업 시작] 대상 {len(sites)} / 헤드리스: {self.chkHeadless.isChecked()}")

    def _on_one(self):
        k = self.siteCombo.currentText().strip()
        if not k:
            self.log.append("사이트를 선택해주세요."); return
        if k not in self._site_index:
            self.log.append(f"선택한 사이트 정보가 없습니다. (선택: '{k}')")
            self.log.append(f"[DEBUG] 사용 가능한 사이트: {list(self._site_index.keys())[:10]}")
            return
        self._attach_worker([self._site_index[k]])

    def _on_all(self):
        if not self._site_index:
            self.log.append(f"[오류] 사이트 정보를 불러올 수 없습니다. sites.yaml 파일을 확인하세요. (로드된 사이트 수: {len(self._sites_all)})")
            return
        sites = [self._site_index[k] for k in self._site_index.keys()]
        self._attach_worker(sites)

    def _on_stop(self):
        if self.worker:
            self.worker.stop()
            self.log.append("[중지 요청 전송] 현재 step 종료 후 중지됩니다.")

    def _on_step(self, text):
        self.log.append(text)

    def _on_prog(self, cur, total):
        if total>0:
            v = int(cur/total*100)
            self.bar.setValue(v)

    def _on_done(self):
        self.log.append("[완료] 전체 점검이 종료되었습니다.")
