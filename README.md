# FourbitRipo

## Reply Generation (`replies.py`)

Generates professional customer replies for support tickets.

**Function:** `create_reply(ticket)`

**Input** (ticket dict): `ticket_id`, `customer_name`, `subject`, `category`, `priority`, and optionally `confidence`, `needs_review`.

**Output (success):**
```python
{"success": True, "ticket_id": 1, "reply_message": "Dear Rahim, ...", "template_used": "account_high"}
```
**Output (invalid ticket):**
```python
{"success": False, "error": "Invalid or missing ticket_id"}
```

**Templates:** Account, Payment, Technical, General, Unknown (used for unclear tickets and when `needs_review` is true).
**Priority wording:** Low, Medium, High, Urgent.

**Fallback rules**
- Missing name -> "Customer"
- Missing or invalid category -> Unknown reply
- Missing or invalid priority -> Medium
- `needs_review = True` -> Unknown reply (support agent reviews personally)
- The customer's message text is never copied into the reply.

**Run the tests:** `python -m unittest test_replies -v`
