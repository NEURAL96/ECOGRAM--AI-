import requests


class AIProvider:
    def __init__(self, settings):
        self.settings = settings

    def generate_reply(self, messages):
        endpoint = self.settings.base_url
        if not endpoint.endswith("/chat/completions"):
            endpoint += "/chat/completions"
        headers = {"Content-Type": "application/json"}
        if self.settings.api_key:
            headers["Authorization"] = f"Bearer {self.settings.api_key}"

        try:
            response = requests.post(
                endpoint,
                headers=headers,
                json={
                    "model": self.settings.model,
                    "messages": messages,
                    "temperature": 0.7,
                    "max_tokens": 180,
                },
                timeout=45,
            )
        except requests.RequestException as exc:
            raise RuntimeError(
                f"Could not reach the configured {self.settings.provider} AI endpoint"
            ) from exc

        if response.status_code != 200:
            raise RuntimeError(
                f"{self.settings.provider} AI returned HTTP {response.status_code}"
            )
        try:
            payload = response.json()
        except ValueError as exc:
            raise RuntimeError("AI provider returned invalid JSON") from exc
        return self._extract_reply(payload)

    @staticmethod
    def _extract_reply(payload):
        try:
            reply = payload["choices"][0]["message"]["content"].strip()
        except (KeyError, IndexError, TypeError, AttributeError) as exc:
            raise RuntimeError("AI provider returned an invalid chat completion") from exc
        if not reply:
            raise RuntimeError("AI provider returned an empty reply")
        return reply
