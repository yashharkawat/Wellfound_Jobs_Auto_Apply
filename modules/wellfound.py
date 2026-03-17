from __future__ import annotations

import csv
import os
import time
from dataclasses import dataclass
from datetime import datetime

import pyautogui
from selenium.common.exceptions import NoSuchElementException, WebDriverException
from selenium.webdriver.common.by import By

from config.personals import first_name, last_name, middle_name
from config.questions import application_note_template, skip_note
from config.search import bad_words, blacklisted_companies, search_terms
from config.secrets import email, password
from config.settings import (
    click_gap,
    close_tabs,
    failed_file_name,
    file_name,
    keep_screen_awake,
    pause_before_submit,
    pause_on_unknown,
    switch_number,
)
from modules.dom import scroll_to_view, try_css, try_xp, wait_click_text
from modules.helpers import buffer, manual_login_retry, print_lg, truncate_for_csv


WELLFOUND_BASE = "https://wellfound.com"
WELLFOUND_LOGIN = "https://wellfound.com/login"
WELLFOUND_JOBS = "https://wellfound.com/jobs"


@dataclass
class JobCard:
    job_id: str
    title: str
    company: str
    job_url: str


def _full_name() -> str:
    fn = first_name.strip()
    mn = middle_name.strip()
    ln = last_name.strip()
    return (fn + " " + mn + " " + ln).strip() if mn else (fn + " " + ln).strip()


def is_logged_in(driver) -> bool:
    """
    Best-effort check for logged-in state on Wellfound.
    """
    url = (driver.current_url or "").lower()
    if "wellfound.com/login" in url:
        return False
    # Many logged-out pages show a "Log in" link in header.
    try:
        if driver.find_elements(By.XPATH, "//a[contains(translate(., 'LOGIN', 'login'), 'log in') or contains(translate(., 'SIGNIN', 'signin'), 'sign in')]"):
            return False
    except Exception:
        pass
    return True


def login(driver) -> None:
    """
    Login using credentials if provided, otherwise ask for manual login.
    """
    driver.get(WELLFOUND_LOGIN)
    buffer(click_gap)

    if not email or not password:
        print_lg("No credentials provided in config/secrets.py. Please login manually in the opened browser.")
        manual_login_retry(lambda: is_logged_in(driver), limit=2)
        return

    # Try common input selectors (Wellfound may change).
    try:
        email_input = (
            try_css(driver, "input[type='email']", click=False)
            or try_xp(driver, "//input[contains(@name,'email') or contains(@id,'email') or @type='email']", click=False)
        )
        pw_input = (
            try_css(driver, "input[type='password']", click=False)
            or try_xp(driver, "//input[contains(@name,'password') or contains(@id,'password') or @type='password']", click=False)
        )
        if not email_input or not pw_input:
            raise NoSuchElementException("Login inputs not found")

        email_input.clear()
        email_input.send_keys(email)
        pw_input.clear()
        pw_input.send_keys(password)

        # click submit
        if not try_xp(driver, "//button[@type='submit']", click=True):
            wait_click_text(driver, "Log in", timeout=2, click=True) or wait_click_text(driver, "Sign in", timeout=2, click=True)

        time.sleep(3)
        if not is_logged_in(driver):
            raise WebDriverException("Login not confirmed after submit.")
        print_lg("Login successful.")
    except Exception as e:
        print_lg("Auto login failed; falling back to manual login.", e)
        manual_login_retry(lambda: is_logged_in(driver), limit=2)


