# 파일명: filemong_file_uploader.py
# 파일몽 파일 첨부 로직 (관리자 권한으로 실행)
import win32gui
import win32con
import win32api
import time
import sys
import os
import ctypes
import cv2
import numpy as np
import logging
from datetime import datetime

try:
    import win32clipboard
    HAS_CLIPBOARD = True
except:
    HAS_CLIPBOARD = False

# SendInput을 위한 구조체 정의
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

def setup_logging():
    """로깅 설정"""
    log_dir = os.path.join(os.path.dirname(__file__), "logs", "filemong_uploader")
    os.makedirs(log_dir, exist_ok=True)
    
    log_file = os.path.join(log_dir, f"filemong_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log")
    
    logging.basicConfig(
        level=logging.DEBUG,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_file, encoding='utf-8'),
            logging.StreamHandler()
        ]
    )
    
    return logging.getLogger(__name__)

logger = setup_logging()

def send_unicode_char(char, hwnd=None):
    """유니코드 문자를 입력 (여러 방법 시도) - 포커스 강제 확인"""
    code = ord(char)
    char_repr = repr(char) if char.isprintable() else f"\\u{code:04x}"
    logger.debug(f"문자 입력 시도: {char_repr} (코드: {code}, hwnd: {hwnd})")
    
    # 포커스 강제 확인 및 재설정
    if hwnd:
        try:
            current_fg = win32gui.GetForegroundWindow()
            if current_fg != hwnd:
                logger.warning(f"포커스가 다른 창에 있음 (현재: {current_fg}, 대상: {hwnd}), 재설정")
                bring_to_front(hwnd, retry=3)
                time.sleep(0.2)
                # 재확인
                current_fg = win32gui.GetForegroundWindow()
                if current_fg != hwnd:
                    logger.error(f"포커스 재설정 실패, 입력 중단")
                    return False
        except Exception as e:
            logger.warning(f"포커스 확인 중 오류: {e}")
    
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
                logger.debug(f"Edit 컨트롤 찾음: {edit_hwnd}")
                # 포커스 설정
                try:
                    win32gui.SetFocus(edit_hwnd)
                except:
                    pass
                # WM_CHAR 메시지 전송
                win32api.SendMessage(edit_hwnd, win32con.WM_CHAR, code, 0)
                logger.debug(f"WM_CHAR 전송 완료: {char_repr}")
                time.sleep(0.05)  # 글자 사이 딜레이 0.05초 (빠른 입력)
                return True
            # ListView가 있으면 직접 전송
            elif listview_hwnd:
                logger.debug(f"ListView 찾음: {listview_hwnd}, 직접 입력 시도")
                # 포커스 설정
                try:
                    win32gui.SetFocus(listview_hwnd)
                except:
                    pass
                # WM_CHAR 메시지 전송
                win32api.SendMessage(listview_hwnd, win32con.WM_CHAR, code, 0)
                logger.debug(f"WM_CHAR 전송 완료 (ListView): {char_repr}")
                time.sleep(0.05)
                return True
            else:
                logger.debug("Edit/ListView 컨트롤을 찾을 수 없음, 창에 직접 전송 시도")
                # 창에 직접 전송
                try:
                    win32gui.SetFocus(hwnd)
                    win32api.SendMessage(hwnd, win32con.WM_CHAR, code, 0)
                    logger.debug(f"WM_CHAR 전송 완료 (창 직접): {char_repr}")
                    time.sleep(0.05)
                    return True
                except Exception as e2:
                    logger.warning(f"창 직접 전송 실패: {e2}")
        except Exception as e:
            logger.warning(f"SendMessage WM_CHAR 실패: {char_repr} - {e}")
    
    # 방법 2: SendInput (유니코드) - 포커스 확인 후 사용
    # SendInput은 포커스가 다른 창에 있으면 Windows 검색창으로 입력될 수 있으므로
    # 반드시 포커스 확인 후 사용
    if hwnd:
        try:
            current_fg = win32gui.GetForegroundWindow()
            if current_fg != hwnd:
                logger.error(f"SendInput 사용 전 포커스 확인 실패, SendInput 사용 안 함")
                return False
        except:
            pass
    
    try:
        user32 = ctypes.windll.user32
        kernel32 = ctypes.windll.kernel32
        
        # GetLastError 초기화
        kernel32.SetLastError(0)
        
        # dwExtraInfo를 위한 메모리 할당
        extra_info = ctypes.c_ulong(0)
        extra_ptr = ctypes.pointer(extra_info)
        
        # KEYBDINPUT 구조체 생성 (키 누름)
        ki = KEYBDINPUT()
        ki.wVk = 0
        ki.wScan = code
        ki.dwFlags = KEYEVENTF_UNICODE
        ki.time = 0
        ki.dwExtraInfo = extra_ptr
        
        # INPUT 구조체 생성 (키 누름)
        inp = INPUT()
        inp.type = INPUT_KEYBOARD
        inp.ki = ki
        
        logger.debug(f"SendInput 호출 전: 구조체 크기={ctypes.sizeof(INPUT)}, code={code}")
        result1 = user32.SendInput(1, ctypes.byref(inp), ctypes.sizeof(INPUT))
        error1 = kernel32.GetLastError()
        logger.debug(f"SendInput (키 누름) 결과: {result1}, GetLastError: {error1}")
        time.sleep(0.05)
        
        # KEYBDINPUT 구조체 생성 (키 뗌)
        ki_up = KEYBDINPUT()
        ki_up.wVk = 0
        ki_up.wScan = code
        ki_up.dwFlags = KEYEVENTF_UNICODE | KEYEVENTF_KEYUP
        ki_up.time = 0
        ki_up.dwExtraInfo = extra_ptr
        
        # INPUT 구조체 생성 (키 뗌)
        inp_up = INPUT()
        inp_up.type = INPUT_KEYBOARD
        inp_up.ki = ki_up
        
        kernel32.SetLastError(0)
        result2 = user32.SendInput(1, ctypes.byref(inp_up), ctypes.sizeof(INPUT))
        error2 = kernel32.GetLastError()
        logger.debug(f"SendInput (키 뗌) 결과: {result2}, GetLastError: {error2}")
        time.sleep(0.05)  # 글자 사이 딜레이 0.05초 (빠른 입력)
        
        if result1 > 0 and result2 > 0:
            logger.debug(f"SendInput 성공: {char_repr}")
            return True
        else:
            logger.warning(f"SendInput 실패: {char_repr} (결과: {result1}, {result2}, 오류: {error1}, {error2})")
    except Exception as e:
        logger.error(f"SendInput 예외: {char_repr} - {e}")
        import traceback
        logger.error(traceback.format_exc())
    
    # 방법 3: keybd_event (ASCII 문자만)
    if code < 128:
        try:
            logger.debug(f"keybd_event 시도: {char_repr}")
            if char.isupper():
                win32api.keybd_event(ord(char), 0, 0, 0)
            elif char.islower():
                win32api.keybd_event(ord(char.upper()), 0, 0, 0)
            else:
                win32api.keybd_event(code, 0, 0, 0)
            time.sleep(0.05)
            if char.isupper():
                win32api.keybd_event(ord(char), 0, win32con.KEYEVENTF_KEYUP, 0)
            elif char.islower():
                win32api.keybd_event(ord(char.upper()), 0, win32con.KEYEVENTF_KEYUP, 0)
            else:
                win32api.keybd_event(code, 0, win32con.KEYEVENTF_KEYUP, 0)
            time.sleep(0.05)  # 글자 사이 딜레이 0.05초 (빠른 입력)
            logger.debug(f"keybd_event 완료: {char_repr}")
            return True
        except Exception as e:
            logger.warning(f"keybd_event 실패: {char_repr} - {e}")
    
    logger.error(f"모든 입력 방법 실패: {char_repr}")
    return False

