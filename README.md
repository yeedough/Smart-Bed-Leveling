# Smart Bed Leveling

A four-motor bed tramming prototype for the **Creality Ender 3 Pro**. A geared motor at each corner turns a captive nut on the existing bed adjustment screw. An offline simulator uses probe measurements to decide how much each corner should move.

[STEP files](cad/) · [Print list](#print-list) · [Simulator](#run-the-simulator) · [Test results](#what-the-simulator-can-miss)

![Underside CAD view of the Y carriage with four teal clamps, gray motors and gold driven gears](images/assembly.png)

*Underside of the Y carriage. The heated bed, wiring and fasteners are omitted for visibility. Motor bodies are simplified clearance models.*

> **Prototype status** — The CAD and simulator are available for evaluation. Physical fit, full Y travel, torque and performance on a heated bed still need testing. The software runs offline. It does not control GPIO, communicate with Klipper or start prints.

## How it works

The four stock adjustment wheels are replaced by 60-tooth gears with captive M4 nuts. Each 5 V 28BYJ-48 stepper drives a 20-tooth pinion. Three turns of the motor's output shaft turn the nut once. With an M4 × 0.7 screw, that corresponds to 0.7 mm of nominal adjustment.

| Motor side | Bed side |
|---|---|
| ![Front-right cradle with a motor, gear and recessed clamp screw holes](images/drive.png) | ![Front-right cap with five hex nut pockets above the carriage](images/cap.png) |
| The lower cradle follows the carriage edges and locates the motor. | The upper cap captures five M3 nuts. Screws enter from below. |

The controller fits a plane to a 5 × 5 probe grid. It corrects the slope while keeping the **commanded mean height** constant. A raised center can remain after the corners are level. That residual shape is useful for future bed mesh compensation. Trying to remove it with the four screws could bend the bed.

Each pass applies 68% of the estimated correction, scaling all four moves together if any would exceed 0.10 mm. The simulator rounds to half-steps, models free play, probes again and checks the result against the predicted surface. Excessive twist, prediction error, residual variation or travel stops the run. These checks cannot measure stress in a real plate.

## Print list

**10 unique STEP files · 16 printed parts**. Left and right are viewed from the front of the printer. Keep each cap with its matching cradle. The rear carriage edges differ, so mirroring a single bracket will not work for all four corners.

| Position | Upper cap | Lower cradle | Quantity |
|---|---|---|---|
| Front left | [FL cap](cad/Front-left/FL-Cap-V6.step) | [FL cradle](cad/Front-left/FL-Cradle-V7.step) | 1 each |
| Front right | [FR cap](cad/Front-right/FR-Cap-V6.step) | [FR cradle](cad/Front-right/FR-Cradle-V7.step) | 1 each |
| Rear left | [RL cap](cad/Rear-left/RL-Cap-V6.step) | [RL cradle](cad/Rear-left/RL-Cradle-V7.step) | 1 each |
| Rear right | [RR cap](cad/Rear-right/RR-Cap-V6.step) | [RR cradle](cad/Rear-right/RR-Cradle-V7.step) | 1 each |
| All corners | [20T pinion](cad/Gears/4x-Pinion-20T-Double-D.step) | [60T driven gear](cad/Gears/4x-Driven-60T-M4.step) | 4 each |

V7 adds the screw-head counterbores to the lower cradles. The V6 caps are unchanged. The assembly renders use the V7 cradles in the V6 layout.

### Fit checks before printing a full set

Start with one corner. Check the motor shaft, nut pockets and screw retention on your own hardware before committing to four sets.

| Feature | CAD dimensions |
|---|---|
| Reference carriage | 4 mm thick, 170 × 170 mm bed screw spacing |
| Gear pair | Module 0.8, 20° pressure angle, 6 mm face width, 32 mm centers |
| Pinion | Ø5.20 mm double-D bore, 3.20 mm across flats |
| Driven gear | Ø4.40 mm through hole, 6.90 mm across flats, 3.35 mm nut pocket depth |
| Clamp screws | Five Ø3.40 mm holes per corner, Ø6.50 × 3.00 mm underside counterbores |
| Cap nut pockets | 5.40 mm across flats, 2.55 mm deep, for heat-seating standard M3 hex nuts |
| Motor mounting | Two Ø2.95 mm pilot holes on 35 mm centers per corner |

The motor holes leave very little material for an M3 screw to form a thread. Verify pull-out resistance. Check screw length against the assembled stack, including the recessed heads. Confirm clearance to the center rail, rollers and heater cable throughout Y travel. The rear-right cradle has only **1.7 mm** of modeled clearance to the center rail in the reference position.

### Planned hardware

Quantities cover all four corners of one Ender 3 Pro.

| Qty | Hardware | Specification and use |
|---:|---|---|
| 1 | Raspberry Pi Zero 2 W | Klipper host and planned motor controller |
| 4 | 28BYJ-48 geared stepper motor | 5 V, one per corner |
| 4 | ULN2003 driver board | One per motor, often supplied with the motor |
| 4 | M4 hex nut | 7 mm across flats, one per driven gear |
| 20 | M3 hex nut | 5.5 mm across flats, five per upper cap |
| 8 | M3 × 10 mm motor screw | Two per stepper, verify blind-hole depth before fitting |
| 20 | M3 × 15 mm clamp screw | Five per corner, installed from below into the cap nuts |
| 1 | Regulated 5 V motor power supply | 3 A preliminary sizing for the four motors, Pi powered separately |
| 1 | Flexible wiring harness | Allow for full Y-axis travel |
| 1 | Creality V4.2.7 mainboard | Printer controller |
| 1 | 3DTouch probe | Bed height measurements |

**Check screw lengths on one corner first.** With the V7 counterbores, a 15 mm clamp screw reaches about 1.65 mm into a 2.4 mm nut. A 16 mm screw covers the full nut thickness. The motor pilots are 8.2 mm deep, so a 10 mm motor screw needs at least 1.8 mm of combined tab and washer thickness to avoid bottoming out.

The proposed control path uses Klipper and Moonraker for probing and a separate host process for motor control. Wiring, homing and fault recovery have yet to be validated.

## Run the simulator

Download the [repository ZIP](https://github.com/yeedough/Smart-Bed-Leveling/archive/refs/heads/main.zip), extract it and open `simulator/simulator.html` in a browser. Choose a scenario and press **Play**. Switch to the probe grid to inspect individual measurements. Frame zero is the initial mesh.

![Simulator overview](images/simulation.png)

To regenerate the viewer or run tests, use Python 3 with the standard library. The commands below were tested with Python 3.13. On Windows, `py -3` can replace `python`.

```sh
cd simulator
python level.py example.json
python simulator.py
python -m unittest -v
python stress_test.py
```

[Mesh analysis](simulator/level.py) reads a rectangular Klipper `bed_mesh` status object with `mesh_min`, `mesh_max` and `probed_matrix`. The first row is at minimum Y and columns increase in X. Use the [sample mesh](simulator/example.json) as a template. Edit `SCENARIOS` in [simulator.py](simulator/simulator.py) to experiment with different starting heights, backlash, bow, noise or a stalled motor.

## What the simulator can miss

In the default diagonal tilt example, measured tilt fell from **0.6403 mm to 0.0245 mm** in four corrections. A single noisy reading can also make an out-of-tolerance bed appear level.

The [seeded benchmark](simulator/stress_test.py) compares reported success with the simulated bed's true tilt. Each row represents 1,000 trials with a 0.030 mm target and at most five corrections.

| Scenario | Accepted within tolerance | Incorrectly accepted | Stopped |
|---|---:|---:|---:|
| Standard, ±0.003 mm noise | 991 | 9 | 0 |
| Higher noise, ±0.015 mm | 940 | 60 | 0 |
| Large initial tilt | 122 | 5 | 873 |
| Excessive twist | 0 | 0 | 1,000 |
| Random stalled motor | 343 | 14 | 643 |
| Stalled motor under large correction | 0 | 0 | 1,000 |

A stalled motor can go undetected when its requested move is small. Independent confirmation probes and better fault detection are priorities before hardware automation. These results describe the simulation, not measured printer accuracy.

## References

The assembly views use the [stock Ender 3 Pro reference model by hyotynen](https://github.com/hyotynen/Ender-3-Pro/tree/master/3D%20Model) for carriage geometry and the [28BYJ-48 dimensional drawing](https://www.mouser.com/datasheet/2/813/step_motor_5v_28byj48_datasheet-3412809.pdf) for the motor envelope. The downloadable CAD contains the custom clamps and gears only. See the [Klipper status reference](https://www.klipper3d.org/Status_Reference.html#bed_mesh) for probe data fields.
