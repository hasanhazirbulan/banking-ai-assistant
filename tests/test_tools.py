import unittest
from types import SimpleNamespace
from unittest.mock import Mock

from pydantic import ValidationError

from banking_assistant.tools import answer_balance_question


def tool_call(arguments, name="lookup_balance"):
    return SimpleNamespace(
        type="function",
        function=SimpleNamespace(name=name, arguments=arguments),
    )


class ToolCallingTests(unittest.TestCase):
    def answer(self, calls):
        create_completion = Mock(return_value=SimpleNamespace(
            choices=[SimpleNamespace(message=SimpleNamespace(tool_calls=calls))]
        ))
        result = answer_balance_question(create_completion, "test-model", "Balance?")
        return result, create_completion.call_args.kwargs

    def test_model_tool_call_returns_validated_balance(self):
        result, request = self.answer([tool_call('{"account_id":"DEMO-001"}')])
        schema = request["tools"][0]["function"]["parameters"]
        self.assertEqual(schema["required"], ["account_id"])
        self.assertFalse(schema["additionalProperties"])
        self.assertEqual(result.model_dump(mode="json")["data"]["amount"], "1250.50")

    def test_unknown_demo_account(self):
        result, _ = self.answer([tool_call('{"account_id":"DEMO-999"}')])
        self.assertEqual(result.status, "not_found")

    def test_invalid_arguments_are_rejected(self):
        for payload in ("{invalid", "{}", '{"account_id":"123"}',
                        '{"account_id":"DEMO-001","amount":"1.00"}'):
            with self.subTest(payload=payload), self.assertRaises(ValidationError):
                self.answer([tool_call(payload)])

    def test_unexpected_tool_call_is_rejected(self):
        with self.assertRaises(ValueError):
            self.answer([tool_call("{}", name="transfer")])

    def test_missing_or_multiple_calls_are_rejected(self):
        for calls in (None, [tool_call("{}"), tool_call("{}")]):
            with self.subTest(calls=calls), self.assertRaises(ValueError):
                self.answer(calls)
