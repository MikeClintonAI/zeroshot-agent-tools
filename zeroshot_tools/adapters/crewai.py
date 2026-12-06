"""CrewAI drop-in tools calling ZeroShot's live Edge API (https://api.zeroshot.now)."""

from __future__ import annotations

import json
from typing import Any

from ..client import ZeroShotClient


def get_crewai_tools(client: ZeroShotClient | None = None) -> list[Any]:
    """Return CrewAI BaseTool instances for outbound draft auditing and fact-fidelity verification."""
    try:
        from crewai.tools import BaseTool
    except ImportError as exc:
        raise ImportError(
            "Install crewai to use CrewAI adapters: pip install crewai"
        ) from exc

    zs = client or ZeroShotClient()

    class ZeroShotAuditTool(BaseTool):
        name: str = "zeroshot_audit_draft"
        description: str = (
            "Audit an outbound draft for AI-slop tells, passive-aggressive tone risks, and clarity score (free)."
        )

        def _run(self, text: str, channel: str = "email", audience: str = "customer") -> str:
            return json.dumps(zs.audit_draft(text, channel=channel, audience=audience))

    class ZeroShotFidelityTool(BaseTool):
        name: str = "zeroshot_verify_fidelity"
        description: str = (
            "Deterministically verify no numbers, prices, dates, URLs, or negations drifted in a rewrite (free)."
        )

        def _run(self, original: str, rewritten: str) -> str:
            return json.dumps(zs.verify_fidelity(original, rewritten))

    class ZeroShotSuggestTool(BaseTool):
        name: str = "zeroshot_suggest_lenses"
        description: str = "Pick the best ZeroShot writing lenses from the 996-lens catalog for a draft (free)."

        def _run(self, text: str) -> str:
            return json.dumps(zs.suggest_lenses(text))

    return [ZeroShotAuditTool(), ZeroShotFidelityTool(), ZeroShotSuggestTool()]
