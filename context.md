## Repo context — livekit-agents

This repository contains LiveKit Agents: a Python framework for building realtime, programmable participants (voice/text/video agents) that can see, hear, and interact using STT/LLM/TTS and LiveKit realtime APIs.

This file gives a compact orientation for contributors and maintainers.

---

## High-level purpose

- Provide a production-capable Python framework for building LLM-driven realtime agents.
- Integrations for STT, TTS, LLM providers, and a plugin system live in `livekit-plugins/`.
- Example agents and blueprints are in `examples/`.

## Top-level layout

- `livekit-agents/` — the main Python package (core runtime, agent/session/worker, ipc, llm/stt/tts adapters, utils, plugins runtime).
- `livekit-plugins/` — many provider-specific small packages/bridges (each plugin in its own subfolder).
- `examples/` — runnable example agents (voice agents, avatar agents, IVR samples, utilities). Good starting point for new users.
- `tests/` — unit and integration tests with fakes and fixtures used by CI and local runs.
- `pyproject.toml` (root) — project metadata and developer tooling.
- `README.md`, `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md` — docs and contribution guidance.

## Important files and directories (quick map)

- `examples/minimal_worker.py` — minimal entrypoint showing how an agent worker runs.
- `examples/voice_agents/` — many voice-focused agent examples (basic agent, push-to-talk, background audio, structured output).
- `livekit-agents/pyproject.toml` — package metadata for the core package (optional install targets).
- `livekit-agents/livekit/` — the in-repo package code; this is the heart of the framework.
- `tests/` — tests that exercise IPC, STT/TTS fallbacks, tokenization, and many integration points.

## Quick dev setup

Assumed: Python 3.10+ (check `pyproject.toml` for exact markers). Example steps:

1. Create and activate a virtualenv.
2. From the repository root, install editable dependencies:

   python -m pip install -e .[dev]

3. Install plugin dependencies only when needed (e.g., provider SDKs for examples).

Note: Some examples include their own `requirements.txt` (e.g., `examples/avatar_agents/audio_wave/requirements.txt`).

## Environment variables commonly required

- LIVEKIT_URL — URL of LiveKit server
- LIVEKIT_API_KEY, LIVEKIT_API_SECRET — credentials for LiveKit
- Provider keys used by examples/plugins, e.g. OPENAI_API_KEY, DEEPGRAM_API_KEY, ELEVEN_API_KEY, etc.

Many tests use fakes and do not require external keys.

## Running examples

- Run a simple console/dev entrypoint:

  python examples/minimal_worker.py console

- `python examples/<example>.py dev` often runs the example in development mode (hot reload, local server). Check the example's README.

## Running tests

- Run unit tests locally with pytest from repo root:

  pytest -q

- The test suite includes fakes for LLM, STT, TTS, and VAD. Some tests may use docker/docker-compose (see `tests/Dockerfile.tests` and `docker-compose.yml`).

## Common developer commands

- Formatting: use project's formatter (check pyproject for tools). Example:

  python -m pip install -e .[dev]

- Run linters / type checks: see `pyproject.toml` for configured tools (mypy/flake/ruff/black).

## Testing notes and quality gates

- Tests are designed to be hermetic where possible using `tests/fake_*` helpers.
- When adding integration tests that require cloud keys, gate them behind markers or CI secrets.

## Contribution & governance

- See `CONTRIBUTING.md` and `CODE_OF_CONDUCT.md` for PR, issue, and community guidelines.

## Maintainer tips

- Keep plugin dependencies out of the core package; add them in `livekit-plugins/*` or example `requirements.txt`.
- For changes to IPC or worker logic, run the relevant `tests/test_ipc.py` and `tests/test_aio.py` locally.

## Assumptions and open questions

- Assumes Python 3.10+ unless `pyproject.toml` says otherwise. Verify exact interpreter constraints before packaging.
- If you plan to publish incremental plugin packages, ensure each plugin's pyproject/setup is synchronized with the core package versioning policy.

---

If you want a shorter summary targeted at end users (quickstart) or a developer checklist (PR checklist, CI steps), tell me which one and I will add it as a follow-up.
