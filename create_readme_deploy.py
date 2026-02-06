"""README 파일 생성"""
from pathlib import Path
from datetime import datetime

TODAY = datetime.now().strftime("%Y%m%d")
from datetime import datetime
TODAY = datetime.now().strftime("%Y%m%d")
DEPLOY_PATH = Path(f"D:/webhard_uploader_{TODAY}")
folder_name = DEPLOY_PATH.name

readme_content = f"""================================================================================
  Webhard Uploader v3 - 완전한 독립 실행형 배포본
  배포 날짜: {TODAY}
  폴더명: {folder_name}
  Version: v3.0.0
================================================================================

📦 배포 내용
-----------
이 패키지는 Python 설치 없이 독립적으로 실행 가능한 완전한 배포 버전입니다.

✅ 모든 모듈과 종속성이 포함되어 있습니다
✅ 모든 IMPORT와 에셋 경로가 포함되어 있습니다
✅ EXE만 실행하면 로컬에서 실행한 것과 동일하게 작동합니다
✅ 다른 컴퓨터에 Python이나 다른 프로그램이 설치되어 있지 않아도 작동합니다

🚀 실행 방법
-----------

1. WebhardUploader.exe를 더블클릭하여 실행
2. Python 설치 불필요
3. 모든 의존성이 포함되어 있습니다
4. Chrome 브라우저만 설치되어 있으면 됩니다

📋 포함된 내용
--------------

- WebhardUploader.exe          : 메인 실행 파일
- _internal/                 : Python 런타임 및 모든 라이브러리
  ├── 모든 Python 모듈
  ├── PySide6 (GUI 프레임워크)
  ├── Selenium (웹 자동화)
  ├── pywinauto (Windows 자동화)
  ├── OpenCV, PIL (이미지 처리)
  └── 기타 모든 종속성

- sites/                      : 사이트 설정 파일
- schemas/                    : 스키마 파일
- configs/                    : 설정 파일 샘플
- data/                       : 데이터 파일
- themes/                     : 테마 파일
- assets/                     : 이미지 및 리소스
  ├── upload_factory_logo.ico
  ├── upload_factory_logo.png
  └── 기타 이미지 파일

- app/                        : 앱 데이터 및 설정
  ├── data/
  ├── qss/                    : 스타일시트
  ├── assets/                : 앱 리소스
  └── settings.yaml

- yesfile_image_uploader.py    : 예스파일 이미지 첨부 스크립트
- filemong_file_uploader.py    : 파일몽 파일 첨부 스크립트
- native_uploader_admin.py     : 네이티브 업로더 관리자 권한 스크립트
- close_megafile_dialog_admin.py: 메가파일 다이얼로그 닫기 스크립트
- close_popup.py              : 팝업 닫기 스크립트

🔧 주요 기능
-----------
✅ 예스파일: 이미지/파일 첨부 완전 자동화
✅ 파일몽: 네이티브 다이얼로그 완전 자동화
✅ 스마트파일, 파일썬: JPG/JPEG 자동 PNG 변환
✅ 빅파일, 파일시티, 미투디스크, 파일캐스트: 다중 파일 업로드 지원
✅ 모든 웹 기반 사이트: 안정적인 업로드 지원
✅ 메가파일: g_UploadList 주입 방식 지원

⚠️ 주의사항
-----------
- Windows 10 이상 필요
- Google Chrome 브라우저 필요 (최신 버전 권장)
- 예스파일/파일몽 사용 시 관리자 권한 요청이 나타날 수 있습니다 (정상 동작)
- 모든 폴더와 파일은 EXE와 같은 위치에 있어야 합니다
- 폴더 구조를 변경하지 마세요

📖 상세 문서
-----------
- PATCHNOTES_20260103.md : 이번 업데이트의 모든 개선사항
- 사용설명서_상세_20260103.md : 상세한 사용 방법 및 문제 해결
- SETUP.md : 설정 가이드

📞 지원
------
문제가 발생하면 다음을 확인하세요:
1. logs/ 폴더의 로그 파일 (프로그램 실행 후 생성됨)
2. 사용설명서_상세_20260103.md의 문제 해결 섹션
3. PATCHNOTES_20260103.md의 버그 수정 내역

================================================================================
Happy Uploading! 🎉
================================================================================
"""

readme_path = DEPLOY_PATH / "README_배포.txt"
with open(readme_path, 'w', encoding='utf-8') as f:
    f.write(readme_content)
print(f"[OK] README 파일 생성: {readme_path}")
