# [1] 다른 라이브러리(Selenium, PyWinAuto 등)가 설정을 망치기 전에
#     강제로 STA 모드로 초기화해버리는 코드입니다.
#     이 코드는 반드시 다른 import 문들보다 위에 있어야 합니다!
#     빌드된 exe에서 드래그 앤 드롭이 작동하려면 필수입니다!
import sys
import os

# 콘솔 인코딩을 UTF-8로 설정 (환경 변수 방식 - 더 안전)
if sys.platform == 'win32':
    try:
        import os
        # 환경 변수로 콘솔 인코딩 설정 (스트림 재설정 없이)
        os.environ['PYTHONIOENCODING'] = 'utf-8'
    except Exception:
        pass

# pywinauto 경고 억제
import warnings
warnings.filterwarnings('ignore', category=UserWarning, message='.*Revert to STA COM threading mode.*')

# COM 초기화 (STA 모드) - 가장 먼저 실행되어야 함
if sys.platform == 'win32':
    try:
        import ctypes
        # STA 모드 강제 초기화 (드래그 앤 드롭에 필수)
        ctypes.windll.ole32.CoInitialize(None)
    except Exception:
        # 실패해도 계속 진행 (이미 초기화되었을 수 있음)
        pass

# [2] 그 다음에 PySide6나 다른 무거운 라이브러리를 임포트하세요.
from pathlib import Path
from PySide6.QtWidgets import QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QTabWidget, QScrollArea, QMessageBox, QPushButton, QProgressDialog
from PySide6.QtGui import QIcon, QPixmap
from PySide6.QtCore import Qt

from core.site_config import load_sites_yaml, load_accounts_yaml, save_program_paths_yaml
from app.ui.widgets import Toast
from app.tabs.webhard_list_tab import WebhardListTab
from app.tabs.accounts_tab import AccountsTab
from app.tabs.settings_a_tab import SettingsATab
from app.tabs.settings_b_tab import SettingsBTab
from app.tabs.login_check_tab import LoginCheckTab
from app.tabs.upload_test_tab import UploadTestTab
from app.tabs import upload_test_mode_helpers as _upload_test_helpers
from app.tabs.upload_status_tab import UploadStatusTab
from app.tabs.program_paths_tab import ProgramPathsTab
from app.tabs.test_demo_tab import TestDemoTab
from app.tabs.help_tab import HelpTab
from core.program_finder import (
    find_filecast_program, find_bigfile_program,
    find_me2disk_program, find_filecity_program
)


if not hasattr(UploadTestTab, "_apply_test_mode_defaults"):
    UploadTestTab._apply_test_mode_defaults = _upload_test_helpers.apply_test_mode_defaults

if not hasattr(UploadTestTab, "_auto_generate_snapshot"):
    UploadTestTab._auto_generate_snapshot = _upload_test_helpers.auto_generate_snapshot

APP_TITLE = "UPLOADFACTORY"

# 프로젝트 루트 경로 찾기 (공통 헬퍼 사용)
try:
    from app.utils.path_helper import BASE_DIR as BASE
except ImportError:
    # fallback: 직접 찾기
    if getattr(sys, 'frozen', False):
        BASE = Path(sys.executable).parent
    else:
        # sites 폴더를 찾을 때까지 상위로 이동
        current = Path(__file__).resolve()
        for _ in range(10):
            if (current / "sites").exists():
                BASE = current
                break
            parent = current.parent
            if parent == current:
                BASE = current.parents[1]  # 기본값
                break
            current = parent
        else:
            BASE = Path(__file__).resolve().parents[1]

def asset(name): return str(BASE / "assets" / name)
def theme_path(name): return str(BASE / "app" / "qss" / name)

