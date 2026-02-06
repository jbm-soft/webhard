# 라이센스 원격 제어 가이드

## 개요

이 프로그램은 원격 서버를 통해 라이센스를 제어할 수 있습니다. 서버에서 라이센스를 연장하거나 취소하면 클라이언트 프로그램이 자동으로 반영됩니다.

## 시스템 구조

1. **클라이언트 (프로그램)**: `app/core/license_check.py`
   - 프로그램 시작 시 서버에서 라이센스 정보를 가져옴
   - 캐시 파일(`configs/license_cache.json`)에 저장하여 오프라인에서도 작동
   - 서버 연결 실패 시 로컬 기본값 사용

2. **서버**: `license_server_example.py` (예제)
   - Flask 기반 간단한 라이센스 서버
   - 실제 배포 시 보안 강화 필요

## 설정 방법

### 1. 서버 설정

1. `license_server_example.py` 파일을 서버에 배포
2. Flask 설치: `pip install flask`
3. 서버 실행: `python license_server_example.py`
4. 실제 배포 시:
   - HTTPS 사용 (SSL 인증서 필요)
   - 관리자 비밀번호 변경 (`ADMIN_PASSWORD`)
   - 데이터베이스 사용 (SQLite, MySQL 등)
   - 방화벽 설정

### 2. 클라이언트 설정

`app/core/license_check.py` 파일에서 서버 URL 변경:

```python
LICENSE_SERVER_URL = "https://your-license-server.com/api/check"  # 실제 서버 URL로 변경
```

## 사용 방법

### 라이센스 연장

서버에서 POST 요청:

```bash
curl -X POST http://your-server.com/api/update \
  -H "Content-Type: application/json" \
  -d '{
    "password": "your_admin_password",
    "license_key": "client_license_key",
    "action": "extend",
    "days": 30
  }'
```

### 라이센스 취소

```bash
curl -X POST http://your-server.com/api/update \
  -H "Content-Type: application/json" \
  -d '{
    "password": "your_admin_password",
    "license_key": "client_license_key",
    "action": "revoke"
  }'
```

### 라이센스 일시 중지

```bash
curl -X POST http://your-server.com/api/update \
  -H "Content-Type: application/json" \
  -d '{
    "password": "your_admin_password",
    "license_key": "client_license_key",
    "action": "suspend"
  }'
```

### 라이센스 목록 조회

```bash
curl "http://your-server.com/api/list?password=your_admin_password"
```

## 라이센스 키 확인

프로그램이 실행되면 `configs/license_cache.json` 파일이 생성되거나, 로그에서 라이센스 키를 확인할 수 있습니다.

또는 Python으로 직접 확인:

```python
from app.core.license_check import _get_license_key
print(_get_license_key())
```

## 보안 권장사항

1. **HTTPS 사용**: 모든 통신은 HTTPS로 암호화
2. **강력한 비밀번호**: 관리자 비밀번호는 복잡하게 설정
3. **API 키 인증**: 추가적인 API 키 인증 추가
4. **Rate Limiting**: API 호출 제한 설정
5. **로그 기록**: 모든 라이센스 변경 사항 로그 기록
6. **데이터베이스**: JSON 파일 대신 실제 DB 사용

## 문제 해결

### 서버 연결 실패
- 네트워크 연결 확인
- 방화벽 설정 확인
- 서버 URL 확인
- 오프라인 모드: 캐시 파일 사용 (최대 7일)

### 라이센스가 반영되지 않음
- 캐시 파일 삭제: `configs/license_cache.json` 삭제 후 재시작
- 서버에서 라이센스 상태 확인
- 프로그램 재시작

