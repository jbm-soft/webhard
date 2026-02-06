"""
프로그램 도움말 탭
"""
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QTextEdit, QScrollArea
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont


class HelpTab(QWidget):
    """프로그램 도움말 탭"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self._build_ui()
    
    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        # 제목
        title = QLabel("프로그램 사용 가이드")
        title.setStyleSheet("""
            QLabel {
                font-size: 24px;
                font-weight: bold;
                color: #ffffff;
                padding: 10px;
            }
        """)
        layout.addWidget(title)
        
        # 스크롤 영역
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("""
            QScrollArea {
                border: 2px solid rgba(255, 255, 255, 0.3);
                border-radius: 8px;
                background: rgba(255, 255, 255, 0.05);
            }
        """)
        
        # 내용 위젯
        content_widget = QWidget()
        content_layout = QVBoxLayout(content_widget)
        content_layout.setContentsMargins(20, 20, 20, 20)
        content_layout.setSpacing(20)
        
        help_text = """
<h2 style="color: #ffffff; margin-top: 10px;">📋 목차</h2>
<ol style="color: #ffd6cf; line-height: 1.8;">
    <li>프로그램 개요</li>
    <li>기본 설정</li>
    <li>업로드 방법</li>
    <li>사이트별 특수 기능</li>
    <li>문제 해결</li>
</ol>

<h2 style="color: #ffffff; margin-top: 20px;">1. 프로그램 개요</h2>
<p style="color: #ffd6cf; line-height: 1.8;">
    <b>UPLOADFACTORY</b>는 여러 웹하드 사이트에 동시에 파일을 업로드할 수 있는 자동화 도구입니다.<br><br>
    
    <b>주요 기능:</b><br>
    • 여러 웹하드 사이트에 동시 업로드<br>
    • 자동 로그인 및 폼 입력<br>
    • 스냅샷 자동 생성 및 첨부<br>
    • 업로드 현황 실시간 모니터링<br>
    • 테스트 모드 지원<br>
</p>

<h2 style="color: #ffffff; margin-top: 20px;">2. 기본 설정</h2>
<p style="color: #ffd6cf; line-height: 1.8;">
    <b>2.1 계정 관리</b><br>
    • "계정관리" 탭에서 각 사이트별 로그인 정보를 입력합니다.<br>
    • 아이디와 비밀번호를 저장하면 자동으로 로그인됩니다.<br><br>
    
    <b>2.2 설정 B</b><br>
    • 파일 간 간격: 각 파일 업로드 사이의 대기 시간 (기본값: 10초)<br>
    • 사이트 간 간격: 각 사이트 업로드 사이의 대기 시간 (기본값: 30초)<br>
    • 재시도 설정: 업로드 실패 시 재시도 횟수 및 간격<br><br>
    
    <b>2.3 프로그램 위치</b><br>
    • 네이티브 앱 업로더(파일시티, 파일캐스트, 미투디스크 등)의 실행 파일 경로를 설정합니다.<br>
    • 자동 검색이 실패할 경우 수동으로 경로를 지정할 수 있습니다.<br>
</p>

<h2 style="color: #ffffff; margin-top: 20px;">3. 업로드 방법</h2>
<p style="color: #ffd6cf; line-height: 1.8;">
    <b>3.1 기본 업로드</b><br>
    1. "업로드" 탭으로 이동합니다.<br>
    2. 제목, 검색단어, 내용을 입력합니다.<br>
    3. "파일 추가" 또는 "폴더 추가" 버튼으로 업로드할 파일을 선택합니다.<br>
    4. 필요시 이미지나 스냅샷을 추가합니다.<br>
    5. 오른쪽 사이드바에서 업로드할 사이트를 선택합니다.<br>
    6. "업로드 시작" 버튼을 클릭합니다.<br><br>
    
    <b>3.2 테스트 모드</b><br>
    • "테스트 모드" 체크박스를 선택하면 실제 업로드 없이 폼 입력만 테스트합니다.<br>
    • "큰파일 테스트 모드"는 큰 파일 업로드를 테스트합니다.<br>
    • 테스트 모드로 업로드한 항목은 업로드 현황에 "[테스트 모드]"로 표시됩니다.<br><br>
    
    <b>3.3 배치 업로드</b><br>
    • 여러 사이트를 선택하면 순차적으로 업로드됩니다.<br>
    • 웹 사이트는 병렬로, 네이티브 앱은 순차적으로 실행됩니다.<br>
    • 각 사이트 간 설정된 간격만큼 대기합니다.<br>
</p>

