# Source tables

The DBC, JSON and docs files are made from these CSV files by `tools/build.py`. Files are UTF-8 with a header row. Ids are hex text such as `0x17C`.

## messages.csv

One row for each message on the main bus.

| Column | Meaning |
|---|---|
| `bus` | 0, the main bus |
| `id` | Message id |
| `message` | Message name. Not official. |
| `description` | What the message carries |
| `bytes` | Length |
| `hz` | Messages per second |
| `likely_sender`, `sender_status` | Which computer sends it, and whether that is `proven` or a `guess` |
| `counter`, `checksum` | `yes` if the last byte has the usual Honda counter or checksum |
| `best_status` | Status of its best signal, or `unknown` |
| `data_changes` | `no` if nothing but the counter and checksum ever changed |
| `changing_bits_mask` | Hex, first byte on the left. A bit is 1 if it ever changed. |
| `unlabeled_changing_bits` | How many changing bits have no signal |
| `notes` | Anything else |

## signals.csv

One row for each signal on the main bus.

| Column | Meaning |
|---|---|
| `bus`, `id`, `message` | The message it is in |
| `signal` | Signal name |
| `description` | What the signal is |
| `start_bit`, `length` | Position, numbered as in a DBC file: byte x 8 + bit, with bit 7 the highest. For `big`, the start is the highest bit. For `little`, the lowest. |
| `byte_order` | `big` (high byte first) or `little` |
| `signed` | 1 if it can be negative (two's complement) |
| `scale`, `offset`, `unit` | Value = raw x scale + offset, in this unit |
| `page` | Page number in hex, if the signal is only on one page |
| `status` | `proven`, `guess` or `untested` |
| `evidence` | How we know |
| `source` | Who worked out the position and scale: `opendbc` or `this project` |
| `name_source` | Whose name it is: `Honda`, `opendbc` or `ours` |

## values.csv

What each raw value means, for signals that are codes or switches.

| Column | Meaning |
|---|---|
| `id`, `signal` | The signal |
| `value` | Raw value, decimal |
| `meaning` | What it means |
| `source` | `this project` if we worked it out on this van. `opendbc` if it comes from there; not every one has been seen here. |

## radar_messages.csv

One row for each of the 36 messages on the radar bus.

| Column | Meaning |
|---|---|
| `id`, `message`, `description` | The message |
| `bytes`, `hz` | Length, and times sent per second |
| `layout` | Which rows of `radar_signals.csv` describe it. Empty if it has no signal yet. |
| `counter`, `checksum` | `yes` for all of them |
| `best_status` | Status of its best signal, or `unknown` |
| `notes` | Anything else seen |

## radar_signals.csv

The signals on the radar bus. Messages with the same `layout` share the same signals, so each layout is listed once. The other columns are the same as in `signals.csv`.

| Layout | Messages |
|---|---|
| `track` | `0x430` to `0x439` and `0x440` to `0x445`, the 16 objects openpilot reads |
| `second_list` | `0x410` to `0x417` |
| `oncoming` | `0x420` to `0x424` |
| `speed` | `0x300` and `0x4FF` |
| `diagnostic` | `0x400` |

## honda_names.csv

Signals matched with Honda's diagnostic software: Honda's name and unit, the module that has the value, the service 22 request for it, and whether we have checked the match on this van.

## obd/

Answers this van gave to a scan tool, and how to read them.

| File | Contents |
|---|---|
| `modules.csv` | Computers that answer, with their addresses and software versions |
| `live_values.csv` | Service 01 values, with position, scale and the matching broadcast signal |
| `status_values.csv` | Status, codes and identification |
| `monitor_results.csv` | Service 06 emissions test results |
| `software_versions.csv` | Software versions seen on 2018 to 2020 vans |
| `example_session.log` | One session. The VIN and the distance since codes were cleared are taken out. |

## third_party/

Tables from other projects, each with its license. See [`docs/references.md`](../docs/references.md).

## json/honda_odyssey_2018.json

The JSON file in [`json/`](../json) holds the same data in one file:

- `buses`: `powertrain` and `radar`, each with `messages`.
- Each message has `id`, `id_decimal`, `name`, `description`, `bytes`, `per_second`, `counter`, `checksum`, `status` and `signals`.
- Each signal has `name`, `description`, `start_bit`, `length`, `byte_order`, `signed`, `scale`, `offset`, `status` and `evidence`. When they apply, it also has `unit`, `page`, `source`, `name_source`, `values` and `honda`.
- `page` is a decimal number here.
