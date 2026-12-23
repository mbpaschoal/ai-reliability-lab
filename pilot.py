"""Executable local rehearsal for deterministic extraction against synthetic labels."""

import argparse
from collections import Counter
from copy import deepcopy
from datetime import datetime, timezone
import json
import math
import platform
import re
import resource
from statistics import median
import sys
from time import perf_counter, process_time

from rules import extract
from evaluate import read

SCHEMA = "reliability-lab/pilot-v1"
VERSIONS = ("A", "B", "C")
PROFILES = {"internal": 300, "provider": 1500}
MAX_CASES = 1500


def fixtures():
    cases = read("cases")
    labels = read("gold")
    return {row["id"]: (row["text"], labels[row["id"]]) for row in cases}


def envelope(profile, size, name="rehearsal"):
    """Construct an ingress message referencing packaged cases only."""
    if type(size) is not int or not 1 <= size <= MAX_CASES:
        raise ValueError("size")
    return {
        "schema": SCHEMA,
        "profile": profile,
        "batch": name,
        "cases": [
            {"id": f"S{i + 1:04d}", "source": f"T{i % 10 + 1:02d}"}
            for i in range(size)
        ],
    }


def require_shape(value, keys):
    if not isinstance(value, dict) or value.keys() != set(keys.split()):
        raise ValueError("fields")


def require_id(value):
    if not isinstance(value, str) or not re.fullmatch(r"[A-Za-z0-9-]{1,32}", value):
        raise ValueError("id")


