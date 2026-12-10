"""
replies.py - Reply Generation (Member 3)
Support Ticket Triage & Reply API

Main function:
    create_reply(ticket) -> dict

Input  (ticket dict): ticket_id, customer_name, subject, category, priority,
                      and optionally confidence, needs_review (from triage.py).
Output on success:
    {"success": True, "ticket_id": 1, "reply_message": "...", "template_used": "account_high"}
Output on invalid input:
    {"success": False, "error": "..."}

This module only GENERATES reply text. Saving a reply is done by
database.py (save_reply) and input checking by validators.py.
"""

import re

VALID_CATEGORIES = ("Account", "Payment", "Technical", "General", "Unknown")
VALID_PRIORITIES = ("Low", "Medium", "High", "Urgent")

DEFAULT_NAME = "Customer"
DEFAULT_PRIORITY = "Medium"
DEFAULT_CATEGORY = "Unknown"
MAX_NAME_LENGTH = 50
MAX_SUBJECT_LENGTH = 80
SIGNATURE = "Best regards,\nSupport Team"

# ---------------------------------------------------------------------------
# Templates
# ---------------------------------------------------------------------------

PRIORITY_LINES = {
    "Low": "We have received your request and will review it as soon as possible.",
    "Medium": "We have received your request and our team will look into it shortly.",
    "High": "We understand this issue is important to you, and we have marked your ticket as high priority.",
    "Urgent": "We understand this is urgent, and we have marked your ticket as a top priority for our team.",
}

CATEGORY_BODIES = {
    "Account": (
        "We understand you are having a problem with your account. "
        "To help us resolve it faster, please reply with the email address "
        "linked to your account and a short description of what happens when "
        "you try to access it.\n"
        "For your security, our team will never ask you for your password."
    ),
    "Payment": (
        "We understand you have a question or problem related to a payment. "
        "To help us look into it, please reply with the date of the payment "
        "and your invoice or transaction reference, if you have one.\n"
        "For your security, please do not send full card numbers."
    ),
    "Technical": (
        "We understand you are experiencing a technical problem. "
        "To help us find the cause, please reply with the steps that led to "
        "the problem, any error message you saw, and the device or browser "
        "you are using. A screenshot can also be very helpful."
    ),
    "General": (
        "Thank you for contacting us. A member of our support team will "
        "review your question and get back to you with the information you need."
    ),
    "Unknown": (
        "Thank you for contacting us. We want to make sure we understand your "
        "request correctly, so a member of our support team will review your "
        "ticket personally. If you can, please reply with a few more details "
        "about what you need help with."
    ),
}

CLOSING_LINE = "Please keep your ticket number for future reference."


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _clean_text(value, max_length):
    """Return a single-line, trimmed string (control characters removed)."""
    if not isinstance(value, str):
        return ""
    value = re.sub(r"[\x00-\x1f\x7f]+", " ", value)
    value = re.sub(r"\s+", " ", value).strip()
    if len(value) > max_length:
        value = value[: max_length - 3].rstrip() + "..."
    return value


def _normalize_choice(value, allowed, default):
    """Match value to an allowed option (case-insensitive); else use default."""
    if isinstance(value, str):
        cleaned = value.strip().lower()
        for option in allowed:
            if option.lower() == cleaned:
                return option
    return default


def _normalize_ticket_id(value):
    """Return a valid ticket id (positive int) or None."""
    if isinstance(value, bool):
        return None
    if isinstance(value, int):
        return value if value > 0 else None
    if isinstance(value, str) and value.strip().isdigit():
        number = int(value.strip())
        return number if number > 0 else None
    return None


def _to_bool(value):
    """needs_review may arrive as bool, 0/1 (SQLite) or text."""
    if isinstance(value, str):
        return value.strip().lower() in ("true", "1", "yes")
    return bool(value)


# ---------------------------------------------------------------------------
# Main function
# ---------------------------------------------------------------------------

def create_reply(ticket):
    """
    Generate a professional customer reply for a ticket.

    Rules:
    - Missing/empty customer name -> "Customer".
    - Missing/invalid category -> "Unknown" reply (asks for more details).
    - Missing/invalid priority -> "Medium".
    - needs_review is True -> the safe "Unknown" reply is used.
    - Missing/invalid ticket_id, or ticket is not a dict -> error result.
    """
    if not isinstance(ticket, dict) or not ticket:
        return {"success": False, "error": "Invalid ticket data"}

    ticket_id = _normalize_ticket_id(ticket.get("ticket_id"))
    if ticket_id is None:
        return {"success": False, "error": "Invalid or missing ticket_id"}

    name = _clean_text(ticket.get("customer_name"), MAX_NAME_LENGTH) or DEFAULT_NAME
    subject = _clean_text(ticket.get("subject"), MAX_SUBJECT_LENGTH)
    category = _normalize_choice(ticket.get("category"), VALID_CATEGORIES, DEFAULT_CATEGORY)
    priority = _normalize_choice(ticket.get("priority"), VALID_PRIORITIES, DEFAULT_PRIORITY)

    needs_review = _to_bool(ticket.get("needs_review", False))
    if needs_review:
        category = "Unknown"

    template_used = "unknown_review" if category == "Unknown" else f"{category.lower()}_{priority.lower()}"

    about = f' regarding "{subject}"' if subject else ""
    parts = [
        f"Dear {name},",
        f"Thank you for contacting our support team{about}. Your ticket number is #{ticket_id}.",
        PRIORITY_LINES[priority],
        CATEGORY_BODIES[category],
        CLOSING_LINE,
        SIGNATURE,
    ]
    reply_message = "\n\n".join(parts)

    return {
        "success": True,
        "ticket_id": ticket_id,
        "reply_message": reply_message,
        "template_used": template_used,
    }


if __name__ == "__main__":
    demo = {
        "ticket_id": 1,
        "customer_name": "Rahim",
        "subject": "Login problem",
        "category": "Account",
        "priority": "High",
    }
    print(create_reply(demo)["reply_message"])
