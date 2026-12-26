# How the map was checked

The logs are 18 drives, 796 one-minute pieces, plus two parked tests of 52 and 19 minutes and a later 25-minute test drive. All were recorded with a comma four plugged in at the front camera. The comma also logs its own GPS, gyro, accelerometer and supply voltage, which gave us independent references. "r" below is the correlation: 1.000 is a perfect match.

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
| Tire pressure, 0x335 | Dash display and a pump gauge | 38 psi on all four; later 30 and 31 psi on the two left tires |
| Coolant, 0x324 | Scan tool, 79 replies near 74 C | Same in 77, 1 degree C off in 2 |
| Intake air, 0x324 | Scan tool, 27 replies near 41 C | Same in 25, 1 degree C off in 2 |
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
- **Tires:** three of the four tires were pumped up one at a time, and one value rose each time.
- **Distance button:** 16 presses in one drive, each followed by a change in the distance setting.

## The parked test

One 52-minute recording with the engine running. Each control was switched several times with the time written down. The written times ran within about a second of the log. "Matched" counts the changes that showed up in the log.

| Control | Signal | Matched |
|---|---|---|
| ECON | 0x221 ECON_SWITCH | 6 of 6 |
| Climate system on and off | 0x372 and 0x1CF AC_SWITCH, 0x371 AC_COMPRESSOR_LOAD | 9 of 9 |
| Parking brake | 0x1C2, 0x326, 0x405 | 8 of 8 |
| Brake hold | 0x1A4, 0x31B, button in 0x326 | 6 of 6 |
| Door lock switch, in Park | 0x309 LOCK_STATUS | 6 of 6 |
| Driver belt | 0x305 | 8 of 8 |
| Hood | 0x372 HOOD_OPEN | 6 of 6 |
| Rear defrost | 0x37B and 0x510 | 4 of 4 |
| Light switch, high beams, wipers | 0x374, 0x37B, 0x3A1 | All |
| Shifter, P R N D S D N R P | 0x1A3 | 2 full passes |
| Collision braking (CMBS) | 0x326 button, 0x30C, 0x1FA, 0x516 | 6 of 6 |
| Road departure mitigation | 0x33D | 8 of 8 |

The CMBS and road departure states in 0x30C, 0x1FA and 0x33D were read on the camera side of comma's harness, because openpilot sends its own versions of those messages to the car.

Seat heaters, cabin temperature, fans, hazard flashers, fog lights, rear wiper and rear washer were tried the same way, and nothing on this bus followed them.

## The second parked test

A 19-minute recording later the same day, done the same way. Written times ran 0.2 seconds from the log on average.

| Control | Signal | Matched |
|---|---|---|
| A/C button by itself | 0x372 and 0x1CF AC_SWITCH, 0x371 AC_COMPRESSOR_LOAD | 5 of 5 |
| Stability control off (VSA) | 0x1A4, 0x31B, 0x405, button in 0x326 | 6 of 6 |
| SNOW | 0x221 SNOW_SWITCH | 4 of 4 |
| Cruise main | 0x296, 0x326 MAIN_ON | 5 of 5 |
| Front right tire pumped up | 0x335 RIGHT_FRONT_TIRE_AIR_PRESSURE | Yes |

The steering wheel volume buttons and the three back row belts were tried too, and nothing on this bus followed them.

## The second look

A separate review went back over the whole map, looking for mistakes and for anything we had missed. Each finding was then checked again on the recordings before it went in.

What was wrong and is now fixed:

| Message | It said | It is |
|---|---|---|
| 0x405 bit 2.2 | IN_PARK | Front seat belt lamp. Drivers tend to unbuckle in Park, which is why it looked right. |
| 0x454 countdown | Bytes 2-3, meaning unknown | Bytes 3-4, distance left in the oil life count |
| 0x510 byte 5 | Counts up with distance | Outside temperature in Fahrenheit |
| 0x1B0 bit 0.0 | CONTROLLED_STANDSTILL | Copy of COMPUTER_BRAKING |
| 0x13C CAR_GAS | Throttle applied | Gas asked for. The throttle plate is a separate value. |
| 0x371, 0x339 | One-byte values | 10-bit and 12-bit values |
| 0x19B | Four wheels, order unknown | Front left, front right, rear left, rear right |

