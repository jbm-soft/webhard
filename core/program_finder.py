"""
네이티브 업로드 프로그램 경로 자동 탐색
"""
import os
from pathlib import Path
from typing import Optional, List, Callable
import threading

def find_bigfile_program() -> Optional[str]:
    """빅파일 업로드 프로그램 경로 찾기"""
    # 제외할 파일 목록
    exclude_names = ["UploadUninstall.exe", "Uninstall.exe", "uninstall.exe"]
    
    # 우선순위: BigFileUploader.exe > BigFileUploadAuto.exe > 기타 .exe (제외 목록 제외)
    preferred_names = ["BigFileUploader.exe", "BigFileUploadAuto.exe"]
    
    # 환경 변수에서 사용자명 가져오기
    username = os.environ.get('USERNAME') or os.environ.get('USER')
    
    # BigFile 폴더 경로들
    bigfile_dirs = []
    if username:
        bigfile_dirs.append(Path(f'C:\\Users\\{username}\\AppData\\Local\\BigFile'))
    
    localappdata = os.environ.get('LOCALAPPDATA', '')
    if localappdata:
        bigfile_dirs.append(Path(localappdata) / 'BigFile')
    
    # 1. 우선순위 파일명으로 검색
    for bigfile_dir in bigfile_dirs:
        if bigfile_dir.exists():
            for exe_name in preferred_names:
                exe_path = bigfile_dir / exe_name
                if exe_path.exists():
                    return str(exe_path)
    
    # 2. 일반적인 설치 경로에서 우선순위 파일명 검색
    common_paths = [
        Path(os.environ.get('LOCALAPPDATA', '')) / 'BigFile' / 'BigFileUploader.exe',
        Path(os.environ.get('LOCALAPPDATA', '')) / 'BigFile' / 'BigFileUploadAuto.exe',
        Path(os.environ.get('APPDATA', '')) / 'BigFile' / 'BigFileUploader.exe',
        Path(os.environ.get('APPDATA', '')) / 'BigFile' / 'BigFileUploadAuto.exe',
        Path(os.environ.get('ProgramFiles', '')) / 'BigFile' / 'BigFileUploader.exe',
        Path(os.environ.get('ProgramFiles(x86)', '')) / 'BigFile' / 'BigFileUploader.exe',
        Path.home() / 'AppData' / 'Local' / 'BigFile' / 'BigFileUploader.exe',
        Path.home() / 'AppData' / 'Local' / 'BigFile' / 'BigFileUploadAuto.exe',
    ]
    
    for path in common_paths:
        if path and path.exists():
            return str(path)
    
    # 3. BigFile 디렉토리 내에서 제외 목록을 제외한 모든 .exe 검색
    for bigfile_dir in bigfile_dirs:
        if bigfile_dir.exists():
            for exe_file in bigfile_dir.glob('*.exe'):
                if exe_file.name not in exclude_names:
                    return str(exe_file)
    
    return None

def find_filecity_program() -> Optional[str]:
    """파일시티 업로드 프로그램 경로 찾기"""
    possible_paths = [
        # 일반적인 설치 경로 (C 드라이브 직접 경로 추가)
        Path(r'C:\Program Files (x86)\FileCity Smart Upload\FileCitySU.exe'),
        Path(r'C:\Program Files\FileCity Smart Upload\FileCitySU.exe'),
        Path(r'C:\Program Files (x86)\FileCity\FileCitySU.exe'),
        Path(r'C:\Program Files\FileCity\FileCitySU.exe'),
        Path(os.environ.get('ProgramFiles(x86)', '')) / 'FileCity Smart Upload' / 'FileCitySU.exe',
        Path(os.environ.get('ProgramFiles', '')) / 'FileCity Smart Upload' / 'FileCitySU.exe',
        Path(os.environ.get('ProgramFiles(x86)', '')) / 'FileCity' / 'FileCitySU.exe',
        Path(os.environ.get('ProgramFiles', '')) / 'FileCity' / 'FileCitySU.exe',
        # AppData 경로
        Path(os.environ.get('LOCALAPPDATA', '')) / 'FileCity' / 'FileCityUploader.exe',
        Path(os.environ.get('LOCALAPPDATA', '')) / 'FileCity' / 'FileCitySU.exe',
        Path(os.environ.get('APPDATA', '')) / 'FileCity' / 'FileCityUploader.exe',
        Path(os.environ.get('APPDATA', '')) / 'FileCity' / 'FileCitySU.exe',
        Path.home() / 'AppData' / 'Local' / 'FileCity' / 'FileCityUploader.exe',
        Path.home() / 'AppData' / 'Local' / 'FileCity' / 'FileCitySU.exe',
    ]
    
    username = os.environ.get('USERNAME') or os.environ.get('USER')
    if username:
        possible_paths.insert(0, Path(f'C:\\Users\\{username}\\AppData\\Local\\FileCity\\FileCityUploader.exe'))
        possible_paths.insert(1, Path(f'C:\\Users\\{username}\\AppData\\Local\\FileCity\\FileCitySU.exe'))
    
    for path in possible_paths:
        if path and path.exists():
            return str(path)
    
    # 고급 검색 시도
    return find_program_advanced('파일시티', ['FileCitySU.exe', 'FileCityUploader.exe'])

