"""Sinh dataset: mỗi task chạy k lượt qua Ollama, verifier chấm, rồi lọc.

Chạy thử : python generate.py --n-tasks 10 --k 4 --out out/pilot
Chạy thật: python generate.py --n-tasks 50 --k 4 --n-errors 1,2,3
Chỉ dùng thư viện chuẩn (urllib). Cần Ollama đang chạy ở --host.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
import urllib.request
from pathlib import Path

import stats as stats_mod
from env import reset
from verifier import verify

SYSTEM_PROMPT = (
    "Bạn là công cụ sửa lỗi chính tả tiếng Việt. "
    "Chỉ sửa các từ viết sai chính tả, giữ nguyên mọi từ khác, không thêm hay bớt từ. "
    "Chỉ in ra đúng một dòng là câu đã sửa, không giải thích."
)


def build_prompt(task: dict) -> str:
    return f"Câu cần sửa: {task['noisy']}"


def call_ollama(host: str, model: str, prompt: str, temperature: float, seed: int,
                num_predict: int = 128, timeout: int = 180) -> str:
    payload = {
        "model": model, "system": SYSTEM_PROMPT, "prompt": prompt, "stream": False,
        "options": {"temperature": temperature, "seed": seed, "num_predict": num_predict},
    }
    req = urllib.request.Request(f"{host.rstrip('/')}/api/generate",
                                 data=json.dumps(payload).encode("utf-8"),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))["response"]


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--model", default="qwen2.5:3b")
    p.add_argument("--host", default="http://localhost:11434")
    p.add_argument("--n-tasks", type=int, default=50)
    p.add_argument("--k", type=int, default=4, help="số lượt mỗi task")
    p.add_argument("--n-errors", default="2", help="số lỗi mỗi task, ví dụ 2 hoặc 1,2,3 (xoay vòng theo task)")
    p.add_argument("--start-seed", type=int, default=0)
    p.add_argument("--temperature", type=float, default=0.7)
    p.add_argument("--rejected-per-reason", type=int, default=3)
    p.add_argument("--out", default="out")
    args = p.parse_args()

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    n_errors_list = [int(x) for x in args.n_errors.split(",")]
    config = {**vars(args), "system_prompt": SYSTEM_PROMPT, "prompt_template": "Câu cần sửa: {noisy}",
              "started_at": time.strftime("%Y-%m-%d %H:%M:%S")}
    (out / "config.json").write_text(json.dumps(config, ensure_ascii=False, indent=2), encoding="utf-8")

    total = args.n_tasks * args.k
    done = n_pass = 0
    t_start = time.time()
    with open(out / "runs.jsonl", "w", encoding="utf-8") as f:
        for t in range(args.n_tasks):
            seed = args.start_seed + t
            task = reset(seed, n_errors_list[t % len(n_errors_list)])
            for r in range(args.k):
                model_seed = seed * 1000 + r
                t0 = time.time()
                try:
                    raw, api_error = call_ollama(args.host, args.model, build_prompt(task),
                                                 args.temperature, model_seed), None
                except Exception as e:  # ghi lại, không dừng cả lượt sinh
                    raw, api_error = None, f"{type(e).__name__}: {e}"
                latency = round(time.time() - t0, 2)

                if api_error:
                    strict = {"verdict": "ERROR", "reason": "api_error", "reasons": ["api_error"],
                              "output_clean": None, "details": {"error": api_error}}
                    lenient = strict
                else:
                    strict, lenient = verify(task, raw), verify(task, raw, lenient=True)

                rec = {"run_id": f"{task['task_id']}-r{r}", "task_id": task["task_id"], "seed": seed,
                       "run_idx": r, "model": args.model, "temperature": args.temperature,
                       "model_seed": model_seed, "n_errors": task["n_errors"], "errors": task["errors"],
                       "original": task["original"], "noisy": task["noisy"], "output_raw": raw,
                       "verdict": strict["verdict"], "reason": strict["reason"], "reasons": strict["reasons"],
                       "output_clean": strict["output_clean"], "details": strict["details"],
                       "verdict_lenient": lenient["verdict"], "reason_lenient": lenient["reason"],
                       "latency_s": latency}
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")
                f.flush()

                done += 1
                n_pass += strict["verdict"] == "PASS"
                print(f"[{done}/{total}] {rec['run_id']:<16} {strict['verdict']:<5} {strict['reason']:<12} "
                      f"{latency:>5.1f}s · pass {n_pass}/{done}")

    stats = stats_mod.write_outputs(stats_mod.load_runs(out / "runs.jsonl"), out, args.rejected_per_reason)
    print(f"\nXong sau {time.time() - t_start:.0f}s. Ghi vào {out}/: runs.jsonl, kept.jsonl, "
          f"rejected_samples.jsonl, stats.json, config.json")
    print(json.dumps(stats, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
