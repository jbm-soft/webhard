from __future__ import annotations
import time
from selenium.webdriver.common.by import By
from .base import BaseBot
from ..common.utils import recursively_find_login_form

class GenericLoginBot(BaseBot):
    def open_site(self, url: str):
        self.open(url)

    def login(self, username: str, password: str) -> bool:
        ok, _ = recursively_find_login_form(self.d, max_depth=5)
        if not ok:
            self.dump("generic_debug_login_form_not_found")
            return False

        id_candidates = ["loginid","userid","user_id","id","email","userid1","mb_id","userId","user[id]","member_id","mail","useremail"]
        pw_candidates = ["passwd","password","pass","pw","user_pw","userPassword","mb_password","user[password]"]

        def pick_name_or_id(names):
            for key in names:
                for by in (By.NAME, By.ID):
                    try:
                        return self.d.find_element(by, key)
                    except Exception:
                        pass
            try:
                return self.d.find_element(By.CSS_SELECTOR, "input[type='text'], input[type='email']")
            except Exception:
                return None

        id_el = pick_name_or_id(id_candidates)
        try:
            pw_el = self.d.find_element(By.CSS_SELECTOR, "input[type='password']")
        except Exception:
            return False

        self.d.execute_script("arguments[0].style.display='';", id_el)
        self.d.execute_script("arguments[0].style.display='';", pw_el)
        try:
            id_el.clear()
        except Exception:
            pass
        id_el.send_keys(username)
        try:
            pw_el.clear()
        except Exception:
            pass
        pw_el.send_keys(password)

        # Click submit
        btn = None
        for sel in ["input[type='submit']", "input[type='image']", "button[type='submit']", "button.login"]:
            try:
                btn = self.d.find_element(By.CSS_SELECTOR, sel)
                self.d.execute_script("arguments[0].click();", btn)
                break
            except Exception:
                continue
        if btn is None:
            self.d.execute_script("""
                var f = (document.activeElement && document.activeElement.form) || document.forms[0];
                if(f){ try{ if(window.check_loginform){ if(!check_loginform(f)) return; } }catch(e){}; f.submit(); }
            """)
        time.sleep(1.2)
        return True
