# How the map was checked

The logs are 18 drives, 796 one-minute pieces, recorded with a comma four plugged in at the front camera. The comma also logs its own GPS, gyro, accelerometer and supply voltage, which gave us independent references. "r" below is the correlation: 1.000 is a perfect match.

## Tests against an independent reference

| Signal | Compared with | Result |
|---|---|---|
| Yaw rate, 0x094 | Gyro in the comma, 4 drives | r 0.996 to 0.9999 at every speed. If it were sideways acceleration, as opendbc has it, the scale would have to change with speed, and it does by a factor of 4 or more. |
| Sideways acceleration, 0x094 | Accelerometer in the comma, 3 drives | r 0.998 or better, 0.0488 m/s² per count each time |
| Forward acceleration, 0x094 | Accelerometer in the comma, 3 drives | r 0.999, 0.045 to 0.049 m/s² per count |
| Speed, 0x158 | GPS above 70 km/h, 2 drives | GPS is 1.007 times the raw value |
| Speed, 0x309 | GPS above 70 km/h, 2 drives | GPS is 0.993 times the raw value |
| Wheel speeds, 0x1D0 | GPS above 70 km/h, 2 drives | GPS is 0.99 (front) and 0.98 (rear) times the raw value |
| Steering angle, 0x156 | Yaw rate divided by speed, 3 to 10 m/s | r 0.998 |
| Brake pedal, 0x1A4 | Measured deceleration | r 0.94 |
| Fuel used, 0x324 | A tank-to-tank leg | 44.3 L counted, 46.3 L at the pump |
| Fuel level, 0x326 | Two fill-ups and several gauge readings | Within about 1 gallon |
| Tire pressure, 0x335 | Dash display | 38 psi on all four |
| Outside temperature, 0x374 | Dash display, two readings | Within 1 degree F |
| Oil life, 0x454 | A Maintenance Minder reset | Jumped to 100 at the reset, then counted down |
| VIN, 0x40C | VIN check digit | Passes |
| Radar distance, bus 1 | Distance travelled toward 2,788 still objects | 0.984 m of change per metre travelled |

## Transmission input speed

Divide 0x158 bytes 2-3 by road speed in each gear and you get the ratios of the 9-speed:

| Gear | rpm per km/h | Published ratio | rpm per km/h divided by ratio |
|---|---|---|---|
| 1 | 153.4 | 4.713 | 32.5 |
| 2 | 92.0 | 2.842 | 32.4 |
| 3 | 61.6 | 1.909 | 32.3 |
| 4 | 44.6 | 1.382 | 32.2 |
| 5 | 32.2 | 1.000 | 32.2 |
| 6 | 26.0 | 0.808 | 32.2 |
| 7 | 22.5 | 0.699 | 32.2 |
| 8 | 18.7 | 0.580 | 32.2 |
| 9 | 15.4 | 0.480 | 32.2 |

The last column is nearly constant, so this is a shaft inside the transmission, and the gear number in 0x1A3 is right too. Engine rpm in 0x17C stays near 716 when stopped in Drive, while this value drops to 0. That puts it after the torque converter, so engine rpm minus this value is converter slip.

## Engine torque (best guess)

0x13C bytes 0-1 and 2-3 look like engine torque and torque requested. On other Hondas, opendbc has the same two values at the same place in message 0x130, which this van does not send. Torque times gear ratio predicted measured acceleration in every gear from 4 to 9 (r 0.94 to 0.995). The scale came out between 0.16 and 0.21 N m per count, assuming a 2,150 kg van. It is a best guess because the load in the van was not weighed. A dyno run or a scan tool's torque reading would settle it.

## Events with known times

- **Doors:** opened one at a time in a known order. All four doors and the tailgate matched.
- **Shifter buttons:** pressed in a known order (D, P, N, D, R, P), and each press lines up with the position change in 0x1A3.
- **Lane departure warnings:** 36 in one drive. The left or right bit agreed with the direction of the wheel shake in all 35 that had one, and with notes written at the time.
- **Distance button:** 16 presses in one drive, each followed by a change in the distance setting.

## Weak spots

- One van. Another trim may have other messages.
- Which tire is which in 0x335 is not known.
- The low fuel light and remote start each rest on a single event.
- The A/C bit appears in two messages at once (0x372 and 0x1CF), but nobody has pressed the A/C button at a noted time.
- Distance settings of 2 and 3 bars were only seen in passing.
- Coolant and intake temperature have not been compared with a scan tool. Cold starts support the scale at the low end only.

## A good way to test a guess

Park, note the time to the second, and do one thing three times: on for 5 seconds, off for 5 seconds. A regular pattern is much easier to find in a log than a single press.
