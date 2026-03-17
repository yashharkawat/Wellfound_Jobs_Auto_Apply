from __future__ import annotations

import argparse

import pyautogui

from modules.browser import get_driver_bundle
from modules.helpers import critical_error_log, print_lg
from modules.validator import validate_config
from modules.wellfound import run_wellfound


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Wellfound job auto applier")
    p.add_argument("--dry-run", action="store_true", help="Do not send applications; just open flows and log DRY_RUN.")
    return p.parse_args()


def main() -> None:
    pyautogui.FAILSAFE = False
    args = parse_args()

    driver = None
    try:
        validate_config()
        driver, actions, wait = get_driver_bundle()
        run_wellfound(driver, dry_run=args.dry_run)
    except Exception as e:
        critical_error_log("Error in main", e)
        try:
            pyautogui.alert(str(e), "Wellfound bot error")
        except Exception:
            pass
    finally:
        try:
            if driver:
                driver.quit()
        except Exception as e:
            print_lg("Error closing driver", e)


if __name__ == "__main__":
    main()

