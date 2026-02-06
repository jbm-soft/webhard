"""
SmartFile 업로드 자동화 모듈
Socket.IO 기반 로컬 업로더와 연동하여 파일 업로드 처리
"""
import time
import os
import json
import logging
import hashlib
from pathlib import Path
from typing import Dict, List, Optional
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from pywinauto import Desktop
from pywinauto.findwindows import ElementNotFoundError

logger = logging.getLogger(__name__)

# 마지막 경로 저장 파일
LAST_PATH_FILE = Path("logs") / "last_file_paths.json"


def save_last_file_path(file_path: str):
    """마지막으로 사용한 파일 경로 저장"""
    try:
        LAST_PATH_FILE.parent.mkdir(parents=True, exist_ok=True)
        
        # 기존 데이터 로드
        data = {}
        if LAST_PATH_FILE.exists():
            try:
                with open(LAST_PATH_FILE, 'r', encoding='utf-8') as f:
                    data = json.load(f)
            except:
                pass
        
        # 파일 경로 저장 (디렉토리 경로 추출)
        if os.path.isfile(file_path):
            dir_path = os.path.dirname(file_path)
        else:
            dir_path = file_path
        
        data['last_directory'] = dir_path
        data['last_file'] = file_path if os.path.isfile(file_path) else None
        
        # JSON 저장
        with open(LAST_PATH_FILE, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    except Exception as e:
        logger.warning(f"마지막 경로 저장 실패: {e}")


def load_last_file_path() -> Optional[str]:
    """마지막으로 사용한 파일 경로 로드"""
    try:
        if not LAST_PATH_FILE.exists():
            return None
        
        with open(LAST_PATH_FILE, 'r', encoding='utf-8') as f:
            data = json.load(f)
            return data.get('last_directory') or data.get('last_file')
    except Exception as e:
        logger.warning(f"마지막 경로 로드 실패: {e}")
        return None


class SmartFileUploader:
    """SmartFile 업로드 자동화 클래스"""
    
    def __init__(
        self,
        driver: webdriver.Chrome,
        base_url: str,
        account: Dict[str, str],
        upload_config: Dict,
        step_callback=None,
        test_mode: bool = False,
        skip_login: bool = False,
    ):
        """
        Args:
            driver: Selenium WebDriver 인스턴스
            base_url: SmartFile 기본 URL (예: "https://smartfile.co.kr")
            account: {"id": "...", "password": "..."}
            upload_config: {
                "files": ["C:/path/file1.mp4", ...],
                "title": "제목",
                "contents": "<p>내용</p>",
                "category1": "MVO",
                "category2": "MVO_001",
                "is_adult": False,
                "em_preview": True
            }
            step_callback: 단계별 메시지 콜백 함수 (optional)
        """
        self.driver = driver
        self.base_url = base_url.rstrip('/')
        self.account = account
        self.upload_config = upload_config
        self.step_callback = step_callback or (lambda msg: logger.info(msg))
        self.test_mode = test_mode
        self.skip_login = skip_login
        self.upload_url = f"{self.base_url}/upload/uploadForm.php?link_idx="
        
    def _step(self, message: str):
        """단계별 메시지 출력"""
        self.step_callback(f"[스마트파일] {message}")
        logger.info(f"[SmartFile] {message}")
    
    def login(self) -> bool:
        """SmartFile 로그인 (최적화 버전)"""
        try:
            login_url = f"{self.base_url}/login"  # 로그인 페이지 URL (실제 경로 확인 필요)
            self._step(f"로그인 페이지 접속: {login_url}")
            self.driver.get(login_url)
            
            # 페이지 로드 최소 대기 (body만 확인)
            try:
                WebDriverWait(self.driver, 2).until(
                    EC.presence_of_element_located((By.TAG_NAME, "body"))
                )
            except:
                pass
            time.sleep(0.2)  # 0.5 -> 0.2로 단축
            
            # 로그인 필드 찾기 (일반적인 셀렉터 시도)
            username_selectors = [
                "input[name='userid']",
                "input[name='email']",
                "input[name='user_id']",
                "input[id*='user']",
                "input[type='email']"
            ]
            
            password_selectors = [
                "input[name='password']",
                "input[name='user_pass']",
                "input[type='password']"
            ]
            
            submit_selectors = [
                "button[type='submit']",
                "input[type='submit']",
                "button.btn_login",
                "button:contains('로그인')"
            ]
            
            # 아이디 입력 (타임아웃 단축 및 병렬 시도)
            username_found = False
            username_input = None
            for sel in username_selectors:
                try:
                    # 먼저 빠르게 존재 여부만 확인
                    try:
                        username_input = self.driver.find_element(By.CSS_SELECTOR, sel)
                    except:
                        # 없으면 짧은 대기 후 시도
                        username_input = WebDriverWait(self.driver, 1.5).until(  # 3 -> 1.5로 단축
                            EC.presence_of_element_located((By.CSS_SELECTOR, sel))
                        )
                    # JavaScript로 빠르게 입력 (타이핑보다 빠름)
                    self.driver.execute_script("arguments[0].value = arguments[1];", username_input, self.account['id'])
                    # change 이벤트 발생
                    self.driver.execute_script("arguments[0].dispatchEvent(new Event('change', {bubbles: true}));", username_input)
                    username_found = True
                    self._step("✅ 아이디 입력 완료")
                    break
                except:
                    continue
            
            if not username_found:
                self._step("❌ 아이디 입력 필드를 찾을 수 없습니다")
                return False
            
            # 비밀번호 입력 (즉시 시도, 대기 없음)
            password_found = False
            for sel in password_selectors:
                try:
                    password_input = self.driver.find_element(By.CSS_SELECTOR, sel)
                    # JavaScript로 빠르게 입력
                    self.driver.execute_script("arguments[0].value = arguments[1];", password_input, self.account['password'])
                    # change 이벤트 발생
                    self.driver.execute_script("arguments[0].dispatchEvent(new Event('change', {bubbles: true}));", password_input)
                    password_found = True
                    self._step("✅ 비밀번호 입력 완료")
                    break
                except:
                    continue
            
            if not password_found:
                self._step("❌ 비밀번호 입력 필드를 찾을 수 없습니다")
                return False
            
            # 로그인 버튼 클릭 (즉시 시도)
            submit_found = False
            for sel in submit_selectors:
                try:
                    if 'contains' in sel:
                        submit_btn = self.driver.find_element(By.XPATH, "//button[contains(text(), '로그인')]")
                    else:
                        submit_btn = self.driver.find_element(By.CSS_SELECTOR, sel)
                    self.driver.execute_script("arguments[0].click();", submit_btn)
                    submit_found = True
                    self._step("✅ 로그인 버튼 클릭")
                    break
                except:
                    continue
            
            if not submit_found:
                self._step("❌ 로그인 버튼을 찾을 수 없습니다")
                return False
            
            # 로그인 성공 확인 (짧은 대기 후 빠른 확인)
            time.sleep(0.5)  # 1.0 -> 0.5로 단축
            
            # 로그인 성공 여부 확인 (빠른 폴링)
            for attempt in range(10):  # 최대 1초 대기 (0.1초 * 10)
                try:
                    # 로그아웃 버튼이나 사용자 정보가 있으면 로그인 성공
                    logout_indicators = [
                        "로그아웃",
                        "마이페이지",
                        "내정보"
                    ]
                    page_source = self.driver.page_source
                    for indicator in logout_indicators:
                        if indicator in page_source:
                            self._step("✅ 로그인 성공")
                            return True
                    
                    # URL 변경 확인
                    if "login" not in self.driver.current_url.lower():
                        self._step("✅ 로그인 성공 (URL 변경 확인)")
                        return True
                except:
                    pass
                
                time.sleep(0.1)  # 0.1초 간격으로 확인
            
            self._step("⚠️ 로그인 성공 여부 확인 실패")
            return True  # 일단 성공으로 처리 (실제 확인 필요)
            
        except Exception as e:
            self._step(f"❌ 로그인 오류: {str(e)}")
            return False
    
    def open_upload_page(self) -> bool:
        """업로드 페이지 열기"""
        try:
            self._step(f"업로드 페이지 접속: {self.upload_url}")
            self.driver.get(self.upload_url)
            time.sleep(0.5)  # 2.0 -> 0.5로 단축
            
            # 필수 요소 로딩 대기
            required_elements = [
                ("#category1", "대분류"),
                ("#title", "제목 입력"),
                ("#selectFile", "파일 선택 버튼"),
                ("#summernote", "내용 에디터")
            ]
            
            for selector, name in required_elements:
                try:
                    WebDriverWait(self.driver, 5).until(  # 10 -> 5로 단축
                        EC.presence_of_element_located((By.CSS_SELECTOR, selector))
                    )
                    self._step(f"✅ {name} 로딩 완료")
                except TimeoutException:
                    self._step(f"❌ {name} 로딩 실패: {selector}")
                    return False
            
            # Summernote 초기화 대기
            time.sleep(0.3)  # 1.0 -> 0.3으로 단축
            
            # Socket.IO 연결 확인 (로컬 업로더가 실행 중인지)
            try:
                socket_connected = self.driver.execute_script("""
                    if (typeof io !== 'undefined' && typeof socket !== 'undefined') {
                        return socket.connected || false;
                    }
                    return false;
                """)
                if socket_connected:
                    self._step("✅ Socket.IO 연결 확인: 로컬 업로더가 실행 중입니다")
                else:
                    self._step("⚠️ Socket.IO 연결 없음: 로컬 업로더가 실행되지 않았을 수 있습니다")
                    self._step("⚠️ 파일 첨부 전에 로컬 업로더 프로그램을 실행해주세요")
            except:
                self._step("⚠️ Socket.IO 연결 확인 실패 (로컬 업로더 상태 불명)")
            
            self._step("✅ 업로드 페이지 로딩 완료")
            
            # 업로드 페이지 진입 신호 (체크 모드일 때만 - step_callback을 통해 전달)
            # step_callback에서 처리하도록 함
            
            return True
            
        except Exception as e:
            self._step(f"❌ 업로드 페이지 열기 오류: {str(e)}")
            return False
    
    def select_files_via_client(self) -> bool:
        """로컬 업로더를 통해 파일 선택 (또는 기존 파일 목록 사용)"""
        try:
            # 먼저 userUploadList에 이미 파일이 있는지 확인 (테스트 모드에서 수동 첨부된 파일)
            existing_files = self._get_existing_files_from_upload_list()
            if existing_files:
                self._step(f"✅ userUploadList에서 {len(existing_files)}개 파일 발견 (수동 첨부된 파일로 추정)")
                for i, ef in enumerate(existing_files[:3]):
                    self._step(f"  - 발견된 파일 {i+1}: {ef.get('text', '')}")
                
                # 기존 파일이 있으면 그것을 사용하고 로컬 업로더 통신 대기
                self._step("✅ 수동 첨부된 파일 사용 (로컬 업로더 통신 대기 중...)")
                time.sleep(1.0)  # 3.0 -> 1.0으로 단축
                return True
            
            files = self.upload_config.get('files', [])
            if not files:
                self._step("⚠️ 업로드할 파일이 없습니다")
                return False
            
            self._step(f"파일 선택 시작: {len(files)}개")
            
            # adultDiv1 레이어 닫기 (파일 선택 버튼을 가리고 있을 수 있음)
            try:
                adult_div = self.driver.find_element(By.CSS_SELECTOR, "#adultDiv1")
                if adult_div and adult_div.is_displayed():
                    self.driver.execute_script("""
                        var div = document.getElementById('adultDiv1');
                        if (div) {
                            div.style.display = 'none';
                            div.style.visibility = 'hidden';
                        }
                    """)
                    self._step("✅ adultDiv1 레이어 닫기")
                    time.sleep(0.2)  # 0.5 -> 0.2로 단축
            except:
                pass
            
            # 파일 선택 대화상자 처리 제거 - JavaScript로 직접 주입
            # 파일 선택 버튼 클릭 및 대화상자 처리를 건너뛰고 JavaScript로 직접 주입
            self._step("JavaScript로 파일 정보 직접 주입 시도 (대화상자 없이)...")
            try:
                if self._inject_files_via_javascript(files):
                    self._step("✅ JavaScript로 파일 정보 주입 성공")
                    self._step("⚠️ 주의: 로컬 업로더가 없으면 검증에 실패할 수 있습니다.")
                    # 추가 대기 (Socket.IO 통신 시간)
                    time.sleep(1.0)  # 2.0 -> 1.0으로 단축
                else:
                    self._step("⚠️ JavaScript 주입 실패")
            except Exception as e:
                self._step(f"⚠️ JavaScript 주입 실패: {e}")
            
            # userUploadList에 파일이 추가되었는지 확인 (더 빠른 폴링)
            max_wait = 8  # 최대 8초 대기 (20초 -> 8초로 단축)
            start_time = time.time()
            check_interval = 0.2  # 0.2초 간격으로 확인 (0.5초 -> 0.2초로 단축)
            
            while time.time() - start_time < max_wait:
                try:
                    upload_list = self.driver.find_element(By.CSS_SELECTOR, "#userUploadList")
                    options = upload_list.find_elements(By.TAG_NAME, "option")
                    
                    if len(options) > 0:
                        # 파일 정보 확인 (빠르게)
                        file_info_valid = True
                        for i, opt in enumerate(options[:2]):  # 처음 2개만 확인 (3개 -> 2개로 단축)
                            opt_text = opt.text
                            opt_value = opt.get_attribute('value')
                            
                            # 파일 정보가 유효한지 확인 (빈 값이 아닌지)
                            if not opt_text or opt_text.strip() == '':
                                file_info_valid = False
                                break
                        
                        if file_info_valid:
                            self._step(f"✅ 파일 리스트 추가 완료: {len(options)}개")
                            return True
                        else:
                            # 추가 대기 (짧게)
                            time.sleep(0.1)  # 0.2 -> 0.1로 단축
                except Exception as e:
                    pass
                
                time.sleep(check_interval)
            
            # 타임아웃 시 JavaScript로 직접 주입 시도
            self._step("⚠️ 파일 리스트 추가 확인 실패 (타임아웃)")
            self._step("⚠️ 로컬 업로더가 제대로 작동하지 않을 수 있습니다.")
            self._step("JavaScript로 파일 정보 직접 주입 시도 (대안 방법)...")
            try:
                if self._inject_files_via_javascript(files):
                    self._step("✅ JavaScript로 파일 정보 주입 성공")
                    self._step("⚠️ 주의: 로컬 업로더 없이 진행하면 검증에 실패할 수 있습니다.")
                    # 추가 대기 (Socket.IO 통신 시간)
                    time.sleep(1.0)  # 2.0 -> 1.0으로 단축
                    return True
            except Exception as e:
                self._step(f"⚠️ JavaScript 주입 실패: {e}")
            
            # 로컬 업로더 실행 상태 확인 및 안내
            self._step("⚠️ 파일 첨부 실패: 로컬 업로더가 필요합니다.")
            self._step("⚠️ 스마트파일 로컬 업로더 프로그램을 실행한 후 다시 시도해주세요.")
            self._step("⚠️ 로컬 업로더 없이는 파일 검증에 실패할 수 있습니다.")
            
            # 일단 계속 진행 (사용자가 수동으로 처리할 수도 있음)
            return False  # 실패로 표시
            
        except Exception as e:
            self._step(f"❌ 파일 선택 오류: {str(e)}")
            return False
    
    def _calculate_file_hash(self, file_path: str) -> str:
        """파일의 MD5 해시 계산"""
        try:
            hash_md5 = hashlib.md5()
            with open(file_path, "rb") as f:
                for chunk in iter(lambda: f.read(4096), b""):
                    hash_md5.update(chunk)
            return hash_md5.hexdigest()
        except Exception as e:
            logger.warning(f"해시 계산 실패: {e}")
            # 기본 해시 생성 (파일 경로 기반)
            return hashlib.md5(file_path.encode()).hexdigest()
    
    def _format_smartfile_option_value(self, file_path: str, index: int = None) -> str:
        """스마트파일 형식의 option value 생성
        
        JavaScript 소스 (uploadClient.selectData) 분석:
        - cFile = (sDir == '' ? 'F' : 'D') + '|' + sDir + '|' + file + '|' + md5 + '_' + size
        - sFile = count + '|' + cFile
        - opt = '<option value="'+ sFile +'">' + file +'</option>';
        
        실제 수동 업로드 형식:
        - value: "2|F||D:/001_test/small_2025.mp4|해시_크기"
        - text: "D:/001_test/small_2025.mp4" (전체 경로)
        
        로컬 업로더가 전체 경로를 file로 사용하는 것으로 보임
        형식: "{인덱스}|F||{전체경로}|해시_크기"
        
        Args:
            file_path: 파일 경로
            index: 옵션 인덱스 (None이면 기존 옵션 수 + 1)
        """
        try:
            file_path_normalized = file_path.replace('\\', '/')
            file_size = os.path.getsize(file_path)
            file_hash = self._calculate_file_hash(file_path)
            
            # 인덱스가 없으면 기존 옵션 수 확인
            if index is None:
                try:
                    existing_count = self.driver.execute_script("""
                        var sel = document.getElementById('userUploadList');
                        return sel ? sel.options.length : 0;
                    """)
                    index = existing_count + 1
                except:
                    index = 1
            
            # 형식: "{인덱스}|F||{전체경로}|해시_크기" (수동 업로드와 동일)
            # F는 파일 타입, 두 번째 | 뒤는 빈 문자열(폴더 없음), 세 번째는 전체 경로
            return f"{index}|F||{file_path_normalized}|{file_hash}_{file_size}"
        except Exception as e:
            logger.warning(f"옵션 값 생성 실패: {e}")
            return file_path.replace('\\', '/')
    
    def _get_existing_files_from_upload_list(self) -> List[Dict]:
        """userUploadList에서 이미 추가된 파일 목록 가져오기 (테스트 모드용)"""
        try:
            result = self.driver.execute_script("""
                var sel = document.getElementById('userUploadList');
                if (!sel) { return []; }
                
                var files = [];
                for (var i = 0; i < sel.options.length; i++) {
                    var opt = sel.options[i];
                    var value = opt.value || '';
                    var text = opt.text || '';
                    files.push({
                        value: value,
                        text: text,
                        path: value.split('|').length > 3 ? value.split('|')[3] : value
                    });
                }
                return files;
            """)
            return result or []
        except Exception as e:
            logger.warning(f"기존 파일 목록 가져오기 실패: {e}")
            return []
    
    def _inject_files_via_javascript(self, files: List[str]) -> bool:
        """JavaScript로 파일 정보를 userUploadList에 직접 주입 (스마트파일 형식: "1|F||경로|해시_크기")"""
        try:
            # 먼저 이미 userUploadList에 있는 파일 확인 (테스트 모드에서 수동 첨부된 파일)
            existing_files = self._get_existing_files_from_upload_list()
            if existing_files:
                self._step(f"✅ userUploadList에서 {len(existing_files)}개 파일 발견 (수동 첨부된 파일로 추정)")
                for i, ef in enumerate(existing_files[:3]):
                    self._step(f"  - 기존 파일 {i+1}: {ef.get('text', '')} (value: {ef.get('value', '')[:50]}...)")
            
            # 스마트파일은 jpg/jpeg를 png로 변환해야 함
            file_paths_abs = []
            for f in files:
                if not os.path.exists(f):
                    continue
                
                # JPG/JPEG를 PNG로 변환
                original_path = f
                ext = os.path.splitext(f)[1].lower()
                if ext in ['.jpg', '.jpeg']:
                    try:
                        from PIL import Image
                        img = Image.open(f)
                        if img.mode != 'RGB':
                            img = img.convert('RGB')
                        # 임시 PNG 파일 생성
                        png_path = os.path.splitext(f)[0] + '_converted.png'
                        img.save(png_path, "PNG", optimize=True, compress_level=6)
                        img.close()
                        f = png_path
                        self._step(f"🔄 JPG→PNG 변환: {os.path.basename(original_path)} → {os.path.basename(png_path)}")
                    except Exception as e:
                        self._step(f"⚠️ JPG→PNG 변환 실패, 원본 사용: {e}")
                
                file_paths_abs.append(os.path.abspath(f))
            
            if not file_paths_abs:
                # 기존 파일이 있으면 그것만 사용
                if existing_files:
                    self._step(f"✅ 수동 첨부된 파일 사용: {len(existing_files)}개")
                    return True
                return False
            
            # 기존 옵션 수 확인 (인덱스 계산용)
            existing_count = 0
            try:
                existing_count = self.driver.execute_script("""
                    var sel = document.getElementById('userUploadList');
                    return sel ? sel.options.length : 0;
                """)
            except:
                pass
            
            # 파일 정보를 스마트파일 형식으로 구성 (수동 업로드 형식과 동일하게)
            file_data = []
            for idx, file_path in enumerate(file_paths_abs):
                file_name = os.path.basename(file_path)
                file_size = os.path.getsize(file_path)
                file_path_normalized = file_path.replace('\\', '/')
                
                # 인덱스는 기존 옵션 수 + 현재 인덱스 + 1
                option_index = existing_count + idx + 1
                
                # 스마트파일 형식: value="{인덱스}|F||경로|해시_크기", text="전체경로" (수동 업로드와 동일)
                option_value = self._format_smartfile_option_value(file_path, index=option_index)
                file_data.append({
                    'value': option_value,  # "{인덱스}|F||경로|해시_크기" 형식
                    'text': file_path_normalized,  # 전체 경로 표시 (수동 업로드와 동일)
                    'path': file_path_normalized,
                    'name': file_name,
                    'size': file_size
                })
            
            # JavaScript로 userUploadList에 옵션 추가 및 uploadClient.nTotalSize 업데이트
            # uploadClient.selectData() 함수의 로직을 최대한 재현
            result = self.driver.execute_script("""
                var sel = document.getElementById('userUploadList');
                if (!sel) { return {success: false, reason: 'userUploadList not found'}; }
                
                var files = arguments[0];
                var added = 0;
                var totalSize = 0;
                
                // uploadClient.nTotalSize 초기화 (기존 값 유지)
                if (typeof uploadClient !== 'undefined' && typeof uploadClient.nTotalSize !== 'undefined') {
                    totalSize = uploadClient.nTotalSize || 0;
                }
                
                // 기존 옵션은 유지하고 새 파일만 추가
                files.forEach(function(f) {
                    // uploadClient.chekcDub() 로직과 동일: text로 중복 확인
                    var exists = false;
                    var fileText = f.text;  // 전체 경로
                    
                    for (var i = 0; i < sel.options.length; i++) {
                        var optText = sel.options[i].text || '';
                        if (optText == fileText) {
                            exists = true;
                            break;
                        }
                    }
                    
                    if (!exists) {
                        // uploadClient.selectData() 로직 재현
                        // opt = '<option value="'+ sFile +'">' + file +'</option>';
                        var opt = document.createElement('option');
                        opt.value = f.value;  // "{인덱스}|F||경로|해시_크기" 형식
                        opt.text = f.text;    // 전체 경로 (수동 업로드와 동일)
                        opt.setAttribute('data-name', f.name);
                        opt.setAttribute('data-size', f.size);
                        sel.appendChild(opt);
                        added++;
                        totalSize += parseInt(f.size || 0);
                    }
                });
                
                // uploadClient.nTotalSize 업데이트 (중요: 검증에 사용됨)
                if (typeof uploadClient !== 'undefined') {
                    uploadClient.nTotalSize = totalSize;
                }
                
                // 포인트 자동 계산 (uploadClient.selectData() 로직)
                if (added > 0 && typeof totalSize !== 'undefined') {
                    var sPoint = Math.ceil( ((totalSize/1024)/1024)/100 )*10;
                    if (sPoint < 10) { sPoint = 10; }
                    
                    var cashInput = document.getElementById('cash');
                    if (cashInput) {
                        cashInput.value = sPoint;
                        // readonly 제거 후 값 설정
                        cashInput.removeAttribute('readonly');
                        cashInput.setAttribute('readonly', 'readonly');
                    }
                }
                
                // change 이벤트 발생 (여러 방식으로)
                if (added > 0) {
                    // 1. 표준 이벤트
                    var changeEvent = new Event('change', {bubbles: true});
                    sel.dispatchEvent(changeEvent);
                    
                    // 2. jQuery 이벤트 (있는 경우)
                    if (typeof jQuery !== 'undefined') {
                        jQuery(sel).trigger('change');
                        jQuery(sel).trigger('select');
                    }
                    
                    // 3. Socket.IO 이벤트는 로컬 업로더가 처리하므로 생략
                    // (우리는 JavaScript로 직접 주입하므로 Socket.IO 이벤트 불필요)
                }
                
                return {success: true, added: added, total: sel.options.length, totalSize: totalSize};
            """, file_data)
            
            if result and result.get('success'):
                self._step(f"✅ JavaScript 주입 성공: {result.get('added')}개 파일 추가, 총 {result.get('total')}개")
                self._step(f"  총 파일 크기: {result.get('totalSize', 0)} bytes")
                
                # uploadClient.nTotalSize가 제대로 업데이트되었는지 확인
                try:
                    final_total_size = self.driver.execute_script("""
                        if (typeof uploadClient !== 'undefined' && typeof uploadClient.nTotalSize !== 'undefined') {
                            return uploadClient.nTotalSize;
                        }
                        return 0;
                    """)
                    self._step(f"  uploadClient.nTotalSize: {final_total_size} bytes")
                    
                    # 만약 업데이트되지 않았다면 강제로 업데이트
                    if final_total_size != result.get('totalSize', 0):
                        self._step("⚠️ uploadClient.nTotalSize 불일치 감지, 강제 업데이트...")
                        self.driver.execute_script("""
                            if (typeof uploadClient !== 'undefined') {
                                uploadClient.nTotalSize = arguments[0];
                            }
                        """, result.get('totalSize', 0))
                        self._step(f"✅ uploadClient.nTotalSize 강제 업데이트: {result.get('totalSize', 0)} bytes")
                except Exception as e:
                    self._step(f"⚠️ uploadClient.nTotalSize 확인 실패: {e}")
                
                # Socket.IO 통신 대기
                time.sleep(0.3)  # 0.5 -> 0.3으로 단축
                return True
            else:
                self._step(f"⚠️ JavaScript 주입 실패: {result}")
                return False
                
        except Exception as e:
            self._step(f"⚠️ JavaScript 주입 오류: {str(e)}")
            import traceback
            self._step(f"상세: {traceback.format_exc()[:300]}")
            return False
    
    def _human_size(self, num: int) -> str:
        """파일 크기를 사람이 읽기 쉬운 형식으로 변환"""
        units = ['B', 'KB', 'MB', 'GB', 'TB']
        size = float(num)
        idx = 0
        while size >= 1024 and idx < len(units) - 1:
            size /= 1024
            idx += 1
        if idx == 0:
            return f"{int(size)}{units[idx]}"
        return f"{size:.2f}{units[idx]}"
    
    def fill_metadata(self) -> bool:
        """메타데이터 입력"""
        try:
            self._step("메타데이터 입력 시작")
            
            # 1. 대분류 선택 (더 많은 셀렉터 시도)
            category1 = self.upload_config.get('category1', '')
            if category1:
                cat1_selected = False
                cat1_selectors = [
                    "#category1",
                    "select[name='category1']",
                    "select[id*='category1']",
                    "select[id*='Category1']",
                    "select[name*='category1']",
                    "select.category1",
                    "#cat1",
                    "select#cat1"
                ]
                
                for selector in cat1_selectors:
                    try:
                        # 먼저 빠르게 존재 여부만 확인
                        cat1_element = None
                        try:
                            cat1_element = self.driver.find_element(By.CSS_SELECTOR, selector)
                        except:
                            # 없으면 WebDriverWait 사용
                            cat1_element = WebDriverWait(self.driver, 2).until(  # 3 -> 2로 단축
                                EC.presence_of_element_located((By.CSS_SELECTOR, selector))
                            )
                        cat1_select = Select(cat1_element)
                        
                        # value로 선택 시도
                        try:
                            cat1_select.select_by_value(category1)
                            self._step(f"✅ 대분류 선택: {category1} (selector: {selector})")
                            cat1_selected = True
                            break
                        except:
                            # value 실패 시 visible_text로 시도
                            try:
                                cat1_select.select_by_visible_text(category1)
                                self._step(f"✅ 대분류 선택: {category1} (텍스트 매칭, selector: {selector})")
                                cat1_selected = True
                                break
                            except:
                                # index로 시도 (category1이 숫자일 경우)
                                try:
                                    if category1.isdigit():
                                        cat1_select.select_by_index(int(category1))
                                        self._step(f"✅ 대분류 선택: {category1} (인덱스, selector: {selector})")
                                        cat1_selected = True
                                        break
                                except:
                                    pass
                    except:
                        continue
                
                if not cat1_selected:
                    self._step(f"⚠️ 대분류 선택 실패: {category1} (모든 셀렉터 시도 실패)")
                else:
                    time.sleep(0.3)  # 1.0 -> 0.3으로 단축
            
            # 2. 소분류 선택 (더 많은 셀렉터 시도)
            category2 = self.upload_config.get('category2', '')
            if category2:
                cat2_selected = False
                cat2_selectors = [
                    "#category2",
                    "select[name='category2']",
                    "select[id*='category2']",
                    "select[id*='Category2']",
                    "select[name*='category2']",
                    "select.category2",
                    "#cat2",
                    "select#cat2"
                ]
                
                for selector in cat2_selectors:
                    try:
                        # 먼저 빠르게 존재 여부만 확인
                        cat2_element = None
                        try:
                            cat2_element = self.driver.find_element(By.CSS_SELECTOR, selector)
                        except:
                            # 없으면 WebDriverWait 사용
                            cat2_element = WebDriverWait(self.driver, 2).until(  # 3 -> 2로 단축
                                EC.presence_of_element_located((By.CSS_SELECTOR, selector))
                            )
                        cat2_select = Select(cat2_element)
                        
                        # value로 선택 시도
                        try:
                            cat2_select.select_by_value(category2)
                            self._step(f"✅ 소분류 선택: {category2} (selector: {selector})")
                            cat2_selected = True
                            break
                        except:
                            # value 실패 시 visible_text로 시도
                            try:
                                cat2_select.select_by_visible_text(category2)
                                self._step(f"✅ 소분류 선택: {category2} (텍스트 매칭, selector: {selector})")
                                cat2_selected = True
                                break
                            except:
                                # index로 시도 (category2가 숫자일 경우)
                                try:
                                    if category2.isdigit():
                                        cat2_select.select_by_index(int(category2))
                                        self._step(f"✅ 소분류 선택: {category2} (인덱스, selector: {selector})")
                                        cat2_selected = True
                                        break
                                except:
                                    pass
                    except:
                        continue
                
                if not cat2_selected:
                    self._step(f"⚠️ 소분류 선택 실패: {category2} (모든 셀렉터 시도 실패)")
            
            # 3. 제목 입력
            title = self.upload_config.get('title', '')
            if title:
                try:
                    title_input = self.driver.find_element(By.CSS_SELECTOR, "#title")
                    title_input.clear()
                    title_input.send_keys(title)
                    self._step(f"✅ 제목 입력: {title[:30]}...")
                except Exception as e:
                    self._step(f"⚠️ 제목 입력 실패: {str(e)}")
            
            # 4. 성인 체크박스
            is_adult = self.upload_config.get('is_adult', False)
            try:
                adult_checkbox = self.driver.find_element(By.CSS_SELECTOR, "#is_adult")
                if is_adult and not adult_checkbox.is_selected():
                    adult_checkbox.click()
                    self._step("✅ 성인 체크박스 선택")
                elif not is_adult and adult_checkbox.is_selected():
                    adult_checkbox.click()
                    self._step("✅ 성인 체크박스 해제")
            except Exception as e:
                self._step(f"⚠️ 성인 체크박스 처리 실패: {str(e)}")
            
            # 5. 영상미리보기 체크박스
            em_preview = self.upload_config.get('em_preview', True)
            try:
                preview_checkbox = self.driver.find_element(By.CSS_SELECTOR, "#emPreview")
                if em_preview and not preview_checkbox.is_selected():
                    preview_checkbox.click()
                    self._step("✅ 영상미리보기 체크박스 선택")
                elif not em_preview and preview_checkbox.is_selected():
                    preview_checkbox.click()
                    self._step("✅ 영상미리보기 체크박스 해제")
            except Exception as e:
                self._step(f"⚠️ 영상미리보기 체크박스 처리 실패: {str(e)}")
            
            # 6. 내용 입력 (Summernote)
            contents = self.upload_config.get('contents', '')
            
            # 텍스트 내용 먼저 설정
            if contents:
                try:
                    # Summernote에 텍스트 내용 설정
                    self.driver.execute_script(f"""
                        if (typeof jQuery !== 'undefined' && jQuery('#summernote').length > 0) {{
                            jQuery('#summernote').summernote('code', {repr(contents)});
                        }}
                    """)
                    self._step("✅ 텍스트 내용 입력 완료")
                    time.sleep(0.3)
                except Exception as e:
                    self._step(f"⚠️ 텍스트 내용 입력 실패: {str(e)}")
            
            # 이미지를 File 객체로 변환하여 Summernote의 onImageUpload 콜백 트리거
            def add_image_via_clipboard(img_path: str) -> bool:
                """이미지를 Base64로 변환 후 Blob/File 객체로 만들어 onImageUpload 콜백 트리거"""
                try:
                    if not os.path.exists(img_path):
                        self._step(f"⚠️ 이미지 파일 없음: {img_path}")
                        return False
                    
                    # 이미지 크기 확인 (너무 크면 리사이즈)
                    file_size = os.path.getsize(img_path)
                    max_size = 5 * 1024 * 1024  # 5MB 제한
                    
                    # JPG/JPEG를 PNG로 변환
                    original_path = img_path
                    ext = os.path.splitext(img_path)[1].lower()
                    if ext in ['.jpg', '.jpeg']:
                        try:
                            from PIL import Image
                            img = Image.open(img_path)
                            if img.mode != 'RGB':
                                img = img.convert('RGB')
                            # 임시 PNG 파일 생성
                            png_path = os.path.splitext(img_path)[0] + '_converted.png'
                            img.save(png_path, "PNG", optimize=True, compress_level=6)
                            img.close()
                            img_path = png_path
                            self._step(f"🔄 JPG→PNG 변환: {os.path.basename(original_path)} → {os.path.basename(png_path)}")
                        except Exception as e:
                            self._step(f"⚠️ JPG→PNG 변환 실패, 원본 사용: {e}")
                    
                    # 이미지 크기가 너무 크면 리사이즈
                    if file_size > max_size:
                        try:
                            from PIL import Image
                            img = Image.open(img_path)
                            # 이미지 크기 조정 (최대 너비 1920px)
                            max_width = 1920
                            if img.width > max_width:
                                ratio = max_width / img.width
                                new_height = int(img.height * ratio)
                                img = img.resize((max_width, new_height), Image.Resampling.LANCZOS)
                                # 임시 파일에 저장
                                resized_path = os.path.splitext(img_path)[0] + '_resized.png'
                                img.save(resized_path, "PNG", optimize=True, compress_level=6)
                                img.close()
                                if img_path != original_path and os.path.exists(img_path):
                                    try:
                                        os.remove(img_path)
                                    except:
                                        pass
                                img_path = resized_path
                                self._step(f"🔄 이미지 리사이즈: {file_size/1024/1024:.2f}MB → {os.path.getsize(img_path)/1024/1024:.2f}MB")
                        except Exception as e:
                            self._step(f"⚠️ 이미지 리사이즈 실패: {e}")
                    
                    # 파일을 Base64로 읽기
                    import base64
                    with open(img_path, 'rb') as f:
                        image_data = f.read()
                        image_base64 = base64.b64encode(image_data).decode('utf-8')
                    
                    # 이미지 확장자 확인 (변환 후 확장자 사용)
                    ext = os.path.splitext(img_path)[1].lower()
                    if ext == '.png':
                        mime_type = 'image/png'
                    elif ext == '.gif':
                        mime_type = 'image/gif'
                    elif ext == '.webp':
                        mime_type = 'image/webp'
                    else:
                        mime_type = 'image/jpeg'
                    
                    # 파일명
                    file_name = os.path.basename(img_path)
                    
                    # JavaScript로 Base64를 Blob/File로 변환하고 onImageUpload 콜백 트리거
                    result = self.driver.execute_script("""
                        var imageBase64 = arguments[0];
                        var mimeType = arguments[1];
                        var fileName = arguments[2];
                        
                        try {
                            // Summernote 에디터 찾기
                            var $editor = jQuery('#summernote');
                            if ($editor.length === 0) {
                                return {success: false, reason: 'Summernote editor not found'};
                            }
                            
                            // Base64를 Blob으로 변환
                            var byteCharacters = atob(imageBase64);
                            var byteNumbers = new Array(byteCharacters.length);
                            for (var i = 0; i < byteCharacters.length; i++) {
                                byteNumbers[i] = byteCharacters.charCodeAt(i);
                            }
                            var byteArray = new Uint8Array(byteNumbers);
                            var blob = new Blob([byteArray], {type: mimeType});
                            
                            // File 객체 생성 (onImageUpload 콜백이 File 객체를 기대함)
                            var file = new File([blob], fileName, {type: mimeType});
                            
                            // 방법 1: onImageUpload 콜백 직접 호출 (가장 확실함)
                            try {
                                // Summernote의 설정에서 onImageUpload 콜백 가져오기
                                var summernoteOptions = $editor.data('summernote') || {};
                                var onImageUpload = summernoteOptions.options && summernoteOptions.options.callbacks && summernoteOptions.options.callbacks.onImageUpload;
                                
                                if (typeof onImageUpload === 'function') {
                                    // onImageUpload(file[]) 형식으로 호출
                                    onImageUpload([file]);
                                    return {success: true, method: 'onImageUpload', message: 'Image uploaded via onImageUpload callback'};
                                }
                                
                                // 방법 2: Summernote의 내부 이미지 업로드 로직 트리거
                                // Summernote는 드래그앤드롭이나 파일 선택 시 내부적으로 이미지 업로드를 처리합니다
                                // 이를 시뮬레이션하기 위해 drop 이벤트 발생
                                var editorElement = $editor[0];
                                
                                // DataTransfer 객체 생성 및 File 추가
                                var dataTransfer = new DataTransfer();
                                dataTransfer.items.add(file);
                                
                                // 드래그앤드롭 이벤트 시퀀스: dragenter -> dragover -> drop
                                var dragEnterEvent = new DragEvent('dragenter', {
                                    bubbles: true,
                                    cancelable: true,
                                    dataTransfer: dataTransfer
                                });
                                
                                var dragOverEvent = new DragEvent('dragover', {
                                    bubbles: true,
                                    cancelable: true,
                                    dataTransfer: dataTransfer
                                });
                                
                                // preventDefault를 호출하여 기본 동작 방지
                                dragOverEvent.preventDefault = function() {};
                                
                                var dropEvent = new DragEvent('drop', {
                                    bubbles: true,
                                    cancelable: true,
                                    dataTransfer: dataTransfer
                                });
                                
                                // 이벤트 발생
                                editorElement.dispatchEvent(dragEnterEvent);
                                editorElement.dispatchEvent(dragOverEvent);
                                editorElement.dispatchEvent(dropEvent);
                                
                                return {success: true, method: 'dragDrop', message: 'Image uploaded via drag and drop event'};
                                
                            } catch (e1) {
                                // 방법 3: insertImage API 사용 (fallback)
                                try {
                                    var dataUrl = 'data:' + mimeType + ';base64,' + imageBase64;
                                    $editor.summernote('insertImage', dataUrl, fileName);
                                    return {success: true, method: 'insertImage', message: 'Image inserted via insertImage API (fallback)'};
                                } catch (e2) {
                                    return {success: false, reason: 'All methods failed: onImageUpload=' + e1.toString() + ', insertImage=' + e2.toString()};
                                }
                            }
                        } catch (e) {
                            return {success: false, reason: e.toString()};
                        }
                    """, image_base64, mime_type, file_name)
                    
                    # 임시 변환 파일 정리
                    if img_path != original_path and os.path.exists(img_path):
                        try:
                            os.remove(img_path)
                        except:
                            pass
                    
                    if result and result.get('success'):
                        method = result.get('method', 'unknown')
                        self._step(f"✅ 이미지 업로드 완료 ({method}): {file_name}")
                        time.sleep(2.0)  # 이미지 업로드 대기 (서버 전송 시간 고려)
                        return True
                    else:
                        self._step(f"⚠️ 이미지 업로드 실패: {result.get('reason', 'Unknown error')}")
                        return False
                        
                except Exception as e:
                    self._step(f"⚠️ 이미지 추가 오류 ({os.path.basename(img_path)}): {str(e)}")
                    import traceback
                    self._step(f"상세: {traceback.format_exc()[:300]}")
                    return False
            
            # 스냅샷 이미지를 클립보드 붙여넣기로 추가
            snapshot_path = self.upload_config.get('snapshot_path')
            if snapshot_path and os.path.exists(snapshot_path):
                self._step("📸 스냅샷 이미지를 클립보드 붙여넣기로 추가 중...")
                add_image_via_clipboard(snapshot_path)
            
            # 추가 이미지(images) 리스트를 클립보드 붙여넣기로 추가
            images = self.upload_config.get('images', [])
            if images:
                self._step(f"📸 추가 이미지 {len(images)}개를 클립보드 붙여넣기로 추가 중...")
                for img_path in images:
                    if os.path.exists(img_path):
                        add_image_via_clipboard(img_path)
                    else:
                        self._step(f"⚠️ 이미지 파일 없음: {img_path}")
            
            # 7. 포인트 확인 (자동 계산되므로 읽기만)
            try:
                cash_input = self.driver.find_element(By.CSS_SELECTOR, "#cash")
                cash_value = cash_input.get_attribute('value')
                if cash_value and int(cash_value) > 0:
                    self._step(f"✅ 포인트 자동 계산: {cash_value}P")
            except:
                pass
            
            self._step("✅ 메타데이터 입력 완료")
            return True
            
        except Exception as e:
            self._step(f"❌ 메타데이터 입력 오류: {str(e)}")
            return False
    
    def submit(self) -> bool:
        """업로드 제출"""
        try:
            if self.test_mode:
                self._step("🧪 테스트 모드 - 제출 단계를 생략합니다.")
                return True
            
            self._step("업로드 제출 시작")
            
            # adultDiv1 레이어 닫기 (제출 버튼을 가리고 있을 수 있음)
            try:
                adult_div = self.driver.find_element(By.CSS_SELECTOR, "#adultDiv1")
                if adult_div and adult_div.is_displayed():
                    self.driver.execute_script("""
                        var div = document.getElementById('adultDiv1');
                        if (div) {
                            div.style.display = 'none';
                            div.style.visibility = 'hidden';
                        }
                    """)
                    self._step("✅ adultDiv1 레이어 닫기 (제출 전)")
                    time.sleep(0.2)  # 0.5 -> 0.2로 단축
            except:
                pass
            
            # 등록 버튼 클릭
            try:
                submit_btn = WebDriverWait(self.driver, 3).until(  # 5 -> 3으로 단축
                    EC.presence_of_element_located((By.CSS_SELECTOR, "#upload_btn_00"))
                )
                # JavaScript 클릭으로 시도 (레이어에 가려져 있을 수 있음)
                self.driver.execute_script("arguments[0].click();", submit_btn)
                self._step("✅ 등록 버튼 클릭 (JavaScript)")
                time.sleep(0.5)  # 2.0 -> 0.5로 단축
            except TimeoutException:
                self._step("❌ 등록 버튼을 찾을 수 없습니다")
                return False
            except Exception as e:
                self._step(f"⚠️ 등록 버튼 클릭 실패: {str(e)}")
                return False
            
            # Alert 처리 (에러 메시지 또는 성공 메시지)
            max_alerts = 3
            for i in range(max_alerts):
                try:
                    alert = self.driver.switch_to.alert
                    alert_text = alert.text
                    self._step(f"Alert 메시지: {alert_text}")
                    alert.accept()
                    time.sleep(0.2)  # 0.5 -> 0.2로 단축
                    
                    # 성공 메시지 확인
                    # "업로드를 시작합니다"도 성공으로 간주 (업로드가 정상적으로 시작됨)
                    if any(keyword in alert_text for keyword in ["완료", "성공", "등록", "업로드를 시작합니다", "시작합니다"]):
                        self._step("✅ 업로드 성공 (전송 시작)")
                        return True
                    elif any(keyword in alert_text for keyword in ["실패", "오류", "에러", "불가", "거부"]):
                        self._step(f"❌ 업로드 실패: {alert_text}")
                        return False
                except:
                    break
            
            # 창이 닫혔는지 확인 (성공 시 self.close() 호출)
            try:
                # 창이 닫혔으면 성공으로 간주
                if len(self.driver.window_handles) == 0:
                    self._step("✅ 업로드 성공 (창 닫힘)")
                    return True
            except:
                pass
            
            # 페이지 소스에서 성공/실패 메시지 확인
            page_source = self.driver.page_source
            if "완료" in page_source or "성공" in page_source:
                self._step("✅ 업로드 성공 (페이지 확인)")
                return True
            elif "실패" in page_source or "오류" in page_source:
                self._step("❌ 업로드 실패 (페이지 확인)")
                return False
            
            # 일단 성공으로 처리 (실제 확인 필요)
            self._step("⚠️ 업로드 결과 확인 불가 (성공으로 간주)")
            return True
            
        except Exception as e:
            self._step(f"❌ 업로드 제출 오류: {str(e)}")
            return False
    
    def run_all(self) -> bool:
        """전체 업로드 프로세스 실행"""
        try:
            self._step("=== SmartFile 업로드 시작 ===")
            
            # 1. 로그인
            if self.skip_login:
                self._step("기존 로그인 세션 사용 (로그인 단계 건너뜀)")
            else:
                if not self.login():
                    self._step("❌ 로그인 실패로 중단")
                    return False
            
            # 2. 업로드 페이지 열기
            if not self.open_upload_page():
                self._step("❌ 업로드 페이지 열기 실패로 중단")
                return False
            
            # 3. 파일 선택
            if not self.select_files_via_client():
                self._step("⚠️ 파일 선택 실패 (계속 진행)")
                # 일단 계속 진행 (로컬 업로더가 처리할 수도 있음)
            
            # 4. 메타데이터 입력
            if not self.fill_metadata():
                self._step("❌ 메타데이터 입력 실패로 중단")
                return False
            
            # 5. 제출
            if not self.submit():
                self._step("❌ 업로드 제출 실패")
                return False
            
            self._step("=== SmartFile 업로드 완료 ===")
            return True
            
        except Exception as e:
            self._step(f"❌ 업로드 프로세스 오류: {str(e)}")
            import traceback
            self._step(f"상세: {traceback.format_exc()[:500]}")
            return False

