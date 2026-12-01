from __future__ import annotations

import importlib.util
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
MODULE_PATH = ROOT / "tools" / "audit_akos_mutiny.py"


def load_module():
    spec = importlib.util.spec_from_file_location("audit_akos_mutiny_under_test", MODULE_PATH)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def write(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload), encoding="utf-8")


def test_historical_judgment_shard_cannot_override_current_state(tmp_path) -> None:
    module = load_module()
    root = tmp_path / "root.json"
    shard_dir = tmp_path / "shards"

    write(root, {"judgments": {}})
    write(
        shard_dir / "C07.json",
        {
            "historical_snapshot": True,
            "current_state_source_of_truth": False,
            "superseded_by": "C09.json",
            "judgments": {
                "manifests/runtime/example.json": {
                    "status": "MUTINY_CONFIRMED",
                    "risk_score": 100,
                }
            },
        },
    )
    write(
        shard_dir / "C09.json",
        {
            "historical_snapshot": False,
            "current_state_source_of_truth": True,
            "judgments": {
                "manifests/runtime/example.json": {
                    "status": "REMEDIATED_CURRENT_TREE",
                    "risk_score": 2,
                }
            },
        },
    )

    module.ROOT_JUDGMENTS = root
    module.JUDGMENT_DIR = shard_dir
    judgments, sources = module.load_judgments()

    assert judgments["manifests/runtime/example.json"]["status"] == "REMEDIATED_CURRENT_TREE"
    assert judgments["manifests/runtime/example.json"]["risk_score"] == 2
    assert judgments["manifests/runtime/example.json"]["judgment_source"].endswith("C09.json")
    assert str(shard_dir / "C07.json") in sources
    assert str(shard_dir / "C09.json") in sources


def test_superseded_historical_shard_remains_a_source_but_not_current_judgment(tmp_path) -> None:
    module = load_module()
    root = tmp_path / "root.json"
    shard_dir = tmp_path / "shards"

    write(root, {"judgments": {}})
    write(
        shard_dir / "historical.json",
        {
            "historical_snapshot": True,
            "current_state_source_of_truth": False,
            "judgments": {
                "machine/example.json": {"status": "NEEDS_REPAIR", "risk_score": 90}
            },
        },
    )

    module.ROOT_JUDGMENTS = root
    module.JUDGMENT_DIR = shard_dir
    judgments, sources = module.load_judgments()

    assert "machine/example.json" not in judgments
    assert str(shard_dir / "historical.json") in sources
