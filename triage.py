
import re


CATEGORIES = [
    "Account",
    "Payment",
    "Technical",
    "General",
    "Unknown"
]

PRIORITIES = [
    "Low",
    "Medium",
    "High",
    "Urgent"
]


CATEGORY_KEYWORDS = {
    "Account": [
        "login", "log in", "password", "account",
        "sign in", "locked", "username", "profile"
    ],
    "Payment": [
        "payment", "paid", "billing", "invoice",
        "transaction", "charged", "refund", "card"
    ],
    "Technical": [
        "error", "bug", "crash", "not working",
        "broken", "slow", "server", "website",
        "application", "app"
    ],
    "General": [
        "information", "question", "details",
        "features", "help", "support", "available"
    ]
}


def normalize_message(message):
    """Normalize customer message."""
    return re.sub(r"\s+", " ", message.lower()).strip()


def classify_category(message):
    """Identify the ticket category."""

    normalized = normalize_message(message)

    if not normalized:
        return "Unknown", 0.0

    scores = {}

    for category, keywords in CATEGORY_KEYWORDS.items():
        scores[category] = sum(
            1 for keyword in keywords
            if keyword in normalized
        )

    best_category = max(scores, key=scores.get)
    best_score = scores[best_category]

    if best_score == 0:
        return "Unknown", 0.25

    confidence = min(0.65 + (best_score * 0.10), 0.95)

    return best_category, round(confidence, 2)


def classify_priority(message):
    """Determine ticket priority."""

    normalized = normalize_message(message)

    urgent_keywords = [
        "urgent", "emergency", "critical",
        "completely down", "security breach",
        "hacked", "data breach"
    ]

    high_keywords = [
        "cannot login", "can't login",
        "unable to access", "payment failed",
        "not working", "blocked", "serious"
    ]

    low_keywords = [
        "general question", "just asking",
        "suggestion", "feature request"
    ]

    if any(keyword in normalized for keyword in urgent_keywords):
        return "Urgent"

    if any(keyword in normalized for keyword in high_keywords):
        return "High"

    if any(keyword in normalized for keyword in low_keywords):
        return "Low"

    return "Medium"


def classify_ticket(message):
    """
    Classify a customer support ticket.

    Returns:
        dict: category, priority, confidence,
              needs_review and reason.
    """

    if not isinstance(message, str):
        raise ValueError("Message must be a string.")

    if not message.strip():
        raise ValueError("Message cannot be empty.")

    category, confidence = classify_category(message)
    priority = classify_priority(message)

    needs_review = (
        category == "Unknown" or confidence < 0.60
    )

    if category == "Unknown":
        reason = "Insufficient information to classify the ticket."
    else:
        reason = f"Ticket classified based on customer message: {message.strip()}"

    return {
        "category": category,
        "priority": priority,
        "confidence": confidence,
        "needs_review": needs_review,
        "reason": reason
    }
