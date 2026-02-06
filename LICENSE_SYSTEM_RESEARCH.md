# 일반적인 월 구독 라이센스 시스템 분석

## 🔍 일반적인 라이센스 체크 방식

### 1. 시작 시 인증 (Startup Authentication)
```
프로그램 시작 → 서버에 인증 요청 → 토큰 발급 → 프로그램 실행
```
- **장점**: 즉시 차단 가능
- **단점**: 오프라인 사용 불가

### 2. 주기적 Heartbeat (Periodic Check)
```
30초~5분마다 서버에 상태 전송 → 서버 응답 확인
```
- **응답 종류**:
  - `active`: 정상 사용 가능
  - `suspended`: 사용 중지 (프로그램 종료)
  - `expired`: 라이센스 만료 (프로그램 종료)
- **장점**: 실시간 제어 가능
- **단점**: 인터넷 필수

### 3. 오프라인 허용 기간 (Offline Grace Period)
```
마지막 인증 시간 기록 → 오프라인 시 X일 동안 사용 가능
```
- **일반적 기간**: 7일~30일
- **장점**: 인터넷 없어도 일정 기간 사용 가능
- **단점**: 오프라인 기간 연장 시 차단 필요

### 4. 라이센스 파일 검증 (License File)
```
암호화된 라이센스 파일 → 만료일/사용자 정보 포함 → 주기적 검증
```
- **장점**: 오프라인 사용 가능
- **단점**: 파일 조작 위험

## 📊 실제 사용 사례

### Adobe Creative Cloud
- 시작 시 인증
- 30일마다 온라인 검증
- 오프라인 허용: 7일

### Microsoft Office 365
- 시작 시 인증
- 주기적 Heartbeat (약 1시간)
- 오프라인 허용: 30일

### JetBrains IDE
- 시작 시 인증
- 7일마다 온라인 검증
- 오프라인 허용: 3일

### 일반적인 SaaS 서비스
- 시작 시 인증
- 5분~1시간마다 Heartbeat
- 오프라인 허용: 없음 또는 매우 짧음

## 🎯 권장 구현 방식

### 하이브리드 방식 (추천)
```
1. 시작 시 인증 (필수)
2. 주기적 Heartbeat (30초~5분)
3. 오프라인 허용 기간 (7일)
4. 만료일 체크 (로컬)
```

### 구현 예시
```python
class LicenseManager:
    def __init__(self):
        self.last_check = None
        self.offline_grace_days = 7
        self.heartbeat_interval = 30  # 초
        
    def check_license(self):
        # 1. 인터넷 연결 확인
        if self.is_online():
            # 온라인: 서버에 인증
            return self.check_online()
        else:
            # 오프라인: 마지막 인증 시간 확인
            return self.check_offline_grace()
    
    def check_online(self):
        # 서버에 상태 확인
        response = self.api.check_status()
        if response['status'] == 'suspended':
            return False  # 프로그램 종료
        self.last_check = datetime.now()
        return True
    
    def check_offline_grace(self):
        # 마지막 인증 시간 확인
        if self.last_check:
            days_offline = (datetime.now() - self.last_check).days
            if days_offline > self.offline_grace_days:
                return False  # 오프라인 기간 초과
        return True
```

## 🔐 보안 고려사항

### 1. 토큰 관리
- JWT 토큰 사용
- 만료 시간 설정 (예: 24시간)
- 자동 갱신

### 2. 통신 암호화
- HTTPS 필수
- TLS 1.2 이상

### 3. 로컬 저장소 보안
- 토큰 암호화 저장
- 시스템 레지스트리 또는 암호화된 파일

### 4. 우회 방지
- 코드 난독화
- 서버 검증 강화
- 클라이언트 검증 최소화

## 💡 실용적인 구현 제안

### 최소 구현 (빠른 개발)
```
1. 시작 시 인증 (필수)
2. 30초마다 Heartbeat
3. 오프라인 허용: 없음 (인터넷 필수)
```

### 표준 구현 (권장)
```
1. 시작 시 인증 (필수)
2. 5분마다 Heartbeat
3. 오프라인 허용: 7일
4. 만료일 로컬 체크
```

### 고급 구현 (보안 강화)
```
1. 시작 시 인증 (필수)
2. 30초마다 Heartbeat
3. 오프라인 허용: 7일
4. 코드 난독화
5. 서버 로그 수집
```

## 📝 구현 체크리스트

- [ ] 인증 서버 API 설계
- [ ] 로그인 다이얼로그
- [ ] 토큰 발급/관리
- [ ] Heartbeat 시스템
- [ ] 오프라인 허용 기간
- [ ] 원격 중지 기능
- [ ] 로그 수집 (선택)
- [ ] 에러 처리


