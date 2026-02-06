
import time, re
from urllib.parse import urlparse
from selenium.webdriver.common.by import By

def _visible_inputs(driver):
    out=[]
    for e in driver.find_elements(By.CSS_SELECTOR, "input"):
        try:
            if e.is_displayed() and e.is_enabled():
                out.append(e)
        except Exception:
            pass
    return out

def _click_any(driver, candidates):
    for by, sel in candidates:
        try:
            el = driver.find_element(by, sel)
            el.click()
            return True
        except Exception:
            pass
    return False

def _find_username_password(driver):
    text_candidates = []
    pwd_candidates  = []
    for el in _visible_inputs(driver):
        typ = (el.get_attribute("type") or "").lower()
        name = (el.get_attribute("name") or "").lower()
        idv  = (el.get_attribute("id") or "").lower()
        ph   = (el.get_attribute("placeholder") or "").lower()
        if typ in ("text","email") or any(k in name+idv+ph for k in ["id","email","아이디","e-mail","username"]):
            text_candidates.append(el)
        if typ == "password" or any(k in name+idv+ph for k in ["pw","password","비밀번호"]):
            pwd_candidates.append(el)
    return (text_candidates[0] if text_candidates else None, pwd_candidates[0] if pwd_candidates else None)

def _close_unexpected_windows(driver, base_host):
    handles = driver.window_handles
    for h in list(handles):
        driver.switch_to.window(h)
        host = urlparse(driver.current_url).hostname or ""
        if base_host and host and (base_host not in host):
            try:
                driver.close()
            except Exception:
                pass
    if driver.window_handles:
        driver.switch_to.window(driver.window_handles[0])

def try_login(driver, url, uid, pw, log):
    driver.get(url)
    time.sleep(1.5)
    base_host = urlparse(url).hostname or ""
    _close_unexpected_windows(driver, base_host)

    _click_any(driver, [
        (By.LINK_TEXT, "로그인"),
        (By.PARTIAL_LINK_TEXT, "로그인"),
        (By.CSS_SELECTOR, "a[href*='login'], button[id*='login'], button[class*='login']")
    ])
    time.sleep(1.0)

    user_el, pwd_el = _find_username_password(driver)
    if not user_el or not pwd_el:
        log.append("아이디/비밀번호 입력칸 탐색 실패(휴리스틱).")
        return False, "입력칸 없음"

    try: user_el.clear()
    except Exception: pass
    user_el.send_keys(uid)
    try: pwd_el.clear()
    except Exception: pass
    pwd_el.send_keys(pw)

    if not _click_any(driver, [
        (By.CSS_SELECTOR, "button[type='submit']"),
        (By.CSS_SELECTOR, "input[type='submit']"),
        (By.XPATH, "//button[contains(., '로그인')]"),
        (By.XPATH, "//a[contains(., '로그인')]"),
    ]):
        try: pwd_el.submit()
        except Exception: pass

    time.sleep(2.0)
    _close_unexpected_windows(driver, base_host)

    page = driver.page_source
    if re.search(r"로그아웃|마이페이지|내정보|회원정보", page):
        return True, "로그인 성공(휴리스틱)"
    if "captcha" in page.lower() or "자동입력" in page:
        return False, "캡차/자동입력방지 감지"
    return False, "로그인 실패 추정"
