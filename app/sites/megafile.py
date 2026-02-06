from .base import BaseSite
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from app.core.utils import in_iframe, js_set_value, safe_click_js, dump_debug, accept_alert_if_any, find_any

class MegafileSite(BaseSite):
    key = "megafile"
    name = "메가파일"

    def open_home(self)->bool:
        self.d.get(self.conf["url"])
        in_iframe(self.d, "main")
        return True

    def _ensure_login_form_visible(self):
        try:
            self.d.execute_script("""
                try{var lp=document.getElementById('layerLoginpop'); if(lp) lp.style.display='none';}catch(e){}
                try{var f=document.getElementById('login_form'); if(f) f.style.display='';}catch(e){}
            """)
        except Exception:
            pass

    def login(self)->bool:
        self.log.info("[megafile] 로그인 시작")
        try:
            self.open_home()
            self._ensure_login_form_visible()

            id_el = find_any(self.d, ["input[name='loginid']", "input.loginid"])
            pw_el = find_any(self.d, ["input[name='passwd']", "input.loginpw"])
            if not id_el or not pw_el:
                dump_debug(self.d, "megafile_debug_login_form_missing")
                self.log.error("[megafile] 로그인 폼 요소를 찾지 못했습니다.")
                return False

            js_set_value(self.d, "input[name='loginid']", self.conf["id"])
            js_set_value(self.d, "input[name='passwd']", self.conf["pw"])

            btn = find_any(self.d, [".loginbt", "input.loginbt", "input[type='image'].loginbt", "input[type='submit']"])
            if btn:
                safe_click_js(self.d, btn)
            else:
                self.d.execute_script("""
                    var f = document.forms['login_form']||document.getElementById('login_form')||document.querySelector('form[name=login_form]');
                    if(!f){return}
                    try{
                        if(typeof check_loginform==='function'){ if(check_loginform(f)===false){ return; } }
                    }catch(e){}
                    f.submit();
                """)

            alert_txt = accept_alert_if_any(self.d, timeout=1)  # 3초 -> 1초로 단축
            if alert_txt:
                self.log.error(f"[megafile] 로그인 알럿: {alert_txt}")
                dump_debug(self.d, "megafile_debug_login_exception")
                return False

            WebDriverWait(self.d, 5).until_not(EC.presence_of_element_located((By.CSS_SELECTOR, "form#login_form")))  # 10초 -> 5초로 단축
            return self.verify_logged_in()
        except Exception as e:
            self.log.exception("[megafile] 로그인 예외: %s", e)
            dump_debug(self.d, "megafile_debug_login_exception")
            return False

    def verify_logged_in(self)->bool:
        try:
            in_iframe(self.d, "main")
            if "logout" in self.d.page_source.lower() or "_loginid" in self.d.page_source:
                return True
            try:
                self.d.find_element(By.CSS_SELECTOR, "form#login_form")
                return False
            except Exception:
                return True
        except Exception:
            return False
