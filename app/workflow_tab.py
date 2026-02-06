
from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QComboBox, QTextEdit, QLineEdit
from PySide6.QtCore import Signal

class WorkflowTab(QWidget):
    runVisit = Signal(str)                    # url(미사용)
    runLogin = Signal(str, str, str)          # key, id, pw
    runGotoUpload = Signal(str)               # key
    runFill = Signal(str, str, str, str, str, str)  # key, title, content, file, image, cat
    runAll = Signal(str, str, str)            # key, id, pw

    def __init__(self, site_keys: list[str], parent=None):
        super().__init__(parent)
        v = QVBoxLayout(self)
        top = QHBoxLayout()
        self.site = QComboBox(); self.site.addItems(site_keys)
        self.uid = QLineEdit(); self.uid.setPlaceholderText("아이디") 
        self.pw = QLineEdit(); self.pw.setPlaceholderText("비밀번호"); self.pw.setEchoMode(QLineEdit.EchoMode.Password)
        self.btn_all = QPushButton("전체 실행") 
        top.addWidget(QLabel("사이트")); top.addWidget(self.site)
        top.addWidget(self.uid); top.addWidget(self.pw); top.addWidget(self.btn_all)

        flow = QHBoxLayout()
        self.btn_visit = QPushButton("① 접속")
        self.btn_login = QPushButton("② 로그인")
        self.btn_goto = QPushButton("③ 업로드 이동")
        self.btn_fill = QPushButton("④ 내용 채우기(미제출)")
        flow.addWidget(self.btn_visit); flow.addWidget(self.btn_login); flow.addWidget(self.btn_goto); flow.addWidget(self.btn_fill)

        form = QHBoxLayout()
        self.title = QLineEdit(); self.title.setPlaceholderText("제목")
        self.content = QLineEdit(); self.content.setPlaceholderText("내용(간단)")
        self.file = QLineEdit(); self.file.setPlaceholderText("파일 경로")
        self.image = QLineEdit(); self.image.setPlaceholderText("이미지 경로(선택)")
        self.cat = QLineEdit(); self.cat.setPlaceholderText("카테고리 대/소분류 텍스트")
        form.addWidget(self.title); form.addWidget(self.content); form.addWidget(self.file); form.addWidget(self.image); form.addWidget(self.cat)

        self.console = QTextEdit(); self.console.setReadOnly(True)

        v.addLayout(top); v.addLayout(flow); v.addLayout(form); v.addWidget(self.console)

        self.btn_all.clicked.connect(self._run_all)
        self.btn_visit.clicked.connect(lambda: self.runVisit.emit(""))
        self.btn_login.clicked.connect(self._run_login)
        self.btn_goto.clicked.connect(lambda: self.runGotoUpload.emit(self.site.currentText()))
        self.btn_fill.clicked.connect(self._run_fill)

    def append(self, s:str):
        self.console.append(s)

    def _run_all(self):
        self.runAll.emit(self.site.currentText(), self.uid.text(), self.pw.text())

    def _run_login(self):
        self.runLogin.emit(self.site.currentText(), self.uid.text(), self.pw.text())

    def _run_fill(self):
        self.runFill.emit(self.site.currentText(), self.title.text(), self.content.text(), self.file.text(), self.image.text(), self.cat.text())
