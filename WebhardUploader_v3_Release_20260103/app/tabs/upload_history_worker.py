"""
업로드 내역 조회 워커 - 각 사이트의 올린자료 페이지 파싱
"""
import time
import traceback
import logging
from PySide6.QtCore import QThread, Signal
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException, ElementNotInteractableException
from webdriver_manager.chrome import ChromeDriverManager

from core.site_config import load_sites_yaml, load_accounts_yaml
from app.tabs.login_check_tab import (
    PAGE_LOAD_TIMEOUT, INITIAL_PAGE_WAIT, MODAL_WAIT, LOGIN_PROCESS_WAIT,
    _switch_to_iframe, _first, _js_set_value, _js_click,
    _find_by_placeholder, _heuristic_login, _click_login_button_to_open_popup
)

logger = logging.getLogger(__name__)

# 각 사이트별 올린자료 URL
MY_UPLOADS_URLS = {
    "메가파일": "https://www.megafile.co.kr/mypage/userinfo_upload.php?submenu=a2&status=2",
    "스마트파일": "https://smartfile.co.kr/mypage/my_upload_list.htm?dumy=1&sort=&rows=50&ing=all&page=1",
    "빅파일": "https://www.bigfile.co.kr/content/salemanage.php",
    "파일시티": "https://www.filecity.co.kr/mypage/#tab=8&tab2=1",
    "미투디스크": "https://me2disk.com/mypage/my_upload_list.htm?sort=&category1=&category2=&rows=20&emKind=&nPage=1",
    "파일조": "https://www.filejo.com/main/mypage.php?doc=regist#null",
    "쉐어박스": "https://sharebox.co.kr/mypage/seller.php?todo=seller_up",
    "파일썬": "https://www.filesun.com/disk/my_upload_list",
    "파일캐스트": "https://filecast.co.kr/www/seller/#!/index",
    "파일몽": "https://filemong.com/seller/",
    "파일스타": "https://filestar.co.kr/me_seller_contents/clist",
    "싸다파일": "https://ssadafile.com/seller/uploads",
    "예스파일": "https://www.yesfile.com/mypage/#tab=20&tab2=1"
}

