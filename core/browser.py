from __future__ import annotations
from dataclasses import dataclass
from typing import Optional, Callable
import traceback, platform

from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager

@dataclass
class DriverSettings:
    chrome_path: Optional[str] = None
    driver_path: Optional[str] = None
    headless: bool = False
    window_size: str = "1280,900"

class DriverError(Exception):
    pass

class DriverManager:
    def __init__(self, settings: DriverSettings, logger: Optional[Callable[[str], None]]=print):
        self.settings = settings
        self.logger = logger or (lambda *_: None)
        self.driver = None

    def ensure(self):
        if self.driver:
            try:
                self.driver.current_url  # poke
                return self.driver
            except Exception:
                try:
                    self.driver.quit()
                except Exception:
                    pass
                self.driver = None

        opt = Options()
        if self.settings.chrome_path:
            opt.binary_location = self.settings.chrome_path
        if self.settings.headless:
            opt.add_argument("--headless=new")
        opt.add_argument("--disable-gpu")
        opt.add_argument("--no-sandbox")
        opt.add_argument("--disable-dev-shm-usage")
        if self.settings.window_size:
            opt.add_argument(f"--window-size={self.settings.window_size}")

        # Try explicit driver path first
        try_order = []
        if self.settings.driver_path:
            try_order.append(("user_path", self.settings.driver_path))
        try_order.append(("wdm", None))  # webdriver-manager fallback

        last_err = None
        for mode, path in try_order:
            try:
                if mode == "user_path":
                    service = Service(path)
                else:
                    auto_path = ChromeDriverManager().install()
                    service = Service(auto_path)
                self.logger(f"[Driver] Starting ChromeDriver mode={mode} ...")
                drv = webdriver.Chrome(service=service, options=opt)
                self.driver = drv
                return self.driver
            except OSError as e:
                # WinError 193: not a valid Win32 application (bitness mismatch)
                if getattr(e, 'winerror', None) == 193:
                    arch = platform.architecture()[0]
                    self.logger("❌ WinError 193: 드라이버/브라우저 비트수 불일치로 보입니다.")
                    self.logger(f"   현재 파이썬/OS 아키텍처: {arch}")
                    self.logger("   해결: 1) 크롬 64비트 + 64비트 드라이버 사용  2) 설정B에서 경로를 직접 지정")
                last_err = e
                self.logger(f"[Driver-OS] {e}")
                self.logger(traceback.format_exc())
            except Exception as e:
                last_err = e
                self.logger(f"[Driver] {e}")
                self.logger(traceback.format_exc())

        raise DriverError(f"ChromeDriver 초기화 실패: {last_err}")
