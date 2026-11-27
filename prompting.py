from pathlib import Path


def build_messages(prompt_file, history, username, message):
    try:
        system_prompt = Path(prompt_file).read_text(encoding="utf-8").strip()
    except OSError as exc:
        raise RuntimeError(f"Could not read system prompt: {prompt_file}") from exc
    if not system_prompt:
        raise RuntimeError(f"System prompt is empty: {prompt_file}")
    return [
        {"role": "system", "content": system_prompt},
        *history,
        {
            "role": "user",
            "content": f"Message from @{username}:\n{message}",
        },
    ]
