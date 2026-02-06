# Flask 인증 서버

라이센스 관리용 간단한 Flask 서버입니다.

## 설치 및 실행

### 1. 의존성 설치
```bash
cd auth_server
pip install -r requirements.txt
```

### 2. 서버 실행
```bash
python app.py
```

서버가 `http://localhost:5000`에서 실행됩니다.

## 기본 계정

- **사용자 ID**: `admin`
- **비밀번호**: `admin123`

⚠️ **실제 운영 시 반드시 비밀번호를 변경하세요!**

## API 엔드포인트

### 로그인
```
POST /api/auth/login
Body: {
    "user_id": "admin",
    "password": "admin123"
}
Response: {
    "success": true,
    "token": "jwt_token_here"
}
```

### 상태 확인 (Heartbeat)
```
GET /api/auth/status
Headers: {
    "Authorization": "Bearer jwt_token_here"
}
Response: {
    "success": true,
    "status": "active"
}
```

### 로그아웃
```
POST /api/auth/logout
Headers: {
    "Authorization": "Bearer jwt_token_here"
}
```

## 관리자 API

### 사용자 목록
```
GET /api/admin/users
Headers: {
    "Authorization": "Bearer admin_token"
}
```

### 사용자 중지
```
POST /api/admin/suspend
Headers: {
    "Authorization": "Bearer admin_token"
}
Body: {
    "user_id": "target_user_id"
}
```

## 데이터베이스

SQLite 데이터베이스 (`auth.db`)가 자동으로 생성됩니다.

### 사용자 추가 (수동)

Python으로 직접 추가:
```python
import sqlite3
import hashlib

conn = sqlite3.connect('auth.db')
cursor = conn.cursor()

user_id = 'new_user'
password = 'password123'
password_hash = hashlib.sha256(password.encode()).hexdigest()

cursor.execute('''
    INSERT INTO users (user_id, password_hash, status)
    VALUES (?, ?, ?)
''', (user_id, password_hash, 'active'))

cursor.execute('''
    INSERT INTO licenses (user_id, status, expires_at)
    VALUES (?, ?, ?)
''', (user_id, 'active', None))

conn.commit()
conn.close()
```

## 프로덕션 배포

### 1. Gunicorn 사용 (권장)
```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

### 2. HTTPS 설정 (Let's Encrypt)
```bash
# Certbot 설치 후
certbot --nginx -d your-domain.com
```

### 3. 환경 변수 설정
```bash
export SECRET_KEY="your-secret-key-here"
export FLASK_ENV="production"
```

## 보안 권장사항

1. ✅ **HTTPS 필수**: 모든 통신 암호화
2. ✅ **비밀번호 강화**: bcrypt 사용 (현재는 SHA256, 간단한 버전)
3. ✅ **Rate Limiting**: 무차별 대입 공격 방지
4. ✅ **입력 검증**: SQL Injection 방지
5. ✅ **정기적 백업**: 데이터베이스 백업

## 문제 해결

### 포트가 이미 사용 중
```bash
# 다른 포트 사용
python app.py --port 5001
```

### 데이터베이스 초기화
```bash
# auth.db 파일 삭제 후 재실행
rm auth.db
python app.py
```


