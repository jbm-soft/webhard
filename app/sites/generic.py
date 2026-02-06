from .base import BaseSite
from selenium.webdriver.common.by import By
from app.core.utils import safe_click_js, dump_debug, accept_alert_if_any, find_any, in_iframe, js_set_value

class GenericHeuristicSite(BaseSite):
    key = "generic"
    name = "Generic"

    def open_home(self)->bool:
        self.d.get(self.conf["url"])
        in_iframe(self.d, "main")
        return True

    def _fill_and_submit(self)->bool:
        pw = find_any(self.d, ["input[type='password']", "input[name*='pass']", "input[name*='pw']"])
        txt = find_any(self.d, ["input[name*='id']", "input[name*='login']", "input[type='text']", "input[type='email']"])
        if not (txt and pw):
            dump_debug(self.d, f"{self.key}_debug_login_fields_missing")
            return False
        js_set_value(self.d, "input[type='text'],input[type='email'],input[name*='id'],input[name*='login']", self.conf["id"])
        js_set_value(self.d, "input[type='password'],input[name*='pass'],input[name*='pw']", self.conf["pw"])
        btn = find_any(self.d, ["button[type='submit']", "input[type='submit']", "input[type='image']", ".btn-login", ".loginbt"])
        if btn:
            safe_click_js(self.d, btn)
        else:
            self.d.execute_script("""
                var f=(document.querySelector('form'))||null;
                if(!f){return;}
                try{ if(f.onsubmit){ var r=f.onsubmit(); if(r===false){return;} } }catch(e){}
                f.submit();
            """)
        return True

    def login(self)->bool:
        try:
            self.open_home()
            try:
                self.d.execute_script("try{document.getElementById('layerLoginpop').style.display='';}catch(e){}")
            except Exception:
                pass
            ok = self._fill_and_submit()
            if not ok:
                return False
            alert_txt = accept_alert_if_any(self.d, 1)  # 3초 -> 1초로 단축
            if alert_txt:
                dump_debug(self.d, f"{self.key}_debug_login_alert")
                return False
            return self.verify_logged_in()
        except Exception as e:
            self.log.exception("[%s] 로그인 예외: %s", self.key, e)
            dump_debug(self.d, f"{self.key}_debug_login_exception")
            return False

    def verify_logged_in(self)->bool:
        html = self.d.page_source.lower()
        if "logout" in html or "로그아웃" in html:
            return True
        try:
            forms = self.d.find_elements(By.XPATH, "//form")
            for f in forms:
                if "login" in (f.get_attribute("id") or "").lower() or "login" in (f.get_attribute("name") or "").lower():
                    return False
        except Exception:
            pass
        return True
