# 파일명: yesfile_image_uploader.py
# 예스파일 이미지 첨부 로직 (관리자 권한으로 실행)
import win32gui
import win32con
import win32api
import time
import sys
import os
import ctypes
import cv2
import numpy as np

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

def find_yesfile_image_window(timeout=10):
    """title=예스파일 - 이미지 첨부, class=#32770인 창을 찾는다."""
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

def bring_to_front(hwnd, retry=5):
    """win32gui.SetForegroundWindow + pywinauto dlg.set_focus() 함께 사용"""
    for attempt in range(retry):
        try:
            win32gui.ShowWindow(hwnd, 5)  # SW_SHOW
            win32gui.SetForegroundWindow(hwnd)
            time.sleep(0.1)
            
            if HAS_PYWINAUTO:
                try:
                    app = Application(backend="win32").connect(handle=hwnd)
                    dlg = app.window(handle=hwnd)
                    dlg.set_focus()
                    time.sleep(0.1)
                except:
                    pass
            
            if win32gui.GetForegroundWindow() == hwnd:
                return True
        except:
            pass
        time.sleep(0.2)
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

def click_button(hwnd, template_path, logs_dir, name, confidence=0.88):
    """예스파일 버튼 클릭 (우하단 영역만 탐색)"""
    if not os.path.exists(template_path):
        return False, {"reason": "template_file_not_exists"}
    
    l, t, r, b = get_window_rect(hwnd)
    
    # 우하단 버튼 영역만 탐색
    region = (r - 340, b - 160, 340, 160)
    
    # 포그라운드 재확인
    bring_to_front(hwnd, retry=3)
    time.sleep(0.3)
    
    # 템플릿 매칭
    found = None
    confidence_levels = [confidence, confidence - 0.05, confidence - 0.1, confidence - 0.15, 0.7, 0.65, 0.6, 0.55, 0.5]
    for conf in confidence_levels:
        found = locate_template_in_region(template_path, region, confidence=conf)
        if found:
            break
    
    if not found:
        # 전체 창에서도 시도
        full_region = (l, t, r - l, b - t)
        for conf in [0.7, 0.65, 0.6, 0.55, 0.5]:
            found = locate_template_in_region(template_path, full_region, confidence=conf)
            if found:
                break
    
    if not found:
        return False, {"reason": "template_not_found"}
    
    # 상대 좌표 계산
    abs_x, abs_y = found["center"]
    rel_x = abs_x - l
    rel_y = abs_y - t
    
    # 포그라운드 재확인
    bring_to_front(hwnd, retry=3)
    time.sleep(0.3)
    
    # 클릭 (여러 방법 시도)
    click_success = False
    
    # 방법 1: pywinauto click_input (상대 좌표)
    if HAS_PYWINAUTO:
        try:
            app = Application(backend="win32").connect(handle=hwnd)
            dlg = app.window(handle=hwnd)
            dlg.set_focus()
            time.sleep(0.2)
            dlg.click_input(coords=(rel_x, rel_y))
            click_success = True
            time.sleep(0.3)
        except:
            pass
    
    # 방법 2: pyautogui
    if not click_success and HAS_PYAUTOGUI:
        try:
            pyautogui.moveTo(abs_x, abs_y, duration=0.1)
            time.sleep(0.1)
            pyautogui.click(abs_x, abs_y)
            click_success = True
            time.sleep(0.2)
        except:
            pass
    
    # 방법 3: win32api
    if not click_success:
        try:
            win32api.SetCursorPos((abs_x, abs_y))
            time.sleep(0.05)
            win32api.mouse_event(win32con.MOUSEEVENTF_LEFTDOWN, 0, 0, 0, 0)
            time.sleep(0.05)
            win32api.mouse_event(win32con.MOUSEEVENTF_LEFTUP, 0, 0, 0, 0)
            click_success = True
            time.sleep(0.2)
        except:
            pass
    
    if not click_success:
        return False, {"reason": "all_click_methods_failed"}
    
    return True, {"center": found["center"], "score": found["score"]}

def wait_file_open_dialog(timeout=5):
    """열기 파일 선택창(#32770) 뜨는지 확인"""
    end = time.time() + timeout
    while time.time() < end:
        try:
            if HAS_PYWINAUTO:
                dlg = Desktop(backend="win32").window(class_name="#32770", title_re="(열기|Open)")
                if dlg.exists(timeout=0.2):
                    return True
        except:
            pass
        time.sleep(0.2)
    return False

