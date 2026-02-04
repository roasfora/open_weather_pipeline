from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from time import sleep

# Very short demo: open Google and search
QUERY = "noticias sobre chuva lisboa"


def accept_consent_if_present(driver):
    """Try clicking common consent/cookie buttons if present."""
    xpaths = [
        "//button[contains(., 'I agree') or contains(., 'Agree') or contains(., 'Accept')]",
        "//button[contains(., 'Aceitar') or contains(., 'Concordo') or contains(., 'Aceitar tudo')]",
        "//button[contains(., 'Accept all') or contains(., 'Aceitar tudo')]",
        "//button[contains(., 'Consent') or contains(., 'Cookies')]",
    ]

    for xp in xpaths:
        try:
            els = driver.find_elements(By.XPATH, xp)
            for el in els:
                if el.is_displayed() and el.is_enabled():
                    try:
                        el.click()
                        return True
                    except Exception:
                        continue
        except Exception:
            continue
    return False


def main():

    options = Options()
    # Uncomment the next line to run headless (no browser window)
    # options.add_argument("--headless=new")

    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)
    try:
        driver.get("https://www.google.com")
        sleep(1)  # small pause so the page loads visibly for students

        # try to accept cookie/consent dialog if present (helps with 'element not interactable')
        try:
            accepted = accept_consent_if_present(driver)
            if accepted:
                print("⚠️ Consent dialog accepted")
        except Exception:
            pass

        # wait until the search box is clickable (handles overlays/cookie dialogs)
        from selenium.webdriver.support.ui import WebDriverWait
        from selenium.webdriver.support import expected_conditions as EC

        wait = WebDriverWait(driver, 10)
        try:
            search = wait.until(EC.element_to_be_clickable((By.NAME, "q")))

            # Pause to give the teacher/students time to solve a CAPTCHA if it appears
            print("If a CAPTCHA appears in the browser window, please solve it now.")
            input("After solving the CAPTCHA (or if none appeared), press Enter to continue...")

            search.click()
            search.send_keys(QUERY + Keys.RETURN)
        except Exception:
            # fallback: set value via JS and submit (works when input is hidden by overlay)
            driver.execute_script("document.getElementsByName('q')[0].value = arguments[0];", QUERY)
            driver.find_element(By.NAME, "q").send_keys(Keys.RETURN)

        sleep(1)  # wait for results
        results = driver.find_elements(By.CSS_SELECTOR, "div#search h3")

        print("Top results:")
        for i, el in enumerate(results[:3], start=1):
            print(f"{i}. {el.text}")
    finally:
        driver.quit()


if __name__ == "__main__":
    main()