class UploadHistoryWorker(QThread):
    """업로드 내역 조회 워커"""
    item_found = Signal(str, str, str, str)  # site_key, title, status, detail
    site_done = Signal(str, int)  # site_key, count
    all_done = Signal()
    error = Signal(str, str)  # site_key, error_message
    
    def __init__(self, site_keys=None, parent=None):
        super().__init__(parent)
        self.site_keys = site_keys or []
        self._stop = False
        self.drivers = {}  # 사이트별 드라이버 저장 (세션 유지)
    
    def stop(self):
        self._stop = True
        # 모든 드라이버 종료
        for driver in self.drivers.values():
            try:
                driver.quit()
            except:
                pass
        self.drivers.clear()
    
    def _login_site(self, site_key, driver):
        """사이트 로그인 (LoginWorker 로직 재사용)"""
        try:
            sites = load_sites_yaml()
            site_config = next((s for s in sites if s.get('key') == site_key), None)
            if not site_config:
                logger.error(f"[{site_key}] 사이트 설정을 찾을 수 없습니다")
                return False
            
            accounts = load_accounts_yaml()
            account_info = accounts.get(site_key, {})
            if isinstance(account_info, list) and len(account_info) >= 2:
                uid, pw = account_info[0], account_info[1]
            else:
                uid = account_info.get('id') or account_info.get('username') or account_info.get('email', '')
                pw = account_info.get('password', '')
            
            if not uid or not pw:
                logger.error(f"[{site_key}] 계정 정보가 없습니다")
                return False
            
            url = site_config.get('url', '')
            if not url:
                logger.error(f"[{site_key}] URL이 없습니다")
                return False
            
            # 회원 전용 링크 사용 (팝업 로그인 사이트)
            member_only_urls = {
                "파일캐스트": "https://filecast.co.kr/www/contents/#!/11/1101/1/",
                "파일스타": "https://filestar.co.kr/me_seller_contents/clist",
                "싸다파일": "https://ssadafile.com/charge/"
            }
            
            target_url = member_only_urls.get(site_key, url)
            driver.get(target_url)
            time.sleep(INITIAL_PAGE_WAIT)
            
            if site_key in member_only_urls:
                time.sleep(MODAL_WAIT)  # 팝업 대기
            
            # 알럿 처리
            for alert_attempt in range(3):
                try:
                    alert = driver.switch_to.alert
                    alert_text = alert.text
                    alert.accept()
                    logger.info(f"[{site_key}] 알럿 처리: {alert_text[:50]}")
                    time.sleep(0.5)
                except:
                    break
            
            # 새 창 처리
            try:
                if len(driver.window_handles) > 1:
                    driver.switch_to.window(driver.window_handles[-1])
                    time.sleep(0.5)
            except:
                pass
            
            # iframe 전환
            iframe_switched = False
            for attempt in range(2):
                if _switch_to_iframe(driver, try_all=(attempt > 0)):
                    iframe_switched = True
                    break
            
            if not iframe_switched:
                driver.switch_to.default_content()
            
            time.sleep(0.3)
            
            # 파일스타는 이메일 앞부분만 사용
            if site_key == "파일스타" and '@' in uid:
                uid = uid.split('@')[0]
            
            # 로그인 버튼 클릭이 필요한 사이트
            if site_key in ["파일캐스트", "파일스타", "싸다파일"]:
                _click_login_button_to_open_popup(driver, site_config, site_key)
                time.sleep(MODAL_WAIT)
            
            # 사이트별 셀렉터 가져오기
            sels = site_config.get('selectors', {})
            username_sel = sels.get('username', '')
            password_sel = sels.get('password', '')
            submit_sel = sels.get('submit', '')
            
            # 로그인 필드 찾기
            uel = pel = bel = None
            
            # 1. 기본 셀렉터 시도
            if username_sel:
                uel = _first(driver, username_sel, try_all_contexts=True)
            if password_sel:
                pel = _first(driver, password_sel, try_all_contexts=True)
            if submit_sel:
                bel = _first(driver, submit_sel, try_all_contexts=True)
            
            # 2. 휴리스틱 폴백
            if not (uel and pel):
                hu, hp, hs = _heuristic_login(driver)
                uel = uel or hu
                pel = pel or hp
                bel = bel or hs
            
            # 3. placeholder로 찾기
            if not uel:
                placeholders = ["아이디", "이메일", "이메일을 입력하세요", "아이디 입력하세요"]
                uel = _find_by_placeholder(driver, placeholders)
            if not pel:
                placeholders = ["비밀번호", "비밀번호를 입력하세요", "비밀번호 입력하세요"]
                pel = _find_by_placeholder(driver, placeholders)
            
            if not (uel and pel):
                logger.error(f"[{site_key}] 로그인 필드를 찾을 수 없습니다")
                return False
            
            # 아이디 입력
            try:
                _js_set_value(driver, uel, uid)
                time.sleep(0.3)
            except Exception as e:
                logger.warning(f"[{site_key}] 아이디 입력 실패: {e}")
                return False
            
            # 비밀번호 입력
            try:
                _js_set_value(driver, pel, pw)
                time.sleep(0.3)
            except Exception as e:
                logger.warning(f"[{site_key}] 비밀번호 입력 실패: {e}")
                return False
            
            # 제출 버튼 클릭
            if bel:
                try:
                    _js_click(driver, bel)
                    time.sleep(LOGIN_PROCESS_WAIT)
                except Exception as e:
                    logger.warning(f"[{site_key}] 제출 버튼 클릭 실패: {e}")
            else:
                # 제출 버튼이 없으면 엔터 키 시도
                try:
                    pel.send_keys("\n")
                    time.sleep(LOGIN_PROCESS_WAIT)
                except:
                    pass
            
            # 로그인 성공 확인
            time.sleep(2)
            current_url = driver.current_url
            page_source = driver.page_source.lower()
            
            # 로그인 성공 지표
            if "로그아웃" in page_source or "마이페이지" in page_source or "mypage" in page_source:
                logger.info(f"[{site_key}] 로그인 성공")
                return True
            
            # 알럿 처리
            try:
                alert = driver.switch_to.alert
                alert_text = alert.text
                alert.accept()
                if "성공" in alert_text or "완료" in alert_text:
                    logger.info(f"[{site_key}] 로그인 성공 (알럿 확인)")
                    return True
            except:
                pass
            
            logger.warning(f"[{site_key}] 로그인 결과 불명확")
            return False
            
        except Exception as e:
            logger.error(f"[{site_key}] 로그인 시도 오류: {e}")
            traceback.print_exc()
            return False
    
    def _parse_upload_list(self, site_key, driver):
        """올린자료 페이지 파싱"""
        try:
            url = MY_UPLOADS_URLS.get(site_key)
            if not url:
                logger.warning(f"[{site_key}] 올린자료 URL이 없습니다")
                return []
            
            driver.get(url)
            time.sleep(3)
            
            items = []
            
            # 사이트별 파싱 로직
            if site_key == "메가파일":
                items = self._parse_megafile_history(driver)
            elif site_key == "스마트파일":
                items = self._parse_smartfile_history(driver)
            elif site_key in ["파일조", "쉐어박스", "파일썬", "파일몽", "파일스타", "싸다파일", "예스파일"]:
                # 일반적인 테이블 구조
                logger.info(f"[{site_key}] 일반 테이블 파싱 시도")
                try:
                    # 다양한 테이블 구조 시도
                    rows = driver.find_elements(By.CSS_SELECTOR, "table.table tbody tr, table tbody tr, .list-row, tr.list-item, tr[class*='row']")
                    logger.info(f"[{site_key}] {len(rows)}개 행 발견")
                    
                    for row in rows[:20]:
                        try:
                            # 제목 찾기 (a 태그 우선)
                            title_elem = None
                            for selector in ["td:nth-child(2) a", "td a[href*='view']", "td a[href*='detail']", ".title a", "td.title a", "td:nth-child(2)", "td:nth-child(3)"]:
                                try:
                                    title_elem = row.find_element(By.CSS_SELECTOR, selector)
                                    if title_elem and title_elem.text.strip():
                                        break
                                except:
                                    continue
                            
                            if not title_elem:
                                # 모든 td에서 찾기
                                tds = row.find_elements(By.TAG_NAME, "td")
                                for td in tds[1:]:  # 첫 번째 td 제외
                                    text = td.text.strip()
                                    if text and len(text) > 2 and text not in ["번호", "No", "제목"]:
                                        title_elem = td
                                        break
                            
                            if not title_elem:
                                continue
                            
                            title = title_elem.text.strip()
                            if not title or len(title) < 2 or title in ["번호", "제목", "Title", "No"]:
                                continue
                            
                            # 상태 찾기 (보통 첫 번째 td 또는 특정 클래스)
                            status = "확인불가"
                            for selector in ["td:first-child", ".status", "td.status", ".state", "td[class*='status']", "td:nth-child(4)", "td:nth-child(5)"]:
                                try:
                                    status_elem = row.find_element(By.CSS_SELECTOR, selector)
                                    status_text = status_elem.text.strip()
                                    if status_text and status_text not in ["", "번호", "No", "체크", title]:
                                        status = status_text
                                        break
                                except:
                                    continue
                            
                            items.append({"title": title, "status": status, "site": site_key})
                            logger.debug(f"[{site_key}] 파싱: {title} - {status}")
                        except Exception as e:
                            logger.debug(f"[{site_key}] 행 파싱 오류: {e}")
                            continue
                    
                    logger.info(f"[{site_key}] {len(items)}개 항목 파싱 완료")
                except Exception as e:
                    logger.error(f"[{site_key}] 테이블 파싱 오류: {e}")
                    pass
            
            elif site_key == "빅파일":
                logger.info(f"[{site_key}] 빅파일 파싱 시도")
                try:
                    time.sleep(2)
                    rows = driver.find_elements(By.CSS_SELECTOR, "table.table tbody tr, table tbody tr, .content-row, tr[class*='row']")
                    logger.info(f"[{site_key}] {len(rows)}개 행 발견")
                    for row in rows[:20]:
                        try:
                            title_elem = None
                            for selector in ["td:nth-child(2) a", "td a[href*='view']", ".title a", "td.title", "td:nth-child(2)"]:
                                try:
                                    title_elem = row.find_element(By.CSS_SELECTOR, selector)
                                    if title_elem and title_elem.text.strip():
                                        break
                                except:
                                    continue
                            
                            if not title_elem:
                                continue
                            
                            title = title_elem.text.strip()
                            if not title or title in ["제목", "번호"]:
                                continue
                            
                            status = "확인불가"
                            for selector in ["td:first-child", ".status", "td.state", "td:nth-child(4)"]:
                                try:
                                    status_elem = row.find_element(By.CSS_SELECTOR, selector)
                                    status_text = status_elem.text.strip()
                                    if status_text and status_text not in ["", "번호", title]:
                                        status = status_text
                                        break
                                except:
                                    continue
                            
                            items.append({"title": title, "status": status, "site": site_key})
                        except:
                            continue
                    logger.info(f"[{site_key}] {len(items)}개 항목 파싱 완료")
                except Exception as e:
                    logger.error(f"[{site_key}] 파싱 오류: {e}")
                    pass
            
            elif site_key in ["파일시티", "미투디스크"]:
                logger.info(f"[{site_key}] 파싱 시도")
                try:
                    # SPA 구조 대기
                    time.sleep(3)
                    rows = driver.find_elements(By.CSS_SELECTOR, "table tbody tr, .upload-row, .list-row, tr[class*='item']")
                    logger.info(f"[{site_key}] {len(rows)}개 행 발견")
                    for row in rows[:20]:
                        try:
                            title_elem = None
                            for selector in ["td:nth-child(2) a", "td a", ".title a", "td.title", "td:nth-child(2)"]:
                                try:
                                    title_elem = row.find_element(By.CSS_SELECTOR, selector)
                                    if title_elem and title_elem.text.strip():
                                        break
                                except:
                                    continue
                            
                            if not title_elem:
                                continue
                            
                            title = title_elem.text.strip()
                            if not title or title in ["제목", "번호"]:
                                continue
                            
                            status = "확인불가"
                            for selector in ["td:first-child", ".status", "td.status", "td:nth-child(4)"]:
                                try:
                                    status_elem = row.find_element(By.CSS_SELECTOR, selector)
                                    status = status_elem.text.strip()
                                    if status and status not in ["", "번호", title]:
                                        break
                                except:
                                    continue
                            
                            items.append({"title": title, "status": status, "site": site_key})
                        except:
                            continue
                    logger.info(f"[{site_key}] {len(items)}개 항목 파싱 완료")
                except Exception as e:
                    logger.error(f"[{site_key}] 파싱 오류: {e}")
                    pass
            
            elif site_key == "파일캐스트":
                logger.info(f"[{site_key}] AngularJS SPA 파싱 시도")
                try:
                    # SPA 구조일 수 있음
                    time.sleep(4)  # JavaScript 로딩 대기
                    
                    # AngularJS ng-repeat 항목 찾기
                    rows = driver.find_elements(By.CSS_SELECTOR, "table tbody tr, .list-item, [ng-repeat*='item'], [ng-repeat*='content']")
                    logger.info(f"[{site_key}] {len(rows)}개 행 발견")
                    for row in rows[:20]:
                        try:
                            title_elem = None
                            for selector in ["td:nth-child(2)", "td a", ".title", "[class*='title']"]:
                                try:
                                    title_elem = row.find_element(By.CSS_SELECTOR, selector)
                                    if title_elem and title_elem.text.strip():
                                        break
                                except:
                                    continue
                            
                            if not title_elem:
                                continue
                            
                            title = title_elem.text.strip()
                            if not title or title in ["제목", "번호"]:
                                continue
                            
                            status = "확인불가"
                            for selector in ["td:first-child", ".status", "[class*='status']", "td:nth-child(4)"]:
                                try:
                                    status_elem = row.find_element(By.CSS_SELECTOR, selector)
                                    status = status_elem.text.strip()
                                    if status and status not in ["", "번호", title]:
                                        break
                                except:
                                    continue
                            
                            items.append({"title": title, "status": status, "site": site_key})
                        except:
                            continue
                    logger.info(f"[{site_key}] {len(items)}개 항목 파싱 완료")
                except Exception as e:
                    logger.error(f"[{site_key}] 파싱 오류: {e}")
                    pass
            
            return items
            
        except Exception as e:
            logger.error(f"[{site_key}] 파싱 오류: {e}")
            traceback.print_exc()
            return []
    
    def _parse_megafile_history(self, driver):
        """메가파일 업로드 내역 파싱"""
        try:
            # iframe 전환 (메가파일은 main frame 사용)
            try:
                driver.switch_to.default_content()
                driver.switch_to.frame('main')
                logger.info("메가파일: main frame 전환 성공")
            except:
                try:
                    driver.switch_to.frame(0)
                except:
                    pass
            
            time.sleep(2)  # 페이지 로딩 대기
            
            # 테이블에서 항목 찾기
            items = driver.find_elements(By.CSS_SELECTOR, "table.table tr, table tbody tr, .list-row, .upload-item")
            history = []
            
            for item in items:
                try:
                    # 제목 찾기 (여러 가능한 셀렉터 시도)
                    title_elem = None
                    for selector in ["td:nth-child(2) a", "td a[href*='view']", ".title a", "td.title", "td:nth-child(2)"]:
                        try:
                            title_elem = item.find_element(By.CSS_SELECTOR, selector)
                            if title_elem and title_elem.text.strip():
                                break
                        except:
                            continue
                    
                    if not title_elem:
                        continue
                    
                    title = title_elem.text.strip()
                    if not title or len(title) < 2 or "제목" in title or "Title" in title:
                        continue
                    
                    # 상태 찾기 (보통 첫 번째 td 또는 특정 클래스)
                    status = "확인불가"
                    for selector in ["td:first-child", ".status", "td.state", "td:nth-child(3)", "td:nth-child(4)"]:
                        try:
                            status_elem = item.find_element(By.CSS_SELECTOR, selector)
                            status_text = status_elem.text.strip()
                            if status_text and status_text not in ["", "번호", "No"]:
                                status = status_text
                                break
                        except:
                            continue
                    
                    history.append({
                        "title": title,
                        "status": status,
                        "site": "메가파일"
                    })
                except Exception as e:
                    logger.debug(f"항목 파싱 오류: {e}")
                    continue
            
            logger.info(f"메가파일: {len(history)}개 항목 파싱 완료")
            return history
        except Exception as e:
            logger.error(f"메가파일 내역 파싱 실패: {e}")
            import traceback
            logger.error(traceback.format_exc())
            return []
    
    def _parse_smartfile_history(self, driver):
        """스마트파일 업로드 내역 파싱"""
        try:
            # 스마트파일은 JavaScript로 동적 로딩될 수 있음
            time.sleep(3)  # 동적 콘텐츠 로딩 대기
            
            # 테이블 찾기
            items = driver.find_elements(By.CSS_SELECTOR, "table.table tr, table tbody tr, .list-row, .upload-row")
            history = []
            
            for item in items:
                try:
                    # 제목 찾기 (a 태그 우선, 그 다음 td)
                    title_elem = None
                    for selector in ["td:nth-child(2) a", "td a[href*='view']", ".title a", "td.title a", "td:nth-child(2)", "td.title"]:
                        try:
                            title_elem = item.find_element(By.CSS_SELECTOR, selector)
                            if title_elem and title_elem.text.strip():
                                break
                        except:
                            continue
                    
                    if not title_elem:
                        # 모든 td에서 찾기
                        tds = item.find_elements(By.TAG_NAME, "td")
                        for td in tds[1:]:  # 첫 번째 td 제외 (보통 번호나 체크박스)
                            text = td.text.strip()
                            if text and len(text) > 2 and text not in ["번호", "No", "제목", "Title"]:
                                title_elem = td
                                break
                    
                    if not title_elem:
                        continue
                    
                    title = title_elem.text.strip()
                    if not title or len(title) < 2 or title in ["번호", "제목", "Title", "No"]:
                        continue
                    
                    # 상태 찾기 (보통 첫 번째 td 또는 특정 클래스)
                    status = "확인불가"
                    for selector in ["td:first-child", ".status", "td.status", ".state", "td:nth-child(3)", "td:nth-child(4)", "td:nth-child(5)"]:
                        try:
                            status_elem = item.find_element(By.CSS_SELECTOR, selector)
                            status_text = status_elem.text.strip()
                            if status_text and status_text not in ["", "번호", "No", "체크박스"]:
                                status = status_text
                                break
                        except:
                            continue
                    
                    history.append({
                        "title": title,
                        "status": status,
                        "site": "스마트파일"
                    })
                except Exception as e:
                    logger.debug(f"항목 파싱 오류: {e}")
                    continue
            
            logger.info(f"스마트파일: {len(history)}개 항목 파싱 완료")
            return history
        except Exception as e:
            logger.error(f"스마트파일 내역 파싱 실패: {e}")
            import traceback
            logger.error(traceback.format_exc())
            return []
    
    def run(self):
        """업로드 내역 조회 실행"""
        if not self.site_keys:
            sites = load_sites_yaml()
            self.site_keys = [s.get('key') for s in sites if s.get('key')]
        
        for site_key in self.site_keys:
            if self._stop:
                break
            
            driver = None
            try:
                # 드라이버 생성 (헤드리스)
                opt = Options()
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
                
                # 로그인
                if not self._login_site(site_key, driver):
                    self.error.emit(site_key, "로그인 실패")
                    if driver:
                        driver.quit()
                    continue
                
                # 세션 유지
                self.drivers[site_key] = driver
                
                # 업로드 내역 파싱
                items = self._parse_upload_list(site_key, driver)
                
                # 결과 전송
                for item in items:
                    self.item_found.emit(site_key, item.get("title", ""), item.get("status", ""), "")
                
                self.site_done.emit(site_key, len(items))
                
            except Exception as e:
                self.error.emit(site_key, str(e))
                logger.error(f"[{site_key}] 조회 오류: {e}")
                traceback.print_exc()
                if driver:
                    try:
                        driver.quit()
                    except:
                        pass
        
        self.all_done.emit()
        
        # 모든 드라이버 종료
        for driver in self.drivers.values():
            try:
                driver.quit()
            except:
                pass
        self.drivers.clear()
