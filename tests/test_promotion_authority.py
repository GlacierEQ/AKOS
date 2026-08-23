from __future__ import annotations

import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from src.promotion_authority import PromotionAuthority, verify_bound_grant


class PromotionAuthTests(unittest.TestCase):
    def _issue(self, authority: PromotionAuthority, *, now: float = 1000.0):
        return authority.issue(
            "GlacierEQ/x",
            "abc",
            "def",
            claim_id="claim-1",
            from_state="OBSERVED",
            to_state="VERIFIED",
            scope="unit-test proposition only",
            now=now,
        )

    def test_issue_verify_scope_bound_epistemic_grant(self):
        authority = PromotionAuthority(b"test-secret", ttl_s=60)
        grant = self._issue(authority)
        ok, reason = authority.verify(grant, now=1001.0)
        self.assertTrue(ok, reason)
        self.assertEqual(grant.from_state, "OBSERVED")
        self.assertEqual(grant.to_state, "VERIFIED")
        self.assertEqual(grant.scope, "unit-test proposition only")

    def test_expired(self):
        authority = PromotionAuthority(b"test-secret", ttl_s=10)
        grant = self._issue(authority)
        ok, reason = authority.verify(grant, now=2000.0)
        self.assertFalse(ok)
        self.assertEqual(reason, "GRANT_EXPIRED")

    def test_unknown_epistemic_state_is_rejected(self):
        authority = PromotionAuthority(b"test-secret", ttl_s=60)
        with self.assertRaises(ValueError):
            authority.issue(
                "GlacierEQ/x",
                "abc",
                "def",
                claim_id="claim-1",
                from_state="MAGIC",
                to_state="VERIFIED",
                scope="unit-test proposition only",
                now=1000.0,
            )

    def test_verifier_requires_external_secret(self):
        with tempfile.TemporaryDirectory() as tmp:
            proof_path = Path(tmp) / "proof.json"
            proof_path.write_text(json.dumps({"source_sha": "abc"}), encoding="utf-8")
            ok, reason = verify_bound_grant({}, proof_path, secret=None)
            self.assertFalse(ok)
            self.assertEqual(reason, "SECRET_REQUIRED")

    def test_bound_grant_verifies_exact_receipt_scope(self):
        secret = b"external-test-secret"
        with tempfile.TemporaryDirectory() as tmp:
            proof_path = Path(tmp) / "proof.json"
            proof_path.write_text(json.dumps({"source_sha": "abc"}), encoding="utf-8")
            proof_digest = hashlib.sha256(proof_path.read_bytes()).hexdigest()
            authority = PromotionAuthority(secret, ttl_s=60)
            grant = authority.issue(
                "GlacierEQ/x",
                "abc",
                proof_digest,
                claim_id="claim-1",
                from_state="OBSERVED",
                to_state="VERIFIED",
                scope="exact proof receipt proposition",
                now=1000.0,
            )
            ok, reason = verify_bound_grant(
                grant.__dict__,
                proof_path,
                secret=secret,
                now=1001.0,
            )
            self.assertTrue(ok, reason)

    def test_machine_state_has_no_auto_grant(self):
        state_path = Path(__file__).resolve().parents[1] / "machine" / "promotion_authority.json"
        state = json.loads(state_path.read_text(encoding="utf-8"))
        self.assertEqual(state["status"], "NO_ACTIVE_GRANT")
        self.assertFalse(state["auto_grant"])
        self.assertFalse(state["project_authority"])
        self.assertEqual(state["secret_policy"], "NO_SECRET_MATERIAL_IN_REPOSITORY")


if __name__ == "__main__":
    unittest.main()
