
# UPLOADFACTORY — Sunset Patch (전체/사이트 로그인 점검, 즐겨찾기, 설정 A/B 복원)

## 설치
```bash
pip install -r requirements.txt
```

## 실행
```bash
python -m app
```

## 주요 변경
- Sunset 프리미엄 톤 UI 복구
- 로그인 점검 탭: **단일 사이트** / **사이트 전체 점검**, **헤드리스 토글**, **중지** 버튼, 상세 오류 로그
- 카테고리 즐겨찾기 저장/로드 (`sites/favorites.yaml`)
- 사이트별 대분류/소분류 자동 매핑 (`core/categories.py`)
- 설정 A/B 탭 복원
- 한국어 사이트명 및 제공된 계정/URL 반영 (`sites/*.yaml`)

## 참고
- 실제 로그인 성공 판정은 사이트별 셀렉터 보정이 필요합니다: `sites/sites.yaml`의 `selectors`를 보강하세요.
- 팝업/알럿/새창 전환은 기본 처리하고, 실패 사유는 로그에 남깁니다.
