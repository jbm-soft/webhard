"""
임시테스트 화면 - 각 사이트별 로딩 상황 표시 (파일명, 대분류, 소분류 포함)
"""
import random
import time
import os
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
    QProgressBar, QFrame, QScrollArea, QGridLayout
)
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QFont, QColor, QKeySequence, QShortcut
from core.site_config import load_sites_yaml


class SiteLoadingCard(QFrame):
    """사이트별 로딩 카드 (파일명, 대분류, 소분류 표시)"""
    
    def __init__(self, site_name, parent=None, disabled=False):
        super().__init__(parent)
        self.site_name = site_name
        self.disabled = disabled
        self.status = "업로드 프로그램 대기중"
        self.progress = 0
        self.upload_progress = 0  # 업로드 진행률 (두 번째 게이지)
        self.stage = "waiting"  # waiting, preparing, uploading, complete, error
        self.speed_multiplier = random.uniform(0.8, 1.5)  # 사이트별 속도 차이
        self.file_name = ""
        self.category = ""
        self.subcategory = ""
        self._build_ui()
    
    def _build_ui(self):
        """UI 구성"""
        self.setObjectName("SiteCard")
        self.setStyleSheet("""
            QFrame#SiteCard {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 rgba(255, 255, 255, 0.08),
                    stop:1 rgba(255, 255, 255, 0.03));
                border: 1px solid rgba(255, 255, 255, 0.15);
                border-radius: 12px;
                padding: 0px;
            }
            QFrame#SiteCard:hover {
                border: 1px solid rgba(74, 144, 226, 0.4);
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 rgba(74, 144, 226, 0.1),
                    stop:1 rgba(74, 144, 226, 0.05));
            }
        """)
        
        layout = QVBoxLayout(self)
        layout.setSpacing(12)
        layout.setContentsMargins(18, 18, 18, 18)
        
        # 사이트명
        display_name = f"{self.site_name} (쉐어박스 통합)" if self.disabled else self.site_name
        self.name_label = QLabel(display_name)
        label_style = """
            font-size: 17px;
            font-weight: bold;
            padding-bottom: 5px;
        """
        if self.disabled:
            label_style += "color: #808080;"
        else:
            label_style += "color: #ffffff;"
        self.name_label.setStyleSheet(label_style)
        layout.addWidget(self.name_label)
        
        # 파일명
        self.file_label = QLabel("파일: -")
        self.file_label.setStyleSheet("""
            font-size: 12px;
            color: rgba(255, 255, 255, 0.6);
            padding: 2px 0px;
        """)
        layout.addWidget(self.file_label)
        
        # 대분류/소분류
        self.category_label = QLabel("분류: -")
        self.category_label.setStyleSheet("""
            font-size: 11px;
            color: rgba(255, 255, 255, 0.5);
            padding: 2px 0px;
        """)
        layout.addWidget(self.category_label)
        
        # 상태 텍스트
        self.status_label = QLabel("업로드 프로그램 대기중")
        self.status_label.setStyleSheet("""
            font-size: 13px;
            color: rgba(255, 255, 255, 0.7);
            padding-top: 5px;
        """)
        layout.addWidget(self.status_label)
        
        # 진행 바 (준비 단계)
        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)
        self.progress_bar.setTextVisible(True)
        self.progress_bar.setStyleSheet("""
            QProgressBar {
                border: 1px solid rgba(255, 255, 255, 0.25);
                border-radius: 6px;
                background-color: rgba(0, 0, 0, 0.25);
                text-align: center;
                color: white;
                font-size: 11px;
                font-weight: bold;
                height: 24px;
            }
            QProgressBar::chunk {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #4a90e2, stop:1 #5ba3f5);
                border-radius: 5px;
            }
        """)
        layout.addWidget(self.progress_bar)
        
        # 진행 바 (업로드 단계)
        self.upload_progress_bar = QProgressBar()
        self.upload_progress_bar.setRange(0, 100)
        self.upload_progress_bar.setValue(0)
        self.upload_progress_bar.setTextVisible(True)
        self.upload_progress_bar.setStyleSheet("""
            QProgressBar {
                border: 1px solid rgba(255, 255, 255, 0.25);
                border-radius: 6px;
                background-color: rgba(0, 0, 0, 0.25);
                text-align: center;
                color: white;
                font-size: 11px;
                font-weight: bold;
                height: 24px;
            }
            QProgressBar::chunk {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #52c41a, stop:1 #73d13d);
                border-radius: 5px;
            }
        """)
        self.upload_progress_bar.setVisible(False)  # 처음에는 숨김
        layout.addWidget(self.upload_progress_bar)
    
    def set_upload_info(self, file_name, category, subcategory):
        """업로드 정보 설정"""
        self.file_name = file_name
        self.category = category
        self.subcategory = subcategory
        
        # 파일명 표시 (긴 경우 잘라서)
        display_file = file_name if len(file_name) <= 25 else file_name[:22] + "..."
        self.file_label.setText(f"파일: {display_file}")
        self.file_label.setStyleSheet("""
            font-size: 12px;
            color: rgba(255, 255, 255, 0.8);
            padding: 2px 0px;
        """)
        
        # 분류 표시
        if category and subcategory:
            self.category_label.setText(f"분류: {category} > {subcategory}")
        elif category:
            self.category_label.setText(f"분류: {category}")
        else:
            self.category_label.setText("분류: -")
        self.category_label.setStyleSheet("""
            font-size: 11px;
            color: rgba(255, 255, 255, 0.65);
            padding: 2px 0px;
        """)
    
    def update_status(self, status, progress=0, upload_progress=0):
        """상태 업데이트"""
        self.status = status
        self.progress = progress
        self.upload_progress = upload_progress
        self.progress_bar.setValue(progress)
        self.upload_progress_bar.setValue(upload_progress)
        
        # 상태에 따른 색상 변경
        if status == "업로드 프로그램 대기중":
            self.stage = "waiting"
            self.status_label.setText("업로드 프로그램 대기중")
            self.status_label.setStyleSheet("font-size: 13px; color: rgba(255, 255, 255, 0.5); padding-top: 5px;")
            self.progress_bar.setVisible(True)
            self.upload_progress_bar.setVisible(False)
            self.progress_bar.setStyleSheet("""
                QProgressBar {
                    border: 1px solid rgba(255, 255, 255, 0.25);
                    border-radius: 6px;
                    background-color: rgba(0, 0, 0, 0.25);
                    text-align: center;
                    color: white;
                    font-size: 11px;
                    font-weight: bold;
                    height: 24px;
                }
                QProgressBar::chunk {
                    background: rgba(74, 144, 226, 0.2);
                    border-radius: 5px;
                }
            """)
        elif status == "준비 중":
            self.stage = "preparing"
            self.status_label.setText(f"준비 중... {progress}%")
            self.status_label.setStyleSheet("font-size: 13px; color: #4a90e2; font-weight: bold; padding-top: 5px;")
            self.progress_bar.setVisible(True)
            self.upload_progress_bar.setVisible(False)
            self.progress_bar.setStyleSheet("""
                QProgressBar {
                    border: 1px solid rgba(255, 255, 255, 0.25);
                    border-radius: 6px;
                    background-color: rgba(0, 0, 0, 0.25);
                    text-align: center;
                    color: white;
                    font-size: 11px;
                    font-weight: bold;
                    height: 24px;
                }
                QProgressBar::chunk {
                    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                        stop:0 #4a90e2, stop:1 #5ba3f5);
                    border-radius: 5px;
                }
            """)
        elif status == "업로드 중":
            self.stage = "uploading"
            self.status_label.setText(f"업로드 중... {upload_progress}%")
            self.status_label.setStyleSheet("font-size: 13px; color: #52c41a; font-weight: bold; padding-top: 5px;")
            self.progress_bar.setVisible(True)
            self.upload_progress_bar.setVisible(True)
            self.progress_bar.setStyleSheet("""
                QProgressBar {
                    border: 1px solid rgba(255, 255, 255, 0.25);
                    border-radius: 6px;
                    background-color: rgba(0, 0, 0, 0.25);
                    text-align: center;
                    color: white;
                    font-size: 11px;
                    font-weight: bold;
                    height: 24px;
                }
                QProgressBar::chunk {
                    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                        stop:0 #52c41a, stop:1 #73d13d);
                    border-radius: 5px;
                }
            """)
        elif status == "완료":
            self.stage = "complete"
            self.status_label.setText("완료")
            self.status_label.setStyleSheet("font-size: 13px; color: #52c41a; font-weight: bold; padding-top: 5px;")
            self.progress_bar.setVisible(True)
            self.upload_progress_bar.setVisible(True)
            self.progress_bar.setStyleSheet("""
                QProgressBar {
                    border: 1px solid rgba(255, 255, 255, 0.25);
                    border-radius: 6px;
                    background-color: rgba(0, 0, 0, 0.25);
                    text-align: center;
                    color: white;
                    font-size: 11px;
                    font-weight: bold;
                    height: 24px;
                }
                QProgressBar::chunk {
                    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                        stop:0 #52c41a, stop:1 #73d13d);
                    border-radius: 5px;
                }
            """)
        elif status == "오류":
            self.stage = "error"
            self.status_label.setText("오류 발생")
            self.status_label.setStyleSheet("font-size: 13px; color: #ff4d4f; font-weight: bold; padding-top: 5px;")
            self.progress_bar.setVisible(True)
            self.upload_progress_bar.setVisible(False)
            self.progress_bar.setStyleSheet("""
                QProgressBar {
                    border: 1px solid rgba(255, 255, 255, 0.25);
                    border-radius: 6px;
                    background-color: rgba(0, 0, 0, 0.25);
                    text-align: center;
                    color: white;
                    font-size: 11px;
                    font-weight: bold;
                    height: 24px;
                }
                QProgressBar::chunk {
                    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                        stop:0 #ff4d4f, stop:1 #ff7875);
                    border-radius: 5px;
                }
            """)


