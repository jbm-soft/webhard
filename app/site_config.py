
from pathlib import Path
import yaml, json
BASE = Path(__file__).resolve().parents[2]
SITES_YAML = BASE / "sites" / "sites.yaml"
ACCTS_YAML = BASE / "sites" / "accounts.yaml"
FAV_JSON = BASE / "data" / "favorites.json"
def _load_yaml(path, default):
    if not path.exists(): return default
    with path.open("r", encoding="utf-8") as f:
        data = yaml.safe_load(f) or default
    return data
def _save_yaml(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        yaml.safe_dump(data, f, allow_unicode=True, sort_keys=False)
def load_sites_yaml(): return _load_yaml(SITES_YAML, [])
def save_sites_yaml(d): _save_yaml(SITES_YAML, d)
def load_accounts_yaml(): return _load_yaml(ACCTS_YAML, {})
def save_accounts_yaml(d): _save_yaml(ACCTS_YAML, d)
def load_favorites():
    if not FAV_JSON.exists(): return []
    try: return json.loads(FAV_JSON.read_text(encoding="utf-8"))
    except Exception: return []
def save_favorites(arr):
    FAV_JSON.parent.mkdir(parents=True, exist_ok=True)
    FAV_JSON.write_text(json.dumps(arr, ensure_ascii=False, indent=2), encoding="utf-8")
