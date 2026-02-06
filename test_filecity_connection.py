"""
파일시티 네이티브 프로그램 연결 테스트 스크립트
"""
import sys
import os
import time
from pathlib import Path

# Windows 콘솔 인코딩 설정
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

# 프로젝트 루트를 경로에 추가
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from core.program_finder import find_filecity_program

def test_filecity_program():
    print("=" * 60)
    print("파일시티 Smart Uploader 프로그램 찾기 테스트")
    print("=" * 60)
    
    # 1. 프로그램 경로 찾기
    print("\n[1단계] 프로그램 경로 찾기...")
    program_path = find_filecity_program()
    
    if program_path:
        print(f"[OK] 프로그램 경로 발견: {program_path}")
        print(f"   파일 존재 여부: {Path(program_path).exists()}")
    else:
        print("[FAIL] 프로그램을 찾을 수 없습니다")
        print("\n가능한 설치 경로:")
        possible_paths = [
            r'C:\Program Files (x86)\FileCity Smart Upload\FileCitySU.exe',
            r'C:\Program Files\FileCity Smart Upload\FileCitySU.exe',
        ]
        for path in possible_paths:
            exists = Path(path).exists()
            status = "[OK]" if exists else "[X]"
            print(f"   {status} {path}")
        return False
    
    # 2. pywinauto 설치 확인
    print("\n[2단계] pywinauto 설치 확인...")
    try:
        from pywinauto import Application, Desktop
        print("[OK] pywinauto 설치됨")
    except ImportError:
        print("[FAIL] pywinauto가 설치되지 않았습니다")
        print("   설치 명령: pip install pywinauto")
        return False
    
    # 3. 프로그램 실행/연결 테스트
    print("\n[3단계] 프로그램 실행/연결 테스트...")
    try:
        from pywinauto import Application, Desktop
        from pywinauto.findwindows import ElementNotFoundError
        
        # 이미 실행 중인 프로그램에 연결 시도
        try:
            app = Application(backend="uia").connect(title_re=".*파일시티.*Smart.*Uploader.*")
            main_window = app.window(title_re=".*파일시티.*Smart.*Uploader.*")
            print("[OK] 기존 실행 중인 프로그램에 연결 성공")
            print(f"   창 제목: {main_window.window_text()}")
            return True
        except ElementNotFoundError:
            print("   실행 중인 프로그램 없음, 새로 실행 시도...")
        
        # 프로그램 실행
        import subprocess
        print(f"   프로그램 실행 중: {program_path}")
        subprocess.Popen([program_path], shell=False)
        time.sleep(3)  # 프로그램 시작 대기
        
        # 연결 시도
        for attempt in range(10):
            try:
                app = Application(backend="uia").connect(title_re=".*파일시티.*Smart.*Uploader.*")
                main_window = app.window(title_re=".*파일시티.*Smart.*Uploader.*")
                if main_window.exists(timeout=1):
                    print("[OK] 프로그램 실행 및 연결 성공")
                    print(f"   창 제목: {main_window.window_text()}")
                    return True
            except ElementNotFoundError:
                pass
            
            if attempt < 9:
                print(f"   연결 시도 {attempt + 1}/10...")
            time.sleep(0.5)
        
        print("[FAIL] 프로그램 실행 후 연결 실패")
        print("   - 프로그램이 정상적으로 실행되었는지 확인하세요")
        return False
        
    except Exception as e:
        print(f"❌ 오류 발생: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_filecity_uploader():
    print("\n" + "=" * 60)
    print("파일시티 Uploader 클래스 테스트")
    print("=" * 60)
    
    try:
        from app.uploader.filecity_uploader import FilecityUploader
        
        # 테스트 설정
        test_config = {
            "site_key": "파일시티",
            "title": "[테스트] 파일시티 업로드 테스트",
            "files": [],  # 실제 파일 경로 필요
            "category": "",
            "subcategory": "",
            "account": {
                "id": "test_id",
                "password": "test_pw"
            }
        }
        
        uploader = FilecityUploader(test_config)
        print("[OK] FilecityUploader 초기화 성공")
        
        # prepare_upload 테스트 (실제 로그인은 하지 않음)
        print("\n[준비 단계 테스트]...")
        # 실제 파일이 없으면 테스트하지 않음
        print("   [INFO] 실제 업로드는 파일과 계정 정보가 필요합니다")
        
        return True
        
    except Exception as e:
        print(f"[ERROR] 오류 발생: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("\n")
    print("파일시티 네이티브 프로그램 제어 테스트")
    print("=" * 60)
    
    # 프로그램 찾기 및 연결 테스트
    success = test_filecity_program()
    
    if success:
        # Uploader 클래스 테스트
        test_filecity_uploader()
        print("\n" + "=" * 60)
        print("[OK] 기본 연결 테스트 완료!")
        print("=" * 60)
    else:
        print("\n" + "=" * 60)
        print("[FAIL] 프로그램을 찾거나 연결할 수 없습니다")
        print("=" * 60)
        print("\n해결 방법:")
        print("1. 파일시티 Smart Uploader 프로그램이 설치되어 있는지 확인")
        print("2. 프로그램 경로를 수동으로 설정")
        print("3. pywinauto 설치: pip install pywinauto")
    
    try:
        input("\n엔터를 눌러 종료...")
    except EOFError:
        pass  # 비대화형 환경에서는 무시

