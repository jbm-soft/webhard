"""
Render 무료 호스팅용 Flask 인증 서버
완전 무료로 운영 가능
"""
from flask import Flask, request, jsonify
from flask_cors import CORS
import sqlite3
import hashlib
import secrets
import jwt
import datetime
import os
from functools import wraps
from pathlib import Path

app = Flask(__name__)
CORS(app)

# 설정
SECRET_KEY = os.environ.get('SECRET_KEY', secrets.token_urlsafe(32))
JWT_ALGORITHM = 'HS256'
JWT_EXPIRATION_HOURS = 24

# Render는 /tmp 디렉토리를 사용 (임시 파일 저장)
DB_PATH = Path('/tmp/auth.db') if os.path.exists('/tmp') else Path(__file__).parent / 'auth.db'

def init_db():
    """데이터베이스 초기화"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            status TEXT DEFAULT 'active',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            last_login TIMESTAMP
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS licenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id TEXT NOT NULL,
            status TEXT DEFAULT 'active',
            expires_at TIMESTAMP,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(user_id)
        )
    ''')
    
    # 기본 관리자 계정 (비밀번호: admin123)
    admin_password_hash = hashlib.sha256('admin123'.encode()).hexdigest()
    cursor.execute('''
        INSERT OR IGNORE INTO users (user_id, password_hash, status)
        VALUES (?, ?, ?)
    ''', ('admin', admin_password_hash, 'active'))
    
    # 관리자 라이센스 (만료일 없음 = 무제한)
    cursor.execute('''
        INSERT OR IGNORE INTO licenses (user_id, status, expires_at)
        VALUES (?, ?, ?)
    ''', ('admin', 'active', None))
    
    conn.commit()
    conn.close()

def hash_password(password):
    """비밀번호 해싱"""
    return hashlib.sha256(password.encode()).hexdigest()

def verify_token(token):
    """JWT 토큰 검증"""
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[JWT_ALGORITHM])
        return payload
    except:
        return None

def require_auth(f):
    """인증 데코레이터"""
    @wraps(f)
    def decorated(*args, **kwargs):
        token = request.headers.get('Authorization', '').replace('Bearer ', '')
        if not token:
            return jsonify({'success': False, 'message': '토큰이 필요합니다'}), 401
        
        payload = verify_token(token)
        if not payload:
            return jsonify({'success': False, 'message': '유효하지 않은 토큰'}), 401
        
        request.user_id = payload.get('user_id')
        return f(*args, **kwargs)
    return decorated

@app.route('/api/auth/login', methods=['POST'])
def login():
    """로그인"""
    data = request.json
    user_id = data.get('user_id', '').strip()
    password = data.get('password', '').strip()
    
    if not user_id or not password:
        return jsonify({
            'success': False,
            'message': '사용자 ID와 비밀번호를 입력하세요'
        }), 400
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    password_hash = hash_password(password)
    cursor.execute('''
        SELECT user_id, status FROM users
        WHERE user_id = ? AND password_hash = ?
    ''', (user_id, password_hash))
    
    user = cursor.fetchone()
    
    if not user:
        conn.close()
        return jsonify({
            'success': False,
            'message': '사용자 ID 또는 비밀번호가 올바르지 않습니다'
        }), 401
    
    db_user_id, db_status = user
    
    if db_status != 'active':
        conn.close()
        return jsonify({
            'success': False,
            'message': f'계정이 {db_status} 상태입니다'
        }), 403
    
    # 라이센스 확인
    cursor.execute('''
        SELECT status, expires_at FROM licenses
        WHERE user_id = ? ORDER BY created_at DESC LIMIT 1
    ''', (db_user_id,))
    
    license_info = cursor.fetchone()
    
    if not license_info:
        conn.close()
        return jsonify({
            'success': False,
            'message': '라이센스가 없습니다'
        }), 403
    
    license_status, expires_at = license_info
    
    # 만료일 확인
    if expires_at:
        try:
            expires_dt = datetime.datetime.fromisoformat(expires_at)
            if datetime.datetime.now() > expires_dt:
                conn.close()
                return jsonify({
                    'success': False,
                    'message': '라이센스가 만료되었습니다'
                }), 403
        except:
            pass
    
    if license_status != 'active':
        conn.close()
        return jsonify({
            'success': False,
            'message': f'라이센스가 {license_status} 상태입니다'
        }), 403
    
    # 마지막 로그인 업데이트
    cursor.execute('''
        UPDATE users SET last_login = CURRENT_TIMESTAMP
        WHERE user_id = ?
    ''', (db_user_id,))
    conn.commit()
    conn.close()
    
    # JWT 토큰 생성
    token = jwt.encode(
        {
            'user_id': db_user_id,
            'exp': datetime.datetime.utcnow() + datetime.timedelta(hours=JWT_EXPIRATION_HOURS)
        },
        SECRET_KEY,
        algorithm=JWT_ALGORITHM
    )
    
    return jsonify({
        'success': True,
        'token': token,
        'message': '로그인 성공'
    })

@app.route('/api/auth/status', methods=['GET'])
@require_auth
def check_status():
    """상태 확인 (기한 체크)"""
    user_id = request.user_id
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # 사용자 상태
    cursor.execute('SELECT status FROM users WHERE user_id = ?', (user_id,))
    user = cursor.fetchone()
    
    if not user or user[0] != 'active':
        conn.close()
        return jsonify({
            'success': False,
            'status': 'suspended',
            'message': '계정이 비활성화되었습니다'
        }), 403
    
    # 라이센스 확인
    cursor.execute('''
        SELECT status, expires_at FROM licenses
        WHERE user_id = ? ORDER BY created_at DESC LIMIT 1
    ''', (user_id,))
    
    license_info = cursor.fetchone()
    conn.close()
    
    if not license_info:
        return jsonify({
            'success': False,
            'status': 'expired',
            'message': '라이센스가 없습니다'
        }), 403
    
    license_status, expires_at = license_info
    
    # 만료일 확인
    if expires_at:
        try:
            expires_dt = datetime.datetime.fromisoformat(expires_at)
            now = datetime.datetime.now()
            if now > expires_dt:
                return jsonify({
                    'success': False,
                    'status': 'expired',
                    'message': f'라이센스가 만료되었습니다 (만료일: {expires_at})'
                }), 403
        except:
            pass
    
    if license_status == 'active':
        expires_msg = f"만료일: {expires_at}" if expires_at else "만료일 없음 (무제한)"
        return jsonify({
            'success': True,
            'status': 'active',
            'message': f'정상 사용 가능 ({expires_msg})'
        })
    elif license_status == 'suspended':
        return jsonify({
            'success': False,
            'status': 'suspended',
            'message': '라이센스가 중지되었습니다'
        }), 403
    else:
        return jsonify({
            'success': False,
            'status': 'expired',
            'message': '라이센스가 만료되었습니다'
        }), 403

@app.route('/api/auth/logout', methods=['POST'])
@require_auth
def logout():
    """로그아웃"""
    return jsonify({
        'success': True,
        'message': '로그아웃 성공'
    })

# 관리자 API - 사용자 추가/수정
@app.route('/api/admin/users', methods=['GET'])
@require_auth
def list_users():
    """사용자 목록"""
    if request.user_id != 'admin':
        return jsonify({'success': False, 'message': '권한이 없습니다'}), 403
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        SELECT u.user_id, u.status, u.last_login, l.status, l.expires_at
        FROM users u
        LEFT JOIN licenses l ON u.user_id = l.user_id
        ORDER BY u.created_at DESC
    ''')
    
    users = []
    for row in cursor.fetchall():
        users.append({
            'user_id': row[0],
            'status': row[1],
            'last_login': row[2],
            'license_status': row[3],
            'expires_at': row[4]
        })
    
    conn.close()
    return jsonify({'success': True, 'users': users})

@app.route('/api/admin/add_user', methods=['POST'])
@require_auth
def add_user():
    """사용자 추가 (관리자용)"""
    if request.user_id != 'admin':
        return jsonify({'success': False, 'message': '권한이 없습니다'}), 403
    
    data = request.json
    user_id = data.get('user_id', '').strip()
    password = data.get('password', '').strip()
    expires_at = data.get('expires_at', '').strip()  # YYYY-MM-DD 형식
    
    if not user_id or not password:
        return jsonify({'success': False, 'message': 'user_id와 password가 필요합니다'}), 400
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    password_hash = hash_password(password)
    
    try:
        # 사용자 추가
        cursor.execute('''
            INSERT INTO users (user_id, password_hash, status)
            VALUES (?, ?, ?)
        ''', (user_id, password_hash, 'active'))
        
        # 라이센스 추가 (만료일 설정)
        expires_datetime = None
        if expires_at:
            try:
                expires_datetime = datetime.datetime.strptime(expires_at, '%Y-%m-%d').isoformat()
            except:
                return jsonify({'success': False, 'message': '만료일 형식이 올바르지 않습니다 (YYYY-MM-DD)'}), 400
        
        cursor.execute('''
            INSERT INTO licenses (user_id, status, expires_at)
            VALUES (?, ?, ?)
        ''', (user_id, 'active', expires_datetime))
        
        conn.commit()
        conn.close()
        
        return jsonify({
            'success': True,
            'message': f'사용자 {user_id} 추가 완료 (만료일: {expires_at or "없음"})'
        })
    except sqlite3.IntegrityError:
        conn.close()
        return jsonify({'success': False, 'message': '사용자 ID가 이미 존재합니다'}), 400
    except Exception as e:
        conn.close()
        return jsonify({'success': False, 'message': f'오류: {str(e)}'}), 500

@app.route('/api/admin/update_expiry', methods=['POST'])
@require_auth
def update_expiry():
    """만료일 수정 (관리자용)"""
    if request.user_id != 'admin':
        return jsonify({'success': False, 'message': '권한이 없습니다'}), 403
    
    data = request.json
    target_user_id = data.get('user_id', '').strip()
    expires_at = data.get('expires_at', '').strip()  # YYYY-MM-DD 또는 null
    
    if not target_user_id:
        return jsonify({'success': False, 'message': 'user_id가 필요합니다'}), 400
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    expires_datetime = None
    if expires_at:
        try:
            expires_datetime = datetime.datetime.strptime(expires_at, '%Y-%m-%d').isoformat()
        except:
            return jsonify({'success': False, 'message': '만료일 형식이 올바르지 않습니다 (YYYY-MM-DD)'}), 400
    
    cursor.execute('''
        UPDATE licenses SET expires_at = ?
        WHERE user_id = ?
    ''', (expires_datetime, target_user_id))
    
    if cursor.rowcount == 0:
        conn.close()
        return jsonify({'success': False, 'message': '사용자를 찾을 수 없습니다'}), 404
    
    conn.commit()
    conn.close()
    
    return jsonify({
        'success': True,
        'message': f'{target_user_id}의 만료일이 {expires_at or "없음 (무제한)"}로 변경되었습니다'
    })

@app.route('/api/admin/suspend', methods=['POST'])
@require_auth
def suspend_user():
    """사용자 중지"""
    if request.user_id != 'admin':
        return jsonify({'success': False, 'message': '권한이 없습니다'}), 403
    
    data = request.json
    target_user_id = data.get('user_id')
    
    if not target_user_id:
        return jsonify({'success': False, 'message': 'user_id가 필요합니다'}), 400
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        UPDATE licenses SET status = 'suspended'
        WHERE user_id = ?
    ''', (target_user_id,))
    conn.commit()
    conn.close()
    
    return jsonify({
        'success': True,
        'message': f'{target_user_id} 사용자가 중지되었습니다'
    })

@app.route('/api/health', methods=['GET'])
def health():
    """서버 상태 확인"""
    return jsonify({
        'status': 'ok',
        'message': '서버가 정상 작동 중입니다'
    })

if __name__ == '__main__':
    init_db()
    
    print("=" * 50)
    print("🚀 Flask 인증 서버 (Render 배포용)")
    print("=" * 50)
    print(f"📁 데이터베이스: {DB_PATH}")
    print(f"🔑 기본 관리자: admin / admin123")
    print("=" * 50)
    
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)


