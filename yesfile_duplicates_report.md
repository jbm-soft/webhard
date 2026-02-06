# 예스파일 파일첨부 중복 로직 분석 보고서

## 발견된 중복 로직

### 1. yesfile_image_uploader.py의 main() 함수 내 action=="file" 처리
- **파일**: `yesfile_image_uploader.py`
- **라인**: 413 ~ 461
- **설명**: action=="file"일 때 파일 선택창을 찾는 로직입니다. handle_file_dialog_simple() 함수 내부에서도 동일한 작업을 수행하므로 중복될 수 있습니다.
- **사용처**: 관리자 권한 스크립트에서 action="file"로 호출될 때 사용됩니다.
- **삭제 가능**: 예
- **삭제 이유**: handle_file_dialog_simple() 함수가 이미 파일 선택창을 찾고 처리하므로, main()에서 별도로 찾을 필요가 없을 수 있습니다.

**코드 미리보기**:
```python
if action == "file":
    # 파일 첨부: 열기 창이 뜨면 경로 입력 및 Enter
    if file_path:
        # 파일 선택창 찾기 (최대 10초 대기)
        file_dialog_hwnd = None
        for attempt in range(50):  # 10초 대기 (0.2초 * 50)
            def find_dialog(hwnd, _):
                if win32gui.IsWindowVisible(hwnd):
                    class_name = win32gui.GetClassName(hwnd)
                    title = win32gui.GetWindowText(hwnd)
                    if class_name == "#32770" and ("열기" in title or "Open" in title):
                        nonlocal file_dialog_hwnd
                        file_dialog_hwnd = hwnd
                        return False
                return True
            win32gui.EnumWindows(find_dialog, None)
            if file_dialog_hwnd:
                # 파일 선택창을 찾았으면 즉시 포커스 설정
                try:
                    win32gui.SetForegroundWindow(file_dialog_hwnd)
                    win32gui.ShowWindow(file_dialog_hwnd, 5)  # SW_SHOW
                    win32gui.BringWindowToTop(file_dialog_hwnd)
                    time.sleep(0.3)
                except:
                    pass
                break
            time.sleep(0.2)
        
        if file_dialog_hwnd:
            # 파일 선택창이 완전히 뜰 때까지 대기 (포커스 유지)
            for retry in range(10):
                try:
                    # 포커스 재확인 및 강제 설정
                    current_fg = win32gui.GetForegroundWindow()
                    if current_fg != file_dialog_hwnd:
                        win32gui.SetForegroundWindow(file_dialog_hwnd)
                        win32gui.ShowWindow(file_dialog_hwnd, 5)
                        win32gui.BringWindowToTop(file_dialog_hwnd)
                        time.sleep(0.2)
                    else:
                        break
                except:
                    pass
                time.sleep(0.1)
            
            # 1초 대기 후 경로 입력 및 Enter (포커스 안정화)
            time.sleep(1.0)
            handle_file_dialog_simple(file_path)
    return
```

---

### 2. handle_file_dialog_simple() 함수 내부의 파일 선택창 찾기
- **파일**: `yesfile_image_uploader.py`
- **라인**: 298 ~ 316
- **설명**: handle_file_dialog_simple() 함수 내부에서 파일 선택창을 찾는 로직입니다.
- **사용처**: 파일 선택창에 경로를 입력하기 전에 창을 찾는 데 사용됩니다.
- **삭제 가능**: 아니오
- **이유**: 이 함수의 핵심 기능이므로 삭제하면 안 됩니다. 다만 main()의 action=="file" 부분과 중복될 수 있습니다.

**코드 미리보기**:
```python
# 파일 선택창 찾기 (간단하게)
file_dialog_hwnd = None
for attempt in range(10):  # 최대 2초 대기
    def find_dialog(hwnd, _):
        if win32gui.IsWindowVisible(hwnd):
            class_name = win32gui.GetClassName(hwnd)
            title = win32gui.GetWindowText(hwnd)
            if class_name == "#32770" and ("열기" in title or "Open" in title):
                nonlocal file_dialog_hwnd
                file_dialog_hwnd = hwnd
                return False
        return True
    win32gui.EnumWindows(find_dialog, None)
    if file_dialog_hwnd:
        logging.info(f"[파일 선택창 찾음] 핸들: {file_dialog_hwnd}")
        break
    time.sleep(0.2)

if not file_dialog_hwnd:
    logging.error("[파일 선택창 찾기 실패]")
    return False
```

---

### 3. upload_test_tab.py의 _yesfile_upload_editor_image() 메서드 내 파일 선택창 처리
- **파일**: `app/tabs/upload_test_tab.py`
- **라인**: 9567 ~ 9835
- **설명**: _yesfile_upload_editor_image() 메서드 내부에서 파일 선택창을 찾고 처리하는 로직입니다. pywinauto와 win32gui를 모두 사용합니다.
- **사용처**: 예스파일 이미지 업로드 시 파일 선택창을 처리하는 데 사용됩니다.
- **삭제 가능**: 예
- **삭제 이유**: yesfile_image_uploader.py의 handle_file_dialog_simple()과 유사한 기능을 수행하므로 중복될 수 있습니다.

