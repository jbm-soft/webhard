from __future__ import annotations
import os, time
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import NoSuchElementException, TimeoutException, UnexpectedAlertPresentException
from ._base import SiteAdapter

HOME = "https://www.megafile.co.kr/index.php"
WRITE = "https://www.megafile.co.kr/webhard/write_new.php"

class MegafileAdapter(SiteAdapter):
    code = "megafile"
    name = "메가파일"

    def _sw_to_main_frame(self):
        self.d.switch_to.default_content()
        try:
            WebDriverWait(self.d, 5).until(EC.frame_to_be_available_and_switch_to_it((By.NAME, "main")))
            return True
        except TimeoutException:
            self.log.error("[megafile] main 프레임 전환 실패")
            return False

    def _dump_debug(self, stamp: str):
        try:
            fn_html = f"megafile_debug_{stamp}.html"
            fn_png  = f"megafile_debug_{stamp}.png"
            with open(fn_html, "w", encoding="euc-kr", errors="ignore") as f:
                f.write(self.d.page_source)
            self.d.save_screenshot(fn_png)
            self.log.info(f"[megafile] 디버그 저장: {fn_html}, {fn_png}")
        except Exception as e:
            self.log.error(f"[megafile] 디버그 저장 실패: {e}")

    def open_site(self) -> bool:
        self.log.info("[megafile] 사이트 열기")
        self.d.get(HOME)
        ok = self._sw_to_main_frame()
        return ok

    def login(self, uid: str, pw: str) -> bool:
        self.log.info("[megafile] 로그인 시작")
        if not self._sw_to_main_frame():
            self._dump_debug("no_main_frame")
            return False

        # 폼 강제 표시 (종종 레이어/디스플레이 이슈)
        self.d.execute_script("""
            (function(){
                var f = document.getElementById('login_form') || document.querySelector('form#login_form');
                if(f && f.style && getComputedStyle(f).display==='none'){ f.style.display=''; }
                var top_login = document.getElementById('top_login');
                if(top_login && getComputedStyle(top_login).display==='none'){ top_login.style.display=''; }
            })();
        """)

        try:
            id_el = self.d.find_element(By.NAME, "loginid")
            pw_el = self.d.find_element(By.NAME, "passwd")
        except NoSuchElementException:
            self.log.error("[megafile] 로그인 요소 없음")
            self._dump_debug("login_elements_missing")
            return False

        # 값 주입
        self.d.execute_script("arguments[0].value = arguments[1];", id_el, uid)
        self.d.execute_script("arguments[0].value = arguments[1];", pw_el, pw)

        # 이미지 submit 버튼 클릭 경로(onsubmit 훅 타도록)
        try:
            btn = self.d.find_element(By.CSS_SELECTOR, "input.loginbt[type='image'], input[type='image'].loginbt")
        except NoSuchElementException:
            btn = None

        try:
            if btn:
                self.d.execute_script("arguments[0].click();", btn)
            else:
                # 폴백: onsubmit 직접 호출 후 submit
                self.d.execute_script("""
                    var f = document.getElementById('login_form');
                    if (typeof check_loginform === 'function') {
                        if (check_loginform(f) !== false) f.submit();
                    } else { f.submit(); }
                """)
        except UnexpectedAlertPresentException:
            pass

        # 알럿 처리 (아이디/비번 미입력 등)
        try:
            WebDriverWait(self.d, 2).until(EC.alert_is_present())
            al = self.d.switch_to.alert
            msg = al.text
            self.log.error(f"[megafile] 로그인 알럿: {msg}")
            al.accept()
            self._dump_debug("login_exception")
            return False
        except TimeoutException:
            pass

        # 약간 대기 후 프레임 재진입
        time.sleep(1.0)
        self._sw_to_main_frame()

        # 성공 판정: 로그인 폼이 사라졌거나, 로그아웃/마이페이지 UI가 보임
        try:
            self.d.find_element(By.ID, "login_form")
            still_login = True
        except NoSuchElementException:
            still_login = False

        if still_login:
            self._dump_debug("post_login")
            self.log.error("[megafile] 로그인 폼 여전히 노출됨 → 실패")
            return False

        self.log.info("[megafile] 로그인 성공")
        return True

    def goto_write(self) -> bool:
        self.log.info("[megafile] 작성 페이지 이동 시도")
        self.d.switch_to.default_content()
        self.d.get(WRITE)
        # 새 창/팝업 대비: 가장 최근 핸들로 이동
        try:
            self.d.switch_to.window(self.d.window_handles[-1])
        except Exception:
            pass
        # 내용 로딩 대기
        try:
            WebDriverWait(self.d, 5).until(EC.presence_of_element_located((By.TAG_NAME, "body")))
        except TimeoutException:
            self._dump_debug("write_page_timeout")
            return False
        self._dump_debug("write_page")
        return True
