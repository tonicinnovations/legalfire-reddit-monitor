import re
import time

KEYWORDS = [
    "landlord deposit",
    "security deposit",
    "debt collector",
    "fdcpa",
    "robocall",
    "tcpa",
    "unpaid wages",
    "wage theft",
    "contractor dispute",
]

# Extended phrases that boost score
URGENCY_PHRASES = [
    "help me", "what can i do", "is this legal", "any advice",
    "please help", "desperate", "don't know what to do",
    "need advice", "what are my rights", "can they do this",
    "scared", "threatened", "harassing me", "won't return",
    "refusing to pay", "stole my", "illegal",
]

DOLLAR_PATTERN = re.compile(r"\$[\d,]+(?:\.\d{2})?|\d+\s*(?:dollars|USD)", re.IGNORECASE)


def find_keywords(text):
    text_lower = text.lower()
    return [kw for kw in KEYWORDS if kw in text_lower]


def find_dollar_amounts(text):
    matches = DOLLAR_PATTERN.findall(text)
    return matches


def score_post(title, selftext, created_utc, post_score):
    """Score a post 0-10 based on relevance signals."""
    combined = f"{title} {selftext}".lower()
    total = 0.0

    # Keyword match (0-3 points)
    matched = find_keywords(combined)
    keyword_score = min(len(matched) * 1.5, 3.0)
    total += keyword_score

    # Urgency phrases (0-2 points)
    urgency_count = sum(1 for phrase in URGENCY_PHRASES if phrase in combined)
    total += min(urgency_count * 0.5, 2.0)

    # Dollar amounts mentioned (0-2 points)
    dollars = find_dollar_amounts(combined)
    if dollars:
        total += min(len(dollars) * 1.0, 2.0)

    # Recency (0-2 points) - posts less than 2 hours old get full marks
    age_hours = (time.time() - created_utc) / 3600
    if age_hours < 1:
        total += 2.0
    elif age_hours < 2:
        total += 1.5
    elif age_hours < 6:
        total += 1.0
    elif age_hours < 12:
        total += 0.5

    # Post engagement - some upvotes means real person, real problem (0-1 point)
    if post_score >= 10:
        total += 1.0
    elif post_score >= 3:
        total += 0.5

    return round(min(total, 10.0), 1), matched, dollars
