import asyncio
import hmac
import html
import json
import logging
import secrets
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from aiograpi import Client

from settings import BASE_DIR, provider_defaults, save_ai_settings, validate_ai_settings


logger = logging.getLogger(__name__)
_SETUP_PAGE = BASE_DIR / "setup.html"
_MAX_REQUEST_BYTES = 16 * 1024
_MAX_ATTEMPTS = 5


def _render_page(token, settings):
    template = _SETUP_PAGE.read_text(encoding="utf-8")
    labels = {
        "ollama": "Ollama (local)",
        "groq": "Groq",
        "openai": "OpenAI",
        "xai": "xAI",
        "openai-compatible": "OpenAI-compatible endpoint",
    }
    options = []
    for name, defaults in provider_defaults().items():
        selected = " selected" if name == settings.provider else ""
        options.append(
            '<option value="{name}" data-model="{model}" data-url="{url}" '
            'data-needs-key="{needs_key}"{selected}>{label}</option>'.format(
                name=html.escape(name, quote=True),
                model=html.escape(defaults["model"], quote=True),
                url=html.escape(defaults["base_url"], quote=True),
                needs_key=str(defaults["requires_api_key"]).lower(),
                selected=selected,
                label=html.escape(labels[name]),
            )
        )
    return (
        template.replace("{{CSRF_TOKEN}}", token)
        .replace("{{PROVIDER_OPTIONS}}", "\n".join(options))
        .replace("{{CURRENT_MODEL}}", html.escape(settings.model, quote=True))
        .replace("{{CURRENT_BASE_URL}}", html.escape(settings.base_url, quote=True))
    )


async def collect_setup(settings, timeout=600):
    token = secrets.token_urlsafe(32)
    completed = threading.Event()
    submission_lock = threading.Lock()
    result = {"success": False}
    attempts = {"count": 0}
    server = None
    server_thread = None

    class SetupHandler(BaseHTTPRequestHandler):
        server_version = "EchoGramSetup"

        def log_message(self, _format, *_args):
            return

        def _send_json(self, status_code, payload):
            body = json.dumps(payload).encode("utf-8")
            self.send_response(status_code)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.end_headers()
            self.wfile.write(body)

        def _send_page(self):
            body = _render_page(token, settings).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header(
                "Content-Security-Policy",
                "default-src 'self'; style-src 'unsafe-inline'; "
                "script-src 'unsafe-inline'; connect-src 'self'; "
                "form-action 'self'; frame-ancestors 'none'; base-uri 'none'",
            )
            self.end_headers()
            self.wfile.write(body)

        def _is_local_request(self):
            expected_host = f"127.0.0.1:{server.server_address[1]}"
            return (
                self.headers.get("Host") == expected_host
                and self.headers.get("Origin") == f"http://{expected_host}"
            )

        def do_GET(self):
            if self.path != "/":
                self._send_json(404, {"error": "Not found"})
                return
            self._send_page()

        def do_POST(self):
            if self.path != "/configure":
                self._send_json(404, {"error": "Not found"})
                return
            if not self._is_local_request() or not hmac.compare_digest(
                self.headers.get("X-EchoGram-Token", ""),
                token,
            ):
                self._send_json(403, {"error": "This local setup request was rejected."})
                return
            if self.headers.get("Content-Type", "").split(";", 1)[0] != "application/json":
                self._send_json(415, {"error": "Expected a JSON setup request."})
                return
            try:
                body_size = int(self.headers.get("Content-Length", "0"))
            except ValueError:
                self._send_json(400, {"error": "Invalid request length."})
                return
            if body_size <= 0 or body_size > _MAX_REQUEST_BYTES:
                self._send_json(413, {"error": "Setup request is too large or empty."})
                return

            with submission_lock:
                if completed.is_set():
                    self._send_json(409, {"error": "Setup is already complete."})
                    return
                attempts["count"] += 1
                if attempts["count"] > _MAX_ATTEMPTS:
                    result["error"] = "Too many setup attempts. Restart EchoGram to try again."
                    self._send_json(429, {"error": result["error"]})
                    completed.set()
                    return
                try:
                    payload = json.loads(self.rfile.read(body_size))
                except (json.JSONDecodeError, UnicodeDecodeError):
                    self._send_json(400, {"error": "Invalid setup data."})
                    return
                if not isinstance(payload, dict) or any(
                    not isinstance(payload.get(key), str)
                    for key in ("session_id", "provider", "model", "base_url", "api_key")
                ):
                    self._send_json(400, {"error": "Complete all setup fields and try again."})
                    return

                session_id = payload["session_id"].strip()
                if len(session_id) < 30:
                    self._send_json(400, {"error": "The SessionID looks incomplete."})
                    return
                try:
                    ai_settings = validate_ai_settings(
                        payload["provider"],
                        payload["model"],
                        payload["base_url"],
                        payload["api_key"],
                    )
                except ValueError as exc:
                    self._send_json(400, {"error": str(exc)})
                    return

                try:
                    client = Client()

                    async def verify_session():
                        await client.login_by_sessionid(session_id)
                        await client.account_info()

                    asyncio.run(verify_session())
                    save_ai_settings(
                        ai_settings["ECOGRAM_AI_PROVIDER"],
                        ai_settings["ECOGRAM_AI_MODEL"],
                        ai_settings["ECOGRAM_AI_BASE_URL"],
                        ai_settings["ECOGRAM_AI_API_KEY"],
                    )
                    client.dump_settings(str(settings.session_file))
                except Exception as exc:
                    logger.warning("Local setup failed (%s)", type(exc).__name__)
                    self._send_json(
                        400,
                        {"error": "Instagram verification or local save failed. Check the SessionID and retry."},
                    )
                    return

                result["success"] = True
                self._send_json(200, {"ok": True})
                completed.set()

    try:
        _render_page(token, settings)
        server = ThreadingHTTPServer(("127.0.0.1", 0), SetupHandler)
        server.daemon_threads = True
        server_thread = threading.Thread(target=server.serve_forever, daemon=True)
        server_thread.start()
        address = f"http://127.0.0.1:{server.server_address[1]}/"
        print(f" EchoGram setup page: {address}")
        if not webbrowser.open(address):
            print(" Open the setup URL above in your browser.")
        if not await asyncio.to_thread(completed.wait, timeout):
            print(" Setup timed out.")
            return False
        if result.get("error"):
            print(result["error"])
        return result["success"]
    finally:
        if server is not None:
            server.shutdown()
            server.server_close()
            if server_thread is not None:
                await asyncio.to_thread(server_thread.join, 5)
