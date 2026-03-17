"""
Global bot settings (Wellfound).
Keep this file simple: it should only contain constants/config values.
"""

# Directory and name of the files where history of applied jobs is saved.
file_name = "all excels/all_applied_applications_history.csv"
failed_file_name = "all excels/all_failed_applications_history.csv"
logs_folder_path = "logs/"

# Max randomized wait between interactions (seconds). 0 = no waiting.
click_gap = 1  # integers >= 0

# If True, runs Chrome headless (no visible window).
run_in_background = False  # True/False

# Disable Chrome extensions (often improves stability/perf).
disable_extensions = False  # True/False

# Open Chrome in a temporary/guest-like profile (recommended for stability).
safe_mode = True  # True/False

# Smooth scroll behavior (may reduce performance).
smooth_scroll = False  # True/False

# Prevent machine from sleeping (presses a key occasionally).
keep_screen_awake = True  # True/False

# Use undetected-chromedriver (can be more stable against bot checks, but slower).
stealth_mode = True  # True/False

# Keep external tabs open (if Wellfound opens any).
close_tabs = True  # True/False

# Stop after N successful applications per search term.
switch_number = 30  # integers >= 1

# If True, pause before final submit to let you review.
pause_before_submit = True  # True/False

# If True, pause when something unexpected happens instead of guessing.
pause_on_unknown = True  # True/False

