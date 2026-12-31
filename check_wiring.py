"""
Checks a virtual wiring table for the simulated sensor monitor (ESP32).
Usage: python3 check_wiring.py inputs/wiring.csv
"""

import csv
import sys

from checker import SENSOR_RANGES

ADC1_PINS = {"32", "33", "34", "35", "36", "39"}  # ADC1 pins on common ESP32 dev boards
ADC_MIN_V = 0.15  # recommended ADC range at the widest attenuation
ADC_MAX_V = 2.45
NEEDED = {
    "divider": ["r_top_ohm", "r_bottom_ohm"],
    "shunt_amp": ["shunt_ohm", "r_feedback_ohm", "r_ground_ohm"],
    "tmp36": [],
}


def pin_volts(row, value):
    """Voltage at the ADC pin when the sensor reads `value` (V, mA or deg C)."""
    if row["circuit"] == "divider":
        top, bottom = float(row["r_top_ohm"]), float(row["r_bottom_ohm"])
        return value * bottom / (top + bottom)
    if row["circuit"] == "shunt_amp":
        gain = 1 + float(row["r_feedback_ohm"]) / float(row["r_ground_ohm"])
        return value / 1000 * float(row["shunt_ohm"]) * gain
    return (500 + 10 * value) / 1000  # TMP36


def units_at(row, volts):
    """Reverse of pin_volts (all three circuits are straight lines)."""
    zero = pin_volts(row, 0)
    return (volts - zero) / (pin_volts(row, 1) - zero)


def check(rows):
    errors, notes, used = [], [], {}
    for row in rows:
        sensor = row.get("sensor") or "(no sensor)"
        circuit = row.get("circuit") or ""
        if sensor not in SENSOR_RANGES:
            errors.append(f"{sensor}: unknown sensor")
            continue
        if circuit not in NEEDED:
            errors.append(f"{sensor}: unknown or missing circuit")
            continue
        missing = [f for f in ["gpio"] + NEEDED[circuit] if not row.get(f)]
        if missing:
            errors.append(f"{sensor}: missing {', '.join(missing)}")
            continue
        pin = row["gpio"]
        if pin not in ADC1_PINS:
            errors.append(f"{sensor}: GPIO{pin} is not an ADC1 pin")
        if pin in used:
            errors.append(f"{sensor}: GPIO{pin} already used by {used[pin]}")
        used[pin] = sensor

        low, high, unit = SENSOR_RANGES[sensor]
        at_low, at_high = pin_volts(row, low), pin_volts(row, high)
        print(f"{sensor:<12} GPIO{pin}  {low} to {high} {unit} -> {at_low:.2f} to {at_high:.2f} V")
        if at_high > ADC_MAX_V:
            errors.append(f"{sensor}: {at_high:.2f} V at {high} {unit} exceeds {ADC_MAX_V} V")
        if at_low < ADC_MIN_V:
            floor = units_at(row, ADC_MIN_V)
            notes.append(f"{sensor}: readings below {floor:.1f} {unit} are under {ADC_MIN_V} V (unreliable)")

    present = {row.get("sensor") for row in rows}
    for sensor in SENSOR_RANGES:
        if sensor not in present:
            errors.append(f"{sensor}: not wired")
    return errors, notes


def main():
    if len(sys.argv) != 2:
        print("Usage: python3 check_wiring.py <wiring.csv>")
        sys.exit(2)
    print(f"Checking: {sys.argv[1]}")
    with open(sys.argv[1], newline="", encoding="utf-8") as f:
        errors, notes = check(list(csv.DictReader(f)))
    for note in notes:
        print(f"LIMITATION  {note}")
    for error in errors:
        print(f"ERROR       {error}")
    print(f"RESULT: {'FAIL' if errors else 'PASS'} ({len(errors)} errors)")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
