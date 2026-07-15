"""Optional markdown -> PDF via weasyprint (only imported if you ask for a PDF)."""
from __future__ import annotations
import re, html

_CSS = ("body{font-family:Georgia,serif;max-width:760px;margin:0 auto;padding:28px 36px;"
        "color:#1a1a1a;line-height:1.4;font-size:12px}h1{color:#1E2761;font-size:22px}"
        "h2{color:#1E2761;font-size:15px;border-bottom:1px solid #ccc;padding-bottom:3px;margin-top:18px}"
        "li{margin-bottom:3px}a{color:#2563C9}")


def _md_to_html(md):
    out, in_ul = [], False
    for ln in md.split("\n"):
        t = html.escape(ln.rstrip())
        t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
        if t.startswith("## "): out.append(("</ul>" if in_ul else "") + f"<h2>{t[3:]}</h2>"); in_ul = False
        elif t.startswith("# "): out.append(("</ul>" if in_ul else "") + f"<h1>{t[2:]}</h1>"); in_ul = False
        elif t.lstrip().startswith(("- ", "* ")):
            if not in_ul: out.append("<ul>"); in_ul = True
            out.append(f"<li>{t.lstrip()[2:]}</li>")
        else:
            if in_ul: out.append("</ul>"); in_ul = False
            if t.strip(): out.append(f"<p>{t}</p>")
    if in_ul: out.append("</ul>")
    return f"<!doctype html><html><head><meta charset='utf-8'><style>{_CSS}</style></head><body>{''.join(out)}</body></html>"


def to_pdf(markdown, out_path):
    import weasyprint  # optional dependency
    weasyprint.HTML(string=_md_to_html(markdown)).write_pdf(out_path)
    return out_path
