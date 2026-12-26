# Changes

## 2026-12-26

- 32 proven signals now use Honda's official names. See [`docs/honda-names.md`](docs/honda-names.md).
- Every message and signal has a description. Codes and switches have a value list.
- New JSON file with the whole map: `json/honda_odyssey_2018.json`.
- 15 best guesses are now proven: wheel speeds in 0x255; front passenger belt, airbag and lamp in 0x305; FORWARD_DRIVING_MODE, ENABLE_MINI_CAR, ACC_ON, BRAKE_LIGHTS, THROTTLE_OPENING and CRUISE_DOWNSHIFT_1.
- 3 best guesses are now not tested, because they change only at start-up or when openpilot sends them: BRAKE_SYSTEM_ICON, OUTPUT_DISABLED and CRUISE_STATES.
- In `data/signals.csv`, the column `what` is now `description`, and `name_source` is new.

## 2026-12-25

- First public version.
