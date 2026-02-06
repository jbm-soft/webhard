# 파일명: close_megafile_dialog_admin.py
# 메가파일 파일/폴더 선택창 닫기 (모듈화 버전 - 메인 앱에서 import하여 사용)
"""
이 모듈은 메가파일 파일/폴더 선택창을 닫는 기능을 제공합니다.
메인 앱에서 직접 import하여 함수를 호출하거나,
명령줄에서 독립적으로 실행할 수 있습니다.

사용 예시 (모듈로 사용):
    from close_megafile_dialog_admin import close_megafile_dialog
    
    # 메가파일 파일/폴더 선택창 닫기
    success = close_megafile_dialog(
        mega_close_path="assets/mega_close.png",
        debug_dir="logs/megafile_debug"
    )

사용 예시 (명령줄):
    python close_megafile_dialog_admin.py "assets/mega_close.png" "logs/megafile_debug"
"""
import sys
import time
import logging
import json
import os
from pathlib import Path
from datetime import datetime
from typing import Optional, Tuple

# Windows 모듈 import
try:
    import win32gui
    import win32api
    import win32con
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
    from pywinauto import Desktop, Application
    HAS_PYWINAUTO = True
except ImportError:
    HAS_PYWINAUTO = False


def _setup_logging(log_dir: Optional[str] = None) -> logging.Logger:
    """로깅 설정"""
    logger = logging.getLogger("megafile_close")
    logger.setLevel(logging.DEBUG)
    
    # 기존 핸들러 제거
    for handler in logger.handlers[:]:
        logger.removeHandler(handler)
    
    # 콘솔 핸들러
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(logging.Formatter('%(asctime)s - %(message)s'))
    logger.addHandler(console_handler)
    
    # 파일 핸들러
    if log_dir:
        try:
            os.makedirs(log_dir, exist_ok=True)
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            log_file = os.path.join(log_dir, f"megafile_close_log_{timestamp}.txt")
            file_handler = logging.FileHandler(log_file, encoding='utf-8')
            file_handler.setLevel(logging.DEBUG)
            file_handler.setFormatter(logging.Formatter('%(asctime)s - %(levelname)s - %(message)s'))
            logger.addHandler(file_handler)
        except:
            pass
    
    return logger


def _save_debug_image(
    screenshot_bgr: np.ndarray,
    click_x: int,
    click_y: int,
    template_bbox: Tuple[int, int, int, int],
    save_path: str,
    logger: Optional[logging.Logger] = None
) -> bool:
    """디버그 이미지 저장"""
    try:
        if not HAS_CV2:
            return False
        
        debug_img = screenshot_bgr.copy()
        
        # 템플릿 영역 표시
        if template_bbox:
            x, y, w, h = template_bbox
            cv2.rectangle(debug_img, (x, y), (x + w, y + h), (0, 0, 255), 2)
        
        # 클릭 좌표 표시
        if click_x is not None and click_y is not None:
            cv2.circle(debug_img, (click_x, click_y), 10, (255, 0, 0), 2)
            cv2.line(debug_img, (click_x - 15, click_y), (click_x + 15, click_y), (255, 0, 0), 2)
            cv2.line(debug_img, (click_x, click_y - 15), (click_x, click_y + 15), (255, 0, 0), 2)
            cv2.putText(debug_img, f"({click_x}, {click_y})", (click_x + 15, click_y - 15),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 0, 0), 1)
        
        os.makedirs(os.path.dirname(save_path), exist_ok=True)
        cv2.imwrite(str(save_path), debug_img)
        
        if logger:
            logger.info(f"📸 디버그 이미지 저장: {save_path}")
        return True
    except Exception as e:
        if logger:
            logger.error(f"디버그 이미지 저장 실패: {e}")
        return False


# ============================================================================
# 공개 API 함수 (메인 앱에서 직접 호출)
# ============================================================================

