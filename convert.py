"""
Converts the practice readings into the voltage each ESP32 pin would see.
Usage: python3 convert.py
"""

import csv

from checker import check_record
from check_wiring import ADC_MIN_V, ADC_MAX_V, pin_volts

with open("inputs/wiring.csv", newline="", encoding="utf-8") as f:
    wiring = {row["sensor"]: row for row in csv.DictReader(f)}

results, seen_ids = [], set()
with open("inputs/practice-data.csv", newline="", encoding="utf-8") as f:
    for row in csv.DictReader(f):
        problems = check_record(row, seen_ids)
        out = {k: row[k] for k in ("sample_id", "sensor", "value")}
        out.update(gpio="", adc_volts="", note="; ".join(problems))
        if not problems:
            volts = pin_volts(wiring[row["sensor"]], int(row["value"]))
            out["gpio"] = wiring[row["sensor"]]["gpio"]
            out["adc_volts"] = f"{volts:.3f}"
            out["note"] = "ok" if ADC_MIN_V <= volts <= ADC_MAX_V else "outside ADC range"
        results.append(out)

with open("outputs/practice-voltages.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=list(results[0]))
    writer.writeheader()
    writer.writerows(results)

ok = sum(r["note"] == "ok" for r in results)
print(f"{len(results)} readings converted, {ok} within the recommended ADC range")
