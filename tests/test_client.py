# Copyright © Spyder Project Contributors
# Licensed under the terms of the MIT License

"""Exercise the completion chain without starting Spyder or contacting a model."""

import json
from unittest import TestCase
from unittest.mock import patch

from langchain_core.runnables import RunnableLambda

from langchain_provider.client import LangchainClient


class TestCompletions(TestCase):
    def setUp(self):
        self.client = LangchainClient(None, "Complete the code", "model", "")
        self.errors = []
        self.client.sig_client_error.connect(self.errors.append)
        model = RunnableLambda(lambda prompt: self.reply)
        with patch("langchain_provider.client.ChatOpenAI", return_value=model):
            with patch.object(self.client.thread, "start"):
                self.client.start()

    def test_invalid_replies(self):
        for reply in (
            "I cannot complete this code.",
            "{}",
            '{"suggestions": null}',
            '{"suggestions": "print(a)"}',
            '{"suggestions": ["print(a)", 42]}',
        ):
            with self.subTest(reply=reply):
                self.errors.clear()
                self.reply = reply
                result = self.client.request_completions("pri")
                self.assertEqual(result, {"suggestions": []})
                self.assertEqual(self.errors, ["No suggestions available"])

    def test_valid_replies(self):
        for suggestions in ([], ["print(b)", "print(a)"]):
            with self.subTest(suggestions=suggestions):
                expected = {"suggestions": suggestions}
                self.reply = json.dumps(expected)
                self.assertEqual(self.client.request_completions("pri"), expected)
                self.assertEqual(self.errors, [])
