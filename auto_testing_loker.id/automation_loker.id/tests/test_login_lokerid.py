import time
import pytest
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.edge.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException


@pytest.fixture
def setup():
    service = Service("C:\\Users\\Asus\\Desktop\\automation_loker.id\\drivers\\msedgedriver.exe")
    driver = webdriver.Edge(service=service)
    driver.maximize_window()
    yield driver
    driver.quit()


@pytest.mark.parametrize(
    "email, password, expect_success",
    [
        ("fadhila2903@gmail.com", "Tester404!", True),      
        ("fadhila2903@gmail.com", "wrongpassword", False),  
        ("", "Tester404!", False),                       
        ("fadhila2903@gmail.com", "", False),             
        ("salahformat", "Tester404!", False),             
    ],
)
def test_login_lokerid_param(setup, email, password, expect_success):
    driver = setup
    driver.get("https://www.loker.id")

    wait = WebDriverWait(driver, 20)

    print(f"\n[TEST] Mencoba login dengan: email='{email}' password='{password}'")

    # Klik tombol login
    try:
        login_link = wait.until(
            EC.element_to_be_clickable((By.CSS_SELECTOR, "a[href='/login']"))
        )
        driver.execute_script("arguments[0].click();", login_link)
    except TimeoutException:
        pytest.fail("❌ Tombol 'Registrasi / Masuk' tidak ditemukan atau tidak bisa diklik")

    # Isi form email & password
    try:
        email_input = wait.until(EC.visibility_of_element_located((By.NAME, "email")))
        password_input = wait.until(EC.visibility_of_element_located((By.NAME, "password")))
    except TimeoutException:
        pytest.fail("❌ Form login tidak muncul")

    email_input.clear()
    password_input.clear()
    email_input.send_keys(email)
    password_input.send_keys(password)

    # Klik tombol Login
    try:
        login_button = wait.until(
            EC.element_to_be_clickable((By.XPATH, "//button[@type='submit' or contains(text(),'Login')]"))
        )
        driver.execute_script("arguments[0].click();", login_button)
    except TimeoutException:
        pytest.fail("❌ Tombol Login tidak bisa diklik")

    # Verifikasi hasil login
    success = False
    end = time.time() + 25

    while time.time() < end:
        current_url = driver.current_url.lower()

        # sukses (masuk member/verify-otp)
        if any(x in current_url for x in ["member", "dashboard", "verify-otp"]):
            success = True
            break

        # cek jika pesan error muncul di halaman login
        try:
            error_elems = driver.find_elements(By.XPATH, "//div[contains(@class,'error') or contains(text(),'salah') or contains(text(),'invalid')]")
            if error_elems:
                break
        except Exception:
            pass

        time.sleep(0.5)

    # Evaluasi hasil
    if expect_success:
        if success:
            print("✅ Login valid — berhasil sampai dashboard atau halaman OTP.")
        else:
            driver.save_screenshot("fail_login_expected_success.png")
            pytest.fail("❌ Login valid gagal: tidak sampai halaman OTP/member.")
    else:
        if not success:
            print("⚠️ Login gagal seperti yang diharapkan.")
            # Coba deteksi jenis error (optional)
            try:
                errors = driver.find_elements(By.XPATH, "//*[contains(text(),'salah') or contains(text(),'invalid') or contains(text(),'diperlukan')]")
                if errors:
                    for e in errors:
                        print(f"   ↳ Pesan error: {e.text.strip()}")
            except Exception:
                pass
        else:
            driver.save_screenshot("fail_login_expected_fail.png")
            pytest.fail("❌ Login seharusnya gagal, tapi malah berhasil.")
