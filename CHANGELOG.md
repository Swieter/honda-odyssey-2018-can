# Changes

## v2.0

- 32 proven signals now use the names in Honda's own diagnostic software. The full list of old and new names is in [`docs/honda-names.md`](docs/honda-names.md).
- `data/signals.csv` has two new columns: `name_source` (Honda, opendbc or ours) and `old_name`.
- New file `dbc/honda_odyssey_2018_powertrain_old_names.dbc`: the same map with the v1.0 names.
- `tools/decode.py --only` finds a signal by its new or old name.
- No positions, scales or statuses changed.

## v1.0

The first complete version, with the original names.
