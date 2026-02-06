from __future__ import annotations
from typing import Tuple, Dict, Any
from pathlib import Path
import json
try:
    from PyQt5.QtCore import QSettings
except Exception:
    QSettings = None  # type: ignore

CONFIG_PATH = Path(__file__).resolve().parents[1] / "config" / "accounts.json"

def _read_json() -> Dict[str, Any]:
    try:
        if CONFIG_PATH.exists():
            return json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    except Exception:
        pass
    return {}

def _write_json(data: Dict[str, Any]) -> None:
    try:
        CONFIG_PATH.parent.mkdir(parents=True, exist_ok=True)
        CONFIG_PATH.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    except Exception:
        pass

def get_credentials(site_key: str) -> Tuple[str, str]:
    data = _read_json()
    if site_key in data and isinstance(data[site_key], dict):
        uid = data[site_key].get("id", "") or data[site_key].get("uid", "")
        pw = data[site_key].get("pw", "") or data[site_key].get("password", "")
        if uid or pw:
            return str(uid), str(pw)
    if QSettings is not None:
        st = QSettings("JBMSoft", "WebhardUploader")
        uid = st.value(f"Accounts/{site_key}/id", st.value(f"{site_key}/id", ""))
        pw = st.value(f"Accounts/{site_key}/pw", st.value(f"{site_key}/pw", ""))
        return str(uid or ""), str(pw or "")
    return "", ""

def set_credentials(site_key: str, uid: str, pw: str) -> None:
    data = _read_json()
    data.setdefault(site_key, {})
    data[site_key]["id"] = uid
    data[site_key]["pw"] = pw
    _write_json(data)
    if QSettings is not None:
        st = QSettings("JBMSoft", "WebhardUploader")
        st.setValue(f"Accounts/{site_key}/id", uid)
        st.setValue(f"Accounts/{site_key}/pw", pw)