try:
    import pyautogui
    HAS_PYAUTOGUI = True
except:
    HAS_PYAUTOGUI = False

try:
    from pywinauto import Application, Desktop
    HAS_PYWINAUTO = True
except:
    HAS_PYWINAUTO = False

# DPI 인식
try:
    ctypes.windll.user32.SetProcessDPIAware()
except:
    pass

def find_file_dialog(timeout=10):
    """파일/폴더 선택창 찾기"""
    logger.info(f"파일/폴더 선택창 찾기 시작 (timeout: {timeout}초)")
    end = time.time() + timeout
    attempt = 0
    while time.time() < end:
        attempt += 1
        logger.debug(f"파일/폴더 선택창 찾기 시도 {attempt}")
        try:
            if HAS_PYWINAUTO:
                wins = Desktop(backend="win32").windows()
                for w in wins:
                    try:
                        title = w.window_text()
                        logger.debug(f"창 발견: 제목='{title}', 핸들={w.handle}")
                        if "파일/폴더 선택창" in title or "파일 선택" in title or "폴더 선택" in title:
                            hwnd = w.handle
                            cls = win32gui.GetClassName(hwnd)
                            logger.info(f"파일/폴더 선택창 찾음: 제목='{title}', 클래스={cls}, 핸들={hwnd}")
                            if cls == "#32770":
                                return hwnd
                    except:
                        continue
        except:
            pass
        
        # win32gui로도 찾기
        def find_dialog(hwnd, _):
            if win32gui.IsWindowVisible(hwnd):
                class_name = win32gui.GetClassName(hwnd)
                title = win32gui.GetWindowText(hwnd)
                if class_name == "#32770" and ("파일/폴더 선택창" in title or "파일 선택" in title or "폴더 선택" in title):
                    nonlocal result_hwnd
                    result_hwnd = hwnd
                    logger.info(f"파일/폴더 선택창 찾음 (win32gui): 제목='{title}', 클래스={class_name}, 핸들={hwnd}")
                    return False
            return True
        
        result_hwnd = None
        win32gui.EnumWindows(find_dialog, None)
        if result_hwnd:
            return result_hwnd
        
        time.sleep(0.2)
    
    logger.warning(f"파일/폴더 선택창을 찾을 수 없음 (timeout: {timeout}초)")
    return None

