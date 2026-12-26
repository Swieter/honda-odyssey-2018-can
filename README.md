# 2018 Honda Odyssey CAN map

CAN bus decode for the 2018 Honda Odyssey: DBC files and signal tables for speed, rpm, gear, fuel, doors, tire pressure, cruise control and more. It also covers what the van answers when a scan tool asks, and what its trouble codes mean.

I recorded 19 drives (about 13 hours) and two parked tests in my own van, a US 2018 Odyssey EX-L with the 3.5 L V6 and 9-speed automatic, using a [comma four](https://comma.ai/shop/comma-four). Each signal is marked proven, best guess or not tested, so you know what to trust.

The 2019 and 2020 US vans are probably very close, since [openpilot](https://github.com/commaai/openpilot) treats 2018 to 2020 as one car. The 2021 refresh uses different electronics, so don't expect this to fit it.

Made by [Swieter](https://github.com/Swieter) and [Claude](https://claude.com), Anthropic's AI. Swieter owns the van, recorded the drives, ran the in-van tests and maintains this repo. Claude did most of the log analysis and wrote the files. Not connected to Honda or [comma.ai](https://comma.ai).

## Why this exists

My van surged on the highway while openpilot was driving, and I needed to read its CAN bus to find out why. I couldn't find a complete public map for it, so I made one. I also geek out on collecting and analyzing analytics and telemetry. I'm sharing the map so other Odyssey owners don't have to start from zero.

I like to "Build awesome things, with great people, have fun and make money". More at [www.swieter.net](https://www.swieter.net).

## Broadcast or inquiry

The van's data comes in two kinds, and this repo keeps them apart.

| Kind | What it means | Where to look |
|---|---|---|
| Broadcast | The van sends it all the time. A device that only listens can read it. | [`docs/messages.md`](docs/messages.md) and the DBC files |
| Inquiry | A module sends it only when something asks, such as a scan tool. It is not in a normal recording. | [`docs/obd.md`](docs/obd.md) |

A few values come both ways, such as engine rpm and coolant temperature. The live values table in `docs/obd.md` shows which ones we have matched.

## What is here

| File | What it is |
|---|---|
| [`dbc/honda_odyssey_2018_powertrain.dbc`](dbc/honda_odyssey_2018_powertrain.dbc) | The map for the main bus. Opens in cantools, SavvyCAN, Cabana and similar tools. Each signal's comment starts with its status. |
| [`dbc/honda_odyssey_2018_powertrain_old_names.dbc`](dbc/honda_odyssey_2018_powertrain_old_names.dbc) | The same map with the signal names from v1.0, for tools already built on them. |
| [`dbc/honda_odyssey_2018_radar.dbc`](dbc/honda_odyssey_2018_radar.dbc) | The 16 objects the front radar tracks, on its own bus. |
| [`docs/messages.md`](docs/messages.md) | The same map to read: every message, every signal, and how we know. |
| [`docs/obd.md`](docs/obd.md) | What the van answers over OBD: modules, live values, codes, and Honda's own requests. |
| [`docs/how-it-was-checked.md`](docs/how-it-was-checked.md) | The tests behind the "proven" labels, and what is still open. |
| [`docs/honda-names.md`](docs/honda-names.md) | What Honda's own diagnostic software calls 42 of these values, which question asks for each, and the old name of every signal we renamed. |
| [`CHANGELOG.md`](CHANGELOG.md) | What changed in each version. |
| [`docs/leads.md`](docs/leads.md) | What is still unexplained, our ideas, and tests to settle them. |
| [`docs/references.md`](docs/references.md) | Other public sources, what we copied from them, and their licenses. |
| [`data/`](data) | The source tables (CSV). The DBC files, `docs/messages.md`, `docs/obd.md` and `docs/honda-names.md` are built from these. |
| [`data/example_broadcast.log.gz`](data/example_broadcast.log.gz) | One minute of everything on the main bus (can0) and radar bus (can1), parked and idling. Seven ids are left out: the VIN, the two odometer messages, three we can't fully read, and one from the radar that looks like a unit code. |
| [`data/obd/example_session.log`](data/obd/example_session.log) | Every scan tool question and answer from the parked test. |
| [`tools/decode.py`](tools/decode.py) | Decodes a `candump` log. Plain Python, nothing to install. |
| [`tools/obd.py`](tools/obd.py) | Decodes scan tool questions and answers in a log, and looks up trouble codes. |

## What the labels mean

The labels and counts here cover broadcast data only.

| Label | Meaning | Signals |
|---|---|---|
| Proven | Checked on this van against something independent: GPS, a gyro, the fuel pump, a scan tool, button presses at known times, the dash display. Also used where openpilot relies on the signal to drive this van every day; 11 of them rest on that alone. | 164 |
| Best guess | It fits what we saw, but nobody has checked it properly. Includes signals from opendbc that change on this van and that we did not test ourselves. | 62 |
| Not tested | Copied from opendbc. It never changed in our drives, or only in the start-up lamp check, so we cannot say whether it works on this van. | 32 |

Of the 78 message ids on the main bus, 55 have at least one signal here and 23 are still unknown. 17 ids never changed at all apart from their counter and checksum.

Counting bits instead of messages: about 1,270 data bits on the main bus changed at least once in the recordings. About 66% are proven, 17% are best guesses and 17% are unexplained. [`docs/leads.md`](docs/leads.md) lists the open ones, our best idea for each, and how to test it.

Of the 23 unknown messages, 16 have never changed apart from their counter and checksum, so there is nothing in them to decode yet.

## Who named the signals

Where we know what Honda calls a value, and the signal is proven, the map uses Honda's name. Everything else says whose name it is.

| Name from | What it means | Signals |
|---|---|---|
| Honda | The name in Honda's own diagnostic software, as published in [HondaDiagnosticSuite](https://github.com/huhwhatbruh/HondaDiagnosticSuite). We matched it by meaning and have not yet confirmed the match by asking the van. | 32 |
| opendbc | The name comma's opendbc project uses. Not official. | 141 |
| ours | We made it up, because we found no other name. | 85 |

The 32 Honda names are new in v2.0, so tools built on the first version need the new names or the old-names DBC file. [`docs/honda-names.md`](docs/honda-names.md) lists both.

## The useful ones

Everything in this table is broadcast.

| You want | Message | Where | Notes |
|---|---|---|---|
| Speed | 0x158 | bytes 0-1, x 0.01 km/h | GPS reads 0.7% higher |
| Engine rpm | 0x17C | bytes 2-3 | Not 0x158, see below |
| Gear | 0x1A3 | byte 1, low 4 bits | 1 to 9, 10 is Reverse. Byte 0 has the gear engaged right now. |
| Paddle shift gear | 0x1A3 | byte 1, high 4 bits | 0 when automatic |
| Shifter position | 0x1A3 | byte 4, low 4 bits | 1 P, 2 R, 3 N, 4 D, 10 S |
| Gas pedal | 0x17C | byte 0 | Your foot |
| Gas asked for | 0x13C | byte 4 | Foot or cruise |
| Throttle plate | 0x389 | byte 2, x 0.392% | Near 14% when closed |
| Engine load | 0x389 | byte 0, x 0.392% | Same as scan tool value 04 |
| Engine torque | 0x13C | bytes 0-1, signed | Best guess, roughly 0.15 to 0.2 N m per count |
| Brake pedal | 0x1A4 | bytes 0-1, x 0.015625 - 1.61 | |
| Steering angle | 0x156 | bytes 0-1, signed, x -0.1 deg | Left is positive |
| Turn rate, sideways and forward g | 0x094 | three 10-bit values | Real sensors, see below |
| Doors and tailgate | 0x405 | bytes 4-5 | |
| Door locks | 0x309 | byte 6, top 2 bits | 1 unlocked, 2 locked |
| Parking brake | 0x326 | byte 3 bit 5 | |
| Lights and wipers | 0x374, 0x37B | see the full map | Switch in the first, what is running in the second |
| Coolant, intake air | 0x324 | bytes 0 and 1, minus 40 C | |
| Fuel level | 0x326 | byte 1 | Higher means emptier. Swings while driving, see [fuel level](docs/how-it-was-checked.md#fuel-level-while-driving) |
| Fuel used | 0x324 | bytes 2-3, x 0.1 mL | Wraps, so add up the steps |
| Tire pressures | 0x335 | bytes 0-3, x 2 kPa | Front right, front left, rear right, rear left |
| Outside temperature | 0x374 | byte 0, minus 40 C | Reads high when parked with a warm engine |
| Outside light | 0x374 | byte 3 | 0 is dark, 231 is daylight. Runs the automatic headlights |
| Oil life | 0x454 | byte 0, percent | |
| Battery voltage | 0x367 | bytes 3-4, low byte first, x 0.001 V | Low 14 bits |
| Battery current | 0x367 | bytes 0-2, low byte first, x 0.001 - 2000 A | Negative is draining |
| Battery charge in and out | 0x440, page 0x32 | bytes 3-4 and 5-6, low byte first, / 1024 Ah | Running totals. Only when byte 0 is 0x32 |
| Road slope | 0x324 | byte 5, signed, about 7 counts per 1% | Uphill is positive, 0 when stopped |
| Wheel turning, each wheel | 0x19B | bytes 0-3 | Front left, front right, rear left, rear right |
| Set speed | 0x324 | byte 4, km/h | |
| Following distance, car ahead | 0x30C | byte 5, top 4 bits | |

## Where this van differs from opendbc

The starting point was the Honda files in [opendbc](https://github.com/commaai/opendbc). These entries did not hold up on this van. They may still be right on other Hondas.

| Message | opendbc says | On this van |
|---|---|---|
| 0x094, first 10 bits | LAT_ACCEL | Turn rate (yaw rate), 0.2437 degrees per second per count. Sideways acceleration is a separate value in bytes 2-3 that opendbc does not list. |
| 0x094 LONG_ACCEL | 0.02 m/s² per count | 0.0488 m/s² per count |
| 0x158, bytes 2-3 | ENGINE_RPM | Transmission input speed. It reads 0 when stopped in Drive with the engine running. |
| 0x1EA LAT_ACCEL | Sideways acceleration | Does not follow sideways acceleration at all |
| 0x324, bytes 0-1 | Speed on the dash, km/h and mph | Coolant and intake air temperature, checked with a scan tool. They do not follow speed. |
| 0x1A3 gear, Reverse | 13 | 10 |
| 0x1B0 CONTROLLED_STANDSTILL | Held at a stop | A copy of COMPUTER_BRAKING in 0x1A4 |
| 0x1A4 BRAKE_HOLD_ACTIVE | Brake hold working | On only for 2 seconds after start-up |

## Not found on this bus

Hazard flashers, horn, power windows, steering wheel volume, back row seat belts, seat memory, seat heaters, cabin temperature and fan settings, fog lights, rear wiper and washer, blind spot warning lights, trip meters, average mpg and range, air flow and intake pressure. We looked for each one in the broadcast data. For the blind spot lights, we compared every bit with 236 passes seen by the front radar over about 15 hours of highway driving, and none followed them. Speed limit and stop signs are not there either: the camera message that carries them on some other Hondas (0x35E) was all zeros for 17 hours of driving. Many body functions on a Honda live on a separate, slower body bus that we did not have a connection to.

Three of these can be had by asking. See [`docs/obd.md`](docs/obd.md).

- Air flow and intake pressure: this van answered a normal scan tool with both.
- Range: [OBDb](https://github.com/OBDb/Honda-Odyssey) has a Honda-specific request for it, with answers recorded from a 2018 Odyssey. We have not asked this van.

OBDb also has requests for tire temperatures and transmission fluid temperature, which we have not found in the broadcast data. We have not tried those on this van either. We have not found a request for the rest of the list.

## Try it

```
python3 tools/decode.py data/example_broadcast.log.gz --interface can0
python3 tools/decode.py my_drive.log --only ENGINE_SPEED
python3 tools/obd.py data/obd/example_session.log
python3 tools/obd.py --code P0420
```

The log is what `candump -L can0` writes. With [cantools](https://github.com/cantools/cantools):

```python
import cantools
db = cantools.database.load_file("dbc/honda_odyssey_2018_powertrain.dbc")
print(db.decode_message(0x17C, bytes.fromhex("000002CC00000000")))
```

## Before you share a log: it contains your VIN

Message 0x40C repeats the van's VIN as plain text every 20 seconds or so. 0x516 is your odometer. If a scan tool was plugged in, its answers on 0x18DAF110 can hold the VIN too. Remove 0x40C, or overwrite it, before you post a raw log anywhere.

## Listening only

This map is for reading. Several of these messages steer, brake or control engine power. Sending them on a real car can hurt people. Nothing in this repository sends anything.

## How the bus works

- Messages end with a 4-bit checksum in the low half of the last byte and a 2-bit counter just above it. The two exceptions are 0x255, which has its own 8-bit counter in byte 6 and a last byte that makes all 8 bytes add up to a multiple of 256, and 0x1D0, which has the checksum but no counter. `honda_checksum` in [`tools/decode.py`](tools/decode.py) shows the sum.
- Values are big-endian (high byte first). The exceptions are the two battery messages, 0x367 (voltage and current) and 0x440 (charge and temperature).
- We tapped the bus at the front camera with comma's harness. A scan tool plugged into the OBD port shows up here too: its requests are 0x18DB33F1, 0x18DA10F1 and 0x18DA1EF1, and the engine and transmission answer on 0x18DAF110 and 0x18DAF11E. We did not check whether the everyday messages are visible at the OBD port.
- The camera unit sends 0x0E4, 0x1FA, 0x30C, 0x33D, 0x35E, 0x39F, 0x640 and 0x641. We know this because they disappear from the car side when comma's relay disconnects the camera. The other senders in the tables are guesses.

## Changing the map

Edit the CSV files in `data/`, then:

```
python3 tools/build.py
python3 -m unittest discover tests
```

A change from best guess to proven should say in the `evidence` column what it was compared with.

## License

MIT, see [LICENSE](LICENSE), except for the folders in `data/third_party/`, which keep the licenses of their sources. The MIT license also does not cover Honda's names, listed in `data/honda_names.csv` and `docs/honda-names.md` and used for 32 signals in the map. The Honda values from OBDb are CC BY-SA 4.0, and so is the table of them in `docs/obd.md`. [`docs/references.md`](docs/references.md) has the details. Many names, positions and scales come from [opendbc](https://github.com/commaai/opendbc) (MIT, Copyright (c) 2020 Comma.ai, Inc.), compared against commit `8dfad63`. The `source` column in `data/signals.csv` says which. The lead that 0x40C carries the VIN came from the [Honda Odyssey CAN findings](https://carloop.github.io/community/t/honda-odyssey-can-findings/410.html) thread about a 2014 van.
