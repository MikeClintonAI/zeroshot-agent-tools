"""OpenAI Agents SDK drop-in tools calling https://api.zeroshot.now."""

from __future__ import annotations

import json
from typing import Any

from ..client import ZeroShotClient


def get_openai_agent_tools(client: ZeroShotClient | None = None) -> list[Any]:
    """Return OpenAI Agents SDK `function_tool`-decorated callables."""
    try:
        from agents import function_tool
    except ImportError as exc:
        raise ImportError(
            "Install openai-agents to use OpenAI Agents SDK adapters: pip install openai-agents"
        ) from exc

    zs = client or ZeroShotClient()

    @function_tool
    def zeroshot_audit_draft(text: str, channel: str = "email", audience: str = "team") -> str:
        """Audit a draft for AI slop, passive-aggressive tone risks, and clarity (free)."""
        return json.dumps(zs.audit_draft(text, channel=channel, audience=audience))

    @function_tool
    def zeroshot_verify_fidelity(original: str, rewritten: str) -> str:
        """Verify that numbers, currencies, dates, URLs, and negations survived a rewrite intact (free)."""
        return json.dumps(zs.verify_fidelity(original, rewritten))

    @function_tool
    def zeroshot_suggest_lenses(text: str) -> str:
        """Recommend the best ZeroShot writing lenses for a draft (free)."""
        return json.dumps(zs.suggest_lenses(text))

    return [zeroshot_audit_draft, zeroshot_verify_fidelity, zeroshot_suggest_lenses]
