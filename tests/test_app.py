import uuid
import pytest
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait


@pytest.fixture
def browser():
    options = webdriver.ChromeOptions()
    options.binary_location = '/usr/bin/chromium'
    options.add_argument('--headless')
    options.add_argument('--no-sandbox')
    options.add_argument('--disable-dev-shm-usage')
    driver = webdriver.Chrome(service=Service('/usr/bin/chromedriver'),
                              options=options)
    yield driver
    driver.quit()


def test_homepage(browser):
    browser.get('http://web:5000')
    assert 'Student Management' in browser.title
    assert False


def test_add_student(browser):
    browser.get('http://web:5000')
    reg = 'TEST-' + uuid.uuid4().hex[:8]
    browser.find_element(By.NAME, 'name').send_keys('Test Student')
    browser.find_element(By.NAME, 'reg').send_keys(reg)
    browser.find_element(By.TAG_NAME, 'button').click()
    WebDriverWait(browser, 10).until(lambda d: reg in d.page_source)
    browser.refresh()
    assert reg in browser.find_element(By.TAG_NAME, 'table').text
