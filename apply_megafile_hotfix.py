import re, sys, pathlib

TARGET = pathlib.Path("uploader/adapters/megafile_selenium.py")

def main():
    if not TARGET.exists():
        print(f"[X] 파일을 찾을 수 없습니다: {TARGET}")
        sys.exit(1)

    src = TARGET.read_text(encoding="utf-8", errors="ignore")
    original = "webdriver.Chrome(ChromeDriverManager().install(), options=opts)"
    fixed = "webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=opts)"

    # 1) import 보강
    if "from selenium.webdriver.chrome.service import Service" not in src:
        # selenium import 바로 뒤에 끼워넣기
        src = re.sub(
            r"(from\s+selenium\s+import\s+webdriver\s*\n)",
            r"\\1from selenium.webdriver.chrome.service import Service\n",
            src,
            count=1
        )

    # 2) 생성자 수정
    if original in src and fixed not in src:
        src = src.replace(original, fixed)
        TARGET.write_text(src, encoding="utf-8")
        print("[OK] megafile_selenium.py 패치 완료")
    elif fixed in src:
        print("[OK] 이미 패치된 상태입니다 (변경 없음)")
    else:
        print("[!] 예상 패턴을 찾지 못했습니다. 파일을 열어 직접 확인해주세요.")
        sys.exit(2)

if __name__ == "__main__":
    main()