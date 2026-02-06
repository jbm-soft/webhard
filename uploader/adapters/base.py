from __future__ import annotations
import time
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webdriver import WebDriver
from ..common.logger import get_logger
from ..common.utils import dump_page, accept_any_alert

class BaseBot:
    def __init__(self, driver: WebDriver):
        self.d = driver
        self.log = get_logger("megafile.bot")
        self.wait = WebDriverWait(self.d, 12)

    def open(self, url: str):
        self.d.get(url)
        time.sleep(0.6)

    def dump(self, prefix: str):
        return dump_page(self.d, prefix)

    def handle_alerts(self):
        txt = accept_any_alert(self.d)
        if txt:
            self.log.error("[alert] %s", txt)
        return txt