def bring_to_front(hwnd, retry=5):
    """창을 포그라운드로 가져오기 (강화 버전)"""
    logger.debug(f"창 포그라운드로 가져오기 시작: hwnd={hwnd}, retry={retry}")
    for attempt in range(retry):
        logger.debug(f"포그라운드 시도 {attempt+1}/{retry}")
        try:
            # 여러 방법으로 포그라운드 설정
            win32gui.ShowWindow(hwnd, 9)  # SW_RESTORE
            time.sleep(0.1)
            win32gui.ShowWindow(hwnd, 5)  # SW_SHOW
            time.sleep(0.1)
            win32gui.SetForegroundWindow(hwnd)
            time.sleep(0.1)
            win32gui.BringWindowToTop(hwnd)
            time.sleep(0.1)
            
            # 포커스 설정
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
            
            current_fg = win32gui.GetForegroundWindow()
            logger.debug(f"현재 포그라운드 창: {current_fg}, 대상: {hwnd}")
            if current_fg == hwnd:
                logger.info(f"창 포그라운드로 가져오기 성공: hwnd={hwnd}")
                # 포커스 유지를 위해 추가 대기
                time.sleep(0.3)
                return True
        except Exception as e:
            logger.warning(f"포그라운드 설정 중 오류: {e}")
        time.sleep(0.3)
    logger.warning(f"창 포그라운드로 가져오기 실패: hwnd={hwnd}")
    return False

def get_window_rect(hwnd):
    """윈도우 rect 반환"""
    l, t, r, b = win32gui.GetWindowRect(hwnd)
    return l, t, r, b

def screenshot_region(region):
    """region 스크린샷 (OpenCV BGR 형식)"""
    if not HAS_PYAUTOGUI:
        return None
    try:
        import numpy as np
        img = pyautogui.screenshot(region=region)
        return cv2.cvtColor(np.array(img), cv2.COLOR_RGB2BGR)
    except:
        return None

def locate_template_in_region(template_path, region, confidence=0.88):
    """OpenCV template matching"""
    if not os.path.exists(template_path):
        return None
    
    hay = screenshot_region(region)
    if hay is None:
        return None
    
    tpl = cv2.imread(template_path, cv2.IMREAD_COLOR)
    if tpl is None:
        return None
    
    if hay.shape[0] == 0 or hay.shape[1] == 0 or tpl.shape[0] == 0 or tpl.shape[1] == 0:
        return None
    
    if tpl.shape[0] > hay.shape[0] or tpl.shape[1] > hay.shape[1]:
        return None
    
    try:
        res = cv2.matchTemplate(hay, tpl, cv2.TM_CCOEFF_NORMED)
        min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(res)
        if max_val < confidence:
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

