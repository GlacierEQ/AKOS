from __future__ import annotations

import hashlib
import json
import unittest
from pathlib import Path

from src.promotion_authority import (
    LOCAL_OPERATOR_SECRET,
    PromotionAuthority,
    verify_bound_grant,
)

ROOT = Path(__file__).resolve().parents[1]


class PromotionAuthTests(unittest.TestCase):
    def test_issue_verify_is_technical_binding_not_project_authority(self):
        a = PromotionAuthority(b"test-secret", ttl_s=60)
        g = a.issue("GlacierEQ/x", "abc", "def", now=1000.0)
        ok, reason = a.verify(g, now=1001.0)
        self.assertTrue(ok, reason)
        self.assertFalse(g.project_authority)

    def test_expired(self):
        a = PromotionAuthority(b"test-secret", ttl_s=10)
        g = a.issue("GlacierEQ/x", "abc", "def", now=1000.0)
        ok, reason = a.verify(g, now=2000.0)
        self.assertFalse(ok)
        self.assertEqual(reason, "GRANT_EXPIRED")

    def test_machine_placeholder_cannot_claim_auto_granted_authority(self):
        payload = json.loads((ROOT / "machine" / "promotion_authority.json").read_text())
        self.assertEqual(payload["status"], "UNBOUND_FIXTURE")
        self.assertFalse(payload["project_direction_authority"])
        self.assertFalse(payload["repository_lifecycle_authority"])
        self.assertFalse(payload["cross_repository_promotion_authority"])
        self.assertNotIn("hmac_grant", payload)

    def test_real_machine_grant_verifies_against_proof_receipt(self):
        grant_path = ROOT / "machine" / "promotion_authority.json"
        proof_path = ROOT / "machine" / "proof_receipt.json"
        if not proof_path.is_file():
            self.skipTest("bound proof receipt is not present")
        grant = json.loads(grant_path.read_text())
        if grant.get("status") == "UNBOUND_FIXTURE":
            self.skipTest("promotion proof token is intentionally unbound")
        proof = json.loads(proof_path.read_text())
        file_digest = hashlib.sha256(proof_path.read_bytes()).hexdigest()
        self.assertEqual(grant["proof_receipt_digest"], file_digest)
        self.assertEqual(grant["source_sha"], proof["source_sha"])
        ok, reason = verify_bound_grant(grant, proof_path, secret=LOCAL_OPERATOR_SECRET)
        self.assertTrue(ok, reason)


if __name__ == "__main__":
    unittest.main()
