import re

# bigfile_uploader.py와 filecity_uploader.py의 logger.info를 logger.debug로 일괄 변환
# 단, [EVT]가 포함된 것은 제외

files = [
    r'c:\webhard-uploader-v3\app\uploader\bigfile_uploader.py',
    r'c:\webhard-uploader-v3\app\uploader\filecity_uploader.py'
]

for filepath in files:
    print(f"\nProcessing: {filepath}")
    
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    original_content = content
    
    # logger.info를 logger.debug로 변경 (단, [EVT]가 포함된 라인은 제외)
    lines = content.split('\n')
    new_lines = []
    
    for line in lines:
        # [EVT]가 포함되어 있으면 그대로 유지
        if '[EVT]' in line and 'logger.info' in line:
            new_lines.append(line)
        # logger.info를 logger.debug로 변경
        elif 'logger.info(' in line:
            new_lines.append(line.replace('logger.info(', 'logger.debug('))
        else:
            new_lines.append(line)
    
    content = '\n'.join(new_lines)
    
    # f-string을 lazy formatting으로 변경
    # logger.debug(f"...{var}...") -> logger.debug("...%s...", var)
    
    # 간단한 패턴만 처리 (복잡한 것은 수동으로)
    # 패턴 1: logger.debug(f"text {var}")
    def convert_fstring(match):
        func = match.group(1)  # logger.debug
        msg = match.group(2)   # f"..."
        
        # f-string이 아니면 그대로 반환
        if not msg.startswith('f"') and not msg.startswith("f'"):
            return match.group(0)
        
        # 간단한 변환만 시도
        # {variable} -> %s로 변경하고 변수 추출
        original_msg = msg[2:-1]  # f"..." -> ...
        
        # 중괄호 패턴 찾기
        variables = re.findall(r'\{([^}]+)\}', original_msg)
        
        if not variables:
            # 변수가 없으면 f-string 제거만
            return f'{func}("{original_msg}")'
        
        # 간단한 변환: {var} -> %s
        new_msg = original_msg
        for var in variables:
            # 복잡한 표현식은 건너뛰기
            if ':' in var or '.' in var or '[' in var or '(' in var:
                return match.group(0)
            new_msg = new_msg.replace(f'{{{var}}}', '%s', 1)
        
        # 변수 리스트 생성
        var_list = ', '.join(variables)
        
        return f'{func}("{new_msg}", {var_list})'
    
    # logger.debug(f"...") 패턴 찾아서 변환
    content = re.sub(
        r'(logger\.(?:debug|warning|error))\(f"([^"]+)"\)',
        convert_fstring,
        content
    )
    
    # 작은따옴표 버전
    content = re.sub(
        r"(logger\.(?:debug|warning|error))\(f'([^']+)'\)",
        convert_fstring,
        content
    )
    
    # 변경사항 저장
    if content != original_content:
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        print("OK: Converted")
    else:
        print("WARN: No changes")

print("\n\nAll files processed!")
