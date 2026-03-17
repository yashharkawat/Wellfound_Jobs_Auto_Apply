from __future__ import annotations

from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from config.settings import click_gap, smooth_scroll
from modules.helpers import buffer, print_lg, sleep


def try_xp(driver: WebDriver | WebElement, xpath: str, click: bool = True):
    try:
        el = driver.find_element(By.XPATH, xpath)
        if click:
            el.click()
            buffer(click_gap)
            return True
        return el
    except Exception:
        return False


def try_css(driver: WebDriver | WebElement, selector: str, click: bool = True):
    try:
        el = driver.find_element(By.CSS_SELECTOR, selector)
        if click:
            el.click()
            buffer(click_gap)
            return True
        return el
    except Exception:
        return False


def try_link_text(driver: WebDriver | WebElement, text: str):
    try:
        return driver.find_element(By.LINK_TEXT, text)
    except Exception:
        return False


def wait_click_text(driver: WebDriver | WebElement, text: str, timeout: float = 10.0, click: bool = True):
    """
    Click element by visible text (button/span/div). Returns element or False.
    """
    xp = (
        f".//*[self::button or self::span or self::div or self::a]"
        f"[normalize-space()='{text}' or contains(normalize-space(), '{text}')]"
    )
    try:
        el = WebDriverWait(driver, timeout).until(EC.presence_of_element_located((By.XPATH, xp)))
        if click:
            el.click()
            buffer(click_gap)
        return el
    except Exception:
        return False


def scroll_to_view(driver: WebDriver, element: WebElement, top: bool = False):
    if top:
        return driver.execute_script("arguments[0].scrollIntoView();", element)
    behavior = "smooth" if smooth_scroll else "instant"
    return driver.execute_script(
        'arguments[0].scrollIntoView({block: "center", behavior: "' + behavior + '" });',
        element,
    )


def clear_and_type(el: WebElement, value: str) -> None:
    el.click()
    el.send_keys(Keys.CONTROL + "a")
    el.send_keys(value)


def safe_send_keys(el: WebElement, value: str) -> None:
    try:
        el.clear()
    except Exception:
        pass
    el.send_keys(value)

