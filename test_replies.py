"""
test_replies.py - tests for replies.py (Member 3)
Run with:  python -m unittest test_replies -v
"""

import unittest

from replies import create_reply, VALID_CATEGORIES, VALID_PRIORITIES


def make_ticket(**overrides):
    ticket = {
        "ticket_id": 1,
        "customer_name": "Rahim",
        "subject": "Login problem",
        "message": "I cannot log in to my account.",
        "category": "Account",
        "priority": "High",
        "confidence": 0.9,
        "needs_review": False,
    }
    ticket.update(overrides)
    return ticket


class TestCategories(unittest.TestCase):
    def test_each_category_returns_success(self):
        for category in VALID_CATEGORIES:
            with self.subTest(category=category):
                result = create_reply(make_ticket(category=category))
                self.assertTrue(result["success"])
                self.assertTrue(result["reply_message"])

    def test_account_reply_content(self):
        text = create_reply(make_ticket(category="Account"))["reply_message"]
        self.assertIn("account", text.lower())
        self.assertIn("never ask you for your password", text)

    def test_payment_reply_content(self):
        text = create_reply(make_ticket(category="Payment"))["reply_message"]
        self.assertIn("payment", text.lower())
        self.assertIn("do not send full card numbers", text)

    def test_technical_reply_content(self):
        text = create_reply(make_ticket(category="Technical"))["reply_message"]
        self.assertIn("error message", text)

    def test_general_reply_content(self):
        text = create_reply(make_ticket(category="General"))["reply_message"]
        self.assertIn("Thank you for contacting us", text)

    def test_unknown_reply_asks_for_details(self):
        text = create_reply(make_ticket(category="Unknown"))["reply_message"]
        self.assertIn("more details", text)

    def test_case_insensitive_values(self):
        result = create_reply(make_ticket(category="account", priority="URGENT"))
        self.assertEqual(result["template_used"], "account_urgent")


class TestPriorities(unittest.TestCase):
    def test_each_priority_returns_success(self):
        for priority in VALID_PRIORITIES:
            with self.subTest(priority=priority):
                result = create_reply(make_ticket(priority=priority))
                self.assertTrue(result["success"])
                self.assertEqual(result["template_used"], f"account_{priority.lower()}")

    def test_priority_wording_differs(self):
        urgent = create_reply(make_ticket(priority="Urgent"))["reply_message"]
        low = create_reply(make_ticket(priority="Low"))["reply_message"]
        self.assertIn("urgent", urgent.lower())
        self.assertNotIn("urgent", low.lower())

    def test_invalid_priority_defaults_to_medium(self):
        result = create_reply(make_ticket(priority="Critical"))
        self.assertTrue(result["success"])
        self.assertEqual(result["template_used"], "account_medium")

    def test_missing_priority_defaults_to_medium(self):
        ticket = make_ticket()
        del ticket["priority"]
        self.assertEqual(create_reply(ticket)["template_used"], "account_medium")


class TestNeedsReview(unittest.TestCase):
    def test_needs_review_uses_safe_reply(self):
        result = create_reply(make_ticket(category="Payment", needs_review=True))
        self.assertTrue(result["success"])
        self.assertEqual(result["template_used"], "unknown_review")
        self.assertIn("review your ticket personally", result["reply_message"])

    def test_needs_review_from_database_integer(self):
        result = create_reply(make_ticket(needs_review=1))
        self.assertEqual(result["template_used"], "unknown_review")

    def test_needs_review_false_integer(self):
        result = create_reply(make_ticket(needs_review=0))
        self.assertEqual(result["template_used"], "account_high")


