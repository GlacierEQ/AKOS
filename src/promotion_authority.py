"""Technical promotion-proof tokens for AKOS-local verification.

The historical module/class names are retained for compatibility. A ``PromotionGrant``
or ``PromotionAuthority`` result is **not project authority** and does not authorize a
repository lifecycle decision, merge, release, promotion, retirement, or cross-repo
action. The token proves only that a named repository/source/proof-receipt tuple was
HMAC-bound by the configured technical verifier for a bounded time window.

Operator intent supplies project direction and delegated execution scope. Repository
permissions determine technical feasibility. CI/proof receipts demonstrate state.
This module must never convert any of those evidence/capability surfaces into project
authority.
"""
from __future__ import annotations

import hashlib
import hmac
import json
import time
from dataclasses import dataclass


# Compatibility fixture only (NOT production, NOT an authorization secret).
# Kept so historical receipts/tests can be re-verified. Possession or verification of
# this value grants no project permission and must never be used as a credential.
LOCAL_OPERATOR_SECRET = b"glaciereq-local-operator-promotion-authority-v1"


def _digest(obj: object) -> str:
    return hashlib.sha256(
        json.dumps(obj, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


@dataclass(frozen=True)
class PromotionGrant:
    """Compatibility name for a time-bounded technical proof-binding token."""

    repository: str
    source_sha: str
    proof_receipt_digest: str
    not_after: float
    mac: str

    @property
    def project_authority(self) -> bool:
        """Promotion proof never grants project-direction authority."""

        return False

    def fingerprint(self) -> str:
        return _digest(
            {
                "repository": self.repository,
                "source_sha": self.source_sha,
                "proof_receipt_digest": self.proof_receipt_digest,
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
            not_after=float(d["not_after"]),
            mac=d["mac"],
        )


class PromotionAuthority:
    """Compatibility API for issuing/verifying technical proof tokens.

    The class name is historical. ``verify() == (True, None)`` means only that the
    token's MAC and expiry are valid. It does not answer whether an action is within
    Operator-delegated scope or whether a repository should be promoted/released.
    """

    def __init__(self, secret: bytes, ttl_s: float = 3600.0):
        if not secret:
            raise ValueError("secret required")
        if ttl_s <= 0:
            raise ValueError("ttl")
        self._secret = secret
        self._ttl = ttl_s

    def issue(
        self,
        repository: str,
        source_sha: str,
        proof_receipt_digest: str,
        now: float | None = None,
    ) -> PromotionGrant:
        """Bind a technical proof tuple; this does not authorize promotion."""

        t = time.time() if now is None else now
        na = t + self._ttl
        body = f"{repository}|{source_sha}|{proof_receipt_digest}|{na}"
        mac = hmac.new(self._secret, body.encode(), hashlib.sha256).hexdigest()
        return PromotionGrant(repository, source_sha, proof_receipt_digest, na, mac)

    def verify(
        self,
        grant: PromotionGrant,
        now: float | None = None,
    ) -> tuple[bool, str | None]:
        """Verify token integrity/expiry only; never project permission."""

        t = time.time() if now is None else now
        if t > grant.not_after:
            return False, "GRANT_EXPIRED"
        body = (
            f"{grant.repository}|{grant.source_sha}|"
            f"{grant.proof_receipt_digest}|{grant.not_after}"
        )
        mac = hmac.new(self._secret, body.encode(), hashlib.sha256).hexdigest()
        if not hmac.compare_digest(mac, grant.mac):
            return False, "BAD_MAC"
        return True, None


def verify_bound_grant(
    grant_dict: dict,
    proof_receipt_path: str | bytes | "Path",
    *,
    secret: bytes = LOCAL_OPERATOR_SECRET,
    now: float | None = None,
) -> tuple[bool, str | None]:
    """Verify a technical proof token against a proof receipt file.

    Checks:
      1) proof_receipt_digest == sha256(proof file bytes)
      2) grant.source_sha == proof.source_sha
      3) HMAC integrity/expiry with the configured verifier secret

    Success proves the binding only. It never grants project-direction, merge,
    release, lifecycle, promotion, or cross-repository authority.
    """

    from pathlib import Path as _P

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
