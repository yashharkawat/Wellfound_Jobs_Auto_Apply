from config.personals import (
    country,
    current_city,
    first_name,
    last_name,
    middle_name,
    phone_number,
    state,
    street,
    zipcode,
)
from config.questions import application_note_template, skip_note
from config.search import bad_words, blacklisted_companies, search_terms
from config.secrets import email, password
from config.settings import (
    click_gap,
    close_tabs,
    disable_extensions,
    failed_file_name,
    file_name,
    keep_screen_awake,
    logs_folder_path,
    pause_before_submit,
    pause_on_unknown,
    run_in_background,
    safe_mode,
    smooth_scroll,
    stealth_mode,
    switch_number,
)

__validation_file_path = ""


def check_int(var: int, var_name: str, min_value: int = 0) -> bool:
    if not isinstance(var, int):
        raise TypeError(
            f'The variable "{var_name}" in "{__validation_file_path}" must be an Integer. '
            f'Received "{var}" of type "{type(var)}".'
        )
    if var < min_value:
        raise ValueError(
            f'The variable "{var_name}" in "{__validation_file_path}" expects an Integer >= {min_value}. '
            f"Received {var}."
        )
    return True


def check_boolean(var: bool, var_name: str) -> bool:
    if var is True or var is False:
        return True
    raise ValueError(
        f'The variable "{var_name}" in "{__validation_file_path}" expects True/False, '
        f'not "{var}" of type "{type(var)}".'
    )


def check_string(var: str, var_name: str, min_length: int = 0) -> bool:
    if not isinstance(var, str):
        raise TypeError(f'Invalid input for "{var_name}". Expecting a String.')
    if min_length > 0 and len(var) < min_length:
        raise ValueError(f'Invalid input for "{var_name}". Expecting a String length >= {min_length}.')
    return True


def check_list_str(var: list, var_name: str, min_length: int = 0) -> bool:
    if not isinstance(var, list):
        raise TypeError(f'Invalid input for "{var_name}". Expecting a List.')
    if len(var) < min_length:
        raise ValueError(f'Invalid input for "{var_name}". Expecting a List length >= {min_length}.')
    for el in var:
        if not isinstance(el, str):
            raise TypeError(f'Invalid input for "{var_name}". All elements must be strings.')
    return True


def validate_personals() -> None:
    global __validation_file_path
    __validation_file_path = "config/personals.py"
    check_string(first_name, "first_name", 1)
    check_string(middle_name, "middle_name")
    check_string(last_name, "last_name", 1)
    check_string(phone_number, "phone_number", 0)
    check_string(current_city, "current_city")
    check_string(street, "street")
    check_string(state, "state")
    check_string(zipcode, "zipcode")
    check_string(country, "country")


def validate_questions() -> None:
    global __validation_file_path
    __validation_file_path = "config/questions.py"
    check_string(application_note_template, "application_note_template", 0)
    check_boolean(skip_note, "skip_note")


def validate_search() -> None:
    global __validation_file_path
    __validation_file_path = "config/search.py"
    check_list_str(search_terms, "search_terms", 1)
    check_list_str(blacklisted_companies, "blacklisted_companies", 0)
    check_list_str(bad_words, "bad_words", 0)


def validate_secrets() -> None:
    global __validation_file_path
    __validation_file_path = "config/secrets.py"
    check_string(email, "email", 0)
    check_string(password, "password", 0)


def validate_settings() -> None:
    global __validation_file_path
    __validation_file_path = "config/settings.py"
    check_string(file_name, "file_name", 1)
    check_string(failed_file_name, "failed_file_name", 1)
    check_string(logs_folder_path, "logs_folder_path", 1)
    check_int(click_gap, "click_gap", 0)
    check_boolean(run_in_background, "run_in_background")
    check_boolean(disable_extensions, "disable_extensions")
    check_boolean(safe_mode, "safe_mode")
    check_boolean(smooth_scroll, "smooth_scroll")
    check_boolean(keep_screen_awake, "keep_screen_awake")
    check_boolean(stealth_mode, "stealth_mode")
    check_boolean(close_tabs, "close_tabs")
    check_int(switch_number, "switch_number", 1)
    check_boolean(pause_before_submit, "pause_before_submit")
    check_boolean(pause_on_unknown, "pause_on_unknown")


def validate_config() -> None:
    validate_personals()
    validate_questions()
    validate_search()
    validate_secrets()
    validate_settings()

