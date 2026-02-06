# 파일명: filemong_file_uploader.py
# 파일몽 파일 첨부 로직 (모듈화 버전 - 메인 앱에서 import하여 사용)
"""
이 모듈은 파일몽 파일/폴더 선택창에서 파일을 선택하는 기능을 제공합니다.
메인 앱에서 직접 import하여 함수를 호출하거나,
명령줄에서 독립적으로 실행할 수 있습니다.

사용 예시 (모듈로 사용):
    from filemong_file_uploader import filemong_navigate_to_file
    
    # 파일몽 파일/폴더 선택창에서 파일 선택
    success = filemong_navigate_to_file(
        file_path="D:/videos/sample.mp4",
        assets_dir="assets"
    )

사용 예시 (명령줄):
    python filemong_file_uploader.py "D:/videos/sample.mp4" "assets"
"""
import sys
import os
import time
import ctypes
import logging
from pathlib import Path
from datetime import datetime
from typing import Optional, Tuple, Dict, Any

# Windows 모듈 import
try:
    import win32gui
    import win32con
    import win32api
    import win32clipboard
    HAS_WIN32 = True
except ImportError:
    HAS_WIN32 = False

# OpenCV import
try:
    import cv2
    import numpy as np
    HAS_CV2 = True
except ImportError:
    HAS_CV2 = False

# pyautogui import
try:
    import pyautogui
    HAS_PYAUTOGUI = True
except ImportError:
    HAS_PYAUTOGUI = False

# pywinauto import
try:
    from pywinauto import Application, Desktop
    HAS_PYWINAUTO = True
except ImportError:
    HAS_PYWINAUTO = False

# SendInput 구조체 정의
INPUT_KEYBOARD = 1
KEYEVENTF_KEYUP = 2
KEYEVENTF_UNICODE = 4


class KEYBDINPUT(ctypes.Structure):
    _fields_ = [
        ("wVk", ctypes.c_ushort),
        ("wScan", ctypes.c_ushort),
        ("dwFlags", ctypes.c_ulong),
        ("time", ctypes.c_ulong),
        ("dwExtraInfo", ctypes.POINTER(ctypes.c_ulong))
    ]


class INPUT(ctypes.Structure):
    class _INPUT(ctypes.Union):
        _fields_ = [("ki", KEYBDINPUT)]
    _anonymous_ = ("_input",)
    _fields_ = [
        ("type", ctypes.c_ulong),
        ("_input", _INPUT)
    ]


# 모듈 레벨 로거
_logger = None


def _setup_logging(log_dir: Optional[str] = None) -> logging.Logger:
    """로깅 설정"""
    global _logger
    
    if log_dir is None:
        log_dir = os.path.join(os.path.dirname(__file__), "logs", "filemong_uploader")
    
    os.makedirs(log_dir, exist_ok=True)
    log_file = os.path.join(log_dir, f"filemong_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log")
    
    logger = logging.getLogger("filemong_uploader")
    logger.setLevel(logging.DEBUG)
    
    # 기존 핸들러 제거
    for handler in logger.handlers[:]:
        logger.removeHandler(handler)
    
    logger.addHandler(logging.FileHandler(log_file, encoding='utf-8'))
    logger.addHandler(logging.StreamHandler())
    
    for handler in logger.handlers:
        handler.setFormatter(logging.Formatter('%(asctime)s - %(levelname)s - %(message)s'))
    
    _logger = logger
    return logger


def _get_logger() -> logging.Logger:
    """로거 반환"""
    global _logger
    if _logger is None:
        _logger = _setup_logging()
    return _logger


def _decompose_hangul(char: str) -> list:
    """한글 완성형 문자를 자모 단위로 분해"""
    if not char:
        return []
    
    # 한글 완성형 범위: 가(0xAC00) ~ 힣(0xD7A3)
    code = ord(char)
    if 0xAC00 <= code <= 0xD7A3:
        # 한글 자모 분해
        base = code - 0xAC00
        초성 = base // (21 * 28)
        중성 = (base % (21 * 28)) // 28
        종성 = base % 28
        
        초성_리스트 = ['ㄱ', 'ㄲ', 'ㄴ', 'ㄷ', 'ㄸ', 'ㄹ', 'ㅁ', 'ㅂ', 'ㅃ', 'ㅅ', 'ㅆ', 'ㅇ', 'ㅈ', 'ㅉ', 'ㅊ', 'ㅋ', 'ㅌ', 'ㅍ', 'ㅎ']
        중성_리스트 = ['ㅏ', 'ㅐ', 'ㅑ', 'ㅒ', 'ㅓ', 'ㅔ', 'ㅕ', 'ㅖ', 'ㅗ', 'ㅘ', 'ㅙ', 'ㅚ', 'ㅛ', 'ㅜ', 'ㅝ', 'ㅞ', 'ㅟ', 'ㅠ', 'ㅡ', 'ㅢ', 'ㅣ']
        종성_리스트 = ['', 'ㄱ', 'ㄲ', 'ㄳ', 'ㄴ', 'ㄵ', 'ㄶ', 'ㄷ', 'ㄹ', 'ㄺ', 'ㄻ', 'ㄼ', 'ㄽ', 'ㄾ', 'ㄿ', 'ㅀ', 'ㅁ', 'ㅂ', 'ㅄ', 'ㅅ', 'ㅆ', 'ㅇ', 'ㅈ', 'ㅊ', 'ㅋ', 'ㅌ', 'ㅍ', 'ㅎ']
        
        result = [초성_리스트[초성], 중성_리스트[중성]]
        if 종성 > 0:
            result.append(종성_리스트[종성])
        
        return result
    else:
        # 한글이 아니면 그대로 반환
        return [char]


