"""Tính số liệu và dựng dataset từ runs.jsonl. Mọi con số trong README lấy từ đây.

Chạy lại: python stats.py out/runs.jsonl
Ghi ra cùng thư mục: stats.json, kept.jsonl, rejected_samples.jsonl
"""
from __future__ import annotations

import json
import sys
from collections import Counter, defaultdict
from pathlib import Path


def load_runs(path: Path) -> list[dict]:
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def _rate(a: int, b: int) -> float | None:
    return round(a / b, 4) if b else None


def kept_rows(runs: list[dict]) -> tuple[list[dict], int]:
    """Lượt PASS (strict), bỏ trùng (cùng task, cùng câu trả lời)."""
    seen, rows, dup = set(), [], 0
    for r in runs:
        if r["verdict"] != "PASS":
            continue
        key = (r["task_id"], r["output_clean"])
        if key in seen:
            dup += 1
            continue
        seen.add(key)
        rows.append({"run_id": r["run_id"], "task_id": r["task_id"], "input": r["noisy"],
                     "output": r["output_clean"], "original": r["original"],
                     "errors": r["errors"], "model": r["model"]})
    return rows, dup


def rejected_rows(runs: list[dict], per_reason: int = 3) -> list[dict]:
    by_reason: dict[str, list[dict]] = defaultdict(list)
    for r in runs:
        if r["verdict"] == "FAIL" and len(by_reason[r["reason"]]) < per_reason:
            by_reason[r["reason"]].append({
                "run_id": r["run_id"], "reason": r["reason"], "reasons": r["reasons"],
                "input": r["noisy"], "output_raw": r["output_raw"], "original": r["original"],
                "details": r["details"]})
    return [row for reason in sorted(by_reason) for row in by_reason[reason]]


def compute(runs: list[dict]) -> dict:
    graded = [r for r in runs if r["verdict"] in ("PASS", "FAIL")]
    n_pass = sum(r["verdict"] == "PASS" for r in graded)
    n_pass_len = sum(r["verdict_lenient"] == "PASS" for r in graded)

    by_ne: dict[int, list[dict]] = defaultdict(list)
    for r in graded:
        by_ne[r["n_errors"]].append(r)

    # tỉ lệ sửa đúng theo kiểu lỗi, chỉ tính lượt chấm được từng từ (không empty/format/rewrite)
    type_total, type_fixed = Counter(), Counter()
    for r in graded:
        if r["reason"] in ("empty", "format", "rewrite"):
            continue
        fixed = set(r["details"].get("fixed", []))
        for e in r["errors"]:
            type_total[e["type"]] += 1
            type_fixed[e["type"]] += e["index"] in fixed

    per_task: dict[str, list[str]] = defaultdict(list)
    for r in graded:
        per_task[r["task_id"]].append(r["verdict"])
    tasks = Counter("all_pass" if set(v) == {"PASS"} else "all_fail" if set(v) == {"FAIL"} else "mixed"
                    for v in per_task.values())

    kept, dup = kept_rows(runs)
    return {
        "runs_total": len(runs),
        "api_errors": len(runs) - len(graded),
        "graded": len(graded),
        "pass": n_pass,
        "fail": len(graded) - n_pass,
        "pass_rate": _rate(n_pass, len(graded)),
        "fail_by_reason": dict(Counter(r["reason"] for r in graded if r["verdict"] == "FAIL").most_common()),
        "pass_lenient": n_pass_len,
        "pass_rate_lenient": _rate(n_pass_len, len(graded)),
        "by_n_errors": {str(ne): {"runs": len(rs), "pass": sum(r["verdict"] == "PASS" for r in rs),
                                  "pass_rate": _rate(sum(r["verdict"] == "PASS" for r in rs), len(rs))}
                        for ne, rs in sorted(by_ne.items())},
        "fix_rate_by_error_type": {t: {"errors": type_total[t], "fixed": type_fixed[t],
                                       "rate": _rate(type_fixed[t], type_total[t])}
                                   for t in sorted(type_total)},
        "tasks": {"total": len(per_task), "all_pass": tasks["all_pass"],
                  "all_fail": tasks["all_fail"], "mixed": tasks["mixed"]},
        "kept": len(kept),
        "kept_duplicates_removed": dup,
    }


def write_outputs(runs: list[dict], out_dir: Path, per_reason: int = 3) -> dict:
    stats = compute(runs)
    (out_dir / "stats.json").write_text(json.dumps(stats, ensure_ascii=False, indent=2), encoding="utf-8")
    for name, rows in (("kept.jsonl", kept_rows(runs)[0]), ("rejected_samples.jsonl", rejected_rows(runs, per_reason))):
        with open(out_dir / name, "w", encoding="utf-8") as f:
            for row in rows:
                f.write(json.dumps(row, ensure_ascii=False) + "\n")
    return stats


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    runs_path = Path(sys.argv[1] if len(sys.argv) > 1 else "out/runs.jsonl")
    print(json.dumps(write_outputs(load_runs(runs_path), runs_path.parent), ensure_ascii=False, indent=2))