def close_megafile_dialog(
    mega_close_path: str,
    debug_dir: Optional[str] = None
) -> bool:
    """
    이미지 서칭으로 메가파일 파일/폴더 선택창 닫기
    
    Args:
        mega_close_path: mega_close.png 템플릿 이미지 경로
        debug_dir: 디버그 로그/이미지 저장 디렉토리
    
    Returns:
        bool: 성공 여부
    """
    # 디버그 디렉토리 기본값
    if not debug_dir:
        debug_dir = os.path.join(os.path.dirname(mega_close_path), "megafile_debug")
    
    logger = _setup_logging(debug_dir)
    logger.info("🔥 [메가파일 다이얼로그 닫기] 시작")
    
    # 필수 모듈 확인
    if not HAS_WIN32:
        logger.error("❌ win32 모듈이 필요합니다")
        return False
    
    if not HAS_CV2 or not HAS_PYAUTOGUI:
        logger.error("❌ cv2 또는 pyautogui 모듈이 필요합니다")
        return False
    
    if not HAS_PYWINAUTO:
        logger.error("❌ pywinauto 모듈이 필요합니다")
        return False
    
    # 템플릿 이미지 확인
    if not os.path.exists(mega_close_path):
        logger.error(f"❌ mega_close.png 파일을 찾을 수 없습니다: {mega_close_path}")
        return False
    
    logger.info(f"🔍 mega_close.png 경로: {mega_close_path}")
    os.makedirs(debug_dir, exist_ok=True)
    
    # 창 찾기
    logger.info("🔍 '파일/폴더 선택창' 찾는 중...")
    dialog = None
    hwnd = None
    
    backends = ["uia", "win32"]
    
    for backend in backends:
        try:
            app = Desktop(backend=backend)
            title_patterns = [
                ".*파일/폴더 선택창.*",
                ".*파일.*선택.*",
                ".*폴더.*선택.*",
                ".*열기.*",
                ".*Open.*"
            ]
            
            for pattern in title_patterns:
                try:
                    test_dialog = app.window(title_re=pattern)
                    if test_dialog.exists(timeout=3):
                        window_text = test_dialog.window_text()
                        if any(kw in window_text for kw in ["파일", "폴더", "선택", "열기", "Open"]):
                            dialog = test_dialog
                            hwnd = dialog.handle
                            logger.info(f"✅ 창 발견 ({backend}): {window_text} (HWND: {hwnd})")
                            break
                except:
                    continue
            
            if dialog:
                break
        except Exception as e:
            logger.warning(f"⚠️ {backend} 백엔드 실패: {e}")
            continue
    
    if not dialog or not hwnd:
        logger.warning("⚠️ '파일/폴더 선택창'을 찾을 수 없습니다")
        return False
    
    # 창 포커스 설정 (여러 방법 시도)
    focus_success = False
    try:
        logger.info("🎯 창에 포커스 설정 중...")
        
        # 방법 1: pywinauto set_focus
        try:
            dialog.set_focus()
            time.sleep(0.2)
            focus_success = True
            logger.info("✅ pywinauto set_focus 성공")
        except Exception as e1:
            logger.warning(f"⚠️ pywinauto set_focus 실패: {e1}")
        
        # 방법 2: ShowWindow + SetForegroundWindow (최소화 복원 후 포커스)
        if not focus_success:
            try:
                # 최소화 상태면 복원
                win32gui.ShowWindow(hwnd, win32con.SW_RESTORE)
                time.sleep(0.1)
                # 포커스 가져오기
                win32gui.SetForegroundWindow(hwnd)
                time.sleep(0.2)
                focus_success = True
                logger.info("✅ ShowWindow + SetForegroundWindow 성공")
            except Exception as e2:
                logger.warning(f"⚠️ ShowWindow 방법 실패: {e2}")
        
        # 방법 3: AttachThreadInput을 사용한 강제 포커스
        if not focus_success:
            try:
                import ctypes
                user32 = ctypes.windll.user32
                
                # 현재 스레드와 대상 창의 스레드를 연결
                current_thread = user32.GetCurrentThreadId()
                target_thread = user32.GetWindowThreadProcessId(hwnd, None)
                
                if current_thread != target_thread:
                    user32.AttachThreadInput(current_thread, target_thread, True)
                    time.sleep(0.05)
                
                # 포커스 설정
                user32.SetForegroundWindow(hwnd)
                user32.BringWindowToTop(hwnd)
                user32.SetFocus(hwnd)
                time.sleep(0.2)
                
                if current_thread != target_thread:
                    user32.AttachThreadInput(current_thread, target_thread, False)
                
                focus_success = True
                logger.info("✅ AttachThreadInput 방법 성공")
            except Exception as e3:
                logger.warning(f"⚠️ AttachThreadInput 방법 실패: {e3}")
        
        # 방법 4: Alt 키 트릭 (Windows가 포커스 전환을 허용하도록)
        if not focus_success:
            try:
                import ctypes
                user32 = ctypes.windll.user32
                
                # Alt 키 누르기 (포커스 전환 허용)
                user32.keybd_event(0x12, 0, 0, 0)  # Alt down
                time.sleep(0.05)
                user32.keybd_event(0x12, 0, 2, 0)  # Alt up
                time.sleep(0.1)
                
                # 다시 포커스 시도
                win32gui.SetForegroundWindow(hwnd)
                time.sleep(0.2)
                focus_success = True
                logger.info("✅ Alt 키 트릭으로 포커스 성공")
            except Exception as e4:
                logger.warning(f"⚠️ Alt 키 트릭 실패: {e4}")
        
        if not focus_success:
            logger.warning("⚠️ 모든 포커스 방법 실패, 클릭 시도는 계속...")
        
        time.sleep(0.3)
    except Exception as e:
        logger.warning(f"⚠️ 포커스 설정 실패: {e}")
    
    # 창 영역 가져오기
    try:
        l, t, r, b = win32gui.GetWindowRect(hwnd)
        window_region = (l, t, r - l, b - t)
        logger.info(f"📐 창 영역: {window_region}")
    except Exception as e:
        logger.error(f"❌ 창 영역 가져오기 실패: {e}")
        return False
    
    # 템플릿 이미지 로드
    template = cv2.imread(mega_close_path, cv2.IMREAD_COLOR)
    if template is None:
        logger.error(f"❌ 템플릿 이미지 로드 실패: {mega_close_path}")
        return False
    
    logger.info(f"🔍 이미지 서칭 시작... (템플릿 크기: {template.shape})")
    
    confidence_levels = [0.9, 0.85, 0.8, 0.75, 0.7, 0.65, 0.6, 0.55, 0.5, 0.45, 0.4, 0.35, 0.3]
    
    for conf in confidence_levels:
        try:
            # 스크린샷
            screenshot = pyautogui.screenshot(region=window_region)
            screenshot_np = np.array(screenshot)
            screenshot_bgr = cv2.cvtColor(screenshot_np, cv2.COLOR_RGB2BGR)
            
            if template.shape[0] > screenshot_bgr.shape[0] or template.shape[1] > screenshot_bgr.shape[1]:
                logger.warning(f"⚠️ 템플릿이 창보다 큼")
                continue
            
            # 템플릿 매칭
            result = cv2.matchTemplate(screenshot_bgr, template, cv2.TM_CCOEFF_NORMED)
            min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(result)
            
            if max_val >= conf:
                h, w = template.shape[:2]
                rel_x = max_loc[0] + w // 2
                rel_y = max_loc[1] + h // 2
                abs_x = l + rel_x
                abs_y = t + rel_y
                
                logger.info(f"✅ 닫기 버튼 발견 (confidence={conf:.2f}, score={max_val:.2f})")
                logger.info(f"   상대 좌표: ({rel_x}, {rel_y})")
                logger.info(f"   절대 좌표: ({abs_x}, {abs_y})")
                
                # 디버그 이미지 저장
                template_bbox = (max_loc[0], max_loc[1], w, h)
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                debug_path = os.path.join(debug_dir, f"megafile_close_debug_{timestamp}.png")
                _save_debug_image(screenshot_bgr, rel_x, rel_y, template_bbox, debug_path, logger)
                
                # 버튼 클릭 시도 (여러 방법 순차 시도)
                click_success = False
                window_closed = False
                
                # 방법 1: SendMessage로 창 내부에 직접 클릭 전달 (가장 신뢰할 수 있음)
                try:
                    logger.info("🖱️ 방법 1: SendMessage 클릭 시도...")
                    import ctypes
                    
                    # 클라이언트 좌표 계산 (창 기준)
                    client_x = rel_x
                    client_y = rel_y
                    lparam = client_y << 16 | client_x
                    
                    # WM_LBUTTONDOWN = 0x0201, WM_LBUTTONUP = 0x0202
                    ctypes.windll.user32.SendMessageW(hwnd, 0x0201, 0x0001, lparam)
                    time.sleep(0.05)
                    ctypes.windll.user32.SendMessageW(hwnd, 0x0202, 0x0000, lparam)
                    time.sleep(0.3)
                    logger.info("✅ SendMessage 클릭 완료")
                    
                    # 창이 닫혔는지 확인
                    if not win32gui.IsWindow(hwnd):
                        window_closed = True
                        click_success = True
                except Exception as e:
                    logger.warning(f"⚠️ SendMessage 클릭 실패: {e}")
                
                # 방법 2: PostMessage (비동기 방식)
                if not window_closed:
                    try:
                        logger.info("🖱️ 방법 2: PostMessage 클릭 시도...")
                        import ctypes
                        
                        client_x = rel_x
                        client_y = rel_y
                        lparam = client_y << 16 | client_x
                        
                        ctypes.windll.user32.PostMessageW(hwnd, 0x0201, 0x0001, lparam)
                        time.sleep(0.05)
                        ctypes.windll.user32.PostMessageW(hwnd, 0x0202, 0x0000, lparam)
                        time.sleep(0.3)
                        logger.info("✅ PostMessage 클릭 완료")
                        
                        if not win32gui.IsWindow(hwnd):
                            window_closed = True
                            click_success = True
                    except Exception as e:
                        logger.warning(f"⚠️ PostMessage 클릭 실패: {e}")
                
                # 방법 3: pywinauto click_input (창에 직접 클릭)
                if not window_closed:
                    try:
                        logger.info("🖱️ 방법 3: pywinauto click_input 시도...")
                        app_win = Application(backend="win32").connect(handle=hwnd)
                        dlg_win = app_win.window(handle=hwnd)
                        dlg_win.set_focus()
                        time.sleep(0.2)
                        dlg_win.click_input(coords=(rel_x, rel_y))
                        click_success = True
                        time.sleep(0.3)
                        logger.info("✅ pywinauto 클릭 완료")
                        
                        if not win32gui.IsWindow(hwnd):
                            window_closed = True
                    except Exception as e:
                        logger.warning(f"⚠️ pywinauto 클릭 실패: {e}")
                
                # 방법 4: pyautogui (전체 화면 좌표)
                if not window_closed:
                    try:
                        logger.info("🖱️ 방법 4: pyautogui 클릭 시도...")
                        # 먼저 창 활성화 시도
                        try:
                            win32gui.SetForegroundWindow(hwnd)
                            time.sleep(0.2)
                        except:
                            pass
                        
                        pyautogui.moveTo(abs_x, abs_y, duration=0.1)
                        time.sleep(0.1)
                        pyautogui.click(abs_x, abs_y)
                        click_success = True
                        time.sleep(0.3)
                        logger.info("✅ pyautogui 클릭 완료")
                        
                        if not win32gui.IsWindow(hwnd):
                            window_closed = True
                    except Exception as e:
                        logger.warning(f"⚠️ pyautogui 클릭 실패: {e}")
                
                # 방법 5: win32api 마우스 이벤트
                if not window_closed:
                    try:
                        logger.info("🖱️ 방법 5: win32api 클릭 시도...")
                        win32api.SetCursorPos((abs_x, abs_y))
                        time.sleep(0.05)
                        win32api.mouse_event(win32con.MOUSEEVENTF_LEFTDOWN, 0, 0, 0, 0)
                        time.sleep(0.05)
                        win32api.mouse_event(win32con.MOUSEEVENTF_LEFTUP, 0, 0, 0, 0)
                        click_success = True
                        time.sleep(0.3)
                        logger.info("✅ win32api 클릭 완료")
                        
                        if not win32gui.IsWindow(hwnd):
                            window_closed = True
                    except Exception as e:
                        logger.warning(f"⚠️ win32api 클릭 실패: {e}")
                
                # 결과 확인
                if window_closed:
                    logger.info("✅ 파일/폴더 선택창을 닫았습니다!")
                    return True
                
                if click_success:
                    time.sleep(0.5)
                    # 창이 아직 존재하는지 확인
                    try:
                        if not win32gui.IsWindow(hwnd):
                            logger.info("✅ 파일/폴더 선택창을 닫았습니다!")
                            return True
                        if not dialog.exists(timeout=1):
                            logger.info("✅ 파일/폴더 선택창을 닫았습니다!")
                            return True
                    except:
                        # 창이 사라졌을 수 있음
                        logger.info("✅ 파일/폴더 선택창을 닫았습니다! (확인 중 예외)")
                        return True
                    
                    logger.warning("⚠️ 버튼을 클릭했지만 창이 닫히지 않았습니다")
                    logger.info("🔄 다시 클릭 시도 중...")
                    
                    # 추가 클릭 시도 (더블 클릭)
                    try:
                        pyautogui.click(abs_x, abs_y)
                        time.sleep(0.1)
                        pyautogui.click(abs_x, abs_y)
                        time.sleep(0.5)
                        if not win32gui.IsWindow(hwnd):
                            logger.info("✅ 더블 클릭으로 창을 닫았습니다!")
                            return True
                    except:
                        pass
                
                break
        except Exception as e:
            logger.warning(f"⚠️ 이미지 서칭 실패 (confidence={conf}): {e}")
            continue
    
    logger.warning("⚠️ mega_close.png 이미지를 찾을 수 없습니다")
    return False


