"""
PySide6 로딩 다이얼로그
준비중입니다... 애니메이션 포함
"""
from PySide6.QtWidgets import QDialog, QVBoxLayout, QHBoxLayout, QLabel, QProgressBar, QPushButton
from PySide6.QtCore import Qt, QTimer, Signal
from PySide6.QtGui import QFont
import logging

logger = logging.getLogger(__name__)


class LoadingDialog(QDialog):
    """준비중 로딩 다이얼로그"""
    
    # 중지 요청 신호
    stop_requested = Signal()
    
    def __init__(self, parent=None, message="준비중입니다"):
        super().__init__(parent)
        self.message = message
        self.dots = ["", ".", "..", "..."]
        self.dot_index = 0
        self.timer = None
        self._setup_ui()
        
    def _setup_ui(self):
        """UI 설정"""
        self.setWindowTitle("준비 중")
        self.setWindowFlags(
            Qt.Dialog | 
            Qt.WindowStaysOnTopHint |  # 항상 위에 표시
            Qt.FramelessWindowHint     # 프레임 없음 (선택사항)
        )
        self.setModal(False)  # 모달 해제하여 중지 버튼 클릭 가능하도록
        self.setFixedSize(300, 150)  # 높이 증가 (중지 버튼 공간)
        
        # 중앙 배치
        if self.parent():
            parent_rect = self.parent().geometry()
            x = parent_rect.x() + (parent_rect.width() - 300) // 2
            y = parent_rect.y() + (parent_rect.height() - 150) // 2
            self.move(x, y)
        
        # 레이아웃
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        # 텍스트 레이블
        self.label = QLabel(f"{self.message}.")
        font = QFont("맑은 고딕", 12)
        font.setBold(True)
        self.label.setFont(font)
        self.label.setAlignment(Qt.AlignCenter)
        self.label.setStyleSheet("color: #ffffff;")
        layout.addWidget(self.label)
        
        # 진행 표시줄
        self.progress = QProgressBar()
        self.progress.setRange(0, 0)  # 무한 진행
        self.progress.setStyleSheet("""
            QProgressBar {
                border: 2px solid rgba(255, 255, 255, 0.3);
                border-radius: 5px;
                background: rgba(255, 255, 255, 0.1);
                text-align: center;
            }
            QProgressBar::chunk {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 rgba(255, 193, 7, 0.8),
                    stop:1 rgba(255, 152, 0, 0.8));
                border-radius: 3px;
            }
        """)
        layout.addWidget(self.progress)
        
        # 중지 버튼
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        self.stop_button = QPushButton("중지")
        self.stop_button.setMinimumWidth(80)
        self.stop_button.setStyleSheet("""
            QPushButton {
                background-color: #dc3545;
                color: white;
                border: none;
                border-radius: 4px;
                padding: 6px 12px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #c82333;
            }
            QPushButton:pressed {
                background-color: #bd2130;
            }
        """)
        self.stop_button.clicked.connect(self._on_stop_clicked)
        btn_layout.addWidget(self.stop_button)
        btn_layout.addStretch()
        layout.addLayout(btn_layout)
        
        # 애니메이션 타이머 (0.5초마다)
        self.timer = QTimer(self)
        self.timer.timeout.connect(self._update_text)
        self.timer.start(500)  # 500ms
    
    def _on_stop_clicked(self):
        """중지 버튼 클릭 시 호출"""
        self.stop_requested.emit()
        self.close()
        
    def _update_text(self):
        """텍스트 애니메이션 업데이트"""
        self.dot_index = (self.dot_index + 1) % len(self.dots)
        self.label.setText(f"{self.message}{self.dots[self.dot_index]}")
        
    def showEvent(self, event):
        """표시 시 애니메이션 시작 및 우상단 위치 고정"""
        # 우상단으로 위치 이동 (작업 방해 방지)
        from PySide6.QtWidgets import QApplication
        screen = QApplication.primaryScreen()
        if screen:
            available_geometry = screen.availableGeometry()  # 작업표시줄 제외한 사용 가능한 영역
            window_width = self.width()
            window_height = self.height()
            
            # 우상단 좌표 계산
            x = available_geometry.width() - window_width - 20  # 오른쪽 여백 20px
            y = available_geometry.y() + 50  # 위쪽 여백 50px
            
            self.move(x, y)
        
        super().showEvent(event)
        if self.timer:
            self.timer.start()
            
    def closeEvent(self, event):
        """닫기 시 타이머 정지"""
        if self.timer:
            self.timer.stop()
        super().closeEvent(event)

