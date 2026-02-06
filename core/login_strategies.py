
from dataclasses import dataclass
from typing import Optional, List
import time, logging

from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import NoSuchElementException

@dataclass
class LoginResult:
    ok: bool
    detail: str = ""
    url_after: Optional[str] = None
    used_iframe: Optional[str] = None
    used_window: Optional[str] = None
    strategy: Optional[str] = None

def _find_first(drv, selectors: List[str]):
    for sel in selectors:
        try:
            if sel.strip().startswith("//"):
                return drv.find_element(By.XPATH, sel), sel
            return drv.find_element(By.CSS_SELECTOR, sel), sel
        except Exception:
            continue
    raise NoSuchElementException("No selector matched")

def _heuristic_input_pair(drv):
    u = None; p = None
    for el in drv.find_elements(By.CSS_SELECTOR, "input,textarea"):
        t = (el.get_attribute("type") or "").lower()
        name = (el.get_attribute("name") or "").lower()
        _id = (el.get_attribute("id") or "").lower()
        if not u and (t in ("text","email","tel","") or "user" in name or "email" in name or "id" in name or "login" in name or "account" in name):
            u = el
        if not p and (t == "password" or "pw" in name or "pwd" in name or "password" in _id):
            p = el
        if u and p: break
    return u, p

def _scan_iframes(drv, logger: logging.Logger):
    frames = drv.find_elements(By.TAG_NAME, "iframe")
    for fr in frames:
        try:
            drv.switch_to.default_content(); drv.switch_to.frame(fr)
            u,p = _heuristic_input_pair(drv)
            if u or p: return fr, u, p
        except Exception as e:
            logger.debug(f"iframe scan error: {e}")
            continue
    drv.switch_to.default_content()
    return None, None, None

def _submit_click(drv, selectors: List[str], logger: logging.Logger):
    before = drv.window_handles
    for sel in selectors:
        try:
            btn = drv.find_element(By.XPATH, sel) if sel.strip().startswith("//") else drv.find_element(By.CSS_SELECTOR, sel)
            btn.click(); time.sleep(0.5)
            after = drv.window_handles
            if len(after) > len(before): drv.switch_to.window(after[-1])
            return True
        except Exception as e:
            logger.debug(f"submit click fail: {e}")
    return False

def _submit_form(drv, pwd_el):
    try:
        drv.execute_script("arguments[0].form && arguments[0].form.submit();", pwd_el); time.sleep(0.3); return True
    except Exception: return False

def _submit_enter(pwd_el):
    try:
        pwd_el.click(); pwd_el.send_keys(Keys.ENTER); time.sleep(0.3); return True
    except Exception: return False

def do_login(drv, url, user, pw, cfg, logger: logging.Logger, explicit_wait: int = 8) -> LoginResult:  # 10초 -> 8초로 단축
    drv.get(url); wait = WebDriverWait(drv, explicit_wait)

    if cfg.selectors.login_link:
        _ = _submit_click(drv, cfg.selectors.login_link, logger)

    def locate():
        u = p = None
        if cfg.selectors.username:
            try: u,_ = _find_first(drv, cfg.selectors.username)
            except Exception: pass
        if cfg.selectors.password:
            try: p,_ = _find_first(drv, cfg.selectors.password)
            except Exception: pass
        if not (u and p):
            uh, ph = _heuristic_input_pair(drv); u = u or uh; p = p or ph
        if not (u and p):
            fr,u2,p2 = _scan_iframes(drv, logger)
            if u2 or p2: return u2,p2,fr
            return None,None,None
        return u,p,None

    u_el, p_el, frame = locate()
    used_iframe = None
    if frame: used_iframe = frame.get_attribute("id") or frame.get_attribute("name") or "index"
    if not (u_el and p_el): return LoginResult(False, "입력칸 탐지 실패")

    try:
        u_el.clear(); u_el.send_keys(user); p_el.clear(); p_el.send_keys(pw)
    except Exception as e:
        return LoginResult(False, f"입력 실패: {e}")

    used_strategy = None
    for stg in (cfg.submit_strategy or ["click","form_submit","enter"]):
        if stg=="click" and cfg.selectors.submit and _submit_click(drv, cfg.selectors.submit, logger): used_strategy="click"; break
        if stg=="form_submit" and _submit_form(drv, p_el): used_strategy="form_submit"; break
        if stg=="enter" and _submit_enter(p_el): used_strategy="enter"; break
    if not used_strategy: return LoginResult(False, "제출 실패(전략 소진)")

    time.sleep(0.3)  # 0.5초 -> 0.3초로 단축

    if cfg.verify.success:
        for sel in cfg.verify.success:
            try:
                drv.find_element(By.XPATH, sel) if sel.strip().startswith("//") else drv.find_element(By.CSS_SELECTOR, sel)
                return LoginResult(True, "성공 요소 확인", drv.current_url, used_iframe, drv.current_window_handle, used_strategy)
            except Exception: continue
        return LoginResult(False, "성공 지표 없음", drv.current_url, used_iframe, drv.current_window_handle, used_strategy)
    else:
        try: drv.find_element(By.CSS_SELECTOR, "input[type='password']"); still=True
        except Exception: still=False
        if not still: return LoginResult(True, "비번 입력칸 사라짐(성공 추정)", drv.current_url, used_iframe, drv.current_window_handle, used_strategy)
        return LoginResult(False, "여전히 로그인 폼", drv.current_url, used_iframe, drv.current_window_handle, used_strategy)
