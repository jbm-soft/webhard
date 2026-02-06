
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.common.exceptions import WebDriverException, NoSuchWindowException
import yaml, logging

class DriverManager:
    def __init__(self, settings_path: str, logger: logging.Logger):
        self.settings_path = settings_path
        self.logger = logger
        self.driver = None

    def load_settings(self) -> dict:
        with open(self.settings_path, "r", encoding="utf-8") as f:
            return yaml.safe_load(f)

    def _create_driver(self):
        st = self.load_settings()
        chrome = st.get("chrome", {})
        opts = Options()
        if chrome.get("headless"): opts.add_argument("--headless=new")
        if chrome.get("incognito"): opts.add_argument("--incognito")
        if chrome.get("disable_gpu", True): opts.add_argument("--disable-gpu")
        opts.add_argument("--no-sandbox"); opts.add_argument("--disable-dev-shm-usage")
        if chrome.get("language"): opts.add_argument(f"--lang={chrome['language']}")
        if chrome.get("window_size"): opts.add_argument(f"--window-size={chrome['window_size']}")
        if chrome.get("user_data_dir"): opts.add_argument(f"--user-data-dir={chrome['user_data_dir']}")
        opts.set_capability("pageLoadStrategy", "normal")

        service = Service(ChromeDriverManager().install())
        d = webdriver.Chrome(service=service, options=opts)
        to = st.get("timeouts", {})
        d.set_page_load_timeout(int(to.get("page_load", 30)))
        d.implicitly_wait(int(to.get("implicit", 0)))
        self.logger.info("ChromeDriver started")
        return d

    def ensure_session(self):
        if self.driver is None:
            self.driver = self._create_driver(); return self.driver
        try:
            _ = self.driver.current_window_handle
            return self.driver
        except (NoSuchWindowException, WebDriverException) as e:
            self.logger.warning(f"Driver invalid: {e}. Recreating driver.")
            self.safe_quit()
            self.driver = self._create_driver()
            return self.driver

    def safe_quit(self):
        try:
            if self.driver: self.driver.quit(); self.logger.info("Driver quit")
        except Exception: pass
        finally: self.driver = None
