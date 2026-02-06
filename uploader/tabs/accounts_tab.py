# -*- coding: utf-8 -*-
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QTableWidget, QTableWidgetItem,
    QHeaderView, QAbstractItemView, QFileDialog, QMessageBox, QLineEdit, QLabel
)
from PySide6.QtCore import Qt
try:
    from ..shared.constants import PREFILLED_ACCOUNTS
    from ..shared.styles import style_button
    from ..shared import storage
except ImportError:
    from shared.constants import PREFILLED_ACCOUNTS
    from shared.styles import style_button
    from shared import storage
class AccountsTab(QWidget):
    def __init__(self):
        super().__init__()
        root = QVBoxLayout(self)
        top = QHBoxLayout()
        self.btn_load_keyring = QPushButton("키체인에서 불러오기"); style_button(self.btn_load_keyring, "info")
        self.btn_save_keyring = QPushButton("키체인 저장(전체)"); style_button(self.btn_save_keyring, "primary")
        self.btn_export_csv   = QPushButton("CSV 내보내기(평문 주의)"); style_button(self.btn_export_csv, "warning")
        self.btn_import_csv   = QPushButton("CSV 불러오기"); style_button(self.btn_import_csv, "secondary")
        self.btn_show_all     = QPushButton("비번 보이기"); style_button(self.btn_show_all, "secondary")
        self.btn_hide_all     = QPushButton("비번 숨기기"); style_button(self.btn_hide_all, "secondary")
        top.addWidget(self.btn_load_keyring)
        top.addWidget(self.btn_save_keyring)
        top.addStretch(1)
        top.addWidget(self.btn_export_csv)
        top.addWidget(self.btn_import_csv)
        top.addWidget(self.btn_show_all)
        top.addWidget(self.btn_hide_all)
        root.addLayout(top)
        self.table = QTableWidget(0, 4)
        self.table.setHorizontalHeaderLabels(["사이트","아이디","비밀번호","상태"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        root.addWidget(self.table, 1)
        root.addWidget(QLabel("※ 운영 시에는 CSV 대신 '키체인 저장'만 사용 권장"))
        for site, kor, uid, pw in PREFILLED_ACCOUNTS:
            self.add_row(site, uid, pw, kor)
        self.btn_load_keyring.clicked.connect(self.load_from_keyring)
        self.btn_save_keyring.clicked.connect(self.save_to_keyring)
        self.btn_export_csv.clicked.connect(self.export_csv)
        self.btn_import_csv.clicked.connect(self.import_csv)
        self.btn_show_all.clicked.connect(lambda: self.toggle_pw(True))
        self.btn_hide_all.clicked.connect(lambda: self.toggle_pw(False))
    def add_row(self, site: str, username: str, password: str, status: str=""):
        r = self.table.rowCount()
        self.table.insertRow(r)
        it_site = QTableWidgetItem(site); it_site.setFlags(it_site.flags() ^ Qt.ItemIsEditable)
        self.table.setItem(r, 0, it_site)
        ed_user = QLineEdit(username); self.table.setCellWidget(r, 1, ed_user)
        ed_pw = QLineEdit(password); ed_pw.setEchoMode(QLineEdit.Password); self.table.setCellWidget(r, 2, ed_pw)
        self.table.setItem(r, 3, QTableWidgetItem(status))
    def iter_rows(self):
        for r in range(self.table.rowCount()):
            site = self.table.item(r, 0).text()
            user = self.table.cellWidget(r, 1).text()
            pw   = self.table.cellWidget(r, 2).text()
            yield r, site, user, pw
    def load_from_keyring(self):
        count = 0
        for r, site, user, _ in self.iter_rows():
            if not user: continue
            pw = storage.load_account_from_keyring(site, user)
            if pw:
                self.table.cellWidget(r, 2).setText(pw)
                self.table.setItem(r, 3, QTableWidgetItem("키체인 로드"))
                count += 1
        QMessageBox.information(self, "완료", f"키체인에서 {count}개 계정을 불러왔습니다.")
    def save_to_keyring(self):
        rows = []
        for _, site, user, pw in self.iter_rows():
            rows.append((site, user, pw))
        cnt = storage.save_accounts_to_keyring(rows)
        QMessageBox.information(self, "완료", f"키체인에 {cnt}개 계정을 저장했습니다.")
    def export_csv(self):
        path = QFileDialog.getSaveFileName(self, "CSV로 내보내기(평문 주의)", "accounts.csv", "CSV (*.csv)")[0]
        if not path: return
        rows = []
        for _, site, user, pw in self.iter_rows():
            rows.append((site, user, pw))
        storage.export_accounts_csv(rows, path)
        QMessageBox.information(self, "완료", "CSV로 저장했습니다.")
    def import_csv(self):
        path = QFileDialog.getOpenFileName(self, "CSV 불러오기", "", "CSV (*.csv)")[0]
        if not path: return
        rows = storage.import_accounts_csv(path)
        self.table.setRowCount(0)
        for site, uid, pw in rows:
            self.add_row(site, uid, pw, "CSV")
        QMessageBox.information(self, "완료", "CSV에서 불러왔습니다.")
    def toggle_pw(self, show: bool):
        mode = QLineEdit.Normal if show else QLineEdit.Password
        for r in range(self.table.rowCount()):
            self.table.cellWidget(r, 2).setEchoMode(mode)
