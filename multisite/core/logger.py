import logging, os, sys
from logging.handlers import RotatingFileHandler

def get_logger(name: str = "multisite"):
    logger = logging.getLogger(name)
    if logger.handlers:
        return logger
    logger.setLevel(logging.INFO)
    fmt = logging.Formatter("[%(asctime)s] %(levelname)s %(name)s - %(message)s")

    # console
    ch = logging.StreamHandler(sys.stdout)
    ch.setFormatter(fmt)
    logger.addHandler(ch)

    # file
    os.makedirs("_logs", exist_ok=True)
    fh = RotatingFileHandler(os.path.join("_logs", f"{name}.log"), maxBytes=2_000_000, backupCount=2, encoding="utf-8")
    fh.setFormatter(fmt)
    logger.addHandler(fh)

    return logger
