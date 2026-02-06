# 로그 최적화 가이드

## 목표
수백 파일 업로드 시 GUI 렉 방지 - 로그 라인 수를 대폭 감소시켜 성능 향상

## 중요 포인트 로그만 허용 (3+1종류)

### 1. 업로드 시작
```python
logger.info("[EVT] [%s] 업로드 시작: %s", site_key, file_or_group_name)
```

### 2. 제출 완료
```python
logger.info("[EVT] [%s] 제출 완료: %s", site_key, file_or_group_name)
```

### 3. 최종 실패
```python
logger.error("[EVT] [%s] 업로드 실패: %s - %s", site_key, file_or_group_name, error_reason)
```

### 4. 성공 완료 (선택)
```python
logger.info("[EVT] [%s] 업로드 완료: %s", site_key, file_or_group_name)
```

## 금지 사항

### ❌ 제거해야 할 로그들
- 이미지 매칭 점수/좌표 (`confidence=0.85`, `x=100, y=200`)
- 재시도 횟수 (`재시도 1/3`, `시도 중...`)
- 대기/탐색 상태 (`대기 중...`, `찾는 중...`, `처리 중...`)
- HTML/스크린샷 저장 (`HTML 저장됨`, `스크린샷 저장: xxx.png`)
- 디버그 덤프 (`페이지 소스:`, `요소 정보:`)
- 중간 단계 성공 (`✅ 제목 입력 완료`, `✅ 카테고리 선택 완료`)
- 폴링/루프 내부 (`alert 확인 중`, `popup 감지 시도`)

### ✅ 예외: 다음은 logger.debug()로 변경
```python
# Before
logger.info("이미지 매칭 시도 중...")
logger.warning("재시도 1/3")

# After  
if logger.isEnabledFor(logging.DEBUG):
    logger.debug("이미지 매칭 시도 중...")
logger.debug("재시도 %d/%d", retry, max_retries)
```

## 로그 작성 규칙

### 1. Lazy formatting (필수)
```python
# ❌ Bad - f-string은 항상 평가됨
logger.info(f"업로드 완료: {file_name}")
logger.debug(f"재시도: {retry}/{max_retries}")

# ✅ Good - 로그 레벨이 활성화되어 있을 때만 평가
logger.info("[EVT] 업로드 완료: %s", file_name)
logger.debug("재시도: %d/%d", retry, max_retries)
```

### 2. 비싼 연산은 가드
```python
# ❌ Bad - 항상 계산됨
logger.debug(f"상태: {expensive_calculation()}")

# ✅ Good - DEBUG 모드일 때만 계산
if logger.isEnabledFor(logging.DEBUG):
    result = expensive_calculation()
    logger.debug("상태: %s", result)
```

### 3. 반복문 내부 로그 제거
```python
# ❌ Bad
for i in range(100):
    logger.info(f"처리 중 {i+1}/100")  # 100개 로그!
    
# ✅ Good
logger.info("[EVT] 처리 시작: 100개 파일")
for i in range(100):
    # 로그 없음
    pass
logger.info("[EVT] 처리 완료: 100개 파일")
```

## GUI 필터링

### upload_test_tab.py에 로그 필터 추가
```python
class EventLogFilter(logging.Filter):
    """중요 이벤트 로그만 GUI에 표시"""
    def filter(self, record):
        # [EVT] 접두어가 있는 로그만 통과
        return '[EVT]' in record.getMessage()

# GUI 로그 핸들러에 필터 적용
gui_handler = ... # 기존 핸들러
gui_handler.addFilter(EventLogFilter())
```

## 적용 대상 파일

### 필수 적용
- `app/tabs/upload_test_tab.py` (GUI 필터 + 로그 정리)
- `app/uploader/base_uploader.py` (베이스 클래스)
- `app/uploader/*_uploader.py` (모든 업로더)
  - me2disk_uploader.py
  - filecast_uploader.py
  - bigfile_uploader.py
  - filecity_uploader.py

### 체크리스트

#### upload_test_tab.py
- [ ] GUI 로그 필터 추가 (EventLogFilter)
- [ ] self.step.emit()을 [EVT] 포함 메시지로만 제한
- [ ] 반복문 내부 emit 제거
- [ ] f-string → lazy formatting

#### *_uploader.py
- [ ] 업로드 시작: `logger.info("[EVT] [%s] 업로드 시작: %s")`
- [ ] 제출 완료: `logger.info("[EVT] [%s] 제출 완료: %s")`
- [ ] 최종 실패: `logger.error("[EVT] [%s] 업로드 실패: %s - %s")`
- [ ] 중간 단계 로그 → logger.debug() 또는 제거
- [ ] 이미지 매칭 로그 제거
- [ ] 재시도 루프 로그 → logger.debug()
- [ ] f-string → lazy formatting

## 예시: Before & After

### Before (나쁜 예)
```python
logger.info("=" * 60)
logger.info("파일 업로드 시작")
logger.info(f"파일명: {filename}")
logger.info(f"크기: {filesize}")
logger.info("=" * 60)

for retry in range(3):
    logger.info(f"이미지 매칭 시도 {retry + 1}/3")
    result = match_image(confidence=0.85)
    if result:
        logger.info(f"✅ 매칭 성공: x={result.x}, y={result.y}, confidence={result.confidence}")
        break
    logger.warning(f"⚠️ 매칭 실패, 재시도...")
    
logger.info("✅ 제목 입력 완료")
logger.info("✅ 카테고리 선택 완료")
logger.info("✅ 파일 첨부 완료")
logger.info("✅ 제출 버튼 클릭")
logger.info("업로드 완료!")
```

### After (좋은 예)
```python
logger.info("[EVT] [미투디스크] 업로드 시작: %s", filename)

# 이미지 매칭은 로그 없이 진행 (또는 debug)
for retry in range(3):
    if logger.isEnabledFor(logging.DEBUG):
        logger.debug("이미지 매칭 시도 %d/3", retry + 1)
    result = match_image(confidence=0.85)
    if result:
        break

# 중간 단계는 로그 제거

logger.info("[EVT] [미투디스크] 제출 완료: %s", filename)
logger.info("[EVT] [미투디스크] 업로드 완료: %s", filename)
```

## 성능 향상 효과

### Before
- 파일 1개당 로그 20~50줄
- 100개 파일: 2,000~5,000줄 로그
- GUI 렉 발생, 메모리 증가

### After  
- 파일 1개당 로그 2~4줄 (시작, 제출, 완료, 실패 중 하나)
- 100개 파일: 200~400줄 로그
- GUI 부드럽게 동작, 메모리 절약
