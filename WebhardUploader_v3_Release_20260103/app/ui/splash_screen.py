"""
프로그램 시작 스플래시 화면
"""
import random
from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel, QProgressBar, QApplication
from PySide6.QtCore import Qt, QTimer
from pathlib import Path


class SplashScreen(QWidget):
    """프로그램 시작 스플래시 화면"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowFlags(Qt.WindowStaysOnTopHint | Qt.FramelessWindowHint)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self._build_ui()
        
        # 랜덤 시간 설정 (5-10초)
        self.duration = random.randint(5, 10)
        self._start_progress()
    
    def showEvent(self, event):
        """화면 표시 시 중앙 배치"""
        super().showEvent(event)
        # 화면 중앙 배치
        try:
            screen = QApplication.primaryScreen().geometry()
            self.move(
                (screen.width() - self.width()) // 2,
                (screen.height() - self.height()) // 2
            )
        except:
            pass
    
    def _build_ui(self):
        self.setFixedSize(500, 350)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        # 메인 컨테이너
        container = QWidget()
        container.setStyleSheet("""
            QWidget {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #1a1a2e, stop:1 #16213e);
                border-radius: 20px;
                border: 3px solid rgba(255, 255, 255, 0.3);
            }
        """)
        container_layout = QVBoxLayout(container)
        container_layout.setContentsMargins(40, 40, 40, 40)
        container_layout.setSpacing(25)
        
        # 로고/제목
        title = QLabel("UPLOADFACTORY")
        title.setStyleSheet("""
            QLabel {
                color: #ffffff;
                font-size: 32px;
                font-weight: bold;
                background: transparent;
            }
        """)
        title.setAlignment(Qt.AlignCenter)
        container_layout.addWidget(title)
        
        # 부제목
        subtitle = QLabel("웹하드 업로드 자동화 도구")
        subtitle.setStyleSheet("""
            QLabel {
                color: #ffd6cf;
                font-size: 16px;
                background: transparent;
            }
        """)
        subtitle.setAlignment(Qt.AlignCenter)
        container_layout.addWidget(subtitle)
        
        container_layout.addStretch()
        
        # 준비 중 메시지
        message = QLabel("프로그램 세팅 준비 중...")
        message.setStyleSheet("""
            QLabel {
                color: #ffffff;
                font-size: 18px;
                font-weight: bold;
                background: transparent;
            }
        """)
        message.setAlignment(Qt.AlignCenter)
        container_layout.addWidget(message)
        
        # 프로그래스 바
        self.progress = QProgressBar()
        self.progress.setRange(0, 100)
        self.progress.setValue(0)
        self.progress.setTextVisible(False)
        self.progress.setStyleSheet("""
            QProgressBar {
                border: 2px solid rgba(255, 255, 255, 0.3);
                border-radius: 10px;
                background: rgba(255, 255, 255, 0.1);
                height: 20px;
            }
            QProgressBar::chunk {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #4CAF50, stop:1 #45a049);
                border-radius: 8px;
            }
        """)
        container_layout.addWidget(self.progress)
        
        container_layout.addStretch()
        
        # 버전 정보 (동적 날짜)
        from app.core.license_check import get_expiry_date
        expiry_date = get_expiry_date()
        expiry_str = expiry_date.strftime("%Y-%m-%d")
        version = QLabel(f"테스트용 라이센스 - {expiry_str}까지")
        version.setStyleSheet("""
            QLabel {
                color: #ffcdd2;
                font-size: 11px;
                background: transparent;
            }
        """)
        version.setAlignment(Qt.AlignCenter)
        container_layout.addWidget(version)
        
        layout.addWidget(container)
    
    def _start_progress(self):
        """프로그래스 바 애니메이션 시작"""
        self.progress_value = 0
        self.timer = QTimer()
        self.timer.timeout.connect(self._update_progress)
        interval = (self.duration * 1000) // 100  # 100단계로 나눔
        self.timer.start(interval)
    
    def _update_progress(self):
        """프로그래스 바 업데이트"""
        self.progress_value += 1
        if self.progress_value <= 100:
            self.progress.setValue(self.progress_value)
        else:
            self.timer.stop()
            # 100% 도달해도 자동으로 닫지 않음 (외부에서 닫음)
    
    def closeEvent(self, event):
        """닫기 이벤트"""
        if hasattr(self, 'timer'):
            self.timer.stop()
        event.accept()

