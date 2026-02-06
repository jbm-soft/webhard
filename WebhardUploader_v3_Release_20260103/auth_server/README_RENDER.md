# Render 무료 배포 완전 가이드

## 🎯 목표
- **완전 무료**로 서버 운영
- 내 컴퓨터 꺼도 작동
- 사용자별 기한 관리
- 원격 중지 가능

## 📋 배포 단계

### 1단계: GitHub 저장소 생성
```bash
cd auth_server
git init
git add .
git commit -m "Initial commit"
git remote add origin https://github.com/your-username/auth-server.git
git push -u origin main
```

### 2단계: Render 배포
1. https://render.com 접속
2. "Get Started for Free" 클릭
3. GitHub 계정으로 로그인
4. "New +" → "Web Service" 클릭
5. GitHub 저장소 선택
6. 설정:
   - **Name**: `auth-server` (원하는 이름)
   - **Environment**: `Python 3`
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `python app_render.py`
   - **Plan**: **Free** 선택
7. "Create Web Service" 클릭

### 3단계: 환경 변수 설정 (선택사항)
- `SECRET_KEY`: 랜덤 문자열 생성 (자동 생성 가능)

### 4단계: 배포 완료
- 배포 후 URL 확인: `https://your-app-name.onrender.com`
- **완전 무료!** 🎉

## 🔧 클라이언트 설정

` sites/auth_config.yaml` 수정:
```yaml
auth_server:
  base_url: "https://your-app-name.onrender.com/api"
```

## 👤 사용자 관리

### 방법 1: API 사용 (curl)
```bash
# 1. 관리자 로그인하여 토큰 받기
curl -X POST https://your-app.onrender.com/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"user_id": "admin", "password": "admin123"}'

# 2. 사용자 추가
curl -X POST https://your-app.onrender.com/api/admin/add_user \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "user123",
    "password": "password123",
    "expires_at": "2025-12-31"
  }'
```

### 방법 2: Python 스크립트
```python
import requests

# 로그인
response = requests.post('https://your-app.onrender.com/api/auth/login', json={
    'user_id': 'admin',
    'password': 'admin123'
})
token = response.json()['token']

# 사용자 추가
requests.post('https://your-app.onrender.com/api/admin/add_user',
    headers={'Authorization': f'Bearer {token}'},
    json={
        'user_id': 'user123',
        'password': 'password123',
        'expires_at': '2025-12-31'
    }
)
```

## 📊 기한 관리 시스템

### 동작 방식
1. **사용자 추가 시**: 만료일 설정 (예: `2025-12-31`)
2. **프로그램 시작 시**: 로그인 후 토큰 발급
3. **24시간마다**: 서버에 기한 확인 요청
4. **만료 시**: 프로그램 자동 종료

### 만료일 설정 예시
- `2025-12-31`: 2025년 12월 31일까지 사용 가능
- `null` 또는 비워두기: 무제한 사용

## ⚠️ 무료 티어 제한

### Render 무료 티어
- **750시간/월**: 충분함 (24시간 × 31일 = 744시간)
- **15분 비활성 시 슬리프 모드**: 첫 요청 시 약간 지연 (정상)
- **자동 HTTPS**: 무료 제공

### 슬리프 모드 대응
- 첫 요청이 느릴 수 있음 (정상)
- 클라이언트에서 재시도 로직 포함됨

## 🔒 보안 권장사항

1. ✅ **관리자 비밀번호 변경**: 기본 `admin123` 변경 필수
2. ✅ **HTTPS 사용**: Render 자동 제공
3. ✅ **토큰 만료**: 24시간 후 자동 만료
4. ✅ **입력 검증**: SQL Injection 방지

## 💰 비용

- **서버**: 무료 (Render)
- **도메인**: 무료 (Render 서브도메인)
- **SSL**: 무료 (자동)
- **총 비용**: **완전 무료** 🎉

## 🚀 다음 단계

1. Render에 배포
2. 클라이언트 설정 업데이트
3. 테스트 사용자 추가
4. 프로그램에서 테스트

완료! 이제 완전 무료로 라이센스 관리 시스템을 운영할 수 있습니다! 🎉


