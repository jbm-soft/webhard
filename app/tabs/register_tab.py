
from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QTableWidget, QTableWidgetItem, QHeaderView, QLabel, QPushButton, QFileDialog, QProgressBar
from PySide6.QtCore import Qt, Signal
import os
class RegisterTab(QWidget):
    startRequested = Signal()
    def __init__(self, parent=None):
        super().__init__(parent)
        root = QVBoxLayout(self)
        top = QHBoxLayout()
        self.btnAddFiles = QPushButton("파일등록")
        self.btnAddFolder = QPushButton("폴더등록")
        self.btnStart = QPushButton("시작")
        top.addWidget(self.btnAddFiles); top.addWidget(self.btnAddFolder); top.addStretch(1); top.addWidget(self.btnStart)
        root.addLayout(top)
        self.table = QTableWidget(0,5)
        self.table.setHorizontalHeaderLabels(["파일명","웹하드 개수","스냅샷","업로드진행","상태"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        root.addWidget(self.table, 1)
        self.btnAddFiles.clicked.connect(self.on_add_files)
        self.btnAddFolder.clicked.connect(self.on_add_folder)
        self.btnStart.clicked.connect(self.startRequested.emit)
    def add_files_to_table(self, paths):
        for p in paths:
            r=self.table.rowCount(); self.table.insertRow(r)
            base=os.path.basename(p); it=QTableWidgetItem(base); it.setData(Qt.UserRole,p)
            self.table.setItem(r,0,it); self.table.setItem(r,1,QTableWidgetItem("0")); self.table.setItem(r,2,QTableWidgetItem("-"))
            bar=QProgressBar(); bar.setRange(0,100); bar.setValue(0); self.table.setCellWidget(r,3,bar)
            self.table.setItem(r,4,QTableWidgetItem("대기"))
    def on_add_files(self):
        files,_=QFileDialog.getOpenFileNames(self,"파일 선택")
        if files: self.add_files_to_table(files)
    def on_add_folder(self):
        p=QFileDialog.getExistingDirectory(self,"폴더 선택")
        if p:
            fs=[]
            for root,_,names in os.walk(p):
                for f in names: fs.append(os.path.join(root,f))
            self.add_files_to_table(fs)
