from __future__ import annotations
import os, sys, threading, yaml
import tkinter as tk
from tkinter import ttk, messagebox
from tkinter.scrolledtext import ScrolledText
from multisite.core.logger import get_logger
from multisite.core.driver import make_driver
from multisite.sites import get_site_adapter

CONFIG_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "configs")
ACCOUNTS_FILE = os.path.join(CONFIG_DIR, "accounts.local.yaml")
CHECKLIST_FILE = os.path.join(CONFIG_DIR, "sites_checklist.yaml")

def _load_yaml(path, default):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return yaml.safe_load(f) or default
    except FileNotFoundError:
        return default

def _save_yaml(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        yaml.safe_dump(data, f, allow_unicode=True, sort_keys=False)

class LoginLabApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Webhard Multisite Login Lab")
        self.log = get_logger("loginlab")
        self.driver = None
        self.adapter = None

        # configs
        self.accounts = _load_yaml(ACCOUNTS_FILE, {})
        self.checklist = _load_yaml(CHECKLIST_FILE, {})

        # left controls
        left = ttk.Frame(root, padding=10)
        left.grid(row=0, column=0, sticky="nsew")
        right = ttk.Frame(root, padding=10)
        right.grid(row=0, column=1, sticky="nsew")

        root.columnconfigure(0, weight=0)
        root.columnconfigure(1, weight=1)
        root.rowconfigure(0, weight=1)

        # site picker
        ttk.Label(left, text="사이트").grid(row=0, column=0, sticky="w")
        self.site_var = tk.StringVar(value="megafile")
        self.cbo = ttk.Combobox(left, textvariable=self.site_var, values=["megafile"], state="readonly", width=20)
        self.cbo.grid(row=0, column=1, sticky="we")
        self.cbo.bind("<<ComboboxSelected>>", lambda e: self._load_account_to_ui())

        # id/pw
        ttk.Label(left, text="ID").grid(row=1, column=0, sticky="w")
        self.id_var = tk.StringVar()
        ttk.Entry(left, textvariable=self.id_var, width=24).grid(row=1, column=1, sticky="we")

        ttk.Label(left, text="PW").grid(row=2, column=0, sticky="w")
        self.pw_var = tk.StringVar()
        ttk.Entry(left, textvariable=self.pw_var, show="*", width=24).grid(row=2, column=1, sticky="we")

        # headless/profile
        self.headless_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(left, text="Headless", variable=self.headless_var).grid(row=3, column=0, sticky="w")
        self.profile_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(left, text="세션 프로필 유지(./chrome_profile)", variable=self.profile_var).grid(row=3, column=1, sticky="w")

        # buttons
        ttk.Button(left, text="계정 저장", command=self._save_account).grid(row=4, column=0, sticky="we", pady=(8,2))
        ttk.Button(left, text="사이트 열기", command=lambda: self._run(self._open_site)).grid(row=4, column=1, sticky="we", pady=(8,2))
        ttk.Button(left, text="로그인", command=lambda: self._run(self._login)).grid(row=5, column=0, sticky="we")
        ttk.Button(left, text="작성페이지 이동", command=lambda: self._run(self._goto_write)).grid(row=5, column=1, sticky="we")

        # checklist on right
        right.rowconfigure(2, weight=1)
        ttk.Label(right, text="체크리스트 / 메모").grid(row=0, column=0, sticky="w")
        self.memo = ScrolledText(right, width=80, height=24)
        self.memo.grid(row=2, column=0, sticky="nsew", pady=(4,4))

        save_bar = ttk.Frame(right)
        save_bar.grid(row=3, column=0, sticky="we")
        ttk.Button(save_bar, text="체크리스트 불러오기", command=self._load_checklist).pack(side="left")
        ttk.Button(save_bar, text="현재 사이트 체크리스트 저장", command=self._save_checklist).pack(side="left")

        # log
        ttk.Label(right, text="로그").grid(row=4, column=0, sticky="w")
        self.console = ScrolledText(right, width=100, height=10)
        self.console.grid(row=5, column=0, sticky="nsew")
        right.rowconfigure(5, weight=0)

        # init
        self._load_account_to_ui()
        self._append_log("[INFO] UI 준비 완료")

    def _append_log(self, msg: str):
        self.console.insert("end", msg + "\n")
        self.console.see("end")
        self.log.info(msg)

    def _run(self, fn):
        threading.Thread(target=lambda: self._safe_exec(fn), daemon=True).start()

    def _safe_exec(self, fn):
        try:
            fn()
        except Exception as e:
            self._append_log(f"[ERROR] 예외: {e}")

    def _ensure_driver(self):
        if self.driver:
            return
        profile = "./chrome_profile" if self.profile_var.get() else None
        self.driver = make_driver(headless=self.headless_var.get(), user_data_dir=profile)

    def _ensure_adapter(self):
        site = self.site_var.get()
        Adapter = get_site_adapter(site)
        if not Adapter:
            raise RuntimeError(f"어댑터 없음: {site}")
        if not self.driver:
            self._ensure_driver()
        self.adapter = Adapter(self.driver, self.log)

    def _open_site(self):
        self._ensure_adapter()
        ok = self.adapter.open_site()
        self._append_log(f"[INFO] 사이트 열기: {'성공' if ok else '실패'}")

    def _login(self):
        self._ensure_adapter()
        uid, pw = self.id_var.get().strip(), self.pw_var.get().strip()
        ok = self.adapter.login(uid, pw)
        self._append_log(f"[INFO] 로그인: {'성공' if ok else '실패'}")

    def _goto_write(self):
        self._ensure_adapter()
        ok = self.adapter.goto_write()
        self._append_log(f"[INFO] 작성 페이지 이동: {'성공' if ok else '실패'}")

    # accounts
    def _load_account_to_ui(self):
        site = self.site_var.get()
        acc = self.accounts.get(site) or {}
        self.id_var.set(acc.get("id",""))
        self.pw_var.set(acc.get("pw",""))

        # checklist memo
        memo = (self.checklist.get(site) or {}).get("memo","")
        self.memo.delete("1.0", "end")
        self.memo.insert("1.0", memo)

    def _save_account(self):
        site = self.site_var.get()
        self.accounts[site] = {"id": self.id_var.get(), "pw": self.pw_var.get()}
        _save_yaml(ACCOUNTS_FILE, self.accounts)
        self._append_log("[INFO] 계정 저장 완료")

    def _load_checklist(self):
        self.checklist = _load_yaml(CHECKLIST_FILE, self.checklist)
        self._append_log("[INFO] 체크리스트 불러오기 완료")

    def _save_checklist(self):
        site = self.site_var.get()
        self.checklist.setdefault(site, {})
        self.checklist[site]["memo"] = self.memo.get("1.0","end").strip()
        _save_yaml(CHECKLIST_FILE, self.checklist)
        self._append_log("[INFO] 체크리스트 저장 완료")

def launch_gui():
    root = tk.Tk()
    # use ttk theme
    style = ttk.Style()
    try:
        style.theme_use("clam")
    except tk.TclError:
        pass
    app = LoginLabApp(root)
    root.geometry("1100x720")
    root.mainloop()
