# 빠른 시작 가이드 🚀

## 1분 안에 로컬 테스트하기

### 1. 서버 실행
```bash
cd auth_server
pip install -r requirements.txt
python app_render.py
```

### 2. 다른 터미널에서 테스트
```bash
cd auth_server
python test_local.py
```

### 3. 프로그램에서 테스트
1. `sites/auth_config.yaml` 수정:
   ```yaml
   base_url: "http://localhost:5000/api"
   ```

2. 프로그램 실행 → 로그인 다이얼로그에서:
   - 사용자 ID: `admin`
   - 비밀번호: `admin123`

---

## Render 배포 (5분)

### 1. GitHub 업로드
```bash
cd auth_server
git init
git add .
git commit -m "Initial commit"
# GitHub에서 새 저장소 생성 후
git remote add origin https://github.com/your-username/auth-server.git
git push -u origin main
```

### 2. Render 배포
1. https://render.com 접속
2. GitHub 로그인
3. "New Web Service" → 저장소 선택
4. 설정:
   - Build: `pip install -r requirements.txt`
   - Start: `python app_render.py`
   - Plan: **Free**
5. 배포 완료!

### 3. 클라이언트 설정
`sites/auth_config.yaml`:
```yaml
base_url: "https://your-app-name.onrender.com/api"
```

---

## 사용자 추가 (2분)

### Python으로 추가
```python
import requests

# 로그인
r = requests.post('https://your-app.onrender.com/api/auth/login', json={
    'user_id': 'admin', 'password': 'admin123'
})
token = r.json()['token']

# 사용자 추가
requests.post('https://your-app.onrender.com/api/admin/add_user',
    headers={'Authorization': f'Bearer {token}'},
    json={
        'user_id': 'user123',
        'password': 'pass123',
        'expires_at': '2025-12-31'  # 만료일
    }
)
```

---

## 완료! ✅

이제 프로그램이 24시간마다 기한을 확인하고, 만료 시 자동 종료됩니다!


