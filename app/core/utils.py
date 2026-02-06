from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.by import By
import pathlib

def wait_for(driver, cond, timeout=15):
    return WebDriverWait(driver, timeout).until(cond)

def safe_click_js(driver, element):
    driver.execute_script("arguments[0].click();", element)

def dump_debug(driver, prefix="debug"):
    d = pathlib.Path("debug_dumps"); d.mkdir(exist_ok=True)
    html_path = d / f"{prefix}.html"
    png_path  = d / f"{prefix}.png"
    try:
        html_path.write_text(driver.page_source, encoding="utf-8", errors="ignore")
    except Exception:
        pass
    try:
        driver.save_screenshot(str(png_path))
    except Exception:
        pass
    return str(html_path), str(png_path)

def accept_alert_if_any(driver, timeout=1):
    try:
        WebDriverWait(driver, timeout).until(EC.alert_is_present())
        a = driver.switch_to.alert
        txt = a.text
        a.accept()
        return txt
    except Exception:
        return None

def in_iframe(driver, name_or_id):
    driver.switch_to.default_content()
    try:
        driver.switch_to.frame(name_or_id)
        return True
    except Exception:
        try:
            driver.switch_to.frame(0)
            return True
        except Exception:
            return False

def js_set_value(driver, selector, value, frame=None):
    if frame is not None:
        in_iframe(driver, frame)
    driver.execute_script("var el = document.querySelector(arguments[0]); if(el){el.value = arguments[1];}", selector, value)

def find_any(driver, selectors, by=By.CSS_SELECTOR):
    for sel in selectors:
        try:
            el = driver.find_element(by, sel) if by != By.CSS_SELECTOR else driver.find_element(by, sel)
            return el
        except Exception:
            continue
    return None
