"""LlamaIndex drop-in FunctionTool adapters for ZeroShot (https://api.zeroshot.now)."""

from __future__ import annotations

import json
from typing import Any

from ..client import ZeroShotClient


def get_llamaindex_tools(client: ZeroShotClient | None = None) -> list[Any]:
    """Return LlamaIndex FunctionTool instances wired to https://api.zeroshot.now/mcp."""
    try:
        from llama_index.core.tools import FunctionTool
    except ImportError as exc:
        raise ImportError(
            "Install llama-index-core to use LlamaIndex adapters: pip install llama-index-core"
        ) from exc

    zs = client or ZeroShotClient()

    def zeroshot_audit_draft(text: str, channel: str = "email", audience: str = "team") -> str:
        """Audit a draft for AI slop, passive-aggressive tone risks, and clarity (free)."""
        return json.dumps(zs.audit_draft(text, channel=channel, audience=audience))

    def zeroshot_verify_fidelity(original: str, rewritten: str) -> str:
        """Verify that numbers, currencies, dates, URLs, and negations survived a rewrite intact (free)."""
        return json.dumps(zs.verify_fidelity(original, rewritten))

    def zeroshot_suggest_lenses(text: str) -> str:
        """Suggest top lenses from ZeroShot's 996-lens catalog for a draft (free)."""
        return json.dumps(zs.suggest_lenses(text))

    return [
        FunctionTool.from_defaults(fn=zeroshot_audit_draft),
        FunctionTool.from_defaults(fn=zeroshot_verify_fidelity),
        FunctionTool.from_defaults(fn=zeroshot_suggest_lenses),
    ]
