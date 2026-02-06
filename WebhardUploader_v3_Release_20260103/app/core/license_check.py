"""
라이센스 체크 모듈
Google Sheets 기반 라이센스 관리
Google Sheets의 A1 셀에 날짜(YYYY-MM-DD 형식)를 입력하여 관리
"""
from datetime import datetime
import os
import json
from pathlib import Path

try:
    import requests
    HAS_REQUESTS = True
except ImportError:
    HAS_REQUESTS = False


# Google Sheets 설정
# 시트를 "웹에 게시"하면 CSV 형식으로 접근 가능
GOOGLE_SHEETS_ID = "1TXuJ_I-I2WTP-e8iAysiSkblq17F0ziVcKdxfSIU-t4"  # 시트 ID
GOOGLE_SHEETS_CSV_URL = f"https://docs.google.com/spreadsheets/d/{GOOGLE_SHEETS_ID}/gviz/tq?tqx=out:csv&sheet=0"
LICENSE_CACHE_FILE = Path("configs/license_cache.json")
LICENSE_CACHE_DURATION = 3600  # 1시간 캐시
# 테스트용 라이센스: 2026년 1월 6일까지
DEFAULT_EXPIRY_DATE = datetime(2026, 1, 6, 23, 59, 59)


def get_expiry_date():
    """만료일 반환 (Google Sheets 우선, 없으면 기본값)"""
    # 1. Google Sheets에서 라이센스 정보 가져오기 시도
    sheets_expiry = _get_google_sheets_expiry()
    if sheets_expiry:
        return sheets_expiry
    
    # 2. 캐시 파일에서 가져오기
    cached_expiry = _get_cached_license_expiry()
    if cached_expiry:
        return cached_expiry
    
    # 3. 기본값 (2025년 12월 31일 23:59:59)
    return DEFAULT_EXPIRY_DATE


def _get_google_sheets_expiry():
    """Google Sheets에서 라이센스 만료일 가져오기 (A1 셀)"""
    if not HAS_REQUESTS:
        return None
    
    try:
        # 캐시가 최신이면 캐시 사용
        if LICENSE_CACHE_FILE.exists():
            cache_data = json.loads(LICENSE_CACHE_FILE.read_text(encoding='utf-8'))
            cache_time = datetime.fromisoformat(cache_data.get('cached_at', ''))
            if (datetime.now() - cache_time).total_seconds() < LICENSE_CACHE_DURATION:
                expiry_str = cache_data.get('expiry_date')
                if expiry_str:
                    return datetime.fromisoformat(expiry_str)
        
        # Google Sheets에서 CSV 형식으로 가져오기
        response = requests.get(GOOGLE_SHEETS_CSV_URL, timeout=5)
        
        if response.status_code == 200:
            # CSV 파싱 (첫 번째 행, 첫 번째 열 = A1)
            import csv
            import io
            csv_data = response.text
            csv_reader = csv.reader(io.StringIO(csv_data))
            first_row = next(csv_reader, None)
            
            if first_row and len(first_row) > 0:
                expiry_str = first_row[0].strip()  # A1 셀 값
                
                # 빈 값이면 무시
                if not expiry_str:
                    return None
                
                # 날짜 형식 파싱 (YYYY-MM-DD)
                try:
                    # 여러 날짜 형식 시도
                    date_formats = ["%Y-%m-%d", "%Y/%m/%d", "%Y.%m.%d"]
                    expiry_date = None
                    
                    for fmt in date_formats:
                        try:
                            expiry_date = datetime.strptime(expiry_str, fmt)
                            break
                        except ValueError:
                            continue
                    
                    if expiry_date:
                        # 시간을 23:59:59로 설정
                        expiry_date = expiry_date.replace(hour=23, minute=59, second=59)
                        # 캐시에 저장
                        _save_license_cache(expiry_date)
                        return expiry_date
                except Exception as e:
                    # 날짜 파싱 실패 시 무시
                    pass
    except Exception as e:
        # 네트워크 오류 등은 무시하고 로컬 값 사용
        pass
    
    return None


def _get_cached_license_expiry():
    """캐시 파일에서 라이센스 만료일 가져오기"""
    try:
        if LICENSE_CACHE_FILE.exists():
            cache_data = json.loads(LICENSE_CACHE_FILE.read_text(encoding='utf-8'))
            expiry_str = cache_data.get('expiry_date')
            if expiry_str:
                expiry_date = datetime.fromisoformat(expiry_str)
                # 캐시가 너무 오래되었으면 무시 (7일 이상)
                cache_time = datetime.fromisoformat(cache_data.get('cached_at', ''))
                if (datetime.now() - cache_time).total_seconds() < 7 * 24 * 3600:
                    return expiry_date
    except Exception:
        pass
    
    return None


def _save_license_cache(expiry_date: datetime):
    """라이센스 정보를 캐시 파일에 저장"""
    try:
        LICENSE_CACHE_FILE.parent.mkdir(parents=True, exist_ok=True)
        cache_data = {
            'expiry_date': expiry_date.isoformat(),
            'cached_at': datetime.now().isoformat()
        }
        LICENSE_CACHE_FILE.write_text(json.dumps(cache_data, indent=2), encoding='utf-8')
    except Exception:
        pass


def is_license_valid():
    """라이센스 유효성 확인"""
    expiry_date = get_expiry_date()
    now = datetime.now()
    return now < expiry_date


def get_license_info():
    """라이센스 정보 반환"""
    expiry_date = get_expiry_date()
    is_valid = is_license_valid()
    days_remaining = (expiry_date - datetime.now()).days
    
    # Google Sheets 사용 여부 확인
    sheets_expiry = _get_google_sheets_expiry()
    license_type = "Google Sheets 라이센스" if sheets_expiry else "기본 라이센스"
    
    return {
        "is_valid": is_valid,
        "expiry_date": expiry_date.strftime("%Y-%m-%d %H:%M:%S"),
        "days_remaining": days_remaining,
        "type": license_type,
        "expiry_date_fixed": expiry_date.strftime("%Y-%m-%d"),
        "sheets_url": f"https://docs.google.com/spreadsheets/d/{GOOGLE_SHEETS_ID}/edit"
    }