def click_by_image(hwnd, template_path, confidence=0.88):
    """이미지 인식으로 클릭"""
    if not os.path.exists(template_path):
        return False, None
    
    l, t, r, b = get_window_rect(hwnd)
    region = (l, t, r - l, b - t)
    
    # 포그라운드 재확인
    bring_to_front(hwnd, retry=3)
    time.sleep(0.3)
    
    # 템플릿 매칭
    found = locate_template_in_region(template_path, region, confidence=confidence)
    if not found:
        return False, None
    
    abs_x, abs_y = found["center"]
    
    # 포그라운드 재확인
    bring_to_front(hwnd, retry=3)
    time.sleep(0.2)
    
    # 클릭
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

def click_center(hwnd):
    """창 가운데 클릭"""
    l, t, r, b = get_window_rect(hwnd)
    center_x = (l + r) // 2
    center_y = (t + b) // 2
    
    try:
        win32api.SetCursorPos((center_x, center_y))
        time.sleep(0.05)
        win32api.mouse_event(win32con.MOUSEEVENTF_LEFTDOWN, 0, 0, 0, 0)
        time.sleep(0.05)
        win32api.mouse_event(win32con.MOUSEEVENTF_LEFTUP, 0, 0, 0, 0)
        time.sleep(0.2)
        return True
    except:
        return False

