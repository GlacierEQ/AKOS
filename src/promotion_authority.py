"""Epistemic promotion proof for AKOS Great Stabilizer.

This module preserves the useful short-lived HMAC binding mechanism while
removing the false idea that a local grant can create project authority.

A valid grant proves only that a specific evidence-state transition was signed
for a specific repository/source/proof scope. It never authorizes repository
hierarchy, project direction, mutation, deployment, retirement, or asset
disposition.
"""
from __future__ import annotations

import hashlib
import hmac
import json
import time
from dataclasses import dataclass


EPISTEMIC_STATES = {
    "UNEXAMINED",
    "PROVIDED",
    "OBSERVED",
    "CORROBORATED",
    "INFERRED",
    "HYPOTHESIZED",
    "PROPOSED",
    "CONTRADICTED",
    "REFUTED",
    "STALE",
    "EXECUTED",
    "VERIFIED",
    "COMMITTED",
    "DEPLOYED",
    "OBSERVED_IN_OPERATION",
}


def _digest(obj: object) -> str:
    return hashlib.sha256(
        json.dumps(obj, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


@dataclass(frozen=True)
class PromotionGrant:
    """A scope-bound proof of one epistemic state transition.

    The historical class name is retained for compatibility. Semantics are now
    strictly epistemic, never project-authority bearing.
    """

    repository: str
    source_sha: str
    proof_receipt_digest: str
    claim_id: str
    from_state: str
    to_state: str
    scope: str
    not_after: float
    mac: str

    def fingerprint(self) -> str:
        return _digest(
            {
                "repository": self.repository,
                "source_sha": self.source_sha,
                "proof_receipt_digest": self.proof_receipt_digest,
                "claim_id": self.claim_id,
                "from_state": self.from_state,
                "to_state": self.to_state,
                "scope": self.scope,
                "not_after": self.not_after,
                "mac": self.mac,
            }
        )

    @classmethod
    def from_dict(cls, d: dict) -> "PromotionGrant":
        return cls(
            repository=d["repository"],
            source_sha=d["source_sha"],
            proof_receipt_digest=d["proof_receipt_digest"],
            claim_id=d["claim_id"],
            from_state=d["from_state"],
            to_state=d["to_state"],
            scope=d["scope"],
            not_after=float(d["not_after"]),
            mac=d["mac"],
        )


class PromotionAuthority:
    """Compatibility name for a signer of epistemic transition proofs."""

    def __init__(self, secret: bytes, ttl_s: float = 3600.0):
        if not secret:
            raise ValueError("secret required")
        if ttl_s <= 0:
            raise ValueError("ttl")
        self._secret = secret
        self._ttl = ttl_s

    @staticmethod
    def _validate_states(from_state: str, to_state: str) -> None:
        if from_state not in EPISTEMIC_STATES:
            raise ValueError(f"unknown from_state: {from_state}")
        if to_state not in EPISTEMIC_STATES:
            raise ValueError(f"unknown to_state: {to_state}")

    @staticmethod
    def _body(
        repository: str,
        source_sha: str,
        proof_receipt_digest: str,
        claim_id: str,
        from_state: str,
        to_state: str,
        scope: str,
        not_after: float,
    ) -> str:
        return "|".join(
            (
                repository,
                source_sha,
                proof_receipt_digest,
                claim_id,
                from_state,
                to_state,
                scope,
                str(not_after),
            )
        )

    def issue(
        self,
        repository: str,
        source_sha: str,
        proof_receipt_digest: str,
        *,
        claim_id: str,
        from_state: str,
        to_state: str,
        scope: str,
        now: float | None = None,
    ) -> PromotionGrant:
        if not claim_id.strip():
            raise ValueError("claim_id required")
        if not scope.strip():
            raise ValueError("scope required")
        self._validate_states(from_state, to_state)
        t = time.time() if now is None else now
        not_after = t + self._ttl
        body = self._body(
            repository,
            source_sha,
            proof_receipt_digest,
            claim_id,
            from_state,
            to_state,
            scope,
            not_after,
        )
        mac = hmac.new(self._secret, body.encode(), hashlib.sha256).hexdigest()
        return PromotionGrant(
            repository,
            source_sha,
            proof_receipt_digest,
            claim_id,
            from_state,
            to_state,
            scope,
            not_after,
            mac,
        )

    def verify(
        self, grant: PromotionGrant, now: float | None = None
    ) -> tuple[bool, str | None]:
        t = time.time() if now is None else now
        if t > grant.not_after:
            return False, "GRANT_EXPIRED"
        try:
            self._validate_states(grant.from_state, grant.to_state)
        except ValueError:
            return False, "UNKNOWN_EPISTEMIC_STATE"
        body = self._body(
            grant.repository,
            grant.source_sha,
            grant.proof_receipt_digest,
            grant.claim_id,
            grant.from_state,
            grant.to_state,
            grant.scope,
            grant.not_after,
        )
        mac = hmac.new(self._secret, body.encode(), hashlib.sha256).hexdigest()
        if not hmac.compare_digest(mac, grant.mac):
            return False, "BAD_MAC"
        return True, None


def verify_bound_grant(
    grant_dict: dict,
    proof_receipt_path: str | bytes | "Path",
    *,
    secret: bytes | None,
    now: float | None = None,
) -> tuple[bool, str | None]:
    """Verify an epistemic grant against the exact proof receipt bytes.

    No default or repository-shipped secret exists. The verifier fails closed
    unless a caller explicitly supplies secret material from an external secure
    channel.

    This verification proves only the scoped evidence-state transition encoded
    in the grant. It does not authorize a project action.
    """
    from pathlib import Path as _P

    if not secret:
        return False, "SECRET_REQUIRED"

    path = _P(proof_receipt_path)
    if not path.is_file():
        return False, "PROOF_RECEIPT_MISSING"
    proof_bytes = path.read_bytes()
    file_digest = hashlib.sha256(proof_bytes).hexdigest()
    try:
        proof = json.loads(proof_bytes.decode())
    except Exception:
        return False, "PROOF_RECEIPT_INVALID_JSON"

    if grant_dict.get("proof_receipt_digest") != file_digest:
        return False, "PROOF_DIGEST_MISMATCH"
    if grant_dict.get("source_sha") != proof.get("source_sha"):
        return False, "SOURCE_SHA_MISMATCH"

    try:
        grant = PromotionGrant.from_dict(grant_dict)
    except Exception:
        return False, "GRANT_MALFORMED"

    auth = PromotionAuthority(
        secret,
        ttl_s=max(1.0, float(grant.not_after) - (now or time.time()) + 1.0),
    )
    return auth.verify(grant, now=now)
