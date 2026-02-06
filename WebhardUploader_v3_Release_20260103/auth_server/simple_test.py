"""간단한 테스트 스크립트"""
import requests
import json
import sys

BASE_URL = "http://localhost:5000/api"

def test():
    print("=" * 50)
    print("인증 서버 테스트 시작")
    print("=" * 50)
    
    # 1. 서버 상태 확인
    try:
        r = requests.get(f"{BASE_URL.replace('/api', '')}/api/health", timeout=2)
        print(f"[1] 서버 상태: {r.json()}")
    except Exception as e:
        print(f"[1] 서버 연결 실패: {e}")
        print("서버가 실행 중인지 확인하세요: python app_render.py")
        return False
    
    # 2. 관리자 로그인
    print("\n[2] 관리자 로그인 테스트...")
    try:
        r = requests.post(f"{BASE_URL}/auth/login", json={
            'user_id': 'admin',
            'password': 'admin123'
        }, timeout=5)
        print(f"상태 코드: {r.status_code}")
        data = r.json()
        print(f"응답: {json.dumps(data, indent=2, ensure_ascii=False)}")
        
        if r.status_code == 200 and data.get('success'):
            token = data.get('token')
            print(f"로그인 성공! 토큰: {token[:30]}...")
            
            # 3. 상태 확인
            print("\n[3] 상태 확인 테스트...")
            r2 = requests.get(f"{BASE_URL}/auth/status",
                headers={'Authorization': f'Bearer {token}'},
                timeout=5)
            print(f"상태 코드: {r2.status_code}")
            print(f"응답: {json.dumps(r2.json(), indent=2, ensure_ascii=False)}")
            
            # 4. 사용자 추가
            print("\n[4] 사용자 추가 테스트...")
            r3 = requests.post(f"{BASE_URL}/admin/add_user",
                headers={'Authorization': f'Bearer {token}'},
                json={
                    'user_id': 'test_user',
                    'password': 'test123',
                    'expires_at': '2025-12-31'
                },
                timeout=5)
            print(f"상태 코드: {r3.status_code}")
            print(f"응답: {json.dumps(r3.json(), indent=2, ensure_ascii=False)}")
            
            print("\n" + "=" * 50)
            print("모든 테스트 완료!")
            print("=" * 50)
            return True
        else:
            print("로그인 실패")
            return False
    except Exception as e:
        print(f"오류: {e}")
        return False

if __name__ == '__main__':
    success = test()
    sys.exit(0 if success else 1)


