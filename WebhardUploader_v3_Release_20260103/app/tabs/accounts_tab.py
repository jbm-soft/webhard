from PySide6.QtWidgets import QWidget, QVBoxLayout, QTableWidget, QTableWidgetItem, QHeaderView, QPushButton, QHBoxLayout, QMessageBox
from core.site_config import load_accounts_yaml, save_accounts_yaml

class AccountsTab(QWidget):
    def __init__(self, site_keys, parent=None):
        super().__init__(parent)
        self.site_keys = site_keys
        self.accounts = load_accounts_yaml()
        v=QVBoxLayout(self)
        # 저장 버튼을 위로 이동
        row=QHBoxLayout(); self.btnSave=QPushButton("저장"); row.addStretch(1); row.addWidget(self.btnSave); v.addLayout(row)
        self.table=QTableWidget(0,3)
        self.table.setHorizontalHeaderLabels(["사이트","아이디","비밀번호"])
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(2, QHeaderView.Stretch)
        v.addWidget(self.table,1)
        self.btnSave.clicked.connect(self.save)
        self.refresh()
    def refresh(self):
        self.table.setRowCount(0)
        for k in self.site_keys:
            r=self.table.rowCount(); self.table.insertRow(r)
            self.table.setItem(r,0,QTableWidgetItem(k))
            uid, pw = self.accounts.get(k, ["",""])
            self.table.setItem(r,1,QTableWidgetItem(uid)); self.table.setItem(r,2,QTableWidgetItem(pw))
    def save(self):
        out={}
        for r in range(self.table.rowCount()):
            k=self.table.item(r,0).text().strip()
            uid=self.table.item(r,1).text() if self.table.item(r,1) else ""
            pw=self.table.item(r,2).text() if self.table.item(r,2) else ""
            out[k]=[uid,pw]
        save_accounts_yaml(out)
        QMessageBox.information(self,"완료","계정 정보 저장됨 (sites/accounts.yaml)")
