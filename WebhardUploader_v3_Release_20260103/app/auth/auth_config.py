"""인증 서버 설정"""
from pathlib import Path
import yaml

BASE = Path(__file__).resolve().parents[2]
AUTH_CONFIG_YAML = BASE / "sites" / "auth_config.yaml"

def load_auth_config():
    """인증 서버 설정 로드"""
    default_config = {
        "auth_server": {
            "base_url": "https://your-auth-server.com/api",  # 실제 서버 URL로 변경 필요
            "timeout": 10,
            "check_interval": 86400,  # 24시간 (초 단위)
            "max_retries": 3,
            "retry_delay": 5
        },
        "dev_mode": {
            "enabled": False,  # 개발 모드 (인증 우회)
            "dev_user_id": "test"
        }
    }
    
    if not AUTH_CONFIG_YAML.exists():
        AUTH_CONFIG_YAML.parent.mkdir(parents=True, exist_ok=True)
        with open(AUTH_CONFIG_YAML, 'w', encoding='utf-8') as f:
            yaml.safe_dump(default_config, f, allow_unicode=True, sort_keys=False)
        return default_config
    
    with open(AUTH_CONFIG_YAML, 'r', encoding='utf-8') as f:
        config = yaml.safe_load(f) or {}
    
    # 기본값 병합
    if 'auth_server' not in config:
        config['auth_server'] = default_config['auth_server']
    if 'dev_mode' not in config:
        config['dev_mode'] = default_config['dev_mode']
    
    return config

def save_auth_config(config):
    """인증 서버 설정 저장"""
    AUTH_CONFIG_YAML.parent.mkdir(parents=True, exist_ok=True)
    with open(AUTH_CONFIG_YAML, 'w', encoding='utf-8') as f:
        yaml.safe_dump(config, f, allow_unicode=True, sort_keys=False)


