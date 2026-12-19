"""PixelPal - local Ollama AI bridge.

Talks to Ollama, the free program that runs AI models on this PC, over
plain web requests. No cloud, no paid APIs, no keys. If Ollama isn't
running, every call simply reports that instead of crashing.
"""
import requests

# Ollama listens here on the local machine (localhost = this PC).
OLLAMA = "http://localhost:11434"


def is_available() -> bool:
    """Check whether Ollama is running on this PC.

    Asks Ollama's short list-of-models page with a 3-second timeout - a
    quick question that won't make the app feel slow. Returns True only
    if Ollama answered normally.
    """
    try:
        return requests.get(OLLAMA + "/api/tags", timeout=3).status_code == 200
    except Exception:
        # Any problem (Ollama not installed, not started, no response)
        # just means "not available" - never crash the app.
        return False


def list_models():
    """Return a list of AI model names installed in Ollama,
    e.g. ['llama3.2:1b', 'gemma2:2b']. Empty list if Ollama is offline
    or has no models, so callers can fall back to the project default."""
    try:
        r = requests.get(OLLAMA + "/api/tags", timeout=5)
        if r.status_code != 200:
            return []
        # Each model comes back as a dict like {"name": "llama3.2:1b"};
        # .get("name", "") keeps things safe if a key is ever missing.
        return [m.get("name", "") for m in r.json().get("models", [])]
    except Exception:
        return []


def chat(model, messages, timeout=120):
    """Send a chat to Ollama.

    model = which model to ask (e.g. "llama3.2:1b").
    messages = [{"role":"user","content":"hi"}, {"role":"assistant","content":"hey"}]
    timeout = how many seconds to wait (AI on a small CPU model can be slow).

    Returns the assistant's text, or None if Ollama is offline or failed.
    """
    try:
        r = requests.post(
            OLLAMA + "/api/chat",
            # stream: False means "send me the whole answer at once"
            # instead of dripping it word by word.
            json={"model": model, "messages": messages, "stream": False},
            timeout=timeout,
        )
        if r.status_code != 200:
            return None
        # The answer lives in response JSON under message.content.
        # The .get(..., "") chain avoids errors if any part is missing.
        return r.json().get("message", {}).get("content", "")
    except Exception:
        return None
