"""
파일시티 Smart Uploader 업로더 어댑터
pywinauto를 사용하여 "파일시티 Smart Uploader" 프로그램을 제어
파일캐스트와 동일한 프로그램 구조
"""
import time
import logging
import os
import sys
from typing import List, Optional, Dict, Any
from pathlib import Path

try:
    from pywinauto import Application, Desktop
    from pywinauto.findwindows import ElementNotFoundError
    from pywinauto import keyboard
    HAS_PYWINAUTO = True
except ImportError:
    HAS_PYWINAUTO = False

try:
    import pyperclip
    HAS_PYPERCLIP = True
except ImportError:
    HAS_PYPERCLIP = False

from app.uploader.base_uploader import BaseUploader, UploadResult, UploadStatus

logger = logging.getLogger(__name__)


class FilecityUploader(BaseUploader):
    """파일시티 Smart Uploader 클래스"""
    
    # 컨트롤 경로 (파일캐스트와 동일한 구조)
    CONTROL_PATHS = {
        # 메인 윈도우
        'main_window': '파일시티 Smart Uploader',
        'main_window_auto_id': 'MainWindow',
        'work_window': 'MainWindow.centralwidget.mainViewPager.workWindow',
        
        # 로그인 영역
        'login_frame': 'MainWindow.centralwidget.mainViewPager.loginWindow.siteLoginFrame',
        'login_id_edit': 'MainWindow.centralwidget.mainViewPager.loginWindow.siteLoginFrame.userIdEdit',
        'login_pw_edit': 'MainWindow.centralwidget.mainViewPager.loginWindow.siteLoginFrame.userPasswordEdit',
        'login_button': 'MainWindow.centralwidget.mainViewPager.loginWindow.siteLoginFrame.buttonLogin',
        'login_site_combo': 'MainWindow.centralwidget.mainViewPager.loginWindow.siteLoginFrame.siteComboBox',
        
        # 사이드 메뉴
        'side_menu': 'MainWindow.centralwidget.mainViewPager.workWindow.sideMenu',
        'btn_upload_default_setup': 'MainWindow.centralwidget.mainViewPager.workWindow.sideMenu.sideTapButtonUploadDefaultSetup',  # 컨텐츠 기본 설정 (controls 파일 기준)
        'btn_content_settings': 'MainWindow.centralwidget.mainViewPager.workWindow.sideMenu.sideTapButtonUploadDefaultSetup',  # 컨텐츠 기본 설정 (별칭)
        'btn_content_upload': 'MainWindow.centralwidget.mainViewPager.workWindow.sideMenu.sideTapButtonUpload',  # 컨텐츠 등록
        
        # 상단 헤더 (검증용)
        'header': 'MainWindow.centralwidget.mainViewPager.workWindow.seenHeader',
        
        # 컨텐츠 기본 설정 탭
        'settings_view': 'MainWindow.centralwidget.mainViewPager.workWindow.stackBody.defaultSetupView',
        'default_setup_view': 'MainWindow.centralwidget.mainViewPager.workWindow.stackBody.defaultSetupView',
        'settings_category1_combo': 'MainWindow.centralwidget.mainViewPager.workWindow.stackBody.defaultSetupView.widget.categoryAndTitleSetupBody.FrameCategoryAndTitleSetup.defaultMainCateComboBox',  # 대분류
        'default_main_cate_combo': 'MainWindow.centralwidget.mainViewPager.workWindow.stackBody.defaultSetupView.widget.categoryAndTitleSetupBody.FrameCategoryAndTitleSetup.defaultMainCateComboBox',  # 대분류 (별칭)
        'settings_category2_combo': 'MainWindow.centralwidget.mainViewPager.workWindow.stackBody.defaultSetupView.widget.categoryAndTitleSetupBody.FrameCategoryAndTitleSetup.defaultSubCateComboBox',  # 소분류
        'default_sub_cate_combo': 'MainWindow.centralwidget.mainViewPager.workWindow.stackBody.defaultSetupView.widget.categoryAndTitleSetupBody.FrameCategoryAndTitleSetup.defaultSubCateComboBox',  # 소분류 (별칭)
        'category_save_button': 'MainWindow.centralwidget.mainViewPager.workWindow.stackBody.defaultSetupView.widget.categoryAndTitleSetupBody.widget_4.buttonContentCateAndTitleSave',  # 카테고리 설정 저장 버튼
        
        # 업로드 뷰
        'upload_view': 'MainWindow.centralwidget.mainViewPager.workWindow.stackBody.uploadView',
        'content_list_body': 'MainWindow.centralwidget.mainViewPager.workWindow.stackBody.uploadView.widget.contentListBody',
        'file_select_btn': 'MainWindow.centralwidget.mainViewPager.workWindow.stackBody.uploadView.widget.contentListBody.fileSelectButton',
        'folder_select_btn': 'MainWindow.centralwidget.mainViewPager.workWindow.stackBody.uploadView.widget.contentListBody.folderSelectButton',
        'content_list_view': 'MainWindow.centralwidget.mainViewPager.workWindow.stackBody.uploadView.widget.contentListBody.contentListView',
        'register_content_btn': 'MainWindow.centralwidget.mainViewPager.workWindow.stackBody.uploadView.widget.contentListBody.registerContentButton',
        
        # 컨텐츠 목록 (왼쪽 패널)
        'content_list_table': '',  # 파일 목록 테이블
        'image_extract_btn': '',  # 이미지 추출 버튼
        'content_register_btn': 'MainWindow.centralwidget.mainViewPager.workWindow.stackBody.uploadView.widget.contentListBody.registerContentButton',  # 컨텐츠 등록 버튼 (최종)
        
        # 우측 컨텐츠 개별 설정
        'content_set_data_body': 'MainWindow.centralwidget.mainViewPager.workWindow.stackBody.uploadView.widget_2.contentSetDataBody.frameContentSetDataBody',
        'title_edit': 'MainWindow.centralwidget.mainViewPager.workWindow.stackBody.uploadView.widget_2.contentSetDataBody.frameContentSetDataBody.frameContentInfo.contentTitleEdit',
        'extract_snapshot_button': 'MainWindow.centralwidget.mainViewPager.workWindow.stackBody.uploadView.widget_2.contentSetDataBody.frameContentSetDataBody.extractSnapshotButton',
        'category1_combo': 'MainWindow.centralwidget.mainViewPager.workWindow.stackBody.uploadView.widget_2.contentSetDataBody.frameContentSetDataBody.frameContentInfo.contentCategory1ComboBox',
        'category2_combo': 'MainWindow.centralwidget.mainViewPager.workWindow.stackBody.uploadView.widget_2.contentSetDataBody.frameContentSetDataBody.frameContentInfo.contentCategory2ComboBox',
        'point_edit': 'MainWindow.centralwidget.mainViewPager.workWindow.stackBody.uploadView.widget_2.contentSetDataBody.frameContentSetDataBody.frameContentInfo.contentPointEdit',
        'adult_checkbox': 'MainWindow.centralwidget.mainViewPager.workWindow.stackBody.uploadView.widget_2.contentSetDataBody.frameContentSetDataBody.frameContentInfo.contentAdultCheckBox',
        
        # 추가 메타데이터 필드 (오른쪽 패널)
        'poster_search_edit': '',  # 포스터 검색 입력 필드 (auto_id 추후 확인 필요)
        'poster_search_btn': '',  # 포스터 검색 버튼 (auto_id 추후 확인 필요)
        'related_keywords_edit': '',  # 연관 검색어 입력 필드 (auto_id 추후 확인 필요)
        'publish_checkbox': '',  # 게시 여부 체크박스 (auto_id 추후 확인 필요)
        
        # 저장/등록 버튼
        'save_button': 'MainWindow.centralwidget.mainViewPager.workWindow.stackBody.uploadView.widget_2.contentSetDataBody.contentEditSaveButton',
    }
    
    def __init__(self, config: Dict[str, Any], program_path: Optional[str] = None):
        """
        Args:
            config: 업로드 설정
            program_path: 파일시티 Smart Uploader 프로그램 경로 (None이면 자동 탐색)
        """
        super().__init__(config)
        self.program_path = program_path
        self.app: Optional[Application] = None
        self.dlg = None
        self._main_window = None
        self._failed_files = []  # 파일 첨부 실패 목록
        self._uploaded_files = []  # 성공한 파일 목록
    
    def _connect_or_launch(self) -> bool:
        """파일시티 Smart Uploader 프로그램에 연결하거나 실행"""
        try:
            # 이미 실행 중인 프로그램에 연결 시도
            try:
                self.app = Application(backend="uia").connect(title_re=".*파일시티.*Smart.*Uploader.*")
                self._main_window = self.app.window(title_re=".*파일시티.*Smart.*Uploader.*")
                logger.debug("기존 실행 중인 파일시티 Smart Uploader에 연결됨")
                return True
            except ElementNotFoundError:
                pass
            
            # 프로그램 실행
            if not self.program_path:
                from core.program_finder import find_filecity_program
                self.program_path = find_filecity_program()
            
            if not self.program_path or not Path(self.program_path).exists():
                logger.error("파일시티 Smart Uploader 프로그램을 찾을 수 없습니다")
                return False
            
            import subprocess
            # 일반 실행
            try:
                subprocess.Popen([self.program_path], shell=False)
                logger.debug("프로그램 실행 명령 전송 완료")
            except OSError as e:
                if e.winerror == 740:  # 권한 상승 필요
                    try:
                        logger.warning("권한 오류 발생, shell=True로 재시도")
                        subprocess.Popen([self.program_path], shell=True)
                        logger.debug("프로그램 실행 명령 전송 완료 (권한 우회)")
                        time.sleep(3.0)
                    except Exception as e2:
                        logger.error("파일시티 프로그램 실행 실패: %s", e2)
                        logger.error("  - 관리자 권한이 필요할 수 있습니다")
                        raise
                else:
                    logger.error("프로그램 실행 실패: %s", e)
                    raise
            except Exception as e:
                logger.error("프로그램 실행 중 예상치 못한 오류: %s", e)
                raise
            time.sleep(2)  # 5 -> 2로 단축
            
            # 연결 시도 (다양한 창 제목 패턴 시도)
            logger.debug("프로그램 연결 시도 중...")
            title_patterns = [
                ".*파일시티.*Smart.*Uploader.*",
                ".*파일시티.*Smart.*",
                ".*FileCity.*Smart.*Uploader.*",
                "파일시티 Smart Uploader",
                ".*파일시티.*파일.*다운로드.*",
                ".*파일시티-파일.*다운로드.*",
                "파일시티-파일 다운로드"
            ]
            
            for attempt in range(30):  # 최대 15초 대기 (10초 → 30초로 증가)
                for pattern in title_patterns:
                    try:
                        self.app = Application(backend="uia").connect(title_re=pattern, timeout=2)
                        self._main_window = self.app.window(title_re=pattern)
                        if self._main_window.exists(timeout=1):
                            logger.debug("✅ 파일시티 Smart Uploader 프로그램 실행 및 연결 성공 (패턴: %s)", pattern)
                            return True
                    except ElementNotFoundError:
                        continue
                    except Exception as e:
                        logger.debug("연결 시도 중 오류 (패턴: %s): %s", pattern, e)
                        continue
                
                if attempt < 29:
                    logger.debug("연결 시도 %s/30... (모든 패턴 실패)", attempt + 1)
                time.sleep(0.5)  # 1 -> 0.5로 단축
            
            # 최종 시도: 프로세스 ID로 연결
            try:
                import psutil
                for proc in psutil.process_iter(['pid', 'name', 'exe']):
                    try:
                        if 'filecity' in proc.info['name'].lower() or (proc.info['exe'] and 'filecity' in proc.info['exe'].lower()):
                            logger.debug("프로세스 발견: %s (PID: %s)", proc.info['name'], proc.info['pid'])
                            self.app = Application(backend="uia").connect(process=proc.info['pid'])
                            windows = self.app.windows()
                            if windows:
                                self._main_window = windows[0]
                                logger.debug("✅ 프로세스 ID로 연결 성공")
                                return True
                    except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                        continue
            except ImportError:
                logger.warning("psutil이 설치되지 않아 프로세스 ID 연결을 시도할 수 없습니다")
            except Exception as e:
                logger.debug("프로세스 ID 연결 시도 중 오류: %s", e)
            
            logger.error("❌ 파일시티 Smart Uploader 프로그램 연결 실패 (30초 타임아웃)")
            logger.error("  - 프로그램이 정상적으로 실행되었는지 확인하세요")
            logger.error("  - 프로그램 창이 보이는지 확인하세요")
            logger.error("  - 창 제목이 '파일시티 Smart Uploader'인지 확인하세요")
            return False
            
        except Exception as e:
            logger.error("파일시티 Smart Uploader 연결 중 오류: %s", e)
            return False
    
    def get_main_window(self, timeout: int = 15) -> bool:
        """
        메인 윈도우 찾기
        
        Args:
            timeout: 대기 시간 (초)
        
        Returns:
            bool: 성공 여부
        """
        try:
            start_time = time.time()
            while time.time() - start_time < timeout:
                try:
                    if not self._main_window:
                        self._main_window = self.app.window(auto_id=self.CONTROL_PATHS['main_window_auto_id'])
                    
                    if self._main_window.exists():
                        logger.debug("메인 윈도우 찾기 성공")
                        return True
                except:
                    pass
                
                time.sleep(0.5)
            
            logger.error("메인 윈도우를 %s초 내에 찾을 수 없습니다", timeout)
            return False
            
        except Exception as e:
            logger.error("메인 윈도우 찾기 중 오류: %s", e)
            return False
    
    def _handle_login_if_needed(self) -> bool:
        """로그인이 필요하면 로그인 처리"""
        try:
            dlg = self._get_main_window()
            if not dlg:
                logger.error("❌ 메인 윈도우를 가져올 수 없습니다")
                return False
            
            # 메인 창에 포커스
            try:
                dlg.set_focus()
                time.sleep(0.3)
                logger.debug("✅ 메인 윈도우 포커스 설정 완료")
            except Exception as e:
                logger.warning("포커스 설정 실패: %s", e)
            
            # 이미 로그인되어 있는지 확인 (workWindow 존재 여부)
            try:
                work_window = dlg.child_window(
                    auto_id="MainWindow.centralwidget.mainViewPager.workWindow",
                    control_type="Group"
                )
                if work_window.exists(timeout=0.2):
                    logger.debug("✅ 이미 로그인되어 있습니다 (workWindow 존재)")
                    return True
            except:
                pass
            
            # 로그인 프레임 확인 (여러 방법 시도)
            login_frame = None
            
            # 방법 1: auto_id로 찾기 (Pane)
            try:
                login_frame = dlg.child_window(
                    auto_id=self.CONTROL_PATHS['login_frame'],
                    control_type="Pane"
                )
                if login_frame.exists(timeout=1.0):
                    logger.debug("✅ 로그인 프레임 발견 (Pane)")
                else:
                    login_frame = None
            except:
                login_frame = None
            
            # 방법 2: Custom 타입으로 찾기
            if not login_frame:
                try:
                    login_frame = dlg.child_window(
                        auto_id=self.CONTROL_PATHS['login_frame'],
                        control_type="Custom"
                    )
                    if login_frame.exists(timeout=1.0):
                        logger.debug("✅ 로그인 프레임 발견 (Custom)")
                    else:
                        login_frame = None
                except:
                    login_frame = None
            
            # 방법 3: descendants로 찾기 (Edit 컨트롤이 있는지 확인)
            if not login_frame:
                try:
                    # 로그인 관련 Edit 컨트롤 찾기
                    all_edits = dlg.descendants(control_type="Edit")
                    if len(all_edits) >= 2:  # 아이디, 비밀번호 필드가 있으면 로그인 화면
                        # 부모 프레임 찾기
                        try:
                            first_edit = all_edits[0]
                            parent = first_edit.parent()
                            if parent:
                                login_frame = parent
                                logger.debug("✅ 로그인 프레임 발견 (descendants)")
                        except:
                            pass
                except:
                    pass
            
            # 로그인 프레임을 찾지 못했지만, workWindow도 없으면 로그인 필요
            if not login_frame:
                # workWindow가 없으면 로그인 화면일 가능성이 높음
                try:
                    work_window = dlg.child_window(
                        auto_id="MainWindow.centralwidget.mainViewPager.workWindow",
                        control_type="Group"
                    )
                    if not work_window.exists(timeout=0.1):
                        logger.warning("⚠️ 로그인 프레임을 찾지 못했지만 workWindow도 없음 - 로그인 시도")
                        # descendants로 Edit 찾아서 로그인 시도
                        login_frame = dlg  # 메인 윈도우를 프레임으로 사용
                    else:
                        logger.debug("✅ 이미 로그인되어 있습니다 (workWindow 존재)")
                        return True
                except:
                    logger.warning("⚠️ 로그인 프레임을 찾지 못했지만 workWindow 확인 실패 - 로그인 시도")
                    login_frame = dlg  # 메인 윈도우를 프레임으로 사용
            
            # 로그인 처리
            account = self.config.get('account', {})
            user_id = account.get('user_id') or account.get('id') or account.get('username') or account.get('email', '')
            user_pw = account.get('user_pw') or account.get('password', '')
            
            if not user_id or not user_pw:
                logger.error("❌ 로그인 정보가 없습니다")
                return False
            
            logger.debug("로그인 시도")
            
            # 아이디 입력
            user_id_edit = None
            id_success = False
            
            # 방법 1: auto_id로 찾기
            try:
                user_id_edit = login_frame.child_window(
                    auto_id=self.CONTROL_PATHS['login_id_edit'],
                    control_type="Edit"
                )
                if user_id_edit.exists(timeout=2):
                    user_id_edit.set_text('')
                    user_id_edit.type_keys(user_id)
                    logger.debug("✅ 아이디 입력 완료 (auto_id)")
                    id_success = True
            except Exception as e:
                logger.debug("auto_id로 아이디 입력 실패: %s", e)
            
            # 방법 2: descendants로 찾기 (첫 번째 Edit)
            if not id_success:
                try:
                    edits = login_frame.descendants(control_type="Edit")
                    if edits and len(edits) >= 1:
                        user_id_edit = edits[0]
                        user_id_edit.set_text('')
                        user_id_edit.type_keys(user_id)
                        logger.debug("✅ 아이디 입력 완료 (descendants - 첫 번째 Edit)")
                        id_success = True
                except Exception as e2:
                    logger.error("아이디 입력 실패 (descendants): %s", e2)
            
            if not id_success:
                logger.error("❌ 아이디 입력 실패")
                return False
            
            time.sleep(0.3)
            
            # 비밀번호 입력
            user_pw_edit = None
            pw_success = False
            
            # 방법 1: auto_id로 찾기
            try:
                user_pw_edit = login_frame.child_window(
                    auto_id=self.CONTROL_PATHS['login_pw_edit'],
                    control_type="Edit"
                )
                if user_pw_edit.exists(timeout=2):
                    user_pw_edit.set_text('')
                    user_pw_edit.type_keys(user_pw)
                    logger.debug("✅ 비밀번호 입력 완료 (auto_id)")
                    pw_success = True
            except Exception as e:
                logger.debug("auto_id로 비밀번호 입력 실패: %s", e)
            
            # 방법 2: descendants로 찾기 (두 번째 Edit)
            if not pw_success:
                try:
                    edits = login_frame.descendants(control_type="Edit")
                    if edits and len(edits) >= 2:
                        user_pw_edit = edits[1]
                        user_pw_edit.set_text('')
                        user_pw_edit.type_keys(user_pw)
                        logger.debug("✅ 비밀번호 입력 완료 (descendants - 두 번째 Edit)")
                        pw_success = True
                    elif edits and len(edits) == 1:
                        # Edit가 하나만 있으면 비밀번호 필드일 수 있음
                        user_pw_edit = edits[0]
                        user_pw_edit.set_text('')
                        user_pw_edit.type_keys(user_pw)
                        logger.debug("✅ 비밀번호 입력 완료 (descendants - 첫 번째 Edit)")
                        pw_success = True
                except Exception as e2:
                    logger.error("비밀번호 입력 실패 (descendants): %s", e2)
            
            if not pw_success:
                logger.error("❌ 비밀번호 입력 실패")
                return False
            
            time.sleep(0.3)
            
            # 로그인 버튼 클릭 또는 엔터 키
            login_success = False
            
            # 방법 1: 엔터 키 (비밀번호 필드에서)
            if user_pw_edit:
                try:
                    user_pw_edit.type_keys('{ENTER}')
                    logger.debug("✅ 엔터 키로 로그인 시도")
                    login_success = True
                except Exception as e:
                    logger.debug("엔터 키 입력 실패: %s", e)
            
            # 방법 2: 로그인 버튼 클릭
            if not login_success:
                try:
                    login_btn = login_frame.child_window(
                        auto_id=self.CONTROL_PATHS['login_button'],
                        control_type="Button"
                    )
                    if login_btn.exists(timeout=2):
                        login_btn.click_input()
                        logger.debug("✅ 로그인 버튼 클릭 완료")
                        login_success = True
                except Exception as e:
                    logger.debug("로그인 버튼 클릭 실패: %s", e)
            
            # 방법 3: descendants로 버튼 찾기
            if not login_success:
                try:
                    buttons = login_frame.descendants(control_type="Button")
                    for btn in buttons:
                        try:
                            btn_text = btn.window_text()
                            if "로그인" in btn_text or "Login" in btn_text:
                                btn.click_input()
                                logger.debug("✅ 로그인 버튼 클릭 완료 (descendants)")
                                login_success = True
                                break
                        except:
                            continue
                except Exception as e:
                    logger.debug("descendants로 버튼 찾기 실패: %s", e)
            
            if not login_success:
                logger.error("❌ 로그인 제출 실패")
                return False
            
            # 로그인 성공 확인 (workWindow가 나타나는지 확인)
            time.sleep(0.5)
            for attempt in range(20):  # 최대 10초 대기
                try:
                    # workWindow가 나타나면 로그인 성공
                    work_window = dlg.child_window(
                        auto_id="MainWindow.centralwidget.mainViewPager.workWindow",
                        control_type="Group"
                    )
                    if work_window.exists(timeout=0.3):
                        logger.debug("✅ 로그인 성공 (workWindow 나타남)")
                        return True
                except:
                    pass
                
                # 로그인 프레임이 사라졌는지 확인
                try:
                    if login_frame != dlg:  # login_frame이 dlg가 아닌 경우만 확인
                        if not login_frame.exists(timeout=0.2):
                            logger.debug("✅ 로그인 성공 (로그인 창 사라짐)")
                            return True
                except:
                    logger.debug("✅ 로그인 성공 (예외 발생 - 로그인 창 사라짐)")
                    return True
                
                time.sleep(0.5)
            
            logger.warning("⚠️ 로그인 창이 여전히 표시됨 (로그인 실패 가능성)")
            return False
            
        except Exception as e:
            logger.error("로그인 처리 중 오류: %s", e)
            import traceback
            logger.error(traceback.format_exc())
            return False
    
    def _get_main_window(self):
        """메인 윈도우 가져오기 (캐시 사용)"""
        if not self._main_window:
            if self.app:
                try:
                    self._main_window = self.app.window(auto_id=self.CONTROL_PATHS['main_window_auto_id'])
                except:
                    pass
        return self._main_window
    
    def login_with_keyboard(self) -> bool:
        """AutoID를 사용하여 로그인 (입력칸 직접 찾기)"""
        return self._handle_login_if_needed()
    
    def goto_content_settings(self) -> bool:
        """
        "컨텐츠 기본 설정" 화면 진입
        
        Returns:
            bool: 성공 여부
        """
        try:
            dlg = self._get_main_window()
            
            # 메인 창 활성화 및 맨 위로 가져오기 (강화)
            try:
                import win32gui
                import win32con
                hwnd = dlg.handle
                win32gui.ShowWindow(hwnd, win32con.SW_RESTORE)
                win32gui.SetForegroundWindow(hwnd)
                win32gui.BringWindowToTop(hwnd)
                time.sleep(0.2)
            except:
                pass
            
            try:
                dlg.set_focus()
                time.sleep(0.3)  # 포커스 안정화 대기
            except:
                pass
            
            # 사이드 메뉴에서 "컨텐츠 기본 설정" 버튼 찾기
            settings_btn = None
            
            # 방법 1: 확인된 auto_id로 찾기
            try:
                settings_btn = dlg.child_window(
                    auto_id=self.CONTROL_PATHS['btn_upload_default_setup'],
                    control_type="Button"
                )
                if settings_btn.exists(timeout=1.0):
                    settings_btn = settings_btn.wrapper_object()
                    logger.debug("✅ 컨텐츠 기본 설정 버튼 발견 (auto_id)")
                else:
                    settings_btn = None
            except Exception as e:
                logger.debug("auto_id로 찾기 실패: %s", e)
                settings_btn = None
            
            # 방법 2: title로 찾기
            if not settings_btn:
                try:
                    buttons = dlg.descendants(control_type="Button")
                    for btn in buttons:
                        try:
                            title = btn.window_text()
                            if "기본 설정" in title or "컨텐츠 기본" in title:
                                settings_btn = btn
                                logger.debug("✅ 컨텐츠 기본 설정 버튼 발견 (제목): %s", title)
                                break
                        except:
                            continue
                except Exception as e:
                    logger.warning("버튼 검색 중 오류: %s", e)
            
            if settings_btn:
                # 버튼이 비활성화되어 있는지 확인 (이미 해당 화면)
                try:
                    if not settings_btn.is_enabled():
                        logger.debug("컨텐츠 기본 설정 버튼이 비활성화됨 (이미 해당 화면)")
                        return True
                except:
                    pass
                
                settings_btn.click_input()
                time.sleep(0.5)
                logger.debug("✅ 컨텐츠 기본 설정 화면 진입 성공")
                
                # 화면 전환 확인 (카테고리 콤보박스가 보이는지 확인)
                try:
                    main_combo = dlg.child_window(
                        auto_id=self.CONTROL_PATHS['default_main_cate_combo'],
                        control_type="ComboBox"
                    )
                    if main_combo.exists(timeout=1.0):
                        logger.debug("✅ 카테고리 ComboBox 확인됨 - 설정 탭 진입 완료")
                        return True
                except:
                    logger.warning("카테고리 ComboBox 확인 실패 (계속 진행)")
                
                return True
            else:
                logger.error("❌ 컨텐츠 기본 설정 버튼을 찾을 수 없습니다")
                return False
                    
        except Exception as e:
            logger.error("컨텐츠 기본 설정 화면 진입 중 오류: %s", e)
            import traceback
            logger.error(traceback.format_exc()[:500])
            return False
    
    def set_category_in_settings(self, category: str, subcategory: str) -> bool:
        """
        컨텐츠 기본 설정 탭에서 카테고리 설정 (pyperclip 방식 - 표준화)
        
        Args:
            category: 대분류
            subcategory: 소분류
        
        Returns:
            bool: 성공 여부
        """
        if self.is_stopped():
            logger.warning("⚠️ 중지 요청으로 카테고리 설정 중단")
            return False
        
        if not HAS_PYPERCLIP:
            logger.error("❌ pyperclip이 설치되지 않았습니다")
            return False
        
        start_time = time.time()
        try:
            if not self._main_window:
                logger.error("❌ 메인 윈도우가 없습니다")
                return False
            
            dlg = self._main_window
            dlg.set_focus()
            time.sleep(0.2)
            
            # 창 활성화 후 팝업 닫기 (ESC/ENTER)
            try:
                import win32api
                import win32con
                win32api.keybd_event(0x1B, 0, 0, 0)  # ESC
                time.sleep(0.05)
                win32api.keybd_event(0x1B, 0, win32con.KEYEVENTF_KEYUP, 0)
                time.sleep(0.1)
                win32api.keybd_event(0x0D, 0, 0, 0)  # ENTER
                time.sleep(0.05)
                win32api.keybd_event(0x0D, 0, win32con.KEYEVENTF_KEYUP, 0)
                time.sleep(0.1)
            except:
                try:
                    dlg.type_keys('{ESC}')
                    time.sleep(0.1)
                    dlg.type_keys('{ENTER}')
                    time.sleep(0.1)
                except:
                    pass
            
            logger.debug("📋 [파일시티] 카테고리 설정: %s > %s", category, subcategory)
            
            import pyperclip
            
            # 대분류 선택
            cat1_success = False
            if category:
                try:
                    main_combo = dlg.child_window(
                        auto_id=self.CONTROL_PATHS['default_main_cate_combo'],
                        control_type="ComboBox"
                    )
                    if main_combo.exists(timeout=1.0):
                        main_combo = main_combo.wrapper_object()
                        # 화살표 키로 스크롤하면서 선택
                        cat1_success = self._select_category_in_combo(main_combo, category, "대분류")
                        if cat1_success:
                            time.sleep(0.3)  # 소분류 로딩 대기
                    else:
                        logger.warning("대분류 ComboBox를 찾을 수 없습니다")
                except Exception as e:
                    logger.error("대분류 설정 중 오류: %s", e)
            
            # 소분류 선택 (대분류 선택 후)
            cat2_success = False
            if subcategory and cat1_success:
                try:
                    time.sleep(0.5)  # 대분류 변경 후 소분류 목록 업데이트 대기
                    
                    # 소분류 ComboBox 찾기
                    sub_combo = None
                    
                    # 방법 1: auto_id로 찾기 (우선)
                    if self.CONTROL_PATHS.get('default_sub_cate_combo'):
                        try:
                            sub_combo = dlg.child_window(
                                auto_id=self.CONTROL_PATHS['default_sub_cate_combo'],
                                control_type="ComboBox"
                            )
                            if sub_combo.exists(timeout=2.0):
                                sub_combo = sub_combo.wrapper_object()
                                logger.debug("✅ 소분류 ComboBox 발견 (auto_id)")
                            else:
                                sub_combo = None
                        except Exception as e:
                            logger.debug("auto_id로 소분류 ComboBox 찾기 실패: %s", e)
                            sub_combo = None
                    
                    # 방법 2: descendants로 찾기 (두 번째 ComboBox)
                    if not sub_combo:
                        try:
                            # defaultSetupView 내부의 ComboBox만 찾기
                            setup_view = dlg.child_window(
                                auto_id=self.CONTROL_PATHS['default_setup_view'],
                                control_type="Group"
                            )
                            if setup_view.exists(timeout=1.0):
                                combos = list(setup_view.descendants(control_type="ComboBox"))
                                logger.debug("🔍 발견된 ComboBox 개수: %s", len(combos))
                                if len(combos) >= 2:
                                    sub_combo = combos[1]
                                    if hasattr(sub_combo, 'wrapper_object'):
                                        sub_combo = sub_combo.wrapper_object()
                                    logger.debug("✅ 소분류 ComboBox 발견 (descendants - 두 번째)")
                        except Exception as e:
                            logger.debug("descendants로 소분류 ComboBox 찾기 실패: %s", e)
                    
                    if sub_combo:
                        # 화살표 키로 스크롤하면서 선택
                        cat2_success = self._select_category_in_combo(sub_combo, subcategory, "소분류")
                    else:
                        logger.warning("⚠️ 소분류 ComboBox를 찾을 수 없습니다")
                except Exception as e:
                    logger.error("소분류 설정 중 오류: %s", e)
                    import traceback
                    logger.error(traceback.format_exc()[:300])
            
            # 카테고리 설정 후 저장 버튼 클릭
            if cat1_success:
                time.sleep(0.5)  # 카테고리 선택 완료 대기
                logger.debug("💾 카테고리 설정 저장 버튼 클릭 시도")
                
                # 방법 1: auto_id로 찾기
                save_success = False
                if self.CONTROL_PATHS.get('category_save_button'):
                    try:
                        save_btn = dlg.child_window(
                            auto_id=self.CONTROL_PATHS['category_save_button'],
                            control_type="Button"
                        )
                        if save_btn.exists(timeout=2):
                            save_btn = save_btn.wrapper_object()
                            save_btn.click_input()
                            logger.debug("✅ 카테고리 설정 저장 버튼 클릭 완료 (auto_id)")
                            save_success = True
                            time.sleep(1.0)  # 저장 처리 대기
                    except Exception as e:
                        logger.debug("auto_id로 저장 버튼 찾기 실패: %s", e)
                
                # 방법 2: 이미지 인식 fallback
                if not save_success:
                    logger.debug("💾 카테고리 설정 저장 버튼 클릭 시도 (이미지 인식)")
                    if self._click_by_image("citypic1.png", confidence=0.85, timeout=5):
                        logger.debug("✅ 카테고리 설정 저장 완료 (이미지 인식)")
                        save_success = True
                        time.sleep(1.0)  # 저장 처리 대기
                    elif self._click_by_image("castpic1.png", confidence=0.85, timeout=3):
                        logger.debug("✅ 카테고리 설정 저장 완료 (이미지 인식 fallback)")
                        save_success = True
                        time.sleep(1.0)  # 저장 처리 대기
                    else:
                        logger.warning("⚠️ 카테고리 설정 저장 버튼을 찾을 수 없습니다 (계속 진행)")
                
                elapsed = time.time() - start_time
                logger.debug("카테고리 설정 완료: %s", category)
                return True
            else:
                elapsed = time.time() - start_time
                logger.error("❌ 카테고리 설정 실패 (경과: %..2f초)", elapsed)
                return False
                
        except Exception as e:
            elapsed = time.time() - start_time
            logger.error("카테고리 설정 중 오류: %s (경과: %..2f초)", e, elapsed)
            return False
    
    def goto_content_upload(self) -> bool:
        """
        "컨텐츠 등록" 화면 진입
        
        Returns:
            bool: 성공 여부
        """
        try:
            dlg = self._get_main_window()
            
            # 사이드 메뉴에서 "컨텐츠 등록" 버튼 찾기
            try:
                upload_btn = dlg.child_window(
                    auto_id=self.CONTROL_PATHS['btn_content_upload'],
                    control_type="Button"
                )
                
                if not upload_btn.exists(timeout=1.0):
                    # 대체 방법: title로 찾기
                    upload_btn = dlg.child_window(title="컨텐츠 등록", control_type="Button")
                
                if upload_btn.exists(timeout=1.0):
                    upload_btn = upload_btn.wrapper_object()
                    upload_btn.click_input()
                    time.sleep(0.3)
                    logger.debug("✅ 컨텐츠 등록 화면 진입 성공")
                    return True
                else:
                    logger.error("컨텐츠 등록 버튼을 찾을 수 없습니다")
                    return False
                    
            except Exception as e:
                logger.error("컨텐츠 등록 화면 진입 중 오류: %s", e)
                return False
                
        except Exception as e:
            logger.error("컨텐츠 등록 화면 진입 중 오류: %s", e)
            return False
    
    def add_files_via_dialog(self, file_paths: List[str], use_folder: bool = False) -> bool:
        """
        파일/폴더 선택 대화상자를 통해 파일 추가 (pyperclip 사용)
        
        Args:
            file_paths: 파일/폴더 경로 리스트
            use_folder: True면 폴더 선택 버튼 사용
        
        Returns:
            bool: 성공 여부
        """
        if self.is_stopped():
            logger.warning("⚠️ 중지 요청으로 파일 추가 중단")
            return False
        
        try:
            dlg = self._get_main_window()
            
            # 창을 맨 위로 가져오기 (강화)
            try:
                import win32gui
                import win32con
                hwnd = dlg.handle
                win32gui.ShowWindow(hwnd, win32con.SW_RESTORE)
                win32gui.SetForegroundWindow(hwnd)
                win32gui.BringWindowToTop(hwnd)
                time.sleep(0.2)
            except:
                pass
            
            dlg.set_focus()
            time.sleep(0.3)  # 포커스 안정화 대기
            
            # 파일 선택 버튼 클릭 (이미지 인식 방식)
            logger.debug("📤 파일 선택 버튼 클릭 시도 (citypic2.png)")
            # 사이트별 이미지 우선, 없으면 기본 이미지 사용
            if not self._click_by_image("citypic2.png", confidence=0.85, timeout=5):
                # fallback: castpic2.png 사용
                if not self._click_by_image("castpic2.png", confidence=0.85, timeout=3):
                    logger.error("❌ 파일 선택 버튼(citypic2/castpic2)을 찾을 수 없습니다.")
                    return False
            
            # 여러 파일 순차 처리
            import pyperclip
            total_files = len(file_paths)
            logger.debug("📁 총 %s개 파일 추가 시작", total_files)
            
            if total_files == 0:
                logger.error("❌ 파일 경로가 제공되지 않았습니다")
                return False
            
            success_count = 0
            for file_idx, file_path in enumerate(file_paths, 1):
                if self.is_stopped():
                    logger.warning("⚠️ 중지 요청으로 파일 추가 중단")
                    return False
                
                file_path = os.path.abspath(file_path)
                file_name = os.path.basename(file_path)
                logger.debug("[%s/%s] 파일 추가 중: %s", file_idx, total_files, file_name)
                
                # 첫 번째 파일이 아니면 파일 선택 버튼 다시 클릭
                if file_idx > 1:
                    logger.debug("[%s/%s] 다음 파일을 위해 파일 선택 버튼 다시 클릭...", file_idx, total_files)
                    time.sleep(0.5)  # 이전 파일 처리 완료 대기
                    
                    # 메인 창 다시 포커스
                    try:
                        dlg.set_focus()
                        time.sleep(0.3)
                    except:
                        pass
                    
                    # 파일 선택 버튼 다시 클릭
                    if not self._click_by_image("citypic2.png", confidence=0.85, timeout=5):
                        if not self._click_by_image("castpic2.png", confidence=0.85, timeout=3):
                            logger.warning("⚠️ 파일 선택 버튼 재클릭 실패, 계속 진행...")
                    
                    time.sleep(0.8)  # 대화상자 열림 대기
                
                # 클립보드에 경로 복사
                pyperclip.copy(file_path)
                
                time.sleep(1.5)  # 창 뜨는 시간 대기
                
                # Win32 백엔드 사용
                file_dialog = None
                desktop = Desktop(backend="win32")
                
                # 로그에서 확인된 정확한 제목: '파일을 선택해주세요'
                target_title = "파일을 선택해주세요"
                
                for _ in range(10):
                    try:
                        # class_name="#32770"은 윈도우 대화상자 공통 클래스
                        file_dialog = desktop.window(title=target_title, class_name="#32770")
                        if file_dialog.exists():
                            logger.debug("[파일시티] ✅ 파일 선택 창 발견 (%s/%s): %s", file_idx, total_files, target_title)
                            break
                    except:
                        pass
                    time.sleep(0.5)
                
                if not file_dialog or not file_dialog.exists():
                    logger.error("[파일시티] ❌ '%s' 창을 찾을 수 없습니다 (%s/%s)", target_title, file_idx, total_files)
                    continue  # 다음 파일로 계속
                
                # 경로 입력 및 엔터 (안정적인 단축키 방식)
                try:
                    logger.debug("[파일시티] 📝 파일 경로 입력 시도 (%s/%s): %s", file_idx, total_files, file_path)
                    
                    file_dialog.set_focus()
                    time.sleep(0.3)
                    
                    # 파일 이름 입력칸으로 이동 (Alt+N)
                    file_dialog.type_keys("%n")
                    time.sleep(0.2)
                    
                    # 붙여넣기 (Ctrl+V)
                    file_dialog.type_keys("^v")
                    time.sleep(0.5)
                    
                    # 열기 (Enter)
                    file_dialog.type_keys("{ENTER}")
                    
                    logger.debug("[파일시티] ✅ 파일 경로 입력 완료 (%s/%s): %s", file_idx, total_files, file_name)
                    success_count += 1
                    
                    # 다음 파일 추가 전 대기
                    if file_idx < total_files:
                        time.sleep(0.5)
                    
                except Exception as e:
                    logger.error("[파일시티] 키 입력 중 오류 (%s/%s): %s", file_idx, total_files, e)
                    continue  # 다음 파일로 계속
            
            # 모든 파일 처리 완료
            if success_count == total_files:
                logger.debug("[파일시티] ✅ 모든 파일 추가 완료 (%s/%s)", success_count, total_files)
                return True
            elif success_count > 0:
                logger.warning("[파일시티] ⚠️ 일부 파일만 추가됨 (%s/%s)", success_count, total_files)
                return True  # 일부라도 성공하면 True
            else:
                logger.error("[파일시티] ❌ 모든 파일 추가 실패")
                return False
                
        except Exception as e:
            logger.error("파일 추가 중 오류: %s", e)
            import traceback
            logger.error(traceback.format_exc()[:300])
            return False
    
    def click_extract_snapshot(self) -> bool:
        """
        추출하기 버튼 클릭 (BaseUploader 공통 헬퍼 사용)
        
        Returns:
            bool: 성공 여부
        """
        try:
            dlg = self._get_main_window()
            if not dlg:
                logger.error("❌ 메인 윈도우를 찾을 수 없습니다")
                return False
            
            dlg.set_focus()
            time.sleep(0.2)
            
            # 방법 1: auto_id로 찾기
            extract_btn = None
            if self.CONTROL_PATHS.get('extract_snapshot_button'):
                try:
                    extract_btn_spec = dlg.child_window(
                        auto_id=self.CONTROL_PATHS['extract_snapshot_button'],
                        control_type="Button"
                    )
                    if extract_btn_spec.exists(timeout=2):
                        extract_btn = extract_btn_spec.wrapper_object()
                        logger.debug("✅ 추출하기 버튼 발견 (auto_id)")
                except Exception as e:
                    logger.debug("auto_id로 추출하기 버튼 찾기 실패: %s", e)
            
            # 방법 2: 텍스트 기반 fallback
            if not extract_btn:
                extract_btn = self._click_button_by_text(
                    dlg,
                    button_texts=["추출", "이미지 추출", "추출하기"],
                    exclude_texts=["저장", "변경"]
                )
                if extract_btn:
                    logger.debug("✅ 추출하기 버튼 발견 (텍스트 기반)")
            
            if extract_btn:
                try:
                    extract_btn.wait("exists enabled visible", timeout=2)
                    extract_btn.click_input()
                    time.sleep(0.5)
                    logger.debug("✅ 추출하기 버튼 클릭 완료")
                    return True
                except Exception as e:
                    logger.error("추출하기 버튼 클릭 실패: %s", e)
                    return False
            else:
                logger.error("❌ 추출하기 버튼을 찾을 수 없습니다")
                return False
        except Exception as e:
            logger.error("추출하기 버튼 클릭 중 오류: %s", e)
            import traceback
            logger.error(traceback.format_exc()[:300])
            return False
    
    def click_save_changes(self) -> bool:
        """
        변경사항 저장 버튼 클릭 (BaseUploader 공통 헬퍼 사용)
        
        Returns:
            bool: 성공 여부
        """
        try:
            dlg = self._get_main_window()
            dlg.set_focus()
            time.sleep(0.2)
            return self._click_save_button(dlg)
        except Exception as e:
            logger.error("변경사항 저장 버튼 클릭 중 오류: %s", e)
            return False
    
    # BaseUploader 인터페이스 구현
    def prepare_upload(self) -> bool:
        """
        업로드 준비 (통일된 워크플로우)
        
        동작 순서:
        1. 프로그램 연결 또는 실행
        2. 메인 윈도우 찾기
        3. 로그인
        4. 컨텐츠 기본 설정 탭으로 이동
        5. 카테고리 설정 (category가 있으면 필수)
        6. 컨텐츠 등록 탭으로 이동
        
        예외 처리:
        - 각 단계 실패 시 즉시 False 반환
        - 카테고리 설정은 category가 있을 때만 필수
        """
        if not HAS_PYWINAUTO:
            logger.error("pywinauto가 설치되지 않았습니다")
            return False
        
        # 1. 프로그램 연결 및 메인창 찾기
        if not self._connect_or_launch():
            logger.error("❌ 프로그램 연결 실패")
            return False
        
        if not self.get_main_window():
            logger.error("❌ 메인 윈도우 찾기 실패")
            return False
        
        # 2. 로그인
        if not self.login_with_keyboard():
            logger.error("❌ 로그인 실패")
            return False
        
        # 2-1. 로그인 후 초기화: ESC/Enter로 팝업 닫기
        try:
            dlg = self._get_main_window()
            if dlg:
                dlg.set_focus()
                time.sleep(0.3)
                # ESC로 팝업 닫기
                dlg.type_keys("{ESC}")
                time.sleep(0.2)
                # Enter로 확인
                dlg.type_keys("{ENTER}")
                time.sleep(0.2)
                logger.debug("✅ 로그인 후 초기화 완료 (ESC, ENTER)")
        except Exception as e:
            logger.debug("로그인 후 초기화 중 오류 (무시 가능): %s", e)
        
        # 3. 컨텐츠 기본 설정 탭으로 이동
        if not self.goto_content_settings():
            logger.error("❌ 컨텐츠 기본 설정 탭 진입 실패")
            return False
        
        # 4. 카테고리 설정 (category가 있으면 필수)
        category = self.config.get('category', '')
        subcategory = self.config.get('subcategory', '')
        if category:
            logger.debug("📋 [파일시티] 카테고리 설정 시도: 대분류='%s', 소분류='%s'", category, subcategory)
            if not self.set_category_in_settings(category, subcategory):
                logger.error("❌ 카테고리 설정 실패")
                return False
            logger.debug("✅ [파일시티] 카테고리 설정 완료")
        else:
            logger.warning("⚠️ [파일시티] 카테고리가 설정되지 않았습니다. '웹하드 목록' 탭에서 카테고리를 설정해주세요.")
        
        # 5. 컨텐츠 등록 탭으로 이동
        if not self.goto_content_upload():
            logger.error("❌ 컨텐츠 등록 탭 진입 실패")
            return False
        
        return True
    
    def execute_upload(self) -> bool:
        """
        업로드 실행 (통일된 워크플로우)
        
        동작 순서:
        1. 파일 리스트 순회
        2. 각 파일에 대해:
           - 파일 업로드 버튼 클릭
           - 파일 대화상자에 경로 입력 (Alt+N → Ctrl+V → Enter)
           - 제목 입력 (config['title'] 또는 파일명에서 생성)
           - 이미지 추출 버튼 클릭
           - 변경사항 저장 버튼 클릭
        3. 모든 파일 처리 후 컨텐츠 등록 버튼 클릭
        
        파일 첨부 실패 처리 전략: B안
        - 한 파일 첨부 실패해도 나머지 파일은 계속 처리
        - 실패한 파일은 self._failed_files에 기록
        - 최종적으로 check_result()에서 uploaded_files/failed_files로 구분하여 반환
        """
        if self.is_stopped():
            logger.warning("⚠️ 중지 요청으로 업로드 실행 중단")
            return False
        
        # 실패한 파일 목록 초기화
        self._failed_files = []
        self._uploaded_files = []
        
        try:
            files = self.config.get('files', [])
            if not files:
                logger.error("❌ 업로드할 파일이 없습니다")
                return False
            
            dlg = self._get_main_window()
            if not dlg:
                logger.error("❌ 메인 윈도우를 찾을 수 없습니다")
                return False
            
            # 포커스 설정 후 ESC, 엔터 입력하여 초기화 (강화)
            dlg.set_focus()
            time.sleep(0.3)
            try:
                # ESC로 팝업 닫기 (여러 번 시도)
                for esc_retry in range(3):
                    dlg.type_keys("{ESC}")
                    time.sleep(0.2)
                # Enter로 확인
                dlg.type_keys("{ENTER}")
                time.sleep(0.2)
                logger.debug("✅ 포커스 설정 및 초기화 완료 (ESC, ENTER)")
            except Exception as e:
                logger.debug("초기화 중 오류 (무시 가능): %s", e)
            
            # 각 파일마다 반복 처리
            for idx, file_path in enumerate(files):
                logger.debug("\n%s", '='*60)
                logger.debug("📤 파일 %s/%s 처리 시작: %s", idx + 1, len(files), Path(file_path).name)
                logger.debug("%s", '='*60)
                
                # 두 번째 파일부터는 카테고리 설정 탭으로 이동하여 카테고리 재설정
                if idx > 0:
                    category = self.config.get('category', '')
                    subcategory = self.config.get('subcategory', '')
                    if category:
                        logger.debug("📋 [파일시티] 두 번째 파일부터 카테고리 재설정: %s > %s", category, subcategory)
                        if not self.goto_content_settings():
                            logger.warning("⚠️ 카테고리 설정 탭 진입 실패 (계속 진행)")
                        elif not self.set_category_in_settings(category, subcategory):
                            logger.warning("⚠️ 카테고리 재설정 실패 (계속 진행)")
                        else:
                            logger.debug("✅ 카테고리 재설정 완료")
                        
                        # 카테고리 설정 후 다시 컨텐츠 등록 탭으로 이동
                        if not self.goto_content_upload():
                            logger.warning("⚠️ 컨텐츠 등록 탭 진입 실패 (계속 진행)")
                
                # 1. 파일 첨부 버튼 클릭 → 대화상자에 경로 입력 → Enter
                use_folder = Path(file_path).is_dir()
                try:
                    if not self.add_files_via_dialog([file_path], use_folder=use_folder):
                        logger.error("❌ 파일 %s 첨부 실패: %s", idx + 1, Path(file_path).name)
                        self._failed_files.append(str(file_path))
                        continue  # 다음 파일로 계속 진행
                except Exception as e:
                    logger.error("❌ 파일 %s 첨부 중 예외 발생: %s", idx + 1, e)
                    self._failed_files.append(str(file_path))
                    continue  # 다음 파일로 계속 진행
                
                time.sleep(1.5)  # 파일 첨부 완료 대기
                
                # 2. 제목 입력
                title = self.config.get('title', '')
                if not title or not title.strip():
                    from app.tabs.upload_test_tab import generate_title_from_filename
                    title = generate_title_from_filename(file_path, min_length=10)
                
                try:
                    title_edit = dlg.child_window(
                        auto_id=self.CONTROL_PATHS['title_edit'],
                        control_type="Edit"
                    )
                    if title_edit.exists(timeout=2):
                        title_edit = title_edit.wrapper_object()
                        if HAS_PYPERCLIP:
                            import pyperclip
                            pyperclip.copy(title)
                            time.sleep(0.1)
                            title_edit.set_focus()
                            time.sleep(0.1)
                            title_edit.type_keys('^a', pause=0.01)
                            time.sleep(0.05)
                            title_edit.type_keys('^v', pause=0.01)
                            logger.debug("✅ 제목 입력 완료 (파일 %s): %s", idx + 1, title)
                        else:
                            title_edit.set_edit_text(title)
                            logger.debug("✅ 제목 입력 완료 (파일 %s): %s", idx + 1, title)
                except Exception as e:
                    logger.warning("제목 입력 실패 (파일 %s): %s", idx + 1, e)
                
                time.sleep(0.5)
                
                # 3. 스냅샷 업로드 (이미지 서치 워크플로우 사용)
                snapshot_path = self.config.get('snapshot_path')
                # 스냅샷 경로가 없으면 동영상 파일명과 같은 jpg 찾기
                if not snapshot_path:
                    snapshot_path = str(Path(file_path).with_suffix('.jpg'))
                
                # pic1 -> pic2 -> 파일선택 -> pic3 실행
                if snapshot_path and os.path.exists(snapshot_path):
                    if not self._upload_snapshot_workflow(snapshot_path):
                        logger.warning("⚠️ 파일 %s 스냅샷 업로드 실패 (계속 진행)", idx + 1)
                    time.sleep(0.5)
                
                # 4. 추가 이미지 업로드 (images 리스트)
                images = self.config.get('images', [])
                if images:
                    logger.debug("📸 파일 %s 추가 이미지 %s개 업로드 시작", idx + 1, len(images))
                    for img_idx, img_path in enumerate(images):
                        if os.path.exists(img_path):
                            if not self._upload_snapshot_workflow(img_path):
                                logger.warning("⚠️ 파일 %s 추가 이미지 %s 업로드 실패 (계속 진행)", idx + 1, img_idx + 1)
                            time.sleep(0.5)
                        else:
                            logger.warning("⚠️ 파일 %s 추가 이미지 %s 파일 없음: %s", idx + 1, img_idx + 1, img_path)
                
                time.sleep(0.5)
                
                # 5. 변경사항 저장 버튼 클릭
                logger.debug("💾 파일 %s 변경사항 저장 시도", idx + 1)
                if not self.click_save_changes():
                    # 이미지 인식 fallback
                    logger.warning("⚠️ 파일 %s 변경사항 저장 버튼 클릭 실패, 이미지 인식 시도 (pic4.png)", idx + 1)
                    if not self._click_by_image("pic4.png", confidence=0.85):
                        logger.error("❌ 파일 %s '변경 사항 저장' 버튼을 찾을 수 없습니다.", idx + 1)
                        self._failed_files.append(str(file_path))
                        continue  # 실패 시 다음 파일로
                
                time.sleep(1.0)  # 저장 처리 대기
                
                # 성공 처리
                self._uploaded_files.append(str(file_path))
                logger.debug("✅ 파일 %s 처리 완료\n", idx + 1)
                
                # 파일 간 간격 적용 (마지막 파일이 아니면)
                if idx < len(files) - 1:
                    from app.core.site_config import load_config
                    config = load_config()
                    settings_b = config.get('settings_b', {})
                    gap_per_file = settings_b.get('gap_per_file', 10)  # 기본값 10초
                    logger.debug("⏳ 파일 간 간격 %s초 대기 중...", gap_per_file)
                    time.sleep(gap_per_file)
            
            # 모든 파일 처리 후 최종 제출
            logger.debug("\n" + "="*60)
            logger.debug("🚀 최종 업로드 제출 시작")
            logger.debug("="*60)
            time.sleep(1.0)
            
            # 컨텐츠 등록 버튼 클릭 (BaseUploader 공통 헬퍼 사용)
            if not self._click_register_button(dlg, self.CONTROL_PATHS):
                logger.error("❌ 최종 업로드 제출 실패")
                return False
            
            # 실제 업로드 완료 기록 (submit_content 성공 시)
            try:
                from app.core.upload_history import add_upload_record
                title = self.config.get('title', '')
                if not title:
                    from app.tabs.upload_test_tab import generate_title_from_filename
                    if files:
                        title = generate_title_from_filename(files[0], min_length=10)
                add_upload_record(
                    site_key="파일시티",
                    title=title,
                    files=files
                )
                logger.debug("✅ 업로드 완료 기록 저장됨")
            except Exception as e:
                logger.warning("업로드 기록 저장 실패: %s", e)
            
            logger.debug("✅ 모든 파일 처리 및 업로드 제출 완료")
            
            # 제출 후 금지단어 팝업 확인 제거됨
            
            # 변환된 임시 PNG 파일들 정리 (대량 이미지 처리 시 디스크 공간 절약)
            try:
                self._cleanup_converted_images()
            except Exception as e:
                logger.warning("⚠️ 변환된 파일 정리 중 오류: %s", e)
            
            # 제출 완료 후 약간의 딜레이를 주고 앱 종료
            try:
                time.sleep(2)  # 2초 대기
                logger.debug("🔄 앱 종료 중...")
                if self.app:
                    self.app.kill()
                    logger.debug("✅ 앱 종료 완료")
            except Exception as e:
                logger.warning("⚠️ 앱 종료 실패: %s", e)
            
            return True
            
        except Exception as e:
            logger.error("업로드 실행 중 오류: %s", e)
            import traceback
            logger.error(traceback.format_exc()[:500])
            
            # 오류 발생 시에도 변환된 파일 정리 시도
            try:
                self._cleanup_converted_images()
            except:
                pass
            
            return False
    
    def check_result(self, timeout: int = 10) -> UploadResult:
        """
        업로드 결과 확인 (BaseUploader 공통 헬퍼 사용)
        
        동작 순서:
        1. content_list_view에서 업로드 상태 확인
        2. "완료", "실패", "진행" 등의 키워드로 상태 파싱
        3. 모든 항목이 완료되면 COMPLETED 반환
        4. 일부 실패가 있으면 FAILED 반환 (uploaded_files/failed_files 구분)
        5. 타임아웃 시 FAILED 반환
        
        Note: 타임아웃을 30초로 단축 (등록 버튼 클릭 후 빠르게 완료 처리)
        """
        try:
            dlg = self._get_main_window()
            # 타임아웃을 30초로 단축하여 빠르게 완료 처리
            return self._wait_for_upload_complete(dlg, self.CONTROL_PATHS, timeout)
        except Exception as e:
            logger.error("업로드 결과 확인 중 오류: %s", e)
            # execute_upload에서 기록한 실패 파일 정보 활용
            uploaded = getattr(self, '_uploaded_files', [])
            failed = getattr(self, '_failed_files', [])
            
            if failed:
                return UploadResult(
                    status=UploadStatus.FAILED,
                    message=f"업로드 결과 확인 중 오류: {str(e)}",
                    uploaded_files=uploaded,
                    failed_files=failed
                )
            else:
                return UploadResult(
                    status=UploadStatus.COMPLETED,
                    message="업로드 등록 완료",
                    uploaded_files=uploaded or self.config.get('files', [])
                )
