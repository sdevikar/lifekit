# Proposal — lemonade-provider

## Why

The coach replies through `lifekit.llm`, which knows two backends: Ollama and
OpenRouter. Neither is reachable here: the local Ollama store is empty, gufo on
`:8081` is not listening, and OpenRouter costs money. The Lemonade server on
`127.0.0.1:13305` is up and already serves the model the coach should use.

The handoff (`handoff_roadmap-v1_20261213-2155.md`) names this as the blocker
for slice 6's only unproven behavior: a real coach reply.

## What Changes

- `lemonade` becomes a provider. Lemonade speaks the OpenAI chat-completions
  shape at `<baseURL>/chat/completions`, so it reuses the existing
  `urllib` transport instead of adding a dependency.
- Base URL is `LEMONADE_BASE_URL` (env), default
  `http://127.0.0.1:13305/api/v1` — the same endpoint OpenCode's own settings
  use.
- Lemonade needs no API key (any bearer works), so `OPENROUTER_API_KEY` stays
  the only key the app knows.
- Default model for `lemonade`: `Ornith-1.5-9B-Loom` (262k context, 4k output,
  streams `reasoning_content` before `content`; the transport already drops
  everything but `content`).
- The default provider and the config file stay as they are: the machine's
  `~/.lifekit/config.json` is the runtime switch.

## Impact

- `lifekit/llm/config.py` (`lemonade` in `SUPPORTED_PROVIDERS`, default model,
  `base_url` on `LLMConfig`), `lifekit/llm/openrouter_provider.py`
  (`base_url` parameter), new `lifekit/llm/lemonade_provider.py`,
  `lifekit/llm/__init__.py` (factory), `lifekit/config/__main__.py` (`view`
  shows the base URL), `AGENTS.md` and `.env.example`.
- No new dependency; no schema or data change.

## Done criterion

`uv run pytest tests/ -q` green apart from the known `test_split_dyl_pdf`
failure, and one real coach reply streamed from `Ornith-1.5-9B-Loom`.