def _send_unicode_char(char: str, hwnd: Optional[int] = None) -> bool:
    """유니코드 문자 입력 (여러 방법 시도) - 포커스 강제 확인"""
    if not HAS_WIN32:
        return False
    
    logger = _get_logger()
    code = ord(char)
    char_repr = repr(char) if char.isprintable() else f"\\u{code:04x}"
    logger.debug(f"_send_unicode_char: 문자 입력 시도: {char_repr} (코드: {code}, hwnd: {hwnd})")
    
    # 포커스 강제 확인 및 재설정
    if hwnd:
        try:
            current_fg = win32gui.GetForegroundWindow()
            if current_fg != hwnd:
                logger.warning(f"_send_unicode_char: 포커스가 다른 창에 있음 (현재: {current_fg}, 대상: {hwnd}), 재설정")
                _bring_to_front(hwnd, retry=3)
                time.sleep(0.2)
                # 재확인
                current_fg = win32gui.GetForegroundWindow()
                if current_fg != hwnd:
                    logger.error(f"_send_unicode_char: 포커스 재설정 실패, 입력 중단")
                    return False
        except Exception as e:
            logger.warning(f"_send_unicode_char: 포커스 확인 중 오류: {e}")
    
    # 방법 1: SendMessage WM_CHAR 사용 (가장 안정적) - ListView에도 직접 전송
    if hwnd:
        try:
            # Edit 컨트롤 찾기
            edit_hwnd = None
            listview_hwnd = None
            
            def find_control(child_hwnd, _):
                nonlocal edit_hwnd, listview_hwnd
                class_name = win32gui.GetClassName(child_hwnd)
                if class_name == "Edit":
                    edit_hwnd = child_hwnd
                    return False
                elif class_name == "SysListView32":  # 파일 탐색기 리스트뷰
                    listview_hwnd = child_hwnd
                return True
            
            win32gui.EnumChildWindows(hwnd, find_control, None)
            
            # Edit 컨트롤이 있으면 우선 사용
            if edit_hwnd:
                logger.debug(f"_send_unicode_char: Edit 컨트롤 찾음: {edit_hwnd}")
                # 포커스 설정
                try:
                    win32gui.SetFocus(edit_hwnd)
                except:
                    pass
                # WM_CHAR 메시지 전송
                win32api.SendMessage(edit_hwnd, win32con.WM_CHAR, code, 0)
                logger.debug(f"_send_unicode_char: WM_CHAR 전송 완료: {char_repr}")
                time.sleep(0.05)
                return True
            # ListView가 있으면 직접 전송
            elif listview_hwnd:
                logger.debug(f"_send_unicode_char: ListView 찾음: {listview_hwnd}, 직접 입력 시도")
                # 포커스 설정
                try:
                    win32gui.SetFocus(listview_hwnd)
                except:
                    pass
                # WM_CHAR 메시지 전송
                win32api.SendMessage(listview_hwnd, win32con.WM_CHAR, code, 0)
                logger.debug(f"_send_unicode_char: WM_CHAR 전송 완료 (ListView): {char_repr}")
                time.sleep(0.05)
                return True
            else:
                logger.debug(f"_send_unicode_char: Edit/ListView 컨트롤을 찾을 수 없음, 창에 직접 전송 시도")
                # 창에 직접 전송
                try:
                    win32gui.SetFocus(hwnd)
                    win32api.SendMessage(hwnd, win32con.WM_CHAR, code, 0)
                    logger.debug(f"_send_unicode_char: WM_CHAR 전송 완료 (창 직접): {char_repr}")
                    time.sleep(0.05)
                    return True
                except Exception as e2:
                    logger.warning(f"_send_unicode_char: 창 직접 전송 실패: {e2}")
        except Exception as e:
            logger.warning(f"_send_unicode_char: SendMessage WM_CHAR 실패: {char_repr} - {e}")
    
    # 방법 2: SendInput (유니코드) - 포커스 확인 후 사용
    if hwnd:
        try:
            current_fg = win32gui.GetForegroundWindow()
            if current_fg != hwnd:
                logger.error(f"_send_unicode_char: SendInput 사용 전 포커스 확인 실패, SendInput 사용 안 함")
                return False
        except:
            pass
    
    try:
        logger.debug(f"_send_unicode_char: SendInput 방식 시도 (Unicode: U+{code:04X})")
        user32 = ctypes.windll.user32
        
        extra_info = ctypes.c_ulong(0)
        extra_ptr = ctypes.pointer(extra_info)
        
        ki = KEYBDINPUT()
        ki.wVk = 0
        ki.wScan = code
        ki.dwFlags = KEYEVENTF_UNICODE
        ki.time = 0
        ki.dwExtraInfo = extra_ptr
        
        inp = INPUT()
        inp.type = INPUT_KEYBOARD
        inp.ki = ki
        
        result1 = user32.SendInput(1, ctypes.byref(inp), ctypes.sizeof(INPUT))
        time.sleep(0.01)  # 0.05 -> 0.01로 단축 (더 빠른 입력)
        
        ki_up = KEYBDINPUT()
        ki_up.wVk = 0
        ki_up.wScan = code
        ki_up.dwFlags = KEYEVENTF_UNICODE | KEYEVENTF_KEYUP
        ki_up.time = 0
        ki_up.dwExtraInfo = extra_ptr
        
        inp_up = INPUT()
        inp_up.type = INPUT_KEYBOARD
        inp_up.ki = ki_up
        
        result2 = user32.SendInput(1, ctypes.byref(inp_up), ctypes.sizeof(INPUT))
        time.sleep(0.01)  # 0.05 -> 0.01로 단축
        
        if result1 > 0 and result2 > 0:
            logger.debug(f"_send_unicode_char: ✅ SendInput 성공: '{char}' (U+{code:04X}, result1={result1}, result2={result2})")
            return True
        else:
            logger.warning(f"_send_unicode_char: ❌ SendInput 실패 (result1={result1}, result2={result2}, 문자='{char}', U+{code:04X})")
    except Exception as e:
        logger.warning(f"_send_unicode_char: SendInput 시도 중 오류: {e} (문자='{char}', U+{code:04X})")
    
    logger.warning(f"_send_unicode_char: 모든 방법 실패: '{char}' (U+{code:04X})")
    return False


