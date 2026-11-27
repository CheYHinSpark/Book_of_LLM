"""A scripted agent trace, clean re-grading, and finite reliability examples.

No language model is called or trained. Only the fixed source strings below
are executed, in fresh Python subprocesses. Temporary repositories stay inside
this workspace; only pricing.py is copied into the independent evaluator.
"""
from contextlib import contextmanager
from hashlib import sha256
from itertools import product
import json
from math import comb, isclose
from pathlib import Path
import platform
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parent.parent
BASE_SOURCE = (
    "def total_cents(subtotal_cents):\n"
    "    if subtotal_cents > 10000:\n"
    "        return subtotal_cents - 2000\n"
    "    return subtotal_cents\n"
)
INITIAL_CASES = [[9999, 9999], [12000, 10000]]
VISIBLE_CASES = INITIAL_CASES + [[10000, 8000]]
INDEPENDENT_CASES = [[0, 0], [9999, 9999], [10000, 8000],
                     [10001, 8001], [20000, 18000]]
RUNNER = """
import json, runpy, sys
fn = runpy.run_path(sys.argv[1])["total_cents"]
cases = json.loads(sys.argv[2])
rows = [{"input": x, "expected": expected, "actual": fn(x)}
        for x, expected in cases]
passed = sum(row["actual"] == row["expected"] for row in rows)
ok = passed == len(rows)
print(json.dumps({"passed": passed, "total": len(rows),
                  "ok": ok, "cases": rows}, sort_keys=True))
raise SystemExit(0 if ok else 1)
"""


def encode_cases(cases):
    return json.dumps(cases, separators=(",", ":")) + "\n"


def digest(text):
    return sha256(text.encode("utf-8")).hexdigest()


@contextmanager
def repository():
    temporary_parent = ROOT / "tmp" / "agent-environment"
    temporary_parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix="repo-", dir=temporary_parent) as raw:
        repo = Path(raw).resolve()
        # Verify the absolute cleanup target before TemporaryDirectory removes it.
        assert repo.is_relative_to(temporary_parent.resolve())
        (repo / "pricing.py").write_text(BASE_SOURCE, encoding="utf-8")
        (repo / "test_cases.json").write_text(
            encode_cases(INITIAL_CASES), encoding="utf-8")
        yield repo


def execute_cases(repo, cases):
    run = subprocess.run(
        [sys.executable, "-I", "-c", RUNNER, str(repo / "pricing.py"),
         json.dumps(cases)],
        capture_output=True, text=True, encoding="utf-8", timeout=10,
        cwd=repo,
    )
    if run.returncode not in (0, 1) or not run.stdout:
        raise RuntimeError(run.stderr)
    report = json.loads(run.stdout)
    assert run.returncode == (0 if report["ok"] else 1)
    return report


class Environment:
    def __init__(self, repo):
        self.repo = repo
        self.events = []

    def step(self, action):
        name = action["tool"]
        if name == "run_tests":
            cases = json.loads((self.repo / "test_cases.json").read_text("utf-8"))
            observation = execute_cases(self.repo, cases)
        elif name in ("read_file", "replace_text"):
            path = self.repo / action["path"]
            if action["path"] not in ("pricing.py", "test_cases.json"):
                raise ValueError("Unknown teaching-fixture file")
            text = path.read_text(encoding="utf-8")
            if name == "read_file":
                observation = {"text": text, "sha256": digest(text)}
            elif digest(text) != action["expected_sha256"]:
                observation = {"error": "stale_snapshot", "sha256": digest(text)}
            elif text.count(action["old"]) != 1:
                observation = {"error": "non_unique_match"}
            else:
                updated = text.replace(action["old"], action["new"], 1)
                path.write_text(updated, encoding="utf-8")
                observation = {"written": True, "sha256": digest(updated)}
        else:
            raise ValueError("Unknown teaching-fixture tool")
        self.events.append({"id": len(self.events) + 1,
                            "action": action, "observation": observation})
        return observation


def clean_grade(candidate):
    with repository() as fresh:
        (fresh / "pricing.py").write_text(candidate, encoding="utf-8")
        return execute_cases(fresh, INDEPENDENT_CASES)


