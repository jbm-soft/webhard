# 파일명: yesfile_image_uploader.py
# 예스파일 이미지 첨부 로직 (모듈화 버전 - 메인 앱에서 import하여 사용)
"""
이 모듈은 예스파일 이미지 첨부 기능을 제공합니다.
메인 앱에서 직접 import하여 함수를 호출하거나,
명령줄에서 독립적으로 실행할 수 있습니다.

사용 예시 (모듈로 사용):
    from yesfile_image_uploader import yesfile_add_image, yesfile_register, yesfile_file_dialog
    
    # 이미지 추가 버튼 클릭 및 파일 선택
    success = yesfile_add_image(template_path="assets/yesfile_1.png", file_path="image.png", logs_dir="logs")
    
    # 등록하기 버튼 클릭
    success = yesfile_register(template_path="assets/yesfile_2.png", logs_dir="logs")
    
    # 파일 선택창에서 파일 선택
    success = yesfile_file_dialog(file_path="image.png", logs_dir="logs")

사용 예시 (명령줄):
    python yesfile_image_uploader.py add "assets/yesfile_1.png" "image.png" "logs"
    python yesfile_image_uploader.py register "assets/yesfile_2.png" "" "logs"
    python yesfile_image_uploader.py file "" "image.png" "logs"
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

# DPI 인식
try:
    ctypes.windll.user32.SetProcessDPIAware()
except:
    pass


def _get_log_file_path(logs_dir: Optional[str] = None) -> str:
    """로그 파일 경로 반환"""
    if logs_dir and os.path.exists(str(logs_dir)) and os.path.isdir(str(logs_dir)):
        return os.path.join(str(logs_dir), "yesfile_debug.log")
    return os.path.join(os.path.dirname(__file__), "yesfile_debug.log")


def _log_message(log_file_path: str, message: str):
    """로그 메시지 기록"""
    try:
        log_dir = os.path.dirname(log_file_path)
        if log_dir and not os.path.exists(log_dir):
            os.makedirs(log_dir, exist_ok=True)
        with open(log_file_path, 'a', encoding='utf-8') as f:
            f.write(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {message}\n")
    except:
        pass


def find_yesfile_image_window(timeout: int = 10) -> Optional[int]:
    """예스파일 이미지 첨부 창 찾기 (title=예스파일 - 이미지 첨부, class=#32770)"""
    if not HAS_WIN32:
        return None
    
    end = time.time() + timeout
    while time.time() < end:
        try:
            if HAS_PYWINAUTO:
                wins = Desktop(backend="win32").windows()
                for w in wins:
                    try:
                        if w.window_text() == "예스파일 - 이미지 첨부":
                            hwnd = w.handle
                            cls = win32gui.GetClassName(hwnd)
                            if cls == "#32770":
                                return hwnd
                    except:
                        continue
        except:
            pass
        time.sleep(0.2)
    return None


def bring_to_front(hwnd: int, retry: int = 5, log_file_path: Optional[str] = None) -> bool:
    """창을 포그라운드로 가져오기 (여러 방법 시도)"""
    if not HAS_WIN32:
        return False
    
    focus_success = False
    
    for attempt in range(retry):
        # 방법 1: 기본 방법
        try:
            win32gui.ShowWindow(hwnd, win32con.SW_RESTORE)
            time.sleep(0.05)
            win32gui.ShowWindow(hwnd, win32con.SW_SHOW)
            win32gui.SetForegroundWindow(hwnd)
            time.sleep(0.1)
            
            if win32gui.GetForegroundWindow() == hwnd:
                focus_success = True
                break
        except Exception as e:
            if log_file_path:
                _log_message(log_file_path, f"[bring_to_front] 방법1 실패: {e}")
        
        # 방법 2: pywinauto
        if HAS_PYWINAUTO:
            try:
                app = Application(backend="win32").connect(handle=hwnd)
                dlg = app.window(handle=hwnd)
                dlg.set_focus()
                time.sleep(0.1)
                if win32gui.GetForegroundWindow() == hwnd:
                    focus_success = True
                    break
            except Exception as e:
                if log_file_path:
                    _log_message(log_file_path, f"[bring_to_front] 방법2 실패: {e}")
        
        # 방법 3: AttachThreadInput
        try:
            user32 = ctypes.windll.user32
            current_thread = user32.GetCurrentThreadId()
            target_thread = user32.GetWindowThreadProcessId(hwnd, None)
            
            if current_thread != target_thread:
                user32.AttachThreadInput(current_thread, target_thread, True)
                time.sleep(0.05)
            
            user32.SetForegroundWindow(hwnd)
            user32.BringWindowToTop(hwnd)
            time.sleep(0.1)
            
            if current_thread != target_thread:
                user32.AttachThreadInput(current_thread, target_thread, False)
            
            if win32gui.GetForegroundWindow() == hwnd:
                focus_success = True
                break
        except Exception as e:
            if log_file_path:
                _log_message(log_file_path, f"[bring_to_front] 방법3 실패: {e}")
        
        # 방법 4: Alt 키 트릭
        try:
            user32 = ctypes.windll.user32
            user32.keybd_event(0x12, 0, 0, 0)  # Alt down
            time.sleep(0.05)
            user32.keybd_event(0x12, 0, 2, 0)  # Alt up
            time.sleep(0.1)
            win32gui.SetForegroundWindow(hwnd)
            time.sleep(0.1)
            
            if win32gui.GetForegroundWindow() == hwnd:
                focus_success = True
                break
        except Exception as e:
            if log_file_path:
                _log_message(log_file_path, f"[bring_to_front] 방법4 실패: {e}")
        
        time.sleep(0.2)
    
    if log_file_path:
        _log_message(log_file_path, f"[bring_to_front] 결과: focus_success={focus_success}")
    
    return focus_success


def screenshot_region(region: Tuple[int, int, int, int]) -> Optional[np.ndarray]:
    """영역 스크린샷 (OpenCV BGR 형식)"""
    if not HAS_PYAUTOGUI or not HAS_CV2:
        return None
    try:
        img = pyautogui.screenshot(region=region)
        return cv2.cvtColor(np.array(img), cv2.COLOR_RGB2BGR)
    except:
        return None


def _save_debug_image(
    screenshot_bgr: np.ndarray,
    click_x: int,
    click_y: int,
    template_bbox: Tuple[int, int, int, int],
    save_path: str,
    log_file_path: Optional[str] = None
) -> bool:
    """디버그 이미지 저장"""
    try:
        if not HAS_CV2:
            return False
        
        debug_img = screenshot_bgr.copy()
        
        # 템플릿 영역 표시 (빨간색 사각형)
        if template_bbox:
            x, y, w, h = template_bbox
            cv2.rectangle(debug_img, (x, y), (x + w, y + h), (0, 0, 255), 2)
        
        # 클릭 좌표 표시 (파란색 십자)
        if click_x is not None and click_y is not None:
            cv2.circle(debug_img, (click_x, click_y), 10, (255, 0, 0), 2)
            cv2.line(debug_img, (click_x - 15, click_y), (click_x + 15, click_y), (255, 0, 0), 2)
            cv2.line(debug_img, (click_x, click_y - 15), (click_x, click_y + 15), (255, 0, 0), 2)
            cv2.putText(debug_img, f"({click_x}, {click_y})", (click_x + 15, click_y - 15),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 0, 0), 1)
        
        os.makedirs(os.path.dirname(save_path), exist_ok=True)
        cv2.imwrite(str(save_path), debug_img)
        
        if log_file_path:
            _log_message(log_file_path, f"[DEBUG] 이미지 저장: {save_path}")
        return True
    except Exception as e:
        if log_file_path:
            _log_message(log_file_path, f"[DEBUG] 이미지 저장 실패: {e}")
        return False


