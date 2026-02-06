
import os
from selenium import webdriver
from selenium.webdriver.chrome.service import Service as ChromeService
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager

def make_driver(user_data_dir="./chrome_profile", headless=False):
    opts = Options()
    if user_data_dir:
        abs_dir = os.path.abspath(user_data_dir)
        os.makedirs(abs_dir, exist_ok=True)
        opts.add_argument(f"--user-data-dir={abs_dir}")
    opts.add_argument("--disable-blink-features=AutomationControlled")
    opts.add_argument("--start-maximized")
    if headless:
        opts.add_argument("--headless=new")
        opts.add_argument("--window-size=1600,1000")
    service = ChromeService(ChromeDriverManager().install())
    drv = webdriver.Chrome(service=service, options=opts)
    drv.set_page_load_timeout(60)
    return drv
