# -*- coding: utf-8 -*-
import sys, os
from PySide6.QtWidgets import QApplication, QMainWindow, QTabWidget
if __package__ in (None, ""):
    sys.path.append(os.path.abspath(os.path.dirname(__file__)))
    from shared.styles import apply_global_theme
    from tabs.accounts_tab import AccountsTab
    from tabs.settings_a_tab import SettingsATab
    from tabs.settings_b_tab import SettingsBTab
    from tabs.upload_tab import UploadTab
else:
    from .shared.styles import apply_global_theme
    from .tabs.accounts_tab import AccountsTab
    from .tabs.settings_a_tab import SettingsATab
    from .tabs.settings_b_tab import SettingsBTab
    from .tabs.upload_tab import UploadTab
class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("웹하드 업로드 도구 (13개 사이트, 고대비 UI, 계정 저장, 간격/상단올리기)")
        self.resize(1368, 900)
        tabs = QTabWidget()
        tabs.addTab(AccountsTab(), "계정관리")
        tabs.addTab(SettingsATab(), "설정A")
        tabs.addTab(SettingsBTab(), "설정B")
        tabs.addTab(UploadTab(), "자료 등록")
        self.setCentralWidget(tabs)
def main():
    app = QApplication(sys.argv)
    apply_global_theme(app)
    w = MainWindow()
    w.show()
    sys.exit(app.exec())
if __name__ == "__main__":
    main()