def locate_template_in_region(
    template_path: str, 
    region: Tuple[int, int, int, int], 
    confidence: float = 0.88,
    log_file_path: Optional[str] = None,
    name: str = "",
    debug_dir: Optional[str] = None
) -> Optional[Dict[str, Any]]:
    """OpenCV 템플릿 매칭 (디버그 이미지 저장 지원)"""
    if not HAS_CV2:
        return None
    
    if not os.path.exists(template_path):
        _log_message(log_file_path or "", f"[locate_template] 템플릿 파일 없음: {template_path}")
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
        
        if log_file_path:
            _log_message(log_file_path, f"[locate_template] 매칭 결과 ({name}): max_score={max_val:.3f}, confidence={confidence:.3f}")
        
        # 등록하기 버튼인 경우 더 낮은 threshold 사용 (화면 상태에 따라 점수가 달라질 수 있음)
        if "register" in name:
            effective_confidence = max(0.2, confidence - 0.15)  # 더 관대한 threshold
        else:
            effective_confidence = max(0.3, confidence - 0.1)
        
        if max_val < effective_confidence:
            if log_file_path:
                _log_message(log_file_path, f"[locate_template] 매칭 점수 부족 ({name}): max_score={max_val:.3f}, required={effective_confidence:.3f}")
            # 디버그 이미지 저장 (실패 시에도)
            if debug_dir:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                debug_path = os.path.join(debug_dir, f"yesfile_{name}_fail_score{max_val:.3f}_{timestamp}.png")
                _save_debug_image(hay, None, None, None, debug_path, log_file_path)
            return None
        
        h, w = tpl.shape[:2]
        rel_x = max_loc[0] + w // 2
        rel_y = max_loc[1] + h // 2
        abs_x = region[0] + rel_x
        abs_y = region[1] + rel_y
        
        # 디버그 이미지 저장 (성공 시)
        if debug_dir:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            debug_path = os.path.join(debug_dir, f"yesfile_{name}_success_{timestamp}.png")
            template_bbox = (max_loc[0], max_loc[1], w, h)
            _save_debug_image(hay, rel_x, rel_y, template_bbox, debug_path, log_file_path)
        
        return {
            "score": float(max_val),
            "center": (abs_x, abs_y),
            "rel_center": (rel_x, rel_y),
            "bbox": (region[0] + max_loc[0], region[1] + max_loc[1], w, h),
            "rel_bbox": (max_loc[0], max_loc[1], w, h),
            "screenshot": hay,
        }
    except Exception as e:
        if log_file_path:
            _log_message(log_file_path, f"[locate_template] 오류 ({name}): {e}")
        return None


