#!/usr/bin/env python3
"""
로그 최적화 일괄 적용 스크립트

사용법:
    python apply_log_optimization.py

기능:
    1. f-string 로그를 lazy formatting으로 변환
    2. 중간 단계 info/warning 로그를 debug로 변환
    3. [EVT] 접두어 추가 (시작/제출/완료/실패만)
"""

import re
import os
from pathlib import Path

# 변환 패턴
PATTERNS = [
    # f-string → lazy formatting
    (
        r'logger\.(info|warning|error|debug)\(f"([^"]*)\{([^}]+)\}([^"]*)"\)',
        lambda m: f'logger.{m.group(1)}("{m.group(2)}%s{m.group(4)}", {m.group(3)})'
    ),
    
    # 중간 단계 로그를 debug로 변환
    (
        r'logger\.info\("(✅|⚠️|ℹ️|📝|🔍|⏳)',
        'logger.debug("\\1'
    ),
    
    # 제거 대상 패턴 (주석 처리)
    (
        r'(\s*)logger\.(info|warning)\("(이미지 매칭|재시도|처리 중|대기 중|찾는 중)',
        '\\1# logger.\\2("\\3'  # 주석 처리
    ),
]

def optimize_file(file_path: Path):
    """파일의 로그를 최적화"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        original_content = content
        
        # 패턴 적용
        for pattern, replacement in PATTERNS:
            if callable(replacement):
                content = re.sub(pattern, replacement, content)
            else:
                content = re.sub(pattern, replacement, content)
        
        # 변경사항이 있으면 저장
        if content != original_content:
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
            print(f"✅ 최적화 완료: {file_path}")
            return True
        else:
            print(f"⏭️  변경 없음: {file_path}")
            return False
            
    except Exception as e:
        print(f"❌ 오류: {file_path} - {e}")
        return False

def main():
    """메인 함수"""
    base_dir = Path(__file__).parent
    
    # 대상 파일 목록
    target_files = [
        base_dir / "app" / "uploader" / "base_uploader.py",
        base_dir / "app" / "uploader" / "me2disk_uploader.py",
        base_dir / "app" / "uploader" / "filecast_uploader.py",
        base_dir / "app" / "uploader" / "bigfile_uploader.py",
        base_dir / "app" / "uploader" / "filecity_uploader.py",
        # upload_test_tab.py는 너무 커서 수동 처리 권장
    ]
    
    print("=" * 60)
    print("로그 최적화 시작")
    print("=" * 60)
    
    optimized_count = 0
    for file_path in target_files:
        if file_path.exists():
            if optimize_file(file_path):
                optimized_count += 1
        else:
            print(f"⚠️  파일 없음: {file_path}")
    
    print("=" * 60)
    print(f"완료: {optimized_count}/{len(target_files)}개 파일 최적화")
    print("=" * 60)
    print("\n다음 단계:")
    print("1. LOG_OPTIMIZATION_GUIDE.md 참조")
    print("2. upload_test_tab.py 수동 수정 (GUI 필터 추가)")
    print("3. [EVT] 접두어 수동 추가 (시작/제출/완료/실패)")

if __name__ == "__main__":
    main()
