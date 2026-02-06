"""
로컬 서버 테스트 스크립트
서버 실행 후 이 스크립트로 테스트
"""
import requests
import json

BASE_URL = "http://localhost:5000/api"

def test_login():
    """로그인 테스트"""
    print("=" * 50)
    print("1. 관리자 로그인 테스트")
    print("=" * 50)
    
    response = requests.post(f"{BASE_URL}/auth/login", json={
        'user_id': 'admin',
        'password': 'admin123'
    })
    
    print(f"상태 코드: {response.status_code}")
    print(f"응답: {json.dumps(response.json(), indent=2, ensure_ascii=False)}")
    
    if response.status_code == 200:
        token = response.json().get('token')
        print(f"\n✅ 로그인 성공!")
        print(f"토큰: {token[:50]}...")
        return token
    else:
        print(f"\n❌ 로그인 실패")
        return None

def test_add_user(token):
    """사용자 추가 테스트"""
    print("\n" + "=" * 50)
    print("2. 사용자 추가 테스트")
    print("=" * 50)
    
    response = requests.post(
        f"{BASE_URL}/admin/add_user",
        headers={'Authorization': f'Bearer {token}'},
        json={
            'user_id': 'test_user',
            'password': 'test123',
            'expires_at': '2025-12-31'
        }
    )
    
    print(f"상태 코드: {response.status_code}")
    print(f"응답: {json.dumps(response.json(), indent=2, ensure_ascii=False)}")
    
    if response.status_code == 200:
        print(f"\n✅ 사용자 추가 성공!")
        return True
    else:
        print(f"\n❌ 사용자 추가 실패")
        return False

def test_user_login():
    """추가한 사용자로 로그인 테스트"""
    print("\n" + "=" * 50)
    print("3. 추가한 사용자 로그인 테스트")
    print("=" * 50)
    
    response = requests.post(f"{BASE_URL}/auth/login", json={
        'user_id': 'test_user',
        'password': 'test123'
    })
    
    print(f"상태 코드: {response.status_code}")
    print(f"응답: {json.dumps(response.json(), indent=2, ensure_ascii=False)}")
    
    if response.status_code == 200:
        token = response.json().get('token')
        print(f"\n✅ 로그인 성공!")
        return token
    else:
        print(f"\n❌ 로그인 실패")
        return None

def test_status_check(token):
    """상태 확인 테스트"""
    print("\n" + "=" * 50)
    print("4. 상태 확인 테스트 (기한 체크)")
    print("=" * 50)
    
    response = requests.get(
        f"{BASE_URL}/auth/status",
        headers={'Authorization': f'Bearer {token}'}
    )
    
    print(f"상태 코드: {response.status_code}")
    print(f"응답: {json.dumps(response.json(), indent=2, ensure_ascii=False)}")
    
    if response.status_code == 200:
        print(f"\n✅ 상태 확인 성공!")
        return True
    else:
        print(f"\n❌ 상태 확인 실패")
        return False

def test_list_users(admin_token):
    """사용자 목록 확인"""
    print("\n" + "=" * 50)
    print("5. 사용자 목록 확인")
    print("=" * 50)
    
    response = requests.get(
        f"{BASE_URL}/admin/users",
        headers={'Authorization': f'Bearer {admin_token}'}
    )
    
    print(f"상태 코드: {response.status_code}")
    if response.status_code == 200:
        users = response.json().get('users', [])
        print(f"\n총 {len(users)}명의 사용자:")
        for user in users:
            print(f"  - {user['user_id']}: 상태={user['status']}, 라이센스={user['license_status']}, 만료일={user['expires_at'] or '무제한'}")
        print(f"\n✅ 사용자 목록 확인 완료!")
    else:
        print(f"응답: {json.dumps(response.json(), indent=2, ensure_ascii=False)}")

if __name__ == '__main__':
    print("🧪 로컬 서버 테스트 시작")
    print("⚠️  서버가 http://localhost:5000 에서 실행 중이어야 합니다!")
    print()
    
    try:
        # 1. 관리자 로그인
        admin_token = test_login()
        if not admin_token:
            print("\n❌ 관리자 로그인 실패. 서버가 실행 중인지 확인하세요.")
            exit(1)
        
        # 2. 사용자 추가
        if test_add_user(admin_token):
            # 3. 추가한 사용자로 로그인
            user_token = test_user_login()
            
            if user_token:
                # 4. 상태 확인
                test_status_check(user_token)
        
        # 5. 사용자 목록
        test_list_users(admin_token)
        
        print("\n" + "=" * 50)
        print("✅ 모든 테스트 완료!")
        print("=" * 50)
        
    except requests.exceptions.ConnectionError:
        print("\n❌ 서버에 연결할 수 없습니다.")
        print("서버가 실행 중인지 확인하세요: python app_render.py")
    except Exception as e:
        print(f"\n❌ 오류 발생: {e}")