def click_button(
    hwnd: int, 
    template_path: str, 
    logs_dir: Optional[str] = None,
    name: str = "",
    confidence: float = 0.88,
    debug_dir: Optional[str] = None
) -> Tuple[bool, Dict[str, Any]]:
    """예스파일 버튼 클릭 (이미지 인식 + 디버그 이미지 저장)"""
    if not HAS_WIN32:
        return False, {"reason": "win32_not_available"}
    
    log_file_path = _get_log_file_path(logs_dir)
    
    # 디버그 디렉토리 설정
    if not debug_dir and logs_dir:
        debug_dir = os.path.join(logs_dir, "yesfile_debug")
    elif not debug_dir:
        debug_dir = os.path.join(os.path.dirname(__file__), "yesfile_debug")
    os.makedirs(debug_dir, exist_ok=True)
    
    if not os.path.exists(template_path):
        _log_message(log_file_path, f"[click_button] 템플릿 파일 없음: {template_path}")
        return False, {"reason": "template_file_not_exists"}
    
    l, t, r, b = win32gui.GetWindowRect(hwnd)
    _log_message(log_file_path, f"[click_button] 창 영역: left={l}, top={t}, right={r}, bottom={b}")
    
    if r <= l or b <= t:
        return False, {"reason": "invalid_window_size"}
    
    # 등록하기 버튼인 경우 전체 영역에서 탐색, 그 외는 우하단 영역만 탐색
    if name == "register":
        # 등록하기 버튼은 창 전체에서 찾기 (버튼 위치가 가변적일 수 있음)
        region = (l, t, r - l, b - t)
        _log_message(log_file_path, f"[click_button] 등록하기 버튼: 전체 창 영역에서 탐색 ({region})")
    else:
        # 우하단 영역 탐색 (이미지 추가 버튼 등)
        region_width = min(340, r - l)
        region_height = min(160, b - t)
        region_left = max(l, r - region_width)
        region_top = max(t, b - region_height)
        region = (region_left, region_top, region_width, region_height)
    
    bring_to_front(hwnd, retry=5, log_file_path=log_file_path)
    time.sleep(0.8 if name == "register" else 0.5)  # 등록하기 버튼인 경우 더 긴 대기 시간
    
    # 다양한 confidence 레벨로 시도 (등록하기 버튼은 더 낮은 threshold로 시작)
    found = None
    if name == "register":
        # 등록하기 버튼: 더 낮은 confidence로 시작 (화면 상태에 따라 매칭 점수가 달라질 수 있음)
        confidence_levels = [0.75, 0.7, 0.65, 0.6, 0.55, 0.5, 0.45, 0.4, 0.35, 0.3, 0.25, 0.2]
    else:
        confidence_levels = [confidence, confidence - 0.05, confidence - 0.1, confidence - 0.15, 0.7, 0.65, 0.6, 0.55, 0.5, 0.45, 0.4, 0.35, 0.3]
    
    for conf in confidence_levels:
        found = locate_template_in_region(template_path, region, confidence=conf, log_file_path=log_file_path, name=name, debug_dir=debug_dir)
        if found:
            _log_message(log_file_path, f"[click_button] ✅ 템플릿 발견 (confidence: {conf}, score: {found['score']:.3f})")
            break
    
    # 등록하기 버튼이 아닌 경우에만 전체 영역 재시도 (등록하기는 이미 전체 영역에서 시도함)
    if not found and name != "register":
        full_region = (l, t, r - l, b - t)
        _log_message(log_file_path, f"[click_button] 우하단 영역 탐색 실패, 전체 영역에서 재시도...")
        for conf in [0.7, 0.65, 0.6, 0.55, 0.5, 0.45, 0.4, 0.35, 0.3]:
            found = locate_template_in_region(template_path, full_region, confidence=conf, log_file_path=log_file_path, name=f"{name}_full", debug_dir=debug_dir)
            if found:
                _log_message(log_file_path, f"[click_button] ✅ 전체 영역에서 템플릿 발견 (confidence: {conf}, score: {found['score']:.3f})")
                break
    
    if not found:
        _log_message(log_file_path, f"[click_button] 템플릿 찾기 실패: {name}")
        _log_message(log_file_path, f"[click_button] 디버그: 템플릿 경로={template_path}, 영역={region}, 전체영역 시도 후 결과: 찾지 못함")
        # 디버그: 현재 화면 스크린샷 저장
        if debug_dir:
            try:
                hay = screenshot_region(region)
                if hay is not None and HAS_CV2:
                    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                    debug_path = os.path.join(debug_dir, f"yesfile_{name}_notfound_{timestamp}.png")
                    os.makedirs(os.path.dirname(debug_path), exist_ok=True)
                    cv2.imwrite(debug_path, hay)
                    _log_message(log_file_path, f"[click_button] 디버그 스크린샷 저장: {debug_path}")
            except:
                pass
        return False, {"reason": "template_not_found"}
    
    abs_x, abs_y = found["center"]
    rel_x = abs_x - l
    rel_y = abs_y - t
    
    _log_message(log_file_path, f"[click_button] 템플릿 발견 ({name}): abs=({abs_x}, {abs_y}), rel=({rel_x}, {rel_y}), score={found['score']:.3f}")
    
    bring_to_front(hwnd, retry=5, log_file_path=log_file_path)
    time.sleep(0.5)
    
    # 클릭 시도 - 여러 방법을 순차적으로 시도
    # 권한 문제가 있을 경우 pyautogui/win32api가 실패하므로 모든 방법 시도
    click_success = False
    click_method = ""
    click_methods_tried = []
    
    # pyautogui FAILSAFE 비활성화
    if HAS_PYAUTOGUI:
        try:
            pyautogui.FAILSAFE = False
            pyautogui.PAUSE = 0.1
        except:
            pass
    
    # 방법 1: SendMessage (권한 문제 없이 작동, 창에 직접 메시지 전송)
    try:
        _log_message(log_file_path, f"[click_button] 방법1: SendMessage 시도 (좌표: rel=({rel_x},{rel_y}))...")
        user32 = ctypes.windll.user32
        lparam = (rel_y & 0xFFFF) << 16 | (rel_x & 0xFFFF)
        
        # WM_LBUTTONDOWN = 0x0201, WM_LBUTTONUP = 0x0202
        user32.SendMessageW(hwnd, 0x0201, 0x0001, lparam)
        time.sleep(0.1)
        user32.SendMessageW(hwnd, 0x0202, 0x0000, lparam)
        time.sleep(1.0)  # 파일 선택창이 뜰 시간 대기
        
        # 클릭 반응 확인: 파일 선택창이 열렸는지 확인 (이미지 추가 버튼인 경우)
        if name == "add":
            file_dialog_opened = False
            for check_attempt in range(5):
                try:
                    def check_file_dialog(dialog_hwnd, _):
                        nonlocal file_dialog_opened
                        if win32gui.IsWindowVisible(dialog_hwnd):
                            class_name = win32gui.GetClassName(dialog_hwnd)
                            title = win32gui.GetWindowText(dialog_hwnd)
                            if class_name == "#32770" and ("열기" in title or "Open" in title):
                                file_dialog_opened = True
                                return False
                        return True
                    win32gui.EnumWindows(check_file_dialog, None)
                    if file_dialog_opened:
                        break
                except:
                    pass
                time.sleep(0.3)
            
            if file_dialog_opened:
                click_success = True
                click_method = "SendMessage"
                click_methods_tried.append("SendMessage")
                _log_message(log_file_path, f"[click_button] SendMessage 클릭 완료 (파일 선택창 확인됨)")
            else:
                _log_message(log_file_path, f"[click_button] SendMessage 클릭 후 파일 선택창이 열리지 않음")
                click_methods_tried.append("SendMessage(no_response)")
        elif name == "register":
            # 등록하기 버튼: 창이 닫히는지 확인 (상세 디버깅)
            _log_message(log_file_path, f"[click_button] 등록하기 버튼 클릭 후 창 닫힘 확인 시작 (SendMessage)")
            window_closed = False
            original_hwnd = hwnd
            window_states = []
            
            for check_attempt in range(8):
                try:
                    is_window_valid = win32gui.IsWindow(original_hwnd)
                    is_visible = False
                    window_title = ""
                    
                    if is_window_valid:
                        is_visible = win32gui.IsWindowVisible(original_hwnd)
                        try:
                            window_title = win32gui.GetWindowText(original_hwnd)
                        except:
                            window_title = "제목 가져오기 실패"
                    
                    state = {
                        "attempt": check_attempt + 1,
                        "is_valid": is_window_valid,
                        "is_visible": is_visible,
                        "title": window_title
                    }
                    window_states.append(state)
                    
                    _log_message(log_file_path, f"[click_button] 창 상태 확인 [{check_attempt+1}/8]: valid={is_window_valid}, visible={is_visible}, title='{window_title}'")
                    
                    if not is_window_valid:
                        window_closed = True
                        _log_message(log_file_path, f"[click_button] ✅ 창이 닫힘 확인됨 (시도 {check_attempt+1}/8)")
                        break
                except Exception as e:
                    _log_message(log_file_path, f"[click_button] 창 상태 확인 중 오류 [{check_attempt+1}/8]: {e}")
                    window_states.append({"attempt": check_attempt + 1, "error": str(e)})
                
                time.sleep(0.3)
            
            # 창 상태 디버그 이미지 저장 (마지막 상태)
            if debug_dir:
                try:
                    if HAS_CV2:
                        l, t, r, b = win32gui.GetWindowRect(original_hwnd)
                        region = (l, t, r - l, b - t)
                        hay = screenshot_region(region)
                        if hay is not None:
                            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                            debug_path = os.path.join(debug_dir, f"yesfile_register_SendMessage_state_{timestamp}.png")
                            cv2.imwrite(debug_path, hay)
                            _log_message(log_file_path, f"[click_button] 디버그 이미지 저장: {debug_path}")
                except Exception as e:
                    _log_message(log_file_path, f"[click_button] 디버그 이미지 저장 실패: {e}")
            
            if window_closed:
                click_success = True
                click_method = "SendMessage"
                click_methods_tried.append("SendMessage")
                _log_message(log_file_path, f"[click_button] ✅ SendMessage 클릭 완료 (등록하기 버튼 클릭 후 창 닫힘 확인됨)")
            else:
                _log_message(log_file_path, f"[click_button] ❌ SendMessage 클릭 후 등록하기 버튼 창이 닫히지 않음")
                _log_message(log_file_path, f"[click_button] 창 상태 요약: {window_states}")
                click_methods_tried.append("SendMessage(no_response)")
        else:
            # 기타 버튼은 반응 확인 없이 성공으로 간주
            click_success = True
            click_method = "SendMessage"
            click_methods_tried.append("SendMessage")
            _log_message(log_file_path, f"[click_button] SendMessage 클릭 완료")
    except Exception as e:
        _log_message(log_file_path, f"[click_button] SendMessage 실패: {e}")
        click_methods_tried.append(f"SendMessage(fail:{e})")
    
    # 방법 2: pyautogui (실제 마우스 클릭 - 권한 있을 때만 작동)
    if not click_success and HAS_PYAUTOGUI:
        try:
            _log_message(log_file_path, f"[click_button] 방법2: pyautogui 시도 (좌표: abs=({abs_x},{abs_y}))...")
            # 먼저 창 활성화
            try:
                win32gui.SetForegroundWindow(hwnd)
                time.sleep(0.3)
            except:
                pass
            
            # 마우스 이동 및 클릭
            pyautogui.moveTo(abs_x, abs_y, duration=0.2)
            time.sleep(0.2)
            pyautogui.click(abs_x, abs_y)
            time.sleep(1.0)  # 파일 선택창이 뜰 시간 대기
            
            # 클릭 반응 확인 (이미지 추가 버튼인 경우)
            if name == "add":
                file_dialog_opened = False
                for check_attempt in range(5):
                    try:
                        def check_file_dialog(dialog_hwnd, _):
                            nonlocal file_dialog_opened
                            if win32gui.IsWindowVisible(dialog_hwnd):
                                class_name = win32gui.GetClassName(dialog_hwnd)
                                title = win32gui.GetWindowText(dialog_hwnd)
                                if class_name == "#32770" and ("열기" in title or "Open" in title):
                                    file_dialog_opened = True
                                    return False
                            return True
                        win32gui.EnumWindows(check_file_dialog, None)
                        if file_dialog_opened:
                            break
                    except:
                        pass
                    time.sleep(0.3)
                
                if file_dialog_opened:
                    click_success = True
                    click_method = "pyautogui"
                    click_methods_tried.append("pyautogui")
                    _log_message(log_file_path, f"[click_button] pyautogui 클릭 완료 (파일 선택창 확인됨)")
                else:
                    _log_message(log_file_path, f"[click_button] pyautogui 클릭 후 파일 선택창이 열리지 않음")
                    click_methods_tried.append("pyautogui(no_response)")
            elif name == "register":
                # 등록하기 버튼: 창이 닫히는지 확인 (상세 디버깅)
                _log_message(log_file_path, f"[click_button] 등록하기 버튼 클릭 후 창 닫힘 확인 시작 (pyautogui)")
                window_closed = False
                original_hwnd = hwnd
                window_states = []
                
                for check_attempt in range(8):
                    try:
                        is_window_valid = win32gui.IsWindow(original_hwnd)
                        is_visible = False
                        window_title = ""
                        
                        if is_window_valid:
                            is_visible = win32gui.IsWindowVisible(original_hwnd)
                            try:
                                window_title = win32gui.GetWindowText(original_hwnd)
                            except:
                                window_title = "제목 가져오기 실패"
                        
                        state = {
                            "attempt": check_attempt + 1,
                            "is_valid": is_window_valid,
                            "is_visible": is_visible,
                            "title": window_title
                        }
                        window_states.append(state)
                        
                        _log_message(log_file_path, f"[click_button] 창 상태 확인 [{check_attempt+1}/8]: valid={is_window_valid}, visible={is_visible}, title='{window_title}'")
                        
                        if not is_window_valid:
                            window_closed = True
                            _log_message(log_file_path, f"[click_button] ✅ 창이 닫힘 확인됨 (시도 {check_attempt+1}/8)")
                            break
                    except Exception as e:
                        _log_message(log_file_path, f"[click_button] 창 상태 확인 중 오류 [{check_attempt+1}/8]: {e}")
                        window_states.append({"attempt": check_attempt + 1, "error": str(e)})
                    
                    time.sleep(0.3)
                
                # 창 상태 디버그 이미지 저장
                if debug_dir:
                    try:
                        if HAS_CV2:
                            l, t, r, b = win32gui.GetWindowRect(original_hwnd)
                            region = (l, t, r - l, b - t)
                            hay = screenshot_region(region)
                            if hay is not None:
                                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                                debug_path = os.path.join(debug_dir, f"yesfile_register_pyautogui_state_{timestamp}.png")
                                cv2.imwrite(debug_path, hay)
                                _log_message(log_file_path, f"[click_button] 디버그 이미지 저장: {debug_path}")
                    except Exception as e:
                        _log_message(log_file_path, f"[click_button] 디버그 이미지 저장 실패: {e}")
                
                if window_closed:
                    click_success = True
                    click_method = "pyautogui"
                    click_methods_tried.append("pyautogui")
                    _log_message(log_file_path, f"[click_button] ✅ pyautogui 클릭 완료 (등록하기 버튼 클릭 후 창 닫힘 확인됨)")
                else:
                    _log_message(log_file_path, f"[click_button] ❌ pyautogui 클릭 후 등록하기 버튼 창이 닫히지 않음")
                    _log_message(log_file_path, f"[click_button] 창 상태 요약: {window_states}")
                    click_methods_tried.append("pyautogui(no_response)")
            else:
                click_success = True
                click_method = "pyautogui"
                click_methods_tried.append("pyautogui")
                _log_message(log_file_path, f"[click_button] pyautogui 클릭 완료")
        except Exception as e:
            _log_message(log_file_path, f"[click_button] pyautogui 실패: {e}")
            click_methods_tried.append(f"pyautogui(fail:{e})")
    
    # 방법 3: pywinauto click_input
    if not click_success and HAS_PYWINAUTO:
        try:
            _log_message(log_file_path, f"[click_button] 방법3: pywinauto click_input 시도...")
            app = Application(backend="win32").connect(handle=hwnd)
            dlg = app.window(handle=hwnd)
            dlg.set_focus()
            time.sleep(0.3)
            dlg.click_input(coords=(rel_x, rel_y))
            time.sleep(1.0)  # 파일 선택창이 뜰 시간 대기
            
            # 클릭 반응 확인 (이미지 추가 버튼인 경우)
            if name == "add":
                file_dialog_opened = False
                for check_attempt in range(5):
                    try:
                        def check_file_dialog(dialog_hwnd, _):
                            nonlocal file_dialog_opened
                            if win32gui.IsWindowVisible(dialog_hwnd):
                                class_name = win32gui.GetClassName(dialog_hwnd)
                                title = win32gui.GetWindowText(dialog_hwnd)
                                if class_name == "#32770" and ("열기" in title or "Open" in title):
                                    file_dialog_opened = True
                                    return False
                            return True
                        win32gui.EnumWindows(check_file_dialog, None)
                        if file_dialog_opened:
                            break
                    except:
                        pass
                    time.sleep(0.3)
                
                if file_dialog_opened:
                    click_success = True
                    click_method = "pywinauto"
                    click_methods_tried.append("pywinauto")
                    _log_message(log_file_path, f"[click_button] pywinauto 클릭 완료 (파일 선택창 확인됨)")
                else:
                    _log_message(log_file_path, f"[click_button] pywinauto 클릭 후 파일 선택창이 열리지 않음")
                    click_methods_tried.append("pywinauto(no_response)")
            elif name == "register":
                # 등록하기 버튼: 창이 닫히는지 확인 (상세 디버깅)
                _log_message(log_file_path, f"[click_button] 등록하기 버튼 클릭 후 창 닫힘 확인 시작 (pywinauto)")
                window_closed = False
                original_hwnd = hwnd
                window_states = []
                
                for check_attempt in range(8):
                    try:
                        is_window_valid = win32gui.IsWindow(original_hwnd)
                        is_visible = False
                        window_title = ""
                        
                        if is_window_valid:
                            is_visible = win32gui.IsWindowVisible(original_hwnd)
                            try:
                                window_title = win32gui.GetWindowText(original_hwnd)
                            except:
                                window_title = "제목 가져오기 실패"
                        
                        state = {
                            "attempt": check_attempt + 1,
                            "is_valid": is_window_valid,
                            "is_visible": is_visible,
                            "title": window_title
                        }
                        window_states.append(state)
                        
                        _log_message(log_file_path, f"[click_button] 창 상태 확인 [{check_attempt+1}/8]: valid={is_window_valid}, visible={is_visible}, title='{window_title}'")
                        
                        if not is_window_valid:
                            window_closed = True
                            _log_message(log_file_path, f"[click_button] ✅ 창이 닫힘 확인됨 (시도 {check_attempt+1}/8)")
                            break
                    except Exception as e:
                        _log_message(log_file_path, f"[click_button] 창 상태 확인 중 오류 [{check_attempt+1}/8]: {e}")
                        window_states.append({"attempt": check_attempt + 1, "error": str(e)})
                    
                    time.sleep(0.3)
                
                if window_closed:
                    click_success = True
                    click_method = "pywinauto"
                    click_methods_tried.append("pywinauto")
                    _log_message(log_file_path, f"[click_button] ✅ pywinauto 클릭 완료 (등록하기 버튼 클릭 후 창 닫힘 확인됨)")
                else:
                    _log_message(log_file_path, f"[click_button] ❌ pywinauto 클릭 후 등록하기 버튼 창이 닫히지 않음")
                    _log_message(log_file_path, f"[click_button] 창 상태 요약: {window_states}")
                    click_methods_tried.append("pywinauto(no_response)")
            else:
                click_success = True
                click_method = "pywinauto"
                click_methods_tried.append("pywinauto")
                _log_message(log_file_path, f"[click_button] pywinauto 클릭 완료")
        except Exception as e:
            _log_message(log_file_path, f"[click_button] pywinauto 실패: {e}")
            click_methods_tried.append(f"pywinauto(fail)")
    
    # 방법 4: win32api 마우스 이벤트
    if not click_success:
        try:
            _log_message(log_file_path, f"[click_button] 방법4: win32api 마우스 이벤트 시도...")
            try:
                win32gui.SetForegroundWindow(hwnd)
                time.sleep(0.2)
            except:
                pass
            
            win32api.SetCursorPos((abs_x, abs_y))
            time.sleep(0.1)
            win32api.mouse_event(win32con.MOUSEEVENTF_LEFTDOWN, 0, 0, 0, 0)
            time.sleep(0.05)
            win32api.mouse_event(win32con.MOUSEEVENTF_LEFTUP, 0, 0, 0, 0)
            time.sleep(1.0)  # 파일 선택창이 뜰 시간 대기
            
            # 클릭 반응 확인 (이미지 추가 버튼인 경우)
            if name == "add":
                file_dialog_opened = False
                for check_attempt in range(5):
                    try:
                        def check_file_dialog(dialog_hwnd, _):
                            nonlocal file_dialog_opened
                            if win32gui.IsWindowVisible(dialog_hwnd):
                                class_name = win32gui.GetClassName(dialog_hwnd)
                                title = win32gui.GetWindowText(dialog_hwnd)
                                if class_name == "#32770" and ("열기" in title or "Open" in title):
                                    file_dialog_opened = True
                                    return False
                            return True
                        win32gui.EnumWindows(check_file_dialog, None)
                        if file_dialog_opened:
                            break
                    except:
                        pass
                    time.sleep(0.3)
                
                if file_dialog_opened:
                    click_success = True
                    click_method = "win32api"
                    click_methods_tried.append("win32api")
                    _log_message(log_file_path, f"[click_button] win32api 클릭 완료 (파일 선택창 확인됨)")
                else:
                    _log_message(log_file_path, f"[click_button] win32api 클릭 후 파일 선택창이 열리지 않음")
                    click_methods_tried.append("win32api(no_response)")
            elif name == "register":
                # 등록하기 버튼: 창이 닫히는지 확인 (상세 디버깅)
                _log_message(log_file_path, f"[click_button] 등록하기 버튼 클릭 후 창 닫힘 확인 시작 (win32api)")
                window_closed = False
                original_hwnd = hwnd
                window_states = []
                
                for check_attempt in range(8):
                    try:
                        is_window_valid = win32gui.IsWindow(original_hwnd)
                        is_visible = False
                        window_title = ""
                        
                        if is_window_valid:
                            is_visible = win32gui.IsWindowVisible(original_hwnd)
                            try:
                                window_title = win32gui.GetWindowText(original_hwnd)
                            except:
                                window_title = "제목 가져오기 실패"
                        
                        state = {
                            "attempt": check_attempt + 1,
                            "is_valid": is_window_valid,
                            "is_visible": is_visible,
                            "title": window_title
                        }
                        window_states.append(state)
                        
                        _log_message(log_file_path, f"[click_button] 창 상태 확인 [{check_attempt+1}/8]: valid={is_window_valid}, visible={is_visible}, title='{window_title}'")
                        
                        if not is_window_valid:
                            window_closed = True
                            _log_message(log_file_path, f"[click_button] ✅ 창이 닫힘 확인됨 (시도 {check_attempt+1}/8)")
                            break
                    except Exception as e:
                        _log_message(log_file_path, f"[click_button] 창 상태 확인 중 오류 [{check_attempt+1}/8]: {e}")
                        window_states.append({"attempt": check_attempt + 1, "error": str(e)})
                    
                    time.sleep(0.3)
                
                if window_closed:
                    click_success = True
                    click_method = "win32api"
                    click_methods_tried.append("win32api")
                    _log_message(log_file_path, f"[click_button] ✅ win32api 클릭 완료 (등록하기 버튼 클릭 후 창 닫힘 확인됨)")
                else:
                    _log_message(log_file_path, f"[click_button] ❌ win32api 클릭 후 등록하기 버튼 창이 닫히지 않음")
                    _log_message(log_file_path, f"[click_button] 창 상태 요약: {window_states}")
                    click_methods_tried.append("win32api(no_response)")
            else:
                click_success = True
                click_method = "win32api"
                click_methods_tried.append("win32api")
                _log_message(log_file_path, f"[click_button] win32api 클릭 완료")
        except Exception as e:
            _log_message(log_file_path, f"[click_button] win32api 실패: {e}")
            click_methods_tried.append(f"win32api(fail)")
    
    # 방법 5: PostMessage (비동기 메시지 전송)
    if not click_success:
        try:
            _log_message(log_file_path, f"[click_button] 방법5: PostMessage 시도...")
            user32 = ctypes.windll.user32
            lparam = (rel_y & 0xFFFF) << 16 | (rel_x & 0xFFFF)
            
            user32.PostMessageW(hwnd, 0x0201, 0x0001, lparam)
            time.sleep(0.1)
            user32.PostMessageW(hwnd, 0x0202, 0x0000, lparam)
            time.sleep(1.0)  # 파일 선택창이 뜰 시간 대기
            
            # 클릭 반응 확인 (이미지 추가 버튼인 경우)
            if name == "add":
                file_dialog_opened = False
                for check_attempt in range(5):
                    try:
                        def check_file_dialog(dialog_hwnd, _):
                            nonlocal file_dialog_opened
                            if win32gui.IsWindowVisible(dialog_hwnd):
                                class_name = win32gui.GetClassName(dialog_hwnd)
                                title = win32gui.GetWindowText(dialog_hwnd)
                                if class_name == "#32770" and ("열기" in title or "Open" in title):
                                    file_dialog_opened = True
                                    return False
                            return True
                        win32gui.EnumWindows(check_file_dialog, None)
                        if file_dialog_opened:
                            break
                    except:
                        pass
                    time.sleep(0.3)
                
                if file_dialog_opened:
                    click_success = True
                    click_method = "PostMessage"
                    click_methods_tried.append("PostMessage")
                    _log_message(log_file_path, f"[click_button] PostMessage 클릭 완료 (파일 선택창 확인됨)")
                else:
                    _log_message(log_file_path, f"[click_button] PostMessage 클릭 후 파일 선택창이 열리지 않음")
                    click_methods_tried.append("PostMessage(no_response)")
            elif name == "register":
                # 등록하기 버튼: 창이 닫히는지 확인 (상세 디버깅)
                _log_message(log_file_path, f"[click_button] 등록하기 버튼 클릭 후 창 닫힘 확인 시작 (PostMessage)")
                window_closed = False
                original_hwnd = hwnd
                window_states = []
                
                for check_attempt in range(8):
                    try:
                        is_window_valid = win32gui.IsWindow(original_hwnd)
                        is_visible = False
                        window_title = ""
                        
                        if is_window_valid:
                            is_visible = win32gui.IsWindowVisible(original_hwnd)
                            try:
                                window_title = win32gui.GetWindowText(original_hwnd)
                            except:
                                window_title = "제목 가져오기 실패"
                        
                        state = {
                            "attempt": check_attempt + 1,
                            "is_valid": is_window_valid,
                            "is_visible": is_visible,
                            "title": window_title
                        }
                        window_states.append(state)
                        
                        _log_message(log_file_path, f"[click_button] 창 상태 확인 [{check_attempt+1}/8]: valid={is_window_valid}, visible={is_visible}, title='{window_title}'")
                        
                        if not is_window_valid:
                            window_closed = True
                            _log_message(log_file_path, f"[click_button] ✅ 창이 닫힘 확인됨 (시도 {check_attempt+1}/8)")
                            break
                    except Exception as e:
                        _log_message(log_file_path, f"[click_button] 창 상태 확인 중 오류 [{check_attempt+1}/8]: {e}")
                        window_states.append({"attempt": check_attempt + 1, "error": str(e)})
                    
                    time.sleep(0.3)
                
                if window_closed:
                    click_success = True
                    click_method = "PostMessage"
                    click_methods_tried.append("PostMessage")
                    _log_message(log_file_path, f"[click_button] ✅ PostMessage 클릭 완료 (등록하기 버튼 클릭 후 창 닫힘 확인됨)")
                else:
                    _log_message(log_file_path, f"[click_button] ❌ PostMessage 클릭 후 등록하기 버튼 창이 닫히지 않음")
                    _log_message(log_file_path, f"[click_button] 창 상태 요약: {window_states}")
                    click_methods_tried.append("PostMessage(no_response)")
            else:
                click_success = True
                click_method = "PostMessage"
                click_methods_tried.append("PostMessage")
                _log_message(log_file_path, f"[click_button] PostMessage 클릭 완료")
        except Exception as e:
            _log_message(log_file_path, f"[click_button] PostMessage 실패: {e}")
            click_methods_tried.append(f"PostMessage(fail)")
    
    if not click_success:
        _log_message(log_file_path, f"[click_button] 모든 클릭 방법 실패")
        return False, {"reason": "all_click_methods_failed"}
    
    _log_message(log_file_path, f"[click_button] 클릭 성공 ({name}): method={click_method}, center={found['center']}, score={found['score']:.3f}")
    return True, {"center": found["center"], "score": found["score"], "method": click_method}


