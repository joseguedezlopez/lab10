---
name: cloud-agent-starter
description: Use when a Cloud agent needs practical setup, execution, or testing guidance for this repository.
---

# Cloud Agent Starter Skill

Use this skill at the start of Cloud-agent work in this repository, and update it whenever you discover new setup, run, login, feature-flag, or testing knowledge.

## Current repository baseline

This repository currently contains only `README.md` and does not yet define an application package, service entrypoint, test runner, feature-flag system, or login workflow.

Before assuming how to run the project, confirm the current shape of the repo:

1. Inspect top-level files and manifests with `Glob`, `ReadFile`, or `rg`.
2. Check for newly added files such as `package.json`, `pyproject.toml`, `requirements.txt`, `Dockerfile`, `docker-compose.yml`, `.env.example`, or CI workflow files.
3. Follow any newer instructions in `AGENTS.md`, this skill, or adjacent runbooks before inventing commands.

## Repository and documentation area

Use this workflow for docs-only changes or when no executable code has been added yet:

1. Read `README.md` and the changed markdown files.
2. Verify formatting-sensitive changes with `git diff --check`.
3. If the change adds commands or environment variables, make sure the command names, file paths, and variable names match files that exist in the repo.
4. Commit and push docs changes after review; no app startup or UI recording is expected for docs-only work.

## Application runtime area

No runtime app exists yet. When an app entrypoint is added, update this section with the exact Cloud-agent flow:

1. Install dependencies from the repo manifest using the project package manager.
2. Start required local services using the repo-provided command, script, Docker Compose file, or documented mock service.
3. Start the app in a tmux-backed shell session so it remains available for manual testing.
4. Record the local URL, ports, required environment variables, and any health-check command.
5. Leave the app running after testing unless cleanup is required to continue.

## Login and seeded data area

No login flow or seeded test account exists yet. When authentication is introduced, document:

1. How a Cloud agent signs in locally, including test account source, magic-link handling, OAuth callback setup, or local bypass mode.
2. How to create or reset seed data.
3. Which credentials must come from user-provided secrets and which values are safe local mocks.
4. Screens or API calls that prove the agent is authenticated before feature testing.

## Feature flags and configuration area

No feature-flag system exists yet. When flags are added, document:

1. The source of truth for flags, such as env vars, a local config file, database rows, or a hosted flag service.
2. The safest Cloud-agent mock path, such as an `.env.local` value, local flag fixture, or test-only override.
3. The exact command or UI step that proves the intended flag state is active.
4. Any flags that must be reset after testing.

## Automated testing area

No automated test runner exists yet. When tests are added, document concrete commands by layer:

- Unit tests: exact command and any focused-test pattern.
- Integration tests: required local services, fixtures, and reset commands.
- End-to-end tests: app startup command, browser command, seed data, and expected artifacts.
- Lint/type checks: exact command and known environment limitations.

For now, use `git diff --check` as the baseline verification command for documentation-only changes.

## Manual UI testing area

No UI exists yet. When UI code is added, document:

1. How to start the UI locally in Cloud.
2. The route or page to open.
3. Required login, seed data, feature flags, and browser setup.
4. The minimum screenshot or screen-recording evidence that proves the changed behavior works.

## Updating this skill

When you discover a new testing trick or runbook detail:

1. Add it to the relevant codebase-area section in this file during the same change, if it helps future Cloud agents avoid rediscovery.
2. Prefer exact commands, file paths, ports, account setup, flag names, and expected outputs over prose.
3. Include known failure modes and the fastest verified fix.
4. Keep obsolete instructions out; replace stale commands instead of layering alternatives that no longer work.
