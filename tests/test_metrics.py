import hashlib
import subprocess
import sys
from pathlib import Path

import pytest

from ardds.eval_metrics import evaluate, pessimistic_rank, wilson_ci95
from ardds.evalset import Case

ROOT = Path(__file__).resolve().parent.parent


def test_pessimistic_tie_breaking():
    # 3-way tie at score 5.0 -> pessimistic rank is 3 for all three
    ranked = [("OMIM:1", 5.0), ("OMIM:2", 5.0), ("OMIM:3", 5.0), ("OMIM:4", 2.0)]
    assert pessimistic_rank(ranked, "OMIM:1") == 3
    assert pessimistic_rank(ranked, "OMIM:2") == 3
    assert pessimistic_rank(ranked, "OMIM:3") == 3
    assert pessimistic_rank(ranked, "OMIM:4") == 4


def test_wilson_ci95_bounds():
    lo, hi = wilson_ci95(50, 100)
    assert 0.39 < lo < 0.50 < hi < 0.61
    assert wilson_ci95(0, 0) == [0.0, 0.0]


def test_evaluate_metrics():
    cases = [
        Case("c1", "PMID:1", ("HP:0001250",), (), "OMIM:1", "HP:0000707", "disjoint"),
        Case("c2", "PMID:2", ("HP:0001250",), (), "OMIM:2", "HP:0000707", "disjoint"),
    ]

    def fake_ranker(_profile):
        return [("OMIM:1", 10.0), ("OMIM:3", 8.0), ("OMIM:2", 5.0)]

    res = evaluate(cases, fake_ranker)
    assert res["n"] == 2
    assert res["top1"] == pytest.approx(0.5)
    assert res["top3"] == pytest.approx(1.0)
    assert res["top5"] == pytest.approx(1.0)
    assert res["mrr"] == pytest.approx((1.0 + 1.0 / 3.0) / 2.0)
    assert res["latency_ms"]["p95"] >= 0.0


def test_split_test_guard_refuses_without_sha_or_with_mismatch_or_existing_final(tmp_path):
    sys.path.insert(0, str(ROOT / "scripts"))
    import run_eval

    cfg = tmp_path / "ranker.json"
    cfg.write_text('{"use_frequency": false}\n', encoding="utf-8")
    sha_file = tmp_path / "ranker.sha256"
    final_file = tmp_path / "test_final.json"

    # 1. Missing ranker.sha256 -> must refuse
    with pytest.raises(RuntimeError, match="does not exist"):
        run_eval.check_test_split_guard(cfg, sha_path=sha_file, test_final_path=final_file)

    # 2. Mismatched hash -> must refuse
    sha_file.write_text("0" * 64 + "  config/ranker.json\n", encoding="utf-8")
    with pytest.raises(RuntimeError, match="mismatch"):
        run_eval.check_test_split_guard(cfg, sha_path=sha_file, test_final_path=final_file)

    # 3. Matching hash & no test_final.json -> allowed
    real_hash = hashlib.sha256(cfg.read_bytes()).hexdigest()
    sha_file.write_text(f"{real_hash}  config/ranker.json\n", encoding="utf-8")
    run_eval.check_test_split_guard(cfg, sha_path=sha_file, test_final_path=final_file)

    # 4. Existing test_final.json -> must refuse
    final_file.write_text("{}\n", encoding="utf-8")
    with pytest.raises(RuntimeError, match="already exists"):
        run_eval.check_test_split_guard(cfg, sha_path=sha_file, test_final_path=final_file)


def test_cli_split_test_fails_before_freeze(tmp_path):
    # CLI itself must fail right now because config/ranker.sha256 does not exist yet
    if not (ROOT / "config" / "ranker.sha256").exists():
        proc = subprocess.run(
            [
                sys.executable,
                str(ROOT / "scripts" / "run_eval.py"),
                "--split",
                "test",
                "--method",
                "c2",
                "--subset",
                "neuro_disjoint",
                "--out",
                str(tmp_path / "should_not_exist.json"),
            ],
            capture_output=True,
            text=True,
        )
        assert proc.returncode != 0
        assert not (tmp_path / "should_not_exist.json").exists()