def get_applied_job_ids() -> set[str]:
    job_ids: set[str] = set()
    try:
        with open(file_name, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                if row.get("Job ID"):
                    job_ids.add(row["Job ID"])
    except FileNotFoundError:
        pass
    return job_ids


def log_failed(job_id: str, job_url: str, title: str, company: str, reason: str, exception: Exception | str | None = None) -> None:
    os.makedirs(os.path.dirname(failed_file_name), exist_ok=True)
    with open(failed_file_name, "a", newline="", encoding="utf-8") as f:
        fieldnames = ["Job ID", "Title", "Company", "Job URL", "Date Tried", "Assumed Reason", "Stack Trace"]
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        if f.tell() == 0:
            writer.writeheader()
        writer.writerow(
            {
                "Job ID": truncate_for_csv(job_id),
                "Title": truncate_for_csv(title),
                "Company": truncate_for_csv(company),
                "Job URL": truncate_for_csv(job_url),
                "Date Tried": datetime.now().isoformat(sep=" ", timespec="seconds"),
                "Assumed Reason": truncate_for_csv(reason),
                "Stack Trace": truncate_for_csv(exception),
            }
        )


def log_applied(job: JobCard, note_used: bool, status: str) -> None:
    os.makedirs(os.path.dirname(file_name), exist_ok=True)
    with open(file_name, "a", newline="", encoding="utf-8") as f:
        fieldnames = ["Job ID", "Title", "Company", "Job URL", "Date Applied", "Note Used", "Status"]
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        if f.tell() == 0:
            writer.writeheader()
        writer.writerow(
            {
                "Job ID": truncate_for_csv(job.job_id),
                "Title": truncate_for_csv(job.title),
                "Company": truncate_for_csv(job.company),
                "Job URL": truncate_for_csv(job.job_url),
                "Date Applied": datetime.now().isoformat(sep=" ", timespec="seconds"),
                "Note Used": note_used,
                "Status": status,
            }
        )


def _matches_blacklist(text: str) -> tuple[bool, str | None]:
    low = (text or "").lower()
    for c in blacklisted_companies:
        if c and c.lower() in low:
            return True, f"Blacklisted company match: {c}"
    for w in bad_words:
        if w and w.lower() in low:
            return True, f"Bad word match: {w}"
    return False, None


def _extract_job_cards(driver) -> list[JobCard]:
    """
    Extract job cards from the jobs page.
    This is intentionally heuristic; selectors may need updates.
    """
    cards: list[JobCard] = []

    # Common pattern: job list items linking to /jobs/<slug> or /jobs/<id>
    anchors = driver.find_elements(By.XPATH, "//a[contains(@href, '/jobs/') and not(contains(@href, '/jobs/onboarding'))]")
    seen = set()
    for a in anchors:
        try:
            href = a.get_attribute("href") or ""
            if not href.startswith(WELLFOUND_BASE + "/jobs/"):
                continue
            if href in seen:
                continue
            seen.add(href)
            text = (a.text or "").strip()
            if not text:
                continue

            # Best effort parse: title is first line, company maybe nearby in DOM.
            title = text.split("\n")[0].strip()
            company = "Unknown"
            try:
                # Walk up a bit and find a second line / sibling text.
                container = a.find_element(By.XPATH, "./ancestor::*[self::div or self::li][1]")
                cands = container.find_elements(By.XPATH, ".//*[self::span or self::div][string-length(normalize-space())>0]")
                # pick a shorter label as company candidate (often company name)
                for cand in cands:
                    t = (cand.text or "").strip()
                    if t and t != title and len(t) <= 60:
                        company = t
                        break
            except Exception:
                pass

            job_id = href.split("/jobs/")[-1].split("?")[0]
            cards.append(JobCard(job_id=job_id, title=title, company=company, job_url=href))
        except Exception:
            continue

    return cards


def _open_job(driver, job: JobCard) -> None:
    driver.get(job.job_url)
    buffer(click_gap)


def _apply_current_job(driver, job: JobCard, dry_run: bool) -> bool:
    """
    Apply on a job detail page.
    Returns True if application was sent (or would be sent in dry run).
    """
    page_text = (driver.page_source or "")[:500000]
    skip, reason = _matches_blacklist(page_text)
    if skip:
        print_lg(f'Skipping "{job.title} | {job.company}" ({reason})')
        return False

    # Find Apply button
    apply_clicked = (
        wait_click_text(driver, "Apply", timeout=5, click=True)
        or try_xp(driver, "//button[contains(., 'Apply')]", click=True)
        or try_xp(driver, "//a[contains(., 'Apply')]", click=True)
    )
    if not apply_clicked:
        raise NoSuchElementException("Apply button not found")

    buffer(click_gap)

    # A modal/popup typically appears with textarea for note and a send button.
    note_used = False
    if not skip_note:
        note = application_note_template.format(
            full_name=_full_name(),
            first_name=first_name,
            last_name=last_name,
            job_title=job.title,
            company=job.company,
        )
        # find textarea
        textarea = (
            try_css(driver, "textarea", click=False)
            or try_xp(driver, "//textarea", click=False)
        )
        if textarea:
            textarea.clear()
            textarea.send_keys(note)
            note_used = True
        else:
            if pause_on_unknown:
                pyautogui.alert("Couldn't find note textarea in apply modal. Please fill it manually, then click Continue.", "Manual step", "Continue")
            else:
                print_lg("No textarea found for note; continuing without note.")

    if pause_before_submit and not dry_run:
        decision = pyautogui.confirm(
            "Review the application modal. Do NOT click Send yet if you want the bot to do it.\n\nContinue to let the bot send, or Cancel to stop.",
            "Pause before submit",
            ["Continue", "Cancel"],
        )
        if decision != "Continue":
            raise Exception("User cancelled before sending application.")

    if dry_run:
        print_lg(f"[DRY RUN] Would send application for {job.title} | {job.company}")
        log_applied(job, note_used=note_used, status="DRY_RUN")
        return True

    sent = (
        wait_click_text(driver, "Send application", timeout=5, click=True)
        or wait_click_text(driver, "Send Application", timeout=5, click=True)
        or try_xp(driver, "//button[contains(., 'Send')]", click=True)
    )
    if not sent:
        raise NoSuchElementException("Send Application button not found")

    buffer(click_gap)
    log_applied(job, note_used=note_used, status="APPLIED")
    return True


def run_wellfound(driver, dry_run: bool = False) -> None:
    """
    Main loop.
    """
    applied_ids = get_applied_job_ids()
    pyautogui.FAILSAFE = False

    login(driver)
    driver.get(WELLFOUND_JOBS)
    buffer(click_gap)

    total_applied = 0

    for term in search_terms:
        print_lg("\n" + "_" * 120)
        print_lg(f'Now searching for "{term}"')
        # Wellfound search UI is dynamic; we use a simple keyword query param if it works,
        # otherwise user can filter manually during the pause.
        driver.get(WELLFOUND_JOBS + f"?query={term.replace(' ', '%20')}")
        buffer(click_gap)

        if pause_on_unknown:
            pyautogui.alert(
                "If the search UI/filters didn't load correctly, adjust them now. Click OK to continue.",
                "Search check",
                "OK",
            )

        cards = _extract_job_cards(driver)
        print_lg(f"Found ~{len(cards)} job links on the page (heuristic).")

        applied_for_term = 0
        for job in cards:
            if applied_for_term >= switch_number:
                break
            if keep_screen_awake:
                try:
                    pyautogui.press("shiftright")
                except Exception:
                    pass
            if job.job_id in applied_ids:
                continue

            try:
                _open_job(driver, job)
                did_apply = _apply_current_job(driver, job, dry_run=dry_run)
                if did_apply:
                    applied_ids.add(job.job_id)
                    applied_for_term += 1
                    total_applied += 1
                    print_lg(f'Applied/saved: "{job.title} | {job.company}" ({job.job_id})')
            except Exception as e:
                print_lg(f'Failed on "{job.title} | {job.company}"', e)
                log_failed(job.job_id, job.job_url, job.title, job.company, "Apply flow failed", e)
                # Attempt to close extra tab/window if opened
                try:
                    if close_tabs and len(driver.window_handles) > 1:
                        cur = driver.current_window_handle
                        handles = driver.window_handles
                        for h in handles:
                            if h != handles[0]:
                                driver.switch_to.window(h)
                                driver.close()
                        driver.switch_to.window(handles[0])
                    else:
                        # fall back to going back to jobs page
                        driver.get(WELLFOUND_JOBS)
                except Exception:
                    pass
                continue

    print_lg(f"\nDone. Total applied (or dry-run logged): {total_applied}")

