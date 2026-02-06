"""
경로 헬퍼 모듈 - EXE 환경과 로컬 환경 모두 지원
"""
import sys
from pathlib import Path

def get_base_dir() -> Path:
    """
    프로젝트 루트 디렉토리를 반환 (EXE 환경과 로컬 환경 모두 지원)
    
    Returns:
        Path: 프로젝트 루트 디렉토리
    """
    if getattr(sys, 'frozen', False):
        # EXE 환경: EXE 파일이 있는 디렉토리
        exe_dir = Path(sys.executable).parent
        # sites 폴더가 있으면 그 디렉토리가 BASE_DIR
        if (exe_dir / "sites").exists():
            return exe_dir
        # _internal 폴더가 있으면 상위 디렉토리
        if (exe_dir / "_internal").exists():
            return exe_dir
        return exe_dir
    else:
        # 로컬 환경: path_helper.py는 app/utils/path_helper.py에 있으므로
        # parents[2]로 프로젝트 루트를 찾음
        current = Path(__file__).resolve()
        # app/utils/path_helper.py -> app/utils -> app -> 프로젝트 루트
        project_root = current.parents[2]
        
        # 프로젝트 루트에 sites 폴더가 있고, app 폴더도 있으면 확정
        # (app/sites가 아닌 프로젝트 루트/sites를 찾아야 함)
        if (project_root / "sites").exists() and (project_root / "app").exists():
            # sites.yaml 파일이 있는지 확인 (app/sites가 아닌 프로젝트 루트/sites)
            if (project_root / "sites" / "sites.yaml").exists():
                return project_root
        
        # sites 폴더를 찾을 때까지 상위로 이동 (fallback)
        # 단, app/sites는 무시하고 프로젝트 루트/sites만 찾음
        search_path = project_root
        for _ in range(5):
            # app 폴더가 없는 경우만 프로젝트 루트로 인정
            if (search_path / "sites").exists() and not (search_path / "app" / "sites").exists():
                # sites.yaml 파일이 있는지 확인
                if (search_path / "sites" / "sites.yaml").exists():
                    return search_path
            parent = search_path.parent
            if parent == search_path:
                break
            search_path = parent
        
        # 찾지 못하면 기본값 (project_root 반환)
        return project_root

def get_script_path(script_name: str) -> Path:
    """
    스크립트 파일 경로를 반환 (EXE 환경과 로컬 환경 모두 지원)
    
    Args:
        script_name: 스크립트 파일명 (예: "yesfile_image_uploader.py")
    
    Returns:
        Path: 스크립트 파일 경로
    """
    base_dir = get_base_dir()
    script_path = base_dir / script_name
    
    # EXE 환경에서 스크립트가 없으면 _internal 폴더에서 찾기
    if getattr(sys, 'frozen', False) and not script_path.exists():
        internal_path = base_dir / "_internal" / script_name
        if internal_path.exists():
            return internal_path
    
    return script_path

def get_assets_path(asset_name: str) -> Path:
    """
    assets 파일 경로를 반환 (EXE 환경과 로컬 환경 모두 지원)
    
    Args:
        asset_name: assets 파일명 (예: "yesfile_1.png")
    
    Returns:
        Path: assets 파일 경로
    """
    base_dir = get_base_dir()
    assets_path = base_dir / "assets" / asset_name
    
    # EXE 환경에서 assets가 없으면 _internal 폴더에서 찾기
    if getattr(sys, 'frozen', False) and not assets_path.exists():
        internal_path = base_dir / "_internal" / "assets" / asset_name
        if internal_path.exists():
            return internal_path
    
    return assets_path

# 전역 변수로 BASE_DIR 제공 (하위 호환성)
BASE_DIR = get_base_dir()
