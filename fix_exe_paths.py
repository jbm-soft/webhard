# -*- coding: utf-8 -*-
"""
EXE 환경에서 경로 문제를 해결하기 위한 유틸리티
"""
import sys
from pathlib import Path

# PyInstaller로 빌드된 경우와 일반 실행의 경로 처리
if getattr(sys, 'frozen', False):
    # EXE로 빌드된 경우: EXE 파일의 디렉토리를 기준으로
    BASE_DIR = Path(sys.executable).parent
else:
    # 일반 실행: 스크립트 파일 기준
    BASE_DIR = Path(__file__).resolve().parents[1]

def get_base_dir():
    """기본 디렉토리 반환"""
    return BASE_DIR

def get_assets_dir():
    """assets 디렉토리 반환"""
    return BASE_DIR / "assets"

def get_logs_dir():
    """logs 디렉토리 반환 (없으면 생성)"""
    logs_dir = BASE_DIR / "logs"
    logs_dir.mkdir(parents=True, exist_ok=True)
    return logs_dir

def get_sites_dir():
    """sites 디렉토리 반환"""
    return BASE_DIR / "sites"

def get_data_dir():
    """data 디렉토리 반환"""
    return BASE_DIR / "data"

def get_configs_dir():
    """configs 디렉토리 반환"""
    return BASE_DIR / "configs"

def get_schemas_dir():
    """schemas 디렉토리 반환"""
    return BASE_DIR / "schemas"

def get_themes_dir():
    """themes 디렉토리 반환"""
    return BASE_DIR / "themes"

def get_app_dir():
    """app 디렉토리 반환"""
    return BASE_DIR / "app"

