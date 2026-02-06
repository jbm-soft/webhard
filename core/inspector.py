
from dataclasses import dataclass, asdict
from typing import Optional
import json
from .login_strategies import do_login, LoginResult

@dataclass
class InspectReport:
    site_key: str
    url: str
    result: str
    detail: str
    used_iframe: Optional[str]
    used_window: Optional[str]
    strategy: Optional[str]
    url_after: Optional[str]

    def to_json(self):
        return json.dumps(asdict(self), ensure_ascii=False, indent=2)

def inspect_site(drv, site_cfg, username: str, password: str, logger) -> InspectReport:
    res: LoginResult = do_login(drv, site_cfg.url, username, password, site_cfg, logger)
    return InspectReport(
        site_key=site_cfg.key, url=site_cfg.url,
        result="OK" if res.ok else "FAIL",
        detail=res.detail, used_iframe=res.used_iframe,
        used_window=res.used_window, strategy=res.strategy,
        url_after=res.url_after
    )
