# 2018 Honda Odyssey CAN map

CAN bus messages and signals for the 2018 Honda Odyssey, with a definition, value list and status for each one. It comes as DBC, JSON and CSV files, plus pages to read.

- **Van:** US 2018 Odyssey EX-L, 3.5 L V6, 9-speed automatic. The 2019 and 2020 US models are probably close, because [openpilot](https://github.com/commaai/openpilot) treats all three years as one car. The 2021 update uses different electronics.
- **Data:** 24 recordings, about 20 hours, including two parked tests. Made with a [comma four](https://comma.ai/shop/comma-four) connected at the front camera.
- **Coverage:** 78 messages on the main bus. 55 have at least one signal, 259 signals in all. 23 are unknown. The radar bus has 36 messages, and 32 have a signal.

## Terms

| Term | Meaning |
|---|---|
| CAN bus | The two-wire network the van's computers use to talk to each other. |
| Powertrain bus | The main bus in this map. The files also call it can0. |
| Radar bus | A separate bus between the front radar and the camera (can1). |
| Message | One packet of up to 8 bytes that a computer sends again and again. Its id, such as `0x17C`, says what it carries. |
| Signal | One value inside a message, such as engine speed. It takes up a fixed set of bits. |
| Raw value | The number in those bits. Real value = raw x scale + offset. |
| Value list | What each raw value means, for signals that are codes or switches. Example: 1 = P, 2 = R. |
| Counter and checksum | Bits at the end of most messages that show if one was lost or damaged. |
| Page | Some messages take turns carrying different data. Byte 0 is the page number. |
| Broadcast | Sent all the time without being asked. Listening is enough. |
| Request | A question a scan tool sends. The computer answers only then. |
| DBC | The standard file format for describing CAN messages and signals. |

## Files

For programs:

| File | Contents |
|---|---|
| [`dbc/honda_odyssey_2018_powertrain.dbc`](dbc/honda_odyssey_2018_powertrain.dbc) | Main bus. Opens in cantools, SavvyCAN, Cabana and other CAN tools. |
| [`dbc/honda_odyssey_2018_radar.dbc`](dbc/honda_odyssey_2018_radar.dbc) | Radar bus: 36 messages. The tracked objects and the van's speed are decoded. |
| [`json/honda_odyssey_2018.json`](json/honda_odyssey_2018.json) | Both buses with everything we know about each signal. |
| [`data/`](data) | The source tables (CSV). [`data/README.md`](data/README.md) explains every column. |

To read:

| Page | Contents |
|---|---|
| [`docs/messages.md`](docs/messages.md) | Every message and signal: definition, position, scale, value list, status and evidence. |
| [`docs/obd.md`](docs/obd.md) | Values the van gives only on request: scan tool data, trouble codes and Honda's own requests. |
| [`docs/honda-names.md`](docs/honda-names.md) | Signals matched with the names in Honda's diagnostic software. |
| [`docs/how-it-was-checked.md`](docs/how-it-was-checked.md) | The tests behind the proven signals. |
| [`docs/leads.md`](docs/leads.md) | What is still unknown, and tests that could settle it. |
| [`docs/references.md`](docs/references.md) | Sources and licenses. |
| [`CHANGELOG.md`](CHANGELOG.md) | What changed, by date. |

Tools and samples:

| File | Contents |
|---|---|
| [`tools/decode.py`](tools/decode.py) | Decodes a recording into signal values. |
| [`tools/obd.py`](tools/obd.py) | Decodes scan tool requests and answers, and looks up trouble codes. |
| [`tools/build.py`](tools/build.py) | Makes the DBC, JSON and docs files from `data/`. |
| [`tests/`](tests) | Checks that the files agree with each other. |
| [`data/example_broadcast.log.gz`](data/example_broadcast.log.gz) | One minute of both buses, parked and idling. Seven ids are left out: the VIN, two odometer messages, three we can't fully read, and one that looks like a radar unit code. |
| [`data/obd/example_session.log`](data/obd/example_session.log) | Scan tool requests and answers from a parked test. |

## Status

| Status | Meaning | Signals |
|---|---|---|
| Proven | Checked on this van against something independent, such as GPS, a scan tool, the dash, or buttons pressed at known times. Two signals rest only on openpilot using them every day: STEER_TORQUE in 0x0E4 and STEER_STATUS in 0x18F. | 181 |
| Best guess | Fits what we saw, but is not checked well enough. | 44 |
| Not tested | Comes from opendbc. It never changed on this van, or only at start-up, so we can't say if it works here. | 34 |

About 1,270 data bits on the main bus changed at least once. 70% of them are in proven signals, 12% in best guesses, and 17% are unexplained.

## Names

Every signal says where its name comes from.

| Name from | Meaning | Signals |
|---|---|---|
| Honda | Official. From Honda's diagnostic software, as published in [HondaDiagnosticSuite](https://github.com/huhwhatbruh/HondaDiagnosticSuite). Matched by meaning, not yet confirmed by asking the van. | 32 |
| opendbc | Not official. From comma's [opendbc](https://github.com/commaai/opendbc). | 141 |
| ours | Not official. We found no other name. | 85 |

Message names are not official. They come from opendbc or from us.

## Common signals

All of these are broadcast on the main bus.

| You want | Message | Where | Notes |
|---|---|---|---|
| Speed | 0x158 | bytes 0-1, x 0.01 km/h | GPS reads 0.7% higher |
| Engine rpm | 0x17C | bytes 2-3 | 0x158 has transmission speed instead |
| Gear | 0x1A3 | byte 1, low 4 bits | 1 to 9, 10 is Reverse. Byte 0 has the gear engaged right now. |
| Paddle shift gear | 0x1A3 | byte 1, high 4 bits | 0 when automatic |
| Shifter position | 0x1A3 | byte 4, low 4 bits | 1 P, 2 R, 3 N, 4 D, 10 S |
| Gas pedal | 0x17C | byte 0 | Driver only |
| Gas asked for | 0x13C | byte 4 | Driver or cruise |
| Throttle plate | 0x389 | byte 2, x 0.392% | Near 14% when closed |
| Engine load | 0x389 | byte 0, x 0.392% | Same as scan tool value 04 |
| Engine torque | 0x13C | bytes 0-1, signed | Best guess, roughly 0.15 to 0.2 N m per count |
| Brake pedal | 0x1A4 | bytes 0-1, x 0.015625 - 1.61 | |
| Steering angle | 0x156 | bytes 0-1, signed, x -0.1 deg | Left is positive |
| Turn rate, sideways and forward g | 0x094 | three 10-bit values | Measured by sensors |
| Doors and tailgate | 0x405 | bytes 4-5 | |
| Door locks | 0x309 | byte 6, top 2 bits | 1 unlocked, 2 locked |
| Parking brake | 0x326 | byte 3 bit 5 | |
| Lights and wipers | 0x374, 0x37B | | Switches in 0x374, what is running in 0x37B |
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

## Use it

With Python and nothing else to install:

```
python3 tools/decode.py data/example_broadcast.log.gz --interface can0
python3 tools/decode.py my_drive.log --only ENGINE_SPEED
python3 tools/obd.py data/obd/example_session.log
python3 tools/obd.py --code P0420
```

`my_drive.log` is what `candump -L can0` writes.

With [cantools](https://github.com/cantools/cantools):

```python
import cantools
db = cantools.database.load_file("dbc/honda_odyssey_2018_powertrain.dbc")
print(db.decode_message(0x17C, bytes.fromhex("000002CC00000000")))
```

With the JSON file:

```python
import json
car = json.load(open("json/honda_odyssey_2018.json"))
for message in car["buses"][0]["messages"]:
    for signal in message["signals"]:
        print(message["id"], signal["name"], signal["description"])
```

## Before you share a recording

A recording contains your VIN. Message 0x40C repeats it as text, and scan tool answers on 0x18DAF110 can hold it too. 0x516 and 0x428 hold the odometer. Remove these first.

## Safety

This map is for reading. Some of these messages steer, brake or control engine power, and sending them on a real car can hurt people. Nothing in this repository sends anything.

## Bus details

- **Checksum and counter:** the last byte of most messages has a 4-bit checksum in its low half and a 2-bit counter above it. `honda_checksum` in [`tools/decode.py`](tools/decode.py) shows the sum. 0x1D0 has no counter. 0x255 has an 8-bit counter in byte 6, and a last byte that makes all 8 bytes add up to a multiple of 256.
- **Byte order:** high byte first, except the two battery messages, 0x367 and 0x440.
- **Senders:** the camera sends 0x0E4, 0x1FA, 0x30C, 0x33D, 0x35E, 0x39F, 0x640 and 0x641. They disappear when comma's relay disconnects the camera. Other senders in the tables are guesses. Some of them lean on Honda's service information, and the notes column says where.
- **OBD port:** scan tool traffic shows up on this bus. We did not check whether the broadcast messages reach the OBD port.
- **Networks, from Honda's service information, not checked on this van:**
  - This map covers the bus Honda calls F-CAN A, 500 kbps. The units that send on it are the engine computer, transmission computer, brake and stability unit, power steering, steering angle sensor, airbag unit, shifter, gauge module, body control module, engine mount unit, camera and a CAN gateway.
  - Vans with the camera have that gateway between F-CAN A and the OBD port. Pins 6 and 14 of the port go only to the gateway.
  - A second bus, F-CAN B, links only the engine computer, transmission computer, brake unit and shifter. It is not at the camera or the OBD port, so nothing here shows it.
  - The body bus, B-CAN, runs at 125 kbps. The gauge module, body control module and camera are on both it and F-CAN A. At the camera connector it is on pins 6 and 17.
  - The radar has its own link to the camera and is not on F-CAN A.

## Differences from opendbc

These opendbc entries do not fit this van. They may be right on other Hondas.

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

## Not on this bus

We looked for these and did not find them in the broadcast data:

- **Body:** hazard flashers, horn, power windows, back row seat belts, seat memory, seat heaters, cabin temperature, fan, fog lights, rear wiper and washer, steering wheel volume.
- **Trip computer:** trip meters, average mpg, range.
- **Driver aids:** blind spot warning lights, speed limit signs.
- **Engine:** air flow and intake pressure. This van gives both on request, see [`docs/obd.md`](docs/obd.md).

Many of these are probably on Honda's separate body bus, which we were not connected to. Others report that it runs at 125 kbps with 29-bit ids and is not at the OBD port ([sources](docs/references.md#read-not-copied)). We have not checked that on this van.

## Change the map

Edit the CSV files in `data/`, then run:

```
python3 tools/build.py
python3 -m unittest discover tests
```

To mark a signal proven, say in the `evidence` column what it was compared with.

## About

Made by [Swieter](https://github.com/Swieter), who owns the van and ran the tests, and [Claude](https://claude.com), Anthropic's AI, which did most of the log analysis and wrote the files. It started because the van surged on the highway with openpilot, and there was no complete public map to help find out why. Not connected to Honda or comma.ai.

"Build awesome things, with great people, have fun and make money." [www.swieter.net](https://www.swieter.net)

## License

MIT, see [LICENSE](LICENSE), with these exceptions:

- `data/third_party/` keeps the licenses of its sources. The OBDb table there and in `docs/obd.md` is CC BY-SA 4.0.
- Honda's names belong to Honda.

Many positions, scales and names come from [opendbc](https://github.com/commaai/opendbc) (MIT, Copyright (c) 2020 Comma.ai, Inc.), commit `8dfad63`. The `source` column in `data/signals.csv` says which. [`docs/references.md`](docs/references.md) lists every source.
