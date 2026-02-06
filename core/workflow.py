
from dataclasses import dataclass
from typing import Optional, Dict, Any, List
import time, logging
from selenium.webdriver.common.by import By
from .login_strategies import do_login

@dataclass
class StepResult:
    name: str
    ok: bool
    detail: str = ""
    url: Optional[str] = None

class Workflow:
    def __init__(self, driver, logger: logging.Logger):
        self.d = driver
        self.logger = logger

    def visit(self, url: str) -> StepResult:
        try:
            self.d.get(url); time.sleep(0.5)
            return StepResult("사이트 접속", True, url=self.d.current_url)
        except Exception as e:
            return StepResult("사이트 접속", False, detail=str(e))

    def login(self, site_cfg, user: str, pw: str) -> StepResult:
        res = do_login(self.d, site_cfg.url, user, pw, site_cfg, self.logger)
        return StepResult("로그인", res.ok, res.detail, res.url_after)

    def goto_upload(self, selectors: List[str]) -> StepResult:
        if not selectors:
            return StepResult("업로드 페이지 이동", False, "selectors.upload_link 비어있음")
        for sel in selectors:
            try:
                el = self.d.find_element(By.XPATH, sel) if sel.strip().startswith("//") else self.d.find_element(By.CSS_SELECTOR, sel)
                el.click(); time.sleep(0.5)
                return StepResult("업로드 페이지 이동", True, url=self.d.current_url)
            except Exception as e:
                self.logger.debug(f"goto_upload fail: {e}")
                continue
        return StepResult("업로드 페이지 이동", False, "모든 upload_link 시도 실패")

    def fill_upload_form(self, form_cfg: Dict[str, Any], payload: Dict[str, Any]) -> StepResult:
        try:
            def set_val(selector, value):
                if not selector or value is None: return
                el = self.d.find_element(By.XPATH, selector) if selector.strip().startswith("//") else self.d.find_element(By.CSS_SELECTOR, selector)
                tag = el.tag_name.lower()
                if tag in ("input","textarea"): el.clear(); el.send_keys(str(value))
                else: el.click()

            set_val(form_cfg.get("title"), payload.get("title"))
            set_val(form_cfg.get("content"), payload.get("content"))
            # upload file/image
            file_sel = form_cfg.get("file"); image_sel = form_cfg.get("image")
            if file_sel and payload.get("file_path"):
                (self.d.find_element(By.XPATH, file_sel) if file_sel.strip().startswith("//") else self.d.find_element(By.CSS_SELECTOR, file_sel)).send_keys(payload["file_path"])
            if image_sel and payload.get("image_path"):
                (self.d.find_element(By.XPATH, image_sel) if image_sel.strip().startswith("//") else self.d.find_element(By.CSS_SELECTOR, image_sel)).send_keys(payload["image_path"])
            set_val(form_cfg.get("category_main"), payload.get("category_main"))
            set_val(form_cfg.get("category_sub"), payload.get("category_sub"))
            return StepResult("업로드 폼 채우기(미제출)", True, "필드 채움 완료")
        except Exception as e:
            return StepResult("업로드 폼 채우기(미제출)", False, str(e))
