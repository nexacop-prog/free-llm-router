import os, time, logging
from dataclasses import dataclass
from typing import Optional
import requests
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)


@dataclass
class Provider:
    name: str
    url: str
    headers: dict
    model: str
    rpm: int = 60
    daily_limit: Optional[int] = None


class LLMRouter:
    def __init__(self):
        self.providers = [
            Provider(
                name="groq",
                url="https://api.groq.com/openai/v1/chat/completions",
                headers={"Authorization": f"Bearer {os.getenv('GROQ_API_KEY', '')}"},
                model="llama-3.1-8b-instant",
                rpm=30,
            ),
            Provider(
                name="together",
                url="https://api.together.xyz/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {os.getenv('TOGETHER_API_KEY', '')}"
                },
                model="meta-llama/Llama-3.2-3B-Instruct-Turbo",
                rpm=3,
                daily_limit=1000,
            ),
            Provider(
                name="deepinfra",
                url="https://api.deepinfra.com/v1/openai/chat/completions",
                headers={
                    "Authorization": f"Bearer {os.getenv('DEEPINFRA_API_KEY', '')}"
                },
                model="meta-llama/Llama-3.1-8B-Instruct",
                rpm=60,
            ),
        ]
        self._request_counts: dict[str, list[float]] = {}

    def _is_rate_limited(self, provider: Provider) -> bool:
        now = time.time()
        if provider.name not in self._request_counts:
            self._request_counts[provider.name] = []
        self._request_counts[provider.name] = [
            t for t in self._request_counts[provider.name] if now - t < 60
        ]
        if len(self._request_counts[provider.name]) >= provider.rpm:
            return True
        self._request_counts[provider.name].append(now)
        return False

    def _call_provider(self, provider: Provider, messages: list[dict]) -> str:
        resp = requests.post(
            provider.url,
            headers=provider.headers,
            json={"model": provider.model, "messages": messages},
            timeout=30,
        )
        if resp.status_code == 429:
            raise Exception(f"Rate limited: {provider.name}")
        resp.raise_for_status()
        return resp.json()["choices"][0]["message"]["content"]

    def chat(self, prompt: str, system: str = None) -> dict:
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})

        errors = []
        for provider in self.providers:
            if (
                not provider.headers.get("Authorization", "")
                .strip()
                .startswith("Bearer ")
            ):
                continue
            if self._is_rate_limited(provider):
                logger.warning(f"Skipping {provider.name} - rate limited")
                continue
            try:
                content = self._call_provider(provider, messages)
                return {
                    "provider": provider.name,
                    "model": provider.model,
                    "content": content,
                }
            except Exception as e:
                logger.warning(f"{provider.name} failed: {e}")
                errors.append(f"{provider.name}: {e}")
                continue

        raise Exception(f"All providers failed: {'; '.join(errors)}")

    def health_check(self) -> dict:
        status = {}
        for p in self.providers:
            has_key = bool(
                p.headers.get("Authorization", "").strip().startswith("Bearer ")
            )
            status[p.name] = {
                "configured": has_key,
                "rate_limited": self._is_rate_limited(p) if has_key else None,
                "rpm_limit": p.rpm,
            }
        return status