class Pilot:
    """In-process state isolated by profile and batch, with simulated role checks."""

    def __init__(self):
        self.sources = fixtures()
        self.batches = {}
        self.accepted = dict.fromkeys(PROFILES, "A")

    def _event(self, state, kind, **details):
        state["events"].append(
            {"sequence": len(state["events"]) + 1, "kind": kind, **details}
        )

    def submit(self, actor, message):
        if actor != "evaluator":
            raise PermissionError("evaluator")
        require_shape(message, "schema profile batch cases")
        if message["schema"] != SCHEMA or message["profile"] not in tuple(PROFILES):
            raise ValueError("schema or profile")
        require_id(message["batch"])
        cases = message["cases"]
        if not isinstance(cases, list) or not 1 <= len(cases) <= MAX_CASES:
            raise ValueError("case count")
        seen = set()
        for row in cases:
            require_shape(row, "id source")
            require_id(row["id"])
            require_id(row["source"])
            if row["id"] in seen or row["source"] not in self.sources:
                raise ValueError("duplicate or unknown source")
            seen.add(row["id"])
        key = (message["profile"], message["batch"])
        current = self.batches.get(key)
        if current is not None:
            if current["message"] != message:
                self._event(current, "alert", reason="conflicting-retry")
                raise ValueError("conflicting retry")
            self._event(current, "retry", processed=len(current["results"]))
            return key
        state = {"message": deepcopy(message), "results": [], "events": []}
        self._event(state, "received", total=len(cases))
        self.batches[key] = state
        return key

    def _result(self, row):
        text, _ = self.sources[row["source"]]
        return {
            **row,
            "extractions": {
                version: extract(text, version) for version in VERSIONS
            },
        }

    def advance(self, actor, key, *, limit=MAX_CASES, available=True):
        if actor != "evaluator":
            raise PermissionError("evaluator")
        if type(limit) is not int or not 1 <= limit <= MAX_CASES:
            raise ValueError("limit")
        state = self.batches[key]
        results = state["results"]
        cases = state["message"]["cases"]
        if not available:
            self._event(state, "alert", reason="dependency-unavailable", pending=len(cases)-len(results))
            raise ConnectionError("synthetic dependency unavailable")
        results.extend(self._result(row) for row in cases[len(results):len(results) + limit])
        pending = len(cases) - len(results)
        self._event(state, "paused" if pending else "complete", completed=len(results), pending=pending)
        if pending:
            self._event(state, "alert", reason="pending-review", pending=pending)
        return pending

    def checkpoint(self, actor, key):
        if actor != "evaluator":
            raise PermissionError("evaluator")
        state = self.batches[key]
        return json.dumps({k: state[k] for k in ("message", "results")}, ensure_ascii=False)

    def restore(self, actor, key, backup):
        """Validate against the current ingress and package before changing state."""
        if actor != "evaluator":
            raise PermissionError("evaluator")
        state = self.batches[key]
        try:
            if not isinstance(backup, str) or len(backup) > 3_000_000:
                raise ValueError("backup size")
            decoded = json.loads(backup)
            require_shape(decoded, "message results")
            if decoded["message"] != state["message"]:
                raise ValueError("ingress mismatch")
            results = decoded["results"]
            cases = state["message"]["cases"]
            if not isinstance(results, list) or not len(state["results"]) <= len(results) <= len(cases):
                raise ValueError("cursor")
            # Exact typed JSON comparison rejects corrupted fields, order and duplicate rows.
            expected = [self._result(row) for row in cases[:len(results)]]
            if json.dumps(results, sort_keys=True) != json.dumps(expected, sort_keys=True):
                raise ValueError("result mismatch")
        except (ValueError, RecursionError) as exc:
            self._event(state, "alert", reason="invalid-checkpoint")
            raise ValueError("invalid checkpoint") from exc
        state["results"] = results
        self._event(state, "restored", completed=len(results), pending=len(cases)-len(results))

    def report(self, key):
        state = self.batches[key]
        cases = state["message"]["cases"]
        metrics = {
            version: {"correct": dict.fromkeys(("urgent", "action", "quote"), 0),
                      "positives": 0, "true_positives": 0, "misses": []}
            for version in VERSIONS
        }
        for row in state["results"]:
            text, gold = self.sources[row["source"]]
            for version, output in row["extractions"].items():
                metric = metrics[version]
                for field, value in gold.items():
                    match = output[field] == value
                    if field == "quote":
                        match = match and value in text
                    metric["correct"][field] += match
                if gold["urgent"]:
                    metric["positives"] += 1
                    metric["true_positives"] += output["urgent"] is True
                    if output["urgent"] is not True:
                        metric["misses"].append(row["id"])
        return {
            "total": len(cases),
            "completed": len(state["results"]),
            "pending": len(cases) - len(state["results"]),
            "versions": metrics,
        }

    def decide(self, actor, key, candidate, choice):
        if actor != "approver":
            raise PermissionError("approver")
        if candidate not in VERSIONS or choice not in ("expand", "correct", "stop"):
            raise ValueError("candidate or choice")
        state = self.batches[key]
        result = self.report(key)
        metric = result["versions"][candidate]
        if choice == "expand":
            incomplete = any(n != result["total"] for n in metric["correct"].values())
            distribution = Counter(row["source"] for row in state["results"])
            balanced = (set(distribution) == {f"T{i:02}" for i in range(1, 11)}
                        and len(set(distribution.values())) == 1)
            if (not balanced or result["pending"] or not metric["positives"]
                    or metric["misses"] or incomplete):
                self._event(state, "alert", reason="acceptance-gate", candidate=candidate,
                            critical_misses=len(metric["misses"]), balanced=balanced)
                return False
            self.accepted[key[0]] = candidate
        else:
            self.accepted[key[0]] = "manual" if choice == "stop" else "A"
        self._event(state, "decision", choice=choice, candidate=candidate,
                    active=self.accepted[key[0]])
        return True

    def rollback(self, actor, key):
        if actor != "approver":
            raise PermissionError("approver")
        state = self.batches[key]
        previous = self.accepted[key[0]]
        self.accepted[key[0]] = "A"
        self._event(state, "rolled-back", previous=previous, accepted="A")

    def events(self, key):
        return deepcopy(self.batches[key]["events"])


def require(condition, failure):
    if not condition:
        raise RuntimeError(failure)


