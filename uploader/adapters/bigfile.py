# -*- coding: utf-8 -*-
import os
from typing import Dict
from playwright.sync_api import TimeoutError as PlaywrightTimeoutError
try:
    from .base import BaseAdapter
except ImportError:
    from base import BaseAdapter

# ⚠️ 실제 사이트의 DOM에 맞게 아래 셀렉터를 수정하세요.
SELECTORS: Dict[str, str] = {
    # 로그인 영역 (예시)
    "login_link": "a[href*='login']",      # 상단 로그인 링크 (없으면 패스)
    "id_input": "input[name='user_id']",
    "pw_input": "input[name='user_pw']",
    "login_btn": "button[type='submit']",
    "login_ok_anchor": "a[href*='logout'], a[href*='mypage']",  # 로그인 성공 판별

    # 업로드 영역 (예시)
    "upload_link": "a[href*='upload']",
    "file_input": "input[type='file']",
    "title_input": "input[name='title']",
    "submit_btn": "button[type='submit']",
}

class BigfileAdapter(BaseAdapter):
    name = "빅파일"
    base_url = "https://www.bigfile.co.kr"
    default_username = "dhong3737"
    default_password = "dhong3737"

    def _goto(self, rel: str = "/"):
        self.page.goto(self.base_url + rel, wait_until="load")

    def login(self, username: str, password: str) -> bool:
        try:
            self._goto("/")
            # 로그인 링크 클릭 (있을 때만)
            try:
                self.page.click(SELECTORS["login_link"], timeout=3000)
            except PlaywrightTimeoutError:
                pass

            self.page.fill(SELECTORS["id_input"], username)
            self.page.fill(SELECTORS["pw_input"], password)
            self.page.click(SELECTORS["login_btn"])

            # 성공 기준: 로그아웃/마이페이지 등
            self.page.wait_for_selector(SELECTORS["login_ok_anchor"], timeout=8000)
            return True
        except Exception as e:
            self.log(f"[빅파일] 로그인 예외: {e}")
            return False

    def upload_file(self, file_path: str) -> bool:
        try:
            if not os.path.exists(file_path):
                self.log(f"[빅파일] 파일 없음: {file_path}")
                return False

            # 업로드 페이지로 이동
            try:
                self.page.click(SELECTORS["upload_link"], timeout=4000)
            except PlaywrightTimeoutError:
                self._goto("/upload")

            # 파일 선택 (OS 대화상자 없이)
            self.page.set_input_files(SELECTORS["file_input"], file_path)

            # 제목 = 파일명
            title = os.path.basename(file_path)
            self.page.fill(SELECTORS["title_input"], title)

            # 제출
            self.page.click(SELECTORS["submit_btn"])

            # TODO: 성공 토스트/리다이렉트/목록 표시 등으로 확정 판정
            self.page.wait_for_timeout(1500)
            return True
        except Exception as e:
            self.log(f"[빅파일] 업로드 예외: {e}")
            return False
