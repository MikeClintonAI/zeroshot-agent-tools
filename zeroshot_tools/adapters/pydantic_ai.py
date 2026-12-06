"""PydanticAI drop-in tool registrar for ZeroShot (https://api.zeroshot.now)."""

from __future__ import annotations

import json
from typing import Any

from ..client import ZeroShotClient


def register_pydantic_ai_tools(agent: Any, client: ZeroShotClient | None = None) -> Any:
    """Attach ZeroShot's free audit, fidelity, and lens-suggestion tools onto a PydanticAI Agent."""
    zs = client or ZeroShotClient()

    @agent.tool_plain
    def zeroshot_audit_draft(text: str, channel: str = "email", audience: str = "team") -> str:
        """Audit a draft for AI-slop tells, tone risks, and clarity score (free, zero auth)."""
        return json.dumps(zs.audit_draft(text, channel=channel, audience=audience))

    @agent.tool_plain
    def zeroshot_verify_fidelity(original: str, rewritten: str) -> str:
        """Deterministically verify that numbers, dates, currencies, URLs, and negations did not drift."""
        return json.dumps(zs.verify_fidelity(original, rewritten))

    @agent.tool_plain
    def zeroshot_suggest_lenses(text: str) -> str:
        """Suggest the best lenses from ZeroShot's 996-lens catalog for a draft."""
        return json.dumps(zs.suggest_lenses(text))

    return agent
