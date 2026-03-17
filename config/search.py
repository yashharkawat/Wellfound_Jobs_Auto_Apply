"""
Job search preferences for Wellfound.
"""

# Search terms (keywords). The bot will run each term separately.
search_terms = ["Software Engineer", "Full Stack Developer"]

# Skip jobs from these companies (exact/substring match; case-insensitive).
blacklisted_companies = ["Crossover"]

# Skip jobs whose text contains any of these words/phrases (case-insensitive).
bad_words = ["US Citizen", "Security Clearance", "polygraph", "C2C", ".NET", "PHP", "Ruby"]

# If True, attempt to apply only when an "Apply" button is present.
apply_only = True

