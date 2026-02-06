import logging
import sys
from pathlib import Path

_LOGGER = None

def get_logger(name: str = "megafile") -> logging.Logger:
    global _LOGGER
    if _LOGGER is None:
        logger = logging.getLogger(name)
        logger.setLevel(logging.INFO)
        logger.propagate = False

        fmt = logging.Formatter("[%(asctime)s] %(levelname)s %(name)s - %(message)s")

        sh = logging.StreamHandler(sys.stdout)
        sh.setFormatter(fmt)
        logger.addHandler(sh)

        # optional file log
        log_file = Path("./multisite.log")
        try:
            fh = logging.FileHandler(log_file, encoding="utf-8")
            fh.setFormatter(fmt)
            logger.addHandler(fh)
        except Exception:
            pass

        _LOGGER = logger
    return _LOGGER
