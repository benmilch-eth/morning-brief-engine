"""Orchestrate: load config -> gather sources -> synthesize -> write markdown/PDF."""
from __future__ import annotations
import os
from .sources import gather
from .synth import synthesize


def _expand(obj):
    if isinstance(obj, str):
        return os.path.expandvars(obj)
    if isinstance(obj, list):
        return [_expand(x) for x in obj]
    if isinstance(obj, dict):
        return {k: _expand(v) for k, v in obj.items()}
    return obj


def run(config_path, pdf_out=None, print_only=False):
    import yaml  # PyYAML
    cfg = _expand(yaml.safe_load(open(config_path, encoding="utf-8")) or {})

    sources_text = gather(cfg.get("sources", []))
    template = (open(cfg["prompt"], encoding="utf-8").read() if cfg.get("prompt")
               else "You are a chief-of-staff. Write a concise, scannable daily brief from the sources below.")
    prompt = f"{template}\n\n=== SOURCES ===\n{sources_text}\n=== END SOURCES ==="

    llm = cfg.get("llm", {})
    brief, engine = synthesize(
        prompt,
        deepseek_model=llm.get("deepseek_model", "deepseek-chat"),
        anthropic_model=llm.get("anthropic_model", "claude-haiku-4-5"),
        max_tokens=llm.get("max_tokens", 4000),
        temperature=llm.get("temperature", 0.4),
    )

    out = cfg.get("output", {})
    if not print_only:
        if out.get("markdown"):
            open(out["markdown"], "w", encoding="utf-8").write(brief)
        pdf = pdf_out or out.get("pdf")
        if pdf:
            from .render import to_pdf
            to_pdf(brief, pdf)
    return brief, engine
