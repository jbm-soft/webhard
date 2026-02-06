# -*- coding: utf-8 -*-
import time
from typing import List
from pywinauto import Desktop
def fill_windows_open_dialog(file_paths: List[str], timeout: int = 10) -> bool:
    deadline = time.time() + timeout
    dlg = None
    while time.time() < deadline:
        try:
            dlg = Desktop(backend='uia').window(title_re='(열기|Open)', control_type='Window')
            if dlg.exists(timeout=0.5):
                break
        except Exception:
            pass
        time.sleep(0.2)
    if not dlg or not dlg.exists():
        return False
    try:
        edit = dlg.child_window(control_type="Edit")
        open_btn = dlg.child_window(title_re='(열기|Open)', control_type="Button")
        joined = " ".join([f'"{p}"' for p in file_paths])
        edit.set_edit_text(joined)
        time.sleep(0.2)
        open_btn.click_input()
        return True
    except Exception:
        return False
