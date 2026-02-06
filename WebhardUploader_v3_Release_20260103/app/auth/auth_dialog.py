"""인증 로그인 다이얼로그"""
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, 
    QPushButton, QMessageBox, QCheckBox
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QIcon
from app.auth.auth_client import AuthClient

class AuthDialog(QDialog):
    """로그인 인증 다이얼로그"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("프로그램 인증")
        self.setModal(True)
        self.setFixedSize(400, 250)
        
        self.auth_client = AuthClient()
        self.token = None
        self.user_id = None
        
        self._setup_ui()
    
    def _setup_ui(self):
        """UI 구성"""
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # 제목
        title = QLabel("프로그램 사용을 위해 인증이 필요합니다")
        title.setStyleSheet("font-size: 14px; font-weight: bold;")
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)
        
        # 사용자 ID
        id_layout = QVBoxLayout()
        id_label = QLabel("사용자 ID:")
        self.id_input = QLineEdit()
        self.id_input.setPlaceholderText("사용자 ID를 입력하세요")
        id_layout.addWidget(id_label)
        id_layout.addWidget(self.id_input)
        layout.addLayout(id_layout)
        
        # 비밀번호
        pw_layout = QVBoxLayout()
        pw_label = QLabel("비밀번호:")
        self.pw_input = QLineEdit()
        self.pw_input.setPlaceholderText("비밀번호를 입력하세요")
        self.pw_input.setEchoMode(QLineEdit.Password)
        pw_layout.addWidget(pw_label)
        pw_layout.addWidget(self.pw_input)
        layout.addLayout(pw_layout)
        
        # 로그인 버튼
        button_layout = QHBoxLayout()
        button_layout.addStretch()
        self.login_btn = QPushButton("로그인")
        self.login_btn.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                font-weight: bold;
                padding: 8px 30px;
                border-radius: 4px;
                font-size: 12px;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
            QPushButton:pressed {
                background-color: #3d8b40;
            }
        """)
        self.login_btn.clicked.connect(self._on_login)
        button_layout.addWidget(self.login_btn)
        layout.addLayout(button_layout)
        
        # 엔터 키로 로그인
        self.pw_input.returnPressed.connect(self._on_login)
        self.id_input.returnPressed.connect(lambda: self.pw_input.setFocus())
        
        # 포커스 설정
        self.id_input.setFocus()
    
    def _on_login(self):
        """로그인 버튼 클릭"""
        user_id = self.id_input.text().strip()
        password = self.pw_input.text().strip()
        
        if not user_id:
            QMessageBox.warning(self, "경고", "사용자 ID를 입력하세요.")
            return
        
        if not password:
            QMessageBox.warning(self, "경고", "비밀번호를 입력하세요.")
            return
        
        # 로그인 버튼 비활성화
        self.login_btn.setEnabled(False)
        self.login_btn.setText("인증 중...")
        
        # 인증 요청
        result = self.auth_client.login(user_id, password)
        
        if result.get('success'):
            self.token = result.get('token')
            self.user_id = user_id
            self.accept()  # 다이얼로그 닫기
        else:
            error_msg = result.get('message', '인증 실패')
            QMessageBox.critical(self, "인증 실패", error_msg)
            self.login_btn.setEnabled(True)
            self.login_btn.setText("로그인")
            self.pw_input.clear()
            self.pw_input.setFocus()
    
    def get_token(self) -> str:
        """인증 토큰 반환"""
        return self.token
    
    def get_user_id(self) -> str:
        """사용자 ID 반환"""
        return self.user_id


