"""
경로 헬퍼 모듈 - 프로젝트 루트 디렉토리를 동적으로 찾기
배포 파일(EXE)과 일반 실행 모두에서 동일하게 동작
"""
import sys
from pathlib import Path


def find_base_dir():
    """
    프로젝트 루트 디렉토리를 동적으로 찾기
    
    Returns:
        Path: 프로젝트 루트 디렉토리 경로
    """
    if getattr(sys, 'frozen', False):
        # EXE로 빌드된 경우: EXE 파일의 디렉토리를 기준으로
        base = Path(sys.executable).parent
        # sites 폴더가 있는지 확인
        if (base / "sites").exists():
            return base
        # _internal 폴더가 있으면 그 부모 디렉토리 확인
        if (base / "_internal").exists():
            return base
        return base
    else:
        # 일반 실행: 현재 파일에서 시작해서 sites 폴더를 찾을 때까지 상위로 이동
        # 이 함수가 있는 파일 위치: app/utils/path_helper.py
        current = Path(__file__).resolve()
        max_depth = 10  # 최대 10단계까지 탐색
        for _ in range(max_depth):
            # sites 폴더가 있으면 프로젝트 루트로 간주
            if (current / "sites").exists() and (current / "sites" / "upload_info.yaml").exists():
                return current
            parent = current.parent
            if parent == current:  # 루트 디렉토리에 도달
                break
            current = parent
        # 찾지 못하면 기본값 (app/utils/path_helper.py -> webhard-uploader-v3)
        return current.parents[1]


# 전역 변수로 프로젝트 루트 경로 저장
BASE_DIR = find_base_dir()