class TestMissingAndInvalidData(unittest.TestCase):
    def test_missing_name_uses_customer(self):
        ticket = make_ticket()
        del ticket["customer_name"]
        self.assertIn("Dear Customer,", create_reply(ticket)["reply_message"])

    def test_empty_name_uses_customer(self):
        text = create_reply(make_ticket(customer_name="   "))["reply_message"]
        self.assertIn("Dear Customer,", text)

    def test_missing_category_uses_unknown_reply(self):
        ticket = make_ticket()
        del ticket["category"]
        self.assertEqual(create_reply(ticket)["template_used"], "unknown_review")

    def test_invalid_category_uses_unknown_reply(self):
        result = create_reply(make_ticket(category="Billing"))
        self.assertTrue(result["success"])
        self.assertEqual(result["template_used"], "unknown_review")

    def test_missing_subject_is_ok(self):
        ticket = make_ticket()
        del ticket["subject"]
        result = create_reply(ticket)
        self.assertTrue(result["success"])
        self.assertNotIn("regarding", result["reply_message"])

    def test_invalid_inputs_return_error(self):
        for bad in (None, {}, [], "text", 123):
            with self.subTest(bad=bad):
                result = create_reply(bad)
                self.assertFalse(result["success"])
                self.assertIn("error", result)

    def test_invalid_ticket_id(self):
        for bad_id in (None, 0, -5, "abc", True, 1.5):
            with self.subTest(ticket_id=bad_id):
                self.assertFalse(create_reply(make_ticket(ticket_id=bad_id))["success"])

    def test_ticket_id_as_string_number(self):
        result = create_reply(make_ticket(ticket_id="7"))
        self.assertTrue(result["success"])
        self.assertEqual(result["ticket_id"], 7)

    def test_non_string_values_do_not_crash(self):
        result = create_reply(make_ticket(customer_name=12345, subject=["x"], category=None, priority=5))
        self.assertTrue(result["success"])


class TestSafetyAndEdgeCases(unittest.TestCase):
    def test_long_name_and_subject_are_shortened(self):
        result = create_reply(make_ticket(customer_name="A" * 500, subject="B" * 500))
        self.assertTrue(result["success"])
        self.assertLess(len(result["reply_message"]), 2000)

    def test_special_characters_are_safe(self):
        result = create_reply(make_ticket(customer_name="O'Brien <b>\n\tJr</b>", subject='He said "hi"; DROP TABLE'))
        self.assertTrue(result["success"])
        self.assertTrue(result["reply_message"].startswith("Dear O'Brien <b> Jr</b>,"))

    def test_customer_message_is_not_copied_into_reply(self):
        secret = "my password is hunter2"
        text = create_reply(make_ticket(message=secret))["reply_message"]
        self.assertNotIn("hunter2", text)

    def test_every_reply_is_professional_format(self):
        for category in VALID_CATEGORIES:
            for priority in VALID_PRIORITIES:
                with self.subTest(category=category, priority=priority):
                    text = create_reply(make_ticket(ticket_id=42, category=category, priority=priority))["reply_message"]
                    self.assertTrue(text.startswith("Dear Rahim,"))
                    self.assertIn("#42", text)
                    self.assertIn("Best regards,\nSupport Team", text)

    def test_no_reply_asks_for_password(self):
        for category in VALID_CATEGORIES:
            text = create_reply(make_ticket(category=category))["reply_message"].lower()
            for phrase in ("send your password", "share your password", "your password is", "enter your password"):
                self.assertNotIn(phrase, text)
            if category != "Account":
                self.assertNotIn("password", text)

    def test_no_guarantee_words(self):
        for category in VALID_CATEGORIES:
            text = create_reply(make_ticket(category=category))["reply_message"].lower()
            for phrase in ("refund approved", "guarantee", "within 24 hours", "will be fixed today"):
                self.assertNotIn(phrase, text)

    def test_result_keys(self):
        result = create_reply(make_ticket())
        self.assertEqual(set(result), {"success", "ticket_id", "reply_message", "template_used"})

    def test_input_ticket_not_modified(self):
        ticket = make_ticket()
        before = dict(ticket)
        create_reply(ticket)
        self.assertEqual(ticket, before)


if __name__ == "__main__":
    unittest.main()
