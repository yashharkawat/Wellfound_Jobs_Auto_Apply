import json
import os
import pathlib
import sys
from datetime import datetime, timedelta
from pprint import pprint
from random import randint
from time import sleep

import pyautogui

from config.settings import logs_folder_path


def make_directories(paths: list[str]) -> None:
    """
    Create missing directories for the given paths.
    If a path looks like a file path, creates its parent directory.
    """
    for path in paths:
        path = os.path.expanduser(path).replace("//", "/")
        if "." in os.path.basename(path):
            path = os.path.dirname(path)
        if not path:
            continue
        os.makedirs(path, exist_ok=True)


def get_default_temp_profile() -> str:
    home = pathlib.Path.home()
    if sys.platform.startswith("win"):
        return r"C:\temp\wellfound-auto-job-apply-profile"
    if sys.platform.startswith("linux"):
        return str(home / ".wellfound-auto-job-apply-profile")
    return str(home / "Library" / "Application Support" / "Google" / "Chrome" / "wellfound-auto-job-apply-profile")


def find_default_profile_directory() -> str | None:
    home = pathlib.Path.home()
    if sys.platform.startswith("win"):
        paths = [
            os.path.expandvars(r"%LOCALAPPDATA%\Google\Chrome\User Data"),
            os.path.expandvars(r"%USERPROFILE%\AppData\Local\Google\Chrome\User Data"),
        ]
    elif sys.platform.startswith("linux"):
        paths = [
            str(home / ".config" / "google-chrome"),
            str(home / ".var" / "app" / "com.google.Chrome" / "data" / ".config" / "google-chrome"),
        ]
    else:
        return None

    for p in paths:
        if os.path.exists(p):
            return p
    return None


def get_log_path() -> str:
    try:
        return (logs_folder_path + "/log.txt").replace("//", "/")
    except Exception:
        return "logs/log.txt"


__logs_file_path = get_log_path()


def print_lg(*msgs: object, end: str = "\n", pretty: bool = False, flush: bool = False) -> None:
    """
    Print and append messages to logs/log.txt.
    """
    for message in msgs:
        pprint(message) if pretty else print(message, end=end, flush=flush)
        try:
            with open(__logs_file_path, "a+", encoding="utf-8") as f:
                f.write(str(message) + end)
        except Exception:
            # Last resort: try an alert (but don't crash)
            try:
                pyautogui.alert(f"Failed writing logs to {__logs_file_path}. Close the file if it's open.", "Logging error")
            except Exception:
                pass


def critical_error_log(possible_reason: str, stack_trace: Exception) -> None:
    print_lg("[CRITICAL]", possible_reason, stack_trace, datetime.now())


def buffer(speed: int = 0) -> None:
    """
    Sleep a small randomized amount based on speed.
    """
    if speed <= 0:
        return
    if speed < 2:
        sleep(randint(6, 10) * 0.1)
    elif speed < 3:
        sleep(randint(10, 18) * 0.1)
    else:
        sleep(randint(18, round(speed) * 10) * 0.1)


def manual_login_retry(is_logged_in: callable, limit: int = 2) -> None:
    """
    Ask the user to login manually until is_logged_in() becomes True.
    """
    count = 0
    while not is_logged_in():
        button = "Confirm Login"
        msg = f'After you successfully log in, click "{button}".'
        if count > limit:
            button = "Skip Confirmation"
            msg = f'If you are logged in but detection failed, click "{button}".'
        count += 1
        pyautogui.alert(msg, "Login required", button)
        if count > limit:
            return


def calculate_date_posted(time_string: str) -> datetime | None:
    """
    Best-effort parsing of "X days ago" style strings.
    """
    import re

    time_string = (time_string or "").strip()
    now = datetime.now()
    m = re.search(r"(\d+)\s+(second|minute|hour|day|week|month|year)s?\s+ago", time_string, re.IGNORECASE)
    if not m:
        return None
    value = int(m.group(1))
    unit = m.group(2).lower()
    if "second" in unit:
        return now - timedelta(seconds=value)
    if "minute" in unit:
        return now - timedelta(minutes=value)
    if "hour" in unit:
        return now - timedelta(hours=value)
    if "day" in unit:
        return now - timedelta(days=value)
    if "week" in unit:
        return now - timedelta(weeks=value)
    if "month" in unit:
        return now - timedelta(days=value * 30)
    if "year" in unit:
        return now - timedelta(days=value * 365)
    return None


def convert_to_json(data: str) -> dict:
    try:
        return json.loads(data)
    except json.JSONDecodeError:
        return {"error": "Unable to parse the response as JSON", "data": data}


def truncate_for_csv(data: object, max_length: int = 131000, suffix: str = "...[TRUNCATED]") -> str:
    try:
        s = "" if data is None else str(data)
        if len(s) <= max_length:
            return s
        return s[: max_length - len(suffix)] + suffix
    except Exception as e:
        return f"[ERROR CONVERTING DATA: {e}]"