def find_me2disk_program() -> Optional[str]:
    """미투디스크 업로드 프로그램 경로 찾기"""
    possible_paths = [
        # 일반적인 설치 경로 (C 드라이브 직접 경로 추가)
        Path(r'C:\Program Files (x86)\Me2disk Smart Upload\Me2diskSU.exe'),
        Path(r'C:\Program Files\Me2disk Smart Upload\Me2diskSU.exe'),
        Path(r'C:\Program Files (x86)\Me2disk\Me2diskSU.exe'),
        Path(r'C:\Program Files\Me2disk\Me2diskSU.exe'),
        Path(os.environ.get('ProgramFiles(x86)', '')) / 'Me2disk Smart Upload' / 'Me2diskSU.exe',
        Path(os.environ.get('ProgramFiles', '')) / 'Me2disk Smart Upload' / 'Me2diskSU.exe',
        Path(os.environ.get('ProgramFiles(x86)', '')) / 'Me2disk' / 'Me2diskSU.exe',
        Path(os.environ.get('ProgramFiles', '')) / 'Me2disk' / 'Me2diskSU.exe',
        # AppData 경로
        Path(os.environ.get('LOCALAPPDATA', '')) / 'Me2disk' / 'Me2diskUploader.exe',
        Path(os.environ.get('LOCALAPPDATA', '')) / 'Me2disk' / 'Me2diskSU.exe',
        Path(os.environ.get('APPDATA', '')) / 'Me2disk' / 'Me2diskUploader.exe',
        Path(os.environ.get('APPDATA', '')) / 'Me2disk' / 'Me2diskSU.exe',
        Path.home() / 'AppData' / 'Local' / 'Me2disk' / 'Me2diskUploader.exe',
        Path.home() / 'AppData' / 'Local' / 'Me2disk' / 'Me2diskSU.exe',
    ]
    
    username = os.environ.get('USERNAME') or os.environ.get('USER')
    if username:
        possible_paths.insert(0, Path(f'C:\\Users\\{username}\\AppData\\Local\\Me2disk\\Me2diskUploader.exe'))
        possible_paths.insert(1, Path(f'C:\\Users\\{username}\\AppData\\Local\\Me2disk\\Me2diskSU.exe'))
    
    for path in possible_paths:
        if path and path.exists():
            return str(path)
    
    # 고급 검색 시도
    return find_program_advanced('미투디스크', ['Me2diskSU.exe', 'Me2diskUploader.exe'])

def find_filecast_program() -> Optional[str]:
    """파일캐스트 Smart Uploader 경로 찾기"""
    possible_paths = [
        # 일반적인 설치 경로 (C 드라이브 직접 경로 추가)
        Path(r'C:\Program Files (x86)\FileCast Smart Upload\FileCastSU.exe'),
        Path(r'C:\Program Files\FileCast Smart Upload\FileCastSU.exe'),
        Path(r'C:\Program Files (x86)\FileCast\FileCastSU.exe'),
        Path(r'C:\Program Files\FileCast\FileCastSU.exe'),
        Path(os.environ.get('ProgramFiles(x86)', '')) / 'FileCast Smart Upload' / 'FileCastSU.exe',
        Path(os.environ.get('ProgramFiles', '')) / 'FileCast Smart Upload' / 'FileCastSU.exe',
        Path(os.environ.get('ProgramFiles(x86)', '')) / 'FileCast' / 'FileCastSU.exe',
        Path(os.environ.get('ProgramFiles', '')) / 'FileCast' / 'FileCastSU.exe',
        # AppData 경로
        Path(os.environ.get('LOCALAPPDATA', '')) / 'FileCast' / 'FileCastSU.exe',
        Path(os.environ.get('APPDATA', '')) / 'FileCast' / 'FileCastSU.exe',
        Path.home() / 'AppData' / 'Local' / 'FileCast' / 'FileCastSU.exe',
    ]
    
    username = os.environ.get('USERNAME') or os.environ.get('USER')
    if username:
        possible_paths.insert(0, Path(f'C:\\Users\\{username}\\AppData\\Local\\FileCast\\FileCastSU.exe'))
    
    for path in possible_paths:
        if path and path.exists():
            return str(path)
    
    # 고급 검색 시도
    return find_program_advanced('파일캐스트', ['FileCastSU.exe'])

