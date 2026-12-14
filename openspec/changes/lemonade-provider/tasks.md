# Tasks — lemonade-provider

## 1. Provider

- [x] 1.1 Add `lemonade` to `SUPPORTED_PROVIDERS`, its default model
  `Ornith-1.5-9B-Loom`, and `base_url` (env `LEMONADE_BASE_URL`, default
  `http://127.0.0.1:13305/api/v1`) to `lifekit/llm/config.py`; verify the
  resolution tests pass.
- [x] 1.2 Add the `base_url` parameter to `OpenRouterProvider` and
  `LemonadeProvider` in `lifekit/llm/lemonade_provider.py`; wire the factory.
  Verify the mocked-transport test asserts the Lemonade URL and the response
  parse.
- [x] 1.3 Show `base_url` in `lifekit config view` when set.

## 2. Runtime

- [x] 2.1 `lifekit config set provider lemonade` and
  `set model Ornith-1.5-9B-Loom`; verify `lifekit config view` reports them.
- [x] 2.2 One real reply streamed in 10.6s: `comments.add_comment` +
  `coach.build_messages` + `comments.stream_reply` on a copy of the live DB,
  card "Reframing as a core designer mindset". The feed itself was not
  restarted for this check.

## 3. Docs

- [x] 3.1 Update `AGENTS.md` (provider line) and `.env.example`
  (`LEMONADE_BASE_URL`).
