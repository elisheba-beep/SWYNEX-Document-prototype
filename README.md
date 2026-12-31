# Task 04: Document Prototype

Swynex Embedded Systems Internship, Curriculum V2, simulated sensor monitor project.

**Goal:** document the virtual wiring and limitations of the monitor, without physical deployment.

> Nothing here has been built or measured on hardware. All data is synthetic practice data.

## Virtual wiring

Board: ESP32 development board (3.3 V).

```mermaid
flowchart LR
    V["Monitored DC rail<br/>0 to 100 V"] --> D["Divider<br/>100 kΩ top, 2.4 kΩ bottom"] --> P32["GPIO32"]
    L["Load current<br/>0 to 100 mA"] --> S["1 Ω low-side shunt"] --> A["Non-inverting op-amp, gain 23<br/>22 kΩ feedback, 1 kΩ to ground"] --> P33["GPIO33"]
    T["Power component<br/>-40 to 125 °C"] --> M["TMP36"] --> P34["GPIO34"]
    subgraph ESP32
        P32
        P33
        P34
    end
```

| Signal | Pin | Circuit | Voltage at pin | Conversion (mV at pin) |
|---|---|---|---|---|
| voltage | GPIO32 | 100 kΩ / 2.4 kΩ divider | 0 to 2.34 V | V = mV × 102.4 / 2.4 / 1000 |
| current | GPIO33 | 1 Ω shunt + op-amp (gain 23) | 0 to 2.30 V | mA = mV / 23 |
| temperature | GPIO34 | TMP36 | 0.10 to 1.75 V | °C = (mV − 500) / 10 |

Connection notes:
- All circuits share a ground with the ESP32. The monitored rail and load must therefore be non-isolated, low-voltage DC sources that can safely share it.
- TMP36 and op-amp are powered from 3.3 V. The op-amp must be a rail-to-rail type that works at 3.3 V (for example MCP6001).
- A 0.1 µF capacitor from each ADC pin to ground reduces noise.

## Design decisions

- **ESP32:** 3.3 V, enough ADC pins, runs MicroPython. All signals use ADC1, because ADC2 conflicts with Wi-Fi.
- **2.45 V design limit:** Espressif recommends about 150 to 2450 mV at the widest attenuation ([ADC documentation](https://docs.espressif.com/projects/esp-idf/en/release-v4.4/esp32/api-reference/peripherals/adc.html)).
- **TMP36:** linear output that covers the full temperature range, so no logarithms are needed.

### Change from Task 01
The Task 01 spec scaled 0 to 100 V onto 0 to 3.3 V. That exceeds the ESP32's recommended range, and 100 V could not be told apart from saturation. The divider now maps 100 V to **2.34 V**, leaving headroom up to about 104 V so slightly high readings can be detected. Sensor ranges and units are unchanged.

## Limitations

- **Low readings are unreliable:** below about 6.4 V, 6.5 mA or -35 °C the pin voltage is under 0.15 V. This includes valid values such as 0 V and 0 mA.
- **Headroom is small:** above about 104 V or 106 mA the reading leaves the recommended range.
- **No protection circuit:** the design has no clamp, fuse or isolation. Above about 141 V the voltage pin would exceed 3.3 V.
- **No calibration:** resistor, shunt, sensor and ADC errors are not measured or corrected.
- **Shunt effect:** the shunt drops up to 0.1 V on the load's ground side.
- **Not built:** the checker verifies the arithmetic and pin assignments only, not noise, timing or real component behaviour.
- **Carried over:** no hysteresis or debounce, FAULT is not latched, missed readings change no state, and the 1-hour interval is hard-coded.

## Setup and reproduction

macOS, zsh, Python 3.9.6, standard library only. From this folder:

```
python3 check_wiring.py inputs/wiring.csv
python3 convert.py
python3 run_tests.py
```

## Original-to-output workflow

1. `inputs/practice-data.csv` (unchanged, 24 records) and `inputs/wiring.csv` (the design).
2. `check_wiring.py` checks pins, missing fields and voltage limits.
3. `convert.py` validates each reading with the Task 01 `checker.py` (unchanged) and writes its pin voltage to `outputs/practice-voltages.csv`.
4. `run_tests.py` writes `outputs/validation-template.csv` and `outputs/test-log.txt`.

Missing values are never filled in.

## Files

| Path | Contents |
|---|---|
| inputs/synthetic/ | Two deliberately faulty wiring tables (T02, T03) |
| outputs/ | Validation table, test log, converted readings, screenshots |

The `status` field is not used by the wiring design.
