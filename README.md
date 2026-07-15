# morning-brief-engine

Turn the tools you already live in into **one daily brief**. Pluggable sources → LLM synthesis
(**DeepSeek-first, Claude fallback**) → markdown, optional PDF. Standard library + PyYAML; the LLM
and PDF pieces are the only optional extras.

## What it does

Point it at your sources (an ADO board export, your inbox, a calendar file, any CLI or JSON API),
give it a prompt, and it hands you a synthesized brief every morning — the one thing, what's slipping,
what needs a reply, drafted status lines. The synthesis + judgment is the value; the connectors are
just plumbing.

```bash
cp examples/config.example.yml config.yml   # edit sources + prompt
cp .env.example .env                         # DEEPSEEK_API_KEY and/or ANTHROPIC_API_KEY
pip install -e .
brief --config config.yml            # prints the brief; writes brief.md
brief --config config.yml --pdf brief.pdf    # also render a PDF (needs weasyprint)
```

## Sources (pluggable)

Each source returns a labeled text block the model synthesizes from. Built-ins:

| type | pulls |
|---|---|
| `shell` | stdout of any command — e.g. `ado export` from [ado-toolkit](https://github.com/benmilch-eth/ado-toolkit) |
| `imap_email` | recent inbox headers (host / user / app-password / since_hours) |
| `json_file` / `text_file` | a local file |
| `http_json` | any JSON API (with headers) |

Add your own by registering a callable in `SOURCE_TYPES` — a function that takes the source config
dict and returns a string.

## LLM: DeepSeek-first, Claude fallback

`synth.synthesize()` tries DeepSeek, then falls back to Anthropic — so you get cheap-and-fast by
default and a resilient fallback for free. Set `DEEPSEEK_API_KEY`, `ANTHROPIC_API_KEY`, or both.

## Why it's built this way

- **Dependency-light** — stdlib HTTP for the LLM calls, so it drops into locked-down environments.
- **Config, not code** — sources, prompt, model, and output are all in `config.yml`; env vars expand.
- **Prompt-owned output** — the brief's shape lives in a markdown prompt template you control
  (`examples/prompt.example.md`), not hard-coded.

Pairs naturally with [ado-toolkit](https://github.com/benmilch-eth/ado-toolkit): export your board with
one, synthesize the brief with the other.

## License

MIT — see [LICENSE](LICENSE).