def handle_file_dialog_simple(file_path: str, logs_dir: Optional[str] = None) -> bool:
    """파일 선택창 처리 (단일 또는 다중 경로) - 권한 문제 해결을 위한 여러 방법 시도
    
    Args:
        file_path: 파일 경로 (단일 경로 또는 여러 경로를 띄어쓰기로 연결한 문자열)
                  예: "D:\\file1.png" 또는 "D:\\file1.png" "D:\\file2.jpg"
        logs_dir: 로그 디렉토리 경로
    """
    if not HAS_WIN32:
        return False
    
    log_file_path = _get_log_file_path(logs_dir)
    _log_message(log_file_path, f"[파일 선택창 처리] 파일 경로: {file_path[:200] if len(file_path) > 200 else file_path}")
    
    # 여러 경로 처리: 쌍따옴표로 묶인 경로들을 파싱
    # 예: "D:\file1.png" "D:\file2.jpg" 또는 단일 경로
    final_paths = []
    current_path = ""
    in_quotes = False
    
    i = 0
    while i < len(file_path):
        char = file_path[i]
        if char == '"':
            if in_quotes:
                # 쌍따옴표 닫기 - 경로 완성
                if current_path:
                    clean_path = current_path.strip()
                    if clean_path:
                        abs_path = os.path.abspath(clean_path)
                        final_paths.append(f'"{abs_path}"')
                        _log_message(log_file_path, f"[파일 선택창 처리] 경로 파싱: {abs_path}")
                current_path = ""
                in_quotes = False
            else:
                # 쌍따옴표 열기
                in_quotes = True
        elif in_quotes:
            current_path += char
        else:
            # 따옴표 밖의 공백은 무시, 공백이 아닌 문자가 있으면 경로로 처리
            if char.strip():
                # 따옴표 없이 시작된 경로 (단일 경로인 경우)
                remaining = file_path[i:].strip().strip('"\'')
                abs_path = os.path.abspath(remaining)
                final_paths.append(f'"{abs_path}"')
                _log_message(log_file_path, f"[파일 선택창 처리] 단일 경로 파싱: {abs_path}")
                break
        i += 1
    
    # 따옴표로 시작하지 않은 단일 경로 처리
    if not final_paths:
        clean_path = file_path.strip('"\'')
        abs_path = os.path.abspath(clean_path)
        final_paths.append(f'"{abs_path}"')
        _log_message(log_file_path, f"[파일 선택창 처리] 단일 경로 (따옴표 없음): {abs_path}")
    
    # 여러 경로를 띄어쓰기로 연결
    final_path = " ".join(final_paths)
    _log_message(log_file_path, f"[파일 선택창 처리] 최종 입력 경로 ({len(final_paths)}개): {final_path[:300]}")
    
    time.sleep(1.0)
    
    # 파일 선택창 찾기
    file_dialog_hwnd = None
    for attempt in range(15):
        def find_dialog(hwnd, _):
            if win32gui.IsWindowVisible(hwnd):
                class_name = win32gui.GetClassName(hwnd)
                title = win32gui.GetWindowText(hwnd)
                if class_name == "#32770" and ("열기" in title or "Open" in title):
                    nonlocal file_dialog_hwnd
                    file_dialog_hwnd = hwnd
                    return False
            return True
        win32gui.EnumWindows(find_dialog, None)
        if file_dialog_hwnd:
            break
        time.sleep(0.3)
    
    if not file_dialog_hwnd:
        _log_message(log_file_path, "[파일 선택창] 찾기 실패")
        return False
    
    _log_message(log_file_path, f"[파일 선택창] 발견: hwnd={file_dialog_hwnd}")
    
    # 포커스 설정 (여러 방법 시도)
    focus_success = False
    try:
        # 방법 1: 기본
        win32gui.ShowWindow(file_dialog_hwnd, win32con.SW_RESTORE)
        time.sleep(0.1)
        win32gui.SetForegroundWindow(file_dialog_hwnd)
        win32gui.BringWindowToTop(file_dialog_hwnd)
        time.sleep(0.2)
        focus_success = True
    except Exception as e:
        _log_message(log_file_path, f"[파일 선택창] 포커스 방법1 실패: {e}")
    
    if not focus_success:
        try:
            # 방법 2: AttachThreadInput
            user32 = ctypes.windll.user32
            current_thread = user32.GetCurrentThreadId()
            target_thread = user32.GetWindowThreadProcessId(file_dialog_hwnd, None)
            
            if current_thread != target_thread:
                user32.AttachThreadInput(current_thread, target_thread, True)
                time.sleep(0.05)
            
            user32.SetForegroundWindow(file_dialog_hwnd)
            time.sleep(0.2)
            
            if current_thread != target_thread:
                user32.AttachThreadInput(current_thread, target_thread, False)
            
            focus_success = True
        except Exception as e:
            _log_message(log_file_path, f"[파일 선택창] 포커스 방법2 실패: {e}")
    
    if not focus_success:
        try:
            # 방법 3: Alt 키 트릭
            user32 = ctypes.windll.user32
            user32.keybd_event(0x12, 0, 0, 0)  # Alt down
            time.sleep(0.05)
            user32.keybd_event(0x12, 0, 2, 0)  # Alt up
            time.sleep(0.1)
            win32gui.SetForegroundWindow(file_dialog_hwnd)
            time.sleep(0.2)
        except Exception as e:
            _log_message(log_file_path, f"[파일 선택창] 포커스 방법3 실패: {e}")
    
    # Edit 컨트롤 찾기 (여러 방법 시도)
    edit_hwnd = None
    edit_controls = []
    
    def find_edit(hwnd_child, _):
        class_name = win32gui.GetClassName(hwnd_child)
        if class_name == "Edit":
            edit_controls.append(hwnd_child)
        return True
    
    win32gui.EnumChildWindows(file_dialog_hwnd, find_edit, None)
    
    # 파일 이름 입력용 Edit 컨트롤 찾기 (보통 가장 긴 Edit 또는 특정 위치)
    if edit_controls:
        # ComboBoxEx32 안에 있는 Edit 컨트롤 찾기
        for edit in edit_controls:
            try:
                parent = win32gui.GetParent(edit)
                parent_class = win32gui.GetClassName(parent)
                if "ComboBox" in parent_class:
                    edit_hwnd = edit
                    break
            except:
                continue
        
        # 못 찾으면 첫 번째 Edit 사용
        if not edit_hwnd and edit_controls:
            edit_hwnd = edit_controls[0]
    
    if not edit_hwnd:
        _log_message(log_file_path, "[Edit 컨트롤] 찾기 실패")
        return False
    
    _log_message(log_file_path, f"[Edit 컨트롤] 발견: hwnd={edit_hwnd}")
    
    # Edit 컨트롤에 포커스 설정
    try:
        win32gui.SetFocus(edit_hwnd)
        time.sleep(0.2)
    except Exception as e:
        _log_message(log_file_path, f"[Edit 컨트롤] 포커스 설정 실패: {e}")
    
    # 텍스트 설정 (여러 방법 시도)
    text_set_success = False
    
    # 방법 1: SendMessage WM_SETTEXT
    try:
        result = ctypes.windll.user32.SendMessageW(edit_hwnd, win32con.WM_SETTEXT, 0, final_path)
        time.sleep(0.3)
        text_set_success = True
        _log_message(log_file_path, f"[텍스트 설정] SendMessage 성공: {result}")
    except Exception as e:
        _log_message(log_file_path, f"[텍스트 설정] SendMessage 실패: {e}")
    
    # 방법 2: 클립보드 + Ctrl+V
    if not text_set_success:
        try:
            win32clipboard.OpenClipboard()
            win32clipboard.EmptyClipboard()
            win32clipboard.SetClipboardText(final_path)
            win32clipboard.CloseClipboard()
            time.sleep(0.2)
            
            # Ctrl+A, Ctrl+V
            win32api.keybd_event(win32con.VK_CONTROL, 0, 0, 0)
            win32api.keybd_event(ord('A'), 0, 0, 0)
            time.sleep(0.1)
            win32api.keybd_event(ord('A'), 0, win32con.KEYEVENTF_KEYUP, 0)
            win32api.keybd_event(win32con.VK_CONTROL, 0, win32con.KEYEVENTF_KEYUP, 0)
            time.sleep(0.2)
            
            win32api.keybd_event(win32con.VK_CONTROL, 0, 0, 0)
            win32api.keybd_event(ord('V'), 0, 0, 0)
            time.sleep(0.1)
            win32api.keybd_event(ord('V'), 0, win32con.KEYEVENTF_KEYUP, 0)
            win32api.keybd_event(win32con.VK_CONTROL, 0, win32con.KEYEVENTF_KEYUP, 0)
            time.sleep(0.5)
            text_set_success = True
            _log_message(log_file_path, "[텍스트 설정] 클립보드+Ctrl+V 성공")
        except Exception as e:
            _log_message(log_file_path, f"[텍스트 설정] 클립보드 방법 실패: {e}")
    
    # 방법 3: pyautogui 타이핑
    if not text_set_success and HAS_PYAUTOGUI:
        try:
            pyautogui.typewrite(final_path, interval=0.02)
            time.sleep(0.5)
            text_set_success = True
            _log_message(log_file_path, "[텍스트 설정] pyautogui 타이핑 성공")
        except Exception as e:
            _log_message(log_file_path, f"[텍스트 설정] pyautogui 타이핑 실패: {e}")
    
    if not text_set_success:
        _log_message(log_file_path, "[텍스트 설정] 모든 방법 실패")
        return False
    
    # Enter 키 전송 전 창 포커스 재확인 및 "열기" 버튼 클릭 시도
    enter_success = False
    
    # 먼저 창이 닫혔는지 확인 (텍스트 입력만으로 자동 진행될 수 있음)
    time.sleep(0.5)
    if not win32gui.IsWindow(file_dialog_hwnd):
        _log_message(log_file_path, "[파일 선택창] 이미 닫힘 (성공)")
        return True
    
    # 창 다시 포커스 설정
    try:
        win32gui.SetForegroundWindow(file_dialog_hwnd)
        time.sleep(0.2)
    except:
        pass
    
    # 방법 1: "열기" 버튼 직접 찾아서 클릭
    try:
        _log_message(log_file_path, "[Enter/열기] 방법1: 열기 버튼 직접 클릭 시도...")
        open_btn_hwnd = None
        
        def find_open_button(hwnd_child, _):
            nonlocal open_btn_hwnd
            class_name = win32gui.GetClassName(hwnd_child)
            text = win32gui.GetWindowText(hwnd_child)
            if class_name == "Button" and ("열기" in text or "Open" in text or "&O" in text):
                open_btn_hwnd = hwnd_child
                return False
            return True
        
        win32gui.EnumChildWindows(file_dialog_hwnd, find_open_button, None)
        
        if open_btn_hwnd:
            _log_message(log_file_path, f"[Enter/열기] 열기 버튼 발견: hwnd={open_btn_hwnd}")
            # BM_CLICK 메시지로 버튼 클릭
            ctypes.windll.user32.SendMessageW(open_btn_hwnd, 0x00F5, 0, 0)  # BM_CLICK
            time.sleep(0.5)
            
            # 창이 닫혔는지 확인
            if not win32gui.IsWindow(file_dialog_hwnd):
                enter_success = True
                _log_message(log_file_path, "[Enter/열기] 열기 버튼 클릭으로 창 닫힘 (성공)")
    except Exception as e:
        _log_message(log_file_path, f"[Enter/열기] 열기 버튼 찾기/클릭 실패: {e}")
    
    # 방법 2: win32api keybd_event (실제 키보드 이벤트)
    if not enter_success:
        try:
            _log_message(log_file_path, "[Enter/열기] 방법2: keybd_event Enter 시도...")
            # 창 다시 포커스
            try:
                win32gui.SetForegroundWindow(file_dialog_hwnd)
                time.sleep(0.2)
            except:
                pass
            
            win32api.keybd_event(0x0D, 0, 0, 0)  # VK_RETURN down
            time.sleep(0.1)
            win32api.keybd_event(0x0D, 0, win32con.KEYEVENTF_KEYUP, 0)  # VK_RETURN up
            time.sleep(0.5)
            
            # 창이 닫혔는지 확인
            if not win32gui.IsWindow(file_dialog_hwnd):
                enter_success = True
                _log_message(log_file_path, "[Enter/열기] keybd_event Enter로 창 닫힘 (성공)")
        except Exception as e:
            _log_message(log_file_path, f"[Enter/열기] keybd_event 실패: {e}")
    
    # 방법 3: pyautogui enter
    if not enter_success and HAS_PYAUTOGUI:
        try:
            _log_message(log_file_path, "[Enter/열기] 방법3: pyautogui enter 시도...")
            # 창 다시 포커스
            try:
                win32gui.SetForegroundWindow(file_dialog_hwnd)
                time.sleep(0.2)
            except:
                pass
            
            pyautogui.press('enter')
            time.sleep(0.5)
            
            # 창이 닫혔는지 확인
            if not win32gui.IsWindow(file_dialog_hwnd):
                enter_success = True
                _log_message(log_file_path, "[Enter/열기] pyautogui enter로 창 닫힘 (성공)")
        except Exception as e:
            _log_message(log_file_path, f"[Enter/열기] pyautogui 실패: {e}")
    
    # 방법 4: pywinauto
    if not enter_success and HAS_PYWINAUTO:
        try:
            _log_message(log_file_path, "[Enter/열기] 방법4: pywinauto type_keys Enter 시도...")
            app = Application(backend="win32").connect(handle=file_dialog_hwnd)
            dlg = app.window(handle=file_dialog_hwnd)
            dlg.set_focus()
            time.sleep(0.2)
            dlg.type_keys("{ENTER}")
            time.sleep(0.5)
            
            # 창이 닫혔는지 확인
            if not win32gui.IsWindow(file_dialog_hwnd):
                enter_success = True
                _log_message(log_file_path, "[Enter/열기] pywinauto Enter로 창 닫힘 (성공)")
        except Exception as e:
            _log_message(log_file_path, f"[Enter/열기] pywinauto 실패: {e}")
    
    # 방법 5: SendMessage (마지막 fallback)
    if not enter_success:
        try:
            _log_message(log_file_path, "[Enter/열기] 방법5: SendMessage WM_KEYDOWN Enter 시도...")
            ctypes.windll.user32.SendMessageW(edit_hwnd, 0x0100, 0x0D, 0)  # WM_KEYDOWN, VK_RETURN
            time.sleep(0.05)
            ctypes.windll.user32.SendMessageW(edit_hwnd, 0x0101, 0x0D, 0)  # WM_KEYUP
            time.sleep(0.5)
            
            # 창이 닫혔는지 확인
            if not win32gui.IsWindow(file_dialog_hwnd):
                enter_success = True
                _log_message(log_file_path, "[Enter/열기] SendMessage Enter로 창 닫힘 (성공)")
        except Exception as e:
            _log_message(log_file_path, f"[Enter/열기] SendMessage 실패: {e}")
    
    # 최종 창 닫힘 확인
    time.sleep(0.3)
    if not win32gui.IsWindow(file_dialog_hwnd):
        if not enter_success:
            enter_success = True
            _log_message(log_file_path, "[파일 선택창] 최종 확인: 창 닫힘 (성공)")
    
    _log_message(log_file_path, f"[파일 선택창] 처리 완료: text_set={text_set_success}, enter={enter_success}")
    return text_set_success and enter_success