def rehearsal():
    """Exercise an outage, failed recovery, trusted restore, retry and human decisions."""
    run = Pilot()
    message = envelope("provider", 1500)
    key = run.submit("evaluator", message)
    run.advance("evaluator", key, limit=750)
    backup = run.checkpoint("evaluator", key)
    try:
        run.advance("evaluator", key, available=False)
    except ConnectionError:
        pass
    else:
        raise AssertionError("unavailable fixture advanced")
    recovered = Pilot()
    key = recovered.submit("evaluator", message)
    start = perf_counter()
    try:
        recovered.restore("evaluator", key, backup[:-1])
    except ValueError:
        require(recovered.report(key)["completed"] == 0, "partial write during failed restore")
    else:
        raise AssertionError("corrupt fixture restored")
    recovered.restore("evaluator", key, backup)
    restore_ms = (perf_counter() - start) * 1000
    for _ in range(2):
        recovered.submit("evaluator", message)
        require(recovered.advance("evaluator", key) == 0, "pending cases after retry")
    report = recovered.report(key)
    clean = Pilot()
    clean_key = clean.submit("evaluator", message)
    clean.advance("evaluator", clean_key)
    require(recovered.checkpoint("evaluator", key) == clean.checkpoint("evaluator", clean_key),
            "reconciliation diverged")
    require(not recovered.decide("approver", key, "B", "expand"), "B bypassed the veto")
    require(recovered.decide("approver", key, "B", "correct"), "B correction failed")
    require(recovered.decide("approver", key, "C", "expand"), "C approval failed")
    require(recovered.accepted == {"provider": "C", "internal": "A"}, "profile state leaked")
    recovered.rollback("approver", key)
    require(recovered.accepted["provider"] == "A", "rollback failed")
    summary = {k: {**v, "misses": len(v["misses"])} for k, v in report["versions"].items()}
    return {"restore_and_reject_ms": restore_ms, "cases": report["completed"],
            "unique_pairs_by_version": report["completed"], "versions": summary,
            "reconciled": True, "accepted_after_rollback": recovered.accepted,
            "events_before_restore": run.events(key), "events_after_restart": recovered.events(key)}


def benchmark(repeats):
    sizes = (("internal", 10), ("internal", 300), ("provider", 1500))
    result = []
    for profile, count in sizes:
        message = envelope(profile, count)
        seconds, cpu = [], []
        for _ in range(repeats):
            run = Pilot()
            start_cpu, start = process_time(), perf_counter()
            key = run.submit("evaluator", message)
            run.advance("evaluator", key)
            require(run.report(key)["completed"] == count, "load dropped cases")
            seconds.append(perf_counter() - start)
            cpu.append(process_time() - start_cpu)
        middle = median(seconds)
        p95 = sorted(seconds)[math.ceil(0.95 * repeats) - 1]
        rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        result.append({
            "profile": profile, "cases": count, "repeats": repeats,
            "extractions_each_run": count * len(VERSIONS),
            "median_ms": middle * 1000, "p95_ms_nearest_rank": p95 * 1000,
            "cases_per_second_at_median": count / middle,
            "median_process_cpu_ms": median(cpu) * 1000,
            "cumulative_peak_rss_bytes": rss if sys.platform == "darwin" else rss * 1024,
        })
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repeats", type=int, default=20)
    args = parser.parse_args()
    if not 1 <= args.repeats <= 50:
        parser.error("--repeats must be between 1 and 50")
    if sys.platform not in {"darwin", "linux"}:
        parser.error("RSS measurements require macOS or Linux")
    result = {
        "schema": SCHEMA,
        "observed_at_utc": datetime.now(timezone.utc).isoformat(),
        "runtime": {"os": platform.system(), "machine": platform.machine(), "python": platform.python_version()},
        "scope": "Deterministic synthetic integration, repeated templates, single process, no network",
        "load": benchmark(args.repeats),
        "rehearsal": rehearsal(),
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
