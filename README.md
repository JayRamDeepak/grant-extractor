# grant-extractor

A CLI that extracts grant date, shares and vesting terms from pasted text using a local Ollama model and Pydantic.

## Setup

    uv sync
    ollama pull qwen3.5:4b   # needs Ollama 0.31.2 or later

## Usage

    uv run python cli.py "Asha was granted 1,200 RSUs on 15 Jan 2026."

## Tests (no API calls)

    uv run pytest

## Evaluation (runs locally)

    uv run python evaluate.py

20 hand-labelled, made-up samples. A record passes only if all five fields match.

| Prompt | Pass rate |
|---|---|
| Baseline (qwen3.5:4b) | TODO /20 |
| Final (qwen3.5:4b) | TODO /20 |
