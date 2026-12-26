# Open leads

What is still unexplained on the main bus, our best idea for each, and the test that would settle it. Everything here is a guess unless it says otherwise. If you have a similar van and can run one of these, please open an issue with the result.

About 24% of the bits that change have no label. Most of them sit in 0x440 and 0x64F, which send pages of values in turn.

## Signals in the map that need one good test

| Signal | Idea | Test |
|---|---|---|
| 0x367 BATTERY_CURRENT | Battery sensor current | Engine off, ignition on. Switch the low beams and the rear defrost on and off. Each should pull it down by a steady amount. |
| 0x389 THROTTLE_PLATE | Scan tool value 11 | Show it on a scan tool while driving and compare. Two readings near idle already match. |
| 0x17C THROTTLE_OPENING | The same plate, measured from closed | Same drive. |
| 0x13C ENGINE_TORQUE | Real torque, about 0.2 N m per count | Scan tool load, air flow and timing on a drive, or a dyno. |
| 0x33D SOLID_LANES, DASHED_LANES | The lane lines on the dash | Cruise main and LKAS on, note when the lines turn solid. |
| 0x465 ECO_LEVEL, 0x324 ECO_FLAG | The green ECO light, or cylinder shut-off | A passenger notes when the ECO light turns on and off at a steady speed. |
| 0x17C CRUISE_PAUSED | RESUME is available | Set cruise, brake, resume, cancel, main off, with times. |
| 0x17C CRUISE_DOWNSHIFT_1 and _2 | Cruise asking for a lower gear | Cruise up a long hill and note the shifts. |
| 0x1A4 TRACTION_CONTROL_ACTIVE, VSA_LAMP | Traction control and its flashing light | Note the time if the light ever flashes in normal driving. Don't provoke it. |
| 0x405 MASTER_WARNING | The general warning light | Open one door at a time, parked. |
| 0x37C ACCEL_FROM_SPEED | Rate of change of speed | Two steady speed-ups and slow-downs on a flat road. |
| 0x339 AC_PRESSURE_RAW, 0x331 AC_CORE_TEMP_RAW | A/C pressure and cooling core temperature | A scan tool that shows A/C pressure, or gauges on the A/C service ports. |
| 0x389 TRIP_COUNTED | Emissions self-test trip counter | Read the in-use counters (service 09, item 08) before and after a drive of 15 minutes or more. The general count should go up by one. |

## Unlabeled parts

| Where | What it does | Idea |
|---|---|---|
| 0x440 | Pages of values. Page 0x3A byte 1 moves slowly and fits a temperature with 40 subtracted. | Battery sensor details: temperature, charge state, health |
| 0x0E5 byte 1 | Counts up after start-up, then stops | A power-up timer |
| 0x1EA bytes 0-1 | Moves all the time. Not sideways or forward acceleration, turn rate or steering. | Road slope or a vertical sensor |
| 0x1B0 byte 5 | Changes on drives, no match found | Stability unit internals |
| 0x324 byte 5 | Changes on drives, no match found | Something in the engine or cruise computer |
| 0x454 byte 1 | Changes rarely | Next service code |
| 0x3A1 byte 1, bits 7 and 6 | No match found | Light or wiper unit state |
| 0x358 | One bit was set in Neutral, once | Shifter unit |
| 0x3D7 | Two fixed pages in turn | Fixed settings |
| 0x64F, 0x641 | 32 and 40 pages, the same on every drive | Fixed identification or settings, not live data |
| 0x039, 0x21E, 0x328, 0x3D9 | Change only around start-up | Self-check flags. 0x039 may be from the airbag unit. |

At least 46 of the changing bits in messages we do have labels for only change in the first 8 seconds, when every warning light is tested. Examples are 0x221 byte 1, five bits in 0x1B0 and byte 0 of 0x37B. They are probably warning lamps for faults this van has never had. A log from a van with a fault light on would be useful.

## Looked for and not found

- **Torque converter lockup.** No single bit follows it. Subtract TURBINE_SPEED in 0x158 from ENGINE_RPM in 0x17C: near zero means it is locked.
- **Cylinder shut-off.** No clear signal. See ECO_LEVEL above.
- **Not searched for yet:** radiator fan, idle speed target, dash brightness, clock, time since the engine was last off.

## What other cars suggest

- On a 10th generation (2016 to 2021) Civic, a gauge cluster on a bench sends 0x221, 0x296, 0x309, 0x326, 0x371, 0x372, 0x374, 0x378, 0x37B, 0x396, 0x3A1, 0x405, 0x428, 0x510 and 0x516 ([source](https://github.com/George117/Civic_IC_Video_Serializer)). All but 0x378 and 0x396 exist here too, so `data/messages.csv` lists the gauge cluster as their likely sender. It probably passes on doors, belts and switches from the slower body bus.
- On a second generation Insight hybrid, the engine computer's own software sends 0x17C, 0x1DC, 0x320, 0x324, 0x3D7, 0x40C, 0x454 and 0x465 ([source](https://github.com/JacobsMess/Insight-ZE2-battery-swap-and-IMA-system-overhaul)). That fits the oil life and VIN messages coming from the engine computer here.
- Honda's 2016 Civic service information says the camera gets turn rate from the airbag unit, so 0x094 may come from the airbag unit here.
- One public list for a Fit Hybrid gives very different meanings for some of the same ids. It does not match this van, or the measured lists for the other cars above, so we did not use it.