**코드 미리보기**:
```python
# YES_06: 파일 선택창 감지
# 3. 파일 선택 창 처리: "열기" 대화상자
screenshot_paths_before_file = debug_logger.save_screenshot("YES_06", "before_file_dialog", driver=driver, window=image_window)
try:
    # 활성 창 정보 수집
    active_window_info = {}
    try:
        import win32gui
        hwnd = win32gui.GetForegroundWindow()
        active_window_info = {
            "title": win32gui.GetWindowText(hwnd),
            "class": win32gui.GetClassName(hwnd),
            "rect": win32gui.GetWindowRect(hwnd)
        }
    except:
        pass
    
    self.step.emit("[예스파일] 🔍 파일 선택 창 찾는 중...")
    file_dialog = None
    
    # 방법 1: win32gui로 먼저 찾기 (더 확실함)
    try:
        import win32gui
        import win32con
        
        def find_file_dialog(hwnd, _):
            nonlocal file_dialog
            if win32gui.IsWindowVisible(hwnd):
                class_name = win32gui.GetClassName(hwnd)
                title = win32gui.GetWindowText(hwnd)
                
                # 파일 선택 대화상자 클래스 (#32770) 또는 제목에 "열기", "Open" 포함
                if class_name == "#32770" and ("열기" in title or "Open" in title or "파일 선택" in title or "파일 찾아보기" in title):
                    try:
                        desktop_win32 = Desktop(backend="win32")
                        file_dialog = desktop_win32.window(handle=hwnd)
                        return False  # 찾았으면 중단
                    except:
                        pass
            return True
        
        # 최대 10초 동안 반복 검색
        start_time = time.time()
        while time.time() - start_time < 10:
            win32gui.EnumWindows(find_file_dialog, None)
            if file_dialog:
                break
            time.sleep(0.3)
    except Exception as e:
        self.step.emit(f"[예스파일] ⚠️ win32gui 검색 실패: {e}")
    
    # 방법 2: pywinauto로 찾기 (fallback)
    if not file_dialog:
        try:
            desktop_win32 = Desktop(backend="win32")
            desktop_uia = Desktop(backend="uia")
            
            # 여러 패턴 시도
            patterns = [
                (desktop_win32, ".*열기.*"),
                (desktop_win32, ".*Open.*"),
                (desktop_win32, ".*파일 선택.*"),
                (desktop_win32, ".*파일 찾아보기.*"),
                (desktop_uia, ".*열기.*"),
                (desktop_uia, ".*Open.*"),
            ]
            
            for desktop, pattern in patterns:
                try:
                    dialog = desktop.window(title_re=pattern)
                    if dialog.wait('visible', timeout=2):
                        file_dialog = dialog
                        break
                except:
                    continue
        except Exception as e:
            self.step.emit(f"[예스파일] ⚠️ pywinauto 검색 실패: {e}")
    
    # ... (이후 파일 경로 입력 및 처리 로직)
```

---

## 분석 결과 요약

### 중복 패턴
1. **파일 선택창 찾기 로직**이 3곳에 중복되어 있습니다:
   - `yesfile_image_uploader.py`의 `main()` 함수 (action=="file")
   - `yesfile_image_uploader.py`의 `handle_file_dialog_simple()` 함수
   - `upload_test_tab.py`의 `_yesfile_upload_editor_image()` 메서드

2. **공통 패턴**:
   - 모두 `win32gui.EnumWindows()`를 사용하여 `#32770` 클래스의 창을 찾습니다
   - 모두 "열기" 또는 "Open" 제목을 가진 창을 찾습니다
   - 모두 파일 경로를 입력하는 기능을 수행합니다

### 권장 사항

1. **삭제 가능한 중복**:
   - **항목 1**: `yesfile_image_uploader.py`의 `main()` 함수 내 action=="file" 처리 부분
     - `handle_file_dialog_simple()` 함수가 이미 파일 선택창을 찾고 처리하므로, main()에서 별도로 찾을 필요가 없습니다.
     - 삭제 후 `handle_file_dialog_simple(file_path)`만 호출하도록 수정하면 됩니다.

   - **항목 3**: `upload_test_tab.py`의 파일 선택창 처리 부분
     - `yesfile_image_uploader.py`의 `handle_file_dialog_simple()` 함수를 재사용하거나, 관리자 권한 스크립트를 통해 처리하도록 통합할 수 있습니다.

2. **유지해야 할 로직**:
   - **항목 2**: `handle_file_dialog_simple()` 함수는 핵심 기능이므로 유지해야 합니다.

---

## 삭제 방법

1. `analyze_yesfile_duplicates.py` 스크립트를 실행하여 중복 로직을 확인합니다.
2. 삭제할 항목을 선택합니다 (예: 1, 3 또는 'all').
3. 생성된 `delete_yesfile_duplicates.py` 스크립트를 실행하여 선택한 중복 로직을 삭제합니다.
4. 삭제 후 코드가 정상 작동하는지 테스트합니다.

**주의**: 삭제 전에 반드시 백업을 생성하거나 Git 커밋을 만들어 두세요!


