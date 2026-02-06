# app.tabs 패키지 초기화
# PyInstaller가 모든 모듈을 인식하도록 명시적 import

# 모든 탭 모듈을 명시적으로 import하여 PyInstaller가 인식하도록 함
try:
    from . import upload_test_tab
    from . import upload_test_mode_helpers
    from . import upload_worker
except ImportError:
    # PyInstaller 빌드 시에는 실패할 수 있지만, 런타임에는 문제없음
    pass
