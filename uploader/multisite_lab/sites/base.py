
import os, time
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from ..core.logger import get_logger

class SiteAdapter:
    BASE_URL = ""
    NAME = "base"

    def __init__(self, driver):
        self.d = driver
        self.log = get_logger(f"{self.NAME}.bot")

    def debug_dump(self, prefix="debug"):
        html = self.d.page_source
        with open(f"{prefix}.html", "w", encoding="utf-8", errors="ignore") as f:
            f.write(html)
        try:
            self.d.save_screenshot(f"{prefix}.png")
        except Exception:
            pass
        self.log.info("[%s] 디버그 저장: %s, %s", self.NAME, f"{prefix}.html", f"{prefix}.png")

    def open_home(self):
        raise NotImplementedError

    def login(self, uid, pw):
        raise NotImplementedError

    def go_write(self):
        raise NotImplementedError

    def set_category(self, parent_value, child_value):
        raise NotImplementedError

    def set_title_content(self, title, content_html):
        raise NotImplementedError
