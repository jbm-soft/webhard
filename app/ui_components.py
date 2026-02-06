
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, 
                               QLineEdit, QTableWidget, QTableWidgetItem, QHeaderView,
                               QGroupBox, QGridLayout, QTextEdit, QCheckBox, QFileDialog)
from PySide6.QtCore import Qt, Signal

class AccountsTab(QWidget):
    dataChanged = Signal()
    def __init__(self, parent=None):
        super().__init__(parent)
        v = QVBoxLayout(self)
        box = QGroupBox("계정 관리")
        grid = QGridLayout(box)
        self.accounts_path = None

        self.site = QLineEdit(); self.site.setPlaceholderText("사이트 키 (sites.yaml의 key)")
        self.username = QLineEdit(); self.username.setPlaceholderText("아이디")
        self.password = QLineEdit(); self.password.setPlaceholderText("비밀번호"); self.password.setEchoMode(QLineEdit.EchoMode.Password)
        self.add_btn = QPushButton("추가/갱신")
        self.del_btn = QPushButton("선택 삭제")
        self.load_btn = QPushButton("불러오기")
        self.save_btn = QPushButton("내보내기")

        grid.addWidget(QLabel("사이트 키"),0,0); grid.addWidget(self.site,0,1)
        grid.addWidget(QLabel("아이디"),1,0); grid.addWidget(self.username,1,1)
        grid.addWidget(QLabel("비밀번호"),2,0); grid.addWidget(self.password,2,1)
        grid.addWidget(self.add_btn,3,0); grid.addWidget(self.del_btn,3,1)
        grid.addWidget(self.load_btn,4,0); grid.addWidget(self.save_btn,4,1)

        self.table = QTableWidget(0,3)
        self.table.setHorizontalHeaderLabels(["사이트","아이디","비밀번호"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)

        v.addWidget(box); v.addWidget(self.table)

        self._accounts = {}
        self.add_btn.clicked.connect(self._on_add)
        self.del_btn.clicked.connect(self._on_del)
        self.load_btn.clicked.connect(self._on_load)
        self.save_btn.clicked.connect(self._on_save)

    def _on_add(self):
        k,u,p = self.site.text().strip(), self.username.text(), self.password.text()
        if not k: return
        self._accounts[k] = (u,p)
        self._refresh(); self.dataChanged.emit()

    def _on_del(self):
        r = self.table.currentRow()
        if r<0: return
        k = self.table.item(r,0).text()
        self._accounts.pop(k, None)
        self._refresh(); self.dataChanged.emit()

    def _refresh(self):
        self.table.setRowCount(0)
        for k,(u,p) in self._accounts.items():
            r = self.table.rowCount(); self.table.insertRow(r)
            self.table.setItem(r,0,QTableWidgetItem(k))
            self.table.setItem(r,1,QTableWidgetItem(u))
            self.table.setItem(r,2,QTableWidgetItem(p))

    def get_accounts(self):
        return dict(self._accounts)

    def _on_load(self):
        p, _ = QFileDialog.getOpenFileName(self, "accounts.yaml 불러오기", "", "YAML (*.yaml *.yml)")
        if not p: return
        import yaml
        with open(p, 'r', encoding='utf-8') as f:
            data = yaml.safe_load(f) or []
        self._accounts.clear()
        for item in data:
            k = item.get('key'); u=item.get('username',''); pw=item.get('password','')
            if k: self._accounts[k]=(u,pw)
        self._refresh(); self.dataChanged.emit(); self.accounts_path = p

    def _on_save(self):
        p, _ = QFileDialog.getSaveFileName(self, "accounts.yaml 저장", "accounts.yaml", "YAML (*.yaml *.yml)")
        if not p: return
        data = []
        for k,(u,pw) in self._accounts.items():
            data.append({'key':k,'username':u,'password':pw})
        import yaml
        with open(p, 'w', encoding='utf-8') as f:
            yaml.safe_dump(data, f, allow_unicode=True, sort_keys=False)
        self.accounts_path = p

class SitesTab(QWidget):
    def __init__(self, sites, parent=None):
        super().__init__(parent)
        self.sites = sites
        v = QVBoxLayout(self)
        self.table = QTableWidget(0,3)
        self.table.setHorizontalHeaderLabels(["사용","키","이름"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)

        for s in self.sites:
            r = self.table.rowCount(); self.table.insertRow(r)
            chk = QCheckBox(); self.table.setCellWidget(r,0,chk)
            self.table.setItem(r,1,QTableWidgetItem(s.key))
            self.table.setItem(r,2,QTableWidgetItem(s.name))
        v.addWidget(self.table)

    def get_selected_keys(self):
        keys = []
        for r in range(self.table.rowCount()):
            chk = self.table.cellWidget(r,0)
            if chk and chk.isChecked():
                keys.append(self.table.item(r,1).text())
        return keys

class SettingsTab(QWidget):
    def __init__(self, settings: dict, parent=None):
        super().__init__(parent)
        self.settings = settings
        v = QVBoxLayout(self)
        box = QGroupBox("크롬/타임아웃 설정")
        g = QGridLayout(box)
        self.window_size = QLineEdit(settings.get("chrome",{}).get("window_size","1360,900"))
        self.page_load = QLineEdit(str(settings.get("timeouts",{}).get("page_load",30)))
        self.explicit = QLineEdit(str(settings.get("timeouts",{}).get("explicit",20)))
        g.addWidget(QLabel("Window Size"),0,0); g.addWidget(self.window_size,0,1)
        g.addWidget(QLabel("Page Load(s)"),1,0); g.addWidget(self.page_load,1,1)
        g.addWidget(QLabel("Explicit Wait(s)"),2,0); g.addWidget(self.explicit,2,1)
        v.addWidget(box)

class ConsoleTab(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        v = QVBoxLayout(self)
        self.log = QTextEdit(); self.log.setReadOnly(True)
        v.addWidget(self.log)
    def write(self, s: str):
        self.log.append(s)

class InspectorTab(QWidget):
    inspectRequested = Signal(str, str, str)
    def __init__(self, accounts_tab: AccountsTab, sites_tab: SitesTab, parent=None):
        super().__init__(parent)
        self.accounts_tab = accounts_tab
        self.sites_tab = sites_tab
        v = QVBoxLayout(self)
        box = QGroupBox("사이트 입력 & 과정 점검")
        g = QGridLayout(box)
        self.site_key = QLineEdit(); self.site_key.setPlaceholderText("sites.yaml의 key")
        self.id_edit = QLineEdit(); self.id_edit.setPlaceholderText("아이디")
        self.pw_edit = QLineEdit(); self.pw_edit.setPlaceholderText("비밀번호"); self.pw_edit.setEchoMode(QLineEdit.EchoMode.Password)
        self.btn = QPushButton("점검 시작")
        g.addWidget(QLabel("사이트 키"),0,0); g.addWidget(self.site_key,0,1)
        g.addWidget(QLabel("아이디"),1,0); g.addWidget(self.id_edit,1,1)
        g.addWidget(QLabel("비밀번호"),2,0); g.addWidget(self.pw_edit,2,1)
        g.addWidget(self.btn,3,0,1,2)
        self.result = QTextEdit(); self.result.setReadOnly(True)
        v.addWidget(box); v.addWidget(self.result)
        self.btn.clicked.connect(self._emit)

    def _emit(self):
        self.inspectRequested.emit(self.site_key.text().strip(), self.id_edit.text(), self.pw_edit.text())

    def show_report(self, text: str):
        self.result.setPlainText(text)
