# Low-Power Embedded Design, Power Delivery and PCB Signal Integrity

**Engineer a battery-powered device that is efficient, electrically reliable, and measurable.**

[Study guide](README.md) · [Electronics and signals](../Electronics_and_Signals.md) · [Wearable systems](10_Wearable_Systems_and_Embedded_AI.md) · [Verification](09_Verification_and_Reliability.md)

Begin with Ohm's law, electrical units and simple capacitors. Then learn to calculate energy across a complete device workload. Only after that should you choose sleep modes, regulators, and layout strategies. This notebook incorporates PCB/signal-integrity preparation because power delivery, radio performance, firmware operation, and board design are tightly coupled. It is not a substitute for a specific component's datasheet, reference layout, or professional electrical design review.

## 1. Energy is a system budget

A low instantaneous power reading does not guarantee long battery life. The time spent doing each activity matters, as do the battery characteristics, operating voltage, conversion losses and wake transitions.

| Term | Meaning | Example |
| --- | --- | --- |
| Duty cycle | Fraction of observation time in an activity | 10 ms each second = 1% |
| Active/sleep | Operating states with different activity | Sleep can retain specific peripherals |
| Wake-up | Transition back to operation | Time and energy overhead |
| Leakage | Current present without useful switching | Sleep current is not necessarily zero |
| Dynamic power | Power related to switching activity | Depends on voltage and switching frequency |
| Regulator | Supplies a controlled voltage | LDO or switching converter |
| Quiescent current | Current consumed by regulator operation | Significant at very light load |
| Transient | Short change in current or voltage | Radio startup burst |
| Decoupling | Local power-delivery support | Capacitors and low-inductance return path |
| ESR | Equivalent series resistance | Causes immediate voltage drop during current step |
| Brownout | Supply falls below reliable operating range | May trigger reset |

Power P = VI. Energy E = integral of P over time. Charge Q = integral of current over time, even if voltage varies. One mAh equals 3.6 coulombs. mAh describes charge rather than energy, so comparing batteries at different voltages solely by mAh is misleading.

```mermaid
flowchart LR
  A["Battery"] --> B["Regulator and distribution"]
  B --> C["MCU"]
  B --> D["Sensors"]
  B --> E["Radio"]
  C --> F["Firmware duty-cycle policy"]
  F --> D
  F --> E
  classDef powerStage fill:#FEF3C7,stroke:#B45309,color:#452B12;
  classDef computeStage fill:#DBEAFE,stroke:#2563EB,color:#10223D;
  class A,B powerStage;
  class C,D,E,F computeStage;
```

**Warm-up:** 20 mA for 10 ms and 0.02 mA for 990 ms per second yields 20×0.01 + 0.02×0.99 = 0.2198 mA average, not the unweighted arithmetic mean of two current values. With an ideal usable capacity of 220 mAh, runtime would be approximately 1001 hours. That estimate excludes aging, temperature, internal resistance, self-discharge, conversion losses and voltage cutoff.

### Worked L1: duty-cycle calculation

Assume each activity below is mutually exclusive and measured on the same constant 3 V rail.

| State | Current (mA) | Time (ms) | Current × time (mA·ms) |
| --- | ---: | ---: | ---: |
| Sense | 5 | 10 | 50 |
| Compute | 8 | 5 | 40 |
| Radio | 15 | 4 | 60 |
| Sleep | 0.01 | 981 | 9.81 |
| Total | - | 1000 | 159.81 |

Average current = 159.81/1000 = 0.15981 mA = 159.81 µA. Average power = 3 V × 0.15981 mA = 0.47943 mW. If CPU and radio overlap, model their combined state or integrate separate rails at the appropriate voltages; do not double-count elapsed time.

### Worked L2: race to sleep

Algorithm A takes 10 ms at 10 mW: energy 0.10 mJ. Algorithm B takes 20 ms at 6 mW: energy 0.12 mJ. B has lower instantaneous power but higher active energy. A complete comparison includes remaining sleep time, wake-up cost and deadlines.

CMOS switching power is often modeled as Pdynamic ≈ alpha Ceff V² f, where alpha describes switching activity, Ceff effective switched capacitance, V supply and f clock frequency. Total power also includes leakage and other circuitry. Lowering operating frequency reduces this dynamic power component, but may extend computation and increase total energy. If a smaller voltage is supported, voltage scaling may help; do not assume arbitrary clock/voltage combinations are legal.

## 2. Sleep modes are functional contracts

A low-power mode may stop an oscillator, clock domain, RAM section or peripheral. Check actual retention, wake sources and resume procedure in the MCU reference manual.

| Question | Why it matters |
| --- | --- |
| Is RAM retained? | Application state and wake setup can differ |
| Which timer continues? | Next sample or wake event may require a low-frequency timer |
| What can wake the device? | A GPIO, timer, sensor interrupt, or another event may or may not work |
| Is GPIO output retained? | Connected peripherals and loads can change state |
| How long is wake-up? | Latency must satisfy deadlines |
| What is transition energy? | Very short sleeps may increase total energy |
| Are clocks or peripherals reconfigured? | Driver restart time and stability |

**Worked L3: break-even.** Deep sleep requires 20 µJ additional transition energy. Compared with shallow sleep, it saves 0.9 mW during waiting. Minimum energy break-even time = 20 µJ / 0.9 mW ≈ 22.22 ms, ignoring other differences. At 5 ms, shallow sleep consumes less in this model. Wake latency may further prevent deep sleep even for longer idle periods.

