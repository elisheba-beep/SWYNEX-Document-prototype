"""
Runs the three validation cases and records the results.
Usage: python3 run_tests.py
"""

import csv
import subprocess
import sys

TESTS = [
    ("T01", "Normal input", "inputs/wiring.csv", "RESULT: PASS (0 errors)"),
    ("T02", "Missing or empty input", "inputs/synthetic/wiring-missing-pin.csv",
     "current: missing gpio"),
    ("T03", "Constraint violation", "inputs/synthetic/wiring-overvoltage.csv",
     "voltage: 3.19 V at 100 V exceeds 2.45 V"),
]

rows, log = [], []
for test_id, name, path, expected in TESTS:
    run = subprocess.run([sys.executable, "check_wiring.py", path],
                         capture_output=True, text=True)
    output = run.stdout + run.stderr
    log.append(f"=== {test_id} {name} ===\n{output}")
    wanted_code = 0 if test_id == "T01" else 1
    passed = expected in output and run.returncode == wanted_code
    observed = [line for line in output.splitlines() if line.startswith(("ERROR", "RESULT"))]
    rows.append({
        "test_id": test_id, "test_case": name, "expected": expected,
        "observed": " | ".join(" ".join(line.split()) for line in observed),
        "pass_fail": "PASS" if passed else "FAIL",
        "evidence": "outputs/test-log.txt",
    })
    print(f"{test_id}  {rows[-1]['pass_fail']}  {name}")

with open("outputs/validation-template.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=list(rows[0]))
    writer.writeheader()
    writer.writerows(rows)
with open("outputs/test-log.txt", "w", encoding="utf-8") as f:
    f.write("\n".join(log))

passed = sum(r["pass_fail"] == "PASS" for r in rows)
print(f"{passed} of {len(rows)} tests passed")
