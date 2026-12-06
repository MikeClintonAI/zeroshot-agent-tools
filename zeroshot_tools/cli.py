"""Zero-dependency CLI entrypoint for `uvx --from git+https://github.com/MikeClintonAI/zeroshot-agent-tools`."""

from __future__ import annotations

import argparse
import json
import sys

from .client import ZeroShotClient


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="zeroshot-tools",
        description="ZeroShot AI-slop audit, fidelity verification, and 996-lens search CLI.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_audit = sub.add_parser("audit", help="Run free AI-slop & tone-risk audit on a draft")
    p_audit.add_argument("text")
    p_audit.add_argument("--channel", default=None)
    p_audit.add_argument("--audience", default=None)

    p_fid = sub.add_parser("fidelity", help="Deterministically verify rewrite fact preservation")
    p_fid.add_argument("original")
    p_fid.add_argument("rewritten")

    p_sug = sub.add_parser("suggest", help="Suggest top ZeroShot lenses for a draft")
    p_sug.add_argument("text")

    p_search = sub.add_parser("search", help="Semantic search across all 996 ZeroShot lenses")
    p_search.add_argument("query")
    p_search.add_argument("--limit", type=int, default=8)

    args = parser.parse_args(argv)
    client = ZeroShotClient()

    if args.command == "audit":
        out = client.audit_draft(args.text, channel=args.channel, audience=args.audience)
    elif args.command == "fidelity":
        out = client.verify_fidelity(args.original, args.rewritten)
    elif args.command == "suggest":
        out = client.suggest_lenses(args.text)
    elif args.command == "search":
        out = client.search_lenses(args.query, limit=args.limit)
    else:
        parser.print_help()
        return 2

    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