# ============================================================================
# 공개 API 함수들 (메인 앱에서 직접 호출)
# ============================================================================

def yesfile_add_image(
    template_path: str,
    file_path: str,
    logs_dir: Optional[str] = None,
    timeout: int = 10
) -> bool:
    """
    예스파일 이미지 추가 버튼 클릭 및 파일 선택
    
    Args:
        template_path: yesfile_1.png 템플릿 이미지 경로
        file_path: 추가할 이미지 파일 경로
        logs_dir: 로그 디렉토리 경로
        timeout: 창 찾기 타임아웃 (초)
    
    Returns:
        bool: 성공 여부
    """
    log_file_path = _get_log_file_path(logs_dir)
    
    # 디버그 디렉토리 설정
    debug_dir = None
    if logs_dir:
        debug_dir = os.path.join(logs_dir, "yesfile_debug")
        os.makedirs(debug_dir, exist_ok=True)
    
    _log_message(log_file_path, f"[yesfile_add_image] 시작: template={template_path}, file={file_path}")
    _log_message(log_file_path, f"[yesfile_add_image] 디버그 디렉토리: {debug_dir}")
    
    # 예스파일 이미지 첨부 창 찾기
    hwnd = find_yesfile_image_window(timeout=timeout)
    if not hwnd:
        _log_message(log_file_path, "[yesfile_add_image] 예스파일 이미지 첨부 창을 찾을 수 없음")
        return False
    
    _log_message(log_file_path, f"[yesfile_add_image] 창 발견: hwnd={hwnd}")
    
    # 포그라운드로 가져오기
    if not bring_to_front(hwnd, retry=5, log_file_path=log_file_path):
        _log_message(log_file_path, "[yesfile_add_image] 포그라운드 설정 실패 (계속 진행)")
    
    # 이미지추가 버튼 클릭
    success, result = click_button(hwnd, template_path, logs_dir, "add", confidence=0.88, debug_dir=debug_dir)
    if not success:
        # 재시도
        for conf in [0.85, 0.8, 0.75, 0.7, 0.65, 0.6]:
            success, result = click_button(hwnd, template_path, logs_dir, f"add_retry_{conf}", confidence=conf, debug_dir=debug_dir)
            if success:
                break
    
    if success and file_path:
        time.sleep(2.5)
        dialog_result = handle_file_dialog_simple(file_path, logs_dir)
        _log_message(log_file_path, f"[yesfile_add_image] 파일 선택창 처리 결과: {dialog_result}")
    
    _log_message(log_file_path, f"[yesfile_add_image] 완료: success={success}, result={result}")
    return success


