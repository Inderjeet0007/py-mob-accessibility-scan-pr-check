import os
import time
from appium import webdriver
from selenium.webdriver.common.by import By
from selenium.common.exceptions import NoSuchElementException, TimeoutException

# -----------------------------
# Environment variables
# -----------------------------
USERNAME = os.getenv("LT_USERNAME")
ACCESS_KEY = os.getenv("LT_ACCESS_KEY")
BUILD_PREFIX = os.getenv("LT_BUILD_PREFIX")

TEST_NAME = "Sample Test Python"


# -----------------------------
# Desired Capabilities
# -----------------------------
desired_caps = {
	"lt:options": {
		"w3c": True,
		"app": "lt://APP10160212031762415641469255",
        "build": f"{BUILD_PREFIX} - {TEST_NAME}",
        "name": TEST_NAME,
        "deviceName": "Galaxy S21 5G",
        "platformName": "android",
        "platformVersion": "11",
        "visual": True,
        "network": True,
        "video": True,
        "isRealMobile": True,
        "console": True,
        "appProfiling": True,
        "accessibility": True,
        "devicelog": True,
        "autoGrantPermissions": True
	}
}


# -----------------------------
# Helper: Wait for element
# -----------------------------
def wait_for_element(driver, element_id, timeout=10):
    """
    Polls every 0.5s up to timeout until element appears.
    Equivalent to JS waitForElementById().
    """

    end_time = time.time() + timeout

    while time.time() < end_time:
        try:
            element = driver.find_element(By.ID, element_id)
            return element
        except NoSuchElementException:
            time.sleep(0.5)

    raise TimeoutException(f"Element '{element_id}' not found after {timeout}s")


# -----------------------------
# Main test execution
# -----------------------------
def run_test():

    driver = webdriver.Remote(
        f"https://{USERNAME}:{ACCESS_KEY}@mobile-hub.lambdatest.com/wd/hub",
        desired_capabilities=desired_caps
    )

    try:
        driver.implicitly_wait(10)

        el1 = wait_for_element(driver, "color")
        el1.click()

        el2 = wait_for_element(driver, "Text")
        el2.click()

        el3 = wait_for_element(driver, "toast")
        el3.click()

        driver.execute_script("lambda-accessibility-scan")

        el4 = wait_for_element(driver, "notification")
        el4.click()

        el5 = wait_for_element(driver, "geoLocation")
        el5.click()

        driver.execute_script("lambda-accessibility-scan")

        el6 = wait_for_element(driver, "buttonPage")
        el6.click()

        el7 = wait_for_element(driver, "webview")
        el7.click()

        el8 = wait_for_element(driver, "url")
        el8.send_keys("https://www.lambdatest.com")

        driver.execute_script("lambda-accessibility-scan")

        print("Test completed successfully.")

    except Exception as err:
        print("Error during test execution:", err)

    finally:
        driver.quit()


# -----------------------------
# Run test
# -----------------------------
if __name__ == "__main__":
    run_test()
