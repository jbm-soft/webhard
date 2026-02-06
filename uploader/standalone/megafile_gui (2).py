
import threading
import tkinter as tk
from tkinter import ttk
from uploader.adapters.megafile_selenium import MegafileBot
from uploader.common.logger import get_logger

DEFAULT_ID = "dkfvkrh09"
DEFAULT_PW = "dkfvkrh09"

log = get_logger("megafile.gui")

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Megafile Uploader - Dev Panel")
        self.geometry("780x520")
        self.resizable(False, False)

        style = ttk.Style()
        style.theme_use("clam")

        frm = ttk.Frame(self, padding=12)
        frm.pack(fill="both", expand=True)

        row = 0
        ttk.Label(frm, text="ID").grid(row=row, column=0, sticky="w")
        self.e_id = ttk.Entry(frm, width=30)
        self.e_id.insert(0, DEFAULT_ID)
        self.e_id.grid(row=row, column=1, sticky="w")

        ttk.Label(frm, text="PW").grid(row=row, column=2, sticky="w", padx=(20,0))
        self.e_pw = ttk.Entry(frm, width=30, show="*")
        self.e_pw.insert(0, DEFAULT_PW)
        self.e_pw.grid(row=row, column=3, sticky="w")

        row += 1
        self.btn_open = ttk.Button(frm, text="① 사이트 열기", command=lambda: self._run(self.open_site))
        self.btn_login = ttk.Button(frm, text="② 로그인", command=lambda: self._run(self.login))
        self.btn_write = ttk.Button(frm, text="③ 작성 페이지 이동", command=lambda: self._run(self.goto_write))
        self.btn_open.grid(row=row, column=0, pady=6, sticky="we", columnspan=1)
        self.btn_login.grid(row=row, column=1, pady=6, sticky="we", columnspan=1)
        self.btn_write.grid(row=row, column=2, pady=6, sticky="we", columnspan=2)

        row += 1
        ttk.Label(frm, text="대분류").grid(row=row, column=0, sticky="w")
        self.e_cat = ttk.Entry(frm, width=30); self.e_cat.insert(0, "영화")
        self.e_cat.grid(row=row, column=1, sticky="w")
        ttk.Label(frm, text="소분류").grid(row=row, column=2, sticky="w", padx=(20,0))
        self.e_sub = ttk.Entry(frm, width=30); self.e_sub.insert(0, "한국영화")
        self.e_sub.grid(row=row, column=3, sticky="w")

        row += 1
        self.btn_cat = ttk.Button(frm, text="대/소분류 적용", command=lambda: self._run(self.apply_category))
        self.btn_cat.grid(row=row, column=0, sticky="we", pady=6)

        ttk.Label(frm, text="제목").grid(row=row, column=1, sticky="w")
        self.e_title = ttk.Entry(frm, width=30); self.e_title.insert(0, "테스트 제목")
        self.e_title.grid(row=row, column=2, sticky="we")

        row += 1
        ttk.Label(frm, text="내용").grid(row=row, column=0, sticky="nw")
        self.t_content = tk.Text(frm, width=60, height=6)
        self.t_content.insert("1.0", "테스트 본문입니다.")
        self.t_content.grid(row=row, column=1, columnspan=3, sticky="we")

        row += 1
        self.btn_apply_text = ttk.Button(frm, text="제목/내용 적용", command=lambda: self._run(self.apply_text))
        self.btn_file = ttk.Button(frm, text="파일선택(사이트 버튼)", command=lambda: self._run(self.click_file))
        self.btn_check = ttk.Button(frm, text="검증 실행(check_form)", command=lambda: self._run(self.validate_only))
        self.btn_apply_text.grid(row=row, column=0, pady=6, sticky="we")
        self.btn_file.grid(row=row, column=1, pady=6, sticky="we")
        self.btn_check.grid(row=row, column=2, pady=6, sticky="we")

        row += 1
        self.txt = tk.Text(frm, height=12)
        self.txt.grid(row=row, column=0, columnspan=4, sticky="nsew")
        frm.rowconfigure(row, weight=1)

        log.info("UI 준비 완료")
        self.bot = None

    def _ensure_bot(self):
        if self.bot is None:
            self.bot = MegafileBot(headless=False)

    def _run(self, fn):
        threading.Thread(target=self._t, args=(fn,), daemon=True).start()

    def _t(self, fn):
        try:
            fn()
        except Exception as e:
            self._log(f"[오류] {e!r}")

    def _log(self, s: str):
        self.txt.insert("end", s + "\\n")
        self.txt.see("end")

    def open_site(self):
        self._ensure_bot()
        ok = self.bot.open_site()
        self._log(f"[INFO] 사이트 열기: {'성공' if ok else '실패'}")

    def login(self):
        self._ensure_bot()
        ok = self.bot.login(self.e_id.get().strip(), self.e_pw.get().strip())
        self._log(f"[INFO] 로그인: {'성공' if ok else '실패'}")

    def goto_write(self):
        self._ensure_bot()
        ok = self.bot.goto_write()
        self._log(f"[INFO] 작성 페이지 이동: {'성공' if ok else '실패'}")

    def apply_category(self):
        self._ensure_bot()
        ok = self.bot.set_category(self.e_cat.get(), self.e_sub.get())
        self._log(f"[INFO] 카테고리 적용: {'성공' if ok else '실패'}")

    def apply_text(self):
        self._ensure_bot()
        ok = self.bot.set_title_content(self.e_title.get(), self.t_content.get("1.0","end").strip())
        self._log(f"[INFO] 제목/내용 적용: {'성공' if ok else '실패'}")

    def click_file(self):
        self._ensure_bot()
        ok = self.bot.click_site_file_button()
        self._log(f"[INFO] 파일선택 클릭: {'성공' if ok else '실패'}")

    def validate_only(self):
        self._ensure_bot()
        ok = self.bot.validate_only()
        self._log(f"[INFO] 검증 실행: {'성공' if ok else '실패'}")

def main():
    App().mainloop()

if __name__ == "__main__":
    main()