def find_program_by_name(program_name: str) -> Optional[str]:
    """프로그램 이름으로 경로 찾기"""
    name_lower = program_name.lower()
    
    if '빅파일' in name_lower or 'bigfile' in name_lower:
        return find_bigfile_program()
    elif '파일시티' in name_lower or 'filecity' in name_lower:
        return find_filecity_program()
    elif '미투디스크' in name_lower or 'me2disk' in name_lower:
        return find_me2disk_program()
    elif '파일캐스트' in name_lower or 'filecast' in name_lower:
        return find_filecast_program()
    
    return None

# search_program_in_directory는 위에서 재정의됨

def find_program_advanced(program_name: str, exe_names: List[str]) -> Optional[str]:
    """고급 검색: 여러 디렉토리에서 검색"""
    search_dirs = [
        Path(os.environ.get('LOCALAPPDATA', '')),
        Path(os.environ.get('APPDATA', '')),
        Path(os.environ.get('ProgramFiles', '')),
        Path(os.environ.get('ProgramFiles(x86)', '')),
        Path.home() / 'AppData' / 'Local',
        Path.home() / 'AppData' / 'Roaming',
    ]
    
    for exe_name in exe_names:
        for search_dir in search_dirs:
            if search_dir.exists():
                result = search_program_in_directory(search_dir, exe_name)
                if result:
                    return result
    
    return None

def get_username() -> Optional[str]:
    """현재 사용자명 가져오기 (여러 방법 시도)"""
    # 방법 1: 환경 변수에서 가져오기
    username = os.environ.get('USERNAME') or os.environ.get('USER')
    if username:
        return username
    
    # 방법 2: 홈 디렉토리 경로에서 추출
    try:
        home_path = Path.home()
        # C:\\Users\\username 형태에서 사용자명 추출
        if 'Users' in str(home_path):
            parts = home_path.parts
            users_index = None
            for i, part in enumerate(parts):
                if part == 'Users':
                    users_index = i
                    break
            if users_index is not None and users_index + 1 < len(parts):
                return parts[users_index + 1]
    except Exception:
        pass
    
    return None

def get_all_user_directories() -> List[Path]:
    r"""C:\Users 아래의 모든 사용자 디렉토리 가져오기"""
    users_dir = Path('C:\\Users')
    user_dirs = []
    
    if not users_dir.exists():
        return user_dirs
    
    try:
        for item in users_dir.iterdir():
            if item.is_dir():
                # 시스템 디렉토리는 제외
                if item.name not in ['Public', 'Default', 'Default User', 'All Users']:
                    user_dirs.append(item)
    except (PermissionError, OSError):
        pass
    
    return user_dirs

