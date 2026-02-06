import time
from selenium.webdriver.common.by import By
from ..common.logger import get_logger
from ..common.utils import dump_debug, wait_alert_and_accept, try_switch_frames, js_set_value

log = get_logger('megafile.bot')

class MegafileBot:
    BASE = 'https://www.megafile.co.kr/index.php'
    WRITE_URL = 'https://www.megafile.co.kr/webhard/write_new.php'

    def __init__(self, driver):
        self.d = driver

    def open_site(self):
        self.d.get(self.BASE)
        time.sleep(1.0)
        try_switch_frames(self.d, preferred_names=('main','Main','MAIN'))
        return True

    def login(self, uid, pw):
        log.info('[megafile] 로그인 시작')
        d = self.d
        try_switch_frames(d, preferred_names=('main','Main','MAIN'))
        try:
            d.execute_script("const f=document.getElementById('login_form'); if(f && getComputedStyle(f).display==='none') f.style.display='';")
        except Exception:
            pass
        try:
            id_el = d.find_element(By.NAME, 'loginid')
            pw_el = d.find_element(By.NAME, 'passwd')
        except Exception:
            dump_debug(d, 'megafile_debug_login_no_fields')
            return False
        js_set_value(d, id_el, uid)
        js_set_value(d, pw_el, pw)
        btn = None
        for css in ['input.loginbt','input[type=\'image\'].loginbt','.loginbt','input[type=\'image\']']:
            try:
                btn = d.find_element(By.CSS_SELECTOR, css)
                break
            except Exception:
                pass
        if btn is not None:
            try:
                d.execute_script('arguments[0].click();', btn)
            except Exception:
                try:
                    btn.click()
                except Exception:
                    pass
        else:
            try:
                ok = d.execute_script("if (typeof check_loginform==='function') return check_loginform(document.getElementById('login_form')); return 'no';")
            except Exception:
                ok = None
            if ok in (None, 'no', False):
                d.execute_script("document.getElementById('login_form').submit();")
        txt = wait_alert_and_accept(d, timeout=3)
        if txt:
            log.error(f"[megafile] 로그인 알럿: {txt}")
            dump_debug(d, 'megafile_debug_login_exception')
            return False
        time.sleep(1.0)
        try_switch_frames(d, preferred_names=('main','Main','MAIN'))
        html = d.page_source
        if ('로그아웃' in html) or ('logout' in html):
            dump_debug(d, 'megafile_debug_post_login')
            return True
        dump_debug(d, 'megafile_debug_post_login')
        log.error('[megafile] 로그인 폼 여전히 노출됨 → 실패')
        return False

    def goto_write(self):
        d = self.d
        d.switch_to.default_content()
        d.get(self.WRITE_URL)
        time.sleep(1.2)
        dump_debug(d, 'megafile_debug_write_page')
        return '메가파일' in d.title or 'write' in d.page_source.lower()
