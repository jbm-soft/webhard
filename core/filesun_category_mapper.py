"""
파일썬 카테고리 URL 매핑
각 대분류/소분류 조합에 대한 disk 번호와 category 번호 매핑
"""
FILESUN_CATEGORY_URL_MAP = {
    "영화": {
        "disk": 1,
        "subcategories": {
            "한국영화": 2,
            "액션/전쟁": 3,
            "SF/판타지": 4,
            "공포/스릴러": 5,
            "코미디/드라마": 6,
            "멜로/가족": 7,
            "고화질": 8,
            "일반": 9
        }
    },
    "드라마": {
        "disk": 2,
        "subcategories": {
            "미니시리즈": 1,
            "시트콤": 2,
            "연속극": 3,
            "사극": 4,
            "미국드라마": 5,
            "일본드라마": 6,
            "중국드라마": 8,
            "해외드라마": 9,
            "일반": 7
        }
    },
    "동영상": {
        "disk": 3,
        "subcategories": {
            "오락": 1,
            "스포츠": 2,
            "시사/교양": 3,
            "다큐멘터리": 4,
            "가족/유아": 5,
            "일반": 6
        }
    },
    "게임": {
        "disk": 4,
        "subcategories": {
            "최신게임": 9,
            "액션/롤플레잉": 10,
            "일반": 7,
            "고전/에뮬": 1,
            "가족/유아": 6  # HTML에는 없지만 기존 매핑 유지
        }
    },
    "애니": {
        "disk": 5,
        "subcategories": {
            "극장판": 2,
            "액션/어드벤처": 3,
            "액션/어드벤쳐": 3,  # 오타 대응
            "SF/판타지": 4,
            "연애/코미디": 5,
            "가족/유아": 6,
            "스포츠": 9,
            "일반": 7
        }
    },
    "만화": {
        "disk": 15,
        "subcategories": {
            "순정": 1,
            "일반": 2,
            "BL": 2  # BL도 일반과 동일한 category 번호
        }
    },
    "도서": {
        "disk": 12,
        "subcategories": {
            "잡지": 2,
            "일반": 1
        }
    },
    "교육": {
        "disk": 8,
        "subcategories": {
            "어학": 1,
            "컴퓨터일반": 2,
            "초,중,고학습": 3,
            "유아/아동": 4,
            "일반": 5
        }
    },
    "유틸": {
        "disk": 7,
        "subcategories": {
            "문서": 1,
            "동영상": 2,
            "그래픽": 3,
            "운영체제": 4,
            "시스템": 4,  # HTML 기준: 운영체제와 동일
            "레코딩": 4,  # HTML 기준: 운영체제와 동일
            "일반": 5  # HTML 기준: category=5
        }
    },
    "성인": {
        "disk": 14,
        "subcategories": {
            "성인일반": 5,
            "성인영화": 11,
            "성인게임": 14,
            "성인애니": 15,
            "성인만화": 25,
            "성인도서": 22,
            "성인잡지": 40
        }
    },
    "기타": {
        "disk": 10,
        "subcategories": {
            "이미지": 3,
            "일반": 1
        }
    }
}


def get_filesun_upload_url(main_category, sub_category):
    """
    파일썬의 대분류/소분류에 해당하는 업로드 URL 생성
    
    Args:
        main_category: 대분류 (예: "영화", "드라마")
        sub_category: 소분류 (예: "한국영화", "미니시리즈")
    
    Returns:
        업로드 URL 문자열, 매칭 실패 시 None
    """
    if main_category not in FILESUN_CATEGORY_URL_MAP:
        return None
    
    cat_info = FILESUN_CATEGORY_URL_MAP[main_category]
    disk_num = cat_info["disk"]
    
    # 소분류가 없으면 첫 번째 소분류 사용
    if not sub_category:
        subcategories = cat_info["subcategories"]
        if subcategories:
            # 첫 번째 소분류 사용
            first_sub = list(subcategories.keys())[0]
            category_num = subcategories[first_sub]
        else:
            return None
    else:
        # 정확한 매칭 시도
        subcategories = cat_info["subcategories"]
        if sub_category in subcategories:
            category_num = subcategories[sub_category]
        else:
            # 부분 매칭 시도
            category_num = None
            for sub_key, cat_num in subcategories.items():
                if sub_category in sub_key or sub_key in sub_category:
                    category_num = cat_num
                    break
            
            # 매칭 실패 시 첫 번째 소분류 사용
            if category_num is None:
                if subcategories:
                    first_sub = list(subcategories.keys())[0]
                    category_num = subcategories[first_sub]
                else:
                    return None
    
    return f"https://www.filesun.com/disk/{disk_num}?category={category_num}&mode=write"


def get_filesun_category_info(main_category, sub_category):
    """
    파일썬 카테고리 정보 반환 (디버깅용)
    
    Returns:
        (disk_num, category_num) 튜플, 매칭 실패 시 (None, None)
    """
    if main_category not in FILESUN_CATEGORY_URL_MAP:
        return None, None
    
    cat_info = FILESUN_CATEGORY_URL_MAP[main_category]
    disk_num = cat_info["disk"]
    
    if not sub_category:
        subcategories = cat_info["subcategories"]
        if subcategories:
            first_sub = list(subcategories.keys())[0]
            category_num = subcategories[first_sub]
        else:
            return None, None
    else:
        subcategories = cat_info["subcategories"]
        if sub_category in subcategories:
            category_num = subcategories[sub_category]
        else:
            category_num = None
            for sub_key, cat_num in subcategories.items():
                if sub_category in sub_key or sub_key in sub_category:
                    category_num = cat_num
                    break
            
            if category_num is None:
                if subcategories:
                    first_sub = list(subcategories.keys())[0]
                    category_num = subcategories[first_sub]
                else:
                    return None, None
    
    return disk_num, category_num