def yesfile_register(
    template_path: str,
    logs_dir: Optional[str] = None,
    timeout: int = 10
) -> bool:
    """
    예스파일 등록하기 버튼 클릭
    
    Args:
        template_path: yesfile_2.png 템플릿 이미지 경로
        logs_dir: 로그 디렉토리 경로
        timeout: 창 찾기 타임아웃 (초)
    
    Returns:
        bool: 성공 여부
    """
    log_file_path = _get_log_file_path(logs_dir)
    
    # 디버그 디렉토리 설정
    debug_dir = None
    if logs_dir:
        debug_dir = os.path.join(logs_dir, "yesfile_debug")
        os.makedirs(debug_dir, exist_ok=True)
    
    _log_message(log_file_path, f"[yesfile_register] ========== 등록하기 버튼 클릭 시작 ==========")
    _log_message(log_file_path, f"[yesfile_register] 템플릿 경로: {template_path}")
    _log_message(log_file_path, f"[yesfile_register] 템플릿 파일 존재 여부: {os.path.exists(template_path) if template_path else False}")
    _log_message(log_file_path, f"[yesfile_register] 디버그 디렉토리: {debug_dir}")
    _log_message(log_file_path, f"[yesfile_register] 타임아웃: {timeout}초")
    
    # 예스파일 이미지 첨부 창 찾기
    hwnd = find_yesfile_image_window(timeout=timeout)
    if not hwnd:
        _log_message(log_file_path, "[yesfile_register] ❌ 예스파일 이미지 첨부 창을 찾을 수 없음")
        return False
    
    _log_message(log_file_path, f"[yesfile_register] ✅ 창 발견: hwnd={hwnd}")
    
    # 창 정보 상세 로깅
    try:
        if not win32gui.IsWindow(hwnd):
            _log_message(log_file_path, "[yesfile_register] ❌ 창 핸들이 유효하지 않음")
            return False
        
        # 창 정보 수집
        window_title = win32gui.GetWindowText(hwnd)
        class_name = win32gui.GetClassName(hwnd)
        l, t, r, b = win32gui.GetWindowRect(hwnd)
        is_visible = win32gui.IsWindowVisible(hwnd)
        is_enabled = win32gui.IsWindowEnabled(hwnd)
        
        _log_message(log_file_path, f"[yesfile_register] 📋 창 정보:")
        _log_message(log_file_path, f"  - 제목: {window_title}")
        _log_message(log_file_path, f"  - 클래스명: {class_name}")
        _log_message(log_file_path, f"  - 위치: left={l}, top={t}, right={r}, bottom={b}")
        _log_message(log_file_path, f"  - 크기: width={r-l}, height={b-t}")
        _log_message(log_file_path, f"  - 표시됨: {is_visible}")
        _log_message(log_file_path, f"  - 활성화됨: {is_enabled}")
    except Exception as e:
        _log_message(log_file_path, f"[yesfile_register] ⚠️ 창 정보 수집 실패: {e}")
    
    # 포그라운드로 가져오기 (yesfile_add_image와 동일한 패턴)
    if not bring_to_front(hwnd, retry=5, log_file_path=log_file_path):
        _log_message(log_file_path, "[yesfile_register] 포그라운드 설정 실패 (계속 진행)")
    
    # 등록하기 버튼 클릭 전 추가 대기 (화면이 완전히 렌더링될 시간)
    time.sleep(1.0)
    _log_message(log_file_path, "[yesfile_register] 등록하기 버튼 템플릿 매칭 시작 (전체 창 영역에서 탐색)")
    
    # 등록하기 버튼 클릭 (더 낮은 confidence로 시작, click_button 내부에서 전체 영역 탐색)
    success, result = click_button(hwnd, template_path, logs_dir, "register", confidence=0.75, debug_dir=debug_dir)
    if not success:
        # 재시도 (이미지 추가와 동일한 confidence 레벨 사용)
        for conf in [0.85, 0.8, 0.75, 0.7, 0.65, 0.6]:
            # 창 유효성 재확인
            try:
                if not win32gui.IsWindow(hwnd):
                    _log_message(log_file_path, f"[yesfile_register] 재시도 중 창이 닫힘 (confidence: {conf})")
                    break
            except:
                pass
            
            success, result = click_button(hwnd, template_path, logs_dir, f"register_retry_{conf}", confidence=conf, debug_dir=debug_dir)
            if success:
                break
    
    # 최종 결과 상세 로깅
    _log_message(log_file_path, f"[yesfile_register] ========== 등록하기 버튼 클릭 결과 ==========")
    _log_message(log_file_path, f"[yesfile_register] 성공 여부: {success}")
    _log_message(log_file_path, f"[yesfile_register] 결과 상세: {result}")
    
    if not success:
        _log_message(log_file_path, f"[yesfile_register] ❌ 등록하기 버튼 클릭 실패")
        # 디버그 이미지가 있으면 로그에 경로 출력
        if debug_dir:
            _log_message(log_file_path, f"[yesfile_register] 디버그 이미지 확인: {debug_dir}")
    else:
        _log_message(log_file_path, f"[yesfile_register] ✅ 등록하기 버튼 클릭 성공")
    
    return success


