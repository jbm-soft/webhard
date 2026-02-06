from __future__ import annotations
import time
from selenium.webdriver.common.by import By
from selenium.common.exceptions import ElementNotInteractableException
from .base import BaseBot

MEGA_HOME = "https://www.megafile.co.kr/index.php"
MEGA_WRITE = "https://www.megafile.co.kr/webhard/write_new.php"

class MegafileBot(BaseBot):
    def open_home(self):
        self.open(MEGA_HOME)
        try:
            self.d.switch_to.frame("main")
        except Exception:
            try:
                fr = self.d.find_element(By.CSS_SELECTOR, "frame,iframe")
                self.d.switch_to.frame(fr)
            except Exception:
                pass
        return True

    def _ensure_login_form_visible(self):
        try:
            form = self.d.find_element(By.CSS_SELECTOR, "form#login_form, form[name='login_form']")
        except Exception:
            return False
        self.d.execute_script("arguments[0].style.display='';", form)
        return True

    def login(self, uid: str, pw: str) -> bool:
        self.log.info("[megafile] 로그인 시작")
        self.open_home()
        if not self._ensure_login_form_visible():
            self.dump("megafile_debug_login_form_not_found")
            return False

        id_el = self.d.find_element(By.NAME, "loginid")
        pw_el = self.d.find_element(By.NAME, "passwd")
        self.d.execute_script("arguments[0].style.display='';", id_el)
        self.d.execute_script("arguments[0].style.display='';", pw_el)
        try:
            id_el.clear(); id_el.send_keys(uid)
            pw_el.clear(); pw_el.send_keys(pw)
        except ElementNotInteractableException:
            self.d.execute_script("arguments[0].value = arguments[1];", id_el, uid)
            self.d.execute_script("arguments[0].value = arguments[1];", pw_el, pw)

        # Try clicking the login button so onsubmit runs
        clicked = False
        for sel in ["input.loginbt", "input[type='image'].loginbt", "input[type='image']", "input[type='submit']"]:
            try:
                btn = self.d.find_element(By.CSS_SELECTOR, sel)
                self.d.execute_script("arguments[0].click();", btn)
                clicked = True
                break
            except Exception:
                continue
        if not clicked:
            # fallback to calling onsubmit then submit
            self.d.execute_script("""
                var f = document.getElementById('login_form')||document.forms[0];
                try { if (window.check_loginform) { if(!check_loginform(f)) { return; } } } catch(e){}
                f.submit();
            """)

        time.sleep(1.0)
        # handle alert if any
        try:
            a = self.d.switch_to.alert
            txt = a.text
            a.accept()
            self.log.error("[megafile] 로그인 알럿: %s", txt)
            self.dump("megafile_debug_login_exception")
            return False
        except Exception:
            pass

        try:
            self.d.switch_to.default_content()
            self.d.switch_to.frame("main")
        except Exception:
            pass
        page = self.d.page_source
        signed = ("로그아웃" in page) or ("logout" in page.lower())
        if not signed:
            self.dump("megafile_debug_post_login")
        return signed

    def goto_write(self) -> bool:
        self.d.switch_to.default_content()
        self.d.get(MEGA_WRITE)
        time.sleep(0.8)
        return "write_new.php" in self.d.current_url

    def set_category(self, category_value: str, subcategory_value: str) -> bool:
        try:
            cat = self.d.find_element(By.ID, "category")
            self.d.execute_script("arguments[0].value = arguments[1]; arguments[0].dispatchEvent(new Event('change'));", cat, category_value)
            time.sleep(0.6)
            sub = self.d.find_element(By.NAME, "subcategory")
            self.d.execute_script("arguments[0].value = arguments[1]; arguments[0].dispatchEvent(new Event('change'));", sub, subcategory_value)
            return True
        except Exception:
            self.dump("megafile_debug_set_category")
            return False

    def set_title_content(self, title: str, content: str) -> bool:
        try:
            t = self.d.find_element(By.NAME, "title")
            self.d.execute_script("arguments[0].value = arguments[1];", t, title)
        except Exception:
            self.dump("megafile_debug_set_title")
            return False

        try:
            # SmartEditor2 API if present
            self.d.execute_script("""
                if (window.oEditors && oEditors.getById) {
                    try { oEditors.getById["content"].exec("SET_IR", [arguments[0]]); } catch(e){}
                }
            """, content)
            try:
                area = self.d.find_element(By.NAME, "content")
                self.d.execute_script("arguments[0].value = arguments[1];", area, content)
            except Exception:
                pass
            return True
        except Exception:
            self.dump("megafile_debug_set_content")
            return False
