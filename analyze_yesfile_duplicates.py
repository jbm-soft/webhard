#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
예스파일 파일첨부 중복 로직 분석 및 삭제 도구

이 스크립트는 예스파일 파일첨부 관련 중복된 로직을 찾아서
사용자가 선택적으로 삭제할 수 있게 해줍니다.
"""

import os
import re
from pathlib import Path
from typing import List, Dict, Tuple

BASE_DIR = Path(__file__).parent

class DuplicateAnalyzer:
    def __init__(self):
        self.duplicates = []
    
    def analyze_yesfile_file_dialog_logic(self):
        """예스파일 파일 선택창 처리 로직 중복 분석"""
        
        # 1. yesfile_image_uploader.py의 main 함수 내부 (action=="file" 부분)
        yesfile_uploader = BASE_DIR / "yesfile_image_uploader.py"
        if yesfile_uploader.exists():
            content = yesfile_uploader.read_text(encoding='utf-8')
            lines = content.split('\n')
            
            # action=="file" 부분 찾기 (413-461줄)
            in_file_action = False
            file_action_start = None
            file_action_end = None
            indent_level = None
            
            for i, line in enumerate(lines, 1):
                if 'if action == "file":' in line:
                    in_file_action = True
                    file_action_start = i
                    # 들여쓰기 레벨 확인
                    indent_level = len(line) - len(line.lstrip())
                elif in_file_action:
                    # 같은 들여쓰기 레벨의 다른 if/elif/else 문을 만나면 종료
                    if line.strip() and not line.startswith('#'):
                        current_indent = len(line) - len(line.lstrip())
                        if current_indent <= indent_level and (line.strip().startswith('elif') or line.strip().startswith('else:') or (line.strip().startswith('if ') and current_indent == indent_level)):
                            file_action_end = i - 1
                            break
                        # return 문을 만나면 종료
                        if 'return' in line and current_indent <= indent_level + 4:
                            file_action_end = i
                            break
            
            if file_action_start and file_action_end:
                self.duplicates.append({
                    'id': 'duplicate_1',
                    'file': str(yesfile_uploader),
                    'name': 'yesfile_image_uploader.py의 main() 함수 내 action=="file" 처리',
                    'description': 'action=="file"일 때 파일 선택창을 찾는 로직입니다. handle_file_dialog_simple() 함수 내부에서도 동일한 작업을 수행하므로 중복될 수 있습니다.',
                    'start_line': file_action_start,
                    'end_line': file_action_end,
                    'code': '\n'.join(lines[file_action_start-1:file_action_end]),
                    'usage': '관리자 권한 스크립트에서 action="file"로 호출될 때 사용됩니다.',
                    'can_delete': True,
                    'reason': 'handle_file_dialog_simple() 함수가 이미 파일 선택창을 찾고 처리하므로, main()에서 별도로 찾을 필요가 없을 수 있습니다.'
                })
            
            # handle_file_dialog_simple 함수 내부의 파일 선택창 찾기 부분 (298-314줄)
            in_function = False
            func_start = None
            find_dialog_start = None
            find_dialog_end = None
            
            for i, line in enumerate(lines, 1):
                if 'def handle_file_dialog_simple' in line:
                    in_function = True
                    func_start = i
                elif in_function and '파일 선택창 찾기' in line:
                    find_dialog_start = i
                elif find_dialog_start and 'if not file_dialog_hwnd:' in line:
                    find_dialog_end = i
                    break
            
            if find_dialog_start and find_dialog_end:
                self.duplicates.append({
                    'id': 'duplicate_2',
                    'file': str(yesfile_uploader),
                    'name': 'handle_file_dialog_simple() 함수 내부의 파일 선택창 찾기',
                    'description': 'handle_file_dialog_simple() 함수 내부에서 파일 선택창을 찾는 로직입니다.',
                    'start_line': find_dialog_start,
                    'end_line': find_dialog_end,
                    'code': '\n'.join(lines[find_dialog_start-1:find_dialog_end]),
                    'usage': '파일 선택창에 경로를 입력하기 전에 창을 찾는 데 사용됩니다.',
                    'can_delete': False,
                    'reason': '이 함수의 핵심 기능이므로 삭제하면 안 됩니다. 다만 main()의 action=="file" 부분과 중복될 수 있습니다.'
                })
        
        # 2. upload_test_tab.py의 _yesfile_upload_editor_image 메서드 내부
        upload_test_tab = BASE_DIR / "app" / "tabs" / "upload_test_tab.py"
        if upload_test_tab.exists():
            content = upload_test_tab.read_text(encoding='utf-8')
            lines = content.split('\n')
            
            # 파일 선택창 처리 부분 찾기 (9567-9834줄)
            in_method = False
            file_dialog_start = None
            file_dialog_end = None
            
            for i, line in enumerate(lines, 1):
                if '# YES_06: 파일 선택창 감지' in line:
                    file_dialog_start = i
                elif file_dialog_start and i > file_dialog_start + 200 and '# Stop 플래그 체크' in line:
                    file_dialog_end = i - 1
                    break
            
            if file_dialog_start and file_dialog_end:
                self.duplicates.append({
                    'id': 'duplicate_3',
                    'file': str(upload_test_tab),
                    'name': 'upload_test_tab.py의 _yesfile_upload_editor_image() 메서드 내 파일 선택창 처리',
                    'description': '_yesfile_upload_editor_image() 메서드 내부에서 파일 선택창을 찾고 처리하는 로직입니다. pywinauto와 win32gui를 모두 사용합니다.',
                    'start_line': file_dialog_start,
                    'end_line': file_dialog_end,
                    'code': '\n'.join(lines[file_dialog_start-1:min(file_dialog_start+50, file_dialog_end)]),
                    'usage': '예스파일 이미지 업로드 시 파일 선택창을 처리하는 데 사용됩니다.',
                    'can_delete': True,
                    'reason': 'yesfile_image_uploader.py의 handle_file_dialog_simple()과 유사한 기능을 수행하므로 중복될 수 있습니다.'
                })
        
        return self.duplicates
    
    def print_analysis(self):
        """분석 결과 출력"""
        print("=" * 80)
        print("예스파일 파일첨부 중복 로직 분석 결과")
        print("=" * 80)
        print()
        
        for i, dup in enumerate(self.duplicates, 1):
            print(f"\n[{i}] {dup['name']}")
            print(f"파일: {dup['file']}")
            print(f"라인: {dup['start_line']} ~ {dup['end_line']}")
            print(f"\n설명:")
            print(f"  {dup['description']}")
            print(f"\n사용처:")
            print(f"  {dup['usage']}")
            print(f"\n삭제 가능: {'예' if dup['can_delete'] else '아니오'}")
            if dup['can_delete']:
                print(f"\n삭제 이유:")
                print(f"  {dup['reason']}")
            print(f"\n코드 미리보기 (처음 20줄):")
            code_lines = dup['code'].split('\n')[:20]
            for line in code_lines:
                try:
                    print(f"  {line}")
                except UnicodeEncodeError:
                    # 인코딩 오류 시 안전하게 출력
                    safe_line = line.encode('ascii', errors='replace').decode('ascii')
                    print(f"  {safe_line}")
            if len(dup['code'].split('\n')) > 20:
                print(f"  ... (총 {len(dup['code'].split('\n'))}줄)")
            print("-" * 80)
    
    def generate_deletion_script(self, selected_ids: List[str]):
        """선택된 중복 로직을 삭제하는 스크립트 생성"""
        script_lines = [
            "#!/usr/bin/env python",
            "# -*- coding: utf-8 -*-",
            "# 이 스크립트는 선택된 중복 로직을 삭제합니다.",
            "",
            "import sys",
            "from pathlib import Path",
            "",
            "def delete_duplicate(dup_id, file_path, start_line, end_line):",
            "    \"\"\"중복 로직 삭제\"\"\"",
            "    file = Path(file_path)",
            "    if not file.exists():",
            "        print(f'파일을 찾을 수 없습니다: {file_path}')",
            "        return False",
            "    ",
            "    content = file.read_text(encoding='utf-8')",
            "    lines = content.split('\\n')",
            "    ",
            "    # 라인 번호는 1-based이므로 0-based로 변환",
            "    start_idx = start_line - 1",
            "    end_idx = end_line",
            "    ",
            "    if start_idx < 0 or end_idx > len(lines):",
            "        print(f'잘못된 라인 범위: {start_line} ~ {end_line}')",
            "        return False",
            "    ",
            "    # 삭제 전 백업",
            "    backup_file = file.with_suffix(file.suffix + '.backup')",
            "    file.write_text(content, encoding='utf-8')",
            "    backup_file.write_text(content, encoding='utf-8')",
            "    print(f'백업 생성: {backup_file}')",
            "    ",
            "    # 라인 삭제",
            "    new_lines = lines[:start_idx] + lines[end_idx:]",
            "    new_content = '\\n'.join(new_lines)",
            "    ",
            "    file.write_text(new_content, encoding='utf-8')",
            "    print(f'삭제 완료: {file_path} ({start_line} ~ {end_line}줄)')",
            "    return True",
            "",
            "if __name__ == '__main__':",
            "    duplicates_to_delete = ["
        ]
        
        for dup_id in selected_ids:
            dup = next((d for d in self.duplicates if d['id'] == dup_id), None)
            if dup:
                script_lines.append(f"        ('{dup_id}', r'{dup['file']}', {dup['start_line']}, {dup['end_line']}),")
        
        script_lines.extend([
            "    ]",
            "",
            "    for dup_id, file_path, start_line, end_line in duplicates_to_delete:",
            "        print(f'\\n삭제 중: {dup_id}')",
            "        delete_duplicate(dup_id, file_path, start_line, end_line)",
            "",
            "    print('\\n모든 삭제 작업이 완료되었습니다.')",
            "    print('백업 파일은 .backup 확장자로 저장되었습니다.')"
        ])
        
        return '\n'.join(script_lines)


def main():
    analyzer = DuplicateAnalyzer()
    duplicates = analyzer.analyze_yesfile_file_dialog_logic()
    analyzer.print_analysis()
    
    print("\n" + "=" * 80)
    print("삭제 옵션")
    print("=" * 80)
    print("\n다음 중복 로직을 삭제할 수 있습니다:\n")
    
    deletable = [d for d in duplicates if d['can_delete']]
    for i, dup in enumerate(deletable, 1):
        print(f"  [{i}] {dup['name']}")
        print(f"      파일: {dup['file']}")
        print(f"      라인: {dup['start_line']} ~ {dup['end_line']}")
        print(f"      이유: {dup['reason']}")
        print()
    
    if deletable:
        print("\n삭제할 항목의 번호를 입력하세요 (쉼표로 구분, 예: 1,2 또는 'all'): ", end='')
        try:
            user_input = input().strip()
            if user_input.lower() == 'all':
                selected_ids = [d['id'] for d in deletable]
            else:
                indices = [int(x.strip()) for x in user_input.split(',')]
                selected_ids = [deletable[i-1]['id'] for i in indices if 1 <= i <= len(deletable)]
            
            if selected_ids:
                script = analyzer.generate_deletion_script(selected_ids)
                script_file = BASE_DIR / "delete_yesfile_duplicates.py"
                script_file.write_text(script, encoding='utf-8')
                print(f"\n삭제 스크립트가 생성되었습니다: {script_file}")
                print("실행하려면: python delete_yesfile_duplicates.py")
            else:
                print("\n선택된 항목이 없습니다.")
        except (ValueError, IndexError) as e:
            print(f"\n잘못된 입력입니다: {e}")
    else:
        print("\n삭제 가능한 중복 로직이 없습니다.")


if __name__ == '__main__':
    main()