```mermaid
flowchart LR
  A["Sleep"] -->|Wake event| B["Oscillator and rails ready"]
  B --> C["Acquire sample"]
  C --> D["Compute"]
  D --> E["Transmit when policy allows"]
  E --> A
  classDef idleStage fill:#E2E8F0,stroke:#475569,color:#152535;
  classDef activeStage fill:#DCFCE7,stroke:#15803D,color:#143B24;
  class A idleStage;
  class C,D,E activeStage;
```

### Worked L3a: choose a sleep state by energy AND deadlines

Consider a fictional wearable with a known **idle window** H (ms): from the end of one sample's processing until the processor must be ready for the next scheduled job. It can schedule the wake transition before the deadline. Assume a single sleep state per window, constant power in each stage, no early events when calculating energy, and a separate 2 ms worst-case processing budget for an urgent asynchronous event. The numbers below are invented, not MCU specifications.

| State | Entry time × power | Residency power | Exit time × power | Entry + exit energy |
| --- | --- | ---: | --- | ---: |
| Shallow | 0 ms | 2.0 mW | 0 ms | 0 µJ |
| Medium | 1 ms × 3 mW | 0.8 mW | 1 ms × 2 mW | 5 µJ |
| Deep | 1 ms × 3 mW | 0.2 mW | 4 ms × 4 mW | 19 µJ |

**Residency** is the time actually spent asleep between transitions in this model. Since mW × ms = µJ, the scheduled-window energy is E = entry energy + exit energy + residency power × (H - entry time - exit time). Reject a state when H is shorter than its two transitions; never compute negative residency. This version uses full transition energy, not the extra transition energy of L3: treating those transitions as sleep time as well would count energy twice.

| H (ms) | Shallow (µJ) | Medium (µJ) | Deep (µJ) | Lowest energy before other constraints |
| ---: | ---: | ---: | ---: | --- |
| 2 | 4 | 5 | Infeasible | Shallow |
| 10 | 20 | 11.4 | 20 | Medium |
| 24 | 48 | 22.6 | 22.8 | Medium |
| 25 | 50 | 23.4 | 23 | Deep |
| 30 | 60 | 27.4 | 24 | Deep |

At H=30, deep sleep is the energy winner, but only 25 ms are spent in its low-power residency; its planned wake transition begins at t=26 ms. Compare actual response latency separately. If an external sensor event can arrive even during entry, and this fictional MCU must finish that entry before waking, its worst-case wake delay is entry + exit (5 ms for deep). An urgent event with a 4 ms event-to-completion deadline allows only 4-2=2 ms for wake-up. Medium passes exactly (1+1+2=4 ms), deep fails (1+4+2=7 ms). The deadline is not the same as H. Likewise, reject any state that cannot preserve necessary RAM or service a required wake source, even when its energy looks excellent. In real hardware, budget interrupt dispatch, clock stabilization, peripheral resume, scheduler delays and uncertainty in addition to useful work; a zero-margin arithmetic result is not a measured guarantee.

