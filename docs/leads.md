# Not solved yet

Signals and messages we have not worked out, with our best idea and a test for each. If you have a similar van and can run one, please open an issue with the result.

About 17% of the bits that change have no label. About 40% of those are in 0x440 and 0x64F, which send pages of values in turn.

## Signals in the map that need one good test

| Signal | Idea | Test |
|---|---|---|
| 0x13C ENGINE_TORQUE | Real torque, about 0.15 to 0.2 N m per count | A dyno. Air flow from a scan tool already supports it. |
| 0x33D SOLID_LANES, DASHED_LANES | The lane lines on the dash | Cruise main and LKAS on, note when the lines turn solid. |
| 0x465 ECO_LEVEL, 0x324 ECO_FLAG | The green ECO light, or cylinder shut-off | A passenger notes when the ECO light turns on and off at a steady speed. |
| 0x17C CRUISE_PAUSED | Waiting for RESUME | Find out why it stays on after some CANCEL presses and not others. |
| 0x17C CRUISE_DOWNSHIFT_2 | Cruise is holding the gear at 7th or lower | Cruise up a long hill and compare with the gear. |
| 0x1FA CHIME, FCW, AEB_STATUS, AEB_REQ_1 | Collision warnings and sounds from the camera | Note the time and the dash message when a warning happens. Don't provoke one. |
| 0x372 LOW_SPEED | Low speed, with a 15 second delay | Compare with speed on more drives. |
| 0x37C CRUISE_SPEED_OFFSET | Not known. The opendbc name does not fit. | None yet. |
| 0x1A4 TRACTION_CONTROL_ACTIVE, VSA_LAMP | Traction control and its flashing light | Note the time if the light ever flashes in normal driving. Don't provoke it. |
| 0x405 MASTER_WARNING | The general warning light | Doors are done. Note the light with other warnings. |
| 0x37C ACCEL_FROM_SPEED | Rate of change of speed | Two steady speed-ups and slow-downs on a flat road. |
| 0x339 AC_PRESSURE_RAW, 0x331 AC_CORE_TEMP_RAW | A/C pressure and cooling core temperature | A scan tool that shows A/C pressure, or gauges on the A/C service ports. |
| 0x389 TRIP_COUNTED | Emissions self-test trip counter | Read the in-use counters (service 09, item 08) before and after a drive of 15 minutes or more. The general count should go up by one. |
| 0x1EA YAW_ERROR | Turning compared with what the steering calls for | A steady circle in a wide, empty parking lot at low speed, both ways. |
| 0x440 BATTERY_CHARGE_LEVEL, BATTERY_REST_VOLTAGE_RAW | Percent full, and voltage at rest | A meter on the battery after the van has been parked overnight. |

## Unlabeled parts

| Where | What it does | Idea |
|---|---|---|
| 0x440, the rest of its pages | Charge totals, charge level and temperature are in the map. Page 0x24 byte 4 falls as the battery warms. Page 0x26 moves with charging. Page 0x23 hardly changes. | A charging voltage target, and other battery health values |
| 0x405 byte 6 bit 0 | Came on once during a drive and stayed on through the next start. The dash brightness was turned down from full at some point on that drive. | Dash brightness below full. Turn it up and down while parked to check. Honda's audio diagnostics list a flag for the brightness knob being above 90% with the parking lights on, so a flag like this exists. |
| 0x374 byte 5 bit 1 | On once for 7 seconds while parking | Not known |
| 0x0E5 byte 1 | Counts up after start-up, then stops | A power-up timer |
| 0x1B0 byte 5, 0x1A4 byte 2 bit 1 | Came on together once, for 0.14 seconds, while single wheels jumped in speed | Traction control or anti-lock brakes acting on a bump |
| 0x372 byte 0, bits 7 to 5 | All three switch together. Usually set with the A/C off, but sometimes with it on too | A climate setting |
| 0x454 byte 1 | Rose slowly from 238 to 251 over two weeks, with small moves up and down | Part of the oil life sum |
| 0x3D7 | Two fixed pages in turn | Fixed settings |
| 0x64F, 0x641 | 32 and 40 pages, the same on every drive | Fixed identification or settings, not live data |
| 0x039, 0x21E, 0x328, the rest of 0x3D9 | Change only around start-up | Self-check flags. 0x039 may be from the airbag unit. |