# ============================================================================
# 명령줄 인터페이스 (하위 호환성 유지)
# ============================================================================

def main():
    """메인 함수 (명령줄 실행용)"""
    # 출력 버퍼링 해제
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(line_buffering=True)
    
    print("🔥 [메가파일 다이얼로그 닫기 스크립트] 실행")
    print(f"📋 인자 개수: {len(sys.argv)}")
    
    mega_close_path = None
    debug_dir = None
    
    if len(sys.argv) >= 2:
        arg1 = sys.argv[1]
        
        # JSON 형식 시도
        try:
            arg1_clean = arg1.strip().strip('"').strip("'")
            if arg1_clean.startswith('{'):
                config = json.loads(arg1_clean)
                mega_close_path = config.get("mega_close_path")
                debug_dir = config.get("debug_dir")
        except:
            pass
        
        # 개별 인자로 처리
        if not mega_close_path:
            mega_close_path = sys.argv[1].strip().strip('"').strip("'") if len(sys.argv) > 1 else None
            debug_dir = sys.argv[2].strip().strip('"').strip("'") if len(sys.argv) > 2 else None
    
    # 자동 탐지
    if not mega_close_path:
        script_dir = Path(__file__).parent
        possible_paths = [
            script_dir / "assets" / "mega_close.png",
        ]
        for p in possible_paths:
            if p.exists():
                mega_close_path = str(p)
                print(f"✅ 자동 탐지된 mega_close.png: {mega_close_path}")
                break
    
    if not mega_close_path:
        print("❌ mega_close.png 경로가 제공되지 않았습니다")
        return False
    
    if not debug_dir:
        debug_dir = os.path.join(os.path.dirname(mega_close_path), "megafile_debug")
    
    # --result-file 인자 처리 (관리자 권한 실행 시)
    result_file = None
    for i, arg in enumerate(sys.argv):
        if arg == "--result-file" and i + 1 < len(sys.argv):
            result_file = sys.argv[i + 1]
            break
    
    try:
        result = close_megafile_dialog(mega_close_path, debug_dir)
        if result:
            print("✅ 성공적으로 완료되었습니다")
        else:
            print("⚠️ 다이얼로그를 닫지 못했습니다")
        
        # 결과 파일에 저장 (관리자 권한 실행 시)
        if result_file:
            try:
                with open(result_file, 'w', encoding='utf-8') as f:
                    json.dump({
                        "success": result,
                        "message": "다이얼로그 닫기 완료" if result else "다이얼로그 닫기 실패"
                    }, f)
            except:
                pass
        
        return result
    except Exception as e:
        print(f"❌ 스크립트 실행 중 오류: {e}")
        
        if result_file:
            try:
                with open(result_file, 'w', encoding='utf-8') as f:
                    json.dump({"success": False, "message": str(e)}, f)
            except:
                pass
        
        return False


if __name__ == "__main__":
    sys.exit(0 if main() else 1)
