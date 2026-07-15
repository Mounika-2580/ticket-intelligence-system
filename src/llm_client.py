"""
Reusable LLM client with a SWITCHABLE backend.

Backends:
  - "ollama"     : local llama3.2, no key, offline (default). Uses 127.0.0.1.
  - "openrouter" : cloud models (e.g. NVIDIA Nemotron-550B). Needs OPENROUTER_API_KEY.
                   Sends prompts to OpenRouter's servers -> use with synthetic data only.

Select the backend with env var  TIS_LLM_BACKEND = ollama | openrouter
(or pass backend=... to generate()). Used by Phases 5-8.
"""
import json
import os
import re
import urllib.request


def _strip_reasoning(text: str) -> str:
    """Reasoning models (e.g. Nemotron) may wrap their thinking in <think>...</think>
    or similar tags. Remove those so only the final answer remains."""
    text = re.sub(r"<think>.*?</think>", "", text, flags=re.DOTALL | re.IGNORECASE)
    text = re.sub(r"<reasoning>.*?</reasoning>", "", text, flags=re.DOTALL | re.IGNORECASE)
    return text.strip()


def _load_dotenv():
    """Load KEY=VALUE lines from a project .env into os.environ (no dependency).
    Existing environment variables win (setdefault), so a shell export overrides
    the file. Looks for .env in the project root and next to this file."""
    here = os.path.dirname(os.path.abspath(__file__))
    for path in [os.path.join(here, "..", ".env"), os.path.join(here, ".env")]:
        if os.path.exists(path):
            for ln in open(path, encoding="utf-8"):
                ln = ln.strip()
                if not ln or ln.startswith("#") or "=" not in ln:
                    continue
                k, v = ln.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))
            break


_load_dotenv()

# ---- Ollama (local) ----
OLLAMA_URL = "http://127.0.0.1:11434/api/generate"
OLLAMA_MODEL = "llama3.2"

# ---- OpenRouter (cloud) ----
OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"
OPENROUTER_MODEL = os.environ.get("TIS_OPENROUTER_MODEL",
                                  "nvidia/nemotron-3-ultra-550b-a55b:free")

DEFAULT_BACKEND = os.environ.get("TIS_LLM_BACKEND", "ollama").lower()


def _gen_ollama(prompt, system, model, temperature, timeout, max_tokens):
    payload = {"model": model or OLLAMA_MODEL, "prompt": prompt, "stream": False,
               "keep_alive": "10m",
               "options": {"temperature": temperature, "num_predict": max_tokens}}
    if system:
        payload["system"] = system
    req = urllib.request.Request(OLLAMA_URL, data=json.dumps(payload).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return _strip_reasoning(json.loads(resp.read())["response"])


def _gen_openrouter(prompt, system, model, temperature, timeout, max_tokens):
    key = os.environ.get("OPENROUTER_API_KEY")
    if not key:
        raise RuntimeError("OPENROUTER_API_KEY not set. Set it as an environment "
                           "variable before using the openrouter backend.")
    messages = []
    if system:
        messages.append({"role": "system", "content": system})
    messages.append({"role": "user", "content": prompt})
    payload = {"model": model or OPENROUTER_MODEL, "messages": messages,
               "temperature": temperature, "max_tokens": max_tokens}
    req = urllib.request.Request(
        OPENROUTER_URL, data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json",
                 "Authorization": f"Bearer {key}",
                 "X-Title": "Ticket Intelligence System"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        data = json.loads(resp.read())
    return _strip_reasoning(data["choices"][0]["message"]["content"])


def generate(prompt: str, system: str | None = None, model: str | None = None,
             temperature: float = 0.2, timeout: int = 120, max_tokens: int = 400,
             backend: str | None = None) -> str:
    """Generate text from the selected backend. Same interface for both."""
    backend = (backend or DEFAULT_BACKEND).lower()
    if backend == "openrouter":
        return _gen_openrouter(prompt, system, model, temperature, timeout, max_tokens)
    return _gen_ollama(prompt, system, model, temperature, timeout, max_tokens)


def is_available(backend: str | None = None) -> bool:
    try:
        generate("ping", timeout=15, max_tokens=5, backend=backend)
        return True
    except Exception:
        return False


def active_backend() -> str:
    return DEFAULT_BACKEND


if __name__ == "__main__":
    print("Active backend:", active_backend())
    print("Available:", is_available())
    print(generate("In one sentence, what is a support ticket?"))
