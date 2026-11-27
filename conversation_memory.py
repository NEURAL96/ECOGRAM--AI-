import json
import os
import tempfile
from pathlib import Path


class ConversationMemory:
    def __init__(self, path, max_messages=16):
        self.path = Path(path)
        self.max_messages = max_messages
        self._conversations = {}
        if self.path.exists():
            try:
                data = json.loads(self.path.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError) as exc:
                raise RuntimeError(f"Could not load conversation memory: {self.path}") from exc
            if not isinstance(data, dict) or any(
                not isinstance(thread_id, str)
                or not isinstance(messages, list)
                or any(
                    not isinstance(message, dict)
                    or message.get("role") not in {"user", "assistant"}
                    or not isinstance(message.get("content"), str)
                    for message in messages
                )
                for thread_id, messages in data.items()
            ):
                raise RuntimeError(f"Conversation memory has an invalid format: {self.path}")
            self._conversations = {
                thread_id: messages[-self.max_messages:]
                for thread_id, messages in data.items()
            }

    def get_messages(self, thread_id):
        return list(self._conversations.get(str(thread_id), []))

    def append_turn(self, thread_id, user_message, assistant_message):
        thread_id = str(thread_id)
        messages = self._conversations.setdefault(thread_id, [])
        messages.extend(
            [
                {"role": "user", "content": user_message},
                {"role": "assistant", "content": assistant_message},
            ]
        )
        self._conversations[thread_id] = messages[-self.max_messages:]
        self._save()

    def _save(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        temp_path = None
        try:
            with tempfile.NamedTemporaryFile(
                "w",
                encoding="utf-8",
                dir=self.path.parent,
                delete=False,
            ) as temp_file:
                temp_path = Path(temp_file.name)
                json.dump(self._conversations, temp_file, ensure_ascii=False, indent=2)
            os.replace(temp_path, self.path)
        except OSError as exc:
            raise RuntimeError(f"Could not save conversation memory: {self.path}") from exc
        finally:
            if temp_path and temp_path.exists():
                temp_path.unlink()