def handle_file_dialog_simple(file_path):
    """파일 선택창 처리 (간단하게 - 포커싱 최소화)"""
    import logging
    log_file = os.path.join(os.path.dirname(__file__), "yesfile_debug.log")
    logging.basicConfig(filename=log_file, level=logging.DEBUG, format='%(asctime)s - %(message)s')
    
    logging.info(f"[파일 선택창 처리 시작] 파일 경로: {file_path}")
    
    # 현재 활성 창 확인
    try:
        active_hwnd = win32gui.GetForegroundWindow()
        active_title = win32gui.GetWindowText(active_hwnd)
        active_class = win32gui.GetClassName(active_hwnd)
        logging.info(f"[현재 활성 창] 제목: {active_title}, 클래스: {active_class}, 핸들: {active_hwnd}")
    except Exception as e:
        logging.error(f"[활성 창 확인 실패] {e}")
    
    # 파일 선택창 찾기 (열기 창이 완전히 뜰 때까지 대기)
    file_dialog_hwnd = None
    for attempt in range(15):  # 최대 3초 대기 (5 -> 15, 0.2초 간격)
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
            logging.info(f"[파일 선택창 찾음] 핸들: {file_dialog_hwnd}, 시도: {attempt + 1}")
            # 창이 완전히 뜨고 활성화될 때까지 추가 대기
            time.sleep(0.3)
            break
        time.sleep(0.2)
    
    if not file_dialog_hwnd:
        logging.error("[파일 선택창 찾기 실패]")
        return False
    
    # 열기 창 포커스 유지 (포커스가 풀리지 않도록)
    try:
        win32gui.SetForegroundWindow(file_dialog_hwnd)
        win32gui.ShowWindow(file_dialog_hwnd, 5)  # SW_SHOW
        time.sleep(0.2)
        logging.info(f"[포커스 설정] 파일 선택창 포커스 설정 완료")
    except Exception as e:
        logging.warning(f"[포커스 설정 실패] {e}")
    
    # 파일 선택창 정보 확인
    try:
        dialog_title = win32gui.GetWindowText(file_dialog_hwnd)
        dialog_rect = win32gui.GetWindowRect(file_dialog_hwnd)
        is_visible = win32gui.IsWindowVisible(file_dialog_hwnd)
        is_enabled = win32gui.IsWindowEnabled(file_dialog_hwnd)
        logging.info(f"[파일 선택창 정보] 제목: {dialog_title}, Rect: {dialog_rect}, Visible: {is_visible}, Enabled: {is_enabled}")
    except Exception as e:
        logging.error(f"[파일 선택창 정보 확인 실패] {e}")
    
    # Edit 컨트롤 찾아서 파일 경로 입력 (포커싱 최소화)
    edit_hwnd = None
    edit_count = 0
    def find_edit(hwnd_child, _):
        nonlocal edit_hwnd, edit_count
        class_name = win32gui.GetClassName(hwnd_child)
        if class_name == "Edit":
            edit_count += 1
            # 첫 번째 Edit 컨트롤 사용
            if not edit_hwnd:
                edit_hwnd = hwnd_child
        return True
    
    win32gui.EnumChildWindows(file_dialog_hwnd, find_edit, None)
    logging.info(f"[Edit 컨트롤 검색] 찾은 Edit 개수: {edit_count}, 사용할 핸들: {edit_hwnd}")
    
    if not edit_hwnd:
        logging.error("[Edit 컨트롤 찾기 실패]")
        return False
    
    # Edit 컨트롤 정보 확인
    try:
        edit_text_before = win32gui.GetWindowText(edit_hwnd)
        edit_rect = win32gui.GetWindowRect(edit_hwnd)
        edit_visible = win32gui.IsWindowVisible(edit_hwnd)
        edit_enabled = win32gui.IsWindowEnabled(edit_hwnd)
        logging.info(f"[Edit 컨트롤 정보] 기존 텍스트: {edit_text_before}, Rect: {edit_rect}, Visible: {edit_visible}, Enabled: {edit_enabled}")
    except Exception as e:
        logging.error(f"[Edit 컨트롤 정보 확인 실패] {e}")
    
    # 포커스 확인
    try:
        focused_hwnd = win32gui.GetFocus()
        focused_class = win32gui.GetClassName(focused_hwnd) if focused_hwnd else None
        logging.info(f"[포커스 확인] 현재 포커스 핸들: {focused_hwnd}, 클래스: {focused_class}, Edit 핸들과 일치: {focused_hwnd == edit_hwnd}")
    except Exception as e:
        logging.error(f"[포커스 확인 실패] {e}")
    
    # 파일 경로 입력 시도
    try:
        logging.info(f"[텍스트 입력 시도] 경로: {file_path}")
        
        # 열기 창 포커스 재확인 및 유지 (포커스가 풀리지 않도록)
        try:
            win32gui.SetForegroundWindow(file_dialog_hwnd)
            win32gui.ShowWindow(file_dialog_hwnd, 5)  # SW_SHOW
            time.sleep(0.1)
        except:
            pass
        
        # 포커스를 Edit 컨트롤로 명시적으로 설정
        try:
            win32gui.SetFocus(edit_hwnd)
            time.sleep(0.2)  # 포커스 안정화 대기 (0.1 -> 0.2)
            focused_hwnd = win32gui.GetFocus()
            logging.info(f"[포커스 설정] Edit 핸들: {edit_hwnd}, 현재 포커스: {focused_hwnd}, 성공: {focused_hwnd == edit_hwnd}")
            
            # 포커스가 Edit에 없으면 재시도
            if focused_hwnd != edit_hwnd:
                time.sleep(0.2)
                win32gui.SetForegroundWindow(file_dialog_hwnd)
                win32gui.SetFocus(edit_hwnd)
                time.sleep(0.2)
                focused_hwnd = win32gui.GetFocus()
                logging.info(f"[포커스 재설정] Edit 핸들: {edit_hwnd}, 현재 포커스: {focused_hwnd}, 성공: {focused_hwnd == edit_hwnd}")
        except Exception as e:
            logging.warning(f"[포커스 설정 실패] {e}")
        
        # 방법 1: 클립보드 사용 (붙여넣기)
        try:
            import win32clipboard
            win32clipboard.OpenClipboard()
            win32clipboard.EmptyClipboard()
            win32clipboard.SetClipboardText(file_path)
            win32clipboard.CloseClipboard()
            time.sleep(0.1)
            
            # Ctrl+V 전송
            win32api.keybd_event(win32con.VK_CONTROL, 0, 0, 0)
            win32api.keybd_event(ord('V'), 0, 0, 0)
            time.sleep(0.05)
            win32api.keybd_event(ord('V'), 0, win32con.KEYEVENTF_KEYUP, 0)
            win32api.keybd_event(win32con.VK_CONTROL, 0, win32con.KEYEVENTF_KEYUP, 0)
            time.sleep(0.2)
            
            # 입력 확인
            edit_text_after = win32gui.GetWindowText(edit_hwnd)
            logging.info(f"[클립보드 붙여넣기 결과] 입력된 텍스트: {edit_text_after}, 성공: {edit_text_after == file_path}")
            
            if edit_text_after == file_path:
                logging.info("[클립보드 붙여넣기 성공]")
            else:
                raise Exception("클립보드 붙여넣기 실패")
        except Exception as e:
            logging.warning(f"[클립보드 붙여넣기 실패] {e}, SetWindowText로 재시도")
            
            # 방법 2: SetWindowText
            win32gui.SetWindowText(edit_hwnd, file_path)
            time.sleep(0.1)
            
            # 입력 확인
            edit_text_after = win32gui.GetWindowText(edit_hwnd)
            logging.info(f"[SetWindowText 결과] 입력된 텍스트: {edit_text_after}, 성공: {edit_text_after == file_path}")
            
            if edit_text_after != file_path:
                # 방법 3: SendMessage로 시도
                logging.info("[SendMessage로 재시도]")
                win32gui.SendMessage(edit_hwnd, win32con.WM_SETTEXT, 0, file_path)
                time.sleep(0.1)
                edit_text_after = win32gui.GetWindowText(edit_hwnd)
                logging.info(f"[SendMessage 결과] 입력된 텍스트: {edit_text_after}")
        
        # 포커스 재확인
        try:
            focused_hwnd_after = win32gui.GetFocus()
            active_hwnd_after = win32gui.GetForegroundWindow()
            active_title_after = win32gui.GetWindowText(active_hwnd_after)
            logging.info(f"[입력 후 포커스] 포커스 핸들: {focused_hwnd_after}, Edit 핸들과 일치: {focused_hwnd_after == edit_hwnd}")
            logging.info(f"[입력 후 활성 창] 핸들: {active_hwnd_after}, 제목: {active_title_after}")
        except Exception as e:
            logging.warning(f"[포커스 확인 실패] {e}")
        
        # Enter 키 전송 (포커스가 Edit에 있는지 확인 후)
        logging.info("[Enter 키 전송 시작]")
        try:
            # 포커스가 Edit에 없으면 다시 설정
            current_focus = win32gui.GetFocus()
            if current_focus != edit_hwnd:
                logging.warning(f"[포커스 재설정] 현재 포커스: {current_focus}, Edit: {edit_hwnd}")
                win32gui.SetFocus(edit_hwnd)
                time.sleep(0.1)
        except:
            pass
        
        win32api.keybd_event(0x0D, 0, 0, 0)  # VK_RETURN
        time.sleep(0.05)
        win32api.keybd_event(0x0D, 0, win32con.KEYEVENTF_KEYUP, 0)
        time.sleep(0.5)
        
        # Enter 후 파일 선택창이 닫혔는지 확인
        try:
            still_exists = win32gui.IsWindow(file_dialog_hwnd) and win32gui.IsWindowVisible(file_dialog_hwnd)
            logging.info(f"[Enter 후 확인] 파일 선택창 여전히 존재: {still_exists}")
        except:
            pass
        
        logging.info("[파일 선택창 처리 완료]")
        return True
    except Exception as e:
        logging.error(f"[파일 경로 입력 실패] {e}")
        import traceback
        logging.error(traceback.format_exc())
        return False

