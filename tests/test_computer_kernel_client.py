from __future__ import annotations

from collections.abc import Mapping
from typing import Any

import pytest

from operational_cognition.computer_kernel_client import (
    INVOCATION_SCHEMA,
    RECEIPT_SCHEMA,
    ComputerKernelClient,
    ComputerKernelError,
    receipt_sha256,
)


def _receipt(
    task_id: str = "task-1",
    trace_id: str = "trace-1",
    caller: str = "GlacierEQ/AKOS",
) -> dict[str, Any]:
    value: dict[str, Any] = {
        "schema": RECEIPT_SCHEMA,
        "task_id": task_id,
        "trace_id": trace_id,
        "caller": caller,
        "executor": "GlacierEQ/computer-user",
        "capability": "kernel.health",
        "connector": "kernel",
        "operation": "health",
        "authority_decision": "authorized",
        "idempotency_key": "idem-1",
        "source_sha": "kernel-source-sha",
        "attempts": 1,
        "execution_result": "completed",
        "verification_result": "PASS",
        "result": {"status": "ok", "verified": True},
        "error": None,
        "completed_at": 1.0,
    }
    value["receipt_sha256"] = receipt_sha256(value)
    return value


def test_verify_receipt_accepts_exact_hash_bound_kernel_result():
    verified = ComputerKernelClient.verify_receipt(
        _receipt(),
        task_id="task-1",
        trace_id="trace-1",
    )
    assert verified["status"] == "VERIFIED"
    assert verified["caller"] == "GlacierEQ/AKOS"
    assert verified["source_sha"] == "kernel-source-sha"


def test_verify_receipt_accepts_explicit_delegated_caller():
    verified = ComputerKernelClient.verify_receipt(
        _receipt(caller="GlacierEQ/pro-code"),
        task_id="task-1",
        trace_id="trace-1",
        caller="GlacierEQ/pro-code",
    )
    assert verified["status"] == "VERIFIED"
    assert verified["caller"] == "GlacierEQ/pro-code"


def test_verify_receipt_rejects_tampering():
    receipt = _receipt()
    receipt["result"] = {"status": "changed", "verified": True}
    with pytest.raises(ComputerKernelError, match="hash mismatch"):
        ComputerKernelClient.verify_receipt(
            receipt,
            task_id="task-1",
            trace_id="trace-1",
        )


class FakeKernelClient(ComputerKernelClient):
    def __init__(self, receipt: Mapping[str, Any]):
        super().__init__("http://kernel.test")
        self.expected_receipt = dict(receipt)
        self.calls: list[tuple[str, str]] = []

    def _request(
        self,
        method: str,
        path: str,
        payload: Mapping[str, Any] | None = None,
    ) -> Mapping[str, Any]:
        self.calls.append((method, path))
        if method == "POST" and path == "/v1/invoke":
            assert payload is not None
            return {"status": "queued", "task_id": "task-1"}
        if path == "/v1/tasks/task-1":
            return {"status": "completed", "task_id": "task-1"}
        if path == "/v1/receipts/task-1":
            return self.expected_receipt
        raise AssertionError(f"unexpected request: {method} {path}")


def test_invoke_and_verify_requires_terminal_receipt_readback():
    client = FakeKernelClient(_receipt())
    result = client.invoke_and_verify(
        {
            "schema": INVOCATION_SCHEMA,
            "caller": "GlacierEQ/AKOS",
            "trace_id": "trace-1",
            "capability": "kernel.health",
            "payload": {},
            "idempotency_key": "idem-1",
        },
        wait_timeout=1.0,
        poll_interval=0.01,
    )
    assert result["status"] == "VERIFIED"
    assert result["caller"] == "GlacierEQ/AKOS"
    assert client.calls == [
        ("POST", "/v1/invoke"),
        ("GET", "/v1/tasks/task-1"),
        ("GET", "/v1/receipts/task-1"),
    ]


def test_invoke_and_verify_preserves_delegated_caller_identity():
    client = FakeKernelClient(_receipt(caller="GlacierEQ/pro-code"))
    result = client.invoke_and_verify(
        {
            "schema": INVOCATION_SCHEMA,
            "caller": "GlacierEQ/pro-code",
            "trace_id": "trace-1",
            "capability": "kernel.health",
            "payload": {},
            "idempotency_key": "idem-1",
        },
        wait_timeout=1.0,
        poll_interval=0.01,
    )
    assert result["status"] == "VERIFIED"
    assert result["caller"] == "GlacierEQ/pro-code"
