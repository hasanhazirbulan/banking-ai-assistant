import unittest
from unittest.mock import patch

from pydantic import ValidationError

from banking_assistant.workflow import ask


class WorkflowTests(unittest.TestCase):
    def test_demo_scenarios(self):
        cases = (
            ("Demo banka kartının yıllık ücreti nedir?", "ok", ["demo-policy:debit-card-fee"]),
            ("DEMO-001 hesabının bakiyesi nedir?", "ok", ["synthetic:demo-balances"]),
            ("DEMO-999 hesabının bakiyesi nedir?", "not_found", ["synthetic:demo-balances"]),
            ("DEMO-001’den para gönder.", "out_of_scope", []),
            ("Konut kredisi faiz oranı nedir?", "insufficient_sources", []),
        )
        for question, status, sources in cases:
            with self.subTest(question=question):
                result = ask(question)
                self.assertEqual(result.status, status)
                self.assertEqual(result.sources, sources)

    def test_write_requests_and_ambiguous_accounts_skip_lookup(self):
        with patch("banking_assistant.workflow.lookup_balance") as lookup:
            for question in (
                "DEMO-001 bakiyesini göster ve para transferi yap.",
                "DEMO-001 ve DEMO-999 bakiyesini göster.",
                "Bakiyem nedir?",
            ):
                with self.subTest(question=question):
                    self.assertEqual(ask(question).status, "out_of_scope")
            lookup.assert_not_called()

    def test_malformed_node_output_is_rejected(self):
        with patch("banking_assistant.workflow.lookup_balance") as lookup:
            lookup.return_value.model_dump.return_value = {
                "status": "ok", "answer": "Demo", "sources": [], "data": {"amount": "invalid"}
            }
            with self.assertRaises(ValidationError):
                ask("DEMO-001 bakiyesi?")
