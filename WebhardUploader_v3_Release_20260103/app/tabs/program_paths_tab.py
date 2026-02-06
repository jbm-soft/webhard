"""
프로그램 위치 탭 - 네이티브 업로드 프로그램 경로 설정
"""
from pathlib import Path
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, 
    QLineEdit, QFileDialog, QGroupBox, QGridLayout, QMessageBox,
    QScrollArea, QProgressDialog
)
from PySide6.QtCore import Qt, QThread, Signal
from core.site_config import load_program_paths_yaml, save_program_paths_yaml
from core.program_finder import (
    find_filecast_program, find_bigfile_program, 
    find_me2disk_program, find_filecity_program,
    search_program_in_c_drive
)
import threading

class ProgramPathsTab(QWidget):
    """프로그램 위치 설정 탭"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.program_paths = load_program_paths_yaml()
        self._build_ui()
        self._load_paths()
    
    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(10)
        
        # 설명 라벨
        info_label = QLabel("""
네이티브 업로드 프로그램의 설치 경로를 설정합니다.
자동 탐색이 실패하거나 다른 경로에 설치된 경우 수동으로 설정할 수 있습니다.
경로를 비워두면 자동 탐색을 시도합니다.
        """)
        info_label.setWordWrap(True)
        info_label.setStyleSheet("""
            background: rgba(255, 255, 255, 0.05);
            border: 1px solid rgba(255, 255, 255, 0.1);
            border-radius: 6px;
            padding: 10px;
            color: #ffd6cf;
            font-size: 11px;
        """)
        layout.addWidget(info_label)
        
        # 프로그램 경로 설정 그룹
        paths_group = QGroupBox("프로그램 경로 설정")
        paths_group.setStyleSheet("font-weight: bold; font-size: 13px; padding-top: 10px;")
        paths_layout = QGridLayout()
        paths_layout.setContentsMargins(10, 15, 10, 10)
        paths_layout.setSpacing(10)
        
        # 프로그램 목록
        programs = [
            ("파일캐스트", "FileCastSU.exe", find_filecast_program),
            ("빅파일", "BigFileUploadAuto.exe", find_bigfile_program),
            ("미투디스크", "Me2diskSU.exe", find_me2disk_program),
            ("파일시티", "FileCitySU.exe", find_filecity_program),
        ]
        
        self.path_inputs = {}
        self.auto_find_buttons = {}
        self._deep_search_stop_event = None
        
        for idx, (site_name, exe_name, find_func) in enumerate(programs):
            # 사이트명 라벨
            site_label = QLabel(f"{site_name}:")
            site_label.setStyleSheet("font-weight: bold; font-size: 12px;")
            paths_layout.addWidget(site_label, idx, 0)
            
            # 경로 입력 필드
            path_input = QLineEdit()
            path_input.setPlaceholderText(f"자동 탐색 또는 수동 설정 (예: C:\\Program Files\\...\\{exe_name})")
            path_input.setStyleSheet("""
                QLineEdit {
                    background: rgba(255, 255, 255, 0.1);
                    border: 1px solid rgba(255, 255, 255, 0.2);
                    border-radius: 4px;
                    padding: 6px;
                    color: #ffd6cf;
                }
                QLineEdit:focus {
                    border: 1px solid #fb7185;
                }
            """)
            self.path_inputs[site_name] = path_input
            paths_layout.addWidget(path_input, idx, 1)
            
            # 찾아보기 버튼
            browse_btn = QPushButton("찾아보기")
            browse_btn.setStyleSheet("""
                QPushButton {
                    background-color: #2196F3;
                    color: white;
                    font-weight: bold;
                    padding: 6px 12px;
                    border-radius: 4px;
                    font-size: 11px;
                }
                QPushButton:hover {
                    background-color: #1976D2;
                }
            """)
            browse_btn.clicked.connect(lambda checked, name=site_name: self._browse_program(name))
            paths_layout.addWidget(browse_btn, idx, 2)
            
            # 자동 탐색 버튼
            auto_btn = QPushButton("자동 탐색")
            auto_btn.setStyleSheet("""
                QPushButton {
                    background-color: #4CAF50;
                    color: white;
                    font-weight: bold;
                    padding: 6px 12px;
                    border-radius: 4px;
                    font-size: 11px;
                }
                QPushButton:hover {
                    background-color: #45a049;
                }
            """)
            auto_btn.clicked.connect(lambda checked, name=site_name, func=find_func: self._auto_find_program(name, func))
            self.auto_find_buttons[site_name] = auto_btn
            paths_layout.addWidget(auto_btn, idx, 3)
            
            # 전체 검색 버튼 (C 드라이브 전체 검색)
            deep_search_btn = QPushButton("전체 검색")
            deep_search_btn.setStyleSheet("""
                QPushButton {
                    background-color: #FF9800;
                    color: white;
                    font-weight: bold;
                    padding: 6px 12px;
                    border-radius: 4px;
                    font-size: 11px;
                }
                QPushButton:hover {
                    background-color: #F57C00;
                }
            """)
            # exe 이름 매핑
            exe_names_map = {
                "파일캐스트": ["FileCastSU.exe"],
                "빅파일": ["BigFileUploadAuto.exe", "BigFileUploader.exe"],
                "미투디스크": ["Me2diskSU.exe", "Me2diskUploader.exe"],
                "파일시티": ["FileCitySU.exe", "FileCityUploader.exe"],
            }
            exe_names = exe_names_map.get(site_name, [])
            deep_search_btn.clicked.connect(lambda checked, name=site_name, exes=exe_names: self._deep_search_program(name, exes))
            paths_layout.addWidget(deep_search_btn, idx, 4)
        
        paths_group.setLayout(paths_layout)
        layout.addWidget(paths_group)
        
        # 버튼 그룹
        button_layout = QHBoxLayout()
        button_layout.addStretch()
        
        self.btn_save = QPushButton("저장")
        self.btn_save.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #fb7185, stop:1 #f59e0b);
                color: #230b0b;
                font-weight: bold;
                padding: 10px 20px;
                border-radius: 6px;
                font-size: 13px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #fda4af, stop:1 #f59e0b);
            }
        """)
        self.btn_save.clicked.connect(self._save_paths)
        button_layout.addWidget(self.btn_save)
        
        self.btn_reset = QPushButton("초기화")
        self.btn_reset.setStyleSheet("""
            QPushButton {
                background-color: #757575;
                color: white;
                font-weight: bold;
                padding: 10px 20px;
                border-radius: 6px;
                font-size: 13px;
            }
            QPushButton:hover {
                background-color: #616161;
            }
        """)
        self.btn_reset.clicked.connect(self._reset_paths)
        button_layout.addWidget(self.btn_reset)
        
        layout.addLayout(button_layout)
        layout.addStretch()
    
    def _load_paths(self):
        """저장된 경로 로드"""
        for site_name, path_input in self.path_inputs.items():
            saved_path = self.program_paths.get(site_name)
            if saved_path:
                path_input.setText(saved_path)
            else:
                path_input.clear()
    
    def _browse_program(self, site_name):
        """파일 선택 대화상자"""
        try:
            from PySide6.QtWidgets import QApplication
            # 이벤트 루프 처리
            QApplication.processEvents()
            
            path_input = self.path_inputs[site_name]
            current_path = path_input.text()
            
            # 초기 디렉토리 설정
            try:
                if current_path and Path(current_path).exists():
                    initial_dir = str(Path(current_path).parent)
                else:
                    initial_dir = str(Path.home())
            except Exception:
                initial_dir = str(Path.home())
            
            # 파일 선택 대화상자 (블로킹 호출)
            file_path, _ = QFileDialog.getOpenFileName(
                self,
                f"{site_name} 프로그램 선택",
                initial_dir,
                "실행 파일 (*.exe);;모든 파일 (*.*)"
            )
            
            # 이벤트 루프 처리
            QApplication.processEvents()
            
            if file_path:
                path_input.setText(file_path)
        except Exception as e:
            from PySide6.QtWidgets import QMessageBox
            QMessageBox.warning(self, "오류", f"파일 선택 중 오류가 발생했습니다:\n{str(e)}")
    
    def _auto_find_program(self, site_name, find_func):
        """자동으로 프로그램 경로 찾기"""
        from PySide6.QtWidgets import QApplication
        
        path_input = self.path_inputs[site_name]
        auto_btn = self.auto_find_buttons[site_name]
        
        auto_btn.setEnabled(False)
        auto_btn.setText("탐색 중...")
        QApplication.processEvents()  # UI 업데이트
        
        try:
            found_path = find_func()
            QApplication.processEvents()  # 이벤트 루프 처리
            
            if found_path and Path(found_path).exists():
                path_input.setText(found_path)
                QMessageBox.information(self, "성공", f"{site_name} 프로그램을 찾았습니다:\n{found_path}")
            else:
                QMessageBox.warning(
                    self, "실패", 
                    f"{site_name} 프로그램을 찾을 수 없습니다.\n\n"
                    f"일반 경로에서 찾지 못했습니다. '전체 검색' 버튼을 사용하여 C 드라이브 전체를 검색할 수 있습니다.\n"
                    f"또는 수동으로 경로를 설정해주세요."
                )
        except Exception as e:
            QMessageBox.warning(self, "오류", f"프로그램 탐색 중 오류가 발생했습니다:\n{str(e)}")
        finally:
            auto_btn.setEnabled(True)
            auto_btn.setText("자동 탐색")
            QApplication.processEvents()  # UI 업데이트
    
    def _deep_search_program(self, site_name, exe_names):
        """C 드라이브 전체 검색 (느릴 수 있음)"""
        from PySide6.QtWidgets import QApplication
        
        if not exe_names:
            QMessageBox.warning(self, "오류", f"{site_name}의 실행 파일 이름을 찾을 수 없습니다.")
            return
        
        path_input = self.path_inputs[site_name]
        
        # 진행 상황 다이얼로그
        progress = QProgressDialog(f"{site_name} 프로그램 검색 중...\nC 드라이브 전체를 검색합니다. 시간이 걸릴 수 있습니다.", 
                                   "취소", 0, 0, self)
        progress.setWindowModality(Qt.WindowModal)
        progress.setCancelButton(None)  # 취소 버튼 제거 (너무 복잡함)
        progress.setMinimumDuration(0)
        progress.setValue(0)
        progress.show()
        QApplication.processEvents()
        
        # 중지 이벤트
        self._deep_search_stop_event = threading.Event()
        
        # 검색 결과
        found_path = [None]  # 리스트로 감싸서 스레드에서 수정 가능하게
        
        def progress_callback(current_path):
            """진행 상황 업데이트"""
            progress.setLabelText(f"{site_name} 프로그램 검색 중...\n{current_path}")
            QApplication.processEvents()
        
        def search_thread():
            """백그라운드 검색 스레드"""
            try:
                result = search_program_in_c_drive(
                    exe_names, 
                    progress_callback=progress_callback,
                    stop_event=self._deep_search_stop_event
                )
                found_path[0] = result
            except Exception as e:
                found_path[0] = f"ERROR: {str(e)}"
        
        # 검색 스레드 시작
        search_thread_obj = threading.Thread(target=search_thread, daemon=True)
        search_thread_obj.start()
        
        # 스레드 완료 대기 (최대 5분)
        search_thread_obj.join(timeout=300)
        
        progress.close()
        QApplication.processEvents()
        
        # 결과 처리
        result = found_path[0]
        if result and not result.startswith("ERROR"):
            if Path(result).exists():
                path_input.setText(result)
                QMessageBox.information(
                    self, "성공", 
                    f"{site_name} 프로그램을 찾았습니다:\n{result}\n\n경로가 자동으로 설정되었습니다."
                )
            else:
                QMessageBox.warning(self, "오류", f"찾은 경로가 존재하지 않습니다:\n{result}")
        elif result and result.startswith("ERROR"):
            QMessageBox.warning(self, "오류", f"검색 중 오류가 발생했습니다:\n{result.replace('ERROR: ', '')}")
        else:
            QMessageBox.warning(
                self, "실패", 
                f"{site_name} 프로그램을 C 드라이브에서 찾을 수 없습니다.\n\n"
                f"다음 실행 파일 이름을 검색했습니다:\n" + "\n".join(exe_names) + "\n\n"
                f"수동으로 경로를 설정해주세요."
            )
    
    def _save_paths(self):
        """경로 저장"""
        for site_name, path_input in self.path_inputs.items():
            path = path_input.text().strip()
            if path:
                # 경로 유효성 검사
                if not Path(path).exists():
                    reply = QMessageBox.question(
                        self,
                        "경고",
                        f"{site_name}의 경로가 존재하지 않습니다:\n{path}\n\n그래도 저장하시겠습니까?",
                        QMessageBox.Yes | QMessageBox.No
                    )
                    if reply == QMessageBox.No:
                        return
                
                self.program_paths[site_name] = path
            else:
                # 빈 경로는 null로 저장 (자동 탐색 시도)
                self.program_paths[site_name] = None
        
        save_program_paths_yaml(self.program_paths)
        QMessageBox.information(self, "완료", "프로그램 경로가 저장되었습니다.")
    
    def _reset_paths(self):
        """경로 초기화 (자동 탐색으로 재설정)"""
        reply = QMessageBox.question(
            self,
            "확인",
            "모든 경로를 초기화하고 자동 탐색으로 설정하시겠습니까?",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            for path_input in self.path_inputs.values():
                path_input.clear()
            self.program_paths = {}
            save_program_paths_yaml({})
            QMessageBox.information(self, "완료", "경로가 초기화되었습니다.")

