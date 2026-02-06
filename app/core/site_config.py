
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

SITES_DIR = BASE / "sites"

SITES_YAML = SITES_DIR / "sites.yaml"
ACCTS_YAML = SITES_DIR / "accounts.yaml"
CATS_YAML  = SITES_DIR / "categories.yaml"
CFG_YAML   = SITES_DIR / "config.yaml"

def _ensure_file(path, default):
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(yaml.safe_dump(default, allow_unicode=True, sort_keys=False), encoding="utf-8")

def load_yaml(path, default):
    _ensure_file(path, default)
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f) or default

def save_yaml(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        yaml.safe_dump(data, f, allow_unicode=True, sort_keys=False)

def load_sites(): return load_yaml(SITES_YAML, [])
def save_sites(data): save_yaml(SITES_YAML, data)
def load_accounts(): return load_yaml(ACCTS_YAML, {})
def save_accounts(data): save_yaml(ACCTS_YAML, data)
def load_categories(): return load_yaml(CATS_YAML, {})
def load_config(): 
    return load_yaml(CFG_YAML, {
        "settings_a": {
            "move_to_named_folder": False,
            "split_register": False,
            "bundle_register": False,
            "img_all_as_snapshot": True,
            "img_in_images_as_content": True,
            "snapshot_view": True,
            "snapshot_disabled": False,
            "snap_cols": 2,
            "snap_rows": 3,
            "snap_count": 6,
            "snap_location": "in_folder"
        },
        "settings_b": {
            "gap_per_file": 10,
            "gap_per_site": 30,
            "retry_max": 2,
            "retry_gap": 15,
            "dup_policy": "건너뛰기",
            "auto_free_promo": True,
            "auto_paid_promo": False
        },
        "favorites": []
    })
def save_config(cfg): save_yaml(CFG_YAML, cfg)
