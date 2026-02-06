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
                BASE = current.parents[1]  # 기본값
                break
            current = parent
        else:
            BASE = Path(__file__).resolve().parents[1]

SITES_YAML = BASE / "sites" / "sites.yaml"
ACCTS_YAML = BASE / "sites" / "accounts.yaml"
FAVS_YAML = BASE / "sites" / "favorites.yaml"

def _load(path, default):
    try:
        if not path.exists(): return default
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
        return data if data is not None else default
    except Exception:
        return default

def _save(path, data):
    path.write_text(yaml.safe_dump(data, allow_unicode=True, sort_keys=False), encoding="utf-8")

def load_sites_yaml(): return _load(SITES_YAML, [])
def save_sites_yaml(data): _save(SITES_YAML, data)

def load_accounts_yaml(): return _load(ACCTS_YAML, {})
def save_accounts_yaml(data): _save(ACCTS_YAML, data)

def load_favorites_yaml(): return _load(FAVS_YAML, [])
def save_favorites_yaml(data): _save(FAVS_YAML, data)

# 사이트별 선택된 카테고리 저장/로드
SITE_CATEGORIES_YAML = BASE / "sites" / "site_categories.yaml"

def load_site_categories_yaml(): 
    """사이트별 선택된 카테고리 로드: {사이트명: {"main": "대분류", "sub": "소분류"}}"""
    return _load(SITE_CATEGORIES_YAML, {})

def save_site_categories_yaml(data): 
    """사이트별 선택된 카테고리 저장"""
    _save(SITE_CATEGORIES_YAML, data)

# 네이티브 프로그램 경로 설정
PROGRAM_PATHS_YAML = BASE / "sites" / "program_paths.yaml"

def load_program_paths_yaml():
    """네이티브 프로그램 경로 로드: {사이트명: "경로"}"""
    return _load(PROGRAM_PATHS_YAML, {})

def save_program_paths_yaml(data):
    """네이티브 프로그램 경로 저장"""
    _save(PROGRAM_PATHS_YAML, data)
