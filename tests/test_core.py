import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

from ai_provider import AIProvider
from conversation_memory import ConversationMemory
from events import extract_incoming_message
from prompting import build_messages
from settings import validate_ai_settings


class ConversationMemoryTests(unittest.TestCase):
    def test_persists_recent_turns_per_thread(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "memory.json"
            memory = ConversationMemory(path, max_messages=2)
            memory.append_turn("thread-a", "one", "reply one")
            memory.append_turn("thread-a", "two", "reply two")
            memory.append_turn("thread-b", "other", "other reply")

            restored = ConversationMemory(path, max_messages=2)
            self.assertEqual(
                restored.get_messages("thread-a"),
                [
                    {"role": "user", "content": "two"},
                    {"role": "assistant", "content": "reply two"},
                ],
            )
            self.assertEqual(len(restored.get_messages("thread-b")), 2)

    def test_does_not_overwrite_malformed_memory(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "memory.json"
            path.write_text("{", encoding="utf-8")
            with self.assertRaises(RuntimeError):
                ConversationMemory(path)
            self.assertEqual(path.read_text(encoding="utf-8"), "{")


class EventTests(unittest.TestCase):
    def test_extracts_text_dm_and_rejects_non_dm_or_self_messages(self):
        payload = {
            "thread_id": "thread-1",
            "message": {"item_id": "message-1", "user_id": "sender-1", "text": "Hi"},
        }
        self.assertEqual(
            extract_incoming_message("message", payload, "owner").text,
            "Hi",
        )
        self.assertEqual(
            extract_incoming_message("direct", payload, "owner").thread_id,
            "thread-1",
        )
        self.assertIsNone(extract_incoming_message("activity", payload, "owner"))
        self.assertIsNone(extract_incoming_message("message", payload, "sender-1"))


class PromptTests(unittest.TestCase):
    def test_prompt_uses_system_instructions_and_history(self):
        with tempfile.TemporaryDirectory() as directory:
            prompt = Path(directory) / "prompt.txt"
            prompt.write_text("Be concise.", encoding="utf-8")
            messages = build_messages(
                prompt,
                [{"role": "user", "content": "Earlier"}],
                "sender",
                "Hello",
            )
            self.assertEqual(messages[0], {"role": "system", "content": "Be concise."})
            self.assertEqual(messages[1]["content"], "Earlier")
            self.assertIn("Hello", messages[2]["content"])


class ProviderTests(unittest.TestCase):
    def test_requires_valid_chat_completion_shape(self):
        provider = AIProvider(
            SimpleNamespace(
                base_url="http://localhost:11434/v1",
                provider="ollama",
                model="llama3.2",
                api_key="",
            )
        )
        self.assertEqual(
            provider._extract_reply({"choices": [{"message": {"content": " hello "}}]}),
            "hello",
        )
        with self.assertRaises(RuntimeError):
            provider._extract_reply({"choices": []})


class AISettingsTests(unittest.TestCase):
    def test_local_provider_needs_no_key_and_hosted_provider_does(self):
        local = validate_ai_settings("ollama", "", "", "")
        self.assertEqual(local["ECOGRAM_AI_MODEL"], "llama3.2")
        with self.assertRaises(ValueError):
            validate_ai_settings("groq", "", "", "")

    def test_rejects_plain_http_remote_endpoint(self):
        with self.assertRaises(ValueError):
            validate_ai_settings(
                "openai-compatible",
                "model",
                "http://example.com/v1",
                "key",
            )


if __name__ == "__main__":
    unittest.main()
