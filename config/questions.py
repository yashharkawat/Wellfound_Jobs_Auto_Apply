"""
Application answers / templates.

Wellfound's most common "application input" is a Note (cover-letter like) in the Apply modal.
"""

# A short note sent with each application (keep it concise).
# You can use the following placeholders:
# {full_name}, {first_name}, {last_name}, {job_title}, {company}
application_note_template = (
    "Hi {company} team,\n\n"
    "I’m {full_name} and I’m excited about the {job_title} role. "
    "I have experience building full-stack products and would love to chat.\n\n"
    "Thanks for your time,\n"
    "{full_name}\n"
)

# If True, do not type a note at all (only click send).
skip_note = False

