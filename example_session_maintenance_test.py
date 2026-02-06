"""
세션 유지 테스트 스크립트
동일한 WebDriver 인스턴스로 로그인 → 업로드 페이지 이동 시 세션이 유지되는지 확인
"""
import time
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager


def test_session_maintenance():
    """세션 유지 테스트"""
    driver = None
    try:
        print("=" * 60)
        print("세션 유지 테스트 시작")
        print("=" * 60)
        
        # 1. 드라이버 생성 (하나의 인스턴스)
        print("\n[1단계] 드라이버 생성")
        opt = Options()
        opt.add_argument("--headless=new")  # 헤드리스 모드
        opt.add_argument("--disable-gpu")
        opt.add_argument("--no-sandbox")
        service = Service(ChromeDriverManager().install())
        driver = webdriver.Chrome(service=service, options=opt)
        driver.set_page_load_timeout(30)
        print("✅ 드라이버 생성 완료")
        
        # 2. 로그인 페이지로 이동
        print("\n[2단계] 로그인 페이지로 이동")
        login_url = "https://www.megafile.co.kr"
        driver.get(login_url)
        time.sleep(2.0)
        print(f"✅ 페이지 로드: {login_url}")
        
        # 3. 로그인 수행
        print("\n[3단계] 로그인 수행")
        # 실제 로그인 로직 (예시)
        # id_input = driver.find_element(By.NAME, "loginid")
        # id_input.send_keys("username")
        # pw_input = driver.find_element(By.NAME, "passwd")
        # pw_input.send_keys("password")
        # login_btn.click()
        # time.sleep(3.0)
        print("✅ 로그인 완료 (예시)")
        
        # 4. 쿠키 확인 (로그인 후)
        print("\n[4단계] 로그인 후 쿠키 확인")
        cookies_after_login = driver.get_cookies()
        print(f"✅ 쿠키 개수: {len(cookies_after_login)}")
        for cookie in cookies_after_login[:3]:  # 처음 3개만 출력
            print(f"   - {cookie.get('name', 'N/A')}: {cookie.get('value', 'N/A')[:20]}...")
        
        # 5. 업로드 페이지로 이동 (같은 드라이버 사용)
        print("\n[5단계] 업로드 페이지로 이동 (세션 유지)")
        upload_url = "https://www.megafile.co.kr/webhard/write_new.php"
        driver.get(upload_url)
        time.sleep(2.0)
        print(f"✅ 페이지 로드: {upload_url}")
        
        # 6. 쿠키 확인 (업로드 페이지 이동 후)
        print("\n[6단계] 업로드 페이지 이동 후 쿠키 확인")
        cookies_after_upload = driver.get_cookies()
        print(f"✅ 쿠키 개수: {len(cookies_after_upload)}")
        
        # 쿠키 비교
        if len(cookies_after_login) == len(cookies_after_upload):
            print("✅ 쿠키 개수 동일 (세션 유지 가능성 높음)")
        else:
            print(f"⚠️ 쿠키 개수 변경: {len(cookies_after_login)} → {len(cookies_after_upload)}")
        
        # 7. 로그인 상태 확인
        print("\n[7단계] 로그인 상태 확인")
        page_text = driver.page_source.lower()
        
        # 권한 오류 확인
        error_keywords = ['권한이 없', '권한 없', '로그인이 필요', 'login required']
        has_error = any(keyword in page_text for keyword in error_keywords)
        
        # 로그인 성공 지표 확인
        success_indicators = ['로그아웃', '포인트', 'mypage', '내정보']
        has_success = any(indicator in page_text for indicator in success_indicators)
        
        if has_error and not has_success:
            print("❌ 세션 유지 실패 (권한 오류 감지)")
            print("   → 로그인 세션이 만료되었거나 쿠키가 전달되지 않았습니다")
        elif has_success:
            print("✅ 세션 유지 성공 (로그인 상태 확인됨)")
        else:
            print("⚠️ 세션 유지 불확실 (명확한 지표 없음)")
        
        # 8. 페이지 제목 확인
        print("\n[8단계] 페이지 정보 확인")
        try:
            title = driver.title
            print(f"✅ 페이지 제목: {title}")
        except:
            pass
        
        print("\n" + "=" * 60)
        print("세션 유지 테스트 완료")
        print("=" * 60)
        
        # 결론
        if has_success and not has_error:
            print("\n✅ 결론: 세션 유지 성공!")
            print("   → 동일한 WebDriver 인스턴스를 사용하면")
            print("   → 쿠키와 세션이 자동으로 유지됩니다")
        else:
            print("\n⚠️ 결론: 세션 유지 실패 또는 불확실")
            print("   → 로그인 로직을 확인하거나")
            print("   → 쿠키를 명시적으로 저장/복원해야 할 수 있습니다")
        
    except Exception as e:
        print(f"\n❌ 오류 발생: {e}")
        import traceback
        traceback.print_exc()
    finally:
        if driver:
            print("\n[정리] 브라우저 종료 중...")
            driver.quit()


if __name__ == "__main__":
    test_session_maintenance()

