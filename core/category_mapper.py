"""
카테고리 매핑 유틸리티
각 사이트별로 비슷한 카테고리를 자동으로 매칭
"""
from core.categories import CATEGORIES

# 대표 카테고리 매핑 (메가파일 기준)
STANDARD_CATEGORIES = {
    "영화": ["영화", "MOV", "MVO"],
    "드라마": ["드라마", "DRA"],
    "동영상": ["동영상", "방송", "MED"],
    "게임": ["게임", "GME"],
    "애니": ["애니", "ANI"],
    "유틸": ["유틸", "UTL", "유틸리티"],
    "만화": ["만화", "CAT"],
    "문서": ["문서", "도서", "DOC"],
    "교육": ["교육", "EDU"],
    "이미지": ["이미지", "IMG"],
    "기타": ["기타", "ETC"],
    "성인": ["성인", "ADT"]
}

def find_similar_category(target_site, source_main, source_sub=""):
    """
    소스 사이트의 카테고리를 타겟 사이트의 유사한 카테고리로 매핑
    
    Args:
        target_site: 타겟 사이트명
        source_main: 소스 대분류
        source_sub: 소스 소분류 (선택)
    
    Returns:
        (target_main, target_sub) 튜플, 매칭 실패 시 (None, None)
    """
    if target_site not in CATEGORIES:
        return None, None
    
    target_cats = CATEGORIES[target_site]
    
    # 1. 정확한 매칭 시도
    if source_main in target_cats:
        if source_sub:
            subs = target_cats[source_main]
            # 소분류도 정확히 매칭
            if source_sub in subs:
                return source_main, source_sub
            # 유사한 소분류 찾기
            for sub in subs:
                if source_sub in sub or sub in source_sub:
                    return source_main, sub
            # 소분류가 없으면 첫 번째 소분류 사용
            if subs:
                return source_main, subs[0]
        else:
            # 소분류가 없으면 첫 번째 소분류 사용
            if target_cats[source_main]:
                return source_main, target_cats[source_main][0]
            return source_main, None
    
    # 2. 표준 카테고리 매핑을 통한 매칭
    for std_main, variants in STANDARD_CATEGORIES.items():
        if source_main in variants:
            # 표준 카테고리로 변환 후 타겟 사이트에서 찾기
            if std_main in target_cats:
                if source_sub:
                    subs = target_cats[std_main]
                    # 유사한 소분류 찾기
                    for sub in subs:
                        if source_sub in sub or sub in source_sub:
                            return std_main, sub
                    if subs:
                        return std_main, subs[0]
                else:
                    if target_cats[std_main]:
                        return std_main, target_cats[std_main][0]
                    return std_main, None
    
    # 3. 부분 매칭 시도
    for target_main in target_cats.keys():
        if source_main in target_main or target_main in source_main:
            if source_sub:
                subs = target_cats[target_main]
                for sub in subs:
                    if source_sub in sub or sub in source_sub:
                        return target_main, sub
                if subs:
                    return target_main, subs[0]
            else:
                if target_cats[target_main]:
                    return target_main, target_cats[target_main][0]
                return target_main, None
    
    # 4. 기본값 반환 (첫 번째 카테고리)
    if target_cats:
        first_main = list(target_cats.keys())[0]
        if target_cats[first_main]:
            return first_main, target_cats[first_main][0]
        return first_main, None
    
    return None, None


def get_category_mapping_info(source_site, source_main, source_sub, target_site):
    """
    카테고리 매핑 정보를 설명 텍스트로 반환
    
    Returns:
        매핑 설명 문자열
    """
    target_main, target_sub = find_similar_category(target_site, source_main, source_sub)
    
    if target_main:
        if target_sub:
            return f"{source_site}: {source_main} > {source_sub} → {target_site}: {target_main} > {target_sub}"
        else:
            return f"{source_site}: {source_main} → {target_site}: {target_main}"
    else:
        return f"{target_site}: 자동 매칭 실패 (기본값 사용)"

