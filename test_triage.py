
import unittest

from triage import classify_ticket


class TestTicketTriage(unittest.TestCase):

    def test_account_category(self):
        result = classify_ticket("I cannot login to my account")

        self.assertEqual(result["category"], "Account")
        self.assertEqual(result["priority"], "High")

    def test_payment_category(self):
        result = classify_ticket("My payment failed")

        self.assertEqual(result["category"], "Payment")

    def test_technical_category(self):
        result = classify_ticket("The website is not working")

        self.assertEqual(result["category"], "Technical")
        self.assertEqual(result["priority"], "High")

    def test_general_category(self):
        result = classify_ticket("I have a general question")

        self.assertEqual(result["category"], "General")
        self.assertEqual(result["priority"], "Low")

    def test_unknown_ticket(self):
        result = classify_ticket("xyz abc")

        self.assertEqual(result["category"], "Unknown")
        self.assertTrue(result["needs_review"])

    def test_urgent_priority(self):
        result = classify_ticket("Emergency! My account was hacked")

        self.assertEqual(result["priority"], "Urgent")

    def test_empty_message(self):
        with self.assertRaises(ValueError):
            classify_ticket("")

    def test_invalid_input(self):
        with self.assertRaises(ValueError):
            classify_ticket(None)


if __name__ == "__main__":
    unittest.main()
