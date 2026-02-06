
from __future__ import annotations
import time
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException, UnexpectedAlertPresentException
from .utils import save_debug
from uploader.common.logger import get_logger

HOME_URL = "https://www.megafile.co.kr/index.php"
WRITE_URL = "https://www.megafile.co.kr/webhard/write_new.php"

class MegafileBot:
    def __init__(self, headless: bool = False):
        opts = Options()
        if headless:
            opts.add_argument("--headless=new")
        opts.add_argument("--disable-gpu")
        opts.add_argument("--no-sandbox")
        opts.add_argument("--lang=ko-KR")
        opts.add_argument("--window-size=1280,900")
        service = Service(ChromeDriverManager().install())
        self.driver = webdriver.Chrome(service=service, options=opts)
        self.driver.set_page_load_timeout(60)
        self.wait = WebDriverWait(self.driver, 20)
        self.log = get_logger("megafile.bot")

    def quit(self):
        try: self.driver.quit()
        except Exception: pass

    def _switch_main_frame(self):
        d = self.driver
        d.switch_to.default_content()
        WebDriverWait(d, 15).until(EC.frame_to_be_available_and_switch_to_it((By.NAME, "main")))

    def _reveal_login(self):
        d = self.driver
        d.execute_script("""
        (function(){
            var f = document.querySelector('form#login_form');
            if(!f){return false;}
            f.style.display = 'block';
            var pop = document.getElementById('layerLoginpop');
            if(pop){pop.style.display='none';}
            var id = f.querySelector('input[name=loginid]');
            var pw = f.querySelector('input[name=passwd]');
            if(id){id.removeAttribute('disabled'); id.style.display=''; id.style.visibility='visible';}
            if(pw){pw.removeAttribute('disabled'); pw.style.display=''; pw.style.visibility='visible';}
            return true;
        })();
        """)

    def open_site(self) -> bool:
        d = self.driver
        self.log.info("[megafile] 사이트 열기")
        d.get(HOME_URL)
        try:
            self._switch_main_frame()
            self.wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "form#login_form")))
            return True
        except Exception:
            save_debug(d, "megafile_debug_open")
            self.log.exception("[megafile] 사이트 열기 실패")
            return False

    def _logged_in(self) -> bool:
        d = self.driver
        try:
            d.switch_to.default_content()
            self._switch_main_frame()
            forms = d.find_elements(By.CSS_SELECTOR, "form#login_form")
            if not forms:
                return True
            body_text = d.find_element(By.TAG_NAME, "body").text
            return "로그아웃" in body_text
        except Exception:
            return False

    def login(self, uid: str, pw: str) -> bool:
        d = self.driver
        self.log.info("[megafile] 로그인 시작")
        try:
            self._switch_main_frame()
            self._reveal_login()
            form = self.wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "form#login_form")))

            d.execute_script("""
                var f = arguments[0];
                f.style.display='block';
                if(f.site){ f.site.value='megafile.co.kr'; }
                f.loginid.value = arguments[1];
                f.passwd.value  = arguments[2];
                if (f.click_check) f.click_check.value = '1';
                var ev = new Event('input', {bubbles:true});
                f.loginid.dispatchEvent(ev); f.passwd.dispatchEvent(ev);
            """, form, uid, pw)

            try:
                btn = form.find_element(By.CSS_SELECTOR, "input.loginbt")
            except NoSuchElementException:
                btn = None
            if btn:
                d.execute_script("arguments[0].scrollIntoView({block:'center'});", btn)
                d.execute_script("arguments[0].click();", btn)
            else:
                d.execute_script("""
                    var f = arguments[0];
                    if (typeof check_loginform === 'function') {
                        if(!check_loginform(f)){ return; }
                    }
                    f.submit();
                """, form)

            # alert?
            try:
                alert = WebDriverWait(d, 3).until(EC.alert_is_present())
                msg = alert.text
                alert.accept()
                self.log.error("[megafile] 로그인 알럿: %s", msg)
                save_debug(d, "megafile_debug_login_exception")
                return False
            except TimeoutException:
                pass

            self._switch_main_frame()
            try:
                WebDriverWait(d, 8).until_not(EC.presence_of_element_located((By.CSS_SELECTOR, "form#login_form")))
            except TimeoutException:
                save_debug(d, "megafile_debug_post_login")
                self.log.error("[megafile] 로그인 폼 여전히 노출됨 → 실패")
                return False

            return True

        except UnexpectedAlertPresentException:
            try:
                alert = d.switch_to.alert
                msg = alert.text
                alert.accept()
                self.log.error("[megafile] 로그인 알럿: %s", msg)
            except Exception:
                pass
            save_debug(d, "megafile_debug_login_exception")
            return False
        except Exception:
            save_debug(d, "megafile_debug_login_exception")
            self.log.exception("[megafile] 로그인 예외")
            return False

    def goto_write(self) -> bool:
        d = self.driver
        try:
            d.get(WRITE_URL)
            self.wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "body#writebody, form[name='input_form']")))
            return True
        except Exception:
            save_debug(d, "megafile_debug_write_page")
            self.log.info("[megafile] 작성 페이지 진입 실패")
            return False

    def set_category(self, main_text: str, sub_text: str | None) -> bool:
        d = self.driver
        try:
            self.wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "select#category, select[name='category']")))
            d.execute_script("""
                function selByText(sel, t){
                    t = (t||'').trim();
                    for (var i=0;i<sel.options.length;i++){
                        if(sel.options[i].text.trim()===t){ sel.selectedIndex=i; sel.dispatchEvent(new Event('change',{bubbles:true})); return true; }
                    }
                    return false;
                }
                var cat = document.querySelector("select#category, select[name='category']");
                window.__cat_ok = cat ? selByText(cat, arguments[0]) : false;
            """, main_text)
            time.sleep(0.5)
            if sub_text:
                for _ in range(10):
                    ok = d.execute_script("""
                        var sub = document.querySelector("select#subcategory, select[name='subcategory']");
                        if(!sub || sub.options.length===0){ return false; }
                        function selByText(sel, t){
                            t = (t||'').trim();
                            for (var i=0;i<sel.options.length;i++){
                                if(sel.options[i].text.trim()===t){ sel.selectedIndex=i; sel.dispatchEvent(new Event('change',{bubbles:true})); return true; }
                            }
                            return false;
                        }
                        return selByText(sub, arguments[0]);
                    """, sub_text)
                    if ok: break
                    time.sleep(0.5)
            return True
        except Exception:
            save_debug(d, "megafile_debug_set_category")
            return False

    def set_title_content(self, title: str, content: str) -> bool:
        d = self.driver
        try:
            self.wait.until(EC.presence_of_element_located((By.NAME, "title")))
            d.execute_script("""
                var f = document.forms['input_form'] || document.querySelector('form[name=input_form]');
                if(!f){ return false; }
                if(f.title){ f.title.value = arguments[0]; f.title.dispatchEvent(new Event('input',{bubbles:true})); }
                if(f.content){ f.content.value = arguments[1]; f.content.dispatchEvent(new Event('input',{bubbles:true})); }
                try{
                    if (window.oEditors && oEditors.getById && oEditors.getById["content"]) {
                        oEditors.getById["content"].exec("PASTE_HTML", [arguments[1]]);
                        oEditors.getById["content"].exec("UPDATE_IR_FIELD", []);
                    }
                }catch(e){}
                return true;
            """, title, content)
            return True
        except Exception:
            save_debug(d, "megafile_debug_set_title_content")
            return False

    def click_site_file_button(self) -> bool:
        d = self.driver
        try:
            btn = self.wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "#btnSelect, button#btnSelect, input#btnSelect")))
            d.execute_script("arguments[0].click();", btn)
            return True
        except Exception:
            save_debug(d, "megafile_debug_click_file_button")
            return False

    def validate_only(self) -> bool:
        d = self.driver
        try:
            d.execute_script("if (typeof check_form === 'function'){ check_form(); }")
            return True
        except Exception:
            save_debug(d, "megafile_debug_validate_only")
            return False