def yesfile_file_dialog(
    file_path: str,
    logs_dir: Optional[str] = None,
    timeout: int = 10
) -> bool:
    """
    파일 선택창에서 파일 선택 (열기 창이 이미 떠있을 때 사용)
    
    Args:
        file_path: 선택할 파일 경로
        logs_dir: 로그 디렉토리 경로
        timeout: 창 찾기 타임아웃 (초)
    
    Returns:
        bool: 성공 여부
    """
    log_file_path = _get_log_file_path(logs_dir)
    _log_message(log_file_path, f"[yesfile_file_dialog] 시작: file={file_path}, timeout={timeout}")
    
    if not HAS_WIN32:
        _log_message(log_file_path, "[yesfile_file_dialog] win32 모듈 없음")
        return False
    
    # 파일 선택창 찾기 (더 많은 패턴 지원)
    file_dialog_hwnd = None
    end_time = time.time() + timeout
    found_windows = []
    
    # 파일 선택창으로 인식할 타이틀 패턴
    dialog_title_patterns = ["열기", "Open", "파일 열기", "파일 선택", "Select", "Choose", "Browse"]
    
    while time.time() < end_time:
        found_windows = []
        file_dialog_hwnd = None
        
        def find_dialog(hwnd, _):
            nonlocal file_dialog_hwnd
            if win32gui.IsWindowVisible(hwnd):
                try:
                    class_name = win32gui.GetClassName(hwnd)
                    title = win32gui.GetWindowText(hwnd)
                    
                    # #32770 클래스의 창 중 파일 선택창 패턴과 일치하는 것 찾기
                    if class_name == "#32770":
                        found_windows.append(f"class={class_name}, title={title}, hwnd={hwnd}")
                        
                        # 타이틀 패턴 매칭
                        for pattern in dialog_title_patterns:
                            if pattern in title:
                                file_dialog_hwnd = hwnd
                                return False
                        
                        # 타이틀이 비어있어도 Edit 컨트롤이 있으면 파일 선택창일 가능성
                        if not title.strip():
                            # 자식 윈도우에 Edit 컨트롤이 있는지 확인
                            has_edit = [False]
                            def check_edit(child_hwnd, _):
                                try:
                                    child_class = win32gui.GetClassName(child_hwnd)
                                    if child_class == "Edit":
                                        has_edit[0] = True
                                        return False
                                except:
                                    pass
                                return True
                            try:
                                win32gui.EnumChildWindows(hwnd, check_edit, None)
                            except:
                                pass
                            if has_edit[0]:
                                file_dialog_hwnd = hwnd
                                return False
                except:
                    pass
            return True
        
        try:
            win32gui.EnumWindows(find_dialog, None)
        except:
            pass
        
        if file_dialog_hwnd:
            _log_message(log_file_path, f"[yesfile_file_dialog] 파일 선택창 발견: hwnd={file_dialog_hwnd}")
            try:
                win32gui.SetForegroundWindow(file_dialog_hwnd)
                win32gui.ShowWindow(file_dialog_hwnd, 5)
                win32gui.BringWindowToTop(file_dialog_hwnd)
                time.sleep(0.3)
            except Exception as e:
                _log_message(log_file_path, f"[yesfile_file_dialog] 포커스 설정 실패: {e}")
            break
        
        time.sleep(0.3)
    
    # 디버그: 발견된 #32770 창들 로깅
    if found_windows:
        _log_message(log_file_path, f"[yesfile_file_dialog] 발견된 #32770 창들: {found_windows[:5]}")
    
    if file_dialog_hwnd:
        time.sleep(0.5)
        result = handle_file_dialog_simple(file_path, logs_dir)
        _log_message(log_file_path, f"[yesfile_file_dialog] 완료: success={result}")
        return result
    
    _log_message(log_file_path, f"[yesfile_file_dialog] 파일 선택창을 찾을 수 없음 (timeout={timeout}s)")
    return False


