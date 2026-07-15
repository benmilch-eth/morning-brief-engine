"""LLM synthesis — DeepSeek-first, Anthropic (Claude) fallback. Stdlib HTTP only."""
from __future__ import annotations
import json, os, urllib.request, urllib.error


def _post(url, headers, body, timeout=180):
    req = urllib.request.Request(url, data=json.dumps(body).encode(),
                                 headers={**headers, "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read())


def _deepseek(prompt, key, model, max_tokens, temperature):
    d = _post("https://api.deepseek.com/chat/completions",
              {"Authorization": "Bearer " + key},
              {"model": model, "messages": [{"role": "user", "content": prompt}],
               "max_tokens": max_tokens, "temperature": temperature})
    return d["choices"][0]["message"]["content"]


def _anthropic(prompt, key, model, max_tokens):
    d = _post("https://api.anthropic.com/v1/messages",
              {"x-api-key": key, "anthropic-version": "2023-06-01"},
              {"model": model, "max_tokens": max_tokens,
               "messages": [{"role": "user", "content": prompt}]})
    return d["content"][0]["text"]


def synthesize(prompt, *, deepseek_key=None, anthropic_key=None,
               deepseek_model="deepseek-chat", anthropic_model="claude-haiku-4-5",
               max_tokens=4000, temperature=0.4):
    """Try DeepSeek, fall back to Anthropic. Returns (text, engine_used)."""
    deepseek_key = deepseek_key or os.getenv("DEEPSEEK_API_KEY")
    anthropic_key = anthropic_key or os.getenv("ANTHROPIC_API_KEY")
    if deepseek_key:
        try:
            return _deepseek(prompt, deepseek_key, deepseek_model, max_tokens, temperature), "deepseek"
        except Exception as e:
            last = e
    if anthropic_key:
        return _anthropic(prompt, anthropic_key, anthropic_model, max_tokens), "anthropic"
    raise RuntimeError("No working LLM: set DEEPSEEK_API_KEY and/or ANTHROPIC_API_KEY "
                       + (f"(DeepSeek error: {last})" if deepseek_key else ""))