It also found battery current, the gear engaged right now, throttle plate, engine load and the trip counter bits in 0x389. In [`leads.md`](leads.md) each one that still needs a test has one.

## Scan tool and buttons on a drive

One 25-minute drive with the scan tool showing live data the whole way.

- **Scan tool:** engine load matched 0x389 in 98% of 9,435 replies. Rpm matched within 1 rpm and speed within 0.2 km/h. The tool only keeps asking for the lines on its screen, so throttle and air flow were read just once or twice.
- **Both computers answer:** the tool sends each question to every module at once. The engine and transmission computers both reply, and the tool shows the one you picked.
- **LKAS button:** 13 presses, 13 changes in 0x33D.
- **Distance button:** 8 presses, 8 steps in the same order. That settled the 2 and 3 bar codes.
- **Shift paddles:** the picked gear shows in 0x1A3 while driving. Nothing on this bus moves when they are pressed in Park.

## Battery current and throttle

- **Battery current:** ignition on, engine off, one thing switched at a time. The van used about 23 A with nothing switched on. The rear defrost added 18 A three times out of three, low beams about 7 A, parking lights about 1.6 A and an open driver door about 2 A. The scale fits these loads but was not checked with a meter.
- **Charging:** on the drive after that, the battery was draining about 11% of the time, at about 12.6 V. That is not a fault as far as we can tell.
- **Throttle:** the scan tool showed absolute throttle position (value 11), intake pressure and air flow for 17 minutes. Throttle matched 0x389 within one count in 96% of 5,962 replies.
- **Torque:** air flow divided by rpm follows ENGINE_TORQUE, r 0.97. Assuming the engine turns 36 to 40% of the fuel into work, that is 0.15 to 0.17 N m per count.
- **Air flow and intake pressure:** nothing on this bus carries either one.

## Fuel level while driving

0x326 byte 1 is the raw tank reading, with no smoothing that we can see.

- **Parked:** it stayed between 132 and 136 for 52 minutes of idling.
- **Driving:** it swings by 20 or more either way, because the fuel moves in the tank. Speeding up by 1 m/s² raises it by about 7, and 1 m/s² of sideways acceleration moves it by about 13. Those two explained 70 to 87% of the short swings in most of about 20 drives. Road slope was not tested.
- **Over a tank:** it follows fuel used and jumps back at fill-ups. The gallons formula is good to about 1 gallon. A scan tool's fuel percentage came out about 5 points lower than the formula.

How to smooth it is up to you, and depends on what you need it for. We didn't find a public standard. A [thesis written with Scania](https://www.fs.isy.liu.se/Publications/MSc/08_EX_4184_PW.pdf) describes two common choices. One is a slow low-pass filter, which is simple but slow to notice a fill-up. The other combines the level with fuel used, which is steadier. The thesis found the second probably not worth the extra work for a dash gauge. On this van, fuel used is in 0x324. For reference, our own dashboard uses a five-minute average.

## Weak spots

- 11 of the proven signals rest only on openpilot using them on this van every day.
- One van. Another trim may have other messages.
- The low fuel light and remote start each rest on a single event.
- The rear right tire is known because the other three were pumped up one at a time. It was not tested by itself.
- Most scan tool readings were taken with the van parked and the engine idling. Only load, rpm, speed, coolant, throttle, air flow and intake pressure were followed on a drive.

## A good way to test a guess

Park, note the time to the second, and do one thing three times: on for 5 seconds, off for 5 seconds. A regular pattern is much easier to find in a log than a single press.
