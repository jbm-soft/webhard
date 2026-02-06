
from pathlib import Path
def save_debug(driver, basename: str):
    try:
        html = driver.page_source
    except Exception:
        html = ""
    try:
        Path(f"{basename}.html").write_text(html, encoding="euc-kr", errors="ignore")
    except Exception:
        Path(f"{basename}.html").write_text(html, encoding="utf-8", errors="ignore")
    try:
        driver.save_screenshot(f"{basename}.png")
    except Exception:
        pass
