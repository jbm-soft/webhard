"""
기본 업로더 인터페이스
"""
import time
import logging
import os
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
from dataclasses import dataclass
from enum import Enum
from pathlib import Path

# [필수 라이브러리] 이미지 서치
try:
    import pyautogui
    import cv2  # opencv-python (인식률 향상용)
    HAS_IMAGE_SEARCH = True
except ImportError:
    HAS_IMAGE_SEARCH = False

logger = logging.getLogger(__name__)


class UploadStatus(Enum):
    """업로드 상태"""
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


@dataclass
class UploadResult:
    """업로드 결과"""
    status: UploadStatus
    message: str = ""
    uploaded_files: list = None
    failed_files: list = None
    
    def __post_init__(self):
        if self.uploaded_files is None:
            self.uploaded_files = []
        if self.failed_files is None:
            self.failed_files = []


class BaseUploader(ABC):
    """업로더 기본 클래스"""
    
    def __init__(self, config: Dict[str, Any]):
        """
        Args:
            config: 업로드 설정 딕셔너리
                - site_key: 사이트 키
                - title: 제목
                - files: 파일 경로 리스트
                - category: 대분류
                - subcategory: 소분류
                - content: 내용/설명
                - images: 이미지 파일 경로 리스트
                - snapshot_path: 스냅샷 파일 경로
                - is_adult: 성인자료 여부
                - options: 추가 옵션 딕셔너리
        """
        self.config = config
        self.status = UploadStatus.PENDING
        self.result: Optional[UploadResult] = None
        self._stop_flag = False  # 중지 플래그
        self._site_key = config.get('site_key', '')  # 사이트별 이미지 폴더 구분용
        self._site_key = config.get('site_key', '')  # 사이트별 이미지 폴더 구분용
    
    def stop(self):
        """업로드 중지 요청"""
        self._stop_flag = True
    
    def is_stopped(self) -> bool:
        """중지 요청 여부 확인"""
        return self._stop_flag
    
    @abstractmethod
    def prepare_upload(self) -> bool:
        """
        업로드 준비 (로그인, 페이지 열기 등)
        
        Returns:
            bool: 준비 성공 여부
        """
        pass
    
    @abstractmethod
    def execute_upload(self) -> bool:
        """
        업로드 실행 (파일 선택, 메타데이터 입력, 업로드 시작)
        
        Returns:
            bool: 실행 성공 여부
        """
        pass
    
    @abstractmethod
    def check_result(self, timeout: int = 300) -> UploadResult:
        """
        업로드 결과 확인
        
        Args:
            timeout: 대기 시간 (초)
        
        Returns:
            UploadResult: 업로드 결과
        """
        pass
    
    def run(self) -> UploadResult:
        """
        전체 업로드 프로세스 실행
        
        Returns:
            UploadResult: 업로드 결과
        """
        try:
            if not self.prepare_upload():
                return UploadResult(
                    status=UploadStatus.FAILED,
                    message="업로드 준비 실패"
                )
            
            if not self.execute_upload():
                return UploadResult(
                    status=UploadStatus.FAILED,
                    message="업로드 실행 실패"
                )
            
            return self.check_result()
        except Exception as e:
            return UploadResult(
                status=UploadStatus.FAILED,
                message=f"업로드 중 오류 발생: {str(e)}"
            )
    
    # ============================================================================
    # 공통 헬퍼 함수 (pywinauto 기반 업로더용)
    # ============================================================================
    
    def _click_button_by_text(self, dlg, button_texts: list, exclude_texts: list = None) -> Optional[Any]:
        """
        텍스트 기반으로 버튼 찾기 (공통 헬퍼)
        
        Args:
            dlg: 메인 윈도우 객체
            button_texts: 찾을 버튼 텍스트 리스트 (하나라도 포함되면 매칭)
            exclude_texts: 제외할 텍스트 리스트 (이 중 하나라도 포함되면 제외)
        
        Returns:
            버튼 객체 또는 None
        """
        if exclude_texts is None:
            exclude_texts = []
        
        try:
            buttons = list(dlg.descendants(control_type="Button"))
            for btn in buttons:
                try:
                    title = btn.window_text().strip()
                    # 포함 텍스트 확인
                    matches = any(text in title for text in button_texts)
                    # 제외 텍스트 확인
                    excluded = any(text in title for text in exclude_texts)
                    
                    if matches and not excluded:
                        logger.info(f"✅ 버튼 발견: {title}")
                        return btn
                except:
                    continue
            return None
        except Exception as e:
            logger.debug(f"버튼 검색 중 오류: {e}")
            return None
    
    def _select_category_in_combo(self, combo, target_text: str, combo_name: str = "카테고리") -> bool:
        """
        [최종 해결판] 콤보박스 아이템 선택 (Ctrl+C 복사 검증 방식)
        화면 텍스트가 갱신되지 않는 문제를 '클립보드 복사'로 해결합니다.
        
        Args:
            combo: ComboBox 객체
            target_text: 선택할 텍스트
            combo_name: 로그용 이름
        
        Returns:
            bool: 성공 여부
        """
        try:
            import pyperclip
        except ImportError:
            logger.error(f"❌ {combo_name}: pyperclip이 설치되지 않았습니다. 'pip install pyperclip'을 실행하세요.")
            return False
        
        target_text = str(target_text).strip()
        if not target_text:
            return True
        
        # 공백 제거 (ex: "일반 영화" -> "일반영화")
        target_clean = target_text.replace(" ", "")
        
        try:
            if not combo:
                logger.error(f"❌ {combo_name} 객체 없음")
                return False
            
            # 1. 콤보박스 클릭 및 초기화
            try:
                combo.click_input()  # 마우스로 콤보박스 클릭 (포커스 잡기)
            except:
                combo.set_focus()
            
            time.sleep(0.5)
            combo.type_keys("{HOME}")  # 맨 위로 이동
            time.sleep(0.3)
            
            logger.info(f"🔎 [{combo_name}] 탐색 시작: '{target_text}' (클립보드 검증)")
            
            # 2. 탐색 루프 (최대 15개 항목 - 사용자 요청)
            for i in range(15):
                # (1) 현재 하이라이트된 항목의 텍스트를 '복사'로 가져오기
                pyperclip.copy("")  # 클립보드 비우기
                combo.type_keys("^c")  # Ctrl+C 누름
                time.sleep(0.05)  # 복사될 시간 아주 잠깐 대기
                
                # 클립보드에서 텍스트 읽기
                current_text = pyperclip.paste().strip()
                current_clean = current_text.replace(" ", "") if current_text else ""
                
                # (2) 비교 (정확한 매칭 우선)
                logger.debug(f"[{combo_name}] [{i+1}/15] 확인 중: '{current_text}' vs 목표: '{target_text}'")
                
                # 정확한 매칭 (공백 제거 후 비교)
                if target_clean and current_clean and target_clean == current_clean:
                    logger.info(f"✅ {combo_name} 정확 매칭! ('{current_text}') -> 선택 확정")
                    combo.type_keys("{ENTER}")  # 엔터로 확정
                    time.sleep(0.2)
                    return True
                
                # 부분 매칭 (단어 단위 - 공백 기준)
                if target_clean and current_clean and target_clean in current_clean:
                    # 단어 단위 매칭 확인
                    target_words = set(target_text.split())
                    current_words = set(current_text.split())
                    if target_words.issubset(current_words):
                        logger.info(f"✅ {combo_name} 부분 매칭! ('{current_text}') -> 선택 확정 (확인 권장)")
                        combo.type_keys("{ENTER}")  # 엔터로 확정
                        time.sleep(0.2)
                        return True
                
                # (3) 못 찾았으면 아래로 이동
                combo.type_keys("{DOWN}")
                time.sleep(0.1)  # 키 입력 간격
            
            logger.error(f"❌ {combo_name} 실패: 15개 항목 내에서 '{target_text}'를 못 찾았습니다.")
            # 실패해도 ESC로 드롭다운 닫기
            try:
                combo.type_keys("{ESC}")
                time.sleep(0.2)
            except:
                pass
            return False
            
        except Exception as e:
            logger.error(f"❌ {combo_name} 로직 오류: {e}")
            import traceback
            logger.error(traceback.format_exc()[:300])
            return False
    
    def _click_extract_button(self, dlg, control_paths: Dict[str, str] = None) -> bool:
        """
        이미지 추출 버튼 클릭 (공통 헬퍼 - 강화됨)
        
        Args:
            dlg: 메인 윈도우 객체
            control_paths: CONTROL_PATHS 딕셔너리 (선택적)
        
        Returns:
            bool: 성공 여부
        """
        try:
            extract_btn = None
            
            # 방법 1: auto_id로 찾기
            if control_paths and control_paths.get('extract_snapshot_button'):
                try:
                    extract_btn_spec = dlg.child_window(
                        auto_id=control_paths['extract_snapshot_button'],
                        control_type="Button"
                    )
                    if extract_btn_spec.exists(timeout=2):
                        extract_btn = extract_btn_spec.wrapper_object()
                        logger.info("✅ 추출하기 버튼 발견 (auto_id)")
                except Exception as e:
                    logger.debug(f"auto_id로 추출하기 버튼 찾기 실패: {e}")
            
            # 방법 2: 텍스트 기반 fallback (강화됨)
            if not extract_btn:
                extract_btn = self._click_button_by_text(
                    dlg,
                    button_texts=["추출", "이미지 추출", "추출하기", "스냅샷", "추출", "이미지", "스냅샷 추출"],
                    exclude_texts=["저장", "변경", "등록", "업로드"]
                )
                if extract_btn:
                    logger.info("✅ 추출하기 버튼 발견 (텍스트 기반)")
            
            # 방법 3: contentSetDataBody 영역에서 찾기
            if not extract_btn:
                try:
                    # contentSetDataBody 영역 찾기
                    content_set_data_body = None
                    if control_paths and control_paths.get('content_set_data_body'):
                        try:
                            content_set_data_body = dlg.child_window(
                                auto_id=control_paths['content_set_data_body'],
                                control_type="Group"
                            )
                            if content_set_data_body.exists(timeout=1):
                                content_set_data_body = content_set_data_body.wrapper_object()
                        except:
                            pass
                    
                    if content_set_data_body:
                        buttons = list(content_set_data_body.descendants(control_type="Button"))
                        for btn in buttons:
                            try:
                                title = btn.window_text().strip()
                                if title and any(text in title for text in ["추출", "이미지", "스냅샷"]):
                                    if "저장" not in title and "변경" not in title and "등록" not in title:
                                        extract_btn = btn
                                        logger.info(f"✅ 추출하기 버튼 발견 (contentSetDataBody 영역: {title})")
                                        break
                            except:
                                continue
                except Exception as e:
                    logger.debug(f"contentSetDataBody 영역 검색 실패: {e}")
            
            # 방법 4: 좌표 기반 fallback (마지막 수단)
            if not extract_btn:
                try:
                    # 모든 버튼을 검색하되, 추출 관련 키워드가 있는 버튼 찾기
                    buttons = list(dlg.descendants(control_type="Button"))
                    for btn in buttons:
                        try:
                            title = btn.window_text().strip()
                            if title:
                                # 추출 관련 키워드가 있고, 저장/변경/등록 관련 키워드가 없으면 선택
                                has_extract_keyword = any(text in title for text in ["추출", "이미지", "스냅샷"])
                                has_exclude_keyword = any(text in title for text in ["저장", "변경", "등록", "업로드"])
                                if has_extract_keyword and not has_exclude_keyword:
                                    extract_btn = btn
                                    logger.info(f"✅ 추출하기 버튼 발견 (전역 검색 fallback: {title})")
                                    break
                        except:
                            continue
                except Exception as e:
                    logger.debug(f"전역 버튼 검색 실패: {e}")
            
            if extract_btn:
                try:
                    extract_btn.wait("exists enabled visible", timeout=2)
                    extract_btn.click_input()
                    time.sleep(0.5)
                    logger.info("✅ 추출하기 버튼 클릭 완료")
                    return True
                except Exception as e:
                    logger.error(f"추출하기 버튼 클릭 실패: {e}")
                    return False
            else:
                logger.warning("⚠️ 이미지 추출 버튼을 찾을 수 없습니다")
                return False
        except Exception as e:
            logger.error(f"이미지 추출 버튼 클릭 중 오류: {e}")
            import traceback
            logger.error(traceback.format_exc()[:300])
            return False
    
    def _click_save_button(self, dlg) -> bool:
        """
        변경사항 저장 버튼 클릭 (공통 헬퍼)
        
        Args:
            dlg: 메인 윈도우 객체
        
        Returns:
            bool: 성공 여부
        """
        try:
            # "저장" 또는 "변경 사항 저장" 관련 텍스트로 찾기
            save_btn = self._click_button_by_text(
                dlg,
                button_texts=["저장", "변경 사항 저장", "변경사항 저장"],
                exclude_texts=["등록", "업로드"]
            )
            
            if save_btn:
                save_btn.click_input()
                time.sleep(0.5)
                logger.info("✅ 변경사항 저장 버튼 클릭 완료")
                return True
            else:
                logger.warning("⚠️ 변경사항 저장 버튼을 찾을 수 없습니다")
                return False
        except Exception as e:
            logger.error(f"변경사항 저장 버튼 클릭 중 오류: {e}")
            return False
    
    def _click_register_button(self, dlg, control_paths: Dict[str, str]) -> bool:
        """
        컨텐츠 등록 버튼 클릭 (공통 헬퍼)
        
        Args:
            dlg: 메인 윈도우 객체
            control_paths: CONTROL_PATHS 딕셔너리
        
        Returns:
            bool: 성공 여부
        """
        try:
            # 포커스 확실히 설정 (주소창으로 포커스가 튀는 문제 방지)
            try:
                dlg.set_focus()
                time.sleep(0.2)  # 포커스 설정 대기
                # 창이 최상위로 오도록
                dlg.set_focus()
                time.sleep(0.1)
                logger.info("✅ 메인 창 포커스 설정 완료")
            except Exception as e:
                logger.warning(f"포커스 설정 실패 (계속 진행): {e}")
            
            register_btn = None
            
            # 방법 1: auto_id로 찾기
            if control_paths.get('register_content_btn'):
                try:
                    register_btn_spec = dlg.child_window(
                        auto_id=control_paths['register_content_btn'],
                        control_type="Button"
                    )
                    if register_btn_spec.exists(timeout=2):
                        register_btn = register_btn_spec.wrapper_object()
                        logger.info("✅ 컨텐츠 등록 버튼 발견 (auto_id)")
                except:
                    pass
            
            # 방법 2: 이미지 인식 (파일시티 등에서 사용)
            if not register_btn:
                # 사이트별 이미지 우선 시도
                image_names = ["citypic3.png", "castpic3.png", "diskpic3.png", "pic5.png"]
                for img_name in image_names:
                    # 이미지 클릭 전에 다시 포커스 설정
                    try:
                        dlg.set_focus()
                        time.sleep(0.1)
                    except:
                        pass
                    if self._click_by_image(img_name, confidence=0.85, timeout=3):
                        logger.info(f"✅ 컨텐츠 등록 버튼 클릭 완료 (이미지: {img_name})")
                        # 클릭 후 포커스 유지
                        try:
                            dlg.set_focus()
                            time.sleep(0.1)
                        except:
                            pass
                        return True
            
            # 방법 3: 텍스트 기반 fallback
            if not register_btn:
                register_btn = self._click_button_by_text(
                    dlg,
                    button_texts=["등록", "업로드", "Register", "컨텐츠 등록", "컨텐츠 등록하기"],
                    exclude_texts=["저장", "변경", "추출"]
                )
            
            if register_btn:
                # 버튼 클릭 전 포커스 재확인
                try:
                    dlg.set_focus()
                    time.sleep(0.1)
                    # 버튼에도 포커스 설정 시도
                    try:
                        register_btn.set_focus()
                        time.sleep(0.1)
                    except:
                        pass
                except:
                    pass
                
                # 여러 방법으로 클릭 시도 (더 확실하게)
                clicked = False
                try:
                    # 방법 1: click_input (마우스 클릭)
                    register_btn.click_input()
                    clicked = True
                    logger.info("✅ 컨텐츠 등록 버튼 클릭 완료 (click_input)")
                except Exception as e:
                    logger.debug(f"click_input 실패: {e}")
                    try:
                        # 방법 2: click (일반 클릭)
                        register_btn.click()
                        clicked = True
                        logger.info("✅ 컨텐츠 등록 버튼 클릭 완료 (click)")
                    except Exception as e2:
                        logger.debug(f"click 실패: {e2}")
                        try:
                            # 방법 3: 마우스 좌표로 클릭
                            rect = register_btn.rectangle()
                            center_x = rect.left + rect.width() // 2
                            center_y = rect.top + rect.height() // 2
                            from pywinauto.mouse import click
                            click(button='left', coords=(center_x, center_y))
                            clicked = True
                            logger.info(f"✅ 컨텐츠 등록 버튼 클릭 완료 (좌표: {center_x}, {center_y})")
                        except Exception as e3:
                            logger.error(f"모든 클릭 방법 실패: {e3}")
                
                if clicked:
                    # 클릭 후 포커스 유지 (주소창으로 포커스가 튀는 문제 방지)
                    time.sleep(0.2)
                    try:
                        dlg.set_focus()
                        time.sleep(0.1)
                    except:
                        pass
                    logger.info("✅ 컨텐츠 등록 버튼 클릭 완료 및 포커스 유지")
                    return True
                else:
                    logger.error("❌ 컨텐츠 등록 버튼 클릭 실패")
                    return False
            else:
                logger.error("❌ 컨텐츠 등록 버튼을 찾을 수 없습니다")
                return False
        except Exception as e:
            logger.error(f"컨텐츠 등록 버튼 클릭 중 오류: {e}")
            return False
    
    def _wait_for_upload_complete(self, dlg, control_paths: Dict[str, str], timeout: int = 10) -> UploadResult:
        """
        업로드 완료 대기 (공통 헬퍼)
        
        Args:
            dlg: 메인 윈도우 객체
            control_paths: CONTROL_PATHS 딕셔너리
            timeout: 대기 시간 (초)
        
        Returns:
            UploadResult: 업로드 결과
        """
        try:
            # content_list_view 찾기
            content_list = None
            if control_paths.get('content_list_view'):
                try:
                    content_list = dlg.child_window(
                        auto_id=control_paths['content_list_view'],
                        control_type="Tree"
                    )
                except:
                    pass
            
            if not content_list or not content_list.exists(timeout=2):
                # content_list_view를 찾을 수 없으면 간단히 완료로 처리
                logger.warning("⚠️ 업로드 상태 확인 불가 (content_list_view 없음), 완료로 간주")
                return UploadResult(
                    status=UploadStatus.COMPLETED,
                    message="업로드 등록 완료",
                    uploaded_files=self.config.get('files', [])
                )
            
            start_time = time.time()
            check_interval = 3  # 3초마다 확인
            
            uploaded_files = []
            failed_files = []
            
            while time.time() - start_time < timeout:
                try:
                    if content_list.exists(timeout=2):
                        # ListView 항목 읽기 (다양한 방법 시도)
                        items = []
                        try:
                            # 방법 1: item_texts() 시도
                            if hasattr(content_list, 'item_texts'):
                                items = content_list.item_texts()
                            # 방법 2: children()으로 항목 읽기
                            elif hasattr(content_list, 'children'):
                                children = content_list.children()
                                items = [child.window_text() for child in children if hasattr(child, 'window_text')]
                            # 방법 3: descendants()로 모든 항목 읽기
                            else:
                                descendants = content_list.descendants()
                                items = [desc.window_text() for desc in descendants if hasattr(desc, 'window_text') and desc.window_text().strip()]
                        except Exception as e:
                            logger.debug(f"항목 읽기 시도 중 오류: {e}")
                            items = []
                        
                        if not items:
                            time.sleep(check_interval)
                            continue
                        
                        # 각 항목의 상태 확인
                        all_completed = True
                        has_failed = False
                        
                        for item_text in items:
                            # 상태 텍스트 파싱
                            if "완료" in item_text:
                                uploaded_files.append(item_text)
                            elif "실패" in item_text or "오류" in item_text or "에러" in item_text:
                                failed_files.append(item_text)
                                has_failed = True
                                all_completed = False
                            elif "진행" in item_text or "업로드" in item_text:
                                all_completed = False
                        
                        if all_completed:
                            if has_failed:
                                return UploadResult(
                                    status=UploadStatus.FAILED,
                                    message="일부 파일 업로드 실패",
                                    uploaded_files=uploaded_files,
                                    failed_files=failed_files
                                )
                            else:
                                return UploadResult(
                                    status=UploadStatus.COMPLETED,
                                    message="업로드 완료",
                                    uploaded_files=uploaded_files
                                )
                    
                    time.sleep(check_interval)
                    
                except Exception as e:
                    logger.warning(f"업로드 상태 확인 중 오류: {e}")
                    time.sleep(check_interval)
            
            # 타임아웃
            return UploadResult(
                status=UploadStatus.FAILED,
                message=f"업로드 타임아웃 ({timeout}초)",
                uploaded_files=uploaded_files,
                failed_files=failed_files
            )
            
        except Exception as e:
            logger.error(f"업로드 완료 대기 중 오류: {e}")
            return UploadResult(
                status=UploadStatus.FAILED,
                message=f"상태 확인 중 오류: {str(e)}"
            )
    
    # ============================================================================
    # 이미지 서치 기반 공통 함수
    # ============================================================================
    
    def _click_by_image(self, image_filename: str, confidence: float = 0.8, timeout: int = 5) -> bool:
        """
        assets 폴더의 이미지를 찾아 클릭 (파일명: pic1.png 등)
        사이트별 폴더를 우선 사용하고, 없으면 기본 assets 폴더 사용
        
        Args:
            image_filename: 이미지 파일명 (예: "pic1.png")
            confidence: 인식 신뢰도 (0.0 ~ 1.0, 기본값 0.8)
            timeout: 최대 대기 시간 (초)
        
        Returns:
            bool: 성공 여부
        """
        if not HAS_IMAGE_SEARCH:
            logger.error("❌ pyautogui가 설치되지 않았습니다. 'pip install pyautogui opencv-python'을 실행하세요.")
            return False
        
        # assets 경로 설정 (프로젝트 구조에 맞춰 자동 계산)
        # 현재 파일 위치: app/uploader/base_uploader.py
        # 목표 assets 위치: 프로젝트루트/assets/ 또는 프로젝트루트/assets/{site_key}/
        current_dir = os.path.dirname(os.path.abspath(__file__))
        # app/uploader -> app -> 프로젝트 루트
        project_root = os.path.dirname(os.path.dirname(current_dir))
        base_assets_dir = os.path.join(project_root, 'assets')
        
        # 사이트별 폴더 우선 시도
        image_path = None
        if self._site_key:
            site_assets_dir = os.path.join(base_assets_dir, self._site_key)
            site_image_path = os.path.join(site_assets_dir, image_filename)
            if os.path.exists(site_image_path):
                image_path = site_image_path
                logger.debug(f"사이트별 이미지 사용: {site_image_path}")
        
        # 사이트별 폴더에 없으면 기본 assets 폴더 사용
        if not image_path:
            default_image_path = os.path.join(base_assets_dir, image_filename)
            if os.path.exists(default_image_path):
                image_path = default_image_path
                logger.debug(f"기본 이미지 사용: {default_image_path}")
        
        if not image_path or not os.path.exists(image_path):
            logger.error(f"❌ 이미지 파일을 찾을 수 없습니다: {image_filename} (사이트: {self._site_key})")
            if self._site_key:
                logger.error(f"   시도한 경로: {os.path.join(base_assets_dir, self._site_key, image_filename)}")
            logger.error(f"   시도한 경로: {os.path.join(base_assets_dir, image_filename)}")
            return False
        
        logger.info(f"🔎 이미지 검색 중: {image_filename}")
        
        start_time = time.time()
        while time.time() - start_time < timeout:
            try:
                # grayscale=True: 색상 무시하고 모양으로 찾음 (속도/인식률 ↑)
                location = pyautogui.locateCenterOnScreen(image_path, confidence=confidence, grayscale=True)
                if location:
                    pyautogui.click(location)
                    logger.info(f"✅ 클릭 성공: {image_filename}")
                    return True
            except Exception as e:
                logger.debug(f"이미지 검색 시도 실패: {e}")
            time.sleep(0.5)
        
        logger.warning(f"⚠️ 이미지를 찾지 못했습니다: {image_filename} (타임아웃: {timeout}초)")
        return False
    
    def _click_by_image_region(self, image_filename: str, region: tuple, confidence: float = 0.9, timeout: int = 5) -> bool:
        """
        특정 영역 내에서만 이미지를 찾아 클릭 (다른 창 간섭 방지)
        
        Args:
            image_filename: 이미지 파일명 (예: "pic3.png")
            region: 검색 영역 (left, top, width, height)
            confidence: 인식 신뢰도 (0.0 ~ 1.0, 기본값 0.9)
            timeout: 최대 대기 시간 (초)
        
        Returns:
            bool: 성공 여부
        """
        if not HAS_IMAGE_SEARCH:
            logger.error("❌ pyautogui가 설치되지 않았습니다.")
            return False
        
        # 이미지 경로 찾기
        current_dir = os.path.dirname(os.path.abspath(__file__))
        project_root = os.path.dirname(os.path.dirname(current_dir))
        base_assets_dir = os.path.join(project_root, 'assets')
        
        image_path = None
        if self._site_key:
            site_assets_dir = os.path.join(base_assets_dir, self._site_key)
            site_image_path = os.path.join(site_assets_dir, image_filename)
            if os.path.exists(site_image_path):
                image_path = site_image_path
        
        if not image_path:
            default_image_path = os.path.join(base_assets_dir, image_filename)
            if os.path.exists(default_image_path):
                image_path = default_image_path
        
        if not image_path or not os.path.exists(image_path):
            logger.error(f"❌ 이미지 파일을 찾을 수 없습니다: {image_filename}")
            return False
        
        logger.info(f"🔎 이미지 검색 중 (영역 제한): {image_filename}, 영역: {region}")
        
        start_time = time.time()
        while time.time() - start_time < timeout:
            try:
                # region을 지정하여 특정 영역 내에서만 검색
                location = pyautogui.locateCenterOnScreen(
                    image_path, 
                    confidence=confidence, 
                    grayscale=True,
                    region=region
                )
                if location:
                    # 클릭 전에 위치가 다이얼로그 영역 내에 있는지 재확인
                    if (region[0] <= location.x <= region[0] + region[2] and
                        region[1] <= location.y <= region[1] + region[3]):
                        pyautogui.click(location)
                        logger.info(f"✅ 클릭 성공 (영역 제한): {image_filename}, 위치: {location}")
                        return True
                    else:
                        logger.warning(f"⚠️ 이미지 위치가 영역 밖: {location}")
            except Exception as e:
                logger.debug(f"이미지 검색 시도 실패: {e}")
            time.sleep(0.5)
        
        logger.warning(f"⚠️ 이미지를 찾지 못했습니다 (영역 제한): {image_filename}")
        return False
    
    def _convert_image_to_png_if_needed(self, image_path: str, auto_cleanup: bool = True) -> str:
        """
        JPG/JPEG 이미지를 PNG로 변환 (필요한 경우만)
        대량 이미지 처리를 위한 최적화 포함
        
        Args:
            image_path: 원본 이미지 경로
            auto_cleanup: 변환된 파일을 자동으로 정리할지 여부 (기본값: True)
        
        Returns:
            str: 변환된 이미지 경로 (변환 불필요하면 원본 경로 반환)
        """
        if not image_path or not os.path.exists(image_path):
            return image_path
        
        # 확장자 확인
        ext = os.path.splitext(image_path)[1].lower()
        if ext not in ['.jpg', '.jpeg']:
            return image_path  # JPG/JPEG가 아니면 변환 불필요
        
        try:
            from PIL import Image
            HAS_PIL = True
        except ImportError:
            HAS_PIL = False
            logger.warning("⚠️ PIL/Pillow가 설치되지 않아 이미지 변환을 건너뜁니다.")
            return image_path
        
        img = None
        try:
            logger.info(f"🔄 JPG/JPEG → PNG 변환 시작: {os.path.basename(image_path)}")
            start_time = time.time()
            
            # 이미지 열기
            img = Image.open(image_path)
            
            # RGB 모드로 변환 (RGBA가 아닌 경우)
            if img.mode != 'RGB':
                img = img.convert('RGB')
            
            # PNG로 저장 (임시 파일)
            png_path = os.path.splitext(image_path)[0] + '_converted.png'
            
            # 대량 이미지 처리를 위한 최적화: 압축 레벨 조정
            # compress_level=6: 기본값(6) - 속도와 크기의 균형
            img.save(png_path, "PNG", optimize=True, compress_level=6)
            
            # 메모리 즉시 해제 (대량 처리 시 중요)
            img.close()
            img = None
            
            elapsed = time.time() - start_time
            original_size = os.path.getsize(image_path) / (1024 * 1024)  # MB
            converted_size = os.path.getsize(png_path) / (1024 * 1024)  # MB
            
            logger.info(f"✅ PNG 변환 완료: {os.path.basename(png_path)} ({elapsed:.2f}초, {original_size:.2f}MB → {converted_size:.2f}MB)")
            
            # 변환된 파일 경로 저장 (나중에 정리용)
            if not hasattr(self, '_converted_files'):
                self._converted_files = []
            self._converted_files.append(png_path)
            
            return png_path
            
        except Exception as e:
            logger.error(f"❌ 이미지 변환 실패: {e}")
            import traceback
            logger.error(traceback.format_exc()[:200])
            # 메모리 정리
            if img:
                try:
                    img.close()
                except:
                    pass
            return image_path  # 변환 실패 시 원본 사용
        finally:
            # 메모리 정리 (안전장치)
            if img:
                try:
                    img.close()
                except:
                    pass
    
    def _cleanup_converted_images(self):
        """변환된 임시 PNG 파일들을 정리"""
        if not hasattr(self, '_converted_files'):
            return
        
        cleaned_count = 0
        for png_path in self._converted_files:
            try:
                if os.path.exists(png_path):
                    os.remove(png_path)
                    cleaned_count += 1
            except Exception as e:
                logger.warning(f"⚠️ 임시 파일 삭제 실패: {os.path.basename(png_path)} - {e}")
        
        if cleaned_count > 0:
            logger.info(f"🗑️ 변환된 임시 파일 {cleaned_count}개 정리 완료")
        
        self._converted_files = []
    
    def _upload_snapshot_workflow(self, snapshot_path: str) -> bool:
        """
        이미지 서치를 이용한 스냅샷 업로드 자동화
        pic1 -> pic2 -> (경로입력) -> pic3 순서로 실행
        
        Args:
            snapshot_path: 스냅샷 파일 경로
        
        Returns:
            bool: 성공 여부
        """
        if not snapshot_path or not os.path.exists(snapshot_path):
            logger.warning(f"⚠️ 스냅샷 파일이 없음: {snapshot_path}")
            return False
        
        # JPG/JPEG를 PNG로 변환 (필요한 경우)
        original_path = snapshot_path
        snapshot_path = self._convert_image_to_png_if_needed(snapshot_path)
        
        logger.info(f"📸 스냅샷 업로드 시작 (이미지 서치, 사이트: {self._site_key})")
        
        # 1. [pic1.png] 에디터 '사진' 아이콘 클릭
        if not self._click_by_image("pic1.png", confidence=0.8):
            logger.error("❌ '사진' 아이콘(pic1)을 찾을 수 없습니다.")
            return False
        
        time.sleep(1.5)  # 팝업 뜨는 시간 대기
        
        # 2. [pic2.png] 팝업 내 '이미지 추가' 버튼 클릭
        if not self._click_by_image("pic2.png", confidence=0.8):
            logger.error("❌ '이미지 추가' 버튼(pic2)을 찾을 수 없습니다.")
            return False
        
        time.sleep(1.0)  # 윈도우 파일 탐색기 뜨는 시간
        
        # 3. 윈도우 파일 탐색기 처리 (Win32 API 사용 - 가장 빠르고 정확함)
        try:
            try:
                from pywinauto import Desktop
                HAS_PYWINAUTO = True
            except ImportError:
                HAS_PYWINAUTO = False
            
            try:
                import pyperclip
                HAS_PYPERCLIP = True
            except ImportError:
                HAS_PYPERCLIP = False
            
            if not HAS_PYWINAUTO or not HAS_PYPERCLIP:
                logger.error("❌ pywinauto 또는 pyperclip이 설치되지 않았습니다.")
                return False
            
            # 클립보드에 경로 복사
            pyperclip.copy(os.path.abspath(snapshot_path))
            
            desktop = Desktop(backend="win32")
            # '열기' 또는 'Open' 창 찾기
            file_dialog = None
            
            # 여러 가능한 제목으로 찾기
            possible_titles = [".*열기.*", ".*Open.*", ".*파일.*선택.*", ".*파일.*이름.*"]
            
            for title_pattern in possible_titles:
                try:
                    file_dialog = desktop.window(title_re=title_pattern, class_name="#32770")
                    if file_dialog.exists(timeout=2):
                        logger.info(f"✅ 파일 선택 창 발견: {title_pattern}")
                        break
                except:
                    continue
            
            if file_dialog and file_dialog.exists():
                file_dialog.set_focus()
                time.sleep(0.2)
                file_dialog.type_keys("%n")  # 파일 이름 칸 (Alt+N)
                time.sleep(0.1)
                file_dialog.type_keys("^v")  # 붙여넣기 (Ctrl+V)
                time.sleep(0.2)
                file_dialog.type_keys("{ENTER}")  # 열기 실행
                
                logger.info(f"✅ 파일 경로 입력 완료: {os.path.basename(snapshot_path)}")
                time.sleep(1.0)  # 파일 로딩 대기
            else:
                logger.error("❌ 윈도우 파일 선택 창을 찾지 못했습니다.")
                return False
        except Exception as e:
            logger.error(f"❌ 파일 경로 입력 중 오류: {e}")
            import traceback
            logger.error(traceback.format_exc()[:300])
            return False
        
        # 4. 이미지 첨부 다이얼로그의 '등록' 버튼 클릭
        time.sleep(0.5)
        
        # 방법 1: pywinauto로 등록 버튼 직접 찾기 (더 정확함) - 우선 사용
        logger.info("🔍 이미지 첨부 다이얼로그 '등록' 버튼 찾기 (pywinauto 우선)")
        
        image_dialog = None
        try:
            from pywinauto import Desktop
            desktop = Desktop(backend="uia")
            
            # ImageUploadDialog 창 찾기
            for attempt in range(10):  # 최대 5초 대기
                try:
                    windows = desktop.windows(title_re=".*이미지.*첨부.*|.*ImageUploadDialog.*")
                    for win in windows:
                        if win.exists() and win.is_visible():
                            image_dialog = win
                            logger.info(f"✅ 이미지 첨부 다이얼로그 발견: {win.window_text()}")
                            break
                    if image_dialog:
                        break
                except:
                    pass
                time.sleep(0.5)
            
            if image_dialog:
                # 다이얼로그를 최상위로 강제 활성화 (다른 창이 가려도 인식 가능하도록)
                try:
                    import win32gui
                    import win32con
                    hwnd = image_dialog.handle
                    # 창을 최상위로 가져오기
                    win32gui.SetForegroundWindow(hwnd)
                    win32gui.ShowWindow(hwnd, win32con.SW_RESTORE)  # 최소화되어 있으면 복원
                    win32gui.BringWindowToTop(hwnd)  # 최상위로 가져오기
                    # 다른 창들을 뒤로 보내기 (간섭 방지)
                    win32gui.SetWindowPos(hwnd, win32con.HWND_TOPMOST, 0, 0, 0, 0, 
                                          win32con.SWP_NOMOVE | win32con.SWP_NOSIZE)
                    time.sleep(0.1)
                    win32gui.SetWindowPos(hwnd, win32con.HWND_NOTOPMOST, 0, 0, 0, 0, 
                                          win32con.SWP_NOMOVE | win32con.SWP_NOSIZE)
                    time.sleep(0.2)
                    logger.info(f"✅ 이미지 첨부 다이얼로그 최상위 활성화 완료: {image_dialog.window_text()}")
                except Exception as e:
                    logger.debug(f"win32 API 활성화 실패 (계속 진행): {e}")
                    try:
                        image_dialog.set_focus()
                        time.sleep(0.2)
                    except:
                        pass
                
                # 등록 버튼 찾기 (여러 방법 시도)
                register_btn = None
                
                # 방법 1: title로 찾기 (가장 정확)
                try:
                    buttons = image_dialog.descendants(control_type="Button")
                    for btn in buttons:
                        try:
                            btn_text = btn.window_text().strip()
                            if btn_text == "등록":
                                register_btn = btn
                                logger.info(f"✅ 등록 버튼 발견 (title 정확 매칭): {btn_text}")
                                break
                        except:
                            continue
                except:
                    pass
                
                # 방법 2: "등록"이 포함된 버튼 찾기
                if not register_btn:
                    try:
                        buttons = image_dialog.descendants(control_type="Button")
                        for btn in buttons:
                            try:
                                btn_text = btn.window_text().strip()
                                if "등록" in btn_text and len(btn_text) < 10:  # 짧은 텍스트만 (주소창 제외)
                                    # 버튼 위치 확인 (다이얼로그 하단에 있어야 함)
                                    rect = btn.rectangle()
                                    dialog_rect = image_dialog.rectangle()
                                    # 버튼이 다이얼로그 하단 30% 영역에 있는지 확인
                                    if rect.top > dialog_rect.top + (dialog_rect.height() * 0.7):
                                        register_btn = btn
                                        logger.info(f"✅ 등록 버튼 발견 (하단 영역): {btn_text}")
                                        break
                            except:
                                continue
                    except:
                        pass
                
                # 방법 3: InvokePattern이 있는 버튼 중에서 찾기
                if not register_btn:
                    try:
                        buttons = image_dialog.descendants(control_type="Button")
                        for btn in buttons:
                            try:
                                if hasattr(btn, 'invoke'):
                                    rect = btn.rectangle()
                                    dialog_rect = image_dialog.rectangle()
                                    # 버튼이 다이얼로그 하단 30% 영역에 있고, 적당한 크기인지 확인
                                    if (rect.top > dialog_rect.top + (dialog_rect.height() * 0.7) and
                                        rect.width() > 50 and rect.height() > 20):
                                        register_btn = btn
                                        logger.info(f"✅ 등록 버튼 발견 (InvokePattern, 하단 영역)")
                                        break
                            except:
                                continue
                    except:
                        pass
                
                if register_btn:
                    # 버튼 클릭 전 포커스 재확인 및 최상위 유지
                    try:
                        import win32gui
                        import win32con
                        hwnd = image_dialog.handle
                        win32gui.SetForegroundWindow(hwnd)
                        win32gui.BringWindowToTop(hwnd)
                        time.sleep(0.1)
                        register_btn.set_focus()
                        time.sleep(0.1)
                    except:
                        try:
                            image_dialog.set_focus()
                            time.sleep(0.1)
                            register_btn.set_focus()
                            time.sleep(0.1)
                        except:
                            pass
                    
                    # 버튼 클릭 (여러 방법 시도)
                    clicked = False
                    try:
                        register_btn.click_input()
                        clicked = True
                        logger.info("✅ 이미지 첨부 다이얼로그 '등록' 버튼 클릭 완료 (pywinauto click_input)")
                    except Exception as e:
                        logger.debug(f"click_input 실패: {e}, 좌표 클릭 시도")
                        try:
                            rect = register_btn.rectangle()
                            center_x = rect.left + rect.width() // 2
                            center_y = rect.top + rect.height() // 2
                            from pywinauto.mouse import click
                            click(button='left', coords=(center_x, center_y))
                            clicked = True
                            logger.info(f"✅ 이미지 첨부 다이얼로그 '등록' 버튼 클릭 완료 (좌표: {center_x}, {center_y})")
                        except Exception as e2:
                            logger.error(f"등록 버튼 클릭 실패: {e2}")
                    
                    if clicked:
                        time.sleep(0.5)
                        return True
        except Exception as e:
            logger.debug(f"pywinauto로 등록 버튼 찾기 실패: {e}")
        
        # 방법 2: 이미지 인식 fallback (pic3.png) - 다이얼로그 영역 제한하여 검색
        logger.info("⚠️ pywinauto 실패, pic3.png 이미지 인식 시도 (다이얼로그 영역 제한)")
        
        # 이미지 인식 전에 다이얼로그를 다시 최상위로 활성화
        if image_dialog:
            try:
                import win32gui
                import win32con
                hwnd = image_dialog.handle
                win32gui.SetForegroundWindow(hwnd)
                win32gui.ShowWindow(hwnd, win32con.SW_RESTORE)
                win32gui.BringWindowToTop(hwnd)
                time.sleep(0.3)
            except:
                try:
                    image_dialog.set_focus()
                    time.sleep(0.3)
                except:
                    pass
        
        # 이미지 인식 시 다이얼로그 영역 내에서만 검색 (다른 창 간섭 방지)
        max_retries = 3
        for retry in range(max_retries):
            # 각 시도 전에 다이얼로그를 다시 최상위로 활성화
            if image_dialog:
                try:
                    import win32gui
                    import win32con
                    hwnd = image_dialog.handle
                    win32gui.SetForegroundWindow(hwnd)
                    win32gui.BringWindowToTop(hwnd)
                    time.sleep(0.2)
                except:
                    try:
                        image_dialog.set_focus()
                        time.sleep(0.2)
                    except:
                        pass
            
            # 이미지 인식 시 region 제한 (다이얼로그 영역 내에서만 검색)
            if image_dialog:
                try:
                    rect = image_dialog.rectangle()
                    region = (rect.left, rect.top, rect.width(), rect.height())
                    # confidence를 높여서 더 정확하게 인식
                    if self._click_by_image_region("pic3.png", region=region, confidence=0.9, timeout=5):
                        logger.info(f"✅ 스냅샷 등록 완료 (이미지 인식, 다이얼로그 영역 제한, 시도 {retry + 1}/{max_retries})")
                        time.sleep(0.5)
                        return True
                except Exception as e:
                    logger.debug(f"영역 제한 이미지 인식 실패: {e}")
            
            # 영역 제한 실패 시 일반 이미지 인식 (confidence 높임)
            if self._click_by_image("pic3.png", confidence=0.9, timeout=5):
                logger.info(f"✅ 스냅샷 등록 완료 (이미지 인식, 시도 {retry + 1}/{max_retries})")
                time.sleep(0.5)
                return True
            else:
                if retry < max_retries - 1:
                    logger.warning(f"⚠️ pic3.png 이미지 인식 실패 (시도 {retry + 1}/{max_retries}), 재시도...")
                    time.sleep(0.5)
        try:
            from pywinauto import Desktop
            desktop = Desktop(backend="uia")
            
            # ImageUploadDialog 창 찾기
            image_dialog = None
            for attempt in range(5):  # 최대 2.5초 대기
                try:
                    windows = desktop.windows(title_re=".*이미지.*첨부.*|.*ImageUploadDialog.*")
                    for win in windows:
                        if win.exists() and win.is_visible():
                            image_dialog = win
                            logger.info(f"✅ 이미지 첨부 다이얼로그 발견: {win.window_text()}")
                            break
                    if image_dialog:
                        break
                except:
                    pass
                time.sleep(0.5)
            
            if image_dialog:
                # 다이얼로그에 포커스 설정
                try:
                    image_dialog.set_focus()
                    time.sleep(0.2)
                except:
                    pass
                
                # 등록 버튼 찾기
                register_btn = None
                try:
                    buttons = image_dialog.descendants(control_type="Button")
                    for btn in buttons:
                        try:
                            btn_text = btn.window_text().strip()
                            if btn_text == "등록" or "등록" in btn_text:
                                register_btn = btn
                                logger.info(f"✅ 등록 버튼 발견 (title): {btn_text}")
                                break
                        except:
                            continue
                except:
                    pass
                
                if register_btn:
                    try:
                        image_dialog.set_focus()
                        time.sleep(0.1)
                        register_btn.set_focus()
                        time.sleep(0.1)
                        register_btn.click_input()
                        logger.info("✅ 이미지 첨부 다이얼로그 '등록' 버튼 클릭 완료 (pywinauto fallback)")
                        time.sleep(0.5)
                        return True
                    except Exception as e:
                        logger.warning(f"등록 버튼 클릭 실패: {e}")
        except Exception as e:
            logger.debug(f"pywinauto로 등록 버튼 찾기 실패: {e}")
        
        logger.error("❌ '등록' 버튼을 찾을 수 없습니다 (이미지 인식 및 pywinauto 모두 실패)")
        return False
    
    def _get_image_path(self, image_filename: str) -> Optional[str]:
        """
        이미지 파일 경로 반환 (사이트별 폴더 우선, 없으면 기본 폴더)
        
        Args:
            image_filename: 이미지 파일명 (예: "pic1.png")
        
        Returns:
            str: 이미지 파일 경로 또는 None
        """
        current_dir = os.path.dirname(os.path.abspath(__file__))
        project_root = os.path.dirname(os.path.dirname(current_dir))
        base_assets_dir = os.path.join(project_root, 'assets')
        
        # 사이트별 폴더 우선 시도
        if self._site_key:
            site_assets_dir = os.path.join(base_assets_dir, self._site_key)
            site_image_path = os.path.join(site_assets_dir, image_filename)
            if os.path.exists(site_image_path):
                return site_image_path
        
        # 기본 assets 폴더 사용
        default_image_path = os.path.join(base_assets_dir, image_filename)
        if os.path.exists(default_image_path):
            return default_image_path
        
        return None

