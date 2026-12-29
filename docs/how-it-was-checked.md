# How the map was checked

The data is 24 recordings, about 20 hours, including two parked tests of 52 and 19 minutes. A comma four recorded the bus at the front camera, along with its own GPS, gyro and accelerometer. "r" is the correlation: 1.000 is a perfect match.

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
| Fuel level, 0x326 | A 15.038 gallon fill recorded with the engine running, two earlier fill-ups and several gauge readings | 0.119 gallons per count on the recorded fill; the others within about 1 gallon |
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

## Parked test 1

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

## Parked test 2

A 19-minute recording later the same day, done the same way. Written times ran 0.2 seconds from the log on average.

| Control | Signal | Matched |
|---|---|---|
| A/C button by itself | 0x372 and 0x1CF AC_SWITCH, 0x371 AC_COMPRESSOR_LOAD | 5 of 5 |
| Stability control off (VSA) | 0x1A4, 0x31B, 0x405, button in 0x326 | 6 of 6 |
| SNOW | 0x221 SNOW_SWITCH | 4 of 4 |
| Cruise main | 0x296, 0x326 MAIN_ON | 5 of 5 |
| Front right tire pumped up | 0x335 RIGHT_FRONT_TIRE_AIR_PRESSURE | Yes |

The steering wheel volume buttons and the three back row belts were tried too, and nothing on this bus followed them.

## Checks across all recordings

| Signal | Compared with | Result |
|---|---|---|
| Wheel speeds, 0x255 | Wheel speeds in 0x1D0, 19 recordings | Within 0.5 km/h after allowing for rounding, 99.9% of the time |
| Front passenger seat, 0x305 PASS_AIRBAG_ON | Front passenger door | 15 changes, all within 6 seconds of the door opening or closing |
| Cruise buttons, 0x296 | Set speed in 0x324 and cruise state in 0x17C | Set speed moved the right way in 1,008 of 1,013 presses. Cancel stopped cruise 36 of 36 times. |
| Cruise active, 0x30C ENABLE_MINI_CAR and ACC_ON | Cruise state and gas pedal in 0x17C, 14 drives | Agree at least 99.5% of the time |
| Camera brake request, 0x1FA | Measured slowing | About 0.5 m/s² below 60 counts, 1.1 from 60 to 119, 1.6 to 1.7 from 120 to 179 |
| Brake lights, 0x1FA | Camera brake request, 11 drives | Agree at least 99.8% of the time |
| Cruise gear limit, 0x17C CRUISE_DOWNSHIFT_1 | Gear in 0x1A3, 14 drives | On about 1,070 times, in 8th or lower at least 99.7% of that time |

## Scan tool and buttons on a drive

One 25-minute drive with the scan tool showing live data the whole way.

- **Scan tool:** engine load matched 0x389 in 98% of 9,435 replies. Rpm matched within 1 rpm and speed within 0.2 km/h. The tool only keeps asking for the lines on its screen, so throttle and air flow were read just once or twice.
- **Both computers answer:** the tool sends each question to every module at once. The engine and transmission computers both reply, and the tool shows the one you picked.
- **LKAS button:** 13 presses, 13 changes in 0x33D.

## Scan tool on two more drives

The whole live data list was paged through while driving, 36 and 47 minutes. The van answered all 90,583 questions, about 19 a second. The broadcast messages kept their normal rates and the bus logged no errors.

- **Gas pedal:** with the pedal pressed, pedal position D is 0.253 x PEDAL_GAS + 21.6 (r 0.999, 437 replies) and E is 0.126 x PEDAL_GAS + 10.7 (r 0.996). With the foot off, D rests at 19.6% and PEDAL_GAS stays 0 until D is about 22%.
- **Fuel level:** percent = 118.1 - 0.555 x the raw value in 0x326, within 1 point in 95% of 3,515 replies, from 10% to 46%.
- **Load, rpm, speed, throttle:** matched again. Load was within 0.2% in 95% of 6,336 replies.
- **Coolant and intake air** (values 67 and 68): within 1 °C of 0x324.
- **Voltage:** moved too little to compare well. The engine computer read about 0.08 V below the battery sensor and the transmission about 0.25 V below.
- **No match in the broadcast data:** ignition timing, fuel rail pressure, air-fuel ratio, oxygen sensors, fuel trims, catalyst temperature, purge, EGR, tank vapor pressure and the second coolant sensor. We compared each with every broadcast byte.
- **Air flow and intake pressure** are not broadcast. Engine speed times load follows air flow (r 0.995), and load follows intake pressure (r 0.99).
- **Distance button:** 8 presses, 8 steps in the same order. That settled the 2 and 3 bar codes.
- **Shift paddles:** the picked gear shows in 0x1A3 while driving. Nothing on this bus moves when they are pressed in Park.

