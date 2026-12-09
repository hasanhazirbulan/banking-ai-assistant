import unittest

from banking_assistant.policies import answer_policy


class PolicyTests(unittest.TestCase):
    def test_card_fee_returns_excerpt_and_reference(self):
        result = answer_policy("Demo banka kartının yıllık ücreti nedir?")
        self.assertIn("0 TRY", result.answer)
        self.assertEqual(result.sources, ["demo-policy:debit-card-fee"])

    def test_unknown_policy_has_no_sources(self):
        result = answer_policy("Konut kredisi faiz oranı nedir?")
        self.assertEqual(result.status, "insufficient_sources")
        self.assertEqual(result.sources, [])

    def test_ambiguous_question_has_no_sources(self):
        result = answer_policy("Lost card annual fee?")
        self.assertEqual(result.status, "insufficient_sources")

    def test_other_products_do_not_inherit_demo_card_fees(self):
        for question in (
            "What is the annual fee for a mortgage?",
            "Kredi kartı yıllık ücreti ne kadar?",
        ):
            with self.subTest(question=question):
                result = answer_policy(question)
                self.assertEqual(result.status, "insufficient_sources")
                self.assertEqual(result.sources, [])
