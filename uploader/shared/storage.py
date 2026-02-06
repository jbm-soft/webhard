# -*- coding: utf-8 -*-
import csv, json, keyring
from pathlib import Path
from typing import List, Tuple, Iterable, Optional
try:
    from .constants import SERVICE_PREFIX
except ImportError:
    from shared.constants import SERVICE_PREFIX
APP_DIR = Path.home() / ".webhard_uploader"
APP_DIR.mkdir(exist_ok=True)
CSV_PATH = APP_DIR / "accounts.csv"
JSON_PATH = APP_DIR / "settings.json"
def save_accounts_to_keyring(rows: Iterable[Tuple[str,str,str]]) -> int:
    cnt = 0
    for site, user, pw in rows:
        if not site or not user or not pw: continue
        service = f"{SERVICE_PREFIX}:{site}"
        keyring.set_password(service, user, pw)
        cnt += 1
    return cnt
def load_account_from_keyring(site: str, username: str) -> Optional[str]:
    service = f"{SERVICE_PREFIX}:{site}"
    return keyring.get_password(service, username)
def export_accounts_csv(rows: Iterable[Tuple[str,str,str]], path: Path | None = None):
    path = Path(path) if path else CSV_PATH
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f); w.writerow(["site","username","password"])
        for site, user, pw in rows: w.writerow([site, user, pw])
def import_accounts_csv(path: Path | None = None) -> List[Tuple[str,str,str]]:
    path = Path(path) if path else CSV_PATH
    rows = []
    if not path.exists(): return rows
    with open(path, "r", encoding="utf-8-sig") as f:
        rdr = csv.DictReader(f)
        for row in rdr:
            rows.append((row.get("site",""), row.get("username",""), row.get("password","")))
    return rows
def save_settings(obj: dict):
    JSON_PATH.write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding="utf-8")
def load_settings() -> dict:
    if JSON_PATH.exists():
        try: return json.loads(JSON_PATH.read_text(encoding="utf-8"))
        except Exception: pass
    return {}