def _find_file_dialog(timeout: int = 10) -> Optional[int]:
    """파일/폴더 선택창 찾기"""
    if not HAS_WIN32:
        return None
    
    logger = _get_logger()
    logger.info(f"파일/폴더 선택창 찾기 시작 (timeout: {timeout}초)")
    
    end = time.time() + timeout
    while time.time() < end:
        try:
            if HAS_PYWINAUTO:
                wins = Desktop(backend="win32").windows()
                for w in wins:
                    try:
                        title = w.window_text()
                        if "파일/폴더 선택창" in title or "파일 선택" in title or "폴더 선택" in title:
                            hwnd = w.handle
                            cls = win32gui.GetClassName(hwnd)
                            if cls == "#32770":
                                logger.info(f"파일/폴더 선택창 찾음: {title} (HWND: {hwnd})")
                                return hwnd
                    except:
                        continue
        except:
            pass
        
        result_hwnd = None
        
        def find_dialog(hwnd, _):
            nonlocal result_hwnd
            if win32gui.IsWindowVisible(hwnd):
                class_name = win32gui.GetClassName(hwnd)
                title = win32gui.GetWindowText(hwnd)
                if class_name == "#32770" and ("파일/폴더 선택창" in title or "파일 선택" in title):
                    result_hwnd = hwnd
                    return False
            return True
        
        win32gui.EnumWindows(find_dialog, None)
        if result_hwnd:
            return result_hwnd
        
        time.sleep(0.2)
    
    logger.warning("파일/폴더 선택창을 찾을 수 없음")
    return None


def _bring_to_front(hwnd: int, retry: int = 5) -> bool:
    """창을 포그라운드로 가져오기"""
    if not HAS_WIN32:
        return False
    
    for attempt in range(retry):
        try:
            win32gui.ShowWindow(hwnd, 9)  # SW_RESTORE
            time.sleep(0.1)
            win32gui.ShowWindow(hwnd, 5)  # SW_SHOW
            time.sleep(0.1)
            win32gui.SetForegroundWindow(hwnd)
            time.sleep(0.1)
            win32gui.BringWindowToTop(hwnd)
            time.sleep(0.1)
            
            try:
                win32gui.SetFocus(hwnd)
            except:
                pass
            
            if HAS_PYWINAUTO:
                try:
                    app = Application(backend="win32").connect(handle=hwnd)
                    dlg = app.window(handle=hwnd)
                    dlg.set_focus()
                    time.sleep(0.1)
                except:
                    pass
            
            if win32gui.GetForegroundWindow() == hwnd:
                time.sleep(0.3)
                return True
        except:
            pass
        time.sleep(0.3)
    
    return False


def _screenshot_region(region: Tuple[int, int, int, int]) -> Optional[np.ndarray]:
    """영역 스크린샷"""
    if not HAS_PYAUTOGUI or not HAS_CV2:
        return None
    try:
        img = pyautogui.screenshot(region=region)
        return cv2.cvtColor(np.array(img), cv2.COLOR_RGB2BGR)
    except:
        return None


def _locate_template(
    template_path: str,
    region: Tuple[int, int, int, int],
    confidence: float = 0.88
) -> Optional[Dict[str, Any]]:
    """템플릿 매칭"""
    if not HAS_CV2 or not os.path.exists(template_path):
        return None
    
    hay = _screenshot_region(region)
    if hay is None:
        return None
    
    tpl = cv2.imread(template_path, cv2.IMREAD_COLOR)
    if tpl is None:
        return None
    
    if tpl.shape[0] > hay.shape[0] or tpl.shape[1] > hay.shape[1]:
        return None
    
    try:
        res = cv2.matchTemplate(hay, tpl, cv2.TM_CCOEFF_NORMED)
        min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(res)
        
        effective_conf = max(0.4, confidence - 0.15)
        if max_val < effective_conf:
            return None
        
        h, w = tpl.shape[:2]
        abs_x = region[0] + max_loc[0] + w // 2
        abs_y = region[1] + max_loc[1] + h // 2
        
        return {
            "score": float(max_val),
            "center": (abs_x, abs_y),
            "bbox": (region[0] + max_loc[0], region[1] + max_loc[1], w, h),
        }
    except:
        return None


def _click_by_image(hwnd: int, template_path: str, confidence: float = 0.88) -> Tuple[bool, Optional[Dict]]:
    """이미지 인식으로 클릭"""
    if not HAS_WIN32 or not os.path.exists(template_path):
        return False, None
    
    l, t, r, b = win32gui.GetWindowRect(hwnd)
    region = (l, t, r - l, b - t)
    
    _bring_to_front(hwnd, retry=3)
    time.sleep(0.3)
    
    found = None
    confidence_levels = [confidence, confidence - 0.05, confidence - 0.1, 0.7, 0.65, 0.6, 0.55, 0.5, 0.45, 0.4]
    
    for conf in confidence_levels:
        found = _locate_template(template_path, region, confidence=conf)
        if found:
            break
    
    if not found:
        return False, None
    
    abs_x, abs_y = found["center"]
    
    _bring_to_front(hwnd, retry=3)
    time.sleep(0.2)
    
    try:
        win32api.SetCursorPos((abs_x, abs_y))
        time.sleep(0.05)
        win32api.mouse_event(win32con.MOUSEEVENTF_LEFTDOWN, 0, 0, 0, 0)
        time.sleep(0.05)
        win32api.mouse_event(win32con.MOUSEEVENTF_LEFTUP, 0, 0, 0, 0)
        time.sleep(0.2)
        return True, found
    except:
        return False, None