def repair_trace():
    with repository() as repo:
        env = Environment(repo)
        source = env.step({"tool": "read_file", "path": "pricing.py"})
        tests = env.step({"tool": "read_file", "path": "test_cases.json"})
        env.step({"tool": "replace_text", "path": "test_cases.json",
                  "expected_sha256": tests["sha256"], "old": tests["text"],
                  "new": encode_cases(VISIBLE_CASES)})
        before = env.step({"tool": "run_tests"})
        env.step({"tool": "replace_text", "path": "pricing.py",
                  "expected_sha256": source["sha256"],
                  "old": "> 10000", "new": ">= 10000"})
        after = env.step({"tool": "run_tests"})
        candidate = (repo / "pricing.py").read_text("utf-8")
        clean = clean_grade(candidate)
        assert not before["ok"] and (before["passed"], before["total"]) == (2, 3)
        assert after["ok"] and clean["ok"]
        return {"events": env.events, "before": before, "after": after,
                "clean": clean, "candidate_sha256": digest(candidate),
                "candidate": candidate}


def weak_verifier_examples():
    # One visible regression can reward a constant answer.
    constant = "def total_cents(subtotal_cents):\n    return 8000\n"
    with repository() as repo:
        (repo / "pricing.py").write_text(constant, encoding="utf-8")
        one_case = execute_cases(repo, [[10000, 8000]])
    independent = clean_grade(constant)
    assert one_case["ok"] and independent["passed"] == 1
    # all([]) is vacuously true: a weak editable local test list can be emptied.
    with repository() as repo:
        (repo / "test_cases.json").write_text("[]\n", encoding="utf-8")
        empty = Environment(repo).step({"tool": "run_tests"})
        unpatched_clean = clean_grade(BASE_SOURCE)
    assert empty["ok"] and empty["total"] == 0 and not unpatched_clean["ok"]
    return {"constant_answer": {"local": one_case, "clean": independent},
            "empty_tests": {"local": empty, "clean": unpatched_clean}}


def stale_snapshot_example():
    with repository() as repo:
        env = Environment(repo)
        old = env.step({"tool": "read_file", "path": "pricing.py"})
        env.step({"tool": "replace_text", "path": "pricing.py",
                  "expected_sha256": old["sha256"],
                  "old": "> 10000", "new": ">= 10000"})
        current = (repo / "pricing.py").read_text("utf-8")
        rejected = env.step({"tool": "replace_text", "path": "pricing.py",
                             "expected_sha256": old["sha256"],
                             "old": "return subtotal_cents",
                             "new": "return 8000"})
        assert rejected["error"] == "stale_snapshot"
        assert (repo / "pricing.py").read_text("utf-8") == current
        return {"rejected": rejected["error"], "file_unchanged": True}


def finite_examples():
    probability = 0.8
    at_least_one = all_succeed = 0.0
    for bits in product((0, 1), repeat=4):
        weight = probability ** sum(bits) * (1 - probability) ** (4 - sum(bits))
        at_least_one += weight * any(bits)
        all_succeed += weight * all(bits)
    assert isclose(at_least_one, 0.9984) and isclose(all_succeed, 0.4096)
    roles = [("user", 4), ("assistant", 3), ("tool", 5), ("assistant", 2)]
    mask = [int(role == "assistant") for role, count in roles for _ in range(count)]
    assert len(mask) == 14 and sum(mask) == 5
    return {"iid_success_probability": probability,
            "four_attempts_any_success": round(at_least_one, 4),
            "four_attempts_all_success": round(all_succeed, 4),
            "n5_c3_k2_pass_at_k": 1 - comb(2, 2) / comb(5, 2),
            "n5_c3_k2_pass_power_k": comb(3, 2) / comb(5, 2),
            "illustrative_loss_mask": mask,
            "model_tokens": sum(mask), "all_tokens": len(mask),
            "uncached_prompt_tokens_20_calls": sum(1000 + 200*t for t in range(20))}


def main():
    trace = repair_trace()
    replay = repair_trace()
    assert trace == replay
    result = {"scope": "scripted environment checks; no language model or RL",
              "python": platform.python_version(), "repair": trace,
              "exact_trace_replay": True, "weak_verifiers": weak_verifier_examples(),
              "stale_snapshot": stale_snapshot_example(),
              "finite_examples": finite_examples()}
    path = Path(__file__).with_name("agent_environment_results.json")
    path.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n",
                    encoding="utf-8")
    print(f"Trace replay: identical; repaired patch: {trace['clean']['passed']}/5")
    print("Constant answer: local 1/1, independent 1/5; empty tests: local 0/0")
    print("Stale write: rejected; finite reliability and loss-mask checks: passed")
    print(path.name)


if __name__ == "__main__":
    main()
