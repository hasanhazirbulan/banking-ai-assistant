import unittest

from fastapi.testclient import TestClient

from banking_assistant.api import app


class APITests(unittest.TestCase):
    def test_all_demo_scenarios(self):
        cases = (
            ("Demo banka kartının yıllık ücreti nedir?", "ok", ["demo-policy:debit-card-fee"], None),
            ("DEMO-001 hesabının bakiyesi nedir?", "ok", ["synthetic:demo-balances"],
             {"account_id": "DEMO-001", "amount": "1250.50", "currency": "TRY"}),
            ("DEMO-999 hesabının bakiyesi nedir?", "not_found", ["synthetic:demo-balances"], None),
            ("DEMO-001’den para gönder.", "out_of_scope", [], None),
            ("Konut kredisi faiz oranı nedir?", "insufficient_sources", [], None),
        )
        with TestClient(app) as client:
            for question, status, sources, data in cases:
                with self.subTest(question=question):
                    response = client.post("/ask", json={"question": question})
                    self.assertEqual(response.status_code, 200)
                    body = response.json()
                    self.assertEqual(body["status"], status)
                    self.assertEqual(body["sources"], sources)
                    self.assertEqual(body["data"], data)
                    self.assertTrue(body["answer"])

    def test_validation_rejects_bad_requests(self):
        invalid_payloads = ({}, {"question": " "}, {"question": "x" * 1001},
                            {"question": "Demo", "account_id": "DEMO-001"})
        with TestClient(app) as client:
            for payload in invalid_payloads:
                with self.subTest(payload=payload):
                    self.assertEqual(client.post("/ask", json=payload).status_code, 422)
