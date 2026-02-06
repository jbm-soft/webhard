from typing import Dict, List, Callable
from selenium.webdriver.common.by import By
from selenium.common.exceptions import NoSuchElementException, TimeoutException, WebDriverException
import time

def _find_any(driver, selectors: List[str]):
    if not selectors: 
        return None, "no_selectors"
    for css in selectors:
        try:
            el = driver.find_element(By.CSS_SELECTOR, css)
            return el, css
        except NoSuchElementException:
            continue
    return None, "not_found"

def run_workflow_check(driver, site: Dict, logger: Callable[[str], None]) -> Dict:
    result = {"site": site.get("name"), "steps": []}
    url = site.get("url")
    if not url:
        result["steps"].append({"step":"config","ok":False,"msg":"URL 누락"})
        return result

    # 1) 접속
    try:
        driver.get(url)
        time.sleep(1.0)
        result["steps"].append({"step":"접속","ok":True,"msg":url})
    except WebDriverException as e:
        result["steps"].append({"step":"접속","ok":False,"msg":str(e)})
        return result

    sel = site.get("selectors", {})

    # 2) 로그인 폼 탐색
    if sel.get("login_link"):
        el, used = _find_any(driver, sel["login_link"])
        if el:
            try:
                el.click()
                time.sleep(0.8)
                result["steps"].append({"step":"로그인버튼","ok":True,"msg":f"clicked {used}"})
            except Exception as e:
                result["steps"].append({"step":"로그인버튼","ok":False,"msg":f"click fail {used}: {e}"})
        else:
            result["steps"].append({"step":"로그인버튼","ok":False,"msg":"선택자 재점검 필요"})

    for key,label in [("username","아이디 입력칸"),("password","비밀번호 입력칸"),("submit","로그인 제출버튼")]:
        el, used = _find_any(driver, sel.get(key, []))
        result["steps"].append({"step":label,"ok":bool(el),"msg":used})

    # 3) 업로드 필수 필드 존재 점검(페이지 이동 없이 셀렉터만 진단)
    up = site.get("upload", {})
    required = [("title","제목"),("file","파일"),("submit","업로드 제출")]
    for k, label in required:
        css = up.get(k)
        result["steps"].append({"step":f"업로드필드:{label}","ok":bool(css),"msg":css or "누락"})

    # 4) 성공/실패 판정 신호 셀렉터 존재
    vf = site.get("verify", {})
    result["steps"].append({"step":"성공판정","ok":bool(vf.get('success')),"msg":str(vf.get('success'))})
    result["steps"].append({"step":"실패판정","ok":bool(vf.get('failure')),"msg":str(vf.get('failure'))})

    # 집계
    ok_all = all(s["ok"] for s in result["steps"] if s["step"] not in ("로그인버튼",))
    result["ok"] = ok_all
    return result
