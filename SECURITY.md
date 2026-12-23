# Security

kmap runs on your own computer and reads your own exports. Please report a security problem privately, not in a public issue: use **Report a vulnerability** on the repository's **Security** tab.

## Where your data goes

kmap sends text (and, for artwork, images) only to the raters you list in `raters`:

| Rater | Where the data goes |
|---|---|
| `anthropic:` | Anthropic's API |
| `openai:` | OpenAI's API, or whatever `OPENAI_BASE_URL` points to |
| `codex:` | OpenAI, through your own Codex CLI and ChatGPT account |
| `ollama:` | a model on your own machine; nothing leaves it |
| `mock:` | nowhere |

Everything else (records, caches in `work/`, the built page) stays on your disk. Nothing is uploaded anywhere else.

## The desktop app

`kmap.pyw` talks to its own window over `127.0.0.1` only. Every request needs a key made for that run, and requests that name another host are refused, so a web page you visit cannot read or change your map. It sends nothing to the internet.

## Known limits

- Your texts are passed to the rater models as data. A text that contains instructions could try to steer a model. The `codex` rater runs Codex in a read-only sandbox in an empty temporary folder to limit what it can do.
- The built page contains your data. With `show_excerpts` on, it also contains passages of your writing. Do not publish it.
