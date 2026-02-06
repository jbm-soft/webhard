
import os, sys, json, threading, traceback, yaml
import tkinter as tk
from tkinter import ttk, messagebox
from .core.driver import make_driver
from .core.logger import get_logger
from .sites import SITE_REGISTRY

LOG = get_logger("multisite.gui")

ACCOUNTS_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "configs", "accounts.local.yaml")
CHECKLIST_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "configs", "sites_checklist.yaml")

def _load_yaml(p):
    if not os.path.exists(p): return {}
    with open(p, "r", encoding="utf-8") as f:
        return yaml.safe_load(f) or {}

def _save_yaml(p, data):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        yaml.safe_dump(data, f, allow_unicode=True, sort_keys=False)

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("웹하드 멀티사이트 로그인 & 작성 랩")
        self.geometry("1100x720")
        self.minsize(1000, 680)

        self.driver = None
        self.adapter = None

        self.accounts = _load_yaml(ACCOUNTS_PATH)
        self.checklist = _load_yaml(CHECKLIST_PATH)

        self._build_ui()
        LOG.info("UI 준비 완료")

    # ---------- UI ----------
    def _build_ui(self):
        self.columnconfigure(0, weight=1)
        self.rowconfigure(0, weight=1)

        root = ttk.Frame(self, padding=10)
        root.grid(row=0, column=0, sticky="nsew")
        root.columnconfigure(0, weight=0)
        root.columnconfigure(1, weight=1)
        root.rowconfigure(1, weight=1)

        # Left pane (controls)
        left = ttk.Frame(root)
        left.grid(row=0, column=0, rowspan=2, sticky="nsw", padx=(0,10))

        # Site select
        ttk.Label(left, text="사이트").grid(row=0, column=0, sticky="w")
        self.site_var = tk.StringVar(value="megafile")
        self.site_combo = ttk.Combobox(left, textvariable=self.site_var, values=list(SITE_REGISTRY.keys()), state="readonly", width=18)
        self.site_combo.grid(row=1, column=0, sticky="we", pady=(2,8))
        self.site_combo.bind("<<ComboboxSelected>>", self._on_site_change)

        # ID/PW
        ttk.Label(left, text="아이디").grid(row=2, column=0, sticky="w")
        self.id_var = tk.StringVar()
        ttk.Entry(left, textvariable=self.id_var, width=24).grid(row=3, column=0, sticky="we", pady=(2,6))

        ttk.Label(left, text="비밀번호").grid(row=4, column=0, sticky="w")
        self.pw_var = tk.StringVar()
        ttk.Entry(left, textvariable=self.pw_var, show="*", width=24).grid(row=5, column=0, sticky="we", pady=(2,10))

        ttk.Button(left, text="계정 저장", command=self._save_account).grid(row=6, column=0, sticky="we", pady=(0,14))

        # Action buttons
        ttk.Button(left, text="사이트 열기", command=lambda:self._t(self._open_site)).grid(row=7, column=0, sticky="we", pady=2)
        ttk.Button(left, text="로그인", command=lambda:self._t(self._login)).grid(row=8, column=0, sticky="we", pady=2)
        ttk.Button(left, text="작성페이지 이동", command=lambda:self._t(self._go_write)).grid(row=9, column=0, sticky="we", pady=(2,10))

        # Category/Title/Content
        box = ttk.Labelframe(left, text="작성 옵션")
        box.grid(row=10, column=0, sticky="we")

        ttk.Label(box, text="대분류").grid(row=0, column=0, sticky="w")
        self.parent_var = tk.StringVar()
        self.parent_combo = ttk.Combobox(box, textvariable=self.parent_var, state="readonly", width=22, values=[])
        self.parent_combo.grid(row=1, column=0, sticky="we", pady=(2,6))
        self.parent_combo.bind("<<ComboboxSelected>>", self._on_parent_change)

        ttk.Label(box, text="소분류").grid(row=2, column=0, sticky="w")
        self.child_var = tk.StringVar()
        self.child_combo = ttk.Combobox(box, textvariable=self.child_var, state="readonly", width=22, values=[])
        self.child_combo.grid(row=3, column=0, sticky="we", pady=(2,6))

        ttk.Label(box, text="제목").grid(row=4, column=0, sticky="w")
        self.title_var = tk.StringVar(value="테스트 제목")
        ttk.Entry(box, textvariable=self.title_var, width=24).grid(row=5, column=0, sticky="we", pady=(2,6))

        ttk.Label(box, text="내용(HTML 허용)").grid(row=6, column=0, sticky="w")
        self.content_txt = tk.Text(box, width=24, height=6)
        self.content_txt.insert("1.0", "<p>테스트 내용입니다.</p>")
        self.content_txt.grid(row=7, column=0, sticky="we", pady=(2,8))

        ttk.Button(box, text="카테고리 설정", command=lambda:self._t(self._set_category)).grid(row=8, column=0, sticky="we", pady=2)
        ttk.Button(box, text="제목/내용 주입", command=lambda:self._t(self._inject)).grid(row=9, column=0, sticky="we", pady=(2,8))

        # Right (log + checklist)
        right = ttk.Notebook(root)
        right.grid(row=0, column=1, rowspan=2, sticky="nsew")
        # log tab
        frm_log = ttk.Frame(right)
        right.add(frm_log, text="로그")
        self.log_txt = tk.Text(frm_log, wrap="none")
        self.log_txt.pack(fill="both", expand=True)
        # checklist tab
        frm_ck = ttk.Frame(right)
        right.add(frm_ck, text="체크리스트")
        self.ck_txt = tk.Text(frm_ck, wrap="word")
        self.ck_txt.pack(fill="both", expand=True)

        # theme tweak
        style = ttk.Style(self)
        try:
            style.theme_use("clam")
        except Exception:
            pass

        self._on_site_change()

    # ---------- Event helpers ----------
    def _append_log(self, msg):
        self.log_txt.insert("end", msg + "\n")
        self.log_txt.see("end")

    def _on_site_change(self, *a):
        site = self.site_var.get()
        acc = self.accounts.get(site, {})
        self.id_var.set(acc.get("id",""))
        self.pw_var.set(acc.get("pw",""))
        # load parent categories if known (megafile only for now)
        cfg = self.checklist.get(site, {})
        parents = cfg.get("known_categories", [])
        items = [f"{it['label']}|{it['value']}" for it in parents] if parents else []
        self.parent_combo.configure(values=items)
        if items: self.parent_var.set(items[0])
        self.child_combo.configure(values=[])
        self.child_var.set("")

        # show checklist in tab
        self.ck_txt.delete("1.0", "end")
        self.ck_txt.insert("1.0", yaml.safe_dump(cfg, allow_unicode=True, sort_keys=False))

    def _on_parent_change(self, *a):
        # child will be loaded in real page by AJAX; here we just reset UI
        self.child_combo.configure(values=[])
        self.child_var.set("")

    def _save_account(self):
        site = self.site_var.get()
        if site not in self.accounts: self.accounts[site] = {}
        self.accounts[site]["id"] = self.id_var.get()
        self.accounts[site]["pw"] = self.pw_var.get()
        _save_yaml(ACCOUNTS_PATH, self.accounts)
        messagebox.showinfo("저장", "계정이 저장되었습니다.")

    def _ensure_adapter(self):
        if self.driver is None:
            self.driver = make_driver(user_data_dir="./chrome_profile", headless=False)
        site = self.site_var.get()
        if self.adapter is None or getattr(self.adapter, "NAME", "") != site:
            cls = SITE_REGISTRY[site]
            self.adapter = cls(self.driver)

    # ---------- threaded actions ----------
    def _t(self, fn):
        def runner():
            try:
                fn()
            except Exception as e:
                LOG.error("예외: %s", e)
                self._append_log("[오류]\n" + traceback.format_exc())
        threading.Thread(target=runner, daemon=True).start()

    def _open_site(self):
        self._ensure_adapter()
        ok = self.adapter.open_home()
        self._append_log(f"[INFO] 사이트 열기: {'성공' if ok else '실패'}")

    def _login(self):
        self._ensure_adapter()
        uid, pw = self.id_var.get(), self.pw_var.get()
        ok = self.adapter.login(uid, pw)
        self._append_log(f"[INFO] 로그인: {'성공' if ok else '실패'}")

    def _go_write(self):
        self._ensure_adapter()
        ok = self.adapter.go_write()
        self._append_log(f"[INFO] 작성페이지 이동: {'성공' if ok else '실패'}")

    def _set_category(self):
        self._ensure_adapter()
        if not self.parent_var.get():
            messagebox.showwarning("확인", "대분류를 선택하세요")
            return
        p = self.parent_var.get().split("|")[-1]
        c = self.child_var.get().split("|")[-1] if self.child_var.get() else ""
        if not c:
            # allow proceed; adapter will wait for subcategory ajax and fail if not found
            c = "0"
        ok = self.adapter.set_category(p, c)
        self._append_log(f"[INFO] 카테고리 적용: {'성공' if ok else '실패'}")

        # also try to fetch and display currently available subcategory options to help the user choose
        try:
            opts = self.adapter.d.execute_script("""
                var s = document.querySelector('#subcategory');
                if (!s) return [];
                return Array.from(s.options).filter(o=>o.value).map(o=>o.text + '|' + o.value);
            """)
            if opts and isinstance(opts, list):
                self.child_combo.configure(values=opts)
                if opts: self.child_var.set(opts[0])
        except Exception:
            pass

    def _inject(self):
        self._ensure_adapter()
        title = self.title_var.get()
        content = self.content_txt.get("1.0", "end").strip()
        ok = self.adapter.set_title_content(title, content)
        self._append_log(f"[INFO] 제목/내용 주입: {'성공' if ok else '실패'}")


def launch_gui():
    app = App()
    app.mainloop()
