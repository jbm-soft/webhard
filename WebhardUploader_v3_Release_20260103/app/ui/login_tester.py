import tkinter as tk
from tkinter import ttk, messagebox
from tkinter.scrolledtext import ScrolledText
import threading, datetime
from app.core.driver import make_driver
from app.core.secrets import load_secrets, save_secrets
from app.sites.registry import site_classes

def _ts():
    return datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

class LoggerProxy:
    def __init__(self, console):
        self.console = console
    def info(self, msg):
        self.console.insert(tk.END, f"[{_ts()}] INFO  {msg}\n"); self.console.see(tk.END)
    def error(self, msg):
        self.console.insert(tk.END, f"[{_ts()}] ERROR {msg}\n"); self.console.see(tk.END)
    def exception(self, msg, *args):
        self.console.insert(tk.END, f"[{_ts()}] EXCPT {msg % args if args else msg}\n"); self.console.see(tk.END)

class LoginTesterUI(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("웹하드 멀티 로그인 테스트")
        self.geometry("1100x740")
        self.minsize(1000,680)

        self.secrets = load_secrets()
        self.driver = None
        self.log_area = ScrolledText(self, height=12, font=("Consolas", 10))
        self.log = LoggerProxy(self.log_area)

        self._build_ui()

    def _build_ui(self):
        top = ttk.Frame(self); top.pack(fill=tk.X, padx=12, pady=10)
        ttk.Label(top, text="드라이버 옵션").pack(side=tk.LEFT)
        self.var_headless = tk.BooleanVar(value=False)
        ttk.Checkbutton(top, text="Headless", variable=self.var_headless).pack(side=tk.LEFT, padx=(10,0))
        ttk.Button(top, text="Chrome 시작", command=self._start_driver).pack(side=tk.LEFT, padx=6)
        ttk.Button(top, text="Chrome 종료", command=self._stop_driver).pack(side=tk.LEFT, padx=6)
        ttk.Button(top, text="설정 저장", command=self._save_conf).pack(side=tk.LEFT, padx=6)

        cols = ("키","사이트","URL","ID","PW")
        tree_frame = ttk.Frame(self); tree_frame.pack(fill=tk.BOTH, expand=True, padx=12, pady=6)
        self.tree = ttk.Treeview(tree_frame, columns=cols, show="headings", height=16)
        for c, w in zip(cols, (120,120,360,180,180)):
            self.tree.heading(c, text=c)
            self.tree.column(c, width=w, anchor=tk.W)
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        sb = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscroll=sb.set); sb.pack(side=tk.RIGHT, fill=tk.Y)

        bottom = ttk.Frame(self); bottom.pack(fill=tk.BOTH, expand=False, padx=12, pady=(0,8))
        ttk.Button(bottom, text="선택 사이트 열기", command=self._open_selected).pack(side=tk.LEFT, padx=4)
        ttk.Button(bottom, text="선택 사이트 로그인", command=self._login_selected).pack(side=tk.LEFT, padx=4)
        ttk.Button(bottom, text="전체 로그인 테스트", command=self._login_all).pack(side=tk.LEFT, padx=4)

        self.log_area.pack(fill=tk.BOTH, expand=True, padx=12, pady=(0,12))

        names = {
            "megafile":"메가파일","smartfile":"스마트파일","bigfile":"빅파일","filecity":"파일시티",
            "me2disk":"미투디스크","filejo":"파일조","sharebox":"쉐어박스","filesun":"파일썬",
            "filecast":"파일캐스트","filemong":"파일몽","filestar":"파일스타","ssadafile":"싸다파일",
            "yesfile":"예스파일"
        }
        for key, conf in self.secrets.items():
            self.tree.insert("", tk.END, iid=key, values=(key, names.get(key,key), conf.get("url",""), conf.get("id",""), conf.get("pw","")))

        self.tree.bind("<Double-1>", self._on_cell_edit)

    def _on_cell_edit(self, event):
        region = self.tree.identify("region", event.x, event.y)
        if region != "cell": return
        iid = self.tree.focus()
        col = self.tree.identify_column(event.x)
        col_idx = int(col.replace("#","")) - 1
        if col_idx not in (2,3,4):  # URL/ID/PW
            return
        x,y,w,h = self.tree.bbox(iid, col)
        value = self.tree.set(iid, self.tree["columns"][col_idx])
        entry = ttk.Entry(self.tree)
        entry.insert(0, value); entry.place(x=x, y=y, width=w, height=h)
        entry.focus_set()
        def done(e=None):
            new_val = entry.get(); entry.destroy()
            self.tree.set(iid, self.tree["columns"][col_idx], new_val)
            field = {2:"url",3:"id",4:"pw"}[col_idx]
            self.secrets[iid][field] = new_val
        entry.bind("<Return>", done)
        entry.bind("<Escape>", lambda e: entry.destroy())
        entry.bind("<FocusOut>", done)

    def _start_driver(self):
        if self.driver:
            self.log.info("이미 실행 중입니다.")
            return
        self.driver = make_driver(headless=self.var_headless.get(), user_data_dir=None)
        self.log.info("Chrome 드라이버 시작")

    def _stop_driver(self):
        try:
            if self.driver:
                self.driver.quit()
                self.driver = None
                self.log.info("Chrome 드라이버 종료")
        except Exception:
            self.driver = None

    def _ensure_driver(self):
        if not self.driver:
            self._start_driver()

    def _save_conf(self):
        save_secrets(self.secrets)
        self.log.info("설정 저장 완료 (secrets.yaml)")

    def _open_selected(self):
        sel = self.tree.focus()
        if not sel:
            messagebox.showinfo("알림", "행을 선택하세요.")
            return
        self._ensure_driver()
        self._run_thread(lambda: self._open_site(sel))

    def _login_selected(self):
        sel = self.tree.focus()
        if not sel:
            messagebox.showinfo("알림", "행을 선택하세요.")
            return
        self._ensure_driver()
        self._run_thread(lambda: self._login_site(sel))

    def _login_all(self):
        self._ensure_driver()
        keys = self.tree.get_children("")
        def do_all():
            for k in keys:
                self._open_site(k)
                self._login_site(k)
        self._run_thread(do_all)

    def _open_site(self, key):
        conf = self.secrets[key]
        site_cls = site_classes()[key]
        bot = site_cls(self.driver, conf, self.log)
        ok = bot.open_home()
        self.log.info(f"[{key}] 사이트 열기: {'성공' if ok else '실패'}")

    def _login_site(self, key):
        conf = self.secrets[key]
        site_cls = site_classes()[key]
        bot = site_cls(self.driver, conf, self.log)
        ok = bot.login()
        self.log.info(f"[{key}] 로그인: {'성공' if ok else '실패'}")

    def _run_thread(self, fn):
        threading.Thread(target=fn, daemon=True).start()

def launch_gui():
    ui = LoginTesterUI()
    ui.mainloop()