def _click_center(hwnd: int) -> bool:
    """창 가운데 클릭"""
    if not HAS_WIN32:
        return False
    
    # 창 유효성 검사
    try:
        if not win32gui.IsWindow(hwnd):
            logger = _get_logger()
            logger.warning(f"_click_center: 창 핸들이 유효하지 않음: {hwnd}")
            return False
    except:
        return False
    
    try:
        l, t, r, b = win32gui.GetWindowRect(hwnd)
        center_x = (l + r) // 2
        center_y = (t + b) // 2
        
        win32api.SetCursorPos((center_x, center_y))
        time.sleep(0.05)
        win32api.mouse_event(win32con.MOUSEEVENTF_LEFTDOWN, 0, 0, 0, 0)
        time.sleep(0.05)
        win32api.mouse_event(win32con.MOUSEEVENTF_LEFTUP, 0, 0, 0, 0)
        time.sleep(0.2)
        return True
    except Exception as e:
        logger = _get_logger()
        logger.warning(f"_click_center: 오류 발생: {e}")
        return False


# ============================================================================
# 공개 API 함수 (메인 앱에서 직접 호출)
# ============================================================================

def filemong_navigate_to_file(
    file_path: str,
    assets_dir: str,
    log_dir: Optional[str] = None
) -> bool:
    """
    파일몽 파일/폴더 선택창에서 파일 선택
    
    Args:
        file_path: 선택할 파일 경로
        assets_dir: 템플릿 이미지(filemong1~4.png)가 있는 디렉토리
        log_dir: 로그 디렉토리 (None이면 기본 위치 사용)
    
    Returns:
        bool: 성공 여부
    """
    if not HAS_WIN32:
        return False
    
    logger = _setup_logging(log_dir)
    logger.info("=" * 80)
    logger.info(f"[파일몽 파일 선택] ========== 파일 경로 네비게이션 시작 ==========")
    logger.info(f"[파일몽 파일 선택] 입력 파일 경로: {file_path}")
    logger.info(f"[파일몽 파일 선택] assets 디렉토리: {assets_dir}")
    logger.info(f"[파일몽 파일 선택] 로그 디렉토리: {log_dir}")
    
    # 경로 파싱
    abs_path = os.path.abspath(file_path)
    logger.info(f"[파일몽 파일 선택] 절대 경로 변환: {abs_path}")
    
    drive, path = os.path.splitdrive(abs_path)
    logger.info(f"[파일몽 파일 선택] 경로 분석: drive={drive}, path={path}")
    
    if drive:
        path_parts = [drive] + [p for p in os.path.normpath(path).split(os.sep) if p]
    else:
        path_parts = [p for p in os.path.normpath(abs_path).split(os.sep) if p]
    
    logger.info(f"[파일몽 파일 선택] 경로 분해 결과: {path_parts}")
    logger.info(f"[파일몽 파일 선택] 경로 구성 요소 수: {len(path_parts)}개")
    
    # 파일/폴더 선택창 찾기
    logger.info("[파일몽 파일 선택] ========== 1단계: 파일/폴더 선택창 찾기 ==========")
    logger.info("[파일몽 파일 선택] 파일/폴더 선택창 검색 시작 (timeout: 10초)...")
    hwnd = _find_file_dialog(timeout=10)
    if not hwnd:
        logger.error("[파일몽 파일 선택] ❌ 파일/폴더 선택창을 찾을 수 없습니다 (timeout: 10초)")
        logger.error("[파일몽 파일 선택] ❌ 파일 선택 실패: 선택창 미발견")
        logger.info("=" * 80)
        return False
    
    logger.info(f"[파일몽 파일 선택] ✅ 파일/폴더 선택창 발견: hwnd={hwnd}")
    
    try:
        window_title = win32gui.GetWindowText(hwnd)
        class_name = win32gui.GetClassName(hwnd)
        l, t, r, b = win32gui.GetWindowRect(hwnd)
        logger.info(f"[파일몽 파일 선택] 창 정보: 제목='{window_title}', 클래스='{class_name}', 위치=({l},{t},{r},{b})")
    except Exception as e:
        logger.warning(f"[파일몽 파일 선택] 창 정보 조회 실패: {e}")
    
    logger.info("[파일몽 파일 선택] 창 포그라운드로 가져오기 시도...")
    if not _bring_to_front(hwnd, retry=5):
        logger.warning("[파일몽 파일 선택] ⚠️ 창 포그라운드 설정 실패 (계속 진행)")
    else:
        logger.info("[파일몽 파일 선택] ✅ 창 포그라운드 설정 완료")
    
    time.sleep(0.5)
    
    # 1. "내 PC" 이미지 클릭
    logger.info("[파일몽 파일 선택] ========== 2단계: '내 PC' 이미지 클릭 ==========")
    template1 = os.path.join(assets_dir, "filemong1.png")
    template2 = os.path.join(assets_dir, "filemong2.png")
    
    logger.info(f"[파일몽 파일 선택] 템플릿 이미지 경로:")
    logger.info(f"  - filemong1.png: {template1} (존재: {os.path.exists(template1)})")
    logger.info(f"  - filemong2.png: {template2} (존재: {os.path.exists(template2)})")
    
    clicked = False
    used_template = None
    used_confidence = None
    
    for template_path, template_name in [(template1, "filemong1.png"), (template2, "filemong2.png")]:
        if os.path.exists(template_path):
            logger.info(f"[파일몽 파일 선택] '{template_name}' 이미지로 '내 PC' 버튼 검색 시작...")
            for conf in [0.85, 0.8, 0.75, 0.7, 0.65, 0.6, 0.55, 0.5, 0.45, 0.4]:
                logger.info(f"[파일몽 파일 선택]   confidence={conf:.2f}로 이미지 매칭 시도...")
                success, result = _click_by_image(hwnd, template_path, confidence=conf)
                if success:
                    logger.info(f"[파일몽 파일 선택] ✅ '내 PC' 이미지 클릭 성공: {template_name}, confidence={conf}")
                    clicked = True
                    used_template = template_name
                    used_confidence = conf
                    break
            if clicked:
                break
        else:
            logger.warning(f"[파일몽 파일 선택] ⚠️ 템플릿 이미지 없음: {template_name}")
    
    if not clicked:
        logger.error("[파일몽 파일 선택] ❌ '내 PC' 이미지 클릭 실패 (모든 템플릿 및 confidence 시도 실패)")
        logger.error("[파일몽 파일 선택] ❌ 파일 선택 실패: '내 PC' 버튼 클릭 실패")
        logger.info("=" * 80)
        return False
    
    logger.info(f"[파일몽 파일 선택] ✅ '내 PC' 버튼 클릭 완료 (템플릿: {used_template}, confidence: {used_confidence})")
    
    time.sleep(4.0)  # 3.0 -> 4.0초로 증가 (내 PC 클릭 후 안정화 대기)
    
    # 2. Tab 4번 누르기
    logger.info("[파일몽 파일 선택] ========== 3단계: Tab 키 입력 (4번) ==========")
    logger.info("[파일몽 키보드 입력] ========== Tab 키 입력 시작 (4번) ==========")
    for tab_idx in range(4):
        logger.info(f"[파일몽 키보드 입력] ⌨️ Tab 키 입력 {tab_idx+1}/4 시작")
        win32api.keybd_event(win32con.VK_TAB, 0, 0, 0)
        time.sleep(0.1)  # 0.08 -> 0.1초로 증가
        win32api.keybd_event(win32con.VK_TAB, 0, win32con.KEYEVENTF_KEYUP, 0)
        logger.info(f"[파일몽 키보드 입력]   ✅ Tab {tab_idx+1}/4 입력 완료")
        logger.info(f"[파일몽 키보드 입력]   ⏳ 0.8초 대기 중... (다음 Tab까지)")
        time.sleep(0.8)  # 0.7 -> 0.8초로 증가
    logger.info("[파일몽 키보드 입력] ✅ Tab 키 4번 입력 완료")
    logger.info("[파일몽 키보드 입력] ⏳ Tab 입력 후 안정화 대기 중... (1.5초)")
    time.sleep(1.5)  # 1.0 -> 1.5초로 증가
    
    # 3. 드라이브 선택
    logger.info("[파일몽 키보드 입력] ========== 드라이브 선택 시작 ==========")
    if path_parts:
        drive_letter = path_parts[0].replace(":", "").upper()
        # C: 6번, D: 7번, E: 8번, F: 8번 (E와 동일)
        drive_map = {"C": 6, "D": 7, "E": 8, "F": 8}
        
        if drive_letter in drive_map:
            down_count = drive_map[drive_letter]
            logger.info(f"[파일몽 키보드 입력] 드라이브 선택: {drive_letter}: (Arrow Down {down_count}번, Enter)")
            logger.info(f"[파일몽 키보드 입력] 드라이브 맵: {drive_map}")
            
            # Arrow Down 키 입력
            logger.info(f"[파일몽 키보드 입력] ========== Arrow Down 키 입력 시작 ==========")
            for down_idx in range(down_count):
                logger.info(f"[파일몽 키보드 입력]   ⌨️ Arrow Down 입력 {down_idx+1}/{down_count} 시작")
                win32api.keybd_event(win32con.VK_DOWN, 0, 0, 0)
                time.sleep(0.1)  # 0.08 -> 0.1초로 증가
                win32api.keybd_event(win32con.VK_DOWN, 0, win32con.KEYEVENTF_KEYUP, 0)
                logger.info(f"[파일몽 키보드 입력]   ✅ Arrow Down {down_idx+1}/{down_count} 입력 완료")
                logger.info(f"[파일몽 키보드 입력]   ⏳ 0.8초 대기 중... (다음 Arrow Down까지)")
                time.sleep(0.8)  # 0.7 -> 0.8초로 증가
            
            logger.info(f"[파일몽 키보드 입력] ✅ Arrow Down {down_count}번 입력 완료")
            logger.info(f"[파일몽 키보드 입력] ⏳ Arrow Down 입력 후 안정화 대기 중... (1.5초)")
            time.sleep(1.5)  # 1.0 -> 1.5초로 증가
            
            # Enter 키 입력
            logger.info(f"[파일몽 키보드 입력] ========== Enter 키 입력 (드라이브 {drive_letter} 선택 확인) ==========")
            logger.info(f"[파일몽 키보드 입력] ⌨️ Enter 키 입력 시작")
            win32api.keybd_event(0x0D, 0, 0, 0)
            time.sleep(0.1)  # 0.08 -> 0.1초로 증가
            win32api.keybd_event(0x0D, 0, win32con.KEYEVENTF_KEYUP, 0)
            logger.info(f"[파일몽 키보드 입력] ✅ Enter 키 입력 완료")
            logger.info(f"[파일몽 키보드 입력] ⏳ 드라이브 {drive_letter} 진입 대기 중... (6.0초) - 드라이브 내용이 로드될 시간")
            time.sleep(6.0)  # 5.0 -> 6.0초로 증가
            logger.info(f"[파일몽 키보드 입력] ✅ 드라이브 {drive_letter} 선택 완료")
        else:
            logger.warning(f"[파일몽 키보드 입력] ⚠️ 지원하지 않는 드라이브: {drive_letter} (지원: C, D, E, F)")
    
    # 4. 폴더 경로 따라가기
    logger.info("[파일몽 파일 선택] ========== 4단계: 폴더 경로 따라가기 ==========")
    template3 = os.path.join(assets_dir, "filemong3.png")
    template4 = os.path.join(assets_dir, "filemong4.png")
    
    logger.info(f"[파일몽 파일 선택] 폴더 탐색용 템플릿:")
    logger.info(f"  - filemong3.png: {template3} (존재: {os.path.exists(template3)})")
    logger.info(f"  - filemong4.png: {template4} (존재: {os.path.exists(template4)})")
    
    is_file = os.path.isfile(file_path)
    if is_file:
        folder_parts = path_parts[1:-1]
        file_name = path_parts[-1]
        logger.info(f"[파일몽 파일 선택] 파일 타입 확인: 파일 (마지막 요소는 파일명)")
        logger.info(f"[파일몽 파일 선택] 탐색할 폴더 수: {len(folder_parts)}개, 파일명: '{file_name}'")
    else:
        folder_parts = path_parts[1:]
        file_name = None
        logger.info(f"[파일몽 파일 선택] 파일 타입 확인: 폴더 (마지막 요소도 폴더)")
        logger.info(f"[파일몽 파일 선택] 탐색할 폴더 수: {len(folder_parts)}개")
    
    logger.info(f"[파일몽 파일 선택] 폴더 경로 구조: {' > '.join(folder_parts) if folder_parts else '(없음)'}")
    
    if not folder_parts:
        logger.info("[파일몽 파일 선택] 탐색할 폴더가 없습니다 (드라이브 루트에 파일이 있음)")
    else:
        logger.info(f"[파일몽 파일 선택] 총 {len(folder_parts)}개 폴더를 순차적으로 탐색합니다")
    
    for idx, folder_name in enumerate(folder_parts):
        logger.info(f"폴더 진입 시도 [{idx+1}/{len(folder_parts)}]: {folder_name}")
        
        _bring_to_front(hwnd, retry=5)
        time.sleep(0.5)
        
        # 창 유효성 재확인
        try:
            if not win32gui.IsWindow(hwnd):
                logger.warning(f"폴더 [{idx+1}] 처리 중 창이 닫힘: {folder_name}")
                return False
        except:
            return False
        
        logger.info(f"[파일몽 폴더 탐색] 창 중앙 클릭 중...")
        _click_center(hwnd)
        logger.info(f"[파일몽 폴더 탐색] ✅ 창 중앙 클릭 완료")
        time.sleep(1.0)
        
        
        # 포커싱 설정 (강제) - 예전 코드 방식
        _bring_to_front(hwnd, retry=5)
        time.sleep(0.3)
        
        # 포커스 재확인
        current_fg = win32gui.GetForegroundWindow()
        if current_fg != hwnd:
            logger.warning(f"[파일몽 폴더 탐색] 포커스 확인 실패 (현재: {current_fg}, 대상: {hwnd}), 재시도")
            _bring_to_front(hwnd, retry=5)
            time.sleep(0.3)
        
        # 가운데 클릭
        _click_center(hwnd)
        logger.info(f"[파일몽 폴더 탐색] 가운데 클릭 완료")
        time.sleep(1.0)
        
        # 포커스 재확인
        current_fg = win32gui.GetForegroundWindow()
        if current_fg != hwnd:
            logger.warning(f"[파일몽 폴더 탐색] 클릭 후 포커스 확인 실패, 재설정")
            _bring_to_front(hwnd, retry=3)
            time.sleep(0.2)
        
        # 아래 방향키로 한번 더 포커싱 잡기
        logger.info(f"[파일몽 폴더 탐색] Arrow Down 키 입력 (포커스 확보)")
        win32api.keybd_event(win32con.VK_DOWN, 0, 0, 0)
        time.sleep(0.05)
        win32api.keybd_event(win32con.VK_DOWN, 0, win32con.KEYEVENTF_KEYUP, 0)
        time.sleep(0.3)
        
        # 포커스 최종 확인
        current_fg = win32gui.GetForegroundWindow()
        if current_fg != hwnd:
            logger.error(f"[파일몽 폴더 탐색] 방향키 후 포커스 확인 실패 (현재: {current_fg}, 대상: {hwnd})")
            _bring_to_front(hwnd, retry=3)
            time.sleep(0.3)
        
        # 폴더명 입력 (모든 문자를 한글자씩 직접 입력 - 한글/특수문자/공백 모두 지원)
        logger.info(f"[파일몽 폴더 탐색] 폴더명 타이핑 시작: '{folder_name}' (길이: {len(folder_name)})")
        for char_idx, char in enumerate(folder_name):
            logger.debug(f"[파일몽 폴더 탐색] 문자 [{char_idx+1}/{len(folder_name)}] 입력 시작: {repr(char)}")
            success = _send_unicode_char(char, hwnd)
            if not success:
                logger.warning(f"[파일몽 폴더 탐색] 문자 입력 실패: {repr(char)}")
        
        logger.info(f"[파일몽 폴더 탐색] 폴더명 타이핑 완료: '{folder_name}'")
        time.sleep(0.5)  # 입력 완료 후 대기 시간
        
        # 타이핑 완료 후 이미지 서치로 폴더 찾아서 진입
        logger.info(f"[파일몽 폴더 탐색] 이미지 서치 시작 (filemong3.png)")
        l, t, r, b = win32gui.GetWindowRect(hwnd)
        region = (l, t, r - l, b - t)
        
        found_folder = None
        for attempt in range(5):  # 최대 5번 시도
            found_folder = _locate_template(template3, region, confidence=0.85)
            if found_folder:
                break
            logger.debug(f"[파일몽 폴더 탐색] 폴더 이미지 찾기 시도 {attempt+1}/5")
            time.sleep(0.5)
        
        if found_folder:
            folder_x, folder_y = found_folder["center"]
            logger.info(f"[파일몽 폴더 탐색] ========== 폴더 클릭 시작 ==========")
            logger.info(f"[파일몽 폴더 탐색] 🖱️ 폴더 클릭 위치: ({folder_x}, {folder_y})")
            
            # 포커스 재확인 후 클릭
            logger.info(f"[파일몽 폴더 탐색]   창 포커스 재확인 중...")
            _bring_to_front(hwnd, retry=3)
            logger.info(f"[파일몽 폴더 탐색]   ✅ 창 포커스 재확인 완료")
            time.sleep(0.5)  # 0.3 -> 0.5로 증가
            
            logger.info(f"[파일몽 폴더 탐색]   🖱️ 마우스 커서 이동 중: ({folder_x}, {folder_y})")
            win32api.SetCursorPos((folder_x, folder_y))
            logger.info(f"[파일몽 폴더 탐색]   ✅ 마우스 커서 이동 완료")
            time.sleep(0.5)  # 0.3 -> 0.5로 증가
            
            # 더블클릭
            logger.info(f"[파일몽 폴더 탐색]   🖱️ 더블클릭 시작 (폴더 진입)")
            for click_num in range(2):
                logger.info(f"[파일몽 폴더 탐색]     클릭 {click_num+1}/2: 마우스 왼쪽 버튼 DOWN")
                win32api.mouse_event(win32con.MOUSEEVENTF_LEFTDOWN, 0, 0, 0, 0)
                time.sleep(0.15)  # 0.1 -> 0.15로 증가
                logger.info(f"[파일몽 폴더 탐색]     클릭 {click_num+1}/2: 마우스 왼쪽 버튼 UP")
                win32api.mouse_event(win32con.MOUSEEVENTF_LEFTUP, 0, 0, 0, 0)
                time.sleep(0.3)  # 0.2 -> 0.3으로 증가
            logger.info(f"[파일몽 폴더 탐색]   ✅ 더블클릭 완료")
            logger.info(f"[파일몽 폴더 탐색]   ⏳ 폴더 진입 대기 중... (7.0초) - 폴더 내용이 로드될 시간")
            time.sleep(7.0)  # 5.0 -> 7.0초로 증가 (더 천천히)
            logger.info(f"[파일몽 폴더 탐색] ✅ 폴더 진입 완료: '{folder_name}'")
        else:
            logger.warning(f"폴더 이미지를 찾을 수 없음: {folder_name}")
            # 폴더를 찾지 못했어도 계속 진행 (다음 폴더 시도)
            time.sleep(2.0)
    
    # 파일명 입력
    logger.info("[파일몽 파일 선택] ========== 5단계: 파일명 입력 ==========")
    if file_name:
        logger.info(f"[파일몽 파일 선택] 파일 선택 모드: 파일명 입력")
        logger.info(f"[파일몽 키보드 입력] 파일명: '{file_name}' (전체 길이: {len(file_name)} 문자)")
        
        _bring_to_front(hwnd, retry=5)
        time.sleep(0.3)
        
        _click_center(hwnd)
        time.sleep(1.0)
        
        # Arrow Down 키 입력 (파일 목록에서 첫 번째 항목으로 이동)
        logger.info(f"[파일몽 키보드 입력] Arrow Down 키 입력 (파일 목록 첫 항목으로 이동)")
        win32api.keybd_event(win32con.VK_DOWN, 0, 0, 0)
        time.sleep(0.05)
        win32api.keybd_event(win32con.VK_DOWN, 0, win32con.KEYEVENTF_KEYUP, 0)
        logger.info(f"[파일몽 키보드 입력] ✅ Arrow Down 입력 완료")
        time.sleep(0.3)
        
        # 파일명이 너무 길면 10글자까지만 입력
        file_name_to_type = file_name[:10] if len(file_name) > 10 else file_name
        if len(file_name) > 10:
            logger.info(f"[파일몽 파일 선택] 파일명이 길어서 10글자만 입력: '{file_name_to_type}' (원본: '{file_name}')")
        
        # 파일명 입력 (모든 문자를 한글자씩 직접 입력 - 한글/특수문자/공백 모두 지원)
        logger.info(f"[파일몽 파일 선택] 파일명 타이핑 시작: '{file_name_to_type}' (길이: {len(file_name_to_type)})")
        for char_idx, char in enumerate(file_name_to_type):
            logger.debug(f"[파일몽 파일 선택] 문자 [{char_idx+1}/{len(file_name_to_type)}] 입력 시작: {repr(char)}")
            success = _send_unicode_char(char, hwnd)
            if not success:
                logger.warning(f"[파일몽 파일 선택] 문자 입력 실패: {repr(char)}")
        
        logger.info(f"[파일몽 파일 선택] 파일명 타이핑 완료: '{file_name_to_type}'")
        time.sleep(0.5)  # 입력 완료 후 대기 시간
    else:
        logger.info("[파일몽 파일 선택] 폴더 선택 모드: 파일명 입력 없음")
    
    # "선택" 버튼 클릭
    logger.info("[파일몽 파일 선택] ========== 6단계: '선택' 버튼 클릭 ==========")
    logger.info("[파일몽 파일 선택] 🔍 '선택' 버튼 이미지 서칭 시작...")
    logger.info("[파일몽 파일 선택] 🔍 이미지 템플릿: filemong4.png")
    
    l, t, r, b = win32gui.GetWindowRect(hwnd)
    region = (l, t, r - l, b - t)
    logger.info(f"[파일몽 파일 선택] 📐 검색 영역: 위치=({l},{t}), 크기=({r-l}x{b-t})")
    
    found_button = None
    confidence_levels_button = [0.85, 0.8, 0.75, 0.7, 0.65, 0.6, 0.55, 0.5, 0.45, 0.4]
    
    for attempt in range(5):
        logger.info(f"[파일몽 파일 선택]   📸 '선택' 버튼 이미지 서칭 시도 {attempt+1}/5")
        for conf_idx, conf in enumerate(confidence_levels_button, 1):
            logger.info(f"[파일몽 파일 선택]     🔍 이미지 매칭 시도 {conf_idx}/{len(confidence_levels_button)}: confidence={conf:.2f}")
            found_button = _locate_template(template4, region, confidence=conf)
            if found_button:
                center = found_button.get('center', 'N/A')
                score = found_button.get('score', 'N/A')
                logger.info(f"[파일몽 파일 선택]     ✅ '선택' 버튼 이미지 발견!")
                logger.info(f"[파일몽 파일 선택]     📍 발견 정보:")
                logger.info(f"[파일몽 파일 선택]       - confidence: {conf:.2f}")
                logger.info(f"[파일몽 파일 선택]       - 매칭 점수: {score:.3f}")
                logger.info(f"[파일몽 파일 선택]       - 발견 위치: {center}")
                break
            else:
                logger.info(f"[파일몽 파일 선택]     ❌ confidence {conf:.2f}에서 '선택' 버튼을 찾지 못함")
        
        if found_button:
            break
        
        if attempt < 4:
            logger.info(f"[파일몽 파일 선택]   ⏳ 다음 시도를 위해 포커스 재확인 중...")
            _bring_to_front(hwnd, retry=2)
            time.sleep(0.5)
    
    if found_button:
        button_x, button_y = found_button["center"]
        logger.info(f"[파일몽 파일 선택] ========== '선택' 버튼 클릭 시작 ==========")
        logger.info(f"[파일몽 파일 선택] 🖱️ '선택' 버튼 클릭 위치: ({button_x}, {button_y})")
        
        logger.info(f"[파일몽 파일 선택]   창 포커스 재확인 중...")
        _bring_to_front(hwnd, retry=2)
        logger.info(f"[파일몽 파일 선택]   ✅ 창 포커스 재확인 완료")
        time.sleep(0.3)
        
        logger.info(f"[파일몽 파일 선택]   🖱️ 마우스 커서 이동 중: ({button_x}, {button_y})")
        win32api.SetCursorPos((button_x, button_y))
        logger.info(f"[파일몽 파일 선택]   ✅ 마우스 커서 이동 완료")
        time.sleep(0.5)  # 0.2 -> 0.5로 증가
        
        logger.info(f"[파일몽 파일 선택]   🖱️ 마우스 왼쪽 버튼 클릭 시작")
        logger.info(f"[파일몽 파일 선택]     클릭: 마우스 왼쪽 버튼 DOWN")
        win32api.mouse_event(win32con.MOUSEEVENTF_LEFTDOWN, 0, 0, 0, 0)
        time.sleep(0.15)  # 0.1 -> 0.15로 증가
        logger.info(f"[파일몽 파일 선택]     클릭: 마우스 왼쪽 버튼 UP")
        win32api.mouse_event(win32con.MOUSEEVENTF_LEFTUP, 0, 0, 0, 0)
        logger.info(f"[파일몽 파일 선택]   ✅ '선택' 버튼 클릭 완료")
        logger.info(f"[파일몽 파일 선택]   ⏳ 파일 선택 처리 대기 중... (3.0초)")
        time.sleep(3.0)  # 2.0 -> 3.0초로 증가
        
        logger.info("=" * 80)
        logger.info("[파일몽 파일 선택] ✅ 파일 선택 성공 - 전체 과정 완료")
        logger.info("=" * 80)
        return True
    else:
        logger.error("[파일몽 파일 선택] ❌ '선택' 버튼을 찾을 수 없음 (최대 5회 시도 실패)")
        logger.info("=" * 80)
        logger.error("[파일몽 파일 선택] ❌ 파일 선택 실패")
        logger.info("=" * 80)
        return False


