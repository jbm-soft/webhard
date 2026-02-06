from __future__ import annotations
import tkinter as tk
from tkinter import ttk, messagebox
from threading import Thread
import yaml
from pathlib import Path
from ..core.driver import make_driver
from ..adapters.megafile import MegafileBot
from ..adapters.generic_login import GenericLoginBot
from ..common.logger import get_logger

SITES = [
    ("megafile", "메가파일", "https://www.megafile.co.kr/index.php"),
    ("smartfile", "스마트파일", "http://smartfile.co.kr"),
    ("bigfile", "빅파일", "http://www.bigfile.co.kr"),
    ("filecity", "파일시티", "https://www.filecity.co.kr"),
    ("me2disk", "미투디스크", "http://me2disk.com"),
    ("filejo", "파일조", "http://www.filejo.com"),
    ("sharebox", "쉐어박스", "http://sharebox.co.kr"),
    ("filesun", "파일썬", "http://www.filesun.com"),
    ("filecast", "파일캐스트", "https://filecast.co.kr/"),
    ("filemong", "파일몽", "https://filemong.com/"),
    ("filestar", "파일스타", "https://filestar.co.kr/"),
    ("ssadafile", "싸다파일", "https://ssadafile.com/"),
    ("yesfile", "예스파일", "https://www.yesfile.com/"),
]

def load_accounts():
    path = Path("./config/accounts.yml")
    if path.exists():
        with path.open("r", encoding="utf-8") as f:
            return yaml.safe_load(f) or {}
    return {}

def save_accounts(data):
    path = Path("./config/accounts.yml")
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        yaml.safe_dump(data, f, allow_unicode=True, sort_keys=False)

