"""Zero-dependency HTTP & MCP Streamable HTTP (2026-07-28) client for ZeroShot."""

from __future__ import annotations

import base64
import json
import os
import re
import urllib.error
import urllib.request
import uuid
from typing import Any, Callable

DEFAULT_API_BASE = "https://api.zeroshot.now"
MCP_PROTOCOL_VERSION = "2026-07-28"


def _parse_mcp_response(raw: str, content_type: str = "") -> dict[str, Any]:
    trimmed = raw.strip()
    if (
        "text/event-stream" in content_type
        or trimmed.startswith("event:")
        or trimmed.startswith("data:")
    ):
        lines = [
            line[5:].strip()
            for line in trimmed.splitlines()
            if line.startswith("data:") and line[5:].strip()
        ]
        if not lines:
            raise ValueError(f"Empty SSE response from MCP endpoint: {trimmed[:200]}")
        return json.loads(lines[-1])
    return json.loads(trimmed)


class ZeroShotClient:
    """Stateless client calling ZeroShot MCP and REST endpoints at https://api.zeroshot.now."""

    def __init__(
        self,
        base_url: str | None = None,
        bearer_token: str | None = None,
        timeout: float = 20.0,
    ) -> None:
        self.base_url = (
            base_url or os.environ.get("ZEROSHOT_API_BASE") or DEFAULT_API_BASE
        ).rstrip("/")
        self.bearer_token = bearer_token or os.environ.get("ZEROSHOT_API_TOKEN")
        self.timeout = timeout
        self._rpc_id = 1

    def _headers(self, extra: dict[str, str] | None = None) -> dict[str, str]:
        headers = {
            "Content-Type": "application/json",
            "User-Agent": "zeroshot-agent-tools/1.0.0",
        }
        if self.bearer_token:
            headers["Authorization"] = f"Bearer {self.bearer_token}"
        if extra:
            headers.update(extra)
        return headers

    def call_mcp_tool(self, name: str, arguments: dict[str, Any]) -> dict[str, Any]:
        """Invoke a tool on https://api.zeroshot.now/mcp using MCP 2026-07-28 stateless envelope."""
        payload = json.dumps(
            {
                "jsonrpc": "2.0",
                "id": self._rpc_id,
                "method": "tools/call",
                "params": {
                    "name": name,
                    "arguments": arguments,
                    "_meta": {
                        "io.modelcontextprotocol/protocolVersion": MCP_PROTOCOL_VERSION,
                        "io.modelcontextprotocol/clientCapabilities": {},
                        "io.modelcontextprotocol/clientInfo": {
                            "name": "zeroshot-agent-tools",
                            "version": "1.0.0",
                        },
                    },
                },
            }
        ).encode("utf-8")
        self._rpc_id += 1

        req = urllib.request.Request(
            f"{self.base_url}/mcp",
            data=payload,
            method="POST",
            headers=self._headers(
                {
                    "Accept": "application/json, text/event-stream",
                    "MCP-Protocol-Version": MCP_PROTOCOL_VERSION,
                    "Mcp-Method": "tools/call",
                    "Mcp-Name": name,
                }
            ),
        )
        with urllib.request.urlopen(req, timeout=self.timeout) as resp:
            raw = resp.read().decode("utf-8")
            rpc = _parse_mcp_response(raw, resp.headers.get("Content-Type", ""))
            if rpc.get("error"):
                raise RuntimeError(f"ZeroShot MCP error: {rpc['error']}")
            result = rpc.get("result", {})
            if isinstance(result, dict) and "structuredContent" in result:
                return result["structuredContent"]
            content = result.get("content", []) if isinstance(result, dict) else []
            for item in content:
                if item.get("type") == "text" and item.get("text"):
                    try:
                        return json.loads(item["text"])
                    except json.JSONDecodeError:
                        return {"text": item["text"]}
            return result

    def audit_draft(
        self, text: str, channel: str | None = None, audience: str | None = None
    ) -> dict[str, Any]:
        """Free zero-auth AI-slop, tone-risk, and clarity audit."""
        args: dict[str, Any] = {"text": text}
        if channel:
            args["channel"] = channel
        if audience:
            args["audience"] = audience
        return self.call_mcp_tool("audit_draft", args)

    def verify_fidelity(self, original: str, rewritten: str) -> dict[str, Any]:
        """Free zero-auth deterministic fact-preservation diff."""
        return self.call_mcp_tool(
            "verify_fidelity", {"original": original, "rewritten": rewritten}
        )

    def suggest_lenses(self, text: str) -> dict[str, Any]:
        """Free zero-auth smart lens recommender."""
        return self.call_mcp_tool("suggest_lenses", {"text": text})

    def search_lenses(self, query: str, limit: int = 8) -> dict[str, Any]:
        """Free zero-auth semantic vector search across all 996 lenses."""
        return self.call_mcp_tool("search_lenses", {"query": query, "limit": limit})

    def transform_text(
        self,
        text: str,
        lens_id: str,
        x402_signer: Callable[[dict[str, Any]], str] | None = None,
        idempotency_key: str | None = None,
    ) -> dict[str, Any]:
        """Rewrite text via POST /v1/agent/transform (Bearer credits or x402 v2 USDC)."""
        key = idempotency_key or f"zs-{uuid.uuid4()}"
        body = json.dumps({"text": text, "lensId": lens_id}).encode("utf-8")
        req = urllib.request.Request(
            f"{self.base_url}/v1/agent/transform",
            data=body,
            method="POST",
            headers=self._headers({"Idempotency-Key": key}),
        )
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                return {
                    "status": resp.status,
                    "ok": True,
                    "data": json.loads(resp.read().decode("utf-8")),
                    "cost_usd": resp.headers.get("X-ZeroShot-Cost-Usd"),
                    "fidelity_passed": resp.headers.get("X-ZeroShot-Fidelity-Passed"),
                }
        except urllib.error.HTTPError as err:
            raw = err.read().decode("utf-8", errors="replace")
            if err.code == 402:
                header = err.headers.get("PAYMENT-REQUIRED")
                challenge = (
                    json.loads(base64.b64decode(header).decode("utf-8"))
                    if header
                    else json.loads(raw)
                )
                if x402_signer is None:
                    return {
                        "status": 402,
                        "ok": False,
                        "payment_required": challenge,
                        "idempotency_key": key,
                    }
                # Safety guard: validate EVERY present amount field (amount & maxAmountRequired),
                # bind each allowed network strictly to its canonical USDC asset contract, validate payTo,
                # and pass ONLY the single validated term to the signer.
                max_micros = int(os.environ.get("ZEROSHOT_MAX_PAYMENT_MICROS", "50000"))
                default_net_assets = {
                    "eip155:8453": "0x833589fcd6edb6e08f4c7c32d4f71b54bda02913",
                    "eip155:84532": "0x036cbd53842c5426634e7929541ec2318f3dcf7e",
                }
                allowed_nets = {
                    n.strip()
                    for n in os.environ.get("ZEROSHOT_ALLOWED_NETWORKS", "eip155:8453,eip155:84532").split(",")
                    if n.strip()
                }
                custom_assets_env = os.environ.get("ZEROSHOT_ALLOWED_ASSETS", "").strip()
                custom_allowed_assets = (
                    {a.strip().lower() for a in custom_assets_env.split(",") if a.strip()}
                    if custom_assets_env
                    else None
                )
                expected_pay_to = os.environ.get("ZEROSHOT_EXPECTED_PAYTO", "").strip().lower()
                accepts = challenge.get("accepts") if isinstance(challenge, dict) else None
                if not isinstance(accepts, list) or not accepts:
                    raise ValueError("x402 safety guard: challenge missing accepts[] terms")
                term = accepts[0]
                amount_candidates = [
                    str(v).strip()
                    for v in (term.get("amount"), term.get("maxAmountRequired"))
                    if v is not None and str(v).strip() != ""
                ]
                if not amount_candidates:
                    raise ValueError("x402 safety guard: payment term missing amount/maxAmountRequired")
                for cand in amount_candidates:
                    if not re.fullmatch(r"[0-9]+", cand):
                        raise ValueError(f"x402 safety guard: invalid non-integer amount {cand!r}")
                    amt = int(cand)
                    if amt <= 0 or amt > max_micros:
                        raise ValueError(f"x402 safety guard: requested amount {amt} exceeds max {max_micros} micro-units")
                net = term.get("network")
                if not net or net not in allowed_nets:
                    raise ValueError(f"x402 safety guard: missing or disallowed network {net!r}")
                asset = str(term.get("asset") or "").strip().lower()
                expected_asset = default_net_assets.get(net)
                asset_ok = (
                    asset in custom_allowed_assets
                    if custom_allowed_assets is not None
                    else bool(expected_asset and asset == expected_asset)
                )
                if not asset or not asset_ok:
                    raise ValueError(f"x402 safety guard: asset {asset!r} not allowed for network {net!r}")
                pay_to = str(term.get("payTo") or "").strip().lower()
                if not re.fullmatch(r"0x[0-9a-f]{40}", pay_to):
                    raise ValueError(f"x402 safety guard: invalid payTo address {pay_to!r}")
                if expected_pay_to and pay_to != expected_pay_to:
                    raise ValueError(f"x402 safety guard: payTo {pay_to} does not match expected {expected_pay_to}")
                validated_challenge = dict(challenge)
                validated_challenge["accepts"] = [term]
                signature = x402_signer(validated_challenge)
                retry = urllib.request.Request(
                    f"{self.base_url}/v1/agent/transform",
                    data=body,
                    method="POST",
                    headers=self._headers(
                        {"Idempotency-Key": key, "PAYMENT-SIGNATURE": signature}
                    ),
                )
                with urllib.request.urlopen(retry, timeout=self.timeout) as resp2:
                    return {
                        "status": resp2.status,
                        "ok": True,
                        "data": json.loads(resp2.read().decode("utf-8")),
                        "payment_response": resp2.headers.get("PAYMENT-RESPONSE"),
                        "cost_usd": resp2.headers.get("X-ZeroShot-Cost-Usd"),
                        "tx_hash": resp2.headers.get("X-ZeroShot-Tx-Hash"),
                        "fidelity_passed": resp2.headers.get("X-ZeroShot-Fidelity-Passed"),
                    }
            try:
                parsed = json.loads(raw)
            except json.JSONDecodeError:
                parsed = {"raw": raw}
            return {"status": err.code, "ok": False, "error": parsed}
