# Render 무료 호스팅 배포 가이드

## 완전 무료로 서버 운영하기 🎉

### 1. Render 계정 생성
1. https://render.com 접속
2. GitHub 계정으로 가입 (무료)

### 2. 저장소 연결
1. GitHub에 `auth_server` 폴더를 저장소로 푸시
2. Render 대시보드에서 "New Web Service" 클릭
3. GitHub 저장소 선택

### 3. 배포 설정
- **Name**: `auth-server` (원하는 이름)
- **Environment**: `Python 3`
- **Build Command**: `pip install -r requirements.txt`
- **Start Command**: `python app_render.py`
- **Plan**: **Free** 선택

### 4. 환경 변수 설정 (선택사항)
- `SECRET_KEY`: 랜덤 문자열 (자동 생성 가능)

### 5. 배포 완료
- 배포 후 URL 예: `https://auth-server.onrender.com`
- **완전 무료!** 🎉

## 클라이언트 설정

`sites/auth_config.yaml` 파일 수정:
```yaml
auth_server:
  base_url: "https://your-app-name.onrender.com/api"
  check_interval: 86400  # 24시간
```

## 관리자 API 사용법

### 사용자 추가
```bash
curl -X POST https://your-app.onrender.com/api/admin/add_user \
  -H "Authorization: Bearer YOUR_ADMIN_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "user123",
    "password": "password123",
    "expires_at": "2025-12-31"
  }'
```

### 만료일 수정
```bash
curl -X POST https://your-app.onrender.com/api/admin/update_expiry \
  -H "Authorization: Bearer YOUR_ADMIN_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "user123",
    "expires_at": "2026-01-31"
  }'
```

### 사용자 목록 확인
```bash
curl -X GET https://your-app.onrender.com/api/admin/users \
  -H "Authorization: Bearer YOUR_ADMIN_TOKEN"
```

## 무료 티어 제한

- **750시간/월**: 충분함 (24시간 × 31일 = 744시간)
- **15분 비활성 시 슬리프 모드**: 첫 요청 시 약간 지연 (정상)
- **자동 HTTPS**: 무료 제공

## 문제 해결

### 슬리프 모드
- 첫 요청이 느릴 수 있음 (정상)
- 15분마다 요청하면 슬리프 모드 방지 가능

### 데이터베이스 초기화
- Render 재배포 시 데이터베이스 초기화됨
- 중요 데이터는 정기적 백업 권장


