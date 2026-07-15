from __future__ import annotations
import argparse, sys
from .engine import run
try:
    from dotenv import load_dotenv; load_dotenv()
except Exception:
    pass


def main(argv=None):
    ap = argparse.ArgumentParser(prog="brief", description="Generate a daily brief from configured sources.")
    ap.add_argument("--config", required=True, help="Path to config.yml")
    ap.add_argument("--pdf", default=None, help="Also render a PDF to this path (needs weasyprint).")
    ap.add_argument("--print", dest="print_only", action="store_true", help="Print to stdout only; write no files.")
    a = ap.parse_args(argv)
    try:
        brief, engine = run(a.config, pdf_out=a.pdf, print_only=a.print_only)
        sys.stderr.write(f"[brief] synthesized via {engine}\n")
        print(brief)
        return 0
    except Exception as e:
        print(f"error: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
