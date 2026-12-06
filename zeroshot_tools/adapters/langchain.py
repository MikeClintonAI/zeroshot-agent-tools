"""LangChain drop-in tools calling ZeroShot's live Edge API (https://api.zeroshot.now)."""

from __future__ import annotations

import json
from typing import Any

from ..client import ZeroShotClient


def get_langchain_tools(client: ZeroShotClient | None = None) -> list[Any]:
    """Return LangChain StructuredTool instances for audit_draft, verify_fidelity, suggest_lenses, and transform_text."""
    try:
        from langchain_core.tools import StructuredTool
    except ImportError as exc:
        raise ImportError(
            "Install langchain-core to use LangChain adapters: pip install langchain-core"
        ) from exc

    zs = client or ZeroShotClient()

    def _audit(text: str, channel: str = "email", audience: str = "team") -> str:
        return json.dumps(zs.audit_draft(text, channel=channel, audience=audience))

    def _fidelity(original: str, rewritten: str) -> str:
        return json.dumps(zs.verify_fidelity(original, rewritten))

    def _suggest(text: str) -> str:
        return json.dumps(zs.suggest_lenses(text))

    def _transform(text: str, lens_id: str = "polish") -> str:
        return json.dumps(zs.transform_text(text, lens_id))

    return [
        StructuredTool.from_function(
            func=_audit,
            name="zeroshot_audit_draft",
            description="Free AI-slop, tone-risk, and clarity audit with ZeroShot lens recommendations.",
        ),
        StructuredTool.from_function(
            func=_fidelity,
            name="zeroshot_verify_fidelity",
            description="Free deterministic fact-preservation diff checking numbers, dates, currencies, URLs, and negations.",
        ),
        StructuredTool.from_function(
            func=_suggest,
            name="zeroshot_suggest_lenses",
            description="Free smart lens recommender across 996 ZeroShot writing lenses.",
        ),
        StructuredTool.from_function(
            func=_transform,
            name="zeroshot_transform_text",
            description="Rewrite text through a named ZeroShot lens (Bearer credits or x402 USDC; $0 on fidelity failure).",
        ),
    ]
