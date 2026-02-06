import time, os
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, UnexpectedAlertPresentException
from app.common.logger import get_logger

class MegafileBot:
    HOME = "https://www.megafile.co.kr/index.php"
    WRITE = "https://www.megafile.co.kr/webhard/write_new.php"

    def __init__(self, driver):
        self.d = driver
        self.log = get_logger("megafile.bot")

    # Utilities
    def _switch_main_frame(self):
        d = self.d
        d.switch_to.default_content()
        WebDriverWait(d, 15).until(EC.frame_to_be_available_and_switch_to_it((By.NAME, "main")))

    def _debug_dump(self, name):
        d = self.d
        try:
            os.makedirs("app", exist_ok=True)
            with open(os.path.join("app", f"{name}.html"), "w", encoding="utf-8", errors="ignore") as f:
                f.write(d.page_source)
            d.save_screenshot(os.path.join("app", f"{name}.png"))
            self.log.info("[megafile] 디버그 저장: %s, %s", f"{name}.html", f"{name}.png")
        except Exception as e:
            self.log.error("디버그 저장 실패: %s", e)

    def open_site(self):
        d = self.d
        d.get(self.HOME)
        self._switch_main_frame()
        return True

    def _ensure_login_form_visible(self):
        d = self.d
        # Some pages wrap login in hidden layers; force show if present
        d.execute_script("""
            var f = document.querySelector('#login_form') || document.querySelector('form#login_form');
            if (f) {
                f.style.display = '';
                var top = document.querySelector('#top_login');
                if (top) top.style.display='';
            }
        """)

    def login(self, uid, pw, site_value="megafile.co.kr"):
        self.log.info("[megafile] 로그인 시작")
        d = self.d
        try:
            self._switch_main_frame()
            self._ensure_login_form_visible()

            # Fill values via JS to avoid ElementNotInteractable
            d.execute_script("""
                var f = document.querySelector('#login_form') || document.forms['login_form'];
                if (!f) return;
                var id = f.querySelector('input[name=loginid]');
                var pw = f.querySelector('input[name=passwd]');
                var sel = f.querySelector('#loginsite, select[name=site]');
                if (id) { id.value = arguments[0]; id.dispatchEvent(new Event('input', {bubbles:true})); }
                if (pw) { pw.value = arguments[1]; pw.dispatchEvent(new Event('input', {bubbles:true})); }
                if (sel) { sel.value = arguments[2]; sel.dispatchEvent(new Event('change', {bubbles:true})); }
            """, uid, pw, site_value)

            # Try clicking the image submit to trigger onsubmit + check_loginform()
            clicked = d.execute_script("""
                var f = document.querySelector('#login_form') || document.forms['login_form'];
                if (!f) return false;
                var btn = f.querySelector('input.loginbt[type=image], input[type=image].loginbt');
                if (btn) { btn.click(); return true; }
                return false;
            """)
            if not clicked:
                # fallback: call check_loginform(f) if available, then f.submit()
                d.execute_script("""
                    var f = document.querySelector('#login_form') || document.forms['login_form'];
                    try { if (typeof check_loginform === 'function') { if (!check_loginform(f)) { return; } } } catch(e){}
                    if (f) f.submit();
                """)

            # Handle alert quickly if appears
            try:
                WebDriverWait(d, 2).until(EC.alert_is_present())
                al = d.switch_to.alert
                msg = al.text
                al.accept()
                self._debug_dump("megafile_debug_login_exception")
                self.log.error("[megafile] 로그인 알럿: %s", msg)
                return False
            except TimeoutException:
                pass

            # Wait until login form disappears OR a user marker appears
            try:
                WebDriverWait(d, 10).until_not(EC.presence_of_element_located((By.ID, "login_form")))
            except TimeoutException:
                self._debug_dump("megafile_debug_post_login")
                self.log.error("[megafile] 로그인 폼 여전히 노출됨 → 실패")
                return False

            return True

        except UnexpectedAlertPresentException as e:
            try:
                al = d.switch_to.alert
                msg = al.text
                al.accept()
                self.log.error("[megafile] 로그인 예외(알럿): %s", msg)
            except Exception:
                pass
            self._debug_dump("megafile_debug_login_exception")
            return False
        except Exception as e:
            self.log.exception("[megafile] 로그인 예외: %s", e)
            self._debug_dump("megafile_debug_login_exception")
            return False

    def goto_write(self):
        d = self.d
        try:
            d.get(self.WRITE)
            # write page has its own full doc; give it a moment and dump if needed
            WebDriverWait(d, 10).until(EC.presence_of_element_located((By.TAG_NAME, "body")))
            return True
        except Exception as e:
            self._debug_dump("megafile_debug_write_page")
            self.log.info("[megafile] 작성 페이지 이동 실패: %s", e)
            return False