<h2 style="color: #ffffff; margin-top: 20px;">4. 사이트별 특수 기능</h2>
<p style="color: #ffd6cf; line-height: 1.8;">
    <b>4.1 네이티브 앱 사이트</b><br>
    • 파일시티, 파일캐스트, 미투디스크는 자체 업로더 프로그램을 사용합니다.<br>
    • 프로그램 위치 탭에서 실행 파일 경로를 설정해야 합니다.<br>
    • 카테고리 선택, 파일 첨부, 스냅샷 업로드가 자동으로 처리됩니다.<br><br>
    
    <b>4.2 웹 사이트</b><br>
    • 메가파일, 쉐어박스, 예스파일 등은 웹 브라우저를 통해 업로드됩니다.<br>
    • 헤드리스 모드를 선택하면 브라우저 창이 표시되지 않습니다.<br>
    • 로그인 세션이 유지되어 빠르게 업로드할 수 있습니다.<br><br>
    
    <b>4.3 스냅샷 기능</b><br>
    • 동영상 파일의 경우 자동으로 스냅샷을 생성할 수 있습니다.<br>
    • 가로/세로 개수를 설정하여 그리드 형태의 스냅샷을 만들 수 있습니다.<br>
    • 생성된 스냅샷은 자동으로 업로드 폼에 첨부됩니다.<br>
</p>

<h2 style="color: #ffffff; margin-top: 20px;">5. 문제 해결</h2>
<p style="color: #ffd6cf; line-height: 1.8;">
    <b>5.1 로그인 실패</b><br>
    • "로그인 점검" 탭에서 계정 정보를 확인합니다.<br>
    • 계정관리 탭에서 아이디/비밀번호가 올바른지 확인합니다.<br>
    • 사이트별 로그인 방식이 변경되었을 수 있으니 최신 버전을 사용하세요.<br><br>
    
    <b>5.2 파일 첨부 실패</b><br>
    • 파일 경로에 특수문자나 한글이 포함되어 있지 않은지 확인합니다.<br>
    • 네이티브 앱의 경우 프로그램 위치가 올바른지 확인합니다.<br>
    • 관리자 권한으로 실행했는지 확인합니다.<br><br>
    
    <b>5.3 업로드 실패</b><br>
    • 업로드 현황 탭에서 실패 원인을 확인합니다.<br>
    • 로그 탭에서 상세한 오류 메시지를 확인합니다.<br>
    • 네트워크 연결 상태를 확인합니다.<br>
    • 사이트 서버 상태를 확인합니다.<br><br>
    
    <b>5.4 카테고리 선택 실패</b><br>
    • 네이티브 앱의 경우 이미지 인식 기능을 사용합니다.<br>
    • assets 폴더에 필요한 이미지 파일(citypic1.png 등)이 있는지 확인합니다.<br>
    • 화면 해상도와 배율이 캡처 시와 동일한지 확인합니다.<br>
</p>

<h2 style="color: #ffffff; margin-top: 20px;">6. 고급 기능</h2>
<p style="color: #ffd6cf; line-height: 1.8;">
    <b>6.1 업로드 현황</b><br>
    • "업로드 현황" 탭에서 모든 업로드 기록을 확인할 수 있습니다.<br>
    • 사이트별로 필터링하여 확인할 수 있습니다.<br>
    • 상태별(전송완료/전송실패)로 정렬할 수 있습니다.<br>
    • 실제 업로드가 완료된 항목만 "업로드" 상태로 표시됩니다.<br><br>
    
    <b>6.2 로그 관리</b><br>
    • 업로드 로그는 logs 폴더에 저장됩니다.<br>
    • 로그 복사 버튼으로 로그를 클립보드에 복사할 수 있습니다.<br>
    • 로그 파일명에 타임스탬프가 포함되어 있습니다.<br><br>
    
    <b>6.3 설정 A (비활성화됨)</b><br>
    • 제목 10자 제한으로 인해 현재 비활성화되어 있습니다.<br>
    • 향후 업데이트에서 활성화될 예정입니다.<br>
</p>

<h2 style="color: #ffffff; margin-top: 20px;">7. 주의사항</h2>
<p style="color: #ffd6cf; line-height: 1.8;">
    • 이 프로그램은 테스트용 라이센스로 제공됩니다.<br>
    • 2025-12-31까지만 작동합니다.<br>
    • 실제 업로드 전에 테스트 모드로 먼저 확인하세요.<br>
    • 네이티브 앱 업로더는 관리자 권한이 필요할 수 있습니다.<br>
    • 업로드 중에는 프로그램을 종료하지 마세요.<br>
    • 대량 업로드 시 사이트별 제한을 확인하세요.<br>
</p>

<h2 style="color: #ffffff; margin-top: 20px;">8. 문의 및 지원</h2>
<p style="color: #ffd6cf; line-height: 1.8;">
    • 프로그램 오류나 개선 사항은 개발자에게 문의하세요.<br>
    • 로그 파일을 첨부하면 더 빠른 해결이 가능합니다.<br>
    • 최신 버전을 사용하면 많은 문제가 해결됩니다.<br>
</p>
        """
        
        help_label = QLabel(help_text)
        help_label.setWordWrap(True)
        help_label.setStyleSheet("""
            QLabel {
                color: #ffd6cf;
                font-size: 13px;
                line-height: 1.8;
                padding: 20px;
                background: transparent;
            }
        """)
        help_label.setTextFormat(Qt.RichText)
        content_layout.addWidget(help_label)
        content_layout.addStretch()
        
        scroll.setWidget(content_widget)
        layout.addWidget(scroll, 1)