class MultiSiteGUI:
    def __init__(self):
        self.log = get_logger("multisite.gui")
        self.root = tk.Tk()
        self.root.title("웹하드 멀티 로그인/작성 테스트")
        self.root.geometry("1040x700")

        self.driver = None
        self.accounts = load_accounts()

        top = ttk.Frame(self.root, padding=12); top.pack(fill="x")
        self.headless = tk.BooleanVar(value=False)
        ttk.Checkbutton(top, text="헤드리스(창 숨김)", variable=self.headless).pack(side="left", padx=(0,8))
        ttk.Button(top, text="브라우저 시작", command=self.ensure_driver).pack(side="left")
        ttk.Button(top, text="브라우저 종료", command=self.quit_driver).pack(side="left", padx=(6,0))

        center = ttk.Frame(self.root, padding=(12,0,12,12)); center.pack(fill="both", expand=True)

        columns = ("site","name","url","status")
        self.tree = ttk.Treeview(center, columns=columns, show="headings", height=15, selectmode="extended")
        for c, w in zip(columns, (120,140,520,200)):
            self.tree.heading(c, text=c.upper())
            self.tree.column(c, width=w, anchor="w")
        self.tree.grid(row=0, column=0, sticky="nsew")
        center.grid_rowconfigure(0, weight=1)
        center.grid_columnconfigure(0, weight=1)

        for key, nm, url in SITES:
            self.tree.insert("", "end", iid=key, values=(key, nm, url, "대기"))

        right = ttk.Frame(center, padding=(12,0,0,0)); right.grid(row=0, column=1, sticky="ns")

        self.uid_var = tk.StringVar()
        self.pw_var = tk.StringVar()

        ttk.Label(right, text="선택 사이트 계정").pack(anchor="w")
        row = ttk.Frame(right); row.pack(fill="x", pady=2)
        ttk.Label(row, text="ID/Email", width=12).pack(side="left")
        ttk.Entry(row, textvariable=self.uid_var, width=28).pack(side="left")

        row2 = ttk.Frame(right); row2.pack(fill="x", pady=2)
        ttk.Label(row2, text="Password", width=12).pack(side="left")
        ttk.Entry(row2, textvariable=self.pw_var, width=28, show="•").pack(side="left")

        ttk.Button(right, text="계정 불러오기", command=self.load_selected_account).pack(fill="x", pady=(6,2))
        ttk.Button(right, text="계정 저장하기", command=self.save_selected_account).pack(fill="x", pady=2)

        ttk.Separator(right).pack(fill="x", pady=8)
        ttk.Button(right, text="사이트 열기", command=self._wrap(self.open_selected)).pack(fill="x", pady=2)
        ttk.Button(right, text="로그인", command=self._wrap(self.login_selected)).pack(fill="x", pady=2)
        ttk.Button(right, text="(메가파일) 작성페이지", command=self._wrap(self.megafile_write)).pack(fill="x", pady=2)
        ttk.Button(right, text="(메가파일) 제목/내용 주입", command=self._wrap(self.megafile_inject)).pack(fill="x", pady=2)

        ttk.Separator(right).pack(fill="x", pady=8)
        ttk.Label(right, text="제목").pack(anchor="w")
        self.title_var = tk.StringVar(value="샘플 업로드 제목")
        ttk.Entry(right, textvariable=self.title_var, width=34).pack()

        ttk.Label(right, text="내용").pack(anchor="w", pady=(6,0))
        self.content = tk.Text(right, width=34, height=6)
        self.content.insert("1.0", "샘플 본문입니다. 사진/파일 첨부는 각 사이트 런처/업로더 정책을 따릅니다.")
        self.content.pack()

        bar = ttk.Frame(self.root); bar.pack(fill="x")
        self.status = tk.StringVar(value="준비됨")
        ttk.Label(bar, textvariable=self.status, anchor="w").pack(fill="x", padx=12, pady=6)

        self.tree.selection_set("megafile")
        self.load_selected_account()
        self.log.info("UI 준비 완료")

    def _wrap(self, fn):
        def run():
            Thread(target=self._t, args=(fn,), daemon=True).start()
        return run

    def _t(self, fn):
        try:
            self.set_status("작업 중...")
            fn()
        except Exception as e:
            self.set_status(f"오류: {e}")
            import traceback; traceback.print_exc()
            messagebox.showerror("오류", str(e))
        finally:
            self.set_status("대기")

    def set_status(self, msg): self.status.set(msg)

    def ensure_driver(self):
        if self.driver: return
        self.driver = make_driver(headless=self.headless.get(), user_data_dir=None)
        self.set_status("브라우저 준비")

    def quit_driver(self):
        if self.driver:
            try: self.driver.quit()
            except Exception: pass
        self.driver = None
        self.set_status("브라우저 종료")

    def _selected(self):
        sel = self.tree.selection()
        return list(sel) or ["megafile"]

    def load_selected_account(self):
        sel = self._selected()[0]
        data = self._accounts().get(sel) or {}
        self.uid_var.set(data.get("username",""))
        self.pw_var.set(data.get("password",""))

    def save_selected_account(self):
        sel = self._selected()[0]
        accs = self._accounts()
        accs.setdefault(sel, {})
        accs[sel]["username"] = self.uid_var.get()
        accs[sel]["password"] = self.pw_var.get()
        self._save_accounts(accs)
        messagebox.showinfo("저장", "계정 저장 완료")

    def _accounts(self):
        return load_accounts()

    def _save_accounts(self, data):
        save_accounts(data)

    def open_selected(self):
        self.ensure_driver()
        for key in self._selected():
            url = [u for (k,_,u) in SITES if k==key][0]
            if key=="megafile":
                bot = MegafileBot(self.driver)
                bot.open_home()
            else:
                bot = GenericLoginBot(self.driver)
                bot.open_site(url)
            self.tree.set(key, "status", "열기 OK")
        self.set_status("사이트 열기: 완료")

    def login_selected(self):
        self.ensure_driver()
        uid, pw = self.uid_var.get(), self.pw_var.get()
        for key in self._selected():
            if key=="megafile":
                bot = MegafileBot(self.driver)
                ok = bot.login(uid, pw)
            else:
                url = [u for (k,_,u) in SITES if k==key][0]
                bot = GenericLoginBot(self.driver); bot.open_site(url)
                ok = bot.login(uid, pw)
            self.tree.set(key, "status", "로그인 OK" if ok else "로그인 실패")
        self.set_status("로그인 처리 완료")

    def megafile_write(self):
        self.ensure_driver()
        bot = MegafileBot(self.driver)
        ok = bot.goto_write()
        self.set_status("작성 페이지 이동: " + ("성공" if ok else "실패"))

    def megafile_inject(self):
        self.ensure_driver()
        bot = MegafileBot(self.driver)
        title = self.title_var.get()
        content = self.content.get("1.0", "end").strip()
        ok1 = bot.set_title_content(title, content)
        self.set_status("제목/내용: " + ("성공" if ok1 else "실패"))

def launch_gui():
    app = MultiSiteGUI()
    app.root.mainloop()

if __name__ == "__main__":
    launch_gui()
