# -*- coding: utf-8 -*-
from typing import List, Optional
from dataclasses import dataclass
from PySide6.QtCore import QThread, Signal

# 어댑터 맵
try:
    from uploader.adapters.bigfile import BigfileAdapter
except ImportError:
    # 파일 실행(.py) 모드 대비
    from adapters.bigfile import BigfileAdapter

ADAPTERS = {
    "bigfile": BigfileAdapter,
    # 이후: "megafile": MegafileAdapter, ...
}

@dataclass
class UploadJob:
    site_code: str
    file_paths: List[str]
    delay_sec: int = 0

class UploaderWorker(QThread):
    log = Signal(str)
    error = Signal(str)
    done_one_site = Signal(str)

    def __init__(self, jobs: List[UploadJob], username: Optional[str] = None, password: Optional[str] = None):
        super().__init__()
        self.jobs = jobs
        self.username = username
        self.password = password

    def run(self):
        self.log.emit("자동화 시작")
        try:
            from playwright.sync_api import sync_playwright
            with sync_playwright() as p:
                browser = p.chromium.launch(headless=False)
                context = browser.new_context()

                for job in self.jobs:
                    site = job.site_code
                    adapter_cls = ADAPTERS.get(site)
                    if not adapter_cls:
                        self.error.emit(f"[{site}] 어댑터 없음 → 건너뜀")
                        continue

                    adapter = adapter_cls(context, logger=self.log.emit)

                    # 계정 정보: 우선 파라미터, 없으면 어댑터 기본값
                    uid = self.username or adapter.default_username
                    pw  = self.password or adapter.default_password
                    if not (uid and pw):
                        self.error.emit(f"[{site}] 계정 정보 없음")
                        continue

                    self.log.emit(f"[{site}] 로그인 시도")
                    if not adapter.login(uid, pw):
                        self.error.emit(f"[{site}] 로그인 실패 — 계정/셀렉터 확인")
                        continue
                    self.log.emit(f"[{site}] 로그인 성공")

                    for f in job.file_paths:
                        ok = adapter.upload_file(f)
                        if ok:
                            self.log.emit(f"[{site}] 업로드 완료: {f}")
                        else:
                            self.error.emit(f"[{site}] 업로드 실패: {f}")
                        if job.delay_sec > 0:
                            import time
                            time.sleep(job.delay_sec)

                    self.done_one_site.emit(site)

                context.close()
                browser.close()
        except Exception as e:
            self.error.emit(f"자동화 예외: {e}")
        finally:
            self.log.emit("자동화 종료")
