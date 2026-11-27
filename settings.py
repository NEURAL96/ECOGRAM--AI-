import json
import os
import tempfile
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import urlparse


BASE_DIR = Path(__file__).resolve().parent

_PROVIDERS = {
    "ollama": ("http://localhost:11434/v1", "llama3.2", False),
    "groq": ("https://api.groq.com/openai/v1", "llama-3.3-70b-versatile", True),
    "openai": ("https://api.openai.com/v1", "gpt-4o-mini", True),
    "xai": ("https://api.x.ai/v1", "grok-3-mini", True),
    "openai-compatible": ("", "", True),
}


def provider_defaults():
    return {
        name: {"base_url": url, "model": model, "requires_api_key": needs_key}
        for name, (url, model, needs_key) in _PROVIDERS.items()
    }


def load_dotenv(path=BASE_DIR / ".env"):
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip()
        if value.startswith('"'):
            try:
                value = json.loads(value)
            except json.JSONDecodeError as exc:
                raise ValueError(f"Invalid quoted value for {key} in .env") from exc
        elif value.startswith("'") and value.endswith("'"):
            value = value[1:-1]
        if key:
            os.environ.setdefault(key, value)


def validate_ai_settings(provider, model, base_url, api_key):
    provider = str(provider).strip().lower()
    if provider not in _PROVIDERS:
        raise ValueError("Choose a supported AI provider")

    default_url, default_model, needs_api_key = _PROVIDERS[provider]
    base_url = str(base_url).strip().rstrip("/") or default_url
    model = str(model).strip() or default_model
    api_key = str(api_key).strip()
    if any(
        ord(char) < 32 or ord(char) == 127
        for value in (model, base_url, api_key)
        for char in value
    ):
        raise ValueError("AI settings cannot contain control characters")
    if not base_url or not model:
        raise ValueError("Enter a model and API base URL for this provider")
    if needs_api_key and not api_key:
        raise ValueError("Enter an API key for the selected hosted provider")
    parsed_url = urlparse(base_url)
    if (
        parsed_url.scheme not in {"http", "https"}
        or not parsed_url.hostname
        or parsed_url.username
        or parsed_url.password
        or parsed_url.query
        or parsed_url.fragment
    ):
        raise ValueError("API base URL must be an absolute HTTP(S) URL")
    try:
        parsed_url.port
    except ValueError as exc:
        raise ValueError("API base URL contains an invalid port") from exc
    if parsed_url.scheme == "http" and parsed_url.hostname not in {
        "localhost",
        "127.0.0.1",
        "::1",
    }:
        raise ValueError("Use HTTPS for hosted AI endpoints; HTTP is allowed only on localhost")
    return {
        "ECOGRAM_AI_PROVIDER": provider,
        "ECOGRAM_AI_MODEL": model,
        "ECOGRAM_AI_BASE_URL": base_url,
        "ECOGRAM_AI_API_KEY": api_key,
    }


def _save_env_values(updates, path):
    path = Path(path)
    lines = path.read_text(encoding="utf-8").splitlines() if path.exists() else []
    saved = set()
    result = []
    for line in lines:
        key = line.split("=", 1)[0].strip() if "=" in line else ""
        if key in updates:
            result.append(f"{key}={json.dumps(updates[key], ensure_ascii=False)}")
            saved.add(key)
        else:
            result.append(line)
    result.extend(
        f"{key}={json.dumps(value, ensure_ascii=False)}"
        for key, value in updates.items()
        if key not in saved
    )

    path.parent.mkdir(parents=True, exist_ok=True)
    temp_path = None
    try:
        with tempfile.NamedTemporaryFile(
            "w",
            encoding="utf-8",
            dir=path.parent,
            delete=False,
        ) as temp_file:
            temp_path = Path(temp_file.name)
            temp_file.write("\n".join(result) + "\n")
        os.replace(temp_path, path)
    except OSError as exc:
        raise RuntimeError("Could not save AI settings to .env") from exc
    finally:
        if temp_path and temp_path.exists():
            temp_path.unlink()
    os.environ.update(updates)


def save_ai_settings(provider, model, base_url, api_key, path=BASE_DIR / ".env"):
    updates = validate_ai_settings(provider, model, base_url, api_key)
    _save_env_values(updates, path)
    return updates


def save_app_password(password, path=BASE_DIR / ".env"):
    if not isinstance(password, str) or len(password) < 8:
        raise ValueError("Application password must be at least 8 characters")
    if password == "change-this-password" or any(
        ord(char) < 32 or ord(char) == 127 for char in password
    ):
        raise ValueError("Choose a non-placeholder application password")
    _save_env_values({"ECOGRAM_APP_PASSWORD": password}, path)


@dataclass(frozen=True)
class Settings:
    provider: str
    model: str
    base_url: str
    api_key: str
    app_password: str
    session_file: Path
    memory_file: Path
    prompt_file: Path


def load_settings():
    load_dotenv()
    ai_settings = validate_ai_settings(
        os.getenv("ECOGRAM_AI_PROVIDER", "ollama"),
        os.getenv("ECOGRAM_AI_MODEL", ""),
        os.getenv("ECOGRAM_AI_BASE_URL", ""),
        os.getenv("ECOGRAM_AI_API_KEY", ""),
    )

    return Settings(
        provider=ai_settings["ECOGRAM_AI_PROVIDER"],
        model=ai_settings["ECOGRAM_AI_MODEL"],
        base_url=ai_settings["ECOGRAM_AI_BASE_URL"],
        api_key=ai_settings["ECOGRAM_AI_API_KEY"],
        app_password=os.getenv("ECOGRAM_APP_PASSWORD", ""),
        session_file=BASE_DIR / "instagram_session.json",
        memory_file=BASE_DIR / "data" / "conversations.json",
        prompt_file=BASE_DIR / "instructions" / "system_prompt.txt",
    )
