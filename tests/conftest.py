import pytest
from selenium import webdriver
from selenium.webdriver.support.ui import WebDriverWait

@pytest.fixture(scope="session")
def driver():
    d = webdriver.Chrome()
    yield d
    d.quit()

@pytest.fixture
def wait(driver):
    return WebDriverWait(driver, 3)
