"""
실제 업로드 완료 기록 관리
submit_content()가 성공했을 때만 기록
"""
import json
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Any


UPLOAD_HISTORY_FILE = Path(__file__).resolve().parents[2] / "logs" / "upload_history.json"


def load_upload_history() -> List[Dict[str, Any]]:
    """업로드 완료 기록 로드"""
    try:
        if UPLOAD_HISTORY_FILE.exists():
            with open(UPLOAD_HISTORY_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
    except Exception as e:
        print(f"업로드 기록 로드 실패: {e}")
    return []


def save_upload_history(history: List[Dict[str, Any]]):
    """업로드 완료 기록 저장"""
    try:
        UPLOAD_HISTORY_FILE.parent.mkdir(parents=True, exist_ok=True)
        with open(UPLOAD_HISTORY_FILE, 'w', encoding='utf-8') as f:
            json.dump(history, f, ensure_ascii=False, indent=2)
    except Exception as e:
        print(f"업로드 기록 저장 실패: {e}")


def add_upload_record(site_key: str, title: str, files: List[str], timestamp: str = None):
    """실제 업로드 완료 기록 추가 (submit_content 성공 시)"""
    if not timestamp:
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    history = load_upload_history()
    
    record = {
        "timestamp": timestamp,
        "site_key": site_key,
        "title": title,
        "files": files,
        "status": "업로드"  # 실제 업로드 완료 표시
    }
    
    history.append(record)
    save_upload_history(history)
    return record


