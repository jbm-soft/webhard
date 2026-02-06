"""인증 상태 관리자"""
import logging
from typing import Optional
from PySide6.QtCore import QTimer, QObject, Signal
from PySide6.QtWidgets import QApplication, QMessageBox
from app.auth.auth_client import AuthClient
from app.auth.auth_dialog import AuthDialog

logger = logging.getLogger(__name__)

class AuthManager(QObject):
    """인증 상태를 관리하고 주기적으로 체크하는 매니저"""
    
    # 신호
    auth_failed = Signal(str)  # 인증 실패 시
    suspended = Signal(str)  # 사용 중지 시
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.auth_client = AuthClient()
        self.token = None
        self.user_id = None
        self.timer = QTimer(self)
        self.timer.timeout.connect(self._check_status)
        
        # 체크 간격 설정 (24시간 = 86400초)
        from app.auth.auth_config import load_auth_config
        config = load_auth_config()
        check_interval = config.get('auth_server', {}).get('check_interval', 86400)
        self.timer.setInterval(check_interval * 1000)  # 밀리초 단위
    
    def authenticate(self) -> bool:
        """
        인증 수행 (로그인 다이얼로그 표시)
        
        Returns:
            bool: 인증 성공 여부
        """
        # 개발 모드 체크
        from app.auth.auth_config import load_auth_config
        config = load_auth_config()
        if config.get('dev_mode', {}).get('enabled', False):
            logger.warning("⚠️ 개발 모드: 인증 우회")
            self.token = "dev_token"
            self.user_id = config.get('dev_mode', {}).get('dev_user_id', 'test')
            self._start_periodic_check()
            return True
        
        # 로그인 다이얼로그 표시
        dialog = AuthDialog()
        if dialog.exec() == AuthDialog.Accepted:
            self.token = dialog.get_token()
            self.user_id = dialog.get_user_id()
            self.auth_client.token = self.token
            self.auth_client.user_id = self.user_id
            logger.info(f"✅ 인증 완료: {self.user_id}")
            self._start_periodic_check()
            return True
        else:
            logger.error("❌ 인증 취소 또는 실패")
            return False
    
    def _start_periodic_check(self):
        """주기적 상태 확인 시작"""
        self.timer.start()
        logger.info("✅ 주기적 상태 확인 시작 (24시간마다)")
    
    def _check_status(self):
        """상태 확인 (Heartbeat)"""
        logger.info("🔄 상태 확인 중...")
        result = self.auth_client.check_status()
        
        if not result.get('success'):
            error_msg = result.get('message', '상태 확인 실패')
            logger.error(f"❌ 상태 확인 실패: {error_msg}")
            
            # 재시도 로직
            from app.auth.auth_config import load_auth_config
            config = load_auth_config()
            max_retries = config.get('auth_server', {}).get('max_retries', 3)
            retry_delay = config.get('auth_server', {}).get('retry_delay', 5)
            
            # 재시도는 간단하게 구현 (나중에 개선 가능)
            # 여기서는 즉시 종료하거나 재인증 요구
            QMessageBox.critical(
                None,
                "인증 오류",
                f"상태 확인에 실패했습니다.\n{error_msg}\n\n프로그램을 종료합니다."
            )
            self._shutdown()
            return
        
        status = result.get('status', 'unknown')
        
        if status == 'active':
            logger.info("✅ 정상 사용 가능")
        elif status == 'suspended':
            logger.warning("⚠️ 사용이 중지되었습니다")
            QMessageBox.critical(
                None,
                "사용 중지",
                "서버에서 사용이 중지되었습니다.\n프로그램을 종료합니다."
            )
            self.suspended.emit("사용 중지")
            self._shutdown()
        elif status == 'expired':
            logger.warning("⚠️ 라이센스가 만료되었습니다")
            QMessageBox.critical(
                None,
                "라이센스 만료",
                "라이센스가 만료되었습니다.\n프로그램을 종료합니다."
            )
            self._shutdown()
        else:
            logger.warning(f"⚠️ 알 수 없는 상태: {status}")
    
    def _shutdown(self):
        """프로그램 종료"""
        self.timer.stop()
        self.auth_client.logout()
        QApplication.quit()
    
    def stop(self):
        """인증 관리자 중지"""
        self.timer.stop()
        self.auth_client.logout()