def main():
    """메인 함수"""
    if len(sys.argv) < 4:
        return
    
    # 인자 파싱
    action = sys.argv[1]  # "add", "register", "file"
    template_path = sys.argv[2] if len(sys.argv) > 2 and sys.argv[2] else None  # 템플릿 이미지 경로 (이미지 첨부용)
    file_path = sys.argv[3] if len(sys.argv) > 3 else None  # 파일 경로
    logs_dir = sys.argv[4] if len(sys.argv) > 4 else "."  # 로그 디렉토리
    
    if action == "file":
        # 파일 첨부: 열기 창이 뜨면 경로 입력 및 Enter
        if file_path:
            # 파일 선택창 찾기 (최대 10초 대기)
            file_dialog_hwnd = None
            for attempt in range(50):  # 10초 대기 (0.2초 * 50)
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
                time.sleep(0.2)
            
            if file_dialog_hwnd:
                # 3초 대기 후 경로 입력 및 Enter
                time.sleep(3.0)
                handle_file_dialog_simple(file_path)
        return
    
    # 이미지 첨부 창 찾기 (여러 창이 있을 수 있으므로 가장 최근 창 찾기)
    hwnd = None
    all_hwnds = []
    
    # 모든 예스파일 이미지 첨부 창 찾기
    def find_all_windows(hwnd_test, _):
        try:
            if win32gui.IsWindowVisible(hwnd_test):
                class_name = win32gui.GetClassName(hwnd_test)
                title = win32gui.GetWindowText(hwnd_test)
                if class_name == "#32770" and title == "예스파일 - 이미지 첨부":
                    all_hwnds.append(hwnd_test)
        except:
            pass
        return True
    
    for attempt in range(20):  # 최대 4초 대기
        all_hwnds = []
        win32gui.EnumWindows(find_all_windows, None)
        if all_hwnds:
            # 가장 최근에 생성된 창 선택 (handle이 큰 것)
            hwnd = max(all_hwnds)
            break
        time.sleep(0.2)
    
    if not hwnd:
        # 기존 방식으로도 시도
        hwnd = find_yesfile_image_window(timeout=5)
    
    if not hwnd:
        return
    
    # 포그라운드로 가져오기
    if not bring_to_front(hwnd, retry=5):
        return
    
    if action == "add":
        # 이미지추가 버튼 클릭
        success, result = click_button(hwnd, template_path, logs_dir, "add", confidence=0.88)
        if not success:
            # 재시도
            for conf in [0.85, 0.8, 0.75, 0.7]:
                success, result = click_button(hwnd, template_path, logs_dir, f"add_retry_{conf}", confidence=conf)
                if success:
                    break
        
        if success:
            # 3초 대기 (파일 선택창이 뜰 시간)
            time.sleep(3.0)
            
            # 파일 경로 입력 및 Enter (간단하게 처리)
            if file_path:
                handle_file_dialog_simple(file_path)
    
    elif action == "register":
        # 등록하기 버튼 클릭
        success, result = click_button(hwnd, template_path, logs_dir, "register", confidence=0.88)
        if not success:
            # 재시도
            for conf in [0.85, 0.8, 0.75, 0.7]:
                success, result = click_button(hwnd, template_path, logs_dir, f"register_retry_{conf}", confidence=conf)
                if success:
                    break

if __name__ == "__main__":
    try:
        main()
    except:
        pass


