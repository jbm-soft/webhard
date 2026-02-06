"""
사용자 추가 스크립트
"""
import sqlite3
import hashlib
import sys
from pathlib import Path

DB_PATH = Path(__file__).parent / 'auth.db'

def hash_password(password):
    """비밀번호 해싱"""
    return hashlib.sha256(password.encode()).hexdigest()

def add_user(user_id, password, status='active', license_status='active', expires_at=None):
    """사용자 추가"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    password_hash = hash_password(password)
    
    try:
        # 사용자 추가
        cursor.execute('''
            INSERT INTO users (user_id, password_hash, status)
            VALUES (?, ?, ?)
        ''', (user_id, password_hash, status))
        
        # 라이센스 추가
        cursor.execute('''
            INSERT INTO licenses (user_id, status, expires_at)
            VALUES (?, ?, ?)
        ''', (user_id, license_status, expires_at))
        
        conn.commit()
        print(f"✅ 사용자 추가 완료: {user_id}")
        return True
    except sqlite3.IntegrityError:
        print(f"❌ 사용자 ID가 이미 존재합니다: {user_id}")
        return False
    except Exception as e:
        print(f"❌ 오류: {e}")
        return False
    finally:
        conn.close()

def list_users():
    """사용자 목록"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        SELECT u.user_id, u.status, u.last_login, l.status, l.expires_at
        FROM users u
        LEFT JOIN licenses l ON u.user_id = l.user_id
        ORDER BY u.created_at DESC
    ''')
    
    print("\n사용자 목록:")
    print("-" * 80)
    for row in cursor.fetchall():
        print(f"ID: {row[0]}, 상태: {row[1]}, 마지막 로그인: {row[2]}, 라이센스: {row[3]}, 만료일: {row[4]}")
    print("-" * 80)
    
    conn.close()

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("사용법:")
        print("  python setup.py add <user_id> <password>")
        print("  python setup.py list")
        sys.exit(1)
    
    command = sys.argv[1]
    
    if command == 'add':
        if len(sys.argv) < 4:
            print("사용법: python setup.py add <user_id> <password>")
            sys.exit(1)
        user_id = sys.argv[2]
        password = sys.argv[3]
        add_user(user_id, password)
    elif command == 'list':
        list_users()
    else:
        print(f"알 수 없는 명령: {command}")


