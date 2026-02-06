from selenium import webdriver
from selenium.webdriver.chrome.options import Options

class DriverManager:
    def __init__(self):
        self.driver=None
    def ensure(self):
        if self.driver: return self.driver
        opt=Options()
        opt.add_argument("--disable-logging")
        opt.add_argument("--disable-dev-shm-usage")
        opt.add_argument("--no-sandbox")
        # Selenium Manager가 자동으로 드라이버를 관리합니다.
        self.driver = webdriver.Chrome(options=opt)
        self.driver.set_window_size(1280, 900)
        return self.driver
    def close(self):
        if self.driver:
            try: self.driver.quit()
            except Exception: pass
            self.driver=None
