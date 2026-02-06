# 파일명: native_uploader_admin.py
# 네이티브 업로더 작업 (관리자 권한으로 실행)
import sys
import os
import time
import json
import logging
from pathlib import Path

# 로깅 설정
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

try:
    import win32gui
    import win32con
    import win32api
    HAS_WIN32 = True
except ImportError:
    HAS_WIN32 = False
    logger.warning("win32 모듈을 찾을 수 없습니다")

try:
    from pywinauto import Application, Desktop
    HAS_PYWINAUTO = True
except ImportError:
    HAS_PYWINAUTO = False
    logger.error("pywinauto를 찾을 수 없습니다")

# DPI 인식
try:
    import ctypes
    ctypes.windll.user32.SetProcessDPIAware()
except:
    pass

def find_window_by_title(title_patterns, timeout=10):
    """제목 패턴으로 창 찾기"""
    if not HAS_PYWINAUTO:
        return None
    
    start_time = time.time()
    while time.time() - start_time < timeout:
        try:
            # 여러 패턴으로 시도
            for pattern in title_patterns:
                try:
                    app = Application(backend="uia").connect(title_re=pattern, timeout=0.2)
                    logger.info(f"✅ 창 발견 (패턴: {pattern})")
                    return app
                except:
                    try:
                        app = Application(backend="uia").connect(title=pattern, timeout=0.2)
                        logger.info(f"✅ 창 발견 (제목: {pattern})")
                        return app
                    except:
                        pass
        except:
            pass
        time.sleep(0.3)
    
    logger.error(f"❌ {timeout}초 내에 창을 찾을 수 없습니다")
    return None

def find_window_by_process(process_name, timeout=10):
    """프로세스 이름으로 창 찾기"""
    if not HAS_PYWINAUTO:
        return None
    
    try:
        import psutil
        start_time = time.time()
        while time.time() - start_time < timeout:
            for proc in psutil.process_iter(['pid', 'name']):
                try:
                    if proc.info['name'] and process_name.lower() in proc.info['name'].lower():
                        try:
                            app = Application(backend="uia").connect(process=proc.info['pid'], timeout=0.2)
                            logger.info(f"✅ 프로세스로 창 발견 (PID: {proc.info['pid']}, 이름: {proc.info['name']})")
                            return app
                        except:
                            pass
                except:
                    pass
            time.sleep(0.3)
    except ImportError:
        logger.warning("psutil을 찾을 수 없습니다")
    except Exception as e:
        logger.error(f"프로세스 검색 중 오류: {e}")
    
    return None

def bring_window_to_front(hwnd, retry=5):
    """창을 앞으로 가져오기"""
    if not HAS_WIN32:
        return False
    
    for i in range(retry):
        try:
            win32gui.ShowWindow(hwnd, win32con.SW_RESTORE)
            win32gui.SetForegroundWindow(hwnd)
            win32gui.BringWindowToTop(hwnd)
            time.sleep(0.1)
            return True
        except Exception as e:
            logger.debug(f"창 포커스 시도 {i+1}/{retry} 실패: {e}")
            time.sleep(0.2)
    return False

def main():
    """메인 함수"""
    if len(sys.argv) < 3:
        logger.error("사용법: python native_uploader_admin.py <action> <config_json>")
        sys.exit(1)
    
    action = sys.argv[1]
    config_json = sys.argv[2]
    
    try:
        config = json.loads(config_json)
    except Exception as e:
        logger.error(f"설정 JSON 파싱 실패: {e}")
        sys.exit(1)
    
    site_key = config.get('site_key', '')
    program_path = config.get('program_path', '')
    process_name = config.get('process_name', '')
    title_patterns = config.get('title_patterns', [])
    
    logger.info(f"[{site_key}] 관리자 권한 스크립트 시작 (작업: {action})")
    
    if action == "find_window":
        # 창 찾기
        app = None
        
        # 방법 1: 제목 패턴으로 찾기
        if title_patterns:
            app = find_window_by_title(title_patterns, timeout=15)
        
        # 방법 2: 프로세스 이름으로 찾기
        if not app and process_name:
            app = find_window_by_process(process_name, timeout=15)
        
        if app:
            try:
                # 메인 창 가져오기
                main_window = None
                for pattern in title_patterns:
                    try:
                        main_window = app.window(title_re=pattern)
                        if main_window.exists(timeout=0.2):
                            break
                    except:
                        pass
                
                if main_window:
                    # 창을 앞으로 가져오기
                    try:
                        hwnd = main_window.handle
                        bring_window_to_front(hwnd)
                        logger.info(f"[{site_key}] ✅ 창 찾기 및 포커스 성공")
                        sys.exit(0)
                    except Exception as e:
                        logger.error(f"창 포커스 실패: {e}")
                        sys.exit(1)
                else:
                    logger.error("메인 창을 찾을 수 없습니다")
                    sys.exit(1)
            except Exception as e:
                logger.error(f"창 처리 중 오류: {e}")
                sys.exit(1)
        else:
            logger.error(f"[{site_key}] ❌ 창을 찾을 수 없습니다")
            sys.exit(1)
    
    elif action == "launch_program":
        # 프로그램 실행 (관리자 권한)
        if not program_path or not os.path.exists(program_path):
            logger.error(f"프로그램 경로가 유효하지 않습니다: {program_path}")
            sys.exit(1)
        
        try:
            import subprocess
            logger.info(f"[{site_key}] 프로그램 실행 중 (관리자 권한): {program_path}")
            # 관리자 권한으로 실행
            try:
                process = subprocess.Popen([program_path], shell=False)
                logger.info(f"[{site_key}] ✅ 프로그램 실행 완료 (PID: {process.pid})")
                time.sleep(4.0)  # 프로그램 시작 대기 (3초 -> 4초로 증가)
                
                # 프로그램이 실행되었는지 확인
                try:
                    import psutil
                    if psutil.pid_exists(process.pid):
                        logger.info(f"[{site_key}] ✅ 프로세스 실행 확인됨 (PID: {process.pid})")
                    else:
                        logger.warning(f"[{site_key}] ⚠️ 프로세스가 즉시 종료되었습니다")
                except ImportError:
                    logger.debug("psutil을 사용할 수 없어 프로세스 확인을 건너뜁니다")
                
                sys.exit(0)
            except OSError as e:
                if hasattr(e, 'winerror') and e.winerror == 740:
                    # 권한 오류 시 shell=True로 재시도
                    logger.warning(f"[{site_key}] 권한 오류 발생, shell=True로 재시도")
                    process = subprocess.Popen([program_path], shell=True)
                    time.sleep(4.0)
                    logger.info(f"[{site_key}] ✅ 프로그램 실행 완료 (shell=True, PID: {process.pid})")
                    sys.exit(0)
                else:
                    raise
        except Exception as e:
            logger.error(f"프로그램 실행 실패: {e}")
            import traceback
            logger.error(traceback.format_exc())
            sys.exit(1)
    
    else:
        logger.error(f"알 수 없는 작업: {action}")
        sys.exit(1)

if __name__ == "__main__":
    main()

