"""
업로드 현황 탭 - 업로드 진행 상태 모니터링 (사이트별 탭 구조)
"""
import os
import json
from datetime import datetime
from pathlib import Path
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, 
    QTableWidget, QTableWidgetItem, QHeaderView, QGroupBox,
    QComboBox, QTextEdit, QTabWidget, QAbstractItemView, QMessageBox
)
from PySide6.QtCore import Qt, QTimer, QThread, Signal
from PySide6.QtGui import QColor
from app.tabs.upload_history_worker import UploadHistoryWorker
from core.site_config import load_sites_yaml

class UploadStatusTab(QWidget):
    """업로드 현황 보기 탭 (사이트별 탭 구조)"""
    _instance = None  # 전역 인스턴스 참조
    
    @classmethod
    def get_instance(cls):
        """전역 인스턴스 반환"""
        return cls._instance
    
    def __init__(self, parent=None):
        super().__init__(parent)
        
        self.upload_history = []  # 업로드 기록 저장 (누적) - 초기에는 비워둠
        self.status_file = Path(__file__).parent.parent.parent / "logs" / "upload_status.json"
        self.history_worker = None  # 업로드 내역 조회 워커
        
        # 사이트별 기록 저장 (사이트 키 -> 기록 리스트)
        self.site_records = {}  # {site_key: [records...]}
        
        self._build_ui()
        # 초기 데이터 로드 (실제 업로드 기록 포함)
        self._load_history()
        # 모든 사이트 탭을 미리 생성
        self._update_site_tabs()
        
        # 주기적으로 상태 업데이트 (30초마다)
        self.timer = QTimer(self)
        self.timer.timeout.connect(self._refresh_status)
        from PySide6.QtCore import QTimer as SingleShotTimer
        SingleShotTimer.singleShot(1000, lambda: self.timer.start(30000) if self.isVisible() else None)
        
        # 전역 참조를 위한 클래스 변수 (업로드 테스트 탭에서 접근 가능하도록)
        UploadStatusTab._instance = self
    
    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(10)
        
        # 상단 필터 및 정렬 그룹
        filter_group = QGroupBox("필터 및 정렬")
        filter_group.setStyleSheet("font-weight: bold; font-size: 13px; padding-top: 10px;")
        filter_layout = QHBoxLayout()
        filter_layout.setContentsMargins(10, 15, 10, 10)
        filter_layout.setSpacing(10)
        
        filter_layout.addWidget(QLabel("정렬:"))
        self.sort_combo = QComboBox()
        self.sort_combo.addItems(["날짜순 (최신)", "날짜순 (과거)", "제목순 (가나다)", "제목순 (역순)"])
        self.sort_combo.currentTextChanged.connect(self._apply_filters)
        filter_layout.addWidget(self.sort_combo)
        
        self.btn_refresh = QPushButton("새로고침")
        self.btn_refresh.setStyleSheet("""
            QPushButton {
                background-color: #2196F3;
                color: white;
                font-weight: bold;
                padding: 8px 15px;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #1976D2;
            }
        """)
        self.btn_refresh.clicked.connect(self._refresh_status)
        filter_layout.addWidget(self.btn_refresh)
        
        self.btn_clear_all = QPushButton("모두 지우기")
        self.btn_clear_all.setStyleSheet("""
            QPushButton {
                background-color: #f44336;
                color: white;
                font-weight: bold;
                padding: 8px 15px;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #d32f2f;
            }
        """)
        self.btn_clear_all.clicked.connect(self._clear_all_history)
        filter_layout.addWidget(self.btn_clear_all)
        
        filter_layout.addStretch()
        filter_group.setLayout(filter_layout)
        layout.addWidget(filter_group)
        
        # 사이트별 탭 위젯
        self.site_tabs = QTabWidget()
        self.site_tabs.setStyleSheet("""
            QTabWidget::pane {
                border: 1px solid #ddd;
                border-radius: 4px;
                background: white;
            }
            QTabBar::tab {
                background: #f0f0f0;
                color: #333;
                padding: 8px 20px;
                margin-right: 2px;
                border-top-left-radius: 4px;
                border-top-right-radius: 4px;
            }
            QTabBar::tab:selected {
                background: white;
                color: #2196F3;
                font-weight: bold;
            }
            QTabBar::tab:hover {
                background: #e0e0e0;
            }
        """)
        layout.addWidget(self.site_tabs, 1)
        
        # 하단 상세 정보
        detail_group = QGroupBox("상세 정보")
        detail_group.setStyleSheet("font-weight: bold; font-size: 13px; padding-top: 10px;")
        detail_layout = QVBoxLayout()
        detail_layout.setContentsMargins(10, 15, 10, 10)
        
        self.detail_text = QTextEdit()
        self.detail_text.setReadOnly(True)
        self.detail_text.setMaximumHeight(120)
        self.detail_text.setStyleSheet("""
            QTextEdit {
                background: white;
                border: 1px solid #ddd;
                border-radius: 4px;
                color: #333;
                font-size: 11px;
            }
        """)
        detail_layout.addWidget(self.detail_text)
        detail_group.setLayout(detail_layout)
        layout.addWidget(detail_group)
    
    def _create_site_table(self, site_key):
        """사이트별 테이블 생성"""
        table = QTableWidget(0, 4)
        table.setHorizontalHeaderLabels([
            "날짜/시간", "제목", "파일명", "메모"
        ])
        
        # 헤더 설정
        header = table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeToContents)  # 날짜/시간
        header.setSectionResizeMode(1, QHeaderView.Stretch)  # 제목
        header.setSectionResizeMode(2, QHeaderView.ResizeToContents)  # 파일명
        header.setSectionResizeMode(3, QHeaderView.Stretch)  # 메모
        
        # 테이블 스타일
        table.setAlternatingRowColors(True)
        table.setSelectionBehavior(QAbstractItemView.SelectRows)
        table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        table.setStyleSheet("""
            QTableWidget {
                border: 1px solid #ddd;
                border-radius: 4px;
                background: white;
                gridline-color: #e0e0e0;
            }
            QTableWidget::item {
                padding: 5px;
                color: #000000;
                font-size: 13px;
                font-weight: 500;
            }
            QTableWidget::item:selected {
                background: #e3f2fd;
            }
            QHeaderView::section {
                background: #f5f5f5;
                padding: 8px;
                border: none;
                border-bottom: 2px solid #ddd;
                font-weight: bold;
                color: #000000;
            }
        """)
        
        # 선택 이벤트 연결
        table.itemSelectionChanged.connect(lambda: self._on_table_selection_changed(site_key))
        
        return table
    
    def _update_site_tabs(self):
        """사이트별 탭 업데이트 - 모든 사이트 탭 생성"""
        from core.site_config import load_sites_yaml
        
        # 모든 사이트 키 수집 (업로드 기록 + 사이트 설정)
        all_sites = set()
        
        # 1. 업로드 기록에서 사이트 키 수집
        for record in self.upload_history:
            site_key = record.get("site_key", "기타")
            all_sites.add(site_key)
        
        # 2. 사이트 설정에서 모든 사이트 키 추가
        try:
            sites = load_sites_yaml()
            for site in sites:
                site_key = site.get('key', '')
                if site_key:
                    all_sites.add(site_key)
        except Exception as e:
            print(f"사이트 설정 로드 실패: {e}")
        
        # 기존 탭 제거
        while self.site_tabs.count() > 0:
            self.site_tabs.removeTab(0)
        
        # 사이트별 탭 생성 (기록이 없어도 모든 사이트 탭 생성)
        for site_key in sorted(all_sites):
            table = self._create_site_table(site_key)
            self.site_tabs.addTab(table, site_key)
            self._update_site_table(site_key)
    
    def _update_site_table(self, site_key):
        """특정 사이트 테이블 업데이트"""
        # 해당 사이트의 테이블 찾기
        tab_index = -1
        for i in range(self.site_tabs.count()):
            if self.site_tabs.tabText(i) == site_key:
                tab_index = i
                break
        
        if tab_index < 0:
            return
        
        table = self.site_tabs.widget(tab_index)
        if not table:
            return
        
        # 해당 사이트의 기록만 필터링
        site_records = [r for r in self.upload_history if r.get("site_key") == site_key]
        
        # 정렬 적용
        sort_type = self.sort_combo.currentText()
        if sort_type == "날짜순 (최신)":
            site_records.sort(key=lambda x: x.get("timestamp", ""), reverse=True)
        elif sort_type == "날짜순 (과거)":
            site_records.sort(key=lambda x: x.get("timestamp", ""), reverse=False)
        elif sort_type == "제목순 (가나다)":
            site_records.sort(key=lambda x: x.get("title", ""), reverse=False)
        elif sort_type == "제목순 (역순)":
            site_records.sort(key=lambda x: x.get("title", ""), reverse=True)
        
        # 테이블 업데이트
        table.blockSignals(True)
        table.setRowCount(0)
        
        for record in site_records:
            row = table.rowCount()
            table.insertRow(row)
            
            # 날짜/시간
            timestamp = record.get("timestamp", "")
            date_item = QTableWidgetItem(timestamp)
            date_item.setData(Qt.UserRole, record)  # 전체 기록 저장
            table.setItem(row, 0, date_item)
            
            # 제목
            title_item = QTableWidgetItem(record.get("title", ""))
            table.setItem(row, 1, title_item)
            
            # 파일명 (첫 번째 파일명 또는 파일 개수)
            files = record.get("files", [])
            if files:
                if len(files) == 1:
                    filename = os.path.basename(files[0])
                else:
                    filename = f"{len(files)}개 파일"
            else:
                filename = "-"
            file_item = QTableWidgetItem(filename)
            table.setItem(row, 2, file_item)
            
            # 메모 (상세 정보 요약)
            detail = record.get("detail", "")
            memo_item = QTableWidgetItem(detail[:100] + "..." if len(detail) > 100 else detail)
            table.setItem(row, 3, memo_item)
        
        table.blockSignals(False)
    
    def _apply_filters(self):
        """필터 및 정렬 적용"""
        current_tab = self.site_tabs.currentIndex()
        if current_tab >= 0:
            site_key = self.site_tabs.tabText(current_tab)
            self._update_site_table(site_key)
    
    def _on_table_selection_changed(self, site_key):
        """테이블 선택 변경 시 상세 정보 표시"""
        try:
            tab_index = -1
            for i in range(self.site_tabs.count()):
                if self.site_tabs.tabText(i) == site_key:
                    tab_index = i
                    break
            
            if tab_index < 0:
                return
            
            table = self.site_tabs.widget(tab_index)
            if not table:
                return
            
            selected = table.selectedItems()
            if not selected:
                self.detail_text.clear()
                return
            
            row = selected[0].row()
            date_item = table.item(row, 0)
            if not date_item:
                return
            
            record = date_item.data(Qt.UserRole)
            if not record:
                return
            
            # 상세 정보 표시
            detail = f"""
<b>업로드 정보</b><br>
날짜/시간: {record.get('timestamp', '')}<br>
사이트: {record.get('site_key', '')}<br>
제목: {record.get('title', '')}<br>
<br>
<b>파일 목록:</b><br>
"""
            files = record.get("files", [])
            for i, file_path in enumerate(files[:20], 1):  # 최대 20개만 표시
                filename = os.path.basename(file_path) if isinstance(file_path, str) else str(file_path)
                detail += f"{i}. {filename}<br>"
            if len(files) > 20:
                detail += f"... 외 {len(files) - 20}개<br>"
            
            if record.get('detail'):
                detail += f"<br><b>상세:</b><br>{record['detail']}"
            
            self.detail_text.setHtml(detail)
        except Exception as e:
            print(f"선택 변경 처리 오류: {e}")
            import traceback
            traceback.print_exc()
    
    def add_upload_record(self, site_key, title, files, status="진행중", progress=0, detail=""):
        """업로드 기록 추가 (누적)"""
        # 파일명 기준으로 중복 체크 (같은 파일명이면 업데이트)
        files_list = files if isinstance(files, list) else [files]
        file_names = [os.path.basename(f) for f in files_list if f]
        
        # 기존 기록 찾기 (사이트, 제목, 파일명 기준)
        existing = None
        for record in self.upload_history:
            record_files = record.get("files", [])
            record_file_names = [os.path.basename(f) for f in record_files if f]
            if (record.get("site_key") == site_key and 
                record.get("title") == title and
                set(file_names) == set(record_file_names)):
                existing = record
                break
        
        if existing:
            # 기존 기록 업데이트
            existing["status"] = status
            existing["progress"] = progress
            existing["detail"] = detail
            existing["timestamp"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        else:
            # 새 기록 추가
            record = {
                "id": len(self.upload_history),
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "site_key": site_key,
                "title": title,
                "files": files_list,
                "status": status,  # 진행중, 완료, 실패
                "progress": progress,  # 0-100
                "detail": detail
            }
            self.upload_history.append(record)
            
            # 메모리 누수 방지: 최대 10000개 기록만 유지
            MAX_HISTORY_RECORDS = 10000
            if len(self.upload_history) > MAX_HISTORY_RECORDS:
                # 타임스탬프 기준으로 정렬 후 오래된 것 삭제
                self.upload_history.sort(key=lambda x: x.get("timestamp", ""), reverse=False)
                self.upload_history = self.upload_history[-MAX_HISTORY_RECORDS:]
        
        self._save_history()
        self._update_all_tables()
    
    def update_upload_record(self, record_id, status=None, progress=None, detail=None):
        """업로드 기록 업데이트"""
        for record in self.upload_history:
            if record.get("id") == record_id:
                if status is not None:
                    record["status"] = status
                if progress is not None:
                    record["progress"] = progress
                if detail is not None:
                    record["detail"] = detail
                record["timestamp"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                break
        self._save_history()
        self._update_all_tables()
    
    def _update_all_tables(self):
        """모든 사이트 탭 업데이트"""
        self._update_site_tabs()
        # 현재 선택된 탭도 업데이트
        current_tab = self.site_tabs.currentIndex()
        if current_tab >= 0:
            site_key = self.site_tabs.tabText(current_tab)
            self._update_site_table(site_key)
    
    def _refresh_status(self):
        """상태 새로고침"""
        try:
            if not self.isVisible():
                return
            self._load_history()
            self._update_all_tables()
        except Exception as e:
            print(f"상태 새로고침 오류: {e}")
            import traceback
            traceback.print_exc()
    
    def _save_history(self):
        """기록 저장"""
        try:
            self.status_file.parent.mkdir(parents=True, exist_ok=True)
            with open(self.status_file, 'w', encoding='utf-8') as f:
                json.dump(self.upload_history, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"기록 저장 실패: {e}")
    
    def _load_history(self):
        """기록 불러오기 (누적) - 메모리 누수 방지: 최대 10000개 기록만 유지"""
        try:
            if self.status_file.exists():
                with open(self.status_file, 'r', encoding='utf-8') as f:
                    loaded_history = json.load(f)
                    # 기존 기록과 병합 (중복 제거)
                    existing_ids = {r.get("id") for r in self.upload_history}
                    for record in loaded_history:
                        if record.get("id") not in existing_ids:
                            self.upload_history.append(record)
                    
                    # 메모리 누수 방지: 최대 10000개 기록만 유지 (오래된 것부터 삭제)
                    MAX_HISTORY_RECORDS = 10000
                    if len(self.upload_history) > MAX_HISTORY_RECORDS:
                        # 타임스탬프 기준으로 정렬 후 오래된 것 삭제
                        self.upload_history.sort(key=lambda x: x.get("timestamp", ""), reverse=False)
                        self.upload_history = self.upload_history[-MAX_HISTORY_RECORDS:]
                        # 정리 후 저장
                        self._save_history()
        except Exception as e:
            print(f"기록 불러오기 실패: {e}")
            if not self.upload_history:
                self.upload_history = []
        
        # 실제 업로드 완료 기록 로드 (submit_content 성공 시)
        try:
            from app.core.upload_history import load_upload_history
            upload_history = load_upload_history()
            for record in upload_history:
                # 중복 체크 (사이트, 제목, 파일명 기준)
                existing = None
                for existing_record in self.upload_history:
                    if (existing_record.get("site_key") == record.get("site_key") and
                        existing_record.get("title") == record.get("title") and
                        existing_record.get("files") == record.get("files")):
                        # 기존 기록 업데이트 (상태를 "업로드"로)
                        existing_record["status"] = "업로드"
                        existing = existing_record
                        break
                
                if not existing:
                    # 새 기록 추가
                    new_record = {
                        "id": len(self.upload_history),
                        "timestamp": record.get("timestamp", ""),
                        "site_key": record.get("site_key", ""),
                        "title": record.get("title", ""),
                        "files": record.get("files", []),
                        "status": "업로드",  # 실제 업로드 완료
                        "progress": 100,
                        "detail": "실제 업로드 완료"
                    }
                    self.upload_history.append(new_record)
        except Exception as e:
            print(f"실제 업로드 기록 로드 실패: {e}")
        
        # 실제 업로드 완료 기록 로드 (submit_content 성공 시)
        try:
            from app.core.upload_history import load_upload_history
            upload_history = load_upload_history()
            for record in upload_history:
                # 중복 체크 (사이트, 제목, 파일명 기준)
                existing = None
                for existing_record in self.upload_history:
                    if (existing_record.get("site_key") == record.get("site_key") and
                        existing_record.get("title") == record.get("title") and
                        existing_record.get("files") == record.get("files")):
                        # 기존 기록 업데이트 (상태를 "업로드"로)
                        existing_record["status"] = "업로드"
                        existing = existing_record
                        break
                
                if not existing:
                    # 새 기록 추가
                    new_record = {
                        "id": len(self.upload_history),
                        "timestamp": record.get("timestamp", ""),
                        "site_key": record.get("site_key", ""),
                        "title": record.get("title", ""),
                        "files": record.get("files", []),
                        "status": "업로드",  # 실제 업로드 완료
                        "progress": 100,
                        "detail": "실제 업로드 완료"
                    }
                    self.upload_history.append(new_record)
                    
                    # 메모리 누수 방지: 최대 10000개 기록만 유지
                    MAX_HISTORY_RECORDS = 10000
                    if len(self.upload_history) > MAX_HISTORY_RECORDS:
                        self.upload_history.sort(key=lambda x: x.get("timestamp", ""), reverse=False)
                        self.upload_history = self.upload_history[-MAX_HISTORY_RECORDS:]
        except Exception as e:
            print(f"실제 업로드 기록 로드 실패: {e}")
    
    def _fetch_upload_history(self):
        """업로드 내역 조회 시작"""
        if self.history_worker and self.history_worker.isRunning():
            return
        
        # 업로드 내역 조회 버튼이 있는 경우에만 동작
        if hasattr(self, 'btn_fetch_history'):
            self.btn_fetch_history.setEnabled(False)
            self.btn_fetch_history.setText("조회 중...")
        
        sites = load_sites_yaml()
        site_keys = [s.get('key') for s in sites if s.get('key')]
        
        self.history_worker = UploadHistoryWorker(site_keys)
        self.history_worker.item_found.connect(self._on_history_item_found)
        self.history_worker.all_done.connect(self._on_history_all_done)
        self.history_worker.error.connect(self._on_history_error)
        self.history_worker.start()
    
    def _on_history_item_found(self, site_key, title, status, detail):
        """업로드 내역 항목 발견"""
        # 파일 정보가 없으므로 제목 기준으로만 체크
        existing = next((r for r in self.upload_history 
                        if r.get("site_key") == site_key and r.get("title") == title), None)
        
        if existing:
            existing["status"] = status
            existing["timestamp"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            existing["detail"] = detail
        else:
            record = {
                "id": len(self.upload_history),
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "site_key": site_key,
                "title": title,
                "files": [],
                "status": status,
                "progress": 100 if status in ["완료", "전송완료"] else 0,
                "detail": detail
            }
            self.upload_history.append(record)
            
            # 메모리 누수 방지: 최대 10000개 기록만 유지
            MAX_HISTORY_RECORDS = 10000
            if len(self.upload_history) > MAX_HISTORY_RECORDS:
                self.upload_history.sort(key=lambda x: x.get("timestamp", ""), reverse=False)
                self.upload_history = self.upload_history[-MAX_HISTORY_RECORDS:]
        
        self._save_history()
        self._update_all_tables()
    
    def _on_history_all_done(self):
        """모든 사이트 조회 완료"""
        if hasattr(self, 'btn_fetch_history'):
            self.btn_fetch_history.setEnabled(True)
            self.btn_fetch_history.setText("업로드 내역 조회")
        self._update_all_tables()
    
    def _on_history_error(self, site_key, error_msg):
        """조회 오류"""
        print(f"[{site_key}] 조회 오류: {error_msg}")
    
    def _clear_all_history(self):
        """모든 업로드 내역 지우기"""
        # 확인 메시지
        reply = QMessageBox.question(
            self,
            "확인",
            "모든 업로드 내역을 삭제하시겠습니까?\n이 작업은 되돌릴 수 없습니다.",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            # 모든 내역 초기화
            self.upload_history = []
            self.site_records = {}
            
            # 파일에서도 삭제
            try:
                if self.status_file.exists():
                    # 빈 리스트로 저장
                    self.status_file.parent.mkdir(parents=True, exist_ok=True)
                    with open(self.status_file, 'w', encoding='utf-8') as f:
                        json.dump([], f, ensure_ascii=False, indent=2)
            except Exception as e:
                print(f"기록 파일 삭제 실패: {e}")
            
            # UI 업데이트
            self._update_all_tables()
            self.detail_text.clear()
            
            QMessageBox.information(
                self,
                "완료",
                "모든 업로드 내역이 삭제되었습니다."
            )