class TestDemoTab(QWidget):
    """임시테스트 탭 - 각 사이트별 로딩 상황"""
    
    def __init__(self):
        super().__init__()
        self.site_cards = {}
        self.is_running = False
        self.timer = QTimer()
        self.timer.timeout.connect(self._update_loading)
        self.site_queue = []
        self.current_processing_index = 0
        self.last_site_start_time = 0
        self.site_start_delay = 4.5
        self._build_ui()
        self._setup_key_shortcut()
    
    def _build_ui(self):
        """UI 구성"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(25, 25, 25, 25)
        layout.setSpacing(18)
        
        # 헤더
        header = QWidget()
        header.setStyleSheet("""
            QWidget {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 rgba(74, 144, 226, 0.15),
                    stop:1 rgba(74, 144, 226, 0.05));
                border: 1px solid rgba(74, 144, 226, 0.2);
                border-radius: 10px;
                padding: 15px;
            }
        """)
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(15, 10, 15, 10)
        header_layout.setSpacing(15)
        
        # 제목
        title = QLabel("임시테스트 - 사이트별 업로드 현황")
        title_font = QFont("맑은 고딕", 22, QFont.Bold)
        title.setFont(title_font)
        title.setStyleSheet("color: #ffffff;")
        header_layout.addWidget(title)
        
        header_layout.addStretch()
        
        layout.addWidget(header)
        
        # 통계 정보
        stats_widget = QWidget()
        stats_widget.setStyleSheet("""
            QWidget {
                background-color: rgba(255, 255, 255, 0.05);
                border: 1px solid rgba(255, 255, 255, 0.1);
                border-radius: 8px;
                padding: 12px;
            }
        """)
        stats_layout = QHBoxLayout(stats_widget)
        stats_layout.setContentsMargins(15, 8, 15, 8)
        stats_layout.setSpacing(25)
        
        self.total_label = QLabel("전체: 0")
        self.total_label.setStyleSheet("color: rgba(255, 255, 255, 0.8); font-size: 13px; font-weight: bold;")
        stats_layout.addWidget(self.total_label)
        
        self.loading_label = QLabel("로딩 중: 0")
        self.loading_label.setStyleSheet("color: #4a90e2; font-size: 13px; font-weight: bold;")
        stats_layout.addWidget(self.loading_label)
        
        self.complete_label = QLabel("완료: 0")
        self.complete_label.setStyleSheet("color: #52c41a; font-size: 13px; font-weight: bold;")
        stats_layout.addWidget(self.complete_label)
        
        self.error_label = QLabel("오류: 0")
        self.error_label.setStyleSheet("color: #ff4d4f; font-size: 13px; font-weight: bold;")
        stats_layout.addWidget(self.error_label)
        
        stats_layout.addStretch()
        
        layout.addWidget(stats_widget)
        
        # 스크롤 영역
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QScrollArea.Shape.NoFrame)
        scroll.setStyleSheet("""
            QScrollArea {
                background-color: transparent;
                border: none;
            }
            QScrollBar:vertical {
                background: rgba(255, 255, 255, 0.1);
                width: 10px;
                border-radius: 5px;
            }
            QScrollBar::handle:vertical {
                background: rgba(255, 255, 255, 0.3);
                border-radius: 5px;
                min-height: 20px;
            }
            QScrollBar::handle:vertical:hover {
                background: rgba(255, 255, 255, 0.5);
            }
        """)
        
        # 사이트 카드 컨테이너
        self.cards_container = QWidget()
        self.cards_layout = QGridLayout(self.cards_container)
        self.cards_layout.setSpacing(18)
        self.cards_layout.setContentsMargins(0, 0, 0, 0)
        
        # 사이트 목록 로드
        sites = load_sites_yaml()
        site_names = [site.get('key', '') for site in sites if site.get('key')]
        
        if not site_names:
            # 기본 사이트 목록
            site_names = [
                "메가파일", "스마트파일", "빅파일", "파일시티", "미투디스크",
                "파일조", "쉐어박스", "파일썬", "파일캐스트", "파일몽",
                "파일스타", "싸다파일", "예스파일"
            ]
        
        # 카드 생성
        cols = 3
        for idx, site_name in enumerate(site_names):
            # 파일스타는 쉐어박스와 통합이관으로 비활성화
            is_filestar = site_name == "파일스타"
            card = SiteLoadingCard(site_name, disabled=is_filestar)
            if is_filestar:
                # 파일스타 카드 비활성화 및 회색 처리
                card.setEnabled(False)
                card.setStyleSheet("""
                    QFrame#SiteCard {
                        background-color: rgba(128, 128, 128, 0.3);
                        opacity: 0.5;
                        border: 1px solid rgba(128, 128, 128, 0.5);
                    }
                """)
            self.site_cards[site_name] = card
            row = idx // cols
            col = idx % cols
            self.cards_layout.addWidget(card, row, col)
        
        scroll.setWidget(self.cards_container)
        layout.addWidget(scroll)
        
        # 통계 업데이트
        self._update_stats()
    
    def _setup_key_shortcut(self):
        """F12 키 단축키 설정"""
        shortcut = QShortcut(QKeySequence(Qt.Key.Key_F12), self)
        shortcut.activated.connect(self._start_upload_sequence)
    
    def _start_upload_sequence(self):
        """F12 키로 업로드 시퀀스 시작"""
        if self.is_running:
            return
        
        # 모든 사이트를 큐에 추가 (업로드 정보가 있는 경우 우선, 없으면 모든 사이트)
        sites_with_info = [
            site_name for site_name, card in self.site_cards.items()
            if card.file_name
        ]
        
        if sites_with_info:
            self.site_queue = sites_with_info
        else:
            self.site_queue = list(self.site_cards.keys())
        
        if not self.site_queue:
            return
        
        self.current_processing_index = 0
        self.last_site_start_time = time.time()
        self.is_running = True
        self.timer.start(100)
        
        # 첫 번째 사이트 시작
        first_site = self.site_queue[0]
        if first_site in self.site_cards:
            self.site_cards[first_site].update_status("준비 중", 0)
            self.last_site_start_time = time.time()
            self.current_processing_index = 0
            self._update_stats()
    
    def add_upload_info(self, site_name, file_name, category, subcategory, file_path=""):
        """업로드 정보 추가 (업로드 테스트 탭에서 호출)"""
        if site_name in self.site_cards:
            card = self.site_cards[site_name]
            card.set_upload_info(file_name, category, subcategory)
            card.update_status("업로드 프로그램 대기중", 0)
            self._update_stats()
    
    def _update_loading(self):
        """로딩 상황 업데이트 (순차적으로 4~5초 간격으로 진행, 두 단계 게이지)"""
        if not self.is_running:
            return
        
        current_time = time.time()
        
        # 순차적으로 다음 사이트 시작 (4~5초 간격)
        if (self.current_processing_index + 1 < len(self.site_queue) and 
            current_time - self.last_site_start_time >= self.site_start_delay):
            self.current_processing_index += 1
            next_site = self.site_queue[self.current_processing_index]
            if next_site in self.site_cards:
                self.site_cards[next_site].update_status("준비 중", 0)
                self.last_site_start_time = current_time
        
        # 각 사이트별로 로딩 진행
        for site_name, card in self.site_cards.items():
            if site_name not in self.site_queue:
                continue
                
            current_status = card.status
            current_progress = card.progress
            current_upload_progress = card.upload_progress
            
            # 사이트별 속도 차이 적용
            speed = int(1 * card.speed_multiplier)
            
            if current_status == "업로드 프로그램 대기중":
                pass
            elif current_status == "준비 중":
                # 첫 번째 게이지 (준비 단계)
                new_progress = min(100, current_progress + random.randint(speed, speed + 1))
                card.update_status("준비 중", new_progress)
                
                # 준비 완료되면 업로드 단계로 전환
                if new_progress >= 100:
                    card.progress = 100
                    card.upload_progress = 0
                    card.update_status("업로드 중", 100, 0)
            elif current_status == "업로드 중":
                # 두 번째 게이지 (업로드 단계)
                new_upload_progress = min(100, current_upload_progress + random.randint(speed, speed + 1))
                card.update_status("업로드 중", 100, new_upload_progress)
                
                # 업로드 완료
                if new_upload_progress >= 100:
                    if random.random() < 0.95:
                        card.update_status("완료", 100, 100)
                    else:
                        card.update_status("오류", 100, 0)
            elif current_status == "완료":
                pass
            elif current_status == "오류":
                pass
        
        # 모든 사이트가 완료되었는지 확인
        queue_sites_status = [
            self.site_cards[site_name].status 
            for site_name in self.site_queue 
            if site_name in self.site_cards
        ]
        
        if (len(queue_sites_status) > 0 and 
            all(status in ["완료", "오류"] for status in queue_sites_status)):
            self.is_running = False
            self.timer.stop()
            self.site_queue = []
            self.current_processing_index = 0
        
        self._update_stats()
    
    def _update_stats(self):
        """통계 업데이트"""
        total = len(self.site_cards)
        loading = sum(1 for card in self.site_cards.values() 
                     if card.status in ["준비 중", "업로드 중"])
        complete = sum(1 for card in self.site_cards.values() if card.status == "완료")
        error = sum(1 for card in self.site_cards.values() if card.status == "오류")
        
        self.total_label.setText(f"전체: {total}")
        self.loading_label.setText(f"로딩 중: {loading}")
        self.complete_label.setText(f"완료: {complete}")
        self.error_label.setText(f"오류: {error}")
