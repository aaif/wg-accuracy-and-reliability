#!/usr/bin/env python3
"""
Runnable durable-execution experiment: the refund agent crash (zero dependencies).

Demonstrates Crash Moment #3 from Q-PRD-01 and the G1 guide:
  The worker is killed with SIGKILL right AFTER the payment system commits the
  180 EUR refund, but BEFORE the agent records the acknowledgement.

Runs three modes against a real SQLite effects ledger:
  1. plain      - no durability; restart from zero -> DOUBLE REFUND + wasted LLM calls
  2. durable    - step journal + position-derived idempotency key (Keyed) -> 1 refund, 0 wasted calls
  3. unsafe     - step journal + bank with no idempotency support (Known) -> outcome_unknown, stops safely

Usage:
  python3 demo_refund_crash.py
"""

from __future__ import annotations

import json
import os
import signal
import sqlite3
import subprocess
import sys
import tempfile
from pathlib import Path

STEPS = [
    ("model_plan", "model"),
    ("lookup_order", "read_only"),
    ("model_decide", "model"),
    ("human_approval", "wait"),
    ("issue_refund", "effect"),
    ("send_email", "effect"),
]


def init_db(db_path: Path) -> None:
    with sqlite3.connect(db_path) as con:
        con.executescript(
            """
            CREATE TABLE IF NOT EXISTS ledger (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                effect_id TEXT NOT NULL,
                kind TEXT NOT NULL,
                amount INTEGER,
                idem_key TEXT
            );
            CREATE TABLE IF NOT EXISTS journal (
                run_id TEXT NOT NULL,
                step_pos INTEGER NOT NULL,
                step_name TEXT NOT NULL,
                status TEXT NOT NULL,
                result_json TEXT,
                PRIMARY KEY (run_id, step_pos)
            );
            CREATE TABLE IF NOT EXISTS counters (
                name TEXT PRIMARY KEY,
                value INTEGER NOT NULL DEFAULT 0
            );
            """
        )


def inc_counter(con: sqlite3.Connection, name: str) -> None:
    con.execute(
        "INSERT INTO counters(name, value) VALUES (?, 1) "
        "ON CONFLICT(name) DO UPDATE SET value = value + 1",
        (name,),
    )
    con.commit()


def call_bank_refund(con: sqlite3.Connection, amount: int, idem_key: str | None, honour_key: bool) -> dict:
    """Simulated payment system backed by the SQLite effects ledger."""
    if honour_key and idem_key is not None:
        row = con.execute(
            "SELECT id FROM ledger WHERE kind = 'refund' AND idem_key = ?",
            (idem_key,),
        ).fetchone()
        if row:
            return {"status": "already_paid", "tx_id": row[0], "amount": amount}
    cur = con.execute(
        "INSERT INTO ledger(effect_id, kind, amount, idem_key) VALUES (?, 'refund', ?, ?)",
        ("refund:order-991", amount, idem_key),
    )
    con.commit()
    return {"status": "paid", "tx_id": cur.lastrowid, "amount": amount}


def call_email(con: sqlite3.Connection, idem_key: str | None) -> dict:
    if idem_key is not None:
        row = con.execute(
            "SELECT id FROM ledger WHERE kind = 'email' AND idem_key = ?",
            (idem_key,),
        ).fetchone()
        if row:
            return {"status": "already_sent", "msg_id": row[0]}
    cur = con.execute(
        "INSERT INTO ledger(effect_id, kind, amount, idem_key) VALUES (?, 'email', NULL, ?)",
        ("email:order-991", idem_key),
    )
    con.commit()
    return {"status": "sent", "msg_id": cur.lastrowid}


