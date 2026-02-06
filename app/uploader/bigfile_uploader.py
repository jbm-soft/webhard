"""
빅파일 업로더 어댑터
pywinauto를 사용하여 "빅파일 파일 올리기 3.3" 프로그램을 제어
"""
import time
import logging
import os
import sys
import shutil
from typing import List, Optional, Dict, Any
from pathlib import Path

# ============================================================================
# find_python_executable 함수 제거됨
# 외부 스크립트는 이제 모듈로 직접 import하여 호출
# shutil.which("python") 호출은 MS 스토어 팝업을 유발할 수 있으므로 사용하지 않음
# ============================================================================

try:
    from pywinauto import Application, Desktop
    from pywinauto.findwindows import ElementNotFoundError
    HAS_PYWINAUTO = True
except ImportError:
    HAS_PYWINAUTO = False

try:
    import win32gui
    import win32con
    import win32api
    HAS_WIN32 = True
except ImportError:
    HAS_WIN32 = False

try:
    import pyperclip
    HAS_PYPERCLIP = True
except ImportError:
    HAS_PYPERCLIP = False

from app.uploader.base_uploader import BaseUploader, UploadResult, UploadStatus

logger = logging.getLogger(__name__)


class BigfileUploader(BaseUploader):
    """빅파일 업로더 클래스"""
    
    # 컨트롤 ID 매핑 (print_control_identifiers() 결과 기반)
    CONTROL_IDS = {
        # 로그인 창
        'login_window': '로그인',
        'radio_bigfile': '2431378',  # 빅파일 라디오버튼
        'edit_id': '2822510',  # 아이디 입력 (실제 AutomationId)
        'edit_pw': '144509916',  # 비밀번호 입력 (실제 AutomationId)
        'edit_id_alt': '596230',  # 아이디 입력 (대체 ID)
        'edit_pw_alt': '596232',  # 비밀번호 입력 (대체 ID)
        'chk_save_id': '530776',  # 아이디 저장
        'chk_save_pw': '596228',  # 비밀번호 저장
        
        # 업로드 창 (UI 구조 분석 결과)
        'main_window': '빅파일 파일 올리기 3.3',
        
        # 카테고리 (상단)
        'combo_main_category': '72618014',  # 1차 카테고리 (L488, T46, R598, B71)
        'combo_sub_category': '1644202',  # 2차 카테고리 (L605, T46, R726, B71)
        'chk_adult': '6357444',  # 성인자료 (L878, T48, R978, B69)
        'radio_normal': '1839930',  # 일반 라디오버튼 (L155, T49, R224, B70)
        
        # 제목/태그 입력 필드
        'edit_title': '792204',  # 제목 입력 (L146, T391, R712, B416)
        'edit_tag': '8589440',  # 태그 입력 (L146, T341, R767, B366)
        
        # 폴더/파일 옵션
        'chk_folder_title': '41750358',  # 폴더명으로 제목가져오기 (L584, T101, R817, B122)
        'chk_exclude_images': '2495546',  # 폴더 선택시 이미지 파일 제외 (L344, T100, R577, B121)
        
        # 기타 옵션
        'chk_encoding_agree': '13568624',  # 인코딩 컨텐츠 자동변환 동의 (L744, T544, R1025, B565)
        'chk_close_after': '4069158',  # 업로드 완료 후 창닫기 (L81, T1354, R162, B1375)
        
        # 파일 목록
        'list_files': '2364420',  # 파일 목록 ListBox (L146, T130, R1046, B271)
        
        # 에디터 (TinyMCE)
        'editor_pane': 'https://www.bigfile.co.kr/webeditor/tiny.html?h=349',  # 에디터 Pane
        'editor_iframe': 'blank_page',  # 에디터 iframe 내부
    }
    
    def __init__(self, config: Dict[str, Any], program_path: Optional[str] = None):
        """
        Args:
            config: 업로드 설정
            program_path: 빅파일 업로더 프로그램 경로 (None이면 자동 탐색)
        """
        super().__init__(config)
        self.program_path = program_path
        self.app: Optional[Application] = None
        self.dlg = None
        self._main_window = None
    
    def _connect_or_launch(self) -> bool:
        """빅파일 업로더 프로그램 실행 및 연결 (관리자 권한 지원)"""
        import subprocess
        import ctypes
        import json
        from pathlib import Path
        
        # 1. 프로그램 경로 확인 및 실행
        if not self.program_path:
            from core.program_finder import find_bigfile_program
            self.program_path = find_bigfile_program()
        
        if not self.program_path:
            logger.error("❌ 빅파일 프로그램 경로를 찾을 수 없습니다.")
            return False
        
        if not Path(self.program_path).exists():
            logger.error(f"❌ 빅파일 프로그램 파일이 존재하지 않습니다: {self.program_path}")
            return False
        
        logger.info(f"✅ 빅파일 프로그램 경로 확인: {self.program_path}")
        
        # 2. 프로그램 실행 (간단하게 subprocess로 실행)
        try:
            logger.info(f"🚀 빅파일 프로그램 실행: {self.program_path}")
            subprocess.Popen([self.program_path], shell=False)
            logger.info("✅ 빅파일 프로그램 실행 완료")
            time.sleep(5.0)  # 프로그램 시작 대기
        except Exception as e:
            logger.error(f"❌ 빅파일 프로그램 실행 실패: {e}")
            return False
        
        # 3. 연결 시도 (실행 명령을 내렸으므로 이제 찾습니다)
        logger.info("🔍 프로그램 창 연결 시도...")
        
        start_time = time.time()
        max_wait = 20  # 최대 20초간 창이 뜨길 기다림
        
        while time.time() - start_time < max_wait:
            try:
                # 방법 1: 프로세스 이름으로 먼저 찾기 (가장 확실)
                try:
                    import psutil
                    for proc in psutil.process_iter(['pid', 'name', 'exe']):
                        try:
                            proc_name = proc.info.get('name', '').lower()
                            if proc_name and ('bigfile' in proc_name or ('big' in proc_name and 'file' in proc_name)):
                                try:
                                    self.app = Application(backend="uia").connect(process=proc.info['pid'], timeout=0.5)
                                    # 모든 창 확인
                                    windows = self.app.windows()
                                    if windows:
                                        self._main_window = windows[0]
                                        if self._main_window.exists(timeout=0.2):
                                            logger.info(f"✅ 프로세스로 창 연결 성공 (PID: {proc.info['pid']}, 이름: {proc.info['name']})")
                                            return True
                                except:
                                    try:
                                        # win32 백엔드로도 시도
                                        self.app = Application(backend="win32").connect(process=proc.info['pid'], timeout=0.5)
                                        windows = self.app.windows()
                                        if windows:
                                            self._main_window = windows[0]
                                            if self._main_window.exists(timeout=0.2):
                                                logger.info(f"✅ 프로세스로 창 연결 성공 (win32, PID: {proc.info['pid']})")
                                                return True
                                    except:
                                        pass
                        except:
                            pass
                except ImportError:
                    logger.warning("psutil 모듈을 찾을 수 없습니다.")
                except Exception as e:
                    logger.debug(f"프로세스 이름으로 창 찾기 실패: {e}")
                
                # 방법 2: 로그인 창 먼저 찾기 (여러 제목으로 시도)
                login_titles = ["로그인", "bigfile", "BigFile", "빅파일"]
                for title in login_titles:
                    try:
                        self.app = Application(backend="uia").connect(title=title, timeout=0.3)
                        logger.info(f"✅ 로그인 창 연결 성공 (제목: {title})")
                        return True
                    except:
                        try:
                            # title_re로도 시도
                            self.app = Application(backend="uia").connect(title_re=f".*{title}.*", timeout=0.3)
                            logger.info(f"✅ 로그인 창 연결 성공 (정규식: {title})")
                            return True
                        except:
                            pass
                    
                    # win32 백엔드로도 시도
                    try:
                        self.app = Application(backend="win32").connect(title=title, timeout=0.3)
                        logger.info(f"✅ 로그인 창 연결 성공 (win32, 제목: {title})")
                        return True
                    except:
                        pass

                # 방법 3: 메인 창 찾기 (여러 패턴으로 시도)
                main_patterns = [
                    ".*빅파일.*올리기.*",
                    ".*BigFile.*",
                    ".*bigfile.*",
                    ".*빅파일.*"
                ]
                for pattern in main_patterns:
                    try:
                        self.app = Application(backend="uia").connect(title_re=pattern, timeout=0.3)
                        self._main_window = self.app.window(title_re=pattern)
                        if self._main_window.exists(timeout=0.3):
                            logger.info(f"✅ 메인 창 연결 성공 (패턴: {pattern})")
                            return True
                    except:
                        try:
                            # win32 백엔드로도 시도
                            self.app = Application(backend="win32").connect(title_re=pattern, timeout=0.3)
                            windows = self.app.windows()
                            if windows:
                                self._main_window = windows[0]
                                if self._main_window.exists(timeout=0.3):
                                    logger.info(f"✅ 메인 창 연결 성공 (win32, 패턴: {pattern})")
                                    return True
                        except:
                            pass
                    
            except Exception as e:
                logger.debug(f"연결 시도 중 오류: {e}")
                pass
                
            # 조금 대기 후 재시도
            time.sleep(0.5)  # 0.3초 -> 0.5초로 증가
            
        logger.error(f"❌ 프로그램 실행 후 {max_wait}초가 지나도 창을 찾을 수 없습니다.")
        logger.error("프로그램이 정상적으로 실행되었는지 확인하세요.")
        return False
    
    def _handle_login_if_needed(self) -> bool:
        """로그인 창이 나타나면 로그인 처리"""
        try:
            logger.info("🔍 로그인 창 찾기 시작...")
            # 로그인 창 확인 (Pane 타입으로 Desktop에서 찾기)
            login_window = None
            
            # 방법 1: Desktop에서 여러 제목으로 찾기
            try:
                from pywinauto import Desktop
                desktop = Desktop(backend="uia")
                
                # 모든 창 목록 확인 (디버깅)
                try:
                    all_windows = desktop.windows()
                    logger.info(f"발견된 모든 창 수: {len(all_windows)}")
                    bigfile_windows = []
                    for i, win in enumerate(all_windows):
                        try:
                            title = win.window_text()
                            if title and any(keyword in title.lower() for keyword in ["bigfile", "로그인", "login", "빅파일"]):
                                logger.info(f"  창 {i}: {title} (control_type: {win.element_info.control_type})")
                                bigfile_windows.append((i, win, title))
                        except:
                            pass
                    
                    if bigfile_windows:
                        logger.info(f"빅파일 관련 창 {len(bigfile_windows)}개 발견")
                except Exception as e_debug:
                    logger.debug(f"창 목록 확인 실패: {e_debug}")
                
                # 여러 제목으로 시도 (bigfile 우선, 빠르게)
                possible_titles = ["bigfile", "BigFile", "로그인", "빅파일"]
                
                # 빠르게 시도 (최대 3회, 짧은 대기)
                for retry in range(3):
                    if retry > 0:
                        time.sleep(0.2)  # 0.2초로 단축
                    
                    for title in possible_titles:
                        try:
                            # Pane 타입으로 찾기
                            win = desktop.window(title=title, control_type="Pane")
                            if win.exists(timeout=1):  # 1초로 단축
                                login_window = win
                                logger.info(f"✅ 로그인 창 발견 (Desktop Pane, 제목: {title})")
                                break
                        except Exception as e1:
                            try:
                                # 일반 Window로 찾기
                                win = desktop.window(title=title)
                                if win.exists(timeout=1):  # 1초로 단축
                                    login_window = win
                                    logger.info(f"✅ 로그인 창 발견 (Desktop Window, 제목: {title})")
                                    break
                            except Exception as e2:
                                continue
                    
                    if login_window:
                        break
                
                if not login_window:
                    logger.info("⚠️ 로그인 창을 찾지 못했습니다. 이미 로그인된 것으로 판단하거나 창이 아직 나타나지 않았을 수 있습니다.")
                    return True
            except Exception as e:
                logger.debug(f"Desktop에서 로그인 창 찾기 실패: {e}")
                # 방법 2: app에서 찾기
                if self.app:
                    try:
                        login_window = self.app.window(title="로그인")
                        if not login_window.exists(timeout=1):
                            # bigfile 제목으로도 시도
                            try:
                                login_window = self.app.window(title="bigfile")
                            except Exception:
                                pass
                            if not login_window or not login_window.exists():
                                logger.info("로그인 창 없음 (이미 로그인된 것으로 판단)")
                                return True
                        logger.info("✅ 로그인 창 발견 (App Window)")
                    except Exception as e2:
                        logger.info(f"로그인 창 없음 (이미 로그인된 것으로 판단): {e2}")
                        return True
                else:
                    logger.info("로그인 창 없음 (app이 None - 프로그램이 아직 실행되지 않았을 수 있음)")
                    return True
            
            if not login_window:
                logger.info("로그인 창 없음 (이미 로그인된 것으로 판단)")
                return True
                
            try:
                if not login_window.exists():
                    logger.info("로그인 창 없음 (이미 로그인된 것으로 판단)")
                    return True
            except Exception as e:
                logger.warning(f"로그인 창 존재 확인 실패 (이미 로그인된 것으로 판단): {e}")
                return True
            
            logger.info("🔑 로그인 처리 시작 (간단한 키보드 방식)")
            
            # 계정 정보 확인
            account = self.config.get('account', {})
            if not account:
                logger.error("❌ 계정 정보가 없습니다 (config에 'account' 키가 없음)")
                return False
            
            id_text = account.get('id') or account.get('username') or account.get('email', '')
            pw_text = account.get('password', '')
            
            if not id_text or not pw_text:
                logger.error(f"❌ 계정 정보 불완전 (ID: {'있음' if id_text else '없음'}, PW: {'있음' if pw_text else '없음'})")
                return False
            
            logger.info(f"로그인 시도: ID={id_text[:3]}***, PW=***")
            
            # 네이티브 창 활성화
            try:
                login_window.set_focus()
                logger.info("✅ 로그인 창 활성화")
                time.sleep(0.2)  # 0.2초로 단축
            except Exception as e:
                logger.error(f"❌ 로그인 창 활성화 실패: {e}")
                return False
            
            # 기존 텍스트 삭제 (혹시 모를 기존 값 제거)
            try:
                login_window.type_keys('^a{DELETE}')  # 한 번에
                time.sleep(0.1)
            except Exception as e:
                logger.debug(f"기존 텍스트 삭제 실패 (무시): {e}")
            
            # 아이디 입력
            try:
                login_window.type_keys(id_text, with_spaces=True)
                logger.info(f"✅ 아이디 입력 완료: {id_text[:3]}***")
                time.sleep(0.2)  # 0.2초로 단축
            except Exception as e:
                logger.error(f"❌ 아이디 입력 실패: {e}")
                return False
            
            # Tab 키로 비밀번호 필드로 이동
            try:
                login_window.type_keys('{TAB}')
                logger.info("✅ Tab 키 입력 (비밀번호 필드로 이동)")
                time.sleep(0.2)  # 0.2초로 단축
            except Exception as e:
                logger.error(f"❌ Tab 키 입력 실패: {e}")
                return False
            
            # 비밀번호 입력
            try:
                login_window.type_keys(pw_text, with_spaces=True)
                logger.info("✅ 비밀번호 입력 완료")
                time.sleep(0.2)  # 0.2초로 단축
            except Exception as e:
                logger.error(f"❌ 비밀번호 입력 실패: {e}")
                return False
            
            # Enter 키로 로그인
            try:
                login_window.type_keys('{ENTER}')
                logger.info("✅ Enter 키 입력 (로그인 시도)")
                time.sleep(1)  # 1초로 단축
            except Exception as e:
                logger.error(f"❌ Enter 키 입력 실패: {e}")
                return False
            
            # 로그인 완료 대기 및 메인 창 확인 (더 빠르게)
            logger.info("⏳ 로그인 완료 대기 중... (메인 창 확인)")
            time.sleep(0.3)  # 0.3초로 단축
            
            # 메인 창이 나타날 때까지 대기 (최대 3초, 더 빠르게)
            main_window_found = False
            for attempt in range(6):  # 3초 (0.5초 간격)
                try:
                    # Desktop에서 메인 창 찾기 시도
                    from pywinauto import Desktop
                    desktop = Desktop(backend="uia")
                    main_win = desktop.window(title_re=".*빅파일.*올리기.*")
                    if main_win.exists(timeout=0.3):  # 0.3초로 단축
                        logger.info(f"✅ 메인 창 발견 (Desktop에서, 시도 {attempt + 1}/6)")
                        self._main_window = main_win
                        
                        # app 연결 시도
                        if not self.app:
                            try:
                                self.app = Application(backend="uia").connect(title_re=".*빅파일.*올리기.*")
                                logger.info("✅ 빅파일 업로더 앱 연결 성공")
                            except Exception as e:
                                logger.debug(f"앱 연결 실패 (무시): {e}")
                        
                        main_window_found = True
                        break
                except Exception as e:
                    logger.debug(f"메인 창 찾기 시도 {attempt + 1}/6: {e}")
                
                # 로그인 창이 사라졌는지 확인
                try:
                    if not login_window.exists(timeout=0.2):
                        logger.info("✅ 로그인 창 사라짐 (로그인 성공 가능성)")
                        main_window_found = True
                        break
                except:
                    pass
                
                time.sleep(0.5)  # 0.5초 대기
            
            if main_window_found:
                logger.info("✅ 로그인 완료 (메인 창 확인됨)")
                return True
            else:
                logger.warning("⚠️ 메인 창을 찾지 못했지만 로그인은 시도되었습니다.")
                return True  # 그래도 True 반환 (이미 로그인되었을 수 있음)
        except Exception as e:
            logger.error(f"❌ 로그인 프로세스 오류: {e}")
            return False
    
    def _get_main_window(self):
        """메인 업로드 창 가져오기"""
        if not self._main_window:
            self._main_window = self.app.window(title_re=".*빅파일.*올리기.*")
        return self._main_window
    
    def _find_editor_pane(self):
        """
        에디터 Pane 찾기 (공통 헬퍼 함수)
        dlg.descendants(control_type="Pane")로 모든 Pane을 가져오고,
        width > 400, height > 200 같은 느슨한 조건 + 가장 큰 Pane을 선택
        
        Returns:
            Pane 객체 또는 None
        """
        try:
            dlg = self._get_main_window()
            panes = list(dlg.descendants(control_type="Pane"))
            logger.debug(f"🔍 발견된 Pane 개수: {len(panes)}")
            
            if not panes:
                logger.warning("⚠️ Pane을 찾을 수 없습니다.")
                return None
            
            # 크기가 큰 Pane 후보들 수집
            candidate_panes = []
            for pane in panes:
                try:
                    r = pane.rectangle()
                    width = r.width()
                    height = r.height()
                    # 느슨한 조건: width > 400, height > 200
                    if width > 400 and height > 200:
                        candidate_panes.append((pane, width * height, r.top, width, height))
                        logger.debug(f"  후보 Pane: 크기={width}x{height}, top={r.top}, 면적={width * height}")
                except Exception as e:
                    logger.debug(f"  Pane rectangle() 실패: {e}")
                    continue
            
            if not candidate_panes:
                logger.warning(f"⚠️ 조건에 맞는 Pane을 찾지 못했습니다. (전체 {len(panes)}개 중)")
                # 디버그: 모든 Pane 정보 출력
                for i, pane in enumerate(panes[:10]):  # 최대 10개만
                    try:
                        r = pane.rectangle()
                        logger.debug(f"  Pane {i+1}: 크기={r.width()}x{r.height()}, top={r.top}")
                    except:
                        pass
                return None
            
            # 가장 큰 Pane 선택 (면적 기준), 면적이 같으면 하단에 있는 것 선택 (top이 큰 것)
            candidate_panes.sort(key=lambda x: (-x[1], -x[2]))  # 면적 내림차순, top 내림차순
            selected_pane = candidate_panes[0][0]
            selected_info = candidate_panes[0]
            
            logger.info(f"✅ 에디터 Pane 선택: 크기={selected_info[3]}x{selected_info[4]}, top={selected_info[2]}, 면적={selected_info[1]}")
            return selected_pane
            
        except Exception as e:
            logger.error(f"❌ 에디터 Pane 찾기 실패: {e}")
            import traceback
            logger.debug(traceback.format_exc()[:300])
            return None
    
    def set_category(self, main_code: str, sub_code: str, is_adult: bool = False) -> bool:
        """카테고리 설정 (좌표 정렬 방식: Y좌표로 정렬하여 상위 2개가 대분류/소분류)"""
        if self.is_stopped():
            logger.warning("⚠️ 중지 요청으로 카테고리 설정 중단")
            return False
        
        if not HAS_PYPERCLIP:
            logger.error("❌ pyperclip이 설치되지 않았습니다.")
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
            
            # 창 활성화 후 팝업 닫기 (ESC/ENTER)
            try:
                if HAS_WIN32:
                    win32api.keybd_event(0x1B, 0, 0, 0)  # ESC
                    time.sleep(0.05)
                    win32api.keybd_event(0x1B, 0, win32con.KEYEVENTF_KEYUP, 0)
                    time.sleep(0.1)
                    win32api.keybd_event(0x0D, 0, 0, 0)  # ENTER
                    time.sleep(0.05)
                    win32api.keybd_event(0x0D, 0, win32con.KEYEVENTF_KEYUP, 0)
                    time.sleep(0.1)
                else:
                    dlg.type_keys('{ESC}')
                    time.sleep(0.1)
                    dlg.type_keys('{ENTER}')
                    time.sleep(0.1)
            except:
                pass
            
            logger.info(f"📋 좌표 정렬 방식으로 카테고리 설정: {main_code} > {sub_code}")
            
            # 1. 모든 ComboBox 찾기
            all_combos = list(dlg.descendants(control_type="ComboBox"))
            logger.debug(f"🔍 발견된 ComboBox 개수: {len(all_combos)}")
            
            if len(all_combos) < 2:
                logger.error("❌ ComboBox가 2개 미만입니다.")
                return False
            
            # 2. Y좌표(top) 기준으로 정렬
            combos_with_pos = []
            for combo in all_combos:
                try:
                    r = combo.rectangle()
                    combos_with_pos.append((combo, r.top, r.left))
                except:
                    continue
            
            combos_with_pos.sort(key=lambda x: (x[1], x[2]))  # top, left 순으로 정렬
            
            # 3. 가장 위에 있는 2개가 대분류/소분류
            main_combo = combos_with_pos[0][0]  # 첫 번째 (대분류)
            sub_combo = combos_with_pos[1][0]   # 두 번째 (소분류)
            
            logger.info(f"✅ 대분류 ComboBox: top={combos_with_pos[0][1]}, 소분류 ComboBox: top={combos_with_pos[1][1]}")
            
            # 4. 대분류 선택 (콤보박스 클릭 -> 항목 찾기 -> 선택)
            if main_code:
                try:
                    # 콤보박스 클릭하여 드롭다운 열기
                    main_combo.click_input()
                    time.sleep(0.5)  # 드롭다운 열림 대기 (0.3 -> 0.5로 증가)
                    
                    # 방법 1: ListItem으로 항목 찾아서 클릭 (가장 안정적)
                    try:
                        # 드롭다운 리스트 항목 찾기
                        list_items = list(dlg.descendants(control_type="ListItem"))
                        logger.debug(f"🔍 발견된 ListItem 개수: {len(list_items)}")
                        
                        found_main = False
                        for item in list_items:
                            try:
                                item_text = item.window_text().strip()
                                logger.debug(f"  ListItem 텍스트: '{item_text}'")
                                
                                # 정확한 매칭 또는 부분 매칭
                                if main_code.strip() in item_text or item_text in main_code.strip():
                                    item.click_input()
                                    time.sleep(0.5)  # 소분류 로딩 대기
                                    logger.info(f"✅ 대분류 선택 완료 (ListItem 클릭): '{item_text}'")
                                    found_main = True
                                    break
                            except Exception as e:
                                logger.debug(f"ListItem 처리 실패: {e}")
                                continue
                        
                        if not found_main:
                            logger.warning(f"⚠️ ListItem에서 '{main_code}'를 찾지 못했습니다. 입력 방식으로 시도...")
                            # 방법 2: 입력 방식으로 폴백
                            if HAS_PYPERCLIP:
                                try:
                                    pyperclip.copy(main_code)
                                    time.sleep(0.1)
                                    main_combo.type_keys("^v{ENTER}", pause=0.1)
                                    time.sleep(0.5)
                                    logger.info(f"✅ 대분류 선택 완료 (입력 방식): {main_code}")
                                except Exception as e:
                                    logger.warning(f"입력 방식 실패: {e}")
                                    # 폴백: 직접 입력
                                    main_combo.type_keys(main_code, with_spaces=True, pause=0.1)
                                    time.sleep(0.2)
                                    main_combo.type_keys("{ENTER}", pause=0.1)
                                    time.sleep(0.5)
                                    logger.info(f"✅ 대분류 선택 완료 (직접 입력): {main_code}")
                            else:
                                main_combo.type_keys(main_code, with_spaces=True, pause=0.1)
                                time.sleep(0.2)
                                main_combo.type_keys("{ENTER}", pause=0.1)
                                time.sleep(0.5)
                                logger.info(f"✅ 대분류 선택 완료 (직접 입력): {main_code}")
                    except Exception as e:
                        logger.warning(f"ListItem 방식 실패, 입력 방식으로 시도: {e}")
                        # 방법 2: 입력 방식으로 폴백
                        if HAS_PYPERCLIP:
                            try:
                                pyperclip.copy(main_code)
                                time.sleep(0.1)
                                main_combo.type_keys("^v{ENTER}", pause=0.1)
                                time.sleep(0.5)
                                logger.info(f"✅ 대분류 선택 완료 (입력 방식): {main_code}")
                            except Exception as e2:
                                logger.warning(f"입력 방식 실패: {e2}")
                                main_combo.type_keys(main_code, with_spaces=True, pause=0.1)
                                time.sleep(0.2)
                                main_combo.type_keys("{ENTER}", pause=0.1)
                                time.sleep(0.5)
                                logger.info(f"✅ 대분류 선택 완료 (직접 입력): {main_code}")
                        else:
                            main_combo.type_keys(main_code, with_spaces=True, pause=0.1)
                            time.sleep(0.2)
                            main_combo.type_keys("{ENTER}", pause=0.1)
                            time.sleep(0.5)
                            logger.info(f"✅ 대분류 선택 완료 (직접 입력): {main_code}")
                except Exception as e:
                    logger.warning(f"대분류 선택 실패: {e}")
                    import traceback
                    logger.debug(traceback.format_exc()[:200])
            
            # 5. 소분류 선택 (콤보박스 클릭 -> 항목 찾기 -> 선택)
            if sub_code:
                try:
                    # 콤보박스 클릭하여 드롭다운 열기
                    sub_combo.click_input()
                    time.sleep(0.5)  # 드롭다운 열림 대기 (0.3 -> 0.5로 증가)
                    
                    # 방법 1: ListItem으로 항목 찾아서 클릭 (가장 안정적)
                    try:
                        # 드롭다운 리스트 항목 찾기
                        list_items = list(dlg.descendants(control_type="ListItem"))
                        logger.debug(f"🔍 발견된 ListItem 개수: {len(list_items)}")
                        
                        found_sub = False
                        for item in list_items:
                            try:
                                item_text = item.window_text().strip()
                                logger.debug(f"  ListItem 텍스트: '{item_text}'")
                                
                                # 정확한 매칭 또는 부분 매칭
                                if sub_code.strip() in item_text or item_text in sub_code.strip():
                                    item.click_input()
                                    time.sleep(0.3)
                                    logger.info(f"✅ 소분류 선택 완료 (ListItem 클릭): '{item_text}'")
                                    found_sub = True
                                    break
                            except Exception as e:
                                logger.debug(f"ListItem 처리 실패: {e}")
                                continue
                        
                        if not found_sub:
                            logger.warning(f"⚠️ ListItem에서 '{sub_code}'를 찾지 못했습니다. 입력 방식으로 시도...")
                            # 방법 2: 입력 방식으로 폴백
                            if HAS_PYPERCLIP:
                                try:
                                    pyperclip.copy(sub_code)
                                    time.sleep(0.1)
                                    sub_combo.type_keys("^v{ENTER}", pause=0.1)
                                    time.sleep(0.3)
                                    logger.info(f"✅ 소분류 선택 완료 (입력 방식): {sub_code}")
                                except Exception as e:
                                    logger.warning(f"입력 방식 실패: {e}")
                                    sub_combo.type_keys(sub_code, with_spaces=True, pause=0.1)
                                    time.sleep(0.2)
                                    sub_combo.type_keys("{ENTER}", pause=0.1)
                                    time.sleep(0.3)
                                    logger.info(f"✅ 소분류 선택 완료 (직접 입력): {sub_code}")
                            else:
                                sub_combo.type_keys(sub_code, with_spaces=True, pause=0.1)
                                time.sleep(0.2)
                                sub_combo.type_keys("{ENTER}", pause=0.1)
                                time.sleep(0.3)
                                logger.info(f"✅ 소분류 선택 완료 (직접 입력): {sub_code}")
                    except Exception as e:
                        logger.warning(f"ListItem 방식 실패, 입력 방식으로 시도: {e}")
                        # 방법 2: 입력 방식으로 폴백
                        if HAS_PYPERCLIP:
                            try:
                                pyperclip.copy(sub_code)
                                time.sleep(0.1)
                                sub_combo.type_keys("^v{ENTER}", pause=0.1)
                                time.sleep(0.3)
                                logger.info(f"✅ 소분류 선택 완료 (입력 방식): {sub_code}")
                            except Exception as e2:
                                logger.warning(f"입력 방식 실패: {e2}")
                                sub_combo.type_keys(sub_code, with_spaces=True, pause=0.1)
                                time.sleep(0.2)
                                sub_combo.type_keys("{ENTER}", pause=0.1)
                                time.sleep(0.3)
                                logger.info(f"✅ 소분류 선택 완료 (직접 입력): {sub_code}")
                        else:
                            sub_combo.type_keys(sub_code, with_spaces=True, pause=0.1)
                            time.sleep(0.2)
                            sub_combo.type_keys("{ENTER}", pause=0.1)
                            time.sleep(0.3)
                            logger.info(f"✅ 소분류 선택 완료 (직접 입력): {sub_code}")
                except Exception as e:
                    logger.warning(f"소분류 선택 실패: {e}")
                    import traceback
                    logger.debug(traceback.format_exc()[:200])

            # 성인자료 체크박스 (auto_id="6357444")
            if is_adult:
                try:
                    chk_adult_spec = dlg.child_window(auto_id=self.CONTROL_IDS['chk_adult'], control_type="CheckBox")
                    if chk_adult_spec.exists(timeout=1):
                        chk_adult = chk_adult_spec.wrapper_object()
                        if not chk_adult.is_checked():
                            chk_adult.click_input()
                            time.sleep(0.2)
                            logger.info("✅ 성인자료 체크박스 활성화")
                    else:
                        logger.warning("⚠️ 성인자료 체크박스를 찾을 수 없습니다 (auto_id=6357444)")
                except Exception as e:
                    logger.warning(f"성인자료 체크박스 설정 실패: {e}")
            else:
                try:
                    chk_adult_spec = dlg.child_window(auto_id=self.CONTROL_IDS['chk_adult'], control_type="CheckBox")
                    if chk_adult_spec.exists(timeout=1):
                        chk_adult = chk_adult_spec.wrapper_object()
                        if chk_adult.is_checked():
                            chk_adult.click_input()
                            time.sleep(0.2)
                            logger.info("✅ 성인자료 체크박스 비활성화")
                    else:
                        logger.debug("성인자료 체크박스를 찾을 수 없습니다 (이미 비활성화 상태일 수 있음)")
                except Exception as e:
                    logger.debug(f"성인자료 체크박스 확인 실패: {e}")
            
            # 일반 라디오버튼 선택 (auto_id="1839930", 성인자료가 아닌 경우)
            if not is_adult:
                try:
                    radio_normal_spec = dlg.child_window(auto_id=self.CONTROL_IDS['radio_normal'], control_type="RadioButton")
                    if radio_normal_spec.exists(timeout=1):
                        radio_normal = radio_normal_spec.wrapper_object()
                        if not radio_normal.is_checked():
                            radio_normal.click_input()
                            time.sleep(0.2)
                            logger.info("✅ 일반 라디오버튼 선택")
                    else:
                        logger.debug("일반 라디오버튼을 찾을 수 없습니다 (이미 선택 상태일 수 있음)")
                except Exception as e:
                    logger.debug(f"일반 라디오버튼 확인 실패: {e}")

            return True
        except Exception as e:
            logger.error(f"❌ 카테고리 설정 실패: {e}")
            import traceback
            logger.error(traceback.format_exc()[:300])
            return False
    
    def set_title(self, title: str) -> bool:
        """
        제목 입력 (auto_id="792204" 사용)
        Edit 컨트롤이 로딩될 때까지 대기하는 로직 추가
        
        Args:
            title: 입력할 제목
        """
        try:
            dlg = self._get_main_window()
            
            # Edit 컨트롤이 로딩될 때까지 대기 (최대 3초)
            edits_ready = False
            for attempt in range(30):  # 3초 (0.1초 간격)
                try:
                    edits = list(dlg.descendants(control_type="Edit"))
                    if len(edits) >= 2:  # 태그 + 제목 최소 2개 필요
                        edits_ready = True
                        logger.debug(f"✅ Edit 컨트롤 준비 완료: {len(edits)}개 발견 (시도 {attempt+1})")
                        break
                except:
                    pass
                time.sleep(0.1)
            
            if not edits_ready:
                logger.warning("⚠️ Edit 컨트롤이 준비되지 않았습니다 (최대 3초 대기 후 실패)")
                # 디버그: 현재 Edit 개수 출력
                try:
                    edits = list(dlg.descendants(control_type="Edit"))
                    logger.debug(f"  현재 발견된 Edit 개수: {len(edits)}")
                except:
                    pass
                return False
            
            # 방법 1: auto_id로 직접 찾기
            try:
                title_edit_spec = dlg.child_window(auto_id=self.CONTROL_IDS['edit_title'], control_type="Edit")
                if title_edit_spec.exists(timeout=1):
                    title_edit = title_edit_spec.wrapper_object()
                    title_edit.click_input()
                    time.sleep(0.1)
                    title_edit.type_keys('^a')  # 전체 선택
                    time.sleep(0.05)
                    title_edit.set_edit_text(title)
                    time.sleep(0.2)
                    logger.info(f"✅ 제목 입력 완료 (auto_id): {title[:30]}...")
                    return True
                else:
                    logger.debug(f"auto_id로 제목 필드 찾기 실패 (exists=False, auto_id={self.CONTROL_IDS['edit_title']})")
            except Exception as e:
                logger.debug(f"auto_id로 제목 필드 찾기 실패: {e}")
            
            # 방법 2: Edit 필드 중에서 찾기 (위치 기반으로 제목 필드 식별)
            try:
                edits = list(dlg.descendants(control_type="Edit"))
                logger.debug(f"🔍 Edit 필드 탐색: 총 {len(edits)}개")
                
                if len(edits) >= 2:
                    # Edit 필드들을 top 위치로 정렬
                    edits_with_pos = []
                    for edit in edits:
                        try:
                            r = edit.rectangle()
                            edits_with_pos.append((edit, r.top, r.left))
                        except:
                            continue
                    
                    edits_with_pos.sort(key=lambda x: (x[1], x[2]))  # top, left 순으로 정렬
                    
                    # 첫 번째 Edit가 제목 필드 (제목이 첫 번째, 태그가 두 번째)
                    if len(edits_with_pos) >= 1:
                        title_edit = edits_with_pos[0][0]  # 첫 번째 Edit (한 칸 위)
                        title_edit.click_input()
                        time.sleep(0.1)
                        title_edit.type_keys('^a')
                        time.sleep(0.05)
                        title_edit.set_edit_text(title)
                        time.sleep(0.2)
                        logger.info(f"✅ 제목 입력 완료 (위치 기반, 첫 번째 Edit): {title[:30]}...")
                        return True
            except Exception as e:
                logger.warning(f"Edit 필드로 제목 입력 실패: {e}")
            
            logger.warning("⚠️ 제목 입력 필드를 찾을 수 없습니다")
            return False
        except Exception as e:
            logger.error(f"제목 입력 중 오류: {e}")
            import traceback
            logger.error(traceback.format_exc()[:300])
            return False
    
    def set_tag(self, tag: str) -> bool:
        """
        태그/키워드 입력 (auto_id="8589440" 사용)
        Edit 컨트롤이 로딩될 때까지 대기하는 로직 추가
        
        Args:
            tag: 입력할 태그/키워드
        """
        try:
            dlg = self._get_main_window()
            
            # Edit 컨트롤이 로딩될 때까지 대기 (최대 3초)
            edits_ready = False
            for attempt in range(30):  # 3초 (0.1초 간격)
                try:
                    edits = list(dlg.descendants(control_type="Edit"))
                    if len(edits) >= 1:  # 태그 최소 1개 필요
                        edits_ready = True
                        logger.debug(f"✅ Edit 컨트롤 준비 완료: {len(edits)}개 발견 (시도 {attempt+1})")
                        break
                except:
                    pass
                time.sleep(0.1)
            
            if not edits_ready:
                logger.warning("⚠️ Edit 컨트롤이 준비되지 않았습니다 (최대 3초 대기 후 실패)")
                # 디버그: 현재 Edit 개수 출력
                try:
                    edits = list(dlg.descendants(control_type="Edit"))
                    logger.debug(f"  현재 발견된 Edit 개수: {len(edits)}")
                except:
                    pass
                return False
            
            # 방법 1: auto_id로 직접 찾기
            try:
                tag_edit_spec = dlg.child_window(auto_id=self.CONTROL_IDS['edit_tag'], control_type="Edit")
                if tag_edit_spec.exists(timeout=1):
                    tag_edit = tag_edit_spec.wrapper_object()
                    tag_edit.click_input()
                    time.sleep(0.1)
                    tag_edit.type_keys('^a')  # 전체 선택
                    time.sleep(0.05)
                    tag_edit.set_edit_text(tag)
                    time.sleep(0.2)
                    logger.info(f"✅ 태그 입력 완료 (auto_id): {tag[:30]}...")
                    return True
                else:
                    logger.debug(f"auto_id로 태그 필드 찾기 실패 (exists=False, auto_id={self.CONTROL_IDS['edit_tag']})")
            except Exception as e:
                logger.debug(f"auto_id로 태그 필드 찾기 실패: {e}")
            
            # 방법 2: Edit 필드 중에서 찾기 (위치 기반으로 태그 필드 식별)
            try:
                edits = list(dlg.descendants(control_type="Edit"))
                logger.debug(f"🔍 Edit 필드 탐색: 총 {len(edits)}개")
                
                if len(edits) >= 1:
                    # Edit 필드들을 top 위치로 정렬
                    edits_with_pos = []
                    for edit in edits:
                        try:
                            r = edit.rectangle()
                            edits_with_pos.append((edit, r.top, r.left))
                        except:
                            continue
                    
                    edits_with_pos.sort(key=lambda x: (x[1], x[2]))  # top, left 순으로 정렬
                    
                    # 첫 번째 Edit가 태그 필드
                    tag_edit = edits_with_pos[0][0]  # 첫 번째 Edit
                    tag_edit.click_input()
                    time.sleep(0.1)
                    tag_edit.type_keys('^a')
                    time.sleep(0.05)
                    tag_edit.set_edit_text(tag)
                    time.sleep(0.2)
                    logger.info(f"✅ 태그 입력 완료 (위치 기반, 첫 번째 Edit): {tag[:30]}...")
                    return True
            except Exception as e:
                logger.warning(f"Edit 필드로 태그 입력 실패: {e}")
            
            logger.warning("⚠️ 태그 입력 필드를 찾을 수 없습니다")
            return False
        except Exception as e:
            logger.error(f"태그 입력 중 오류: {e}")
            import traceback
            logger.error(traceback.format_exc()[:300])
            return False
    
    def apply_folder_options(self, use_folder_title: bool = False, exclude_images: bool = False) -> bool:
        """
        폴더 옵션 적용
        
        Args:
            use_folder_title: 폴더명으로 제목 가져오기
            exclude_images: 폴더 선택시 이미지 파일 제외
        """
        try:
            dlg = self._get_main_window()
            
            # 폴더명으로 제목가져오기 (auto_id="41750358")
            try:
                chk_folder_title_spec = dlg.child_window(auto_id=self.CONTROL_IDS['chk_folder_title'], control_type="CheckBox")
                if chk_folder_title_spec.exists(timeout=1):
                    chk_folder_title = chk_folder_title_spec.wrapper_object()
                    if chk_folder_title.is_checked() != use_folder_title:
                        chk_folder_title.click_input()
                        time.sleep(0.2)
                        logger.info(f"✅ 폴더명 제목 옵션 설정: {use_folder_title}")
                else:
                    logger.debug(f"폴더명 제목 옵션 체크박스를 찾을 수 없습니다 (auto_id={self.CONTROL_IDS['chk_folder_title']})")
            except Exception as e:
                logger.warning(f"폴더명 제목 옵션 설정 실패: {e}")
            
            # 이미지 파일 제외 (auto_id="2495546")
            try:
                chk_exclude_spec = dlg.child_window(auto_id=self.CONTROL_IDS['chk_exclude_images'], control_type="CheckBox")
                if chk_exclude_spec.exists(timeout=1):
                    chk_exclude = chk_exclude_spec.wrapper_object()
                    if chk_exclude.is_checked() != exclude_images:
                        chk_exclude.click_input()
                        time.sleep(0.2)
                        logger.info(f"✅ 이미지 제외 옵션 설정: {exclude_images}")
                else:
                    logger.debug(f"이미지 제외 옵션 체크박스를 찾을 수 없습니다 (auto_id={self.CONTROL_IDS['chk_exclude_images']})")
            except Exception as e:
                logger.warning(f"이미지 제외 옵션 설정 실패: {e}")
            
            return True
            
        except Exception as e:
            logger.error(f"폴더 옵션 적용 중 오류: {e}")
            return False
    
    def _handle_file_dialog(self, file_paths: List[str], dialog_title="열기") -> bool:
        """파일 선택 대화상자 처리 공통 함수 (최적화)"""
        if not HAS_PYPERCLIP:
            logger.error("❌ pyperclip이 설치되지 않았습니다.")
            return False
        
        from pywinauto import Desktop
        
        try:
            # 대화상자 찾기 (최대 3초 대기, 0.1초 간격 폴링)
            app_dialog = None
            for _ in range(30):
                app_dialog = Desktop(backend="uia").window(title=dialog_title)
                if app_dialog.exists():
                    break
                app_dialog = Desktop(backend="win32").window(title=dialog_title)
                if app_dialog.exists():
                    break
                time.sleep(0.1)  # 0.5 -> 0.1로 단축
            
            if not app_dialog or not app_dialog.exists():
                logger.error(f"❌ '{dialog_title}' 창이 뜨지 않았습니다.")
                return False

            # 파일 경로 문자열 생성 ("path1" "path2" ...)
            paths_str = " ".join([f'"{path}"' for path in file_paths])
            
            # 클립보드 복사
            if not HAS_PYPERCLIP or not pyperclip:
                logger.error("❌ pyperclip이 설치되지 않았습니다")
                return False
            
            pyperclip.copy(paths_str)
            
            # 파일 이름 칸에 붙여넣기 (Ctrl+V) - pause=0.05로 최적화
            app_dialog.type_keys("^v", pause=0.05)
            time.sleep(0.2)  # 0.5 -> 0.2로 단축
            app_dialog.type_keys("{ENTER}", pause=0.05)
            
            return True
        except Exception as e:
            logger.error(f"❌ 대화상자 처리 오류: {e}")
            return False

    def add_files(self, file_paths: List[str]) -> bool:
        """파일 추가 (List 기준 상대 좌표로 파일찾기 버튼 클릭)"""
        if self.is_stopped():
            logger.warning("⚠️ 중지 요청으로 파일 추가 중단")
            return False
        
        if not HAS_PYPERCLIP:
            logger.error("❌ pyperclip이 설치되지 않았습니다.")
            return False
        
        from pywinauto import Desktop
        from pywinauto.mouse import click
        
        if not file_paths:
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
            
            # 1. 파일찾기 버튼 찾기 시도
            btn_clicked = False
            
            # 방법 1: 이미지 인식 시도 (우선)
            if self._click_by_image("bigfile_file.png", confidence=0.85, timeout=3):
                logger.info("✅ '파일찾기' 버튼 클릭 완료 (이미지 인식)")
                btn_clicked = True
            else:
                # 방법 2: 정확히 '파일찾기' 텍스트 매칭
                try:
                    buttons = list(dlg.descendants(control_type="Button"))
                    logger.debug(f"🔍 발견된 Button 수: {len(buttons)}")
                    
                    for btn in buttons:
                        try:
                            txt = btn.window_text().strip()
                            if txt == "파일찾기" or (txt and "파일찾기" in txt):
                                btn.click_input()
                                btn_clicked = True
                                logger.info(f"✅ '파일찾기' 버튼 클릭 (정확한 매칭): {txt}")
                                break
                        except:
                            continue
                    
                    # 방법 3: '파일'과 '찾기'가 모두 포함된 버튼
                    if not btn_clicked:
                        for btn in buttons:
                            try:
                                txt = btn.window_text().strip()
                                if txt and "파일" in txt and "찾기" in txt and "폴더" not in txt:
                                    btn.click_input()
                                    btn_clicked = True
                                    logger.info(f"✅ '파일찾기' 버튼 클릭 (부분 매칭): {txt}")
                                    break
                            except:
                                continue
                except Exception as e:
                    logger.debug(f"Button으로 파일찾기 버튼 찾기 실패: {e}")
            
            # 2. Button으로 찾지 못했으면 List 기준 상대 좌표 클릭 방식 사용
            if not btn_clicked:
                try:
                    # List 컨트롤 찾기 (파일 목록)
                    lists = list(dlg.descendants(control_type="List"))
                    logger.debug(f"🔍 발견된 List 수: {len(lists)}")
                    
                    if not lists:
                        logger.error("❌ List 컨트롤을 찾을 수 없습니다")
                        return False
                    
                    # 가장 큰 List 선택 (파일 목록)
                    list_with_size = []
                    for lst in lists:
                        try:
                            r = lst.rectangle()
                            size = r.width() * r.height()
                            list_with_size.append((lst, size, r))
                        except:
                            continue
                    
                    if not list_with_size:
                        logger.error("❌ List 컨트롤의 크기를 확인할 수 없습니다")
                        return False
                    
                    list_with_size.sort(key=lambda x: -x[1])  # 크기 내림차순
                    file_list = list_with_size[0][0]
                    list_rect = list_with_size[0][2]
                    
                    logger.info(f"✅ 파일 목록 List 선택: rect=({list_rect.left}, {list_rect.top}, {list_rect.right}, {list_rect.bottom})")
                    
                    # 파일찾기 버튼 위치를 List 기준 상대 좌표로 클릭
                    # List의 왼쪽 위 모서리에서 Y -10px, X +40px 위치 (더 아래로 조정)
                    BTN_FILE_OFFSET_X = 40   # List 왼쪽에서 오른쪽으로 40px
                    BTN_FILE_OFFSET_Y = -10  # List 위에서 위로 10px (더 아래로 조정: -30 -> -10)
                    
                    btn_x = list_rect.left + BTN_FILE_OFFSET_X
                    btn_y = list_rect.top + BTN_FILE_OFFSET_Y
                    
                    logger.info(f"📌 '파일찾기' 버튼 클릭 좌표: ({btn_x}, {btn_y}) (List 기준 오프셋: +{BTN_FILE_OFFSET_X}, {BTN_FILE_OFFSET_Y})")
                    
                    # 마우스 클릭
                    click(button='left', coords=(btn_x, btn_y))
                    logger.info("✅ '파일찾기' 버튼 클릭 완료 (List 기준 상대 좌표)")
                    btn_clicked = True
                except Exception as e:
                    logger.error(f"List 기준 상대 좌표 클릭 실패: {e}")
                    import traceback
                    logger.error(traceback.format_exc()[:300])
                    return False
            
            if not btn_clicked:
                logger.error("❌ 파일찾기 버튼을 찾을 수 없습니다.")
                return False

            time.sleep(2.0)  # 열기 창 대기 (1.5 -> 2.0로 증가: 포커싱 1~2초 대기)

            # 3. 여러 파일 순차 처리
            import os
            total_files = len(file_paths)
            logger.info(f"📁 총 {total_files}개 파일 추가 시작")
            
            success_count = 0
            for file_idx, file_path in enumerate(file_paths, 1):
                if self.is_stopped():
                    logger.warning("⚠️ 중지 요청으로 파일 추가 중단")
                    return False
                
                file_path = os.path.abspath(file_path)
                file_name = os.path.basename(file_path)
                logger.info(f"[{file_idx}/{total_files}] 파일 추가 중: {file_name}")
                
                # 첫 번째 파일이 아니면 파일찾기 버튼 다시 클릭
                if file_idx > 1:
                    logger.info(f"[{file_idx}/{total_files}] 다음 파일을 위해 파일찾기 버튼 다시 클릭...")
                    time.sleep(0.5)  # 이전 파일 처리 완료 대기
                    
                    # 메인 창 다시 포커스
                    try:
                        dlg.set_focus()
                        time.sleep(0.3)
                    except:
                        pass
                    
                    # 파일찾기 버튼 다시 클릭
                    btn_clicked_retry = False
                    if self._click_by_image("bigfile_file.png", confidence=0.85, timeout=3):
                        logger.info("✅ '파일찾기' 버튼 클릭 완료 (이미지 인식, 재시도)")
                        btn_clicked_retry = True
                    else:
                        try:
                            buttons = list(dlg.descendants(control_type="Button"))
                            for btn in buttons:
                                try:
                                    txt = btn.window_text().strip()
                                    if txt == "파일찾기" or (txt and "파일찾기" in txt):
                                        btn.click_input()
                                        btn_clicked_retry = True
                                        logger.info(f"✅ '파일찾기' 버튼 클릭 (재시도): {txt}")
                                        break
                                except:
                                    continue
                        except:
                            pass
                    
                    if not btn_clicked_retry:
                        logger.warning("⚠️ 파일찾기 버튼 재클릭 실패, 계속 진행...")
                    
                    time.sleep(2.0)  # 열기 창 대기
                
                # 파일 대화상자 찾기 (각 파일마다)
                app_dialog = None
                desktop = Desktop(backend="uia")
                
                # 대화상자 제목 패턴 (더 포괄적)
                dialog_titles = [
                    "열기", "Open", 
                    "파일 선택", "파일을 선택", "파일을 선택해주세요",
                    "파일/폴더 선택", "파일/폴더 선택창",
                    "파일", "File Upload", "Choose File"
                ]
                
                # 최대 5초 동안 대화상자 찾기 시도
                deadline = time.time() + 5
                while time.time() < deadline:
                    for dialog_title in dialog_titles:
                        try:
                            # UIA 백엔드로 시도
                            app_dialog = desktop.window(title=dialog_title, control_type="Window")
                            if app_dialog.exists(timeout=0.5):
                                logger.info(f"✅ 파일 대화상자 발견 ({file_idx}/{total_files}): {dialog_title}")
                                break
                        except:
                            pass
                        
                        # 정규식으로 시도
                        try:
                            app_dialog = desktop.window(title_re=f".*{dialog_title}.*", control_type="Window")
                            if app_dialog.exists(timeout=0.5):
                                logger.info(f"✅ 파일 대화상자 발견 ({file_idx}/{total_files}, 정규식): {dialog_title}")
                                break
                        except:
                            pass
                    
                    if app_dialog and app_dialog.exists():
                        break
                    
                    time.sleep(0.2)
                
                if not app_dialog or not app_dialog.exists():
                    logger.error(f"❌ '열기' 대화상자를 찾을 수 없습니다 ({file_idx}/{total_files})")
                    # 대화상자가 없어도 파일 경로를 직접 입력하는 방법 시도
                    logger.warning("⚠️ 파일 경로 직접 입력 방법 시도...")
                    try:
                        # 파일찾기 버튼을 다시 찾아서 클릭하여 대화상자 재시도
                        file_find_btn = self.dlg.child_window(auto_id="2364420", control_type="Button")
                        if file_find_btn.exists():
                            file_find_btn.click()
                            time.sleep(2.0)
                            # 다시 한 번 대화상자 찾기 시도
                            for dialog_title in dialog_titles:
                                try:
                                    app_dialog = desktop.window(title=dialog_title, control_type="Window")
                                    if app_dialog.exists(timeout=0.5):
                                        logger.info(f"✅ 파일 대화상자 발견 (재시도, {file_idx}/{total_files}): {dialog_title}")
                                        break
                                except:
                                    pass
                    except Exception as e:
                        logger.warning(f"⚠️ 파일찾기 버튼 재클릭 실패: {e}")
                    
                    if not app_dialog or not app_dialog.exists():
                        logger.error(f"❌ '열기' 대화상자를 찾을 수 없습니다 (최종 실패, {file_idx}/{total_files})")
                        continue  # 다음 파일로 계속
                
                # 대화상자에 포커스
                try:
                    app_dialog.set_focus()
                    time.sleep(0.3)
                except:
                    pass
                
                # '파일 이름' 입력칸 찾기 (다양한 방법 시도)
                filename_edit = None
                
                # 방법 1: automation_id='1148'로 찾기
                try:
                    filename_edit = app_dialog.child_window(auto_id="1148", control_type="Edit")
                    if filename_edit.exists(timeout=1):
                        logger.info(f"✅ '파일 이름' 입력칸 발견 ({file_idx}/{total_files}, automation_id='1148')")
                except:
                    pass
                
                # 방법 2: 제목으로 찾기
                if not filename_edit:
                    for label in ["파일 이름:", "파일 이름(&N):", "File name:"]:
                        try:
                            filename_edit = app_dialog.child_window(title=label, control_type="Edit")
                            if filename_edit.exists(timeout=1):
                                logger.info(f"✅ '파일 이름' 입력칸 발견 ({file_idx}/{total_files}, 제목: {label})")
                                break
                        except:
                            continue
                
                # 방법 3: 모든 Edit 중에서 찾기
                if not filename_edit:
                    try:
                        edits = app_dialog.descendants(control_type="Edit")
                        for edit in edits:
                            try:
                                auto_id = edit.element_info.automation_id
                                if auto_id == "1148":
                                    filename_edit = edit
                                    logger.info(f"✅ '파일 이름' 입력칸 발견 ({file_idx}/{total_files}, descendants)")
                                    break
                            except:
                                continue
                    except:
                        pass
                
                # 방법 4: 첫 번째 Edit 사용 (최후의 수단)
                if not filename_edit:
                    try:
                        filename_edit = app_dialog.child_window(control_type="Edit", found_index=0)
                        if filename_edit.exists(timeout=1):
                            logger.info(f"✅ '파일 이름' 입력칸 발견 ({file_idx}/{total_files}, 첫 번째 Edit)")
                    except:
                        pass
                
                if not filename_edit or not filename_edit.exists():
                    logger.error(f"❌ '파일 이름' 입력칸을 찾을 수 없습니다 ({file_idx}/{total_files})")
                    continue  # 다음 파일로 계속
                
                # 파일 경로 입력 (클립보드 사용 안 함)
                try:
                    logger.info(f"[빅파일] 📝 파일 경로 입력 시도 ({file_idx}/{total_files}): {file_path}")
                    filename_edit.set_focus()
                    time.sleep(0.1)
                    
                    # 기존 내용 삭제
                    try:
                        filename_edit.type_keys('^a')  # 전체 선택
                        time.sleep(0.05)
                        filename_edit.type_keys('{DELETE}')  # 삭제
                        time.sleep(0.05)
                    except:
                        pass
                    
                    # 파일 경로 직접 입력
                    filename_edit.set_edit_text(file_path)
                    time.sleep(0.3)
                    
                    # 입력 확인
                    try:
                        entered_text = filename_edit.get_value()
                        if file_path in entered_text or os.path.basename(file_path) in entered_text:
                            logger.info(f"[빅파일] ✅ 파일 경로 입력 완료 ({file_idx}/{total_files}): {os.path.basename(file_path)}")
                        else:
                            logger.warning(f"[빅파일] ⚠️ 파일 경로 입력 확인 실패 ({file_idx}/{total_files}). 입력된 내용: {entered_text[:50]}")
                    except:
                        logger.info(f"[빅파일] ✅ 파일 경로 입력 완료 ({file_idx}/{total_files}, 확인 불가)")
                except Exception as e:
                    logger.error(f"[빅파일] 파일 경로 입력 실패 ({file_idx}/{total_files}): {e}")
                    continue  # 다음 파일로 계속
                
                # '열기' 버튼 찾기 및 클릭
                open_btn = None
                
                # 방법 1: automation_id='1'로 찾기
                try:
                    open_btn = app_dialog.child_window(auto_id="1", control_type="Button")
                    if open_btn.exists(timeout=1):
                        logger.info(f"[빅파일] ✅ '열기' 버튼 발견 ({file_idx}/{total_files}, automation_id='1')")
                except:
                    pass
                
                # 방법 2: 제목으로 찾기
                if not open_btn:
                    for btn_title in ["열기", "열기(O)", "Open", "Open(O)", "확인", "OK", "선택"]:
                        try:
                            open_btn = app_dialog.child_window(title=btn_title, control_type="Button")
                            if open_btn.exists(timeout=1):
                                logger.info(f"[빅파일] ✅ '열기' 버튼 발견 ({file_idx}/{total_files}): {btn_title}")
                                break
                        except:
                            continue
                
                # 방법 3: 정규식으로 찾기
                if not open_btn:
                    try:
                        open_btn = app_dialog.child_window(title_re=".*열기.*|.*Open.*", control_type="Button")
                        if open_btn.exists(timeout=1):
                            logger.info(f"[빅파일] ✅ '열기' 버튼 발견 ({file_idx}/{total_files}, 정규식)")
                    except:
                        pass
                
                if not open_btn or not open_btn.exists():
                    logger.error(f"[빅파일] ❌ '열기' 버튼을 찾을 수 없습니다 ({file_idx}/{total_files})")
                    continue  # 다음 파일로 계속
                
                # '열기' 버튼 클릭
                try:
                    logger.info(f"[빅파일] 🔘 '열기' 버튼 클릭 ({file_idx}/{total_files})")
                    open_btn.click()
                    time.sleep(0.5)
                    
                    # 파일 목록에 추가되었는지 확인 (선택적)
                    try:
                        dlg.set_focus()
                        time.sleep(0.3)
                        # 다음 파일 추가 전 대기
                        if file_idx < total_files:
                            time.sleep(0.5)  # 다음 파일 추가 전 추가 대기
                    except:
                        pass
                    
                    logger.info(f"[빅파일] ✅ 파일 첨부 완료 ({file_idx}/{total_files}): {file_name}")
                    success_count += 1
                except Exception as e:
                    logger.error(f"[빅파일] '열기' 버튼 클릭 실패 ({file_idx}/{total_files}): {e}")
                    # 실패해도 다음 파일 계속 처리
                    continue
            
            # 모든 파일 처리 완료
            if success_count == total_files:
                logger.info(f"[빅파일] ✅ 모든 파일 추가 완료 ({success_count}/{total_files})")
            elif success_count > 0:
                logger.warning(f"[빅파일] ⚠️ 일부 파일만 추가됨 ({success_count}/{total_files})")
            else:
                logger.error(f"[빅파일] ❌ 모든 파일 추가 실패")
                return False
            
            # 파일 선택 대화상자 닫기 (EXE 환경 지원)
            time.sleep(1.0)  # 파일 추가 완료 대기
            self._close_file_selection_dialog()
            
            if success_count > 0:
                return True
            else:
                return False

        except Exception as e:
            logger.error(f"❌ 파일 추가 중 오류: {e}")
            import traceback
            logger.error(traceback.format_exc()[:300])
            return False
    
    def _close_file_selection_dialog(self) -> bool:
        """파일/폴더 선택창 닫기 (EXE 환경 지원)"""
        try:
            if not HAS_WIN32:
                return False
            
            import win32gui
            import win32con
            
            # 파일/폴더 선택창만 타겟팅 (업로드창은 제외)
            TARGET_KEYWORDS = ["파일/폴더 선택창", "파일 선택", "폴더 선택", "열기", "Open"]
            EXCLUDE_KEYWORDS = ["업로드", "upload", "빅파일", "bigfile"]
            TARGET_CLASS = "#32770"  # 대화상자 클래스
            
            logger.info("[빅파일] 🔍 파일/폴더 선택창 찾는 중...")
            
            start_time = time.time()
            found_target = False
            
            def callback(hwnd, _):
                nonlocal found_target
                
                # 화면에 보이는 창만 검사
                if win32gui.IsWindowVisible(hwnd):
                    class_name = win32gui.GetClassName(hwnd)
                    
                    # 클래스가 #32770 (대화상자)인 경우만 체크
                    if class_name == TARGET_CLASS:
                        title = win32gui.GetWindowText(hwnd)
                        
                        # 업로드창은 제외
                        if any(exclude in title for exclude in EXCLUDE_KEYWORDS):
                            return
                        
                        # 파일/폴더 선택창만 타겟팅
                        if any(key in title for key in TARGET_KEYWORDS):
                            try:
                                logger.info(f"[빅파일] ✅ 파일/폴더 선택창 발견: {title}")
                                # 닫기 메시지 전송
                                win32gui.PostMessage(hwnd, win32con.WM_CLOSE, 0, 0)
                                
                                # 0.5초 대기 후 확인
                                time.sleep(0.5)
                                if win32gui.IsWindow(hwnd):
                                    # 안 닫혔으면 파괴 메시지
                                    win32gui.PostMessage(hwnd, win32con.WM_DESTROY, 0, 0)
                                
                                found_target = True
                                logger.info("[빅파일] ✅ 파일/폴더 선택창 닫기 완료")
                            except Exception as e:
                                logger.warning(f"[빅파일] ⚠️ 창 닫기 실패: {e}")
            
            # 최대 10초 동안 창 찾기
            while time.time() - start_time < 10:
                try:
                    win32gui.EnumWindows(callback, None)
                except Exception:
                    pass
                
                if found_target:
                    return True
                
                time.sleep(0.5)
            
            if not found_target:
                logger.debug("[빅파일] 파일/폴더 선택창을 찾을 수 없습니다 (이미 닫혔을 수 있음)")
            
            return found_target
                
        except Exception as e:
            logger.warning(f"[빅파일] ⚠️ 파일/폴더 선택창 닫기 실패: {e}")
            return False
    
    def set_description(self, text: str) -> bool:
        """내용 입력 (클립보드 복사 -> 에디터 클릭 -> 붙여넣기)"""
        if not HAS_PYPERCLIP:
            logger.error("❌ pyperclip이 설치되지 않았습니다.")
            return False
        
        try:
            dlg = self._get_main_window()
            
            # _find_editor_pane() 헬퍼 함수 사용
            editor_pane = self._find_editor_pane()
            
            if editor_pane:
                # 에디터 중앙보다 아래쪽 클릭 (포커스) - 파일첨부 후 커서 위치보다 더 아래
                try:
                    rect = editor_pane.rectangle()
                    center_x = rect.width() // 2
                    center_y = rect.height() // 2 + 100  # 툴바 아래 + 추가 아래로 (50 -> 100)
                    editor_pane.click_input(coords=(center_x, center_y))
                    time.sleep(0.5)
                except:
                    # 폴백: 에디터 하단 클릭
                    try:
                        rect = editor_pane.rectangle()
                        bottom_x = rect.width() // 2
                        bottom_y = rect.height() - 50  # 하단에서 50px 위
                        editor_pane.click_input(coords=(bottom_x, bottom_y))
                        time.sleep(0.5)
                    except:
                        editor_pane.click_input()
                        time.sleep(0.5)
                
                # 내용 클립보드 복사
                pyperclip.copy(text)
                time.sleep(0.1)
                
                # 붙여넣기
                editor_pane.type_keys("^v")
                logger.info("✅ 내용 붙여넣기 완료")
                time.sleep(0.2)
                return True
            else:
                logger.warning("⚠️ 에디터 영역을 찾을 수 없습니다.")
                return False
                
        except Exception as e:
            logger.error(f"내용 입력 실패: {e}")
            import traceback
            logger.error(traceback.format_exc()[:300])
            return False
    
    def insert_snapshot(self, snapshot_path: str) -> bool:
        """스냅샷 이미지 삽입 (+ 사진추가 버튼 사용 - 에디터 Pane 기준 상대 좌표 클릭)
        
        스냅샷을 C:\bigfile_snapshots 폴더에 저장한 후 그 경로로 삽입합니다.
        """
        if self.is_stopped():
            logger.warning("⚠️ 중지 요청으로 스냅샷 삽입 중단")
            return False
        
        # 스냅샷 저장 폴더 생성
        snapshot_dir = Path("C:/bigfile_snapshots")
        snapshot_dir.mkdir(parents=True, exist_ok=True)
        
        # 원본 스냅샷 파일이 있으면 복사, 없으면 새로 생성
        if snapshot_path and Path(snapshot_path).exists():
            # 파일명 생성 (타임스탬프 포함)
            import datetime
            timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            file_ext = Path(snapshot_path).suffix or ".jpg"
            saved_snapshot_path = snapshot_dir / f"snapshot_{timestamp}{file_ext}"
            
            # 파일 복사
            import shutil
            shutil.copy2(snapshot_path, saved_snapshot_path)
            logger.info(f"✅ 스냅샷 저장: {saved_snapshot_path}")
        else:
            logger.warning(f"⚠️ 원본 스냅샷 파일이 존재하지 않습니다: {snapshot_path}")
            return False
        
        # 저장된 스냅샷 경로 사용
        snapshot_path = str(saved_snapshot_path)
            
        try:
            from pywinauto.mouse import click
            
            dlg = self._get_main_window()
            dlg.set_focus()
            time.sleep(0.3)
            
            # 에디터 Pane 찾기 (이름에 "tiny"나 "editor"가 들어가는 Pane)
            editor_pane = None
            try:
                panes = list(dlg.descendants(control_type="Pane"))
                logger.debug(f"🔍 발견된 Pane 개수: {len(panes)}")
                
                for pane in panes:
                    try:
                        # Pane의 이름이나 클래스명 확인
                        pane_name = pane.window_text() or ""
                        pane_class = getattr(pane, 'class_name', '') or ""
                        
                        # "tiny"나 "editor"가 포함된 Pane 찾기
                        if "tiny" in pane_name.lower() or "editor" in pane_name.lower() or \
                           "tiny" in pane_class.lower() or "editor" in pane_class.lower():
                            editor_pane = pane
                            logger.info(f"✅ 에디터 Pane 발견: name={pane_name}, class={pane_class}")
                            break
                    except:
                        continue
                
                # 이름으로 찾지 못했으면 _find_editor_pane() 헬퍼 함수 사용
                if editor_pane is None:
                    editor_pane = self._find_editor_pane()
                    
            except Exception as e:
                logger.debug(f"에디터 Pane 찾기 실패: {e}")
                editor_pane = self._find_editor_pane()
            
            if editor_pane is None:
                logger.error("❌ 빅파일 에디터 Pane을 찾지 못했습니다")
                return False
            
            rect = editor_pane.rectangle()
            logger.info(f"✅ 에디터 Pane 선택: rect=({rect.left}, {rect.top}, {rect.right}, {rect.bottom})")
            
            # '+ 사진추가' 버튼 찾기 (여러 방법 시도)
            photo_button_clicked = False
            
            # 방법 1: 이미지 인식 시도 (우선)
            if self._click_by_image("bigfile_photo.png", confidence=0.85, timeout=3):
                logger.info("✅ '+ 사진추가' 버튼 클릭 완료 (이미지 인식)")
                photo_button_clicked = True
            else:
                # 방법 2: 텍스트로 버튼 찾기
                try:
                    buttons = list(dlg.descendants(control_type="Button"))
                    for btn in buttons:
                        try:
                            btn_text = btn.window_text().strip()
                            if "사진" in btn_text or ("추가" in btn_text and "+" in btn_text) or btn_text == "+":
                                btn.click_input()
                                logger.info(f"✅ '+ 사진추가' 버튼 클릭 완료 (텍스트 매칭: {btn_text})")
                                photo_button_clicked = True
                                break
                        except:
                            continue
                except Exception as e:
                    logger.debug(f"텍스트로 버튼 찾기 실패: {e}")
            
            # 방법 3: 좌표로 클릭 (fallback)
            if not photo_button_clicked:
                # 에디터의 왼쪽 위 모서리 바로 위 (Y -30px), 오른쪽으로 더 이동 (X +100px)
                BTN_PHOTO_OFFSET_X = 100  # X는 왼쪽 모서리에서 오른쪽으로 100px
                BTN_PHOTO_OFFSET_Y = -30  # Y는 위로 30px (바로 위)
                
                btn_x = rect.left + BTN_PHOTO_OFFSET_X
                btn_y = rect.top + BTN_PHOTO_OFFSET_Y
                
                logger.info(f"📌 '+ 사진추가' 버튼 클릭 좌표: ({btn_x}, {btn_y}) (에디터 Pane 기준 오프셋: {BTN_PHOTO_OFFSET_X}, {BTN_PHOTO_OFFSET_Y})")
                
                # 마우스 클릭
                click(button='left', coords=(btn_x, btn_y))
                logger.info("✅ '+ 사진추가' 버튼 클릭 완료 (좌표)")
            
            time.sleep(1.0)  # 파일 대화상자 열림 대기
            
            # 파일 대화상자에서 이미지 경로 입력
            try:
                from pywinauto import Desktop
                app_dialog = None
                
                # 여러 제목 패턴으로 찾기
                dialog_titles = ["열기", "Open", "파일 선택", "파일을 선택", "파일을 선택해주세요"]
                
                for _ in range(15):  # 최대 3초 대기 (10 -> 15로 증가)
                    for title in dialog_titles:
                        try:
                            app_dialog = Desktop(backend="uia").window(title=title)
                            if app_dialog.exists(timeout=0.1):
                                logger.info(f"✅ 파일 대화상자 발견 (UIA): {title}")
                                break
                        except:
                            pass
                        try:
                            app_dialog = Desktop(backend="win32").window(title=title)
                            if app_dialog.exists(timeout=0.1):
                                logger.info(f"✅ 파일 대화상자 발견 (Win32): {title}")
                                break
                        except:
                            pass
                    
                    if app_dialog:
                        try:
                            if app_dialog.exists():
                                break
                        except:
                            pass
                    time.sleep(0.2)
                
                if app_dialog:
                    try:
                        if app_dialog.exists():
                            # 파일 다이얼로그에 포커스
                            app_dialog.set_focus()
                            time.sleep(0.2)
                            
                            # Alt+N으로 파일 이름 입력칸으로 포커스 이동
                            app_dialog.type_keys("%n", pause=0.1)
                            time.sleep(0.2)
                            
                            # 스냅샷 경로 클립보드에 복사
                            pyperclip.copy(snapshot_path)
                            time.sleep(0.1)
                            
                            # Ctrl+V로 붙여넣기
                            app_dialog.type_keys("^v", pause=0.1)
                            time.sleep(0.2)
                            
                            # Enter로 열기
                            app_dialog.type_keys("{ENTER}", pause=0.1)
                            time.sleep(0.5)
                            
                            logger.info(f"✅ 이미지 경로 입력 완료: {os.path.basename(snapshot_path)}")
                            return True
                    except Exception as e:
                        logger.error(f"파일 대화상자 처리 중 오류: {e}")
                        import traceback
                        logger.error(traceback.format_exc()[:300])
                
                logger.warning("⚠️ 파일 대화상자를 찾을 수 없습니다")
                return False
            except Exception as e:
                logger.error(f"스냅샷 파일 대화상자 처리 실패: {e}")
                import traceback
                logger.error(traceback.format_exc()[:300])
                return False
                
        except Exception as e:
            logger.error(f"❌ 스냅샷 삽입 실패: {e}")
            import traceback
            logger.error(traceback.format_exc()[:500])
            return False
    
    def set_encoding_options(self, agree_encoding: bool = True, close_after: bool = False) -> bool:
        """
        인코딩 및 창닫기 옵션 설정
        
        Args:
            agree_encoding: 인코딩 자동변환 동의
            close_after: 업로드 완료 후 창닫기
        """
        try:
            dlg = self._get_main_window()
            
            # 인코딩 동의 체크박스
            try:
                chk_encoding_spec = dlg.child_window(auto_id=self.CONTROL_IDS['chk_encoding_agree'], control_type="CheckBox")
                if chk_encoding_spec.exists(timeout=1):
                    chk_encoding = chk_encoding_spec.wrapper_object()
                    if chk_encoding.is_checked() != agree_encoding:
                        chk_encoding.click_input()
                        time.sleep(0.2)
                        logger.info(f"✅ 인코딩 동의 체크박스 설정: {agree_encoding}")
                else:
                    logger.debug(f"인코딩 동의 체크박스를 찾을 수 없습니다 (auto_id={self.CONTROL_IDS['chk_encoding_agree']})")
            except Exception as e:
                logger.warning(f"인코딩 동의 체크박스 설정 실패: {e}")
            
            # 창닫기 체크박스
            try:
                chk_close_spec = dlg.child_window(auto_id=self.CONTROL_IDS['chk_close_after'], control_type="CheckBox")
                if chk_close_spec.exists(timeout=1):
                    chk_close = chk_close_spec.wrapper_object()
                    if chk_close.is_checked() != close_after:
                        chk_close.click_input()
                        time.sleep(0.2)
                        logger.info(f"✅ 창닫기 체크박스 설정: {close_after}")
                else:
                    logger.debug(f"창닫기 체크박스를 찾을 수 없습니다 (auto_id={self.CONTROL_IDS['chk_close_after']})")
            except Exception as e:
                logger.warning(f"창닫기 체크박스 설정 실패: {e}")
            
            return True
            
        except Exception as e:
            logger.error(f"옵션 설정 중 오류: {e}")
            return False
    
    def start_upload(self) -> bool:
        """업로드 시작"""
        try:
            dlg = self._get_main_window()
            
            # "업로드 시작" 또는 "자료 올리기" 버튼 찾기
            upload_button = None
            
            # 방법 1: 이미지 인식 시도 (우선)
            if self._click_by_image("bigfile_upload.png", confidence=0.85, timeout=3):
                logger.info("✅ '자료 올리기' 버튼 클릭 완료 (이미지 인식)")
                time.sleep(1)
                return True
            
            # 방법 2: title로 찾기
            try:
                upload_button_spec = dlg.child_window(title="업로드 시작", control_type="Button")
                if upload_button_spec.exists(timeout=1):
                    upload_button = upload_button_spec.wrapper_object()
                    logger.info("✅ '업로드 시작' 버튼 발견 (title 매칭)")
            except:
                pass
            
            # 방법 3: "자료 올리기" 텍스트로 찾기
            if not upload_button:
                try:
                    upload_button_spec = dlg.child_window(title="자료 올리기", control_type="Button")
                    if upload_button_spec.exists(timeout=1):
                        upload_button = upload_button_spec.wrapper_object()
                        logger.info("✅ '자료 올리기' 버튼 발견 (title 매칭)")
                except:
                    pass
            
            # 방법 4: title에 "업로드", "시작", "올리기" 포함
            if not upload_button:
                try:
                    buttons = list(dlg.descendants(control_type="Button"))
                    logger.debug(f"🔍 발견된 Button 수: {len(buttons)}")
                    
                    for btn in buttons:
                        try:
                            title = btn.window_text()
                            if "업로드" in title or "올리기" in title or ("시작" in title and "업로드" in title.lower()):
                                upload_button = btn
                                logger.info(f"✅ '자료 올리기' 버튼 발견 (텍스트 매칭): {title}")
                                break
                        except:
                            continue
                except Exception as e:
                    logger.debug(f"Button 탐색 실패: {e}")
            
            if not upload_button:
                logger.warning("⚠️ 업로드 시작 버튼을 찾을 수 없습니다. 좌표로 클릭 시도")
                # 디버그: 모든 버튼 텍스트 출력
                try:
                    buttons = list(dlg.descendants(control_type="Button"))
                    logger.debug(f"  발견된 버튼 목록 (최대 20개):")
                    for i, btn in enumerate(buttons[:20]):
                        try:
                            txt = btn.window_text()
                            if txt:
                                logger.debug(f"    {i+1}. '{txt}'")
                        except:
                            pass
                except:
                    pass
                
                # 좌표로 클릭: 창 정가운데에서 살짝 왼쪽, 맨 아래에서 살짝 위쪽
                try:
                    from pywinauto.mouse import click
                    rect = dlg.rectangle()
                    window_width = rect.width()
                    window_height = rect.height()
                    
                    # X: 창 가운데에서 살짝 왼쪽 (가운데 - 50px)
                    # Y: 맨 아래에서 살짝 위쪽 (높이 - 50px)
                    btn_x = rect.left + (window_width // 2) - 50
                    btn_y = rect.top + window_height - 50
                    
                    logger.info(f"📌 좌표로 업로드 시작 버튼 클릭: ({btn_x}, {btn_y}) (창 크기: {window_width}x{window_height})")
                    click(button='left', coords=(btn_x, btn_y))
                    time.sleep(1)
                    logger.info("✅ 좌표로 업로드 시작 버튼 클릭 완료")
                    return True
                except Exception as e:
                    logger.error(f"❌ 좌표 클릭 실패: {e}")
                    return False
            
            # exists() 확인 (wrapper_object인 경우)
            if hasattr(upload_button, 'exists'):
                if not upload_button.exists(timeout=0.5):
                    logger.warning("⚠️ 업로드 시작 버튼이 존재하지 않습니다. 좌표로 클릭 시도")
                    # 좌표로 클릭 시도
                    try:
                        from pywinauto.mouse import click
                        rect = dlg.rectangle()
                        window_width = rect.width()
                        window_height = rect.height()
                        
                        # X: 창 가운데에서 살짝 왼쪽 (가운데 - 50px)
                        # Y: 맨 아래에서 살짝 위쪽 (높이 - 50px)
                        btn_x = rect.left + (window_width // 2) - 50
                        btn_y = rect.top + window_height - 50
                        
                        logger.info(f"📌 좌표로 업로드 시작 버튼 클릭: ({btn_x}, {btn_y}) (창 크기: {window_width}x{window_height})")
                        click(button='left', coords=(btn_x, btn_y))
                        time.sleep(1)
                        logger.info("✅ 좌표로 업로드 시작 버튼 클릭 완료")
                        return True
                    except Exception as e:
                        logger.error(f"❌ 좌표 클릭 실패: {e}")
                        return False
            
            # 업로드 시작 버튼 클릭
            upload_button.click_input()
            time.sleep(1)
            
            logger.info("✅ 업로드 시작 버튼 클릭 완료")
            return True
            
        except Exception as e:
            logger.error(f"❌ 업로드 시작 중 오류: {e}")
            import traceback
            logger.error(traceback.format_exc()[:300])
            return False
    
    def wait_for_complete(self, timeout: int = 10) -> UploadResult:
        """
        업로드 완료 대기
        
        Args:
            timeout: 대기 시간 (초) - 제출 후 짧은 시간만 대기하고 다음 사이트로 넘어감
        
        Returns:
            UploadResult: 업로드 결과
        """
        try:
            dlg = self._get_main_window()
            list_files = dlg.child_window(auto_id=self.CONTROL_IDS['list_files'], control_type="List")
            
            # 제출 후 짧은 시간만 대기 (5초) - 실패/성공과 관계없이 다음 사이트로 넘어감
            short_timeout = 5
            start_time = time.time()
            check_interval = 1  # 1초마다 확인
            
            uploaded_files = []
            failed_files = []
            
            # 제출 후 금지단어 팝업 확인 제거됨
            
            while time.time() - start_time < short_timeout:
                try:
                    
                    # ListBox 항목 읽기
                    items = list_files.item_texts()
                    
                    if not items:
                        time.sleep(check_interval)
                        continue
                    
                    # 각 항목의 상태 확인
                    # 빅파일 업로더의 상태 표시 방식에 따라 파싱 로직 필요
                    all_completed = True
                    has_failed = False
                    
                    for item_text in items:
                        # 상태 텍스트 파싱 (예: "완료", "진행중", "실패" 등)
                        if "완료" in item_text or "완료" in item_text:
                            # 파일명 추출 (간단한 파싱)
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
                    logger.warning(f"업로드 상태 확인 중 오류: {e}")
                    time.sleep(check_interval)
            
            # 짧은 대기 시간 후 완료로 처리 (실패/성공과 관계없이 다음 사이트로 넘어감)
            logger.info(f"제출 완료. 다음 사이트로 진행합니다 (대기 시간: {short_timeout}초)")
            return UploadResult(
                status=UploadStatus.COMPLETED,
                message="제출 완료 (다음 사이트로 진행)",
                uploaded_files=uploaded_files,
                failed_files=failed_files
            )
            
        except Exception as e:
            logger.error(f"업로드 완료 대기 중 오류: {e}")
            # 오류가 발생해도 다음 사이트로 넘어감
            return UploadResult(
                status=UploadStatus.COMPLETED,
                message=f"제출 완료 (오류 발생했으나 다음 사이트로 진행): {str(e)}"
            )
    
    # BaseUploader 인터페이스 구현
    def prepare_upload(self) -> bool:
        """업로드 준비"""
        if not HAS_PYWINAUTO:
            logger.error("pywinauto가 설치되지 않았습니다")
            return False
        
        if not self._connect_or_launch():
            return False
        
        # 로그인 처리
        self._handle_login_if_needed()
        # 로그인 실패해도 계속 진행 (이미 로그인되어 있을 수 있음)
        
        # 로그인 후 초기화: ESC/Enter로 팝업 닫기
        try:
            dlg = self._get_main_window()
            if dlg:
                dlg.set_focus()
                time.sleep(0.3)
                # ESC로 팝업 닫기 (여러 번 시도)
                for esc_retry in range(3):
                    dlg.type_keys("{ESC}")
                    time.sleep(0.2)
                # Enter로 확인
                dlg.type_keys("{ENTER}")
                time.sleep(0.2)
                logger.info("✅ 로그인 후 초기화 완료 (ESC, ENTER)")
        except Exception as e:
            logger.debug(f"로그인 후 초기화 중 오류 (무시 가능): {e}")
        
        # 로그인 후 메인 창 확인 (즉시 실행, 최소 검사)
        logger.info("⏳ 메인 창 확인 중...")
        
        # 즉시 연결 시도 (이미 로그인 완료된 경우)
        try:
            if not self.app:
                self.app = Application(backend="uia").connect(title_re=".*빅파일.*올리기.*", timeout=0.1)
            self._main_window = self.app.window(title_re=".*빅파일.*올리기.*")
            if self._main_window.exists(timeout=0.1):
                logger.info("✅ 메인 창 확인 완료")
                return True
        except:
            pass
        
        # 빠른 재시도 (최대 1초)
        for attempt in range(10):
            try:
                if not self.app:
                    self.app = Application(backend="uia").connect(title_re=".*빅파일.*올리기.*", timeout=0.05)
                self._main_window = self.app.window(title_re=".*빅파일.*올리기.*")
                if self._main_window.exists(timeout=0.05):
                    logger.info("✅ 메인 창 확인 완료")
                    return True
            except:
                pass
            time.sleep(0.1)
        
        logger.warning("⚠️ 메인 창 확인 실패, 계속 진행")
        return True  # 실패해도 계속 진행 (이미 연결되었을 수 있음)
    
    def execute_upload(self) -> bool:
        """업로드 실행"""
        try:
            dlg = self._get_main_window()
            
            # 메인 창 활성화 및 초기화 (강화)
            try:
                dlg.set_focus()
                time.sleep(0.3)
                # ESC, 엔터 입력하여 초기화
                try:
                    # ESC로 팝업 닫기 (여러 번 시도)
                    for esc_retry in range(3):
                        dlg.type_keys("{ESC}")
                        time.sleep(0.2)
                    # Enter로 확인
                    dlg.type_keys("{ENTER}")
                    time.sleep(0.2)
                    logger.info("✅ 메인 창 활성화 및 초기화 완료 (ESC, ENTER)")
                except Exception as e:
                    logger.debug(f"초기화 중 오류 (무시 가능): {e}")
                    logger.info("✅ 메인 창 활성화")
            except Exception as e:
                logger.warning(f"⚠️ 메인 창 활성화 실패 (계속 진행): {e}")
            
            # 태그/키워드 입력 (제목 입력 전에 먼저 처리)
            keyword = self.config.get('keyword', '')
            if keyword:
                if not self.set_tag(keyword):
                    logger.warning("⚠️ 태그 입력 실패 (계속 진행)")
            
            # 제목 입력 (태그 입력 후, 비어있으면 첫 번째 파일명으로 자동 생성)
            title = self.config.get('title', '')
            files = self.config.get('files', [])
            if not title or not title.strip():
                if files:
                    from app.tabs.upload_test_tab import generate_title_from_filename
                    title = generate_title_from_filename(files[0], min_length=10)
            
            if title:
                if not self.set_title(title):
                    logger.warning("⚠️ 제목 입력 실패 (계속 진행)")
            
            # 카테고리 설정
            category = self.config.get('category', '')
            subcategory = self.config.get('subcategory', '')
            is_adult = self.config.get('is_adult', False)
            
            if category or subcategory:
                self.set_category(category, subcategory, is_adult)
            
            # 폴더 옵션
            options = self.config.get('options', {})
            use_folder_title = options.get('use_folder_title', False)
            exclude_images = options.get('exclude_images', False)
            self.apply_folder_options(use_folder_title, exclude_images)
            
            # 파일 추가
            files = self.config.get('files', [])
            if files:
                if not self.add_files(files):
                    logger.warning("⚠️ 파일 추가 실패 (계속 진행)")
            
            # 내용 입력
            content = self.config.get('content', '')
            if content:
                self.set_description(content)
            
            # 스냅샷 이미지 추가 (파일 추가 후, 내용 입력 후)
            snapshot_path = self.config.get('snapshot_path', '')
            if snapshot_path and Path(snapshot_path).exists():
                if not self.insert_snapshot(snapshot_path):
                    logger.warning("⚠️ 스냅샷 이미지 추가 실패 (계속 진행)")
            
            # 추가 이미지 업로드 (images 리스트)
            images = self.config.get('images', [])
            if images:
                logger.info(f"📸 추가 이미지 {len(images)}개 업로드 시작")
                for img_idx, img_path in enumerate(images):
                    if os.path.exists(img_path):
                        if not self.insert_snapshot(img_path):
                            logger.warning(f"⚠️ 추가 이미지 {img_idx + 1} 업로드 실패 (계속 진행)")
                        time.sleep(0.5)
                    else:
                        logger.warning(f"⚠️ 추가 이미지 {img_idx + 1} 파일 없음: {img_path}")
            
            # 인코딩 옵션
            agree_encoding = options.get('agree_encoding', True)
            close_after = options.get('close_after_upload', False)
            self.set_encoding_options(agree_encoding, close_after)
            
            # 업로드 시작 (자료 올리기)
            if not self.start_upload():
                logger.error("❌ 자료 올리기 실패")
                return False
            
            logger.info("✅ 자료 올리기 완료")
            
            # 제출 완료 후 약간의 딜레이를 주고 앱 종료
            try:
                time.sleep(2)  # 2초 대기
                logger.info("🔄 앱 종료 중...")
                if self.app:
                    self.app.kill()
                    logger.info("✅ 앱 종료 완료")
            except Exception as e:
                logger.warning(f"⚠️ 앱 종료 실패: {e}")
            
            return True
            
        except Exception as e:
            logger.error(f"업로드 실행 중 오류: {e}")
            return False
    
    def check_result(self, timeout: int = 10) -> UploadResult:
        """업로드 결과 확인"""
        return self.wait_for_complete(timeout)
