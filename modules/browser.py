from __future__ import annotations

from selenium.common.exceptions import SessionNotCreatedException
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.support.ui import WebDriverWait

from config.settings import (
    click_gap,
    close_tabs,
    disable_extensions,
    file_name,
    failed_file_name,
    logs_folder_path,
    run_in_background,
    safe_mode,
    stealth_mode,
)
from modules.helpers import critical_error_log, find_default_profile_directory, get_default_temp_profile, make_directories, print_lg


def create_chrome_session(is_retry: bool = False):
    """
    Create and return (driver, actions, wait).
    """
    make_directories([file_name, failed_file_name, logs_folder_path + "/screenshots"])

    if stealth_mode:
        import undetected_chromedriver as uc

        options = uc.ChromeOptions()
        if run_in_background:
            options.add_argument("--headless=new")
        if disable_extensions:
            options.add_argument("--disable-extensions")

        profile_dir = find_default_profile_directory()
        if is_retry:
            print_lg("Retrying Chrome session with temp profile.")
            options.add_argument(f"--user-data-dir={get_default_temp_profile()}")
        elif profile_dir and not safe_mode:
            options.add_argument(f"--user-data-dir={profile_dir}")
        else:
            options.add_argument(f"--user-data-dir={get_default_temp_profile()}")

        print_lg("Launching Chrome (undetected mode).")
        driver = uc.Chrome(options=options)
    else:
        from selenium import webdriver
        from selenium.webdriver.chrome.options import Options

        options = Options()
        if run_in_background:
            options.add_argument("--headless=new")
        if disable_extensions:
            options.add_argument("--disable-extensions")

        profile_dir = find_default_profile_directory()
        if is_retry:
            options.add_argument(f"--user-data-dir={get_default_temp_profile()}")
        elif profile_dir and not safe_mode:
            options.add_argument(f"--user-data-dir={profile_dir}")
        else:
            options.add_argument(f"--user-data-dir={get_default_temp_profile()}")

        print_lg("Launching Chrome.")
        driver = webdriver.Chrome(options=options)

    driver.maximize_window()
    wait = WebDriverWait(driver, 10)
    actions = ActionChains(driver)
    return driver, actions, wait


def get_driver_bundle():
    """
    Safe wrapper that retries on common Chrome profile issues.
    """
    try:
        return create_chrome_session(False)
    except SessionNotCreatedException as e:
        critical_error_log("Failed to create Chrome Session, retrying with temp profile", e)
        return create_chrome_session(True)

