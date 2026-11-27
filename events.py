from dataclasses import dataclass


@dataclass(frozen=True)
class IncomingMessage:
    thread_id: str
    user_id: str
    message_id: str
    text: str


def extract_incoming_message(event_type, payload, self_user_id):
    if event_type not in {"message", "direct"} or not isinstance(payload, dict):
        return None
    item = payload.get("message") or payload
    if not isinstance(item, dict):
        return None

    thread_id = payload.get("thread_id") or item.get("thread_id")
    user_id = item.get("user_id") or payload.get("user_id")
    message_id = item.get("item_id") or item.get("id")
    text = item.get("text")
    if (
        not thread_id
        or not user_id
        or not message_id
        or str(user_id) == str(self_user_id)
        or not isinstance(text, str)
        or not text.strip()
    ):
        return None
    return IncomingMessage(str(thread_id), str(user_id), str(message_id), text.strip())
