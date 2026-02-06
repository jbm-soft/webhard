
import os, time, re
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchFrameException, NoAlertPresentException, UnexpectedAlertPresentException, ElementNotInteractableException
from .base import SiteAdapter

class MegafileAdapter(SiteAdapter):
    NAME = "megafile"
    BASE_URL = "https://www.megafile.co.kr/index.php"
    WRITE_URL = "https://www.megafile.co.kr/webhard/write_new.php"

    def _switch_main(self):
        # the site uses <frameset>; real content lives in frame("main")
        try:
            self.d.switch_to.default_content()
            WebDriverWait(self.d, 10).until(EC.frame_to_be_available_and_switch_to_it((By.NAME, "main")))
            return True
        except Exception as e:
            self.log.error("[megafile] main 프레임 전환 실패: %s", e)
            self.debug_dump("megafile_debug_no_frame")
            return False

    def _dismiss_alert(self):
        try:
            al = self.d.switch_to.alert
            txt = al.text
            al.accept()
            self.log.error("[megafile] 로그인 알럿: %s", txt)
            return txt
        except NoAlertPresentException:
            return None

    def open_home(self):
        self.d.get(self.BASE_URL)
        ok = self._switch_main()
        return ok

    def _ensure_login_form(self):
        # sometimes form is hidden; force display
        self.d.execute_script("""
            var f = document.querySelector('form#login_form');
            if (f && (getComputedStyle(f).display === 'none' || f.style.display==='none')) {
                f.style.display = '';
            }
            var topLogin = document.querySelector('#top_login');
            if (topLogin && (getComputedStyle(topLogin).display === 'none' || topLogin.style.display==='none')) {
                topLogin.style.display='';
            }
        """)
        return True

    def login(self, uid, pw):
        self.log.info("[megafile] 로그인 시작")
        if not self._switch_main():
            return False
        self._ensure_login_form()

        # fill via JS to avoid ElementNotInteractable when hidden
        self.d.execute_script("""
            var f = document.querySelector('form#login_form');
            if (!f) return;
            var idEl = f.querySelector("input[name='loginid']");
            var pwEl = f.querySelector("input[name='passwd']");
            if (idEl) { idEl.value = arguments[0]; }
            if (pwEl) { pwEl.value = arguments[1]; }
        """, uid, pw)

        # real onsubmit path: either click the image input or call check_loginform then submit
        try:
            # try clicking the image submit so onsubmit hooks run
            btn = self.d.find_element(By.CSS_SELECTOR, "form#login_form input.loginbt")
            self.d.execute_script("arguments[0].click();", btn)
        except Exception:
            # fallback: call onsubmit then submit if allowed
            self.d.execute_script("""
                try {
                    if (typeof check_loginform === 'function') {
                        var ok = check_loginform(document.getElementById('login_form'));
                        if (ok !== false) document.getElementById('login_form').submit();
                    } else {
                        document.getElementById('login_form').submit();
                    }
                } catch(e) {
                    document.getElementById('login_form').submit();
                }
            """)

        # handle possible alert
        time.sleep(0.8)
        alert_txt = self._dismiss_alert()
        if alert_txt:
            self.debug_dump("megafile_debug_login_exception")
            return False

        # wait until login form disappears or a logged-in marker shows
        try:
            WebDriverWait(self.d, 8).until_not(EC.presence_of_element_located((By.CSS_SELECTOR, "form#login_form")))
        except TimeoutException:
            # maybe form re-rendered; check cookie or header sign
            self.debug_dump("megafile_debug_post_login")
            self.log.error("[megafile] 로그인 폼 여전히 노출됨 → 실패")
            return False
        return True

    def go_write(self):
        # open write page in same session
        self.d.get(self.WRITE_URL)
        # page is not in frameset; wait for form presence
        try:
            WebDriverWait(self.d, 12).until(EC.presence_of_element_located((By.CSS_SELECTOR, "form[name='input_form']")))
            return True
        except TimeoutException:
            self.debug_dump("megafile_debug_write_page")
            return False

    def set_category(self, parent_value, child_value):
        # select #category and then wait for #subcategory options to load
        try:
            self.d.execute_script("""
                var sel = document.querySelector('#category');
                if (sel) { sel.value = arguments[0]; sel.dispatchEvent(new Event('change')); }
            """, str(parent_value))
            # wait for ajax to populate child
            ok = False
            for _ in range(20):
                opts = self.d.execute_script("""
                    var s = document.querySelector('#subcategory');
                    if (!s) return [];
                    return Array.from(s.options).map(o=>({v:o.value, t:o.text, sel:o.selected}));
                """)
                if opts and any(o["v"]==str(child_value) for o in opts):
                    ok = True
                    break
                time.sleep(0.4)
            if not ok:
                self.debug_dump("megafile_debug_set_category")
                return False

            self.d.execute_script("""
                var s = document.querySelector('#subcategory');
                if (s) { s.value = arguments[0]; s.dispatchEvent(new Event('change')); }
            """, str(child_value))
            return True
        except Exception as e:
            self.log.error("[megafile] 카테고리 설정 오류: %s", e)
            self.debug_dump("megafile_debug_set_category_ex")
            return False

    def set_title_content(self, title, content_html):
        try:
            self.d.execute_script("""
                var f = document.forms['input_form'] || document.querySelector('form[name=input_form]');
                if (f && f.title) f.title.value = arguments[0];
            """, title)

            # Try Husky editor command first
            ok = self.d.execute_script("""
                try {
                    if (typeof oEditors !== 'undefined' && oEditors.getById && oEditors.getById['content']) {
                        oEditors.getById['content'].exec('SET_IR', [arguments[0]]);
                        return true;
                    }
                    return false;
                } catch(e){ return false; }
            """, content_html)

            if not ok:
                # fallback to textarea
                self.d.execute_script("""
                    var ta = document.querySelector('textarea[name=content]');
                    if (ta) ta.value = arguments[0];
                """, content_html)
            return True
        except Exception as e:
            self.log.error("[megafile] 제목/내용 주입 실패: %s", e)
            self.debug_dump("megafile_debug_set_title_content")
            return False
