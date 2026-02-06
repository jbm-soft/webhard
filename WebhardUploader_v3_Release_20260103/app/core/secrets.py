import os, yaml, pathlib

_DEFAULTS = {
    "megafile":   {"url": "https://www.megafile.co.kr", "id": "", "pw": ""},
    "smartfile":  {"url": "http://smartfile.co.kr",      "id": "", "pw": ""},
    "bigfile":    {"url": "http://www.bigfile.co.kr",    "id": "", "pw": ""},
    "filecity":   {"url": "https://www.filecity.co.kr",  "id": "", "pw": ""},
    "me2disk":    {"url": "http://me2disk.com",          "id": "", "pw": ""},
    "filejo":     {"url": "http://www.filejo.com",       "id": "", "pw": ""},
    "sharebox":   {"url": "http://sharebox.co.kr",       "id": "", "pw": ""},
    "filesun":    {"url": "http://www.filesun.com",      "id": "", "pw": ""},
    "filecast":   {"url": "https://filecast.co.kr/",     "id": "", "pw": ""},
    "filemong":   {"url": "https://filemong.com/",       "id": "", "pw": ""},
    "filestar":   {"url": "https://filestar.co.kr/",     "id": "", "pw": ""},
    "ssadafile":  {"url": "https://ssadafile.com/",      "id": "", "pw": ""},
    "yesfile":    {"url": "https://www.yesfile.com/",    "id": "", "pw": ""},
}

def _secrets_path():
    return pathlib.Path("secrets.yaml")

def load_secrets():
    p = _secrets_path()
    if not p.exists():
        save_secrets(_DEFAULTS)
        return _DEFAULTS.copy()
    try:
        data = yaml.safe_load(p.read_text(encoding="utf-8")) or {}
    except Exception:
        data = {}
    merged = {**_DEFAULTS, **data}
    for k, v in _DEFAULTS.items():
        if k not in merged:
            merged[k] = v
        else:
            for kk in ("url","id","pw"):
                if kk not in merged[k]:
                    merged[k][kk] = ""
    return merged

def save_secrets(data):
    p = _secrets_path()
    yaml.safe_dump(data, p.open("w", encoding="utf-8"), allow_unicode=True, sort_keys=True)
