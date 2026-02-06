"""
미투디스크 Smart Uploader 업로더 어댑터
pywinauto를 사용하여 "미투디스크 Smart Uploader" 프로그램을 제어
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


class Me2diskUploader(BaseUploader):
    """미투디스크 Smart Uploader 클래스"""
    
    # 컨트롤 경로
    CONTROL_PATHS = {
        # 메인 윈도우
        'main_window': '미투디스크 Smart Uploader',
        'main_window_auto_id': 'MainWindow',
        
        # 로그인 관련
        'login_window': '로그인',
        'login_frame': 'MainWindow.centralwidget.mainViewPager.loginWindow.siteLoginFrame',
        'login_id_edit': 'MainWindow.centralwidget.mainViewPager.loginWindow.siteLoginFrame.userIdEdit',
        'login_pw_edit': 'MainWindow.centralwidget.mainViewPager.loginWindow.siteLoginFrame.userPasswordEdit',
        'login_button': 'MainWindow.centralwidget.mainViewPager.loginWindow.siteLoginFrame.loginButton',
        'login_auto_login_check': 'MainWindow.centralwidget.mainViewPager.loginWindow.siteLoginFrame.checkBoxAutoLogin',
        
        # 사이드 메뉴
        'side_menu': 'MainWindow.centralwidget.mainViewPager.workWindow.sideMenu',
        'btn_upload_default_setup': 'MainWindow.centralwidget.mainViewPager.workWindow.sideMenu.sideTapButtonUploadDefaultSetup',
        'btn_content_upload': 'MainWindow.centralwidget.mainViewPager.workWindow.sideMenu.sideTapButtonUpload',
        'btn_help': 'MainWindow.centralwidget.mainViewPager.workWindow.sideMenu.sideTapButtonHelp',
        
        # 상단 헤더
        'header': 'MainWindow.centralwidget.mainViewPager.workWindow.seenHeader',
        
        # 좌측 컨텐츠 목록 / 파일 선택
        'content_list_body': 'MainWindow.centralwidget.mainViewPager.workWindow.stackBody.uploadView.widget.contentListBody',
        'file_select_btn': 'MainWindow.centralwidget.mainViewPager.workWindow.stackBody.uploadView.widget.contentListBody.fileSelectButton',
        'folder_select_btn': 'MainWindow.centralwidget.mainViewPager.workWindow.stackBody.uploadView.widget.contentListBody.folderSelectButton',
        'content_list_view': 'MainWindow.centralwidget.mainViewPager.workWindow.stackBody.uploadView.widget.contentListBody.contentListView',
        'content_list_all_select_btn': 'MainWindow.centralwidget.mainViewPager.workWindow.stackBody.uploadView.widget.contentListBody.contentListAllSelectButton',
        'content_list_select_delete_btn': 'MainWindow.centralwidget.mainViewPager.workWindow.stackBody.uploadView.widget.contentListBody.contentListSelectDeleteButton',
        'register_content_btn': 'MainWindow.centralwidget.mainViewPager.workWindow.stackBody.uploadView.widget.contentListBody.registerContentButton',
        'file_list_view': 'MainWindow.centralwidget.mainViewPager.workWindow.stackBody.uploadView.widget.contentListBody.fileListView',
        
        # 우측 컨텐츠 개별 설정
        'content_set_data_body': 'MainWindow.centralwidget.mainViewPager.workWindow.stackBody.uploadView.widget_2.contentSetDataBody.frameContentSetDataBody',
        'title_edit': 'MainWindow.centralwidget.mainViewPager.workWindow.stackBody.uploadView.widget_2.contentSetDataBody.frameContentSetDataBody.contentTitleEdit',
        'latest_unopened_checkbox': 'MainWindow.centralwidget.mainViewPager.workWindow.stackBody.uploadView.widget_2.contentSetDataBody.frameContentSetDataBody.latestUnopenedCheckBox',
        'extract_snapshot_count_spinbox': 'MainWindow.centralwidget.mainViewPager.workWindow.stackBody.uploadView.widget_2.contentSetDataBody.frameContentSetDataBody.extractSnapshotCountSpinBox',
        'extract_snapshot_button': 'MainWindow.centralwidget.mainViewPager.workWindow.stackBody.uploadView.widget_2.contentSetDataBody.frameContentSetDataBody.extractSnapshotButton',
        
        # 컨텐츠 기본 설정 탭 (카테고리 설정)
        'default_setup_view': 'MainWindow.centralwidget.mainViewPager.workWindow.stackBody.defaultSetupView',
        'category_and_title_setup_body': 'MainWindow.centralwidget.mainViewPager.workWindow.stackBody.defaultSetupView.widget.categoryAndTitleSetupBody',
        'frame_category_and_title_setup': 'MainWindow.centralwidget.mainViewPager.workWindow.stackBody.defaultSetupView.widget.categoryAndTitleSetupBody.FrameCategoryAndTitleSetup',
        'default_main_cate_combo': 'MainWindow.centralwidget.mainViewPager.workWindow.stackBody.defaultSetupView.widget.categoryAndTitleSetupBody.FrameCategoryAndTitleSetup.defaultMainCateComboBox',
        'default_sub_cate_combo': 'MainWindow.centralwidget.mainViewPager.workWindow.stackBody.defaultSetupView.widget.categoryAndTitleSetupBody.FrameCategoryAndTitleSetup.defaultSubCateComboBox',
    }
    
    def __init__(self, config: Dict[str, Any], program_path: Optional[str] = None):
        """
        Args:
            config: 업로드 설정
            program_path: 미투디스크 Smart Uploader 프로그램 경로 (None이면 자동 탐색)
        """
        super().__init__(config)
        self.program_path = program_path
        self.app: Optional[Application] = None
        self.dlg = None
        self._main_window = None
        self._failed_files = []  # 파일 첨부 실패 목록
        self._uploaded_files = []  # 성공한 파일 목록
    
    def _connect_or_launch(self) -> bool:
        """미투디스크 Smart Uploader 프로그램에 연결하거나 실행"""
        start_time = time.time()
        exact_title = "미투디스크 Smart Uploader"
        MAX_TIME = 80.0  # 최대 80초 (프로그램 실행 + 창 찾기) - 렉 대응
        
        try:
            # [1] 이미 실행 중인 프로그램 연결 시도
            try:
                self.app = Application(backend="uia").connect(title=exact_title, timeout=0.2)
                self._main_window = self.app.window(title=exact_title)
                if self._main_window.exists(timeout=0.1):
                    elapsed = time.time() - start_time
                    logger.debug("기존 실행 중인 미투디스크 Smart Uploader에 바로 연결됨")
                    return True
            except (ElementNotFoundError, Exception):
                self.app = None
                self._main_window = None
            
            # [2] 프로그램 실행
            if time.time() - start_time < MAX_TIME - 5.0:
                if not self.program_path:
                    from core.program_finder import find_me2disk_program
                    self.program_path = find_me2disk_program()
                
                if not self.program_path or not Path(self.program_path).exists():
                    elapsed = time.time() - start_time
                    logger.error("미투디스크 Smart Uploader 프로그램을 찾을 수 없습니다")
                    return False
                
                import subprocess
                try:
                    subprocess.Popen([self.program_path], shell=False)
                except OSError as e:
                    if e.winerror == 740:
                        subprocess.Popen([self.program_path], shell=True)
                        time.sleep(5.0)
                    else:
                        elapsed = time.time() - start_time
                        logger.error("프로그램 실행 실패: %s", e)
                        return False
                except Exception as e:
                    elapsed = time.time() - start_time
                    logger.error("프로그램 실행 중 오류: %s", e)
                    return False
                
                logger.info("프로그램 실행 완료, 5초 대기 후 창 찾기 시작...")
                time.sleep(5.0)  # 무조건 5초 대기 (렉 대응)
            
            # [3] 창 찾기 (Desktop 먼저 찾고, 찾은 창에 대해 connect)
            window_found = False
            try:
                # Desktop으로 창 먼저 찾기
                desktop = Desktop(backend="uia")
                target_window = desktop.window(title_re=".*미투디스크.*Smart.*Uploader.*")
                if target_window.exists(timeout=0.5):
                    win_text = target_window.window_text()
                    logger.debug("미투디스크 창 발견 (Desktop)")
                    
                    # 찾은 창에 대해 connect
                    try:
                        self.app = Application(backend="uia").connect(title=exact_title, timeout=0.5)
                        self._main_window = self.app.window(title=exact_title)
                        if self._main_window.exists(timeout=0.2):
                            elapsed = time.time() - start_time
                            logger.debug("미투디스크 Smart Uploader 연결 성공")
                            window_found = True
                    except Exception as e:
                        logger.debug("connect 실패, 재시도: %s", e)
                        # 재시도 루프
                        for attempt in range(150):  # 최대 15초 (렉 대응)
                            if time.time() - start_time >= MAX_TIME:
                                break
                            try:
                                self.app = Application(backend="uia").connect(title=exact_title, timeout=0.2)
                                self._main_window = self.app.window(title=exact_title)
                                if self._main_window.exists(timeout=0.2):
                                    elapsed = time.time() - start_time
                                    logger.debug("미투디스크 Smart Uploader 연결 성공 (재시도 %d)", attempt+1)
                                    window_found = True
                                    break
                            except:
                                pass
                            time.sleep(0.1)
            except:
                # Desktop 스캔 실패 시 일반 connect 시도
                for attempt in range(150):  # 최대 15초 (렉 대응)
                    if time.time() - start_time >= MAX_TIME:
                        break
                    try:
                        self.app = Application(backend="uia").connect(title=exact_title, timeout=0.2)
                        self._main_window = self.app.window(title=exact_title)
                        if self._main_window.exists(timeout=0.2):
                            elapsed = time.time() - start_time
                            logger.debug("미투디스크 Smart Uploader 연결 성공 (시도: %d)", attempt + 1)
                            window_found = True
                            break
                    except (ElementNotFoundError, Exception):
                        pass
                    time.sleep(0.1)
            
            if window_found:
                return True
            
            elapsed = time.time() - start_time
            logger.error("프로그램 연결 실패")
            logger.error("창 제목이 '%s'인지 확인하세요", exact_title)
            
            # 디버깅: 현재 실행 중인 창 목록 출력
            try:
                desktop = Desktop(backend="uia")
                all_windows = desktop.windows()
                logger.error("현재 Desktop에 있는 창 목록: %d개", len(all_windows))
                for i, win in enumerate(all_windows[:10]):  # 최대 10개만
                    try:
                        win_text = win.window_text()
                        if win_text and ("미투디스크" in win_text or "Smart" in win_text):
                            logger.error("%d. %s", i+1, win_text)
                    except:
                        pass
            except Exception as e:
                logger.debug("창 목록 조회 실패: %s", e)
            
            return False
            
        except Exception as e:
            elapsed = time.time() - start_time
            logger.error("미투디스크 Smart Uploader 연결 중 오류: %s", e)
            return False
    
    def _get_main_window(self):
        """메인 윈도우 반환 (헬퍼 메서드)"""
        if not self._main_window:
            if self.app:
                try:
                    self._main_window = self.app.window(title_re=".*미투디스크.*Smart.*Uploader.*")
                except:
                    try:
                        self._main_window = self.app.window(auto_id=self.CONTROL_PATHS['main_window_auto_id'])
                    except:
                        pass
        return self._main_window
    
    def get_main_window(self, timeout: int = 5) -> bool:
        """
        메인 윈도우 찾기
        
        Args:
            timeout: 대기 시간 (초)
        
        Returns:
            bool: 성공 여부
        """
        start_time = time.time()
        exact_title = "미투디스크 Smart Uploader"
        MAX_TIME = min(3.0, timeout)  # 최대 3초 또는 timeout 중 작은 값
        
        try:
            # [1] 캐시된 _main_window 재사용 (즉시 True 리턴)
            if self._main_window:
                try:
                    if self._main_window.exists(timeout=0.1):
                        elapsed = time.time() - start_time
                        logger.debug("메인 윈도우 이미 확보됨 (캐시 재사용)")
                        return True
                except:
                    pass
                self._main_window = None
            
            # [2] 새로 찾는 루프 (시간 제한 내에서만)
            loop_start = time.time()
            while time.time() - loop_start < MAX_TIME:
                try:
                    if not self._main_window:
                        # 정확한 title 기반 윈도우 핸들을 우선 시도
                        try:
                            self._main_window = self.app.window(title=exact_title)
                        except:
                            # Fallback 1: auto_id 기반 (정규식 제거)
                            try:
                                self._main_window = self.app.window(auto_id=self.CONTROL_PATHS['main_window_auto_id'])
                            except:
                                pass
                    
                    if self._main_window and self._main_window.exists(timeout=0.1):
                        elapsed = time.time() - start_time
                        logger.debug("메인 윈도우 찾기 성공")
                        return True
                except Exception as e:
                    logger.debug("메인 윈도우 찾기 재시도: %s", e)
                
                time.sleep(0.1)
            
            # [3] 타임아웃 시 처리
            elapsed = time.time() - start_time
            logger.error("메인 윈도우를 %d초 내에 찾을 수 없습니다", MAX_TIME)
            return False
            
        except Exception as e:
            elapsed = time.time() - start_time
            logger.error("메인 윈도우 찾기 중 오류: %s", e)
            return False
    
    def goto_content_settings(self) -> bool:
        """
        "컨텐츠 기본 설정" 화면 진입
        
        Returns:
            bool: 성공 여부
        """
        try:
            dlg = self._get_main_window()
            
            # 메인 창 활성화
            try:
                dlg.set_focus()
                time.sleep(0.05)  # 0.2 -> 0.05로 단축
            except:
                pass
            
            # 사이드 메뉴에서 "컨텐츠 기본 설정" 버튼 찾기
            settings_btn = None
            
            # 방법 1: auto_id로 찾기
            try:
                settings_btn = dlg.child_window(
                    auto_id=self.CONTROL_PATHS['btn_upload_default_setup'],
                    control_type="Button"
                )
                if settings_btn.exists(timeout=0.2):  # 1.0 -> 0.2로 단축
                    settings_btn = settings_btn.wrapper_object()
                    logger.info("✅ 컨텐츠 기본 설정 버튼 발견 (auto_id)")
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
                                logger.debug("컨텐츠 기본 설정 버튼 발견 (제목): %s", title)
                                break
                        except:
                            continue
                except Exception as e:
                    logger.warning("버튼 검색 중 오류: %s", e)
            
            if settings_btn:
                # 버튼이 비활성화되어 있는지 확인 (이미 해당 화면)
                try:
                    if not settings_btn.is_enabled():
                        logger.info("컨텐츠 기본 설정 버튼이 비활성화됨 (이미 해당 화면)")
                        return True
                except:
                    pass
                
                settings_btn.click_input()
                time.sleep(0.1)  # 0.5 -> 0.1로 단축
                logger.info("✅ 컨텐츠 기본 설정 화면 진입 성공")
                
                # 화면 전환 확인 (카테고리 콤보박스가 보이는지 확인)
                try:
                    main_combo = dlg.child_window(
                        auto_id=self.CONTROL_PATHS['default_main_cate_combo'],
                        control_type="ComboBox"
                    )
                    if main_combo.exists(timeout=0.2):  # 1.0 -> 0.2로 단축
                        logger.info("✅ 카테고리 ComboBox 확인됨 - 설정 탭 진입 완료")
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
            
            logger.debug("[미투디스크] 카테고리 설정: %s > %s", category, subcategory)
            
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
                    time.sleep(0.3)  # 대분류 변경 후 소분류 목록 업데이트 대기
                    
                    sub_combo = dlg.child_window(
                        auto_id=self.CONTROL_PATHS['default_sub_cate_combo'],
                        control_type="ComboBox"
                    )
                    if sub_combo.exists(timeout=1.0):
                        sub_combo = sub_combo.wrapper_object()
                        # 화살표 키로 스크롤하면서 선택
                        cat2_success = self._select_category_in_combo(sub_combo, subcategory, "소분류")
                    else:
                        logger.warning("소분류 ComboBox를 찾을 수 없습니다")
                except Exception as e:
                    logger.error("소분류 설정 중 오류: %s", e)
            
            # 카테고리 설정 후 저장 버튼 클릭 (이미지 인식)
            if cat1_success:
                time.sleep(0.5)  # 카테고리 선택 완료 대기
                logger.info("💾 카테고리 설정 저장 버튼 클릭 시도 (diskpic1.png)")
                # 사이트별 이미지 우선, 없으면 기본 이미지 사용
                if not self._click_by_image("diskpic1.png", confidence=0.85, timeout=5):
                    # fallback: citypic1.png 사용 (파일시티와 동일한 경우)
                    if not self._click_by_image("citypic1.png", confidence=0.85, timeout=3):
                        logger.warning("⚠️ 카테고리 설정 저장 버튼을 찾을 수 없습니다 (계속 진행)")
                else:
                    logger.info("✅ 카테고리 설정 저장 완료")
                    time.sleep(1.0)  # 저장 처리 대기
                
                elapsed = time.time() - start_time
                logger.debug("카테고리 설정 완료: %s", category)
                return True
            else:
                elapsed = time.time() - start_time
                logger.error("카테고리 설정 실패")
                return False
                
        except Exception as e:
            elapsed = time.time() - start_time
            logger.error("카테고리 설정 중 오류: %s", e)
            return False
    
    def goto_content_upload(self) -> bool:
        """
        "컨텐츠 등록" 화면 진입
        
        Returns:
            bool: 성공 여부
        """
        try:
            dlg = self._main_window
            
            # 사이드 메뉴에서 "컨텐츠 등록" 버튼 찾기
            try:
                upload_btn = dlg.child_window(
                    auto_id=self.CONTROL_PATHS['btn_content_upload'],
                    control_type="Button"
                )
                
                if not upload_btn.exists(timeout=2):
                    # 대체 방법: title로 찾기
                    upload_btn = dlg.child_window(title="컨텐츠 등록", control_type="Button")
                
                if upload_btn.exists(timeout=0.2):  # 2 -> 0.2로 단축
                    upload_btn.wait("exists enabled visible", timeout=0.2)  # 3 -> 0.2로 단축
                    upload_btn.click_input()
                    time.sleep(0.05)  # 0.3 -> 0.05로 단축
                    
                    # 상단 헤더에서 "컨텐츠 등록" 텍스트 확인
                    try:
                        header = dlg.child_window(auto_id=self.CONTROL_PATHS['header'])
                        if header.exists(timeout=3):
                            # 헤더 내의 라벨 찾기
                            try:
                                header_label = header.child_window(control_type="Text")
                                header_text = header_label.window_text()
                                if "컨텐츠 등록" in header_text:
                                    logger.info("컨텐츠 등록 화면 진입 성공 (헤더 확인)")
                                    return True
                            except:
                                # 헤더 전체 텍스트 확인
                                header_text = header.window_text()
                                if "컨텐츠 등록" in header_text:
                                    logger.info("컨텐츠 등록 화면 진입 성공 (헤더 텍스트 확인)")
                                    return True
                            
                            # 헤더 확인 실패해도 계속 진행 (화면 전환은 완료되었을 수 있음)
                            logger.warning("헤더 텍스트 확인 실패, 계속 진행")
                            return True
                    except Exception as e:
                        logger.warning("헤더 확인 실패, 계속 진행: %s", e)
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
        파일/폴더 선택 대화상자를 통해 파일 추가
        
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
            if not dlg:
                logger.error("❌ 메인 윈도우를 찾을 수 없습니다")
                return False
            
            # 파일 또는 폴더 선택 버튼 클릭 (이미지 인식 방식)
            if use_folder:
                logger.info("📁 폴더 선택 버튼 클릭 시도 (기존 방식 유지)")
                # 폴더 선택은 기존 방식 유지 (이미지 인식 필요시 추가)
                try:
                    select_btn = dlg.child_window(
                        auto_id=self.CONTROL_PATHS['folder_select_btn'],
                        control_type="Button"
                    )
                    if select_btn.exists(timeout=2):
                        select_btn.wait("exists enabled visible", timeout=0.2)
                        select_btn.click_input()
                        time.sleep(0.5)
                        logger.info("✅ 폴더 선택 버튼 클릭 완료")
                    else:
                        logger.error("❌ 폴더 선택 버튼을 찾을 수 없습니다")
                        return False
                except Exception as e:
                    logger.error("폴더 선택 버튼 클릭 실패: %s", e)
                    return False
            else:
                # 파일 선택 버튼 클릭 (이미지 인식)
                logger.debug("파일 선택 버튼 클릭 시도")
                # 사이트별 이미지 우선, 없으면 기본 이미지 사용
                if not self._click_by_image("diskpic2.png", confidence=0.85, timeout=5):
                    # fallback: citypic2.png 사용 (파일시티와 동일한 경우)
                    if not self._click_by_image("citypic2.png", confidence=0.85, timeout=3):
                        logger.error("❌ 파일 선택 버튼(diskpic2/citypic2)을 찾을 수 없습니다.")
                        return False
                
                time.sleep(0.3)  # 대화상자 열림 대기 (0.8 -> 0.3으로 단축)
            
            # 여러 파일 순차 처리
            import os
            import pyperclip
            total_files = len(file_paths)
            logger.debug("총 %d개 파일 추가 시작", total_files)
            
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
                logger.debug("[%d/%d] 파일 추가 중: %s", file_idx, total_files, file_name)
                
                # 첫 번째 파일이 아니면 파일 선택 버튼 다시 클릭
                if file_idx > 1:
                    logger.debug("[%d/%d] 다음 파일을 위해 파일 선택 버튼 다시 클릭", file_idx, total_files)
                    time.sleep(0.5)  # 이전 파일 처리 완료 대기
                    
                    # 메인 창 다시 포커스
                    try:
                        dlg.set_focus()
                        time.sleep(0.3)
                    except:
                        pass
                    
                    # 파일 선택 버튼 다시 클릭
                    if not self._click_by_image("diskpic2.png", confidence=0.85, timeout=5):
                        if not self._click_by_image("citypic2.png", confidence=0.85, timeout=3):
                            logger.warning("⚠️ 파일 선택 버튼 재클릭 실패, 계속 진행...")
                    
                    time.sleep(0.3)  # 대화상자 열림 대기
                
                # 클립보드에 경로 복사
                pyperclip.copy(file_path)
                
                # [핵심 수정] Win32 백엔드로 '파일을 선택해주세요' 창 찾기
                file_dialog = None
                logger.debug("[미투디스크] 파일 대화상자 대기 중 (%d/%d)", file_idx, total_files)
                
                time.sleep(0.5)  # 창 뜨는 시간 대기
                
                # Win32 백엔드 사용 (핵심 수정)
                desktop = Desktop(backend="win32")
                
                # 로그에서 확인된 정확한 제목: '파일을 선택해주세요'
                target_title = "파일을 선택해주세요"
                
                # 여러 창이 매칭될 수 있으므로 windows()로 모든 창을 찾아서 필터링
                for _ in range(6):  # 10 -> 6으로 단축 (최대 3초)
                    try:
                        # 모든 창을 찾아서 필터링 (여러 창이 매칭될 수 있음)
                        all_windows = desktop.windows()
                        matching_windows = []
                        for win in all_windows:
                            try:
                                win_title = win.window_text()
                                win_class = win.class_name()
                                if target_title in win_title and win_class == "#32770":
                                    matching_windows.append(win)
                            except:
                                continue
                        
                        if matching_windows:
                            # 첫 번째 매칭된 창 사용 (가장 최근에 열린 창일 가능성)
                            file_dialog = matching_windows[0]
                            if file_dialog.exists():
                                logger.debug("[미투디스크] 파일 선택 창 발견 (Win32): %d개 중 첫 번째 사용", len(matching_windows))
                                break
                    except Exception as e:
                        logger.debug("창 찾기 시도 실패: %s", e)
                        pass
                    time.sleep(0.3)  # 0.5 -> 0.3으로 단축
                
                # file_dialog 존재 확인 (DialogWrapper에는 exists() 메서드가 없을 수 있음)
                try:
                    if not file_dialog:
                        logger.error("[미투디스크] '%s' 창을 찾을 수 없습니다 (%d/%d)", target_title, file_idx, total_files)
                        continue  # 다음 파일로 계속
                    # exists() 메서드가 있으면 확인, 없으면 그냥 진행
                    if hasattr(file_dialog, 'exists'):
                        if not file_dialog.exists():
                            logger.error("[미투디스크] '%s' 창이 존재하지 않습니다 (%d/%d)", target_title, file_idx, total_files)
                            continue  # 다음 파일로 계속
                except AttributeError:
                    # exists() 메서드가 없으면 그냥 진행 (DialogWrapper는 이미 찾았으므로)
                    logger.debug("[미투디스크] DialogWrapper.exists() 메서드 없음, 계속 진행")
                except Exception as e:
                    logger.error("[미투디스크] 파일 대화상자 확인 중 오류 (%d/%d): %s", file_idx, total_files, e)
                    continue  # 다음 파일로 계속
                
                # 경로 입력 및 엔터 (대화상자에 직접 포커스)
                try:
                    logger.debug("[미투디스크] 파일 경로 입력 시도 (%d/%d)", file_idx, total_files)
                    
                    # 대화상자에 포커스
                    file_dialog.set_focus()
                    time.sleep(0.5)  # 포커스 안정화 대기
                    
                    # [핵심] Alt + N : 파일 이름 입력칸으로 포커스 강제 이동
                    file_dialog.type_keys("%n")
                    time.sleep(0.2)
                    
                    # Ctrl + V : 클립보드 내용(파일 경로) 붙여넣기
                    file_dialog.type_keys("^v")
                    time.sleep(0.5)  # 입력 대기
                    
                    # Enter : 열기 버튼 클릭 효과
                    file_dialog.type_keys("{ENTER}")
                    time.sleep(0.3)
                    
                    logger.debug("[미투디스크] 파일 선택 완료 (%d/%d)", file_idx, total_files)
                    success_count += 1
                    
                    # 다음 파일 추가 전 대기
                    if file_idx < total_files:
                        time.sleep(0.5)
                    
                except Exception as e:
                    logger.error("[미투디스크] 파일 경로 입력 중 오류 (%d/%d): %s", file_idx, total_files, e)
                    continue  # 다음 파일로 계속
            
            # 모든 파일 처리 완료
            if success_count == total_files:
                logger.debug("[미투디스크] 모든 파일 추가 완료 (%d/%d)", success_count, total_files)
                return True
            elif success_count > 0:
                logger.warning("[미투디스크] 일부 파일만 추가됨 (%d/%d)", success_count, total_files)
                return True  # 일부라도 성공하면 True
            else:
                logger.error("[미투디스크] 모든 파일 추가 실패")
                return False
                
        except Exception as e:
            logger.error("파일 추가 중 오류: %s", e)
            return False
    
    # 현재 미사용
    def fill_metadata_for_item(self, title: str, description: str = "", 
                               latest_unopened: bool = False,
                               category: str = "", subcategory: str = "",
                               point: int = 0, is_adult: bool = False,
                               extract_snapshot: bool = False, snapshot_count: int = 0) -> bool:
        """
        메타데이터 입력
        
        Args:
            title: 제목
            description: 상세 설명
            latest_unopened: 최신/미개봉 노출 여부
            category: 대분류
            subcategory: 소분류
            point: 포인트
            is_adult: 성인자료 여부
            extract_snapshot: 이미지 추출 여부
            snapshot_count: 이미지 추출 개수
        
        Returns:
            bool: 성공 여부
        """
        try:
            dlg = self._main_window
            
            # 제목 입력
            try:
                title_edit = dlg.child_window(
                    auto_id=self.CONTROL_PATHS['title_edit'],
                    control_type="Edit"
                )
                if title_edit.exists(timeout=2):
                    title_edit.wait("exists enabled visible", timeout=3)
                    title_edit.set_edit_text(title)
                    time.sleep(0.3)
                    logger.debug("제목 입력: %s", title)
            except Exception as e:
                logger.warning("제목 입력 실패: %s", e)
            
            # 최신/미개봉 체크박스
            if latest_unopened:
                try:
                    latest_check = dlg.child_window(
                        auto_id=self.CONTROL_PATHS['latest_unopened_checkbox'],
                        control_type="CheckBox"
                    )
                    if latest_check.exists(timeout=2):
                        latest_check.wait("exists enabled visible", timeout=3)
                        if not latest_check.is_checked():
                            latest_check.click_input()
                            time.sleep(0.2)
                            logger.info("최신/미개봉 체크 완료")
                except Exception as e:
                    logger.warning("최신/미개봉 체크박스 설정 실패: %s", e)
            
            # 이미지 추출 설정
            if extract_snapshot and snapshot_count > 0:
                try:
                    snapshot_spinbox = dlg.child_window(
                        auto_id=self.CONTROL_PATHS['extract_snapshot_count_spinbox'],
                        control_type="Spinner"
                    )
                    if snapshot_spinbox.exists(timeout=2):
                        # SpinBox 값 설정 (간접적으로 +/- 버튼 사용)
                        current_value = snapshot_spinbox.value()
                        diff = snapshot_count - current_value
                        if diff > 0:
                            plus_btn = snapshot_spinbox.child_window(control_type="Button")
                            for _ in range(diff):
                                plus_btn.click_input()
                                time.sleep(0.1)
                        elif diff < 0:
                            minus_btn = snapshot_spinbox.child_window(control_type="Button")
                            for _ in range(abs(diff)):
                                minus_btn.click_input()
                                time.sleep(0.1)
                        
                        # 이미지 추출 버튼 클릭
                        snapshot_btn = dlg.child_window(
                            auto_id=self.CONTROL_PATHS['extract_snapshot_button'],
                            control_type="Button"
                        )
                        if snapshot_btn.exists(timeout=0.2):  # 2 -> 0.2로 단축
                            snapshot_btn.click_input()
                            time.sleep(0.05)  # 0.3 -> 0.05로 단축
                            logger.debug("이미지 추출 설정: %d개", snapshot_count)
                except Exception as e:
                    logger.warning("이미지 추출 설정 실패: %s", e)
            
            # 카테고리 선택 (동적 탐색)
            if category or subcategory:
                try:
                    # category 관련 ComboBox 찾기
                    combos = dlg.descendants(control_type="ComboBox")
                    for combo in combos:
                        auto_id = combo.element_info.automation_id
                        title_text = combo.window_text()
                        if "category" in auto_id.lower() or "카테고리" in title_text:
                            try:
                                if category:
                                    combo.select(category)
                                    time.sleep(0.3)
                                    logger.debug("대분류 선택: %s", category)
                                if subcategory:
                                    # 두 번째 카테고리 ComboBox 찾기
                                    for combo2 in combos:
                                        if combo2 != combo:
                                            combo2.select(subcategory)
                                            time.sleep(0.3)
                                            logger.debug("소분류 선택: %s", subcategory)
                                            break
                            except:
                                pass
                            break
                except Exception as e:
                    logger.warning("카테고리 선택 실패: %s", e)
            
            # 포인트 입력 (동적 탐색)
            if point > 0:
                try:
                    edits = dlg.descendants(control_type="Edit")
                    for edit in edits:
                        auto_id = edit.element_info.automation_id
                        if "point" in auto_id.lower() or "포인트" in auto_id.lower():
                            edit.set_edit_text(str(point))
                            time.sleep(0.3)
                            logger.debug("포인트 입력: %s", point)
                            break
                except Exception as e:
                    logger.warning("포인트 입력 실패: %s", e)
            
            # 성인자료 체크박스 (동적 탐색)
            if is_adult:
                try:
                    checkboxes = dlg.descendants(control_type="CheckBox")
                    for checkbox in checkboxes:
                        auto_id = checkbox.element_info.automation_id
                        title_text = checkbox.window_text()
                        if "adult" in auto_id.lower() or "성인" in title_text:
                            if not checkbox.is_checked():
                                checkbox.click_input()
                                time.sleep(0.2)
                                logger.info("성인자료 체크 완료")
                            break
                except Exception as e:
                    logger.warning("성인자료 체크박스 설정 실패: %s", e)
            
            # SmartEditor 영역에 설명 입력
            if description:
                try:
                    # SmartEditor 영역 찾기 (여러 Custom/Button으로 구성)
                    # 에디터 영역은 보통 큰 Pane 또는 Document
                    editor_pane = None
                    
                    # 방법 1: Pane 중 에디터 영역 찾기
                    try:
                        panes = dlg.descendants(control_type="Pane")
                        for pane in panes:
                            rect = pane.rectangle()
                            if rect.width() > 300 and rect.height() > 100:
                                # 에디터 영역일 가능성
                                editor_pane = pane
                                break
                    except:
                        pass
                    
                    # 방법 2: Document 컨트롤 찾기
                    if not editor_pane:
                        try:
                            editor_pane = dlg.child_window(control_type="Document")
                        except:
                            pass
                    
                    if editor_pane:
                        # 에디터 영역 클릭하여 포커스
                        editor_pane.click_input()
                        time.sleep(0.5)
                        
                        # 기존 내용 선택 후 삭제
                        editor_pane.type_keys('^a')  # Ctrl+A
                        time.sleep(0.2)
                        editor_pane.type_keys('{DELETE}')  # Delete
                        time.sleep(0.2)
                        
                        # 텍스트 입력 (줄 단위로 나누어 전송)
                        lines = description.split('\n')
                        for i, line in enumerate(lines):
                            editor_pane.type_keys(line, with_spaces=True)
                            if i < len(lines) - 1:
                                editor_pane.type_keys('{ENTER}')
                            time.sleep(0.1)
                        
                        logger.info("상세 설명 입력 완료")
                    else:
                        logger.warning("SmartEditor 영역을 찾을 수 없습니다")
                except Exception as e:
                    logger.warning("상세 설명 입력 실패: %s", e)
            
            return True
            
        except Exception as e:
            logger.error("메타데이터 입력 중 오류: %s", e)
            return False
    
    def submit_content(self) -> bool:
        """
        업로드(등록) 실행 (BaseUploader 공통 헬퍼 사용)
        
        Returns:
            bool: 성공 여부
        """
        try:
            dlg = self._main_window
            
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
            return self._click_register_button(dlg, self.CONTROL_PATHS)
        except Exception as e:
            logger.error("업로드 등록 중 오류: %s", e)
            return False
    
    # BaseUploader의 _wait_for_upload_complete()로 대체됨
    def wait_for_complete(self, timeout: int = 10) -> UploadResult:
        """
        업로드 완료 대기
        
        Args:
            timeout: 대기 시간 (초)
        
        Returns:
            UploadResult: 업로드 결과
        """
        try:
            dlg = self._main_window
            content_list = dlg.child_window(
                auto_id=self.CONTROL_PATHS['content_list_view'],
                control_type="Tree"
            )
            
            start_time = time.time()
            check_interval = 3  # 3초마다 확인
            
            uploaded_files = []
            failed_files = []
            
            while time.time() - start_time < timeout:
                try:
                    if content_list.exists(timeout=2):
                        # ListView 항목 읽기
                        items = content_list.item_texts()
                        
                        if not items:
                            time.sleep(check_interval)
                            continue
                        
                        # 각 항목의 상태 확인
                        all_completed = True
                        has_failed = False
                        
                        for item_text in items:
                            # 상태 텍스트 파싱
                            if "완료" in item_text or "완료" in item_text:
                                uploaded_files.append(item_text)
                            elif "실패" in item_text or "오류" in item_text or "에러" in item_text:
                                failed_files.append(item_text)
                                has_failed = True
                                all_completed = False
                            elif "진행" in item_text or "업로드" in item_text:
                                all_completed = False
                        
                        if all_completed:
                            if has_failed:
                                return UploadResult(
                                    status=UploadStatus.FAILED,
                                    message="일부 파일 업로드 실패",
                                    uploaded_files=uploaded_files,
                                    failed_files=failed_files
                                )
                            else:
                                return UploadResult(
                                    status=UploadStatus.COMPLETED,
                                    message="업로드 완료",
                                    uploaded_files=uploaded_files
                                )
                    
                    time.sleep(check_interval)
                    
                except Exception as e:
                    logger.warning("업로드 상태 확인 중 오류: %s", e)
                    time.sleep(check_interval)
            
            # 타임아웃
            return UploadResult(
                status=UploadStatus.FAILED,
                message=f"업로드 타임아웃 ({timeout}초)",
                uploaded_files=uploaded_files,
                failed_files=failed_files
            )
            
        except Exception as e:
            logger.error("업로드 완료 대기 중 오류: %s", e)
            return UploadResult(
                status=UploadStatus.FAILED,
                message=f"상태 확인 중 오류: {str(e)}"
            )
    
    # BaseUploader 인터페이스 구현
    def login_with_keyboard(self) -> bool:
        """AutoID를 사용하여 로그인 (입력칸 직접 찾기)"""
        if not HAS_PYPERCLIP:
            logger.error("❌ pyperclip이 설치되지 않았습니다.")
            return False
        
        start_time = time.time()
        try:
            if not self._main_window:
                logger.error("❌ 메인 윈도우가 없습니다")
                return False
            
            # 이미 로그인되어 있는지 확인
            try:
                work_window = self._main_window.child_window(
                    auto_id="MainWindow.centralwidget.mainViewPager.workWindow",
                    control_type="Group"
                )
                if work_window.exists(timeout=0.1):
                    elapsed = time.time() - start_time
                    logger.debug("이미 로그인되어 있습니다")
                    return True
            except:
                pass
            
            # 계정 정보 로드
            account = self.config.get('account', {})
            if not account:
                logger.error("계정 정보가 없습니다")
                return False
            
            user_id = account.get('id') or account.get('username') or account.get('email', '')
            password = account.get('password', '')
            
            if not user_id or not password:
                logger.error("계정 정보 불완전")
                return False
            
            logger.debug("AutoID로 로그인 시도")
            
            # 메인 창에 포커스
            self._main_window.set_focus()
            time.sleep(0.05)  # 0.2 -> 0.05로 단축
            
            # ID 입력칸 찾기 (AutoID 사용)
            try:
                id_edit_spec = self._main_window.child_window(
                    auto_id=self.CONTROL_PATHS['login_id_edit'],
                    control_type="Edit"
                )
                if id_edit_spec.exists(timeout=0.2):  # 1.0 -> 0.2로 단축
                    id_edit = id_edit_spec.wrapper_object()
                    id_edit.click_input()
                    time.sleep(0.01)  # 0.1 -> 0.01로 단축
                    id_edit.type_keys('^a', pause=0.001)  # 전체 선택 (pause 단축)
                    time.sleep(0.01)  # 0.05 -> 0.01로 단축
                    id_edit.type_keys(user_id, pause=0.001)  # pause 단축
                    logger.info("✅ ID 입력 완료")
                else:
                    logger.warning("ID 입력칸을 찾을 수 없습니다 (AutoID)")
                    return False
            except Exception as e:
                logger.error("ID 입력칸 찾기 실패: %s", e)
                return False
            
            # 비밀번호 입력칸 찾기 (AutoID 사용)
            try:
                pw_edit_spec = self._main_window.child_window(
                    auto_id=self.CONTROL_PATHS['login_pw_edit'],
                    control_type="Edit"
                )
                if pw_edit_spec.exists(timeout=0.2):  # 1.0 -> 0.2로 단축
                    pw_edit = pw_edit_spec.wrapper_object()
                    pw_edit.click_input()
                    time.sleep(0.01)  # 0.1 -> 0.01로 단축
                    pw_edit.type_keys('^a', pause=0.001)  # 전체 선택 (pause 단축)
                    time.sleep(0.01)  # 0.05 -> 0.01로 단축
                    pw_edit.type_keys(password, pause=0.001)  # pause 단축
                    logger.info("✅ 비밀번호 입력 완료")
                else:
                    logger.warning("비밀번호 입력칸을 찾을 수 없습니다 (AutoID)")
                    return False
            except Exception as e:
                logger.error("비밀번호 입력칸 찾기 실패: %s", e)
                return False
            
            # 로그인 버튼 찾기 (AutoID 사용)
            try:
                login_btn_spec = self._main_window.child_window(
                    auto_id=self.CONTROL_PATHS['login_button'],
                    control_type="Button"
                )
                if login_btn_spec.exists(timeout=0.2):  # 1.0 -> 0.2로 단축
                    login_btn = login_btn_spec.wrapper_object()
                    login_btn.click_input()
                    logger.info("✅ 로그인 버튼 클릭 완료")
                else:
                    # 버튼을 찾지 못하면 ENTER 키로 시도
                    logger.warning("로그인 버튼을 찾을 수 없습니다, ENTER 키로 시도")
                    keyboard.send_keys("{ENTER}", pause=0.01)
            except Exception as e:
                logger.warning("로그인 버튼 찾기 실패, ENTER 키로 시도: %s", e)
                keyboard.send_keys("{ENTER}", pause=0.01)
            
            time.sleep(0.05)  # 0.3 -> 0.05로 단축
            
            # 로그인 성공 확인 (최대 2초)
            for attempt in range(20):
                try:
                    work_window = self._main_window.child_window(
                        auto_id="MainWindow.centralwidget.mainViewPager.workWindow",
                        control_type="Group"
                    )
                    if work_window.exists(timeout=0.1):
                        elapsed = time.time() - start_time
                        logger.debug("로그인 성공")
                        return True
                except:
                    pass
                time.sleep(0.1)
            
            elapsed = time.time() - start_time
            logger.warning("로그인 확인 실패")
            return False
            
        except Exception as e:
            elapsed = time.time() - start_time
            logger.error("로그인 중 오류: %s", e)
            return False
    
    def _handle_login_if_needed(self) -> bool:
        """로그인 창이 나타나면 로그인 처리"""
        try:
            if not self.app:
                logger.error("❌ 앱 연결이 없습니다")
                return False
            
            # 로그인 창 확인 (여러 패턴 시도)
            login_frame = None
            
            # 먼저 workWindow가 있는지 확인 (이미 로그인된 경우)
            try:
                work_window = self._main_window.child_window(
                    auto_id="MainWindow.centralwidget.mainViewPager.workWindow",
                    control_type="Group"
                )
                if work_window.exists(timeout=0.1):  # 0.5 -> 0.1로 단축
                    logger.info("✅ 이미 로그인되어 있습니다 (workWindow 존재)")
                    return True
            except:
                pass
            
            # 로그인 창 찾기 (간단하게)
            login_frame = None
            try:
                login_frame = self._main_window.child_window(
                    auto_id=self.CONTROL_PATHS['login_frame'],
                    control_type="Custom"
                )
                if not login_frame.exists(timeout=0.2):
                    # 로그인 창이 없으면 이미 로그인된 것으로 판단
                    logger.info("로그인 창 없음 (이미 로그인된 것으로 판단)")
                    return True
            except:
                # 로그인 창 찾기 실패해도 바로 로그인 시도
                pass
            
            # 이미 로그인되어 있는지 빠르게 확인
            try:
                work_window = self._main_window.child_window(
                    auto_id="MainWindow.centralwidget.mainViewPager.workWindow",
                    control_type="Group"
                )
                if work_window.exists(timeout=0.05):
                    logger.info("✅ 이미 로그인되어 있습니다 (workWindow 존재)")
                return True
            except:
                pass
            
            logger.info("🔑 로그인 처리 시작 (바로 시도)")
            
            # 계정 정보 로드
            account = self.config.get('account', {})
            if not account:
                logger.error("계정 정보가 없습니다 (config에 'account' 키가 없음)")
                return False
            
            id_text = account.get('id') or account.get('username') or account.get('email', '')
            pw_text = account.get('password', '')
            
            if not id_text or not pw_text:
                has_id = "있음" if id_text else "없음"
                has_pw = "있음" if pw_text else "없음"
                logger.error("계정 정보 불완전 (ID: %s, PW: %s)", has_id, has_pw)
                return False
            
            logger.debug("로그인 시도")
            
            # 로그인 창 활성화 및 포커스
            try:
                login_frame.set_focus()
                time.sleep(0.01)  # 창 활성화 대기 (0.1 -> 0.01로 단축)
            except:
                pass
            
            # 간단한 로그인: 아이디 복붙 → 탭 → 비밀번호 복붙 → 엔터
            if not HAS_PYPERCLIP:
                logger.error("❌ pyperclip이 설치되지 않았습니다. 'pip install pyperclip'을 실행하세요.")
                return False
            
            try:
                # 아이디 복붙
                pyperclip.copy(id_text)
                time.sleep(0.01)  # 0.05 -> 0.01로 단축
                login_frame.type_keys('^a', pause=0.001)  # 전체 선택 (pause 단축)
                time.sleep(0.01)  # 0.02 -> 0.01로 단축
                login_frame.type_keys('^v', pause=0.001)  # 붙여넣기 (pause 단축)
                logger.info("✅ 아이디 입력 완료 (복붙)")
                time.sleep(0.01)  # 0.05 -> 0.01로 단축
                
                # 탭 키로 비밀번호 필드로 이동
                login_frame.type_keys('{TAB}', pause=0.001)
                time.sleep(0.01)  # 0.05 -> 0.01로 단축
                
                # 비밀번호 복붙
                pyperclip.copy(pw_text)
                time.sleep(0.01)  # 0.05 -> 0.01로 단축
                login_frame.type_keys('^a', pause=0.001)  # 전체 선택 (pause 단축)
                time.sleep(0.01)  # 0.02 -> 0.01로 단축
                login_frame.type_keys('^v', pause=0.001)  # 붙여넣기 (pause 단축)
                logger.info("✅ 비밀번호 입력 완료 (복붙)")
                time.sleep(0.01)  # 0.05 -> 0.01로 단축
                
                # 엔터 키로 로그인
                login_frame.type_keys('{ENTER}', pause=0.001)
                logger.info("✅ 엔터 키로 로그인 시도")
                
            except Exception as e:
                logger.error("키보드 입력 실패: %s", e)
                import traceback
                logger.error(traceback.format_exc()[:300])
                return False
            
            # 로그인 성공 확인 (로그인 창이 사라지고 workWindow가 나타남) - 빠른 확인
            for attempt in range(10):  # 최대 0.5초 대기 (0.05초 * 10)
                try:
                    if not login_frame.exists(timeout=0.01):  # 0.05 -> 0.01로 단축
                        logger.info("✅ 로그인 성공 (로그인 창 사라짐)")
                        return True
                    # workWindow 확인
                    try:
                        work_window = self._main_window.child_window(
                            auto_id="MainWindow.centralwidget.mainViewPager.workWindow",
                            control_type="Group"
                        )
                        if work_window.exists(timeout=0.01):  # 0.05 -> 0.01로 단축
                            logger.info("✅ 로그인 성공 (workWindow 존재)")
                            return True
                    except:
                        pass
                except:
                    logger.info("✅ 로그인 성공 (예외 발생 - 창 사라짐으로 간주)")
                    return True
                time.sleep(0.05)  # 0.1 -> 0.05로 단축
            
            # 로그인 창이 여전히 존재
            logger.warning("⚠️ 로그인 창이 여전히 표시됨 (로그인 실패 가능성)")
            try:
                error_text = login_frame.window_text()
                logger.error("로그인 창 상태: %s", error_text[:100])
            except:
                pass
            return False
                
        except Exception as e:
            logger.error("로그인 처리 중 오류: %s", e)
            import traceback
            logger.error(traceback.format_exc())
            return False
    
    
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
                logger.info("✅ 로그인 후 초기화 완료 (ESC, ENTER)")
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
            logger.debug("[미투디스크] 카테고리 설정 시도: %s, %s", category, subcategory)
            if not self.set_category_in_settings(category, subcategory):
                logger.error("❌ 카테고리 설정 실패")
                return False
            logger.info("✅ [미투디스크] 카테고리 설정 완료")
        else:
            logger.warning("⚠️ [미투디스크] 카테고리가 설정되지 않았습니다. '웹하드 목록' 탭에서 카테고리를 설정해주세요.")
        
        # 5. 컨텐츠 등록 탭으로 이동
        if not self.goto_content_upload():
            logger.error("❌ 컨텐츠 등록 탭 진입 실패")
            return False
        
        return True
    
    def click_extract_snapshot(self) -> bool:
        """
        추출하기 버튼 클릭 (BaseUploader 공통 헬퍼 사용)
        
        Returns:
            bool: 성공 여부
        """
        try:
            dlg = self._main_window
            dlg.set_focus()
            time.sleep(0.2)
            
            # 방법 1: auto_id로 찾기 (미투디스크 전용)
            try:
                extract_btn = dlg.child_window(
                    auto_id=self.CONTROL_PATHS.get('extract_snapshot_button', ''),
                    control_type="Button"
                )
                if extract_btn.exists(timeout=0.2):
                    extract_btn.click_input()
                    time.sleep(0.5)
                    logger.info("✅ 추출하기 버튼 클릭 완료 (auto_id)")
                    return True
            except:
                pass
            
            # 방법 2: 공통 헬퍼 사용
            return self._click_extract_button(dlg, self.CONTROL_PATHS)
        except Exception as e:
            logger.error("추출하기 버튼 클릭 중 오류: %s", e)
            return False
    
    def click_save_changes(self) -> bool:
        """
        변경사항 저장 버튼 클릭 (BaseUploader 공통 헬퍼 사용)
        
        Returns:
            bool: 성공 여부
        """
        try:
            dlg = self._main_window
            dlg.set_focus()
            time.sleep(0.2)
            return self._click_save_button(dlg)
        except Exception as e:
            logger.error("변경사항 저장 버튼 클릭 중 오류: %s", e)
            return False
    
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
                logger.error("[EVT] [미투디스크] 업로드 실패: 파일 없음")
                return False
            
            # 업로드 시작 로그
            file_or_group = files[0] if len(files) == 1 else f"{len(files)}개 파일"
            logger.info("[EVT] [미투디스크] 업로드 시작: %s", file_or_group)
            
            dlg = self._get_main_window()
            if not dlg:
                logger.error("❌ 메인 윈도우를 찾을 수 없습니다")
                return False
            
            # 금지단어 팝업 확인 제거됨
            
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
                logger.info("✅ 포커스 설정 및 초기화 완료 (ESC, ENTER)")
            except Exception as e:
                logger.debug("초기화 중 오류 (무시 가능): %s", e)
            
            # 각 파일마다 반복 처리
            for idx, file_path in enumerate(files):
                logger.debug("파일 %d/%d 처리 시작", idx + 1, len(files))
                
                # 두 번째 파일부터는 카테고리 설정 탭으로 이동하여 카테고리 재설정
                if idx > 0:
                    category = self.config.get('category', '')
                    subcategory = self.config.get('subcategory', '')
                    if category:
                        logger.debug("[미투디스크] 두 번째 파일부터 카테고리 재설정: %s > %s", category, subcategory)
                        if not self.goto_content_settings():
                            logger.warning("⚠️ 카테고리 설정 탭 진입 실패 (계속 진행)")
                        elif not self.set_category_in_settings(category, subcategory):
                            logger.warning("⚠️ 카테고리 재설정 실패 (계속 진행)")
                        else:
                            logger.info("✅ 카테고리 재설정 완료")
                        
                        # 카테고리 설정 후 다시 컨텐츠 등록 탭으로 이동
                        if not self.goto_content_upload():
                            logger.warning("⚠️ 컨텐츠 등록 탭 진입 실패 (계속 진행)")
                
                # 1. 파일 첨부 버튼 클릭 → 대화상자에 경로 입력 → Enter
                use_folder = Path(file_path).is_dir()
                try:
                    if not self.add_files_via_dialog([file_path], use_folder=use_folder):
                        logger.error("파일 %d 첨부 실패", idx + 1)
                        self._failed_files.append(str(file_path))
                        continue  # 다음 파일로 계속 진행
                except Exception as e:
                    logger.error("파일 %d 첨부 중 예외 발생: %s", idx + 1, e)
                    self._failed_files.append(str(file_path))
                    continue  # 다음 파일로 계속 진행
                
                time.sleep(1.5)  # 파일 첨부 완료 대기
                
                # 2. 제목 입력 (첨부 대상의 마지막 폴더명 사용)
                file_obj = Path(file_path)
                
                # 파일이면 "부모 폴더명", 폴더면 "자기 폴더명"
                if file_obj.is_dir():
                    title = file_obj.name
                else:
                    title = file_obj.parent.name
                
                title = (title or "").strip()
                if not title:
                    title = file_obj.stem
                
                if logger.isEnabledFor(logging.DEBUG):
                    logger.debug("제목 설정 (파일 %d): %s", idx + 1, title)
                
                # (중요) 왼쪽 컨텐츠 목록에서 항목 선택이 안 되어 있으면 제목 입력이 씹히는 경우가 있어서
                # 첫 번째 TreeItem을 클릭해서 선택 상태를 보장
                try:
                    content_view = dlg.child_window(
                        auto_id=self.CONTROL_PATHS['content_list_view'],
                        control_type="Tree"
                    )
                    if content_view.exists(timeout=1):
                        content_view = content_view.wrapper_object()
                        items = content_view.descendants(control_type="TreeItem")
                        if items:
                            items[0].click_input()
                            time.sleep(0.1)
                except Exception as e:
                    logger.debug("컨텐츠 리스트 선택 보장 실패(무시 가능): %s", e)
                
                # (중요) QtLineEdit는 set_focus/type_keys만으로 입력이 안 먹는 경우가 있어 click_input + ValuePattern 우선
                try:
                    dlg.set_focus()
                    time.sleep(0.1)
                    
                    title_edit = dlg.child_window(
                        auto_id=self.CONTROL_PATHS['title_edit'],
                        control_type="Edit"
                    )
                    title_edit.wait("exists enabled visible", timeout=5)
                    title_edit = title_edit.wrapper_object()
                    
                    # caret 생성용 클릭 (이게 핵심)
                    title_edit.click_input()
                    time.sleep(0.05)
                    
                    set_ok = False
                    
                    # 1) UIA ValuePattern (가장 안정적)
                    try:
                        # QtLineEdit는 ValuePattern 지원하는 경우가 많음
                        title_edit.iface_value.SetValue(title)
                        time.sleep(0.05)
                        set_ok = True
                        logger.debug("제목 입력 완료 (ValuePattern, 파일 %d)", idx + 1)
                    except Exception as e:
                        logger.debug("ValuePattern SetValue 실패: %s", str(e)[:50])
                    
                    # 2) 폴백: 클립보드 붙여넣기
                    if not set_ok:
                        if HAS_PYPERCLIP:
                            try:
                                import pyperclip
                                pyperclip.copy(title)
                                time.sleep(0.05)
                                # 전역 키보드로 보내는 게 Qt에서 더 잘 먹는 경우가 있음
                                keyboard.send_keys("^a")
                                time.sleep(0.02)
                                keyboard.send_keys("^v")
                                time.sleep(0.05)
                                set_ok = True
                                logger.debug("제목 입력 완료 (Clipboard, 파일 %d)", idx + 1)
                            except Exception as e:
                                logger.debug("Clipboard 붙여넣기 실패: %s", str(e)[:50])
                    
                    # 3) 최후 폴백: set_edit_text
                    if not set_ok:
                        try:
                            title_edit.set_edit_text(title)
                            time.sleep(0.05)
                            set_ok = True
                            logger.debug("제목 입력 완료 (set_edit_text, 파일 %d)", idx + 1)
                        except Exception as e:
                            logger.debug("set_edit_text 실패: %s", str(e)[:50])
                    
                    # 입력 검증 로그 (가능하면)
                    try:
                        current_val = None
                        try:
                            current_val = title_edit.iface_value.CurrentValue
                        except:
                            pass
                        if not current_val:
                            try:
                                current_val = title_edit.window_text()
                            except:
                                pass
                        logger.debug("제목 현재값(파일 %d): %s", idx + 1, current_val)
                    except:
                        pass
                    
                    if not set_ok:
                        logger.warning("제목 입력 최종 실패 (파일 %d)", idx + 1)
                    
                except Exception as e:
                    logger.warning("제목 입력 실패 (파일 %d): %s", idx + 1, e)
                
                time.sleep(0.5)
                
                # 3. 스냅샷 업로드 (이미지 서치 워크플로우 사용)
                snapshot_path = self.config.get('snapshot_path')
                # 스냅샷 경로가 없으면 동영상 파일명과 같은 jpg 찾기
                if not snapshot_path:
                    snapshot_path = str(Path(file_path).with_suffix('.jpg'))
                
                # pic1 -> pic2 -> 파일선택 -> pic3 실행
                if snapshot_path and os.path.exists(snapshot_path):
                    if not self._upload_snapshot_workflow(snapshot_path):
                        logger.warning("파일 %d 스냅샷 업로드 실패", idx + 1)
                    time.sleep(0.5)
                
                # 4. 추가 이미지 업로드 (images 리스트)
                images = self.config.get('images', [])
                if images:
                    logger.debug("파일 %d 추가 이미지 %d개 업로드 시작", idx + 1, len(images))
                    for img_idx, img_path in enumerate(images):
                        if os.path.exists(img_path):
                            if not self._upload_snapshot_workflow(img_path):
                                logger.warning("파일 %d 추가 이미지 %d 업로드 실패", idx + 1, img_idx + 1)
                            time.sleep(0.5)
                        else:
                            logger.warning("파일 %d 추가 이미지 %d 파일 없음", idx + 1, img_idx + 1)
                
                time.sleep(0.5)
                
                # 4. 변경사항 저장 (pic4.png 클릭)
                logger.debug("파일 %d 변경사항 저장 시도", idx + 1)
                if not self._click_by_image("pic4.png", confidence=0.85):
                    logger.error("파일 %d '변경 사항 저장' 버튼을 찾을 수 없습니다", idx + 1)
                    self._failed_files.append(str(file_path))
                    continue  # 실패 시 다음 파일로
                
                time.sleep(1.0)  # 저장 처리 대기
                
                # 성공 처리
                self._uploaded_files.append(str(file_path))
                logger.debug("파일 %d 처리 완료", idx + 1)
                
                # 파일 간 간격 적용 (마지막 파일이 아니면)
                if idx < len(files) - 1:
                    from app.core.site_config import load_config
                    config = load_config()
                    settings_b = config.get('settings_b', {})
                    gap_per_file = settings_b.get('gap_per_file', 10)  # 기본값 10초
                    logger.debug("파일 간 간격 %.1f초 대기 중", gap_per_file)
                    time.sleep(gap_per_file)
            
            # 모든 파일 처리 후 최종 제출
            logger.info("\n" + "="*60)
            logger.info("🚀 최종 업로드 제출 시작")
            # 제출 준비 (로그 제거)
            time.sleep(1.0)
            
            if not self.submit_content():
                logger.error("[EVT] [미투디스크] 제출 실패: 제출 버튼 클릭 실패")
                return False
            
            logger.info("[EVT] [미투디스크] 제출 완료: %s", file_or_group)
            
            # 실제 업로드 완료 기록 (submit_content 성공 시)
            try:
                from app.core.upload_history import add_upload_record
                title = self.config.get('title', '')
                if not title:
                    from app.tabs.upload_test_tab import generate_title_from_filename
                    if files:
                        title = generate_title_from_filename(files[0], min_length=10)
                add_upload_record(
                    site_key="미투디스크",
                    title=title,
                    files=files
                )
                logger.debug("업로드 완료 기록 저장됨")
            except Exception as e:
                logger.debug("업로드 기록 저장 실패: %s", str(e)[:50])
            
            logger.info("[EVT] [미투디스크] 업로드 완료: %s", file_or_group)
            
            # 제출 후 금지단어 팝업 확인 제거됨
            
            # 변환된 임시 PNG 파일들 정리 (대량 이미지 처리 시 디스크 공간 절약)
            try:
                self._cleanup_converted_images()
            except Exception as e:
                logger.warning("변환된 파일 정리 중 오류: %s", e)
            
            # 제출 완료 후 약간의 딜레이를 주고 앱 종료
            try:
                time.sleep(2)  # 2초 대기
                logger.debug("앱 종료 중...")
                if self.app:
                    self.app.kill()
                    logger.debug("앱 종료 완료")
            except Exception as e:
                logger.debug("앱 종료 실패: %s", str(e)[:50])
            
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
        """
        try:
            dlg = self._main_window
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