Real systems make this distinction between time worth spending asleep and response latency. See [Linux 6.14 CPUIdle: the idle loop](https://docs.kernel.org/6.14/admin-guide/pm/cpuidle.html) and [Zephyr system power management](https://docs.zephyrproject.org/latest/services/pm/system.html), including its [power-state binding](https://docs.zephyrproject.org/latest/build/dts/api/bindings/power/zephyr,power-state.html). Their residency and exit-latency definitions are platform/API-specific; do not substitute the exercise's residency or transition sums directly for those parameters. The next timer is an upper bound on idle duration, not a promise that an external input will not wake the device earlier.

**Independent exercise:** Build a small state-selection function that rejects unavailable/too-short/too-late states, compares total energy among the remaining states, and reports no feasible state explicitly instead of blindly selecting deep sleep. Define a tie rule (e.g. lower wake latency). Predict H=3, H=24, H=25 first; then evaluate H=30 with the 4 ms deadline and with deep sleep unavailable. Check the answer by constructing a separate millisecond-by-millisecond power timeline and summing it. Inject a wake event during entry to test your latency calculation. When you eventually have a board, measure entry, residence, exit, and interrupt-to-completion separately against explicit time and energy requirements; a host model cannot establish a target's wake capability, current, or worst-case latency.

**Worked L4: radio batching.** Suppose a radio activation costs 0.3 mJ and each transmitted record adds 0.02 mJ. 100 separate activations cost 100×(0.3+0.02)=32 mJ. Ten batches of ten cost 10×(0.3+10×0.02)=5 mJ. The trade-off is latency, buffer memory, and the impact of a lost batch. If an urgent event has a deadline of 20 ms, do not treat arbitrary buffering as acceptable.

Other strategies: use a timer or interrupt instead of spinning, use supported DMA to transfer data, gate clocks to unused peripherals, reduce unnecessary logging, and configure nearby sensors to signal significant events when the product requirements allow. Measure each change: more compact code is not automatically more energy efficient.

## 3. Batteries, regulators and power budgets

A battery's nominal capacity is measured under conditions, not guaranteed at every load or temperature. Terminal voltage can sag under a burst. Some cells cannot safely supply the required peak current. Select approved power components and follow manufacturer's battery safety instructions; do not experiment with improvised charging circuits or unsuitable cells.

### Worked L5: rough operating time

With nominal 1000 mAh, assume only 70% is usable. If the battery-side average current is L1's 0.15981 mA, idealized runtime = 700/0.15981 ≈ 4380.20 hours = 182.51 days. If the measured current was load-side, not battery-side, this estimate is not valid without accounting for conversion and voltage. Internal resistance, self-discharge, aging, temperature and cutoff can change usable capacity.

| Component | What to examine |
| --- | --- |
| LDO | Dropout at load and temperature, quiescent current, stability and heating |
| Buck converter | Efficiency versus load, light-load mode and switching noise |
| Boost converter | Input current at low battery voltage, protection and efficiency |
| Battery | Safe peak current, impedance, discharge curves and protection |
| Capacitor | Effective capacitance, ESR, voltage bias, temperature, leakage |
| Load switch | Off leakage, inrush, reverse current, timing |

An LDO is a linear regulator; the voltage difference times load current is dissipated as heat. A switching converter uses switching and energy-storage elements. Dropout determines whether an LDO can still maintain its output at the given input voltage and load.

**Worked L6: regulator comparison.** An idealized LDO converts 5 V to 3.3 V at 100 mA, ignoring quiescent current. Pin = 0.50 W, Pout = 0.33 W, loss = 0.17 W, efficiency 66%. At an applicable thetaJA of 60 °C/W, steady-state rise estimated as 0.17×60=10.2 °C. Thermal resistance depends on package, board and environment; confirm its applicability.

An illustrative buck with 90% efficiency at the same operating point requires Pin≈0.33/0.9=0.3667 W, input current≈73.3 mA at 5 V. This does not mean a particular regulator always achieves 90% efficiency, especially in sleep. Use actual efficiency curves and account for quiescent consumption in the defined model.

### Power-domain example

A 3.0 V sensor rail draws 2 mA and a 1.8 V processing rail draws 5 mA. The load power is 6 mW + 9 mW = 15 mW, not a current of 7 mA that can be multiplied by an arbitrary voltage. If the combined conversion is modeled as 80% efficient and the battery is at 3.7 V, battery input current ≈ 15 mW/(0.8×3.7 V)=5.07 mA, before separate omitted losses.

### Worked L6a: separate the battery-side current from the load-side current

Suppose a fictional wearable runs a 3.0 V load from a 3.7 V battery with a switching regulator. It consumes 10 mA for 10 ms and 20 µA for 990 ms. An external battery-side circuit draws another 5 µA continuously. These are invented numbers for learning, not a particular product or datasheet.

The converter's **total efficiency** eta = Pout/Pin includes its internal operating losses at the specified input voltage, load and operating mode. For a nonzero load, calculate battery input current as:

- Pout (mW) = Vout (V) × Iout (mA).
- Iin (mA) = Pout / (eta × Vin).
- Ibat (mA) = Iin + other current drawn directly from the battery.

Never add the converter's quiescent current again when using a total efficiency curve already accounting for it. At zero output load, the usual efficiency ratio cannot determine the supply current; use the corresponding specified or measured no-load input current instead. Distinguish shutdown current from enabled no-load current. See [TI SLVA740A, Selecting a DC/DC Converter for Maximum Battery Life in Pulsed-Load Applications](https://www.ti.com/lit/an/slva740a/slva740a.pdf) and [TI's discussion of switching vs nonswitching quiescent current](https://www.ti.com/document-viewer/lit/html/SSZT118/GUID-F94006BD-D988-4D54-9FEA-AE291C53A9C4).

| State | Duration | Load power | Total converter efficiency | Battery-side current including 5 µA |
| --- | ---: | ---: | ---: | ---: |
| Active | 10 ms | 30 mW | 0.90 | 9.014009 mA |
| Sleep | 990 ms | 0.060 mW | 0.50 | 0.037432 mA |

An unweighted mean of the two efficiencies is not a suitable conversion factor for this workload. Calculate each state's current first, then average current with the duration weights. Average battery current is about 127.198 µA. A **hypothetical usable** battery charge of 120 mAh would yield 120 / 0.127198 / 24 ≈ 39.31 days under a constant battery voltage and repeated deterministic duty cycle. This is not predicted runtime for a real cell.

The external circuit's 5 µA appears in both states because it is on continuously, but is counted only once in any given state. If real rail loads overlap, sum power at the appropriate voltages before converting or model each conversion path once. Include wake/transient intervals and retries instead of assuming they are free. When voltage varies significantly, integrate battery-side power or charge over the actual trajectory rather than using a single nominal operating point.

```python
from math import fsum, isfinite, isclose

def battery_current_ma(vin_v, load_mw, efficiency, idle_ma, direct_ma):
    # efficiency is total converter efficiency for a nonzero load.
    if not all(isfinite(x) for x in (vin_v, load_mw, idle_ma, direct_ma)):
        raise ValueError("nonfinite input")
    if vin_v <= 0 or min(load_mw, idle_ma, direct_ma) < 0:
        raise ValueError("invalid voltage, power or current")
    if load_mw == 0:
        if efficiency is not None:
            raise ValueError("use no-load current, not efficiency at zero load")
        return idle_ma + direct_ma
    if idle_ma != 0:
        raise ValueError("do not add converter idle current to total efficiency")
    if efficiency is None or not isfinite(efficiency) or not 0 < efficiency <= 1:
        raise ValueError("invalid total efficiency")
    return load_mw / (efficiency * vin_v) + direct_ma

def mean_current_ma(states, period_ms):
    # Each state is (duration_ms, battery_current_ma).
    if not isfinite(period_ms) or period_ms <= 0:
        raise ValueError("invalid period")
    if not states or any(not isfinite(t) or not isfinite(i) or t < 0 or i < 0
                         for t, i in states):
        raise ValueError("invalid state")
    if not isclose(fsum(t for t, _ in states), period_ms, rel_tol=0, abs_tol=1e-9):
        raise ValueError("state durations must cover the whole period")
    return fsum(t * i for t, i in states) / period_ms

def check(ok):
    if not ok:
        raise RuntimeError("power budget check failed")

def rejects(fn, *args):
    try:
        fn(*args)
    except ValueError:
        return True
    return False

# Fictional rail: 3 V, plus 5 uA of external battery-side load.
active = battery_current_ma(3.7, 3 * 10, 0.90, 0, 0.005)
sleep = battery_current_ma(3.7, 3 * 0.020, 0.50, 0, 0.005)
mean = mean_current_ma([(10, active), (990, sleep)], 1000)
# Independently derived exact-rational reference for the chosen numbers.
from fractions import Fraction as F
expected = (F(10, 1000) * (F(30) / (F(9, 10) * F(37, 10)))
            + F(990, 1000) * (F(3, 50) / (F(1, 2) * F(37, 10)))
            + F(1, 200))
check(isclose(mean, float(expected), rel_tol=1e-12))
check(isclose(battery_current_ma(3.7, 0, None, 0.003, 0.005), 0.008))
check(mean_current_ma([(0, 100), (1000, 2)], 1000) == 2)
for args in [
    (0, 30, 0.9, 0, 0), (3.7, -30, 0.9, 0, 0),
    (3.7, 30, 0, 0, 0), (3.7, 30, 1.1, 0, 0),
    (3.7, 30, float("nan"), 0, 0), (3.7, float("inf"), 0.9, 0, 0),
    (3.7, 30, 0.9, 0.003, 0), (3.7, 0, 0.9, 0, 0),
]:
    check(rejects(battery_current_ma, *args))
for states, period in [([], 1000), ([(999, 1)], 1000),
                       ([(1000, -1)], 1000), ([(1000, 1)], 0),
                       ([(float("nan"), 1)], 1000)]:
    check(rejects(mean_current_ma, states, period))

print(f"Active: {active:.6f} mA; sleep: {sleep:.6f} mA")
print(f"Mean: {mean * 1000:.3f} uA; ideal runtime: {120 / mean / 24:.2f} days")
print("PASS: 16 power budget checks")
```

The code checks a hand-derived rational reference, no-load behavior, zero-duration state, positive period, exact period coverage within a small floating-point tolerance, nonfinite inputs and invalid efficiencies. It is an educational model for ordinary finite engineering values, not a general solver for arbitrary extreme floating-point inputs or a battery electrochemical model.

#### Independent learning exercise: battery-budget review

1. **Trace units:** Convert 20 µA to mA; compute the two output powers; reconstruct battery current in each row with a calculator. If units do not cancel, stop and correct them.
2. **Build a separate implementation:** Add a third state for a wake-up or retry lasting 2 ms. Keep the 1 s total by subtracting 2 ms from sleep. State your assumed current; do not reuse a load-side current directly as battery current.
3. **Test and debug:** Recompute the result independently, reject a 1001 ms state table, and intentionally omit efficiency to observe a failed test. Also try replacing the converter with a real part's specified operating-point curves; avoid mixing a total-efficiency model and separate converter loss terms.
4. **Evaluate tradeoffs:** Compare changes to the active duration, sleep current, and voltage. Report energy per successful report as well as theoretical runtime. State which assumptions need hardware evidence.
5. **When a board is available:** Compare a separately measured battery-side current trace to the model using an appropriate current-profiling instrument. Record the rail, sample rate, instrument range, observation interval, firmware version and operating conditions. Peak current, average current and absorbed charge are different measurements; consult the [Nordic PPK2 guide](https://docs.nordicsemi.com/r/bundle/ug_ppk2/page/ug/ppk/ppk_user_guide_intro.html) for an example of current profiling. The program above does not collect any measurements.

A useful competency checkpoint is the ability to explain why mAh from the battery cannot be divided by a load-side average over a different rail, produce an independently checked budget with units, and identify precisely what data are missing before estimating practical runtime.

## 4. Transients, decoupling and power integrity

Power integrity concerns the quality of supply delivered to components, including droop and noise during switching. Signal integrity concerns the quality of information carried by signals. They interact: an unstable supply can corrupt digital operation and measurements.

**Worked L7: ideal capacitor droop.** An additional 20 mA for 2 ms supplied entirely by a capacitor, with an allowed capacitive voltage change of 0.1 V, requires C ≥ I delta-t / delta-V = 400 µF. With ESR=0.5 Ω, the extra immediate step is 10 mV. The total of these two modeled components is 110 mV at 400 µF, so if the total limit is 100 mV the capacitance must be at least 20 mA × 2 ms / 0.09 V ≈ 444 µF in this simplified model. The battery/regulator may supply some of the burst; real capacitors have effective-capacitance and parasitic limitations.

```mermaid
flowchart LR
  A["Power rail"] --> B["Short supply path"]
  B --> C["Load pin"]
  C --> D["Internal switching load"]
  C --> E["Local decoupling capacitor"]
  E --> F["Reference plane"]
  D --> F
  classDef supplyPath fill:#FEF3C7,stroke:#B45309,color:#452B12;
  class B,C,E,F supplyPath;
```

A decoupling capacitor supports rapidly changing current close to a device and helps lower supply impedance over a frequency range. Its package, solder pads, vias and loop path add parasitic inductance. Placement and return path matter, not just capacitance. Larger capacitance alone cannot solve every high-frequency problem. Follow manufacturer guidance on regulator stability and capacitor requirements.

### Model power-distribution impedance

Suppose a device current step is 50 mA and the allowed supply deviation is 25 mV. A simplified target impedance magnitude is Ztarget=deltaV/deltaI=0.025/0.05=0.5 Ω. This rough specification does not itself design the capacitor network or estimate resonances; frequency-dependent loading and layout require additional analysis and measurement.

If a radio activation causes brownout, the firmware can repeatedly restart and consume more energy than expected. Diagnose dynamic supply response before trying to optimize sleep code.

### Worked L7a: the same average current can have a different brownout risk

A low average current is necessary for long battery life, but it does not guarantee a reliable supply during every operation. Use a simple **Thevenin equivalent** (open-circuit voltage Voc and series resistance R) for a first pass: Vterminal = Voc − Ibat × R. Here Ibat is the total instantaneous battery-side current. This is a static approximation, not an electrochemical battery, regulator or transient model.

Consider a fictional 3.15 V source with 10 Ω effective series resistance, a constant 1 mA baseline, and two activities (sensor illumination and radio) each requiring another 12 mA for 10 ms every 100 ms. Assume their battery-side currents are known, independent and fixed; all other times have only the baseline. The downstream device requires at least 3.00 V in this teaching model.

| Schedule within 100 ms | Peak battery current | Average battery current | Minimum terminal voltage | Ideal voltage requirement |
| --- | ---: | ---: | ---: | --- |
| Both activities at 0–10 ms | 25 mA | 3.4 mA | 2.90 V | Fails |
| Sensor at 0–10 ms, radio at 10–20 ms | 13 mA | 3.4 mA | 3.02 V | Passes, only 20 mV margin |

Check the charge arithmetic: 25×10 + 1×90 = 340 mA·ms; 13×20 + 1×80 = 340 mA·ms. Dividing by 100 ms gives 3.4 mA in both cases. The two plans therefore have equal *requested charge per cycle* in this model before any brownout. They do not have equal peak current, resistive loss or guaranteed successful work. Staggering is only an option if the sensor sampling and radio deadlines, startup costs, data buffering and actual current waveforms permit it. A fictional 3.02 V minimum does not demonstrate a safe real margin.

**Undervoltage lockout (UVLO) and restart behavior.** Imagine an ideal supervisor that disables the load when the terminal voltage drops below 3.00 V and re-enables it at or above 3.10 V. Assume no off-state current and instantaneous decisions at separate observation steps. With the overlapping load still requested, the powered voltage is 2.90 V → disable; off voltage rebounds to 3.15 V → enable; the same demand causes another dip. Hysteresis (different falling and rising thresholds) can suppress chatter from smaller perturbations, but this example shows why hysteresis is not a guarantee if the full loaded/unloaded swing crosses both thresholds. If the example recovery threshold were 3.25 V, the load would instead remain off. Neither choice fixes an inadequate supply; treat an unexpected restart as a fault, not a reason to weaken a protection limit. Real UVLO, MCU brownout reset and battery-protection cutoff may be monitored at different nodes with different thresholds and timing. See [Analog Devices, UVLO and hysteresis](https://www.analog.com/en/resources/analog-dialogue/articles/adding-hysteresis-for-smooth-undervoltage-and-overvoltage-lockout.html) and [voltage supervisors and supply glitches](https://www.analog.com/en/resources/analog-dialogue/articles/voltage-supervisors-address-power-supply-noise-and-glitches.html).

**Independent practice, no hardware required:**

1. Draw the current and voltage traces over 100 ms. Repeat the arithmetic using R = 5 Ω and then 15 Ω. Which schedules satisfy the fictional 3.00 V limit? (At 5 Ω: both pass, minima 3.025 and 3.085 V. At 15 Ω: neither passes, minima 2.775 and 2.955 V.)
2. Build a separate discrete-time spreadsheet or host simulation. For each slot, sum simultaneous battery-side currents and calculate terminal voltage; report mean current, minimum terminal voltage, time below the requirement and missed reporting deadlines separately.
3. Test zero resistance, no activity, fully overlapping and disjoint activity, an exact threshold, a source that never reaches the recovery threshold, and a repeating restart. A negative-control test should expose an implementation that compares only the mean voltage to the cutoff. Treat a failed reporting interval as a failure rather than a successful low-energy cycle.
4. In a real design, first consult the approved cell's load/temperature curves, peak-current ratings, converter and supervisor specifications, and system minimum-voltage limits. Measure the battery-side terminal voltage/current and relevant regulated rail at startup and under normal operating bursts with suitable equipment; correlate a reset-cause indicator with the voltage trace where supported. The effective source impedance varies with cell condition and time scale; regulator current may rise as input voltage falls. Threshold tolerance, wiring resistance, transient duration and margin matter. Never change a battery protection limit or exceed its ratings to make a failing prototype run.

The engineering checkpoint is to explain why an estimated battery lifetime and a minimum-voltage/peak-current budget are separate constraints, and to show evidence for both without claiming a modeled waveform is a physical measurement.

## 5. PCB design: schematic, layout, and review

Printed circuit boards turn electrical connections into geometry. A schematic describes the intended connections; a layout implements them using component placement, copper layers, pads, vias and tracks.

```mermaid
flowchart LR
  A["Requirements and datasheets"] --> B["Schematic and ERC"]
  B --> C["Footprint assignment"]
  C --> D["Stackup and placement"]
  D --> E["Routing and DRC"]
  E --> F["Design review and fabrication outputs"]
  F --> G["Controlled bring-up"]
  classDef designPhase fill:#DBEAFE,stroke:#2563EB,color:#10223D;
  classDef checkPhase fill:#DCFCE7,stroke:#15803D,color:#143B24;
  class A,B,C,D,E designPhase;
  class F,G checkPhase;
```

| Item | Meaning | Review question |
| --- | --- | --- |
| Net | Electrically connected set of pins | Are power domains and names correct? |
| Symbol | Logical component in schematic | Are pin numbers and types correct? |
| Footprint | Physical pads and geometry | Does it match the specific package and orientation? |
| Stackup | Layers and dielectric geometry | Where do the reference and return currents flow? |
| Via | Connection between copper layers | Is reference continuity preserved on a layer transition? |
| ERC | Electrical rules check | Are connections suspicious, such as conflicting outputs? |
| DRC | Design rules check | Are board constraints and net connections respected? |
| BOM | Bill of materials | Are exact values, tolerances, packages and ratings defined? |

ERC and DRC catch particular classes of errors; passing them does not prove functionality, signal quality, safety or manufacturability. Review the chosen reference design, physical package drawing, power sequence, clock requirements, test points, connector pinout, and fabrication capabilities.

### A board-free laboratory

Using KiCad on a supported Mac setup, draw a conceptual low-voltage MCU sensor node: regulator, decoupling, supported MCU module, sensor interface, test points. Before routing, document the intended device supply, bus voltage compatibility, pull-ups, connector pinout and expected power budget from datasheets. Assign verified footprints, set fabrication constraints, run ERC and DRC, and record warnings with explicit justifications. This is a schematic/layout exercise only; do not claim a built or certified board unless it is actually fabricated and tested.

The official ECEN 5833 course page previously included power supplies, radio, antennas, board fabrication and bring-up. A Mac KiCad self-study exercise may be useful, but it does not automatically substitute for an Altium workflow specified by an instructor.

## 6. Signal integrity and return paths

A digital signal is an electrical waveform. Its transition speed, not just its clock or data rate, determines whether traces and interconnects need transmission-line reasoning. A physically short trace with slow edges may be approximated as a lumped connection; fast edges or long traces make propagation delay and impedance important.

| Topic | Physical intuition | Check |
| --- | --- | --- |
| Return path | Current must form a circuit with its source | A continuous reference plane near critical traces |
| Loop area | Larger loops can increase emissions and susceptibility | Keep signal and return paths close |
| Characteristic impedance | Relationship between traveling voltage and current | Geometry, dielectric, reference and fabrication |
| Reflection | Impedance mismatch sends part of a wave back | Termination suited to driver, load and topology |
| Crosstalk | Coupling between neighboring signals | Spacing, parallel length, reference plane |
| Differential pair | Information carried in difference between conductors | Pair geometry, skew, impedance and reference |
| EMI | Unwanted electromagnetic interaction | Loop control, filtering, source and layout |
| Antenna keep-out | Nearby materials affect antenna operation | Follow radio/module reference layout |

```mermaid
flowchart TB
  A["Driver"] --> B["Signal trace"]
  B --> C["Receiver"]
  C --> D["Reference return"]
  D --> A
  classDef tracePath fill:#DBEAFE,stroke:#2563EB,color:#10223D;
  class A,B,C,D tracePath;
```

Avoid routing critical traces over a split or gap in their reference planes; return current must detour, changing impedance and loop area. Reference-board guidelines are component- and stackup-specific. "Separate all grounds" is not a universal solution, especially for mixed-signal boards. Analyze the actual current paths.

### Worked reflection example

For an ideal lossless transmission line with characteristic impedance Z0 and a purely resistive load ZL, the reflection coefficient at the load is Gamma=(ZL-Z0)/(ZL+Z0). With Z0=50 Ω and ZL=100 Ω, Gamma=1/3. For a matched load ZL=Z0, Gamma=0. For an ideal open termination, Gamma approaches +1. For an ideal short, Gamma=-1. This is a conceptual calculation; a real design also depends on source impedance, multi-drop topology, receiver behavior, parasitics and frequency.

With propagation speed assumed to be 150 mm/ns, a 150 mm connection introduces 1 ns one-way delay. An edge with 0.5 ns rise time is not accurately modeled as instantaneous along the entire line. A 10 ns edge is a different situation even if both signals have the same repetition rate. Use the specific interface's guidelines, the actual board stackup and component specifications.

### Worked I2C pull-up estimate

A resistive pull-up R and total bus capacitance C form an RC response. For a first-order exponential, the 30% to 70% rise time is approximately 0.8473 RC. With 4.7 kΩ and 100 pF, the estimate is 0.8473×4700×100e-12 = 398.2 ns. Compare an actual interface's allowed rise time from the [NXP I2C specification](https://www.nxp.com/docs/en/user-guide/UM10204.pdf). A smaller R can improve rise time but increases the current drawn when the line is low. Choose a permitted pull-up from the actual device sink capability and waveform requirements, not just the simplified formula.

## 7. Radio and wearable constraints

Radio-frequency (RF) behavior depends on the radio, matching, antenna, board layout, surroundings, and applicable rules. A person's body can change attenuation and antenna characteristics. Do not assume a desk test represents an on-body wireless link.

**Worked L8: link budget.** Assume transmit power 0 dBm, two antenna gains of 0 dBi, path loss 70 dB and additional losses 3 dB. Estimated received power = 0+0+0-70-3 = -73 dBm. With a receiver sensitivity of -90 dBm under specified conditions, arithmetic margin is 17 dB. This is not a distance guarantee. Fading, orientation, interference, body shadowing, and protocol behavior change real reliability.

For radio modules, follow antenna keep-out, mounting, matching and regulatory guidance for the intended region. Changing antenna geometry or board ground can invalidate assumptions. Radio duty cycling interacts with latency, packet size, reconnection and retransmission. Estimate **energy per successful service**, not just per attempted packet.

## 8. Measure the board before optimizing

Use a controlled, low-voltage, appropriately current-limited supply and the manufacturer's bring-up procedure. Confirm the schematic and assembly, polarity, absence of obvious shorts, voltage rails and current limits before enabling subsystems. Scope or logic analyzer connections should be electrically appropriate and safely referenced. Seek lab supervision for unfamiliar equipment or power systems.

| Test | Evidence |
| --- | --- |
| Power-off visual and continuity inspection | Board assembly and obvious faults |
| Initial current-limited power-up | Rail voltage, current, unusual behavior |
| Reset and clock | Correct startup/reset behavior |
| Debug/program interface | Reproducible connection with correct configuration |
| Peripheral communication | Documented transaction decoded and compared to requirements |
| Active/sleep currents | Separate modes, supply and instrument range |
| Radio transient | Supply voltage and current versus time |
| Thermal observation | Conditions and actual component temperature within ratings |

A current measurement setup must cover both µA sleep and mA burst while having sufficient bandwidth and sample rate. Burden voltage or instrument autoranging may disturb the device. A slow average multimeter may miss short pulses. Report rail, voltage, firmware commit, radio state, measurement interval, instrument and settings. Do not call theoretical battery life a measurement.

### Worked L8a: a missed current burst can falsify the battery estimate

A periodic current waveform may look quiet if the measurement undersamples it. Consider an ideal, invented one-second battery-side workload: 20 mA during the first 2 ms, then 0.020 mA for 998 ms. Its charge is 20×0.002 + 0.020×0.998 = 0.05996 mA·s = 59.96 µC. Its true average is 0.05996 mA (59.96 µA), even though its peak is 20 mA.

| Ideal measurement model over each 1 s cycle | Reported average current |
| --- | ---: |
| Exact time integration | 0.05996 mA |
| Point sample every 10 ms, phase 5 ms (always misses burst) | 0.02000 mA |
| Point sample every 10 ms, phase 1 ms (one hit per 100 samples) | 0.21980 mA |
| True mean of each contiguous 10 ms aperture, then mean of all 100 apertures | 0.05996 mA |

With a constant phase, repeating the point-sample measurement for many cycles does not solve the error. The 2 ms burst was counted as either zero or 10 ms of active time. A true **integration aperture** averages the signal over an interval rather than sampling one instant: the first 10 ms bin has mean (20×2 + 0.020×8)/10 = 4.016 mA, and the other 99 bins have 0.020 mA. This ideal full-coverage integration retains total charge but hides the actual peak and width. Do not assume that a display average, triggered acquisition, or multimeter has contiguous, gap-free apertures.

**Measurement contract.** For piecewise-constant interval-average current I_k (mA) with actual nonoverlapping durations dt_k (s), charge in mAh is sum(I_k × dt_k)/3600, and mean current is charge in mA·s divided by total observed time. For instantaneous point samples the same weighted sum is an approximation requiring an appropriate integration method and sample/bandwidth assumptions. Gaps are unknown charge, not zero current; report coverage and bound the missing charge only with independently justified current limits. If both voltage and current vary, estimate energy from time-aligned voltage × current, not from the product of their separate averages. See [Tektronix, power consumption measurement techniques](https://www.tek.com/en/documents/whitepaper/11-power-consumption-measurement-techniques) for bandwidth, noise, range and transient limitations; [Nordic PPK2 documentation](https://docs.nordicsemi.com/r/bundle/ug_ppk2/page/ug/ppk/ppk_user_guide_intro.html) illustrates a current profiler with sample, average and charge outputs, not a guarantee for every waveform.

**Learning check.** Simulate the pulse and compare fixed-phase sampling against exact interval overlaps. Sweep the phase across one sample period; then shorten the pulse and vary the sampling interval. Verify charge using a known synthetic reference, and explicitly flag a missing interval. Keep the actual observed duration fixed for comparisons. On a supervised board, select an instrument with suitable bandwidth, range, sample rate and burden voltage, compare triggered high-resolution acquisition with a longer charge-accumulation recording, and log firmware and workload. A host simulation cannot characterize a physical battery or prove the instrument measured every transient.

**Sensitivity analysis:** Change retry rate, sensor sample interval and sleep current independently by ±20%. Compare the effect on energy per useful record. Record ranges instead of unrealistic precision when inputs are uncertain. A design that consumes less power by missing important events does not meet the original requirement.

## 9. Extended numerical exercise

A 3.0 V rail has a repeating 1000 ms cycle with no overlapping states.

| State | Current (mA) | Duration (ms) | Charge scale (mA·ms) |
| --- | ---: | ---: | ---: |
| Radio | 9 | 4 | 36 |
| Compute | 3 | 6 | 18 |
| Sleep | 0.012 | 990 | 11.88 |
| Total | - | 1000 | 65.88 |

Average 0.06588 mA = 65.88 µA. Under an ideal 120 mAh usable battery with this same battery-side current, runtime = 1821.49 hours, about 75.9 days. Sensor power, conversion, retries, startup, temperature, and cutoff were omitted. Use the [practical numerical checks](examples/check_practical_models.py) as a reference.

```python
stages = [(9, 4), (3, 6), (0.012, 990)]
period_ms = sum(duration for _, duration in stages)
assert period_ms == 1000
mean_ma = sum(current * duration for current, duration in stages) / period_ms
hours = 120 / mean_ma
assert abs(mean_ma - 0.06588) < 1e-10
print(f"Mean: {mean_ma * 1000:.2f} uA; ideal runtime: {hours:.2f} h")
```

### Portfolio project: energy-budget workbook

1. Define a fictional wearable's sample rate, time-to-report deadline and offline capacity.
2. Create a state table with mutually exclusive periods or correctly modeled overlapping rails.
3. Write a small Python/C tool returning charge, power, energy and ideal battery life with units.
4. Verify zero-duration, invalid negative input, missing states and mismatched period.
5. Compare one-at-a-time versus batch transmission and show the delay/memory trade-off.
6. Add sensitivity analysis and show which uncertain variable dominates.
7. When using physical hardware, measure with an appropriate instrument and compare estimates versus actual current profiles. Record the exact board and firmware version.

This project can start without a development board. A numerical model is not a measured wearable design.

## 10. Exercises and answers

1. Active 2 mA for 10 ms, sleep 2 µA for 990 ms. Mean?
2. Two identical 1000 mAh cells in series: is capacity 2000 mAh?
3. With unchanged activity, effective capacitance and frequency, compare dynamic power at 1.0 V versus 1.2 V.
4. What can be sacrificed if sample rate is reduced?
5. A deeper sleep saves 1 mW but costs an extra 2 mJ for entry/exit. Break-even duration?
6. Why does a 400 µF capacitor not necessarily guarantee enough transient protection?
7. Why is passing ERC and DRC insufficient to prove a board works?
8. With ideal 50 Ω characteristic impedance and 25 Ω load, reflection coefficient?
9. Why can body placement affect a wearable radio?
10. Explain why currents of separate voltage rails should not simply be added for total-energy calculations.

<details><summary>Answers</summary>

1. 0.02+0.00198=0.02198 mA=21.98 µA.
2. Ideal series voltage adds, Ah capacity stays 1000 mAh. Energy increases; real packs need appropriate matching and protection.
3. (1/1.2)² ≈ 0.6944 for the modeled dynamic component.
4. Detection latency, observable bandwidth, missed events and measurement quality.
5. 2 mJ / 1 mW = 2 s, with functionality and timing considered separately.
6. ESR, effective capacitance, inductance, regulator contribution/stability, layout and measurement conditions matter.
7. The tools check specified rule classes, not all electrical, physical or firmware behaviors.
8. (25-50)/(25+50)=-1/3.
9. Human tissue, antenna orientation, nearby material and movement can alter attenuation and radio characteristics.
10. Power is voltage times current; integrate each relevant power over time, accounting for conversion efficiency and losses.

</details>

## 11. Open-course and industry sources

- [TI SSZTA01, Energy Optimization](https://www.ti.com/document-viewer/lit/html/SSZTA01/GUID-71673865-16A3-48B6-91B4-4725395D3856): duty-cycle and mode-based MCU energy; its thermostat use case is separate from the original numerical examples above.
- [TI SLVA462](https://www.ti.com/lit/an/slva462/slva462.pdf): thermal resistance and power dissipation.
- [TI High-Speed Layout Guidelines, SCAA082A](https://www.ti.com/lit/an/scaa082a/scaa082a.pdf) and [High-Speed Interface Layout Guidelines, SPRAAV0A](https://www.ti.com/lit/an/spraav0a/spraav0a.pdf): return paths, signal topology, impedance, crosstalk and board layout. Follow the specific interface's constraints.
- [NXP I2C bus specification UM10204](https://www.nxp.com/docs/en/user-guide/UM10204.pdf): timing and electrical limits by mode.
- [KiCad schematic editor](https://docs.kicad.org/10.0/en/eeschema/eeschema.html), [PCB editor](https://docs.kicad.org/9.0/en/pcbnew/pcbnew.html), [macOS download](https://www.kicad.org/download/macos/): consult the documentation matching the installed version.
- [ECEN5833 course site](https://sites.google.com/colorado.edu/ecen-5833/home): prior published course scope; not a claim of future offerings.
- [MIT 6.002 Circuits and Electronics](https://ocw.mit.edu/courses/6-002-circuits-and-electronics-spring-2007/): circuit models, energy-storage elements and dynamic response.

Original examples L1–L8 and the extended practice preserve the original lesson's numerical scope and add physical-design analysis. No battery runtime, fabricated PCB, RF test, hardware measurement or certification is claimed. The linked numerical model is a host teaching tool.
