import time
from selenium.webdriver.common.by import By
from ..common.logger import get_logger
from ..common.utils import dump_debug, wait_alert_and_accept, try_switch_frames, js_set_value

log = get_logger('login')

USER_KEYS = ['loginid','userid','user_id','id','email','username','member_id','mb_id']
PASS_KEYS = ['passwd','password','pass','pw','mb_password']

def _query_many(driver, selectors):
    for css in selectors:
        try:
            el = driver.find_element(By.CSS_SELECTOR, css)
            return el
        except Exception:
            continue
    return None

def _find_user_input(driver, hints=None):
    hints = hints or []
    selectors = []
    for k in (hints + USER_KEYS):
        selectors.extend([
            f"input[name='{k}']",
            f"input[id='{k}']",
            f"input[name*='{k}']",
            f"input[id*='{k}']",
        ])
    selectors.extend(["input[type='text']", "input[type='email']"])
    return _query_many(driver, selectors)

def _find_pass_input(driver, hints=None):
    hints = hints or []
    selectors = []
    for k in (hints + PASS_KEYS):
        selectors.extend([
            f"input[name='{k}']",
            f"input[id='{k}']",
            f"input[name*='{k}']",
            f"input[id*='{k}']",
        ])
    selectors.append("input[type='password']")
    return _query_many(driver, selectors)

def _find_submit(driver, hint_selector=None):
    if hint_selector:
        try:
            return driver.find_element(By.CSS_SELECTOR, hint_selector)
        except Exception:
            pass
    for css in [
        "input[type='submit']",
        "input[type='image']",
        "button[type='submit']",
        "button.loginbt",
        "input.loginbt",
        "a.loginbt",
        "a[href*='login'] img",
        ".btn input[type='image']",
        ".btn a img[alt*='로그인']",
    ]:
        try:
            return driver.find_element(By.CSS_SELECTOR, css)
        except Exception:
            continue
    for t in ['로그인','Sign in','Login','sign in']:
        try:
            return driver.find_element(By.XPATH, f"//*[contains(text(),'{t}')]")
        except Exception:
            continue
    return None

def generic_login(driver, base_url, uid, pw, site_conf=None, timeout=10):
    site_conf = site_conf or {}
    driver.get(base_url)
    time.sleep(1.2)
    try_switch_frames(driver, preferred_names=(site_conf.get('frame_name') or 'main','Main','MAIN'))
    login_open_text = site_conf.get('login_open_text')
    if login_open_text:
        try:
            el = driver.find_element(By.XPATH, f"//*[contains(text(), '{login_open_text}')]")
            driver.execute_script('arguments[0].click();', el)
            time.sleep(0.8)
        except Exception:
            pass
    for fid in [site_conf.get('login_form_id'), 'login_form', 'LoginForm']:
        if not fid: continue
        try:
            driver.execute_script("const f=document.getElementById(arguments[0]); if(f && getComputedStyle(f).display==='none') f.style.display='';", fid)
        except Exception:
            pass
    u = _find_user_input(driver, site_conf.get('user_field_names'))
    p = _find_pass_input(driver, site_conf.get('pass_field_names'))
    if not u or not p:
        dump_debug(driver, 'debug_login_no_fields')
        return False, '입력 필드 탐지 실패'
    js_set_value(driver, u, uid)
    js_set_value(driver, p, pw)
    sub = _find_submit(driver, site_conf.get('submit_selector'))
    if sub:
        try:
            driver.execute_script('arguments[0].click();', sub)
        except Exception:
            try:
                sub.click()
            except Exception:
                pass
    else:
        for fun in ['check_loginform','check_login_form','loginCheck','fnLogin','doLogin']:
            ok = None
            try:
                ok = driver.execute_script(f"if (typeof {fun}==='function') return {fun}(document.forms[0]); return 'no';")
            except Exception:
                pass
            if ok not in (None,'no',False):
                break
        try:
            driver.execute_script('document.forms[0].submit();')
        except Exception:
            pass
    txt = wait_alert_and_accept(driver, timeout=3)
    if txt:
        dump_debug(driver, 'debug_login_alert')
        return False, f'로그인 알럿: {txt}'
    time.sleep(1.0)
    try_switch_frames(driver, preferred_names=(site_conf.get('frame_name') or 'main','Main','MAIN'))
    html = driver.page_source
    if any(w in html for w in site_conf.get('login_success_words', ['로그아웃','logout','마이페이지'])):
        return True, 'OK'
    if 'login' not in html.lower():
        return True, 'OK(form hidden)'
    dump_debug(driver, 'debug_login_still_form')
    return False, '로그인 폼 여전히 노출'