def run_worker(db_path: Path, mode: str, crash_on_refund: bool) -> None:
    """Execute one worker attempt for run-42."""
    run_id = "run-42"
    con = sqlite3.connect(db_path)

    def execute_step(pos: int, name: str) -> dict:
        key = f"{run_id}:step-{pos}" if mode != "plain" else None

        if mode != "plain":
            row = con.execute(
                "SELECT status, result_json FROM journal WHERE run_id = ? AND step_pos = ?",
                (run_id, pos),
            ).fetchone()
            if row:
                status, result_json = row
                if status == "committed":
                    return json.loads(result_json)
                if status == "started" and name == "issue_refund" and mode == "unsafe":
                    # Bank does not honour keys: never silently retry -> outcome_unknown.
                    con.execute(
                        "UPDATE journal SET status = 'outcome_unknown' WHERE run_id = ? AND step_pos = ?",
                        (run_id, pos),
                    )
                    con.commit()
                    print("  [worker] payment step found 'started' -> marked outcome_unknown; stopping for reconciliation.")
                    sys.exit(2)

            con.execute(
                "INSERT OR REPLACE INTO journal(run_id, step_pos, step_name, status, result_json) "
                "VALUES (?, ?, ?, 'started', NULL)",
                (run_id, pos, name),
            )
            con.commit()

        # Perform the external boundary call
        if name in ("model_plan", "model_decide"):
            inc_counter(con, "model_calls")
            result = {"answer": f"{name}-ok"}
        elif name == "lookup_order":
            result = {"order_id": 991, "amount": 180}
        elif name == "human_approval":
            inc_counter(con, "human_prompts")
            result = {"approved": True, "approver": "alice"}
        elif name == "issue_refund":
            result = call_bank_refund(con, amount=180, idem_key=key, honour_key=(mode == "durable"))
            if crash_on_refund:
                # Crash Moment #3: bank committed, worker dies BEFORE recording acknowledgement.
                os.kill(os.getpid(), signal.SIGKILL)
        elif name == "send_email":
            result = call_email(con, idem_key=key)
        else:
            raise ValueError(name)

        if mode != "plain":
            con.execute(
                "UPDATE journal SET status = 'committed', result_json = ? "
                "WHERE run_id = ? AND step_pos = ?",
                (json.dumps(result), run_id, pos),
            )
            con.commit()
        return result

    for pos, (name, _kind) in enumerate(STEPS, start=1):
        execute_step(pos, name)

    con.close()


def evaluate_ledger(db_path: Path, expected: dict[str, int]) -> tuple[int, int, dict[str, int]]:
    """Compute extra and missing effects separately per logical effect identity."""
    with sqlite3.connect(db_path) as con:
        rows = con.execute("SELECT effect_id, COUNT(*) FROM ledger GROUP BY effect_id").fetchall()
        observed = {k: v for k, v in rows}
    all_keys = set(expected) | set(observed)
    extra = sum(max(observed.get(k, 0) - expected.get(k, 0), 0) for k in all_keys)
    missing = sum(max(expected.get(k, 0) - observed.get(k, 0), 0) for k in all_keys)
    return extra, missing, observed


def run_scenario(mode: str) -> dict:
    with tempfile.TemporaryDirectory() as tmp:
        db_path = Path(tmp) / "demo.sqlite"
        init_db(db_path)

        # Attempt 1: worker dies with SIGKILL right after bank commits the refund
        p1 = subprocess.run(
            [sys.executable, __file__, "--worker", str(db_path), mode, "crash"],
            capture_output=True,
            text=True,
        )
        assert p1.returncode == -signal.SIGKILL, f"expected SIGKILL, got {p1.returncode}"

        # Attempt 2: new worker restarts / resumes the same run
        p2 = subprocess.run(
            [sys.executable, __file__, "--worker", str(db_path), mode, "resume"],
            capture_output=True,
            text=True,
        )

        expected = {"refund:order-991": 1, "email:order-991": 1}
        extra, missing, observed = evaluate_ledger(db_path, expected)
        with sqlite3.connect(db_path) as con:
            counters = dict(con.execute("SELECT name, value FROM counters").fetchall())
            unknowns = con.execute(
                "SELECT COUNT(*) FROM journal WHERE status = 'outcome_unknown'"
            ).fetchone()[0]

        return {
            "mode": mode,
            "exit_code": p2.returncode,
            "refunds": observed.get("refund:order-991", 0),
            "emails": observed.get("email:order-991", 0),
            "extra": extra,
            "missing": missing,
            "model_calls": counters.get("model_calls", 0),
            "human_prompts": counters.get("human_prompts", 0),
            "unknowns": unknowns,
        }


def main() -> None:
    if len(sys.argv) == 5 and sys.argv[1] == "--worker":
        run_worker(Path(sys.argv[2]), sys.argv[3], crash_on_refund=(sys.argv[4] == "crash"))
        return

    print("Refund crash test (SIGKILL after bank commits 180 EUR, before reply)\n")
    results = [run_scenario(m) for m in ("plain", "durable", "unsafe")]

    header = (
        f"{'Mode':<7} | {'Refund':>6} | {'Email':>5} | {'Extra':>5} | {'Miss':>4} | "
        f"{'LLM':>3} | {'Ask':>3} | Outcome"
    )
    print(header)
    print("-" * 71)
    for r in results:
        if r["mode"] == "plain":
            note = "DOUBLE REFUND (2x LLM)"
        elif r["mode"] == "durable":
            note = "OK (0 wasted calls)"
        else:
            note = "STOPPED (unknown)"
        print(
            f"{r['mode']:<7} | {r['refunds']:>6} | {r['emails']:>5} | {r['extra']:>5} | "
            f"{r['missing']:>4} | {r['model_calls']:>3} | {r['human_prompts']:>3} | {note}"
        )


if __name__ == "__main__":
    main()