class Main(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle(APP_TITLE)
        self.resize(1200, 800)
        
        # 제목표시줄 아이콘 설정
        logo_path = asset('upload_factory_logo.png')
        if Path(logo_path).exists():
            self.setWindowIcon(QIcon(logo_path))
        else:
            # 대체 아이콘 시도
            for alt_logo in ['logo.png', 'app_icon.ico', 'app_icon.svg']:
                alt_path = asset(alt_logo)
                if Path(alt_path).exists():
                    self.setWindowIcon(QIcon(alt_path))
                    break
        
        self._build()

    def _build(self):
        self.apply_theme('premium-sunset.qss')

        # Top wrapper with scroll to avoid small-screen clipping
        central = QWidget()
        cover = QVBoxLayout(central)
        cover.setContentsMargins(0, 0, 0, 0)
        cover.setSpacing(0)
        
        # TopBar 개선
        topbar = QWidget()
        topbar.setObjectName("TopBar")
        topbar.setFixedHeight(70)  # 고정 높이로 짤림 방지
        th = QHBoxLayout(topbar)
        th.setContentsMargins(15, 10, 15, 10)
        th.setSpacing(12)
        
        # 로고 이미지
        logo_label = QLabel()
        logo_label.setObjectName("TopLogo")
        logo_path = asset('upload_factory_logo.png')
        if Path(logo_path).exists():
            pixmap = QPixmap(logo_path)
            # 제목 글씨 크기보다 조금 크게 (약 32-36px)
            scaled_pixmap = pixmap.scaled(36, 36, Qt.KeepAspectRatio, Qt.SmoothTransformation)
            logo_label.setPixmap(scaled_pixmap)
        else:
            # 대체 로고 시도
            for alt_logo in ['logo.png', 'app_icon.svg']:
                alt_path = asset(alt_logo)
                if Path(alt_path).exists():
                    pixmap = QPixmap(alt_path)
                    scaled_pixmap = pixmap.scaled(36, 36, Qt.KeepAspectRatio, Qt.SmoothTransformation)
                    logo_label.setPixmap(scaled_pixmap)
                    break
        
        logo_label.setFixedSize(36, 36)
        logo_label.setScaledContents(True)
        
        # 제목
        t1 = QLabel("UPLOADFACTORY")
        t1.setObjectName("TopTitle")
        t1.setStyleSheet("font-size: 24px; font-weight: bold;")
        
        # 프로그램 전체탐색 버튼 (작은 버튼)
        self.btn_auto_search = QPushButton("프로그램 전체탐색\n(첫실행시 눌러주세요)")
        self.btn_auto_search.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                font-weight: bold;
                padding: 4px 8px;
                border-radius: 4px;
                font-size: 9px;
                max-width: 120px;
                max-height: 40px;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
            QPushButton:pressed {
                background-color: #3d8b40;
            }
        """)
        self.btn_auto_search.clicked.connect(self._on_auto_search_all_programs)
        
        # 로고와 제목, 버튼을 함께 배치
        th.addWidget(logo_label)
        th.addWidget(t1)
        th.addWidget(self.btn_auto_search)
        th.addStretch(1)
        
        # 부제목
        t2 = QLabel("웹하드 업로드 도구")
        t2.setObjectName("TopSubtitle")
        t2.setStyleSheet("font-size: 12px; color: #888;")
        th.addWidget(t2, alignment=Qt.AlignRight)
        
        cover.addWidget(topbar)

        # Load sites/accounts
        sites = load_sites_yaml()
        accounts = load_accounts_yaml()
        keys = [s.get('key') for s in sites]
        site_rows = [(s.get('key'), accounts.get(s.get('key'), ["",""])[0]) for s in sites]

        tabs = QTabWidget()

        # Webhard list + favorites
        tabs.addTab(WebhardListTab(site_rows), QIcon(asset('list.svg')), '웹하드 목록')

        # Accounts
        tabs.addTab(AccountsTab(keys), QIcon(asset('user.svg')), '계정관리')

        # Settings A/B
        settings_a_tab = SettingsATab()
        tabs.addTab(settings_a_tab, QIcon(asset('settings.svg')), '설정 A')
        # 설정A 탭 disable 처리
        tabs.setTabEnabled(tabs.indexOf(settings_a_tab), False)
        tabs.setTabToolTip(tabs.indexOf(settings_a_tab), "제목 10자 제한으로 인해 비활성화됨")
        
        settings_b_tab = SettingsBTab()
        tabs.addTab(settings_b_tab, QIcon(asset('tune.svg')), '설정 B')
        # 설정B 탭의 중복/구매정책 그룹 disable 처리
        settings_b_tab.dup.setEnabled(False)
        settings_b_tab.autoFree.setEnabled(False)
        settings_b_tab.autoPaid.setEnabled(False)
        settings_b_tab.dup.setToolTip("제목 10자 제한으로 인해 비활성화됨")
        settings_b_tab.autoFree.setToolTip("제목 10자 제한으로 인해 비활성화됨")
        settings_b_tab.autoPaid.setToolTip("제목 10자 제한으로 인해 비활성화됨")

        # Login check (single & all)
        tabs.addTab(LoginCheckTab(keys), QIcon(asset('flow.svg')), '로그인 점검')

        # Upload test
        upload_test_tab = UploadTestTab()
        tabs.addTab(upload_test_tab, QIcon(asset('upload.svg')), '업로드')
        
        # Upload status
        upload_status_tab = UploadStatusTab()
        tabs.addTab(upload_status_tab, QIcon(asset('flow.svg')), '업로드 현황')
        # 업로드 현황 탭 활성화
        # tabs.setTabEnabled(tabs.indexOf(upload_status_tab), True)  # 기본적으로 활성화됨
        
        # Program paths
        tabs.addTab(ProgramPathsTab(), QIcon(asset('settings.svg')), '프로그램 위치')
        
        # 도움말 탭
        tabs.addTab(HelpTab(), QIcon(asset('settings.svg')), '도움말')
        
        # 임시테스트 탭 (비활성화)
        test_demo_tab = TestDemoTab()
        test_demo_tab_index = tabs.addTab(test_demo_tab, QIcon(asset('upload.svg')), '🎨 임시테스트')
        tabs.setTabEnabled(test_demo_tab_index, False)
        tabs.setTabToolTip(test_demo_tab_index, "임시 테스트 탭 (비활성화됨)")
        
        # 업로드 테스트 탭에서 업로드 페이지 진입 시 테스트 데모 탭으로 이동
        def on_upload_page_ready(site_name, file_name, category, subcategory, file_path):
            # 테스트 데모 탭으로 이동
            demo_tab_index = tabs.indexOf(test_demo_tab)
            if demo_tab_index >= 0:
                tabs.setCurrentIndex(demo_tab_index)
                # 업로드 정보 전달
                test_demo_tab.add_upload_info(site_name, file_name, category, subcategory, file_path)
        
        # 업로드 워커의 신호 연결 (워커가 생성될 때 연결)
        upload_test_tab.upload_page_ready = on_upload_page_ready

        # 탭 영역 개선 (짤림 방지)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setWidget(tabs)
        scroll.setFrameShape(QScrollArea.Shape.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        cover.addWidget(scroll, 1)

        self.setCentralWidget(central)

        # Toast는 처음 한 번만 표시 (주석 처리)
        # t = Toast("프리미엄 테마 적용 완료 (Sunset)")
        # t.show_at(self)

    def apply_theme(self, fname):
        try:
            with open(theme_path(fname), 'r', encoding='utf-8') as f:
                self.setStyleSheet(f.read())
        except Exception:
            pass
    
    def _on_auto_search_all_programs(self):
        """네이티브 업로더 4개 프로그램 전체 탐색"""
        from pathlib import Path
        
        # 버튼 비활성화
        self.btn_auto_search.setEnabled(False)
        self.btn_auto_search.setText("탐색 중...")
        QApplication.processEvents()
        
        # 프로그램 목록
        programs = [
            ("파일캐스트", "FileCastSU.exe", find_filecast_program),
            ("빅파일", "BigFileUploadAuto.exe", find_bigfile_program),
            ("미투디스크", "Me2diskSU.exe", find_me2disk_program),
            ("파일시티", "FileCitySU.exe", find_filecity_program),
        ]
        
        results = []
        found_count = 0
        
        try:
            # 각 프로그램 탐색
            for site_name, exe_name, find_func in programs:
                QApplication.processEvents()
                found_path = find_func()
                
                if found_path and Path(found_path).exists():
                    results.append(f"✅ {site_name}: {found_path}")
                    found_count += 1
                    
                    # 경로 저장
                    from core.site_config import load_program_paths_yaml
                    program_paths = load_program_paths_yaml()
                    program_paths[site_name] = found_path
                    save_program_paths_yaml(program_paths)
                else:
                    results.append(f"❌ {site_name}: 찾을 수 없음")
            
            # 결과 메시지 생성
            result_text = "\n".join(results)
            result_summary = f"탐색 완료!\n\n찾은 프로그램: {found_count}/4개\n\n{result_text}"
            
            # 결과 표시
            msg = QMessageBox(self)
            msg.setWindowTitle("프로그램 전체탐색 결과")
            msg.setText(result_summary)
            msg.setIcon(QMessageBox.Information)
            msg.exec()
            
            # 프로그램 경로 탭이 있다면 새로고침
            try:
                # 탭 인덱스 찾기
                tabs = self.findChild(QTabWidget)
                if tabs:
                    for i in range(tabs.count()):
                        tab = tabs.widget(i)
                        if isinstance(tab, ProgramPathsTab):
                            tab._load_paths()  # 경로 새로고침
                            break
            except Exception:
                pass
                
        except Exception as e:
            QMessageBox.warning(self, "오류", f"프로그램 탐색 중 오류가 발생했습니다:\n{str(e)}")
        finally:
            # 버튼 복원
            self.btn_auto_search.setEnabled(True)
            self.btn_auto_search.setText("프로그램 전체탐색\n(첫실행시 눌러주세요)")
            QApplication.processEvents()

def allow_drag_drop_messages():
    """
    윈도우 UIPI 필터를 우회하여 드래그 앤 드롭 메시지(WM_DROPFILES)를 강제로 허용합니다.
    exe로 빌드했을 때 드래그가 막히는 현상을 해결하는 핵심 코드입니다.
    """
    if sys.platform != 'win32':
        return
    
    try:
        import ctypes
        from ctypes import wintypes
        
        # 윈도우 메시지 상수
        WM_DROPFILES = 0x233
        WM_COPYDATA = 0x004A
        MSGFLT_ADD = 1
        
        user32 = ctypes.windll.user32
        
        # 메시지 필터에 예외 등록 (이 메시지들은 차단하지 마라!)
        user32.ChangeWindowMessageFilter(WM_DROPFILES, MSGFLT_ADD)
        user32.ChangeWindowMessageFilter(WM_COPYDATA, MSGFLT_ADD)
        user32.ChangeWindowMessageFilter(0x0049, MSGFLT_ADD)  # WM_COPYGLOBALDATA
        
    except Exception:
        # 실패해도 계속 진행 (일부 윈도우 버전에서는 지원하지 않을 수 있음)
        pass

def is_admin():
    """관리자 권한으로 실행 중인지 확인"""
    try:
        import ctypes
        return ctypes.windll.shell32.IsUserAnAdmin() != 0
    except:
        return False

def run_as_admin():
    """관리자 권한으로 재시작 (작업 경로 유지 수정됨)"""
    try:
        import ctypes
        import sys
        import os
        
        # 현재 작업 경로 저장 (핵심 수정)
        current_dir = os.getcwd()
        
        # 인자 재구성 (공백이 있는 경로 처리)
        args = [f'"{arg}"' if ' ' in arg else arg for arg in sys.argv]
        
        # 관리자 권한으로 재시작
        # 5번째 인자가 'directory'입니다. 여기에 os.getcwd()를 넣어줘야 합니다.
        ret = ctypes.windll.shell32.ShellExecuteW(
            None,
            "runas",  # 관리자 권한 요청
            sys.executable,
            " ".join(args),
            current_dir,  # <--- [핵심 수정] 현재 작업 경로를 명시적으로 전달
            1  # SW_SHOWNORMAL
        )
        # ShellExecuteW는 성공 시 32보다 큰 값을 반환
        return ret > 32
    except Exception as e:
        print(f"관리자 권한 요청 실패: {e}")
        return False

def main():
    # [중요] QApplication 생성 전에 COM 초기화 재확인 (빌드된 exe에서 드래그 앤 드롭 작동을 위해 필수)
    if sys.platform == 'win32':
        try:
            import ctypes
            # COM 초기화 (STA 모드) - 드래그 앤 드롭에 필수
            ctypes.windll.ole32.CoInitialize(None)
        except Exception:
            # 실패해도 계속 진행 (이미 초기화되었을 수 있음)
            pass
        
        # [핵심] 윈도우 메시지 필터 해제 (UIPI 우회 - 드래그 앤 드롭 메시지 허용)
        allow_drag_drop_messages()
    
    # 라이센스 체크
    from app.core.license_check import is_license_valid, get_license_info
    license_info = get_license_info()
    
    if not license_info['is_valid']:
        from PySide6.QtWidgets import QMessageBox
        app = QApplication(sys.argv)
        msg = QMessageBox()
        msg.setIcon(QMessageBox.Warning)
        msg.setWindowTitle("라이센스 만료")
        msg.setText(f"라이센스가 만료되었습니다.\n만료일: {license_info['expiry_date']}")
        msg.exec()
        sys.exit(1)
    
    # 관리자 권한 확인 및 요청 (Windows에서만, 선택적)
    # 주의: 관리자 권한 요청을 하면 현재 프로세스가 종료되고 새 프로세스가 시작됩니다.
    # 사용자가 UAC를 취소하면 프로그램이 실행되지 않으므로, 
    # 일단 일반 권한으로 실행하고 필요시에만 관리자 권한을 요청하도록 변경
    if sys.platform == 'win32':
        try:
            if not is_admin():
                # 관리자 권한이 없어도 프로그램은 실행 가능하므로 경고만 표시
                print("⚠️ 관리자 권한이 없습니다. 일부 기능(빅파일 등)이 제대로 작동하지 않을 수 있습니다.")
                print("   필요시 프로그램을 관리자 권한으로 직접 실행하세요.")
                # 관리자 권한 요청을 자동으로 하지 않음 (사용자가 직접 관리자 권한으로 실행할 수 있음)
        except Exception as e:
            print(f"관리자 권한 확인 중 오류: {e}, 일반 권한으로 계속 진행합니다.")
    
    app = QApplication(sys.argv)
    
    # [추가 보험] QApplication 생성 후에도 COM 초기화 및 메시지 필터 해제 확인
    if sys.platform == 'win32':
        try:
            import ctypes
            # 이미 초기화되어 있어도 안전하게 재초기화 시도 (STA 모드)
            ctypes.windll.ole32.CoInitialize(None)
        except Exception:
            pass  # 이미 초기화되어 있으면 무시
        
        # [추가 보험] QApplication 생성 후에도 메시지 필터 해제 재확인
        allow_drag_drop_messages()
    
    # 스플래시 화면 표시
    from app.ui.splash_screen import SplashScreen
    from PySide6.QtCore import QTimer
    splash = SplashScreen()
    splash.show()
    app.processEvents()  # 스플래시 화면이 즉시 표시되도록
    
    # 메인 윈도우 미리 생성 (가비지 컬렉션 방지)
    main_window = Main()
    
    # 랜덤 시간 후 메인 윈도우 표시
    import random
    duration = random.randint(5, 10) * 1000  # 밀리초로 변환
    
    def show_main_window():
        splash.close()
        main_window.show()
        main_window.raise_()  # 창을 맨 앞으로
        main_window.activateWindow()  # 활성화
    
    QTimer.singleShot(duration, show_main_window)
    
    sys.exit(app.exec())