def search_program_in_c_drive(exe_names: List[str], progress_callback: Optional[Callable[[str], None]] = None, 
                               stop_event: Optional[threading.Event] = None) -> Optional[str]:
    """
    C 드라이브 전체에서 프로그램 검색 (이미지에 보인 경로 패턴 우선 검색)
    
    Args:
        exe_names: 검색할 실행 파일 이름 리스트
        progress_callback: 진행 상황 콜백 함수 (현재 경로 전달)
        stop_event: 검색 중지 이벤트
    
    Returns:
        찾은 프로그램 경로 또는 None
    """
    c_drive = Path('C:\\')
    if not c_drive.exists():
        return None
    
    # 제외할 디렉토리 (검색 속도 향상)
    exclude_dirs = {
        'Windows', 'ProgramData', '$Recycle.Bin', 'System Volume Information',
        'Recovery', 'Boot', 'PerfLogs', 'swapfile.sys', 'hiberfil.sys',
        'pagefile.sys', 'DumpStack.log', 'DumpStack.log.tmp'
    }
    
    # ==========================================
    # 1단계: 이미지에 보인 경로 패턴 우선 검색
    # ==========================================
    username = get_username()
    all_users = get_all_user_directories()
    
    # 우선 검색할 경로 패턴 (이미지 기반)
    priority_paths = []
    
    # exe 이름에 따라 경로 패턴 생성
    for exe_name in exe_names:
        exe_lower = exe_name.lower()
        
        # FileCastSU.exe
        if 'filecast' in exe_lower:
            priority_paths.extend([
                c_drive / 'Program Files (x86)' / 'FileCast Smart Upload' / exe_name,
                c_drive / 'Program Files' / 'FileCast Smart Upload' / exe_name,
            ])
        
        # Me2diskSU.exe
        elif 'me2disk' in exe_lower:
            priority_paths.extend([
                c_drive / 'Program Files (x86)' / 'Me2disk Smart Upload' / exe_name,
                c_drive / 'Program Files' / 'Me2disk Smart Upload' / exe_name,
            ])
        
        # FileCitySU.exe
        elif 'filecity' in exe_lower:
            priority_paths.extend([
                c_drive / 'Program Files (x86)' / 'FileCity Smart Upload' / exe_name,
                c_drive / 'Program Files' / 'FileCity Smart Upload' / exe_name,
            ])
        
        # BigFile 관련 exe
        elif 'bigfile' in exe_lower:
            # 현재 사용자 경로
            if username:
                priority_paths.append(
                    c_drive / 'Users' / username / 'AppData' / 'Local' / 'BigFile' / exe_name
                )
            
            # 모든 사용자 경로 검색
            for user_dir in all_users:
                priority_paths.append(user_dir / 'AppData' / 'Local' / 'BigFile' / exe_name)
    
    # 우선 경로 검색
    for path in priority_paths:
        if stop_event and stop_event.is_set():
            return None
        
        if path.exists():
            if progress_callback:
                progress_callback(f"찾음: {path}")
            return str(path)
    
    # ==========================================
    # 2단계: 일반적인 설치 디렉토리에서 검색
    # ==========================================
    priority_dirs = [
        c_drive / 'Program Files (x86)',
        c_drive / 'Program Files',
        c_drive / 'Users',
        c_drive / 'ProgramData',
    ]
    
    for priority_dir in priority_dirs:
        if stop_event and stop_event.is_set():
            return None
            
        if priority_dir.exists():
            if progress_callback:
                progress_callback(f"검색 중: {priority_dir}")
            
            for exe_name in exe_names:
                result = search_program_in_directory(priority_dir, exe_name, exclude_dirs, stop_event)
                if result:
                    return result
    
    # ==========================================
    # 3단계: C 드라이브 루트에서 검색 (마지막 수단)
    # ==========================================
    if progress_callback:
        progress_callback("C 드라이브 전체 검색 중...")
    
    for exe_name in exe_names:
        if stop_event and stop_event.is_set():
            return None
        
        # C 드라이브 루트의 직접 하위 디렉토리만 검색 (전체 검색은 너무 느림)
        try:
            for item in c_drive.iterdir():
                if stop_event and stop_event.is_set():
                    return None
                
                if item.is_dir() and item.name not in exclude_dirs:
                    if progress_callback:
                        progress_callback(f"검색 중: {item}")
                    
                    result = search_program_in_directory(item, exe_name, exclude_dirs, stop_event)
                    if result:
                        return result
        except (PermissionError, OSError):
            # 접근 권한이 없는 디렉토리는 건너뛰기
            continue
    
    return None

def search_program_in_directory(directory: Path, exe_name: str, exclude_dirs: Optional[set] = None, 
                                stop_event: Optional[threading.Event] = None, max_depth: int = 5) -> Optional[str]:
    """
    디렉토리에서 실행 파일 검색 (재귀적, 깊이 제한)
    
    Args:
        directory: 검색할 디렉토리
        exe_name: 검색할 실행 파일 이름
        exclude_dirs: 제외할 디렉토리 이름 집합
        stop_event: 검색 중지 이벤트
        max_depth: 최대 검색 깊이
    
    Returns:
        찾은 프로그램 경로 또는 None
    """
    if not directory.exists() or max_depth <= 0:
        return None
    
    if exclude_dirs is None:
        exclude_dirs = set()
    
    try:
        # 현재 디렉토리에서 직접 검색
        for item in directory.iterdir():
            if stop_event and stop_event.is_set():
                return None
            
            if item.is_file() and item.name.lower() == exe_name.lower():
                return str(item)
        
        # 하위 디렉토리 재귀 검색
        for item in directory.iterdir():
            if stop_event and stop_event.is_set():
                return None
            
            if item.is_dir() and item.name not in exclude_dirs:
                # Program Files 같은 큰 디렉토리는 깊이 제한
                if 'Program Files' in str(item) or 'Users' in str(item):
                    if max_depth <= 2:  # Program Files는 깊이 제한
                        continue
                
                result = search_program_in_directory(item, exe_name, exclude_dirs, stop_event, max_depth - 1)
                if result:
                    return result
    except (PermissionError, OSError):
        # 접근 권한이 없는 디렉토리는 건너뛰기
        pass
    except Exception:
        # 기타 오류는 무시하고 계속
        pass
    
    return None