# ============================================================================
# 명령줄 인터페이스 (하위 호환성 유지)
# ============================================================================

def main():
    """메인 함수 (명령줄 실행용)"""
    import json
    
    # 결과 파일 경로 (관리자 권한 실행 시 사용)
    result_file = None
    args = sys.argv[1:]
    
    # --result-file 인자 처리
    if "--result-file" in args:
        idx = args.index("--result-file")
        if idx + 1 < len(args):
            result_file = args[idx + 1]
            args = args[:idx] + args[idx + 2:]
    
    if len(args) < 3:
        log_file = os.path.join(os.path.dirname(__file__), "yesfile_debug.log")
        _log_message(log_file, f"[main] 인자 부족: {sys.argv}")
        if result_file:
            with open(result_file, 'w', encoding='utf-8') as f:
                json.dump({"success": False, "message": "인자 부족"}, f)
        return
    
    action = args[0] if len(args) > 0 else None
    template_path = args[1] if len(args) > 1 and args[1] else None
    file_path = args[2] if len(args) > 2 else None
    logs_dir = args[3] if len(args) > 3 else "."
    
    success = False
    message = ""
    
    if action == "add":
        success = yesfile_add_image(template_path or "", file_path or "", logs_dir)
        message = "이미지 추가 완료" if success else "이미지 추가 실패"
    elif action == "register":
        success = yesfile_register(template_path or "", logs_dir)
        message = "등록하기 클릭 완료" if success else "등록하기 클릭 실패"
    elif action == "file":
        success = yesfile_file_dialog(file_path or "", logs_dir)
        message = "파일 선택 완료" if success else "파일 선택 실패"
    
    # 결과 파일에 저장 (관리자 권한 실행 시)
    if result_file:
        try:
            with open(result_file, 'w', encoding='utf-8') as f:
                json.dump({"success": success, "message": message}, f)
        except Exception as e:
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
