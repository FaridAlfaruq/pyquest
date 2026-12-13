# Repository Agent Guidelines

This repository hosts educational Python games (multi-game architecture), starting with **PyQuest** under `games/pyquest/`.

## 1. Repository Layout

- `games/<game_id>/src/` — Game-specific source code (with `games/pyquest/src/` as the first game).
- `games/<game_id>/assets/raw/` — Original, unmodified visual assets.
- `games/<game_id>/assets/processed/` — Pipeline-processed assets ready for runtime use.
- `games/shared/` — Reusable cross-game modules (shared engine/validator/UI primitives).
- `tools/asset_pipeline/` — Scripts for inspecting, slicing, and validating assets against manifests.
- `docs/` — Architecture notes and templates, including `docs/asset_manifest_template.json`.
- `tests/` — Automated test suites covering engine, validators, and progression rules.

## 2. Scope & Priorities

Prioritize work strictly in this order:
1. **Python educational integrity**: Challenges must teach genuine Python concepts and prevent unearned progression.
2. **AST & runtime anti-bypass validation**: Enforce structural (AST) and behavioral (runtime) checks so solutions cannot be faked or bypassed.
3. **Pixel-art gameplay & UI**: Deliver crisp retro visuals and responsive interactions without compromising rules 1 or 2.

## 3. Asset Rules

- **Preserve originals**: Keep raw assets intact; never redraw, regenerate, or replace visual assets with emojis or text stand-ins.
- **Manifest tracking**: Every asset must be documented in a per-game manifest structured after `docs/asset_manifest_template.json`, recording:
  - **Dimensions**: `width_px`, `height_px`
  - **Grid**: `tile_width_px`, `tile_height_px`, `columns`, `rows`
  - **Transparency**: `has_alpha`, `transparent_color`
  - **Scaling**: `nearest-neighbor` (never smooth/bilinear scaling for pixel art)

## 4. Code & Testing Standards

- **Separation of concerns**: Keep **engine**, **validator**, and **UI** strictly decoupled so validators and game state can be tested headlessly without UI dependencies.
- **Required test coverage**: All validation and progression mechanics must include automated tests covering:
  - Valid solutions
  - Invalid / incorrect solutions
  - Syntax errors in user-submitted code
  - Loop and function bypass attempts (e.g., hardcoding expected output instead of using required constructs)
  - No double-XP or duplicate reward claims on repeated or replayed completions

## 5. Execution Boundaries

- **Confirm before deleting**: Never delete files or directories without explicit user approval.
- **Confirm major dependency changes**: Never add, upgrade, or remove major packages/dependencies without explicit user approval.
- **No unverified claims**: Never claim tests pass or behavior is verified unless the relevant test suite was actually executed after the final edit and observed passing.

## 6. Active Roadmap

- Before working on Level 3, AI 1, or AI 2, read `docs/pyquest_interactive_roadmap.md`. It is the shared plan for all agents (Claude Code, Antigravity, and others).
- Work on one roadmap task per session, in phase order. When done, tick its checkbox and add a row to the roadmap's Progress Log.
- Follow the roadmap's Guardrails: players are 10-14 years old, in-game text stays simple English, Live Cam is opt-in and local-only, and no feature may grant XP without a validator or allow double XP.
- Record any change to themes, NPCs, or mechanics in the roadmap's Decision Log.