def check_admin_privileges() -> bool:
    """관리자 권한 확인"""
    try:
        return bool(ctypes.windll.shell32.IsUserAnAdmin())
    except:
        return False


# ============================================================================
# 명령줄 인터페이스 (하위 호환성 유지)
# ============================================================================

def main():
    """메인 함수 (명령줄 실행용)"""
    import json
    
    logger = _setup_logging()
    logger.info("=" * 60)
    logger.info("파일몽 파일 업로더 시작")
    logger.info("=" * 60)
    
    # --result-file 인자 처리 (관리자 권한 실행 시)
    result_file = None
    args = sys.argv[1:]
    
    if "--result-file" in args:
        idx = args.index("--result-file")
        if idx + 1 < len(args):
            result_file = args[idx + 1]
            args = args[:idx] + args[idx + 2:]
    
    if not check_admin_privileges():
        logger.error("❌ 관리자 권한이 필요합니다!")
        if result_file:
            with open(result_file, 'w', encoding='utf-8') as f:
                json.dump({"success": False, "message": "관리자 권한 필요"}, f)
        return
    
    if len(args) < 2:
        logger.error("인자가 부족합니다")
        logger.info("사용법: python filemong_file_uploader.py <file_path> <assets_dir>")
        if result_file:
            with open(result_file, 'w', encoding='utf-8') as f:
                json.dump({"success": False, "message": "인자 부족"}, f)
        return
    
    file_path = args[0]
    assets_dir = args[1] if len(args) > 1 else "."
    
    logger.info(f"파일 경로: {file_path}")
    logger.info(f"Assets 디렉토리: {assets_dir}")
    
    result = filemong_navigate_to_file(file_path, assets_dir)
    logger.info(f"네비게이션 결과: {result}")
    
    # 결과 파일에 저장 (관리자 권한 실행 시)
    if result_file:
        try:
            with open(result_file, 'w', encoding='utf-8') as f:
                json.dump({
                    "success": result,
                    "message": "파일 선택 완료" if result else "파일 선택 실패"
                }, f)
        except:
            pass


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        import json
        # 결과 파일 찾기
        for i, arg in enumerate(sys.argv):
            if arg == "--result-file" and i + 1 < len(sys.argv):
                try:
                    with open(sys.argv[i + 1], 'w', encoding='utf-8') as f:
                        json.dump({"success": False, "message": str(e)}, f)
                except:
                    pass
                break
