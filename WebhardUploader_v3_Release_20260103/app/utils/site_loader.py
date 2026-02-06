from pathlib import Path
import yaml
import sys
import os

# 프로젝트 루트 경로 찾기 (공통 헬퍼 사용)
try:
    from app.utils.path_helper import BASE_DIR as BASE
except ImportError:
    # fallback: 직접 찾기
    if getattr(sys, 'frozen', False):
        BASE = Path(sys.executable).parent
    else:
        # sites 폴더를 찾을 때까지 상위로 이동
        current = Path(__file__).resolve()
        for _ in range(10):
            if (current / "sites").exists():
                BASE = current
                break
            parent = current.parent
            if parent == current:
                BASE = current.parents[2]  # 기본값
                break
            current = parent
        else:
            BASE = Path(__file__).resolve().parents[2]

SITES = BASE / "sites" / "sites.yaml"
ACCTS = BASE / "sites" / "accounts.yaml"

def load_sites()->list:
    if not SITES.exists(): return []
    data = yaml.safe_load(SITES.read_text(encoding="utf-8")) or []
    return data

def load_accounts()->dict:
    if not ACCTS.exists(): return {}
    data = yaml.safe_load(ACCTS.read_text(encoding="utf-8")) or {}
    return data
