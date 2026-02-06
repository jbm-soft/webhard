"""
파일 업로드 워커 - Selenium을 사용한 자동 업로드
"""
import time
import os
from pathlib import Path
from PySide6.QtCore import QThread, Signal
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, WebDriverException
from webdriver_manager.chrome import ChromeDriverManager

from core.site_config import load_sites_yaml, load_accounts_yaml


class UploadWorker(QThread):
    """파일 업로드 워커 스레드"""
    step = Signal(str)  # 단계별 메시지
    progress = Signal(int, int, int)  # file_index, file_total, upload_progress (0-100)
    file_done = Signal(int, str)  # file_index, status ("success" or "failed")
    done = Signal()
    
    def __init__(self, file_paths, site_keys, headless=False, parent=None):
        super().__init__(parent)
        self.file_paths = file_paths
        self.site_keys = site_keys
        self.headless = headless
        self._stop = False
        
    def stop(self):
        self._stop = True
        
    def run(self):
        """업로드 실행"""
        total_files = len(self.file_paths)
        total_sites = len(self.site_keys)
        
        self.step.emit(f"[업로드 시작] 파일 {total_files}개 × 사이트 {total_sites}개 = 총 {total_files * total_sites}개 작업")
        
        sites_config = load_sites_yaml()
        accounts = load_accounts_yaml()
        site_dict = {s.get('key'): s for s in sites_config}
        
        for file_idx, file_path in enumerate(self.file_paths, 1):
            if self._stop:
                break
                
            if not os.path.exists(file_path):
                self.step.emit(f"[파일 {file_idx}/{total_files}] 파일 없음: {file_path}")
                self.file_done.emit(file_idx, "failed")
                continue
                
            file_name = os.path.basename(file_path)
            self.step.emit(f"[파일 {file_idx}/{total_files}] {file_name} 업로드 시작")
            
            for site_key in self.site_keys:
                if self._stop:
                    break
                    
                self.step.emit(f"[{site_key}] 업로드 시도...")
                success = self._upload_to_site(file_path, site_key, site_dict.get(site_key), accounts.get(site_key, ["", ""]))
                
                if success:
                    self.step.emit(f"[{site_key}] ✅ 업로드 성공")
                else:
                    self.step.emit(f"[{site_key}] ❌ 업로드 실패")
                    
                # 파일별 진행률 업데이트
                site_progress = int((self.site_keys.index(site_key) + 1) / len(self.site_keys) * 100)
                self.progress.emit(file_idx, total_files, site_progress)
                
                time.sleep(1)  # 사이트 간 딜레이
            
            self.file_done.emit(file_idx, "success" if success else "failed")
            
        self.done.emit()
        
    def _upload_to_site(self, file_path, site_key, site_config, account):
        """특정 사이트에 파일 업로드"""
        if not site_config:
            self.step.emit(f"[{site_key}] 사이트 설정 없음")
            return False
            
        driver = None
        try:
            # 드라이버 생성
            opt = Options()
            if self.headless:
                opt.add_argument("--headless=new")
            opt.add_argument("--disable-gpu")
            opt.add_argument("--no-sandbox")
            service = Service(ChromeDriverManager().install())
            driver = webdriver.Chrome(service=service, options=opt)
            driver.set_page_load_timeout(30)
            
            url = site_config.get('url', '')
            uid, pw = account[0], account[1]
            
            # 1. 사이트 접속
            self.step.emit(f"[{site_key}] 접속: {url}")
            driver.get(url)
            time.sleep(2)
            
            # 2. 로그인 (기존 로그인 로직 재사용 가능)
            # TODO: 로그인 로직 통합
            
            # 3. 업로드 페이지로 이동
            upload_link = site_config.get('upload', {}).get('link', [])
            if upload_link:
                for link_sel in upload_link:
                    try:
                        link_el = driver.find_element(By.CSS_SELECTOR, link_sel)
                        link_el.click()
                        time.sleep(2)
                        break
                    except:
                        continue
            else:
                # 직접 URL 시도
                upload_urls = [
                    f"{url}/upload",
                    f"{url}/write",
                    f"{url}/write.php",
                    f"{url}/webhard/write_new.php"
                ]
                for u_url in upload_urls:
                    try:
                        driver.get(u_url)
                        time.sleep(2)
                        if "upload" in driver.current_url.lower() or "write" in driver.current_url.lower():
                            break
                    except:
                        continue
            
            # 4. 파일 첨부
            file_selectors = [
                "input[type='file']",
                "input[name='file']",
                "input[name='upload_file']",
                "input[id*='file']"
            ]
            
            file_attached = False
            for file_sel in file_selectors:
                try:
                    file_input = WebDriverWait(driver, 3).until(
                        EC.presence_of_element_located((By.CSS_SELECTOR, file_sel))
                    )
                    # 파일 경로를 절대 경로로 변환
                    abs_path = os.path.abspath(file_path)
                    file_input.send_keys(abs_path)
                    self.step.emit(f"[{site_key}] 파일 첨부 성공: {os.path.basename(file_path)}")
                    file_attached = True
                    time.sleep(1)
                    break
                except:
                    continue
            
            if not file_attached:
                self.step.emit(f"[{site_key}] 파일 입력 필드를 찾지 못했습니다")
                return False
            
            # 5. 제목 입력 (파일명 사용)
            title = os.path.splitext(os.path.basename(file_path))[0]
            title_selectors = [
                "input[name='title']",
                "input[id='title']",
                "input[placeholder*='제목']",
                "textarea[name='title']"
            ]
            
            for title_sel in title_selectors:
                try:
                    title_input = driver.find_element(By.CSS_SELECTOR, title_sel)
                    driver.execute_script("arguments[0].value = arguments[1];", title_input, title)
                    time.sleep(0.3)
                    break
                except:
                    continue
            
            # 6. 업로드 진행률 모니터링
            self.step.emit(f"[{site_key}] 업로드 제출 중...")
            
            # 제출 버튼 클릭
            submit_selectors = [
                "button[type='submit']",
                "input[type='submit']",
                "button[onclick*='submit']",
                ".btn-submit",
                "button:contains('업로드')",
                "button:contains('등록')"
            ]
            
            submitted = False
            for submit_sel in submit_selectors:
                try:
                    if 'contains' in submit_sel:
                        submit_btn = driver.find_element(By.XPATH, f"//button[contains(text(), '업로드') or contains(text(), '등록')]")
                    else:
                        submit_btn = driver.find_element(By.CSS_SELECTOR, submit_sel)
                    driver.execute_script("arguments[0].click();", submit_btn)
                    submitted = True
                    break
                except:
                    continue
            
            if not submitted:
                self.step.emit(f"[{site_key}] 제출 버튼을 찾지 못했습니다")
                return False
            
            # 7. 업로드 진행률 모니터링
            max_wait = 300  # 최대 5분 대기
            start_time = time.time()
            
            while time.time() - start_time < max_wait:
                if self._stop:
                    return False
                    
                try:
                    # 진행률 가져오기
                    progress = self._get_upload_progress(driver)
                    if progress > 0:
                        self.step.emit(f"[{site_key}] 업로드 진행률: {progress}%")
                    
                    # 완료 확인
                    if self._check_upload_complete(driver):
                        self.step.emit(f"[{site_key}] 업로드 완료!")
                        return True
                        
                except:
                    pass
                    
                time.sleep(1)
            
            # 타임아웃
            self.step.emit(f"[{site_key}] 업로드 타임아웃")
            return False
            
        except Exception as e:
            self.step.emit(f"[{site_key}] 업로드 오류: {str(e)}")
            return False
        finally:
            if driver:
                try:
                    driver.quit()
                except:
                    pass
                    
    def _get_upload_progress(self, driver):
        """업로드 진행률 가져오기 (0-100)"""
        try:
            progress = driver.execute_script("""
                // 프로그레스 바 찾기
                var pb = document.querySelector('.progress, .progress-bar, [class*="progress"], [id*="progress"]');
                if (pb) {
                    var width = pb.style.width || getComputedStyle(pb).width;
                    var value = pb.getAttribute('value') || pb.getAttribute('aria-valuenow');
                    if (width) return parseInt(width);
                    if (value) return parseInt(value);
                }
                // 진행률 텍스트 찾기
                var text = document.querySelector('[class*="progress"] [class*="text"], [id*="progress"] [class*="text"]');
                if (text) {
                    var match = text.textContent.match(/(\\d+)%/);
                    if (match) return parseInt(match[1]);
                }
                return 0;
            """)
            return progress or 0
        except:
            return 0
            
    def _check_upload_complete(self, driver):
        """업로드 완료 여부 확인"""
        try:
            # 성공 메시지 확인
            success_indicators = [
                "업로드 완료", "등록 완료", "성공", "완료",
                "upload complete", "success", "완료되었습니다"
            ]
            
            html = driver.page_source.lower()
            for indicator in success_indicators:
                if indicator.lower() in html:
                    return True
            
            # URL 변경 확인
            if "upload" not in driver.current_url.lower() and "write" not in driver.current_url.lower():
                return True
                
            # 프로그레스 바가 100%인지 확인
            progress = self._get_upload_progress(driver)
            if progress >= 100:
                return True
                
            return False
        except:
            return False

