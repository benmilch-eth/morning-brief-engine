"""Pluggable input sources. Each returns a labeled text block the LLM will synthesize from.

Built-ins: text_file, json_file, shell, http_json, imap_email. Add your own by registering a
callable in SOURCE_TYPES that takes the source config dict and returns a string.
"""
from __future__ import annotations
import email, imaplib, json, subprocess, urllib.request
from datetime import datetime, timedelta
from email.header import decode_header, make_header


def _label(cfg, body):
    return f"## {cfg.get('label', cfg.get('type', 'source'))}\n{body}".strip()


def text_file(cfg):
    return _label(cfg, open(cfg["path"], encoding="utf-8").read())


def json_file(cfg):
    return _label(cfg, json.dumps(json.load(open(cfg["path"])), indent=2)[:cfg.get("max_chars", 8000)])


def shell(cfg):
    """Run any command and capture stdout — e.g. a board-export CLI."""
    out = subprocess.run(cfg["cmd"], shell=True, capture_output=True, text=True, timeout=cfg.get("timeout", 120))
    return _label(cfg, (out.stdout or out.stderr)[:cfg.get("max_chars", 8000)])


def http_json(cfg):
    req = urllib.request.Request(cfg["url"], headers=cfg.get("headers", {}))
    with urllib.request.urlopen(req, timeout=cfg.get("timeout", 30)) as r:
        return _label(cfg, json.dumps(json.loads(r.read()), indent=2)[:cfg.get("max_chars", 8000)])


def _hdr(v):
    try: return str(make_header(decode_header(v or "")))
    except Exception: return v or ""


def imap_email(cfg):
    """Summarize recent inbox headers via IMAP + app password (host/user/password/since_hours)."""
    m = imaplib.IMAP4_SSL(cfg.get("host", "imap.gmail.com"), cfg.get("port", 993))
    m.login(cfg["user"], cfg["password"])
    m.select(cfg.get("folder", "INBOX"), readonly=True)
    since = (datetime.utcnow() - timedelta(hours=cfg.get("since_hours", 24))).strftime("%d-%b-%Y")
    typ, data = m.search(None, f'(SINCE "{since}")')
    lines = []
    for mid in (data[0].split() if data and data[0] else [])[-cfg.get("max_items", 40):]:
        typ, d = m.fetch(mid, "(BODY.PEEK[HEADER.FIELDS (FROM SUBJECT DATE)])")
        msg = email.message_from_bytes(d[0][1])
        lines.append(f"- {_hdr(msg.get('From'))[:45]} | {_hdr(msg.get('Subject'))[:80]}")
    m.logout()
    return _label(cfg, "\n".join(lines) or "(no recent mail)")


SOURCE_TYPES = {
    "text_file": text_file, "json_file": json_file, "shell": shell,
    "http_json": http_json, "imap_email": imap_email,
}


def gather(sources):
    """sources: list of {type: ..., label: ..., ...}. Returns concatenated labeled blocks."""
    blocks = []
    for cfg in sources:
        fn = SOURCE_TYPES.get(cfg.get("type"))
        if not fn:
            blocks.append(_label(cfg, f"(unknown source type: {cfg.get('type')})")); continue
        try:
            blocks.append(fn(cfg))
        except Exception as e:
            blocks.append(_label(cfg, f"(source failed: {e})"))
    return "\n\n".join(blocks)