## Scan tool on a long highway drive

The scan tool stayed on the fuel level page for five hours of a long highway drive. No new message ids showed up on any bus.

- **Fuel level, whole range:** from a full tank down to 17%, percent = 120.3 - 0.571 x the raw value in 0x326, on five-minute medians, spread 0.4 points. The tool stops at 94.9% while the raw value reads 22.
- **A second recorded fill:** 11.663 gallons took the raw value from 150 to full, with the tool going from 35.7% to 94.9%. That is 0.120 gallons per count, the same as the first one.
- **Throttle fields are 8 bits:** under heavy throttle the top bit of THROTTLE_OPENING in 0x17C and of THROTTLE_PLATE in 0x389 came on. The plate reached 141, or 55%.
- **ECON:** switched on once and off once at written times. ECON_SWITCH in 0x221 and ECON_ON_2 in 0x37C both followed within 0.1 seconds.
- **BEEP in 0x33D** read 1 for about a second, once, together with a road departure warning.

## Battery current and throttle

- **Battery current:** ignition on, engine off, one thing switched at a time. The van used about 23 A with nothing switched on. The rear defrost added 18 A three times out of three, low beams about 7 A, parking lights about 1.6 A and an open driver door about 2 A. The scale fits these loads but was not checked with a meter.
- **Charging:** on the drive after that, the battery was draining about 11% of the time, at about 12.6 V.
- **Throttle:** the scan tool showed absolute throttle position (value 11), intake pressure and air flow for 17 minutes. Throttle matched 0x389 within one count in 96% of 5,962 replies.
- **Torque:** air flow divided by rpm follows ENGINE_TORQUE, r 0.97. Assuming the engine turns 36 to 40% of the fuel into work, that is 0.15 to 0.17 N m per count.
- **Air flow and intake pressure:** nothing on this bus carries either one.

## Fuel level while driving

0x326 byte 1 is the raw tank reading.

- **Parked:** it stayed between 132 and 136 for 52 minutes of idling.
- **Driving:** it swings by 20 or more either way, because the fuel moves in the tank. Speeding up by 1 m/s² raises it by about 7, and 1 m/s² of sideways acceleration moves it by about 13. Those two explained 70 to 87% of the short swings in most of about 20 drives. Road slope was not tested.
- **A fill-up, recorded:** stopped at the pump it read a steady 179. While 15.038 gallons went in, it fell in a straight line for about 90 seconds to about 53, then jumped to 22 when the pump clicked off. It still read 22 after 35 minutes of driving. So 22 means the fuel is above the sender's range, and a full tank starts at about 53. The straight line suggests the sender is even from about a quarter tank to full, if the pump flowed steadily.
- **Over a tank:** it follows fuel used and jumps back at fill-ups. The gallons formula is good to about 1 gallon. A scan tool's fuel percent follows the raw value closely, see the scan tool drives above.

A [thesis written with Scania](https://www.fs.isy.liu.se/Publications/MSc/08_EX_4184_PW.pdf) describes two ways to smooth a fuel reading: a slow low-pass filter, or combining the level with fuel used. On this van, fuel used is in 0x324.

## Weak spots

- Two proven signals rest only on openpilot using them every day: STEER_TORQUE in 0x0E4 and STEER_STATUS in 0x18F.
- One van. Another trim may have other messages.
- The low fuel light and remote start each rest on a single event.
- The rear right tire is known because the other three were pumped up one at a time. It was not tested by itself.
- The scan tool values with no broadcast match were each on screen for only 1 to 7 minutes of driving.
