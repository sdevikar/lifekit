# Spec — llm-provider-config (delta)

## Purpose

Let LifeKit talk to a local Lemonade server, so the coach and the offline
pipeline can run on a model that is actually reachable here.

## ADDED Requirements

### Requirement: Lemonade provider

`lemonade` SHALL be an accepted provider. It MUST POST to
`<base_url>/chat/completions` using the same OpenAI-compatible payload as
OpenRouter and MUST NOT require an API key.

Base URL resolution: `LEMONADE_BASE_URL` env var, else
`http://127.0.0.1:13305/api/v1`.

Default model: `Ornith-1.5-9B-Loom`.

#### Scenario: Default Lemonade config
- **WHEN** the provider is `lemonade` and no model is given anywhere
- **THEN** the resolved model is `Ornith-1.5-9B-Loom` and the base URL is `http://127.0.0.1:13305/api/v1`

#### Scenario: Base URL override
- **WHEN** `LEMONADE_BASE_URL=http://127.0.0.1:9000/api/v1`
- **THEN** the provider sends its request to `http://127.0.0.1:9000/api/v1/chat/completions`

#### Scenario: No key needed
- **WHEN** the provider is `lemonade` and `OPENROUTER_API_KEY` is unset
- **THEN** config resolution succeeds and `api_key` is empty

#### Scenario: Streamed reply keeps only content
- **WHEN** the model streams `reasoning_content` deltas before `content` deltas
- **THEN** only `content` deltas reach the coach stream
