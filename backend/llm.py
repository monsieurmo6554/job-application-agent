"""
One place for every model call the agents make.

The pipeline runs on Claude. Which model, and which experimental fixes are
switched on, comes from the per-run `config` dict in the workflow state, so the
evaluation suite can run several variants side by side. An empty config gives
the default behaviour the API serves.
"""

from __future__ import annotations

import json
import os
import re
from typing import Any

import anthropic

DEFAULT_MODEL = os.getenv("JAA_MODEL", "claude-haiku-5-5")

# Experiment switches. All off = the original pipeline design.
DEFAULT_CONFIG: dict[str, Any] = {
    "model": DEFAULT_MODEL,
    "grounded": False,     # generator must back each claim with a CV quote
    "rubric": False,       # matcher scores against an anchored rubric
    "fix_inputs": False,   # remove the 1,500/2,000-character input cuts
    "fix_parsing": False,  # tolerant JSON extraction + 2x token headroom
}

_client: anthropic.Anthropic | None = None


class TruncatedReply(Exception):
    """The model hit its token limit before finishing the reply."""


def token_budget(config: dict, base: int) -> int:
    """The fix_parsing experiment also gives replies 2x headroom against truncation."""
    return base * 2 if config["fix_parsing"] else base


def get_config(state: dict) -> dict[str, Any]:
    """Merge the run's config over the defaults."""
    return {**DEFAULT_CONFIG, **(state.get("config") or {})}


def _get_client() -> anthropic.Anthropic:
    global _client
    if _client is None:
        _client = anthropic.Anthropic()  # reads ANTHROPIC_API_KEY
    return _client


def chat(system: str, prompt: str, *, model: str, max_tokens: int) -> str:
    """
    Send one message and return the reply text.

    The original OpenAI version set temperature 0.3 (analyzer, matcher) and 0.7
    (generator). The current Claude Messages API has no sampling-temperature
    parameter, so run-to-run variation can only be reduced through the prompt
    (see the "rubric" experiment).
    """
    response = _get_client().messages.create(
        model=model,
        system=system,
        messages=[{"role": "user", "content": prompt}],
        max_tokens=max_tokens,
    )
    if response.stop_reason == "max_tokens":
        # The JSON is cut off and cannot parse. Say why, instead of a bare parse error.
        raise TruncatedReply(f"reply cut off at max_tokens={max_tokens}")
    return "".join(block.text for block in response.content if block.type == "text").strip()


def strip_fences(text: str) -> str:
    """The original parsing: drop a ```json fence if the reply starts with one."""
    text = text.strip()
    if text.startswith("```json"):
        return text[7:-3].strip()
    if text.startswith("```"):
        return text[3:-3].strip()
    return text


def parse_json(text: str, *, tolerant: bool) -> dict:
    """
    Parse a JSON object from a model reply.

    tolerant=False reproduces the original behaviour (fence-strip, then
    json.loads), which fails on any text around the JSON. tolerant=True finds
    the outermost {...} block first.
    """
    if not tolerant:
        return json.loads(strip_fences(text))
    match = re.search(r"\{.*\}", text, re.DOTALL)
    if not match:
        raise json.JSONDecodeError("no JSON object found", text, 0)
    return json.loads(match.group(0))


def record_failure(state: dict, agent: str, error: Exception) -> None:
    """Note a fallback so it can be counted instead of passing as a real result."""
    state.setdefault("failures", [])
    state["failures"] = [*state["failures"], f"{agent}: {type(error).__name__}: {error}"[:300]]
