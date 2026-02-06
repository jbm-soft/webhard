from pathlib import Path

BASE = Path(__file__).resolve().parents[2]

def asset(name:str)->str:
    p = BASE / "assets" / name
    return str(p)

def data_file(name:str)->str:
    p = BASE / "data" / name
    return str(p)