At least 46 of the changing bits in messages we do have labels for only change in the first 8 seconds, when every warning light is tested. Examples are 0x221 byte 1, five bits in 0x1B0 and byte 0 of 0x37B. They are probably warning lamps for faults this van has never had. A log from a van with a fault light on would be useful.

Honda's service information names twelve units that send on this bus (see the README). Two of them have no message assigned yet: the engine mount control unit and the CAN gateway. It also says the airbag unit sends a collision signal, the gauge module reports the state of the body bus to the engine computer, and the transmission computer reports its ignition supply. Those are candidates for the unknown ids, 0x039 among them.

## Radar bus clues from Honda's service information

Honda's pages give no message layouts. They do say what the radar reports to the camera. None of this is checked on the van.

| Clue | Where it may be |
|---|---|
| If horizontal aiming fails, the dash shows code 120, 122, 123 or 124 (page R005157). RADAR_STATE in 0x400 reads 121 on this van. | 121 is probably the "aimed and normal" value of the same code list |
| The radar sends the camera a functional code that says which vehicle it is built for. A wrong one sets a fault (page T006019). | The fixed contents of 0x510 and 0x511 |
| The radar reports dirt or low sensitivity, an aim that drifted while driving, and internal failure (pages T006021, T006025, T006026). | Bits in 0x400 or 0x301 that never change on a healthy van |
| The radar looks for vehicles only, 15 degrees left and right and 2 degrees up and down (page C006090). Pedestrians and oncoming vehicles are judged with the camera (page C006092). | Fits the track lists. The oncoming group in 0x420 to 0x424 is the radar tracking, not deciding |
| When cruise cancels itself the camera stores a reason: 83 radar detection unstable, 84 target too close, 85 rough or winding road, 87 stopped by VSA, and others from 80 to 99 (page T006044). | Not found on the bus yet. Worth comparing with DASHBOARD_ALERT in 0x374 and the cruise messages in 0x39F |

## Looked for and not found

- **Torque converter lockup.** No single bit follows it. Subtract TORQUE_CONVERTER_TURBINE_SPEED in 0x158 from ENGINE_SPEED in 0x17C: near zero means it is locked.
- **Cylinder shut-off.** No clear signal. See ECO_LEVEL above.
- **Not searched for yet:** radiator fan, idle speed target, dash brightness, clock, time since the engine was last off.

## Requests to try

Reported by others, not tried on this van:

- **Transmission fluid temperature:** service 22, value 2201, first data byte minus 40 in °C. Tested by VCMTUNER on a 2022 Odyssey ([source](https://www.vcmtuner.com/pages/torque-pro-app-enhanced-honda-pids-for-vcmtuner-and-vcmtuner-ii)).
- **Active cylinders:** service 22, value 2615, same source.
- The other Honda requests we know of are in [obd.md](obd.md) and [honda-names.md](honda-names.md).

## Senders on other Hondas

- On a 2016 to 2021 Civic, a gauge cluster on a bench sends 0x221, 0x296, 0x309, 0x326, 0x371, 0x372, 0x374, 0x37B, 0x3A1, 0x405, 0x428, 0x510 and 0x516 ([source](https://github.com/George117/Civic_IC_Video_Serializer)). `data/messages.csv` lists the gauge cluster as their likely sender here.
- On an Insight hybrid, the engine computer sends 0x17C, 0x1DC, 0x320, 0x324, 0x3D7, 0x40C, 0x454 and 0x465 ([source](https://github.com/JacobsMess/Insight-ZE2-battery-swap-and-IMA-system-overhaul)).
