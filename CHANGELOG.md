# Changes

## 2026-12-27

- Fuel level in 0x326: a recorded 15.038 gallon fill gives 0.119 gallons per count. A full tank is about raw 53, and 22 is the reading above the sender's range.

## 2026-12-26

- Scan tool on two drives, about 90,000 answers. PEDAL_GAS in 0x17C matches the scan tool's pedal positions, and the raw fuel level in 0x326 now has a formula for the scan tool's percent. `data/obd/live_values.csv` says for each value whether a broadcast signal matches it. Values with no match, such as ignition timing and fuel rail pressure, now say `no`.
- 32 proven signals now use Honda's official names. See [`docs/honda-names.md`](docs/honda-names.md).
- Every message and signal has a description. Codes and switches have a value list.
- New JSON file with the whole map: `json/honda_odyssey_2018.json`.
- 15 best guesses are now proven: wheel speeds in 0x255; front passenger belt, airbag and lamp in 0x305; FORWARD_DRIVING_MODE, ENABLE_MINI_CAR, ACC_ON, BRAKE_LIGHTS, THROTTLE_OPENING and CRUISE_DOWNSHIFT_1.
- 3 best guesses are now not tested, because they change only at start-up or when openpilot sends them: BRAKE_SYSTEM_ICON, OUTPUT_DISABLED and CRUISE_STATES.
- In `data/signals.csv`, the column `what` is now `description`, and `name_source` is new.
- Radar bus: all 36 messages are listed in the new `data/radar_messages.csv`, up from 16. New signals: the van's speed in 0x300 and 0x4FF (proven), a second object list in 0x410 to 0x417 and oncoming objects in 0x420 to 0x424 (best guesses). `data/radar_signals.csv` has a new `layout` column.
- CRUISE_PAUSED in 0x17C is proven. It is set by braking and by CANCEL on Honda's cruise, and stays 0 when openpilot cancels.
- New signal DRIVER_OVERRIDE in 0x0E4 (proven), found by comparing the map with every Honda file in opendbc again.
- More sources in `docs/references.md`, two requests to try in `docs/leads.md`, and a note on the body bus in the README.
- OIL_LIFE_DISTANCE in 0x454 stays a best guess. Its description now says what is known (it follows the oil life at about 161 per percent) and that the meaning is not confirmed.

## 2026-12-25

- First public version.
