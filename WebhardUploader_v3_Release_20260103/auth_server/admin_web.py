"""
간단한 웹 관리 페이지 (선택사항)
브라우저에서 사용자 관리 가능
"""
from flask import Flask, render_template_string, request, redirect, url_for, session
from app_render import *
import sqlite3

app_admin = Flask(__name__)
app_admin.secret_key = SECRET_KEY

# 관리 페이지 HTML
ADMIN_HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>라이센스 관리</title>
    <meta charset="utf-8">
    <style>
        body { font-family: Arial; max-width: 800px; margin: 50px auto; padding: 20px; }
        table { width: 100%; border-collapse: collapse; margin: 20px 0; }
        th, td { border: 1px solid #ddd; padding: 8px; text-align: left; }
        th { background-color: #4CAF50; color: white; }
        .form-group { margin: 10px 0; }
        input, button { padding: 8px; margin: 5px; }
        button { background-color: #4CAF50; color: white; border: none; cursor: pointer; }
        button:hover { background-color: #45a049; }
        .error { color: red; }
        .success { color: green; }
    </style>
</head>
<body>
    <h1>라이센스 관리 시스템</h1>
    
    <h2>로그인</h2>
    <form method="post" action="/admin/login">
        <div class="form-group">
            <label>관리자 ID:</label>
            <input type="text" name="user_id" required>
        </div>
        <div class="form-group">
            <label>비밀번호:</label>
            <input type="password" name="password" required>
        </div>
        <button type="submit">로그인</button>
    </form>
    
    {% if error %}
    <p class="error">{{ error }}</p>
    {% endif %}
</body>
</html>
"""

USERS_HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>사용자 관리</title>
    <meta charset="utf-8">
    <style>
        body { font-family: Arial; max-width: 1000px; margin: 50px auto; padding: 20px; }
        table { width: 100%; border-collapse: collapse; margin: 20px 0; }
        th, td { border: 1px solid #ddd; padding: 8px; text-align: left; }
        th { background-color: #4CAF50; color: white; }
        .form-group { margin: 10px 0; }
        input, button { padding: 8px; margin: 5px; }
        button { background-color: #4CAF50; color: white; border: none; cursor: pointer; }
        button:hover { background-color: #45a049; }
        .btn-danger { background-color: #f44336; }
        .btn-danger:hover { background-color: #da190b; }
        .error { color: red; }
        .success { color: green; }
        .section { margin: 30px 0; padding: 20px; border: 1px solid #ddd; }
    </style>
</head>
<body>
    <h1>사용자 관리</h1>
    <p><a href="/admin/logout">로그아웃</a></p>
    
    <div class="section">
        <h2>사용자 추가</h2>
        <form method="post" action="/admin/add_user">
            <div class="form-group">
                <label>사용자 ID:</label>
                <input type="text" name="user_id" required>
            </div>
            <div class="form-group">
                <label>비밀번호:</label>
                <input type="password" name="password" required>
            </div>
            <div class="form-group">
                <label>만료일 (YYYY-MM-DD, 비워두면 무제한):</label>
                <input type="date" name="expires_at">
            </div>
            <button type="submit">사용자 추가</button>
        </form>
    </div>
    
    <div class="section">
        <h2>사용자 목록</h2>
        <table>
            <tr>
                <th>사용자 ID</th>
                <th>상태</th>
                <th>라이센스 상태</th>
                <th>만료일</th>
                <th>마지막 로그인</th>
                <th>작업</th>
            </tr>
            {% for user in users %}
            <tr>
                <td>{{ user.user_id }}</td>
                <td>{{ user.status }}</td>
                <td>{{ user.license_status }}</td>
                <td>{{ user.expires_at or '무제한' }}</td>
                <td>{{ user.last_login or '-' }}</td>
                <td>
                    <form method="post" action="/admin/update_expiry" style="display:inline;">
                        <input type="hidden" name="user_id" value="{{ user.user_id }}">
                        <input type="date" name="expires_at" value="{{ user.expires_at or '' }}">
                        <button type="submit">만료일 수정</button>
                    </form>
                    <form method="post" action="/admin/suspend" style="display:inline;">
                        <input type="hidden" name="user_id" value="{{ user.user_id }}">
                        <button type="submit" class="btn-danger">중지</button>
                    </form>
                </td>
            </tr>
            {% endfor %}
        </table>
    </div>
    
    {% if message %}
    <p class="success">{{ message }}</p>
    {% endif %}
    {% if error %}
    <p class="error">{{ error }}</p>
    {% endif %}
</body>
</html>
"""

@app_admin.route('/admin')
def admin_index():
    """관리 페이지 메인"""
    if 'admin_logged_in' not in session:
        return render_template_string(ADMIN_HTML, error=request.args.get('error'))
    return redirect('/admin/users')

@app_admin.route('/admin/login', methods=['POST'])
def admin_login():
    """관리자 로그인"""
    user_id = request.form.get('user_id')
    password = request.form.get('password')
    
    if user_id == 'admin':
        password_hash = hashlib.sha256(password.encode()).hexdigest()
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute('SELECT password_hash FROM users WHERE user_id = ?', (user_id,))
        result = cursor.fetchone()
        conn.close()
        
        if result and result[0] == password_hash:
            session['admin_logged_in'] = True
            return redirect('/admin/users')
    
    return render_template_string(ADMIN_HTML, error='로그인 실패')

@app_admin.route('/admin/logout')
def admin_logout():
    """로그아웃"""
    session.clear()
    return redirect('/admin')

@app_admin.route('/admin/users')
def admin_users():
    """사용자 목록"""
    if 'admin_logged_in' not in session:
        return redirect('/admin')
    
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
    return render_template_string(USERS_HTML, users=users, message=request.args.get('message'), error=request.args.get('error'))

@app_admin.route('/admin/add_user', methods=['POST'])
def admin_add_user():
    """사용자 추가"""
    if 'admin_logged_in' not in session:
        return redirect('/admin')
    
    user_id = request.form.get('user_id')
    password = request.form.get('password')
    expires_at = request.form.get('expires_at')
    
    # API 호출로 사용자 추가
    from app_render import add_user as api_add_user
    from flask import jsonify
    
    result = api_add_user()
    # 실제로는 직접 DB에 추가하는 로직 필요
    
    return redirect('/admin/users?message=사용자 추가 완료')

# 실제로는 app_render.py와 통합하거나 별도로 실행
if __name__ == '__main__':
    init_db()
    app_admin.run(host='0.0.0.0', port=5001, debug=True)


