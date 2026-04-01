# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

An SRE debugging agent built with the Anthropic Claude API. The agent investigates service incidents by calling tools (get metrics, check deploys, query logs) in an agentic loop, then produces an incident report.

## Commands

- **Run the agent:** `uv run python main.py`
- **Install dependencies:** `uv sync`
- **Type checking:** `uv run pyright`

## Architecture

The codebase follows a 3-file pattern for building a Claude tool-use agent:

- **`main.py`** — Agentic loop. Creates an Anthropic client, sends messages with tools, handles `tool_use`/`end_turn` stop reasons, and iterates until the model is done or hits max iterations. Entry point via `main()`.
- **`tool_schemas.py`** — Tool definitions (JSON schemas) passed to the Claude API. Description quality directly affects agent behavior.
- **`tools.py`** — Tool implementations. Currently uses mock data (no real service calls). The `execute_tool` function dispatches tool calls by name.
- **`agent.py`** — System prompt (`SYSTEM_PROMPT`) defining the agent's persona and instructions.

The flow: `main.py` imports `SYSTEM_PROMPT` from `agent.py` and `TOOL_SCHEMAS` from `tool_schemas.py`, runs the agentic loop, and calls `execute_tool` (from `tools.py`) when the model requests tool use.

## Key Details

- Python 3.12, managed with `uv`
- Uses `claude-haiku-4-5` model
- API key loaded from `.env` via `python-dotenv`
- Tools are mock/simulated — no real infrastructure calls
