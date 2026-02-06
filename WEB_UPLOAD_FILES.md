# 웹 업로드 파일 경로 목록

네이티브 앱이 아닌 **웹 기반 업로드**를 처리하는 파일들의 경로입니다.

## 메인 업로드 파일
- **`app/tabs/upload_test_tab.py`** - 모든 웹 업로드 로직이 포함된 메인 파일
  - `_upload_to_megafile()` - 메가파일 (hybrid 방식)
  - `_upload_to_smartfile()` - 스마트파일
  - `_upload_to_filejo()` - 파일조
  - `_upload_to_sharebox()` - 쉐어박스
  - `_upload_to_filesun()` - 파일썬
  - `_upload_to_filemong()` - 파일몽
  - `_upload_to_filestar()` - 파일스타
  - `_upload_to_ssadafile()` - 싸다파일
  - `_upload_to_yesfile()` - 예스파일

## 스마트파일 전용 업로더
- **`app/tabs/smartfile_uploader.py`** - 스마트파일 전용 업로더 클래스
  - `SmartFileUploader` 클래스
  - 로컬 업로더와 Socket.IO 통신 처리
  - 파일 선택 및 메타데이터 입력 로직

## 웹 업로드 사이트 목록 (upload_info.yaml 기준)

### Hybrid 방식
- **메가파일** - `g_UploadList` 주입 방식

### Web 방식
- **스마트파일** - 웹 기반 업로드
- **파일조** - 웹 기반 업로드
- **쉐어박스** - 웹 기반 업로드
- **파일썬** - 웹 기반 업로드
- **파일몽** - 웹 기반 업로드 (팝업)
- **파일스타** - 웹 기반 업로드
- **싸다파일** - 웹 기반 업로드 (팝업)
- **예스파일** - 웹 기반 업로드

## 네이티브 앱 사이트 (제외)
- 빅파일 - `app/uploader/bigfile_uploader.py`
- 파일시티 - `app/uploader/filecity_uploader.py`
- 미투디스크 - `app/uploader/me2disk_uploader.py`
- 파일캐스트 - `app/uploader/filecast_uploader.py` (있을 경우)


