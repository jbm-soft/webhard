"""인증 서버 통신 클라이언트"""
import requests
import logging
from typing import Optional, Dict, Any
from app.auth.auth_config import load_auth_config

logger = logging.getLogger(__name__)

class AuthClient:
    """인증 서버와 통신하는 클라이언트"""
    
    def __init__(self):
        self.config = load_auth_config()
        self.server_config = self.config.get('auth_server', {})
        self.base_url = self.server_config.get('base_url', '')
        self.timeout = self.server_config.get('timeout', 10)
        self.token = None
        self.user_id = None
    
    def login(self, user_id: str, password: str) -> Dict[str, Any]:
        """
        로그인 인증
        
        Args:
            user_id: 사용자 ID
            password: 비밀번호
            
        Returns:
            {
                "success": bool,
                "token": str (성공 시),
                "message": str (실패 시 오류 메시지)
            }
        """
        try:
            # 개발 모드 체크
            if self.config.get('dev_mode', {}).get('enabled', False):
                logger.warning("⚠️ 개발 모드: 인증 우회")
                self.token = "dev_token"
                self.user_id = user_id
                return {
                    "success": True,
                    "token": "dev_token",
                    "message": "개발 모드 인증 성공"
                }
            
            # 서버에 로그인 요청
            url = f"{self.base_url}/auth/login"
            response = requests.post(
                url,
                json={
                    "user_id": user_id,
                    "password": password
                },
                timeout=self.timeout
            )
            
            if response.status_code == 200:
                data = response.json()
                if data.get('success'):
                    self.token = data.get('token')
                    self.user_id = user_id
                    logger.info(f"✅ 인증 성공: {user_id}")
                    return {
                        "success": True,
                        "token": self.token,
                        "message": "인증 성공"
                    }
                else:
                    error_msg = data.get('message', '인증 실패')
                    logger.error(f"❌ 인증 실패: {error_msg}")
                    return {
                        "success": False,
                        "message": error_msg
                    }
            else:
                error_msg = f"서버 오류: {response.status_code}"
                logger.error(f"❌ {error_msg}")
                return {
                    "success": False,
                    "message": error_msg
                }
                
        except requests.exceptions.Timeout:
            logger.error("❌ 서버 연결 타임아웃")
            return {
                "success": False,
                "message": "서버 연결 시간 초과. 인터넷 연결을 확인하세요."
            }
        except requests.exceptions.ConnectionError:
            logger.error("❌ 서버 연결 실패")
            return {
                "success": False,
                "message": "서버에 연결할 수 없습니다. 인터넷 연결을 확인하세요."
            }
        except Exception as e:
            logger.error(f"❌ 인증 오류: {e}")
            return {
                "success": False,
                "message": f"인증 중 오류 발생: {str(e)}"
            }
    
    def check_status(self) -> Dict[str, Any]:
        """
        상태 확인 (Heartbeat)
        
        Returns:
            {
                "success": bool,
                "status": "active|suspended|expired",
                "message": str
            }
        """
        try:
            # 개발 모드 체크
            if self.config.get('dev_mode', {}).get('enabled', False):
                return {
                    "success": True,
                    "status": "active",
                    "message": "개발 모드"
                }
            
            if not self.token:
                return {
                    "success": False,
                    "status": "expired",
                    "message": "토큰이 없습니다"
                }
            
            # 서버에 상태 확인 요청
            url = f"{self.base_url}/auth/status"
            response = requests.get(
                url,
                headers={"Authorization": f"Bearer {self.token}"},
                timeout=self.timeout
            )
            
            if response.status_code == 200:
                data = response.json()
                status = data.get('status', 'unknown')
                message = data.get('message', '')
                
                logger.info(f"✅ 상태 확인: {status}")
                return {
                    "success": True,
                    "status": status,
                    "message": message
                }
            elif response.status_code == 401:
                # 토큰 만료
                logger.warning("⚠️ 토큰 만료")
                return {
                    "success": False,
                    "status": "expired",
                    "message": "인증 토큰이 만료되었습니다"
                }
            else:
                error_msg = f"서버 오류: {response.status_code}"
                logger.error(f"❌ {error_msg}")
                return {
                    "success": False,
                    "status": "error",
                    "message": error_msg
                }
                
        except requests.exceptions.Timeout:
            logger.error("❌ 상태 확인 타임아웃")
            return {
                "success": False,
                "status": "error",
                "message": "서버 연결 시간 초과"
            }
        except requests.exceptions.ConnectionError:
            logger.error("❌ 상태 확인 연결 실패")
            return {
                "success": False,
                "status": "error",
                "message": "서버에 연결할 수 없습니다"
            }
        except Exception as e:
            logger.error(f"❌ 상태 확인 오류: {e}")
            return {
                "success": False,
                "status": "error",
                "message": f"상태 확인 중 오류: {str(e)}"
            }
    
    def logout(self):
        """로그아웃"""
        try:
            if self.token and not self.config.get('dev_mode', {}).get('enabled', False):
                url = f"{self.base_url}/auth/logout"
                requests.post(
                    url,
                    headers={"Authorization": f"Bearer {self.token}"},
                    timeout=self.timeout
                )
        except Exception as e:
            logger.warning(f"로그아웃 요청 실패: {e}")
        finally:
            self.token = None
            self.user_id = None


