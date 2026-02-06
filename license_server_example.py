"""
라이센스 서버 예제 (Flask 기반)
실제 서버에 배포하여 사용하세요.

사용 방법:
1. Flask 설치: pip install flask
2. 서버 실행: python license_server_example.py
3. app/core/license_check.py의 LICENSE_SERVER_URL을 실제 서버 주소로 변경

API 엔드포인트:
- GET /api/check?license_key=xxx : 라이센스 확인
- POST /api/update : 라이센스 업데이트 (관리자용)
"""

from flask import Flask, request, jsonify
from datetime import datetime, timedelta
import json
from pathlib import Path

app = Flask(__name__)

# 라이센스 데이터베이스 (실제로는 DB 사용 권장)
LICENSE_DB = Path("license_database.json")

# 관리자 비밀번호 (실제로는 환경 변수나 설정 파일에서 가져오세요)
ADMIN_PASSWORD = "your_admin_password_here"


def load_license_db():
    """라이센스 DB 로드"""
    if LICENSE_DB.exists():
        return json.loads(LICENSE_DB.read_text(encoding='utf-8'))
    return {}


def save_license_db(data):
    """라이센스 DB 저장"""
    LICENSE_DB.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding='utf-8')


@app.route('/api/check', methods=['GET'])
def check_license():
    """라이센스 확인 API"""
    license_key = request.args.get('license_key', '')
    
    if not license_key:
        return jsonify({
            'valid': False,
            'error': 'license_key가 필요합니다'
        }), 400
    
    db = load_license_db()
    license_info = db.get(license_key)
    
    if not license_info:
        return jsonify({
            'valid': False,
            'error': '라이센스를 찾을 수 없습니다'
        }), 404
    
    expiry_date_str = license_info.get('expiry_date')
    if not expiry_date_str:
        return jsonify({
            'valid': False,
            'error': '만료일 정보가 없습니다'
        }), 400
    
    expiry_date = datetime.fromisoformat(expiry_date_str)
    is_valid = datetime.now() < expiry_date
    
    return jsonify({
        'valid': is_valid,
        'expiry_date': expiry_date_str,
        'license_key': license_key,
        'status': license_info.get('status', 'active')  # active, suspended, revoked
    })


@app.route('/api/update', methods=['POST'])
def update_license():
    """라이센스 업데이트 API (관리자용)"""
    data = request.get_json()
    
    # 관리자 인증
    password = data.get('password', '')
    if password != ADMIN_PASSWORD:
        return jsonify({
            'success': False,
            'error': '인증 실패'
        }), 401
    
    license_key = data.get('license_key', '')
    action = data.get('action', '')  # extend, revoke, suspend
    
    if not license_key:
        return jsonify({
            'success': False,
            'error': 'license_key가 필요합니다'
        }), 400
    
    db = load_license_db()
    
    if action == 'extend':
        # 라이센스 연장
        days = data.get('days', 30)  # 기본 30일 연장
        new_expiry = datetime.now() + timedelta(days=days)
        
        if license_key in db:
            # 기존 만료일과 비교하여 더 늦은 날짜 선택
            old_expiry_str = db[license_key].get('expiry_date')
            if old_expiry_str:
                old_expiry = datetime.fromisoformat(old_expiry_str)
                if old_expiry > new_expiry:
                    new_expiry = old_expiry + timedelta(days=days)
        else:
            # 새 라이센스 생성
            db[license_key] = {
                'created_at': datetime.now().isoformat(),
                'status': 'active'
            }
        
        db[license_key]['expiry_date'] = new_expiry.isoformat()
        db[license_key]['status'] = 'active'
        db[license_key]['last_updated'] = datetime.now().isoformat()
        
        save_license_db(db)
        
        return jsonify({
            'success': True,
            'expiry_date': new_expiry.isoformat(),
            'days_added': days
        })
    
    elif action == 'revoke':
        # 라이센스 취소
        if license_key in db:
            db[license_key]['status'] = 'revoked'
            db[license_key]['expiry_date'] = datetime.now().isoformat()  # 즉시 만료
            db[license_key]['last_updated'] = datetime.now().isoformat()
            save_license_db(db)
            
            return jsonify({
                'success': True,
                'message': '라이센스가 취소되었습니다'
            })
        else:
            return jsonify({
                'success': False,
                'error': '라이센스를 찾을 수 없습니다'
            }), 404
    
    elif action == 'suspend':
        # 라이센스 일시 중지
        if license_key in db:
            db[license_key]['status'] = 'suspended'
            db[license_key]['last_updated'] = datetime.now().isoformat()
            save_license_db(db)
            
            return jsonify({
                'success': True,
                'message': '라이센스가 일시 중지되었습니다'
            })
        else:
            return jsonify({
                'success': False,
                'error': '라이센스를 찾을 수 없습니다'
            }), 404
    
    else:
        return jsonify({
            'success': False,
            'error': '알 수 없는 액션입니다 (extend, revoke, suspend 중 하나)'
        }), 400


@app.route('/api/list', methods=['GET'])
def list_licenses():
    """라이센스 목록 조회 (관리자용)"""
    password = request.args.get('password', '')
    if password != ADMIN_PASSWORD:
        return jsonify({
            'success': False,
            'error': '인증 실패'
        }), 401
    
    db = load_license_db()
    return jsonify({
        'success': True,
        'licenses': db
    })


if __name__ == '__main__':
    print("라이센스 서버 시작...")
    print("API 엔드포인트:")
    print("  GET  /api/check?license_key=xxx - 라이센스 확인")
    print("  POST /api/update - 라이센스 업데이트 (관리자용)")
    print("  GET  /api/list?password=xxx - 라이센스 목록 (관리자용)")
    print("\n주의: 실제 배포 시 HTTPS와 적절한 보안 설정을 추가하세요!")
    app.run(host='0.0.0.0', port=5000, debug=True)

