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
        # comtypes import 전에 COM 초기화 (pywinauto 오류 방지)
        # comtypes가 자동으로 초기화하기 전에 먼저 초기화
        try:
            import comtypes
            # comtypes의 COM 자동 초기화 비활성화
            comtypes.CoInitialize = lambda: None
            comtypes.CoInitializeEx = lambda x: None
        except:
            pass
        # STA 모드 강제 초기화 (드래그 앤 드롭에 필수)
        ctypes.windll.ole32.CoInitialize(None)
    except Exception:
        # 실패해도 계속 진행 (이미 초기화되었을 수 있음)
        pass

# [2] 그 다음에 PySide6나 다른 무거운 라이브러리를 임포트하세요.
from app.standalone_ui import main

if __name__=='__main__':
    main()
