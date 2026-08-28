"""AKOS client for the GlacierEQ governed computer execution kernel."""

from __future__ import annotations

import hashlib
import json
import time
import urllib.error
import urllib.request
from collections.abc import Mapping
from typing import Any

INVOCATION_SCHEMA = "glaciereq.computer-kernel.invocation.v1"
RECEIPT_SCHEMA = "glaciereq.computer-kernel.receipt.v1"


class ComputerKernelError(RuntimeError):
    """Raised when kernel transport, execution, or receipt verification fails."""


def apex_logic_json(value: Mapping[str, Any]) -> str:
    return json.dumps(dict(value), sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def receipt_sha256(value: Mapping[str, Any]) -> str:
    return hashlib.sha256(apex_logic_json(value).encode("utf-8")).hexdigest()


class ComputerKernelClient:
    def __init__(self, base_url: str, *, token: str | None = None, timeout: float = 10.0):
        self.base_url = base_url.rstrip("/")
        self.token = token
        self.timeout = timeout
        if not self.base_url:
            raise ValueError("base_url is required")

    def _request(
        self,
        method: str,
        path: str,
        payload: Mapping[str, Any] | None = None,
    ) -> Mapping[str, Any]:
        body = None
        headers = {"Accept": "application/json"}
        if payload is not None:
            body = json.dumps(dict(payload), sort_keys=True).encode("utf-8")
            headers["Content-Type"] = "application/json"
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        request = urllib.request.Request(
            f"{self.base_url}{path}",
            data=body,
            headers=headers,
            method=method,
        )
        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as response:
                result = json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace")
            raise ComputerKernelError(f"kernel HTTP {exc.code}: {detail}") from exc
        except (OSError, ValueError, json.JSONDecodeError) as exc:
            raise ComputerKernelError(f"kernel transport failure: {exc}") from exc
        if not isinstance(result, Mapping):
            raise ComputerKernelError("kernel response is not a JSON object")
        return result

    def health(self) -> Mapping[str, Any]:
        return self._request("GET", "/health")

    def ready(self) -> Mapping[str, Any]:
        return self._request("GET", "/ready")

    def invoke(self, envelope: Mapping[str, Any]) -> Mapping[str, Any]:
        if envelope.get("schema") != INVOCATION_SCHEMA:
            raise ValueError("unsupported kernel invocation schema")
        return self._request("POST", "/v1/invoke", envelope)

    def task(self, task_id: str) -> Mapping[str, Any]:
        return self._request("GET", f"/v1/tasks/{task_id}")

    def receipt(self, task_id: str) -> Mapping[str, Any]:
        return self._request("GET", f"/v1/receipts/{task_id}")

    @staticmethod
    def verify_receipt(
        receipt: Mapping[str, Any],
        *,
        task_id: str,
        trace_id: str,
        caller: str = "GlacierEQ/AKOS",
    ) -> Mapping[str, Any]:
        if receipt.get("schema") != RECEIPT_SCHEMA:
            raise ComputerKernelError("unexpected kernel receipt schema")
        if receipt.get("task_id") != task_id:
            raise ComputerKernelError("kernel receipt task identity mismatch")
        if receipt.get("trace_id") != trace_id:
            raise ComputerKernelError("kernel receipt trace identity mismatch")
        if receipt.get("caller") != caller:
            raise ComputerKernelError("kernel receipt caller identity mismatch")
        if receipt.get("executor") != "GlacierEQ/computer-user":
            raise ComputerKernelError("kernel receipt executor identity mismatch")
        if receipt.get("execution_result") != "completed":
            raise ComputerKernelError("kernel execution did not complete")
        if receipt.get("verification_result") != "PASS":
            raise ComputerKernelError("kernel target-state verification did not pass")
        expected_hash = receipt.get("receipt_sha256")
        if not isinstance(expected_hash, str) or not expected_hash:
            raise ComputerKernelError("kernel receipt hash missing")
        unsigned = dict(receipt)
        unsigned.pop("receipt_sha256", None)
        observed_hash = receipt_sha256(unsigned)
        if observed_hash != expected_hash:
            raise ComputerKernelError("kernel receipt hash mismatch")
        return {
            "status": "VERIFIED",
            "task_id": task_id,
            "trace_id": trace_id,
            "caller": caller,
            "receipt_sha256": expected_hash,
            "source_sha": receipt.get("source_sha"),
        }

    def invoke_and_verify(
        self,
        envelope: Mapping[str, Any],
        *,
        wait_timeout: float = 30.0,
        poll_interval: float = 0.1,
    ) -> Mapping[str, Any]:
        submission = self.invoke(envelope)
        task_id = str(submission.get("task_id") or "")
        trace_id = str(envelope.get("trace_id") or "")
        caller = str(envelope.get("caller") or "").strip()
        if not task_id:
            raise ComputerKernelError(f"kernel invocation not queued: {dict(submission)}")
        if not caller:
            raise ComputerKernelError("kernel invocation caller identity is required")
        deadline = time.monotonic() + max(wait_timeout, 0.1)
        while time.monotonic() < deadline:
            task = self.task(task_id)
            status = str(task.get("status") or "")
            if status == "completed":
                return self.verify_receipt(
                    self.receipt(task_id),
                    task_id=task_id,
                    trace_id=trace_id,
                    caller=caller,
                )
            if status in {"failed", "cancelled"}:
                raise ComputerKernelError(f"kernel task terminal state: {status}")
            time.sleep(max(poll_interval, 0.01))
        raise ComputerKernelError(f"kernel receipt timeout for task {task_id}")