def navigate_to_file(file_path, assets_dir):
    """파일 경로로 네비게이션"""
    logger.info(f"파일 경로 네비게이션 시작: {file_path}")
    
    # 경로 파싱
    abs_path = os.path.abspath(file_path)
    path_parts = []
    
    # 절대 경로 분해
    drive, path = os.path.splitdrive(abs_path)
    if drive:
        path_parts = [drive] + [p for p in os.path.normpath(path).split(os.sep) if p]
    else:
        path_parts = [p for p in os.path.normpath(abs_path).split(os.sep) if p]
    
    logger.info(f"경로 분해 결과: {path_parts}")
    
    # 파일/폴더 선택창 찾기
    hwnd = find_file_dialog(timeout=10)
    if not hwnd:
        return False
    
    # 포그라운드로 가져오기
    if not bring_to_front(hwnd, retry=5):
        return False
    
    time.sleep(0.5)
    
    # 1. "내 PC" 이미지 인식 및 클릭
    template1 = os.path.join(assets_dir, "filemong1.png")
    template2 = os.path.join(assets_dir, "filemong2.png")
    
    clicked = False
    for template in [template1, template2]:
        if os.path.exists(template):
            success, result = click_by_image(hwnd, template, confidence=0.85)
            if success:
                clicked = True
                break
    
    if not clicked:
        return False
    
    time.sleep(0.5)
    
    # 2. Tab 4번 누르기 (파일 탐색 영역으로 이동)
    for _ in range(4):
        win32api.keybd_event(win32con.VK_TAB, 0, 0, 0)
        time.sleep(0.05)
        win32api.keybd_event(win32con.VK_TAB, 0, win32con.KEYEVENTF_KEYUP, 0)
        time.sleep(0.1)
    
    time.sleep(0.3)
    
    # 3. 드라이브 선택 (아래 방향키)
    if path_parts and len(path_parts) > 0:
        drive_letter = path_parts[0].replace(":", "").upper()
        
        # 드라이브 매핑: C=6, D=7 (1=다운로드, 2=문서, 3=음악, 4=동영상, 5=사진, 6=C, 7=D)
        drive_map = {"C": 6, "D": 7}
        if drive_letter in drive_map:
            down_count = drive_map[drive_letter]
            for _ in range(down_count):
                win32api.keybd_event(win32con.VK_DOWN, 0, 0, 0)
                time.sleep(0.05)
                win32api.keybd_event(win32con.VK_DOWN, 0, win32con.KEYEVENTF_KEYUP, 0)
                time.sleep(0.1)
            
            time.sleep(0.3)
            
            # Enter로 드라이브 선택
            win32api.keybd_event(0x0D, 0, 0, 0)  # VK_RETURN
            time.sleep(0.05)
            win32api.keybd_event(0x0D, 0, win32con.KEYEVENTF_KEYUP, 0)
            time.sleep(5.0)  # 드라이브 진입 후 딜레이 5초 (렉 대응)
        else:
            # 다른 드라이브는 직접 타이핑
            click_center(hwnd)
            time.sleep(2.0)  # 클릭 후 대기 시간 2초
            for char in drive_letter:
                vk_code = ord(char.upper())
                win32api.keybd_event(vk_code, 0, 0, 0)
                time.sleep(0.01)
                win32api.keybd_event(vk_code, 0, win32con.KEYEVENTF_KEYUP, 0)
                time.sleep(0.01)
            time.sleep(0.3)
            win32api.keybd_event(0x0D, 0, 0, 0)
            time.sleep(0.05)
            win32api.keybd_event(0x0D, 0, win32con.KEYEVENTF_KEYUP, 0)
            time.sleep(5.0)  # 드라이브 진입 후 딜레이 5초 (렉 대응)
    
    # 4. 폴더 경로 따라가기
    template3 = os.path.join(assets_dir, "filemong3.png")  # 선택된 폴더 이미지
    template4 = os.path.join(assets_dir, "filemong4.png")  # 선택 버튼 이미지
    
    # 파일명과 폴더 경로 분리
    is_file = os.path.isfile(file_path)
    if is_file:
        folder_parts = path_parts[1:-1]  # 드라이브와 파일명 제외
        file_name = path_parts[-1]  # 파일명
    else:
        folder_parts = path_parts[1:]  # 드라이브 제외
        file_name = None
    
    # 폴더 경로 따라가기
    for idx, folder_name in enumerate(folder_parts):
        logger.info(f"폴더 진입 시도 [{idx+1}/{len(folder_parts)}]: {folder_name}")
        
        # 포커싱 설정 (강제)
        bring_to_front(hwnd, retry=5)
        time.sleep(0.3)
        
        # 포커스 재확인
        current_fg = win32gui.GetForegroundWindow()
        if current_fg != hwnd:
            logger.warning(f"포커스 확인 실패 (현재: {current_fg}, 대상: {hwnd}), 재시도")
            bring_to_front(hwnd, retry=5)
            time.sleep(0.3)
        
        # 가운데 클릭
        click_center(hwnd)
        logger.debug("가운데 클릭 완료")
        time.sleep(1.0)  # 클릭 후 대기 시간 1초
        
        # 포커스 재확인
        current_fg = win32gui.GetForegroundWindow()
        if current_fg != hwnd:
            logger.warning(f"클릭 후 포커스 확인 실패, 재설정")
            bring_to_front(hwnd, retry=3)
            time.sleep(0.2)
        
        # 아래 방향키로 한번 더 포커싱 잡기
        win32api.keybd_event(win32con.VK_DOWN, 0, 0, 0)
        time.sleep(0.05)
        win32api.keybd_event(win32con.VK_DOWN, 0, win32con.KEYEVENTF_KEYUP, 0)
        time.sleep(0.3)  # 방향키 후 대기 시간 증가
        
        # 포커스 최종 확인
        current_fg = win32gui.GetForegroundWindow()
        if current_fg != hwnd:
            logger.error(f"방향키 후 포커스 확인 실패 (현재: {current_fg}, 대상: {hwnd})")
            bring_to_front(hwnd, retry=3)
            time.sleep(0.3)
        
        # 폴더명 입력 (모든 문자를 한글자씩 직접 입력 - 한글/특수문자/공백 모두 지원)
        logger.info(f"폴더명 타이핑 시작: '{folder_name}' (길이: {len(folder_name)})")
        for char_idx, char in enumerate(folder_name):
            logger.debug(f"문자 [{char_idx+1}/{len(folder_name)}] 입력 시작: {repr(char)}")
            
            # 모든 문자를 입력 (한글, 특수문자, 공백 모두 처리)
            success = send_unicode_char(char, hwnd)
            if not success:
                logger.warning(f"문자 입력 실패: {repr(char)}")
        
        logger.info(f"폴더명 타이핑 완료: '{folder_name}'")
        time.sleep(0.5)  # 입력 완료 후 대기 시간
        
        # 타이핑 완료 후 이미지 서치로 폴더 찾아서 진입
        logger.debug("이미지 서치 시작 (filemong3.png)")
        l, t, r, b = get_window_rect(hwnd)
        region = (l, t, r - l, b - t)
        
        found_folder = None
        for attempt in range(5):  # 최대 5번 시도
            found_folder = locate_template_in_region(template3, region, confidence=0.85)
            if found_folder:
                break
            logger.debug(f"폴더 이미지 찾기 시도 {attempt+1}/5")
            time.sleep(0.5)
        
        if found_folder:
            logger.info(f"폴더 이미지 찾음: {found_folder['center']} (점수: {found_folder['score']:.2f})")
            
            # 더블클릭으로 폴더 진입
            folder_x, folder_y = found_folder["center"]
            win32api.SetCursorPos((folder_x, folder_y))
            time.sleep(0.2)
            win32api.mouse_event(win32con.MOUSEEVENTF_LEFTDOWN, 0, 0, 0, 0)
            time.sleep(0.1)
            win32api.mouse_event(win32con.MOUSEEVENTF_LEFTUP, 0, 0, 0, 0)
            time.sleep(0.2)
            win32api.mouse_event(win32con.MOUSEEVENTF_LEFTDOWN, 0, 0, 0, 0)
            time.sleep(0.1)
            win32api.mouse_event(win32con.MOUSEEVENTF_LEFTUP, 0, 0, 0, 0)
            logger.info(f"폴더 더블클릭 완료: {folder_name}")
            time.sleep(5.0)  # 폴더 진입 후 딜레이 5초 (렉 대응)
        else:
            logger.warning(f"폴더 이미지를 찾을 수 없음: {folder_name} (filemong3.png)")
            # filemong3.png가 없으면 이미 파일이 선택된 경우
            pass
    
    # 파일명이 있으면 파일 선택
    if file_name:
        logger.info(f"파일 선택 시작: {file_name}")
        
        # 포커싱 설정 (강제)
        bring_to_front(hwnd, retry=5)
        time.sleep(0.3)
        
        # 포커스 재확인
        current_fg = win32gui.GetForegroundWindow()
        if current_fg != hwnd:
            logger.warning(f"포커스 확인 실패 (현재: {current_fg}, 대상: {hwnd}), 재시도")
            bring_to_front(hwnd, retry=5)
            time.sleep(0.3)
        
        # 가운데 클릭
        click_center(hwnd)
        logger.debug("가운데 클릭 완료")
        time.sleep(1.0)  # 클릭 후 대기 시간 1초
        
        # 포커스 재확인
        current_fg = win32gui.GetForegroundWindow()
        if current_fg != hwnd:
            logger.warning(f"클릭 후 포커스 확인 실패, 재설정")
            bring_to_front(hwnd, retry=3)
            time.sleep(0.2)
        
        # 아래 방향키로 한번 더 포커싱 잡기
        win32api.keybd_event(win32con.VK_DOWN, 0, 0, 0)
        time.sleep(0.05)
        win32api.keybd_event(win32con.VK_DOWN, 0, win32con.KEYEVENTF_KEYUP, 0)
        time.sleep(0.3)  # 방향키 후 대기 시간 증가
        
        # 포커스 최종 확인
        current_fg = win32gui.GetForegroundWindow()
        if current_fg != hwnd:
            logger.error(f"방향키 후 포커스 확인 실패 (현재: {current_fg}, 대상: {hwnd})")
            bring_to_front(hwnd, retry=3)
            time.sleep(0.3)
        
        # 파일명이 너무 길면 10글자까지만 입력
        file_name_to_type = file_name[:10] if len(file_name) > 10 else file_name
        if len(file_name) > 10:
            logger.info(f"파일명이 길어서 10글자만 입력: '{file_name_to_type}' (원본: '{file_name}')")
        
        # 파일명 입력 (모든 문자를 한글자씩 직접 입력 - 한글/특수문자/공백 모두 지원)
        logger.info(f"파일명 타이핑 시작: '{file_name_to_type}' (길이: {len(file_name_to_type)})")
        for char_idx, char in enumerate(file_name_to_type):
            logger.debug(f"문자 [{char_idx+1}/{len(file_name_to_type)}] 입력 시작: {repr(char)}")
            
            # 모든 문자를 입력 (한글, 특수문자, 공백 모두 처리)
            success = send_unicode_char(char, hwnd)
            if not success:
                logger.warning(f"문자 입력 실패: {repr(char)}")
        
        logger.info(f"파일명 타이핑 완료: '{file_name_to_type}'")
        time.sleep(0.5)  # 입력 완료 후 대기 시간
    
    # 파일 선택 완료 후 "선택" 버튼 클릭 (filemong4.png)
    logger.info("파일 선택 완료, '선택' 버튼 찾기 시작")
    l, t, r, b = get_window_rect(hwnd)
    region = (l, t, r - l, b - t)
    
    # filemong4.png로 "선택" 버튼 찾기
    found_button = None
    for attempt in range(5):  # 최대 5번 시도
        logger.debug(f"'선택' 버튼 찾기 시도 {attempt+1}/5")
        found_button = locate_template_in_region(template4, region, confidence=0.85)
        if found_button:
            logger.info(f"'선택' 버튼 찾음: {found_button['center']} (점수: {found_button['score']:.2f})")
            break
        time.sleep(0.5)
        # 포커스 재확인
        bring_to_front(hwnd, retry=2)
        time.sleep(0.3)
    
    if found_button:
        # "선택" 버튼 클릭
        button_x, button_y = found_button["center"]
        logger.info(f"'선택' 버튼 클릭: ({button_x}, {button_y})")
        
        win32api.SetCursorPos((button_x, button_y))
        time.sleep(0.2)
        win32api.mouse_event(win32con.MOUSEEVENTF_LEFTDOWN, 0, 0, 0, 0)
        time.sleep(0.1)
        win32api.mouse_event(win32con.MOUSEEVENTF_LEFTUP, 0, 0, 0, 0)
        time.sleep(2.0)  # 버튼 클릭 후 대기 (파일 선택 완료 대기)
        
        logger.info("'선택' 버튼 클릭 완료")
        
        # 파일 선택 완료 확인: 파일 선택창이 닫혔는지 확인
        try:
            time.sleep(1.0)  # 창 닫힘 대기
            current_hwnd = win32gui.GetForegroundWindow()
            current_title = win32gui.GetWindowText(current_hwnd)
            current_class = win32gui.GetClassName(current_hwnd)
            logger.info(f"파일 선택 후 현재 활성 창: 제목='{current_title}', 클래스={current_class}, 핸들={current_hwnd}")
            
            # 파일 선택창이 닫혔으면 성공
            if hwnd and current_hwnd != hwnd:
                logger.info("파일 선택창이 닫힘 - 파일 선택 완료로 판단")
                return True
            else:
                logger.warning("파일 선택창이 아직 열려있음 - 파일 선택 실패 가능성")
        except Exception as e:
            logger.warning(f"파일 선택 완료 확인 중 오류: {e}")
        
        return True
    else:
        logger.warning("'선택' 버튼을 찾을 수 없음 (filemong4.png)")
        return False

def check_admin_privileges():
    """관리자 권한 확인"""
    try:
        import ctypes
        is_admin = ctypes.windll.shell32.IsUserAnAdmin()
        logger.info(f"관리자 권한 확인: {is_admin}")
        return bool(is_admin)
    except:
        logger.warning("관리자 권한 확인 실패")
        return False

def main():
    """메인 함수"""
    logger.info("=" * 60)
    logger.info("파일몽 파일 업로더 시작")
    logger.info("=" * 60)
    
    # 관리자 권한 확인
    if not check_admin_privileges():
        logger.error("❌ 관리자 권한이 필요합니다!")
        return
    
    if len(sys.argv) < 3:
        logger.error("인자가 부족합니다")
        return
    
    # 인자 파싱
    file_path = sys.argv[1]  # 파일 경로
    assets_dir = sys.argv[2] if len(sys.argv) > 2 else "."  # assets 디렉토리
    
    logger.info(f"파일 경로: {file_path}")
    logger.info(f"Assets 디렉토리: {assets_dir}")
    
    # 파일 경로로 네비게이션
    result = navigate_to_file(file_path, assets_dir)
    logger.info(f"네비게이션 결과: {result}")

if __name__ == "__main__":
    try:
        main()
    except:
        pass

