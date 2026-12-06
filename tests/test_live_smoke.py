"""Live smoke tests for zeroshot_tools client and CLI."""

from __future__ import annotations

import unittest

from zeroshot_tools import ZeroShotClient


class ZeroShotToolsLiveTest(unittest.TestCase):
    def setUp(self) -> None:
        self.client = ZeroShotClient()

    def test_audit_draft_catches_slop(self) -> None:
        res = self.client.audit_draft(
            "I hope this email finds you well! Let's delve into synergy on Friday for $9,000.",
            channel="email",
            audience="executive",
        )
        self.assertGreater(res["slopScore"], 0)
        self.assertTrue(res["worthRewriting"])

    def test_verify_fidelity_catches_drift(self) -> None:
        res = self.client.verify_fidelity(
            "We will not approve $9,000 before Friday.",
            "We will approve $8,000 on Thursday.",
        )
        self.assertFalse(res["passed"])
        self.assertTrue(res["negationWarning"])

    def test_suggest_and_search_lenses(self) -> None:
        sug = self.client.suggest_lenses("idk tell bob we cant do friday")
        self.assertGreater(len(sug["suggestions"]), 0)
        search = self.client.search_lenses("pull request description", limit=3)
        self.assertIsInstance(search, dict)


if __name__ == "__main__":
    unittest.main()
