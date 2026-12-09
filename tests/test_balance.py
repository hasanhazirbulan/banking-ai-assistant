import json
import subprocess
import sys
import unittest

from pydantic import ValidationError

from banking_assistant.balance import Balance, BalanceFound, BalanceNotFound, lookup_balance


class BalanceTests(unittest.TestCase):
    def test_balance_is_serialized_as_decimal_string(self):
        response = lookup_balance(" demo-001 ")
        self.assertEqual(json.loads(response.model_dump_json())["data"], {
            "account_id": "DEMO-001",
            "amount": "1250.50",
            "currency": "TRY",
        })

    def test_unknown_account_has_no_balance(self):
        response = lookup_balance("DEMO-999")
        self.assertEqual(response.status, "not_found")
        self.assertIsNone(response.data)

    def test_success_requires_data(self):
        with self.assertRaises(ValidationError):
            BalanceFound.model_validate({"answer": "Demo", "sources": ["demo"]})

    def test_not_found_rejects_balance(self):
        with self.assertRaises(ValidationError):
            BalanceNotFound.model_validate({
                "answer": "Demo",
                "sources": ["demo"],
                "data": {"account_id": "DEMO-001", "amount": "1250.50"},
            })

    def test_balance_rejects_fractional_kurus(self):
        with self.assertRaises(ValidationError):
            Balance.model_validate({"account_id": "DEMO-001", "amount": "1.001"})

    def test_cli_emits_json(self):
        result = subprocess.run(
            [sys.executable, "-m", "banking_assistant", "DEMO-001"],
            check=True,
            capture_output=True,
            text=True,
        )
        self.assertEqual(json.loads(result.stdout)["status"], "ok")
