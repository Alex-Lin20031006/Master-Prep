# Electronics, Signals, Sensors, and Feedback for Embedded Engineers

> **Purpose:** Build the electrical, mathematical and measurement foundations needed for firmware, embedded systems and wearable sensing. This workbook integrates the previous Electronics and Signals and Embedding Sensors and Motors notebooks. It is designed for a first pass without a circuit board, followed by experiments on a suitable low-voltage educational system. All numeric examples use explicitly stated teaching assumptions; they are not claims about an actual sensor, medical device or motor.

[Study roadmap](README.md) | [C programming](C_Programming_and_Debugging.md) | [Embedded system design](ESE_Core/01_Embedded_System_Design.md) | [Low-power design](ESE_Core/05_Low_Power_Embedded_Design.md) | [Wearable systems](ESE_Core/10_Wearable_Systems_and_Embedded_AI.md)

## Learning route

| Stage | Learn | Demonstrate |
| --- | --- | --- |
| 1. Electrical foundations | Voltage, current, power, dividers, loading, digital levels | Predict a node voltage and understand what a meter changes |
| 2. Analog and signals | RC dynamics, impedance, amplifiers, sampling and frequency | Calculate settling and aliasing; explain why analog filtering matters |
| 3. Acquisition and sensor data | ADC, calibration, uncertainty, timing and sensor interfaces | Convert raw codes to physical units with explicit assumptions |
| 4. DSP and numeric implementation | Convolution, FIR, IIR, spectral analysis, fixed point | Implement a tested rolling filter and compare numeric results |
| 5. Feedback | Generic plant model, proportional/integral control, saturation | Run a software-only feedback simulation with observable limits |
| 6. Evidence and research | Test design, metrics, reproducibility | Produce a report and a small sensor-processing portfolio artifact |

Runnable copies of all five labs are in [the signals examples folder](ESE_Core/examples/signals). Run the C files with a C11 compiler and Python files with Python 3. The code is for host-side learning and reference testing, not production medical or motor-control firmware.

A useful habit: give every signal a name, unit, valid range, expected bandwidth, timestamp and source. A raw integer is not a temperature, acceleration, force, heart rate or reliable physical measurement by itself.

```mermaid
flowchart LR
    P["Physical quantity: light, acceleration, temperature"] --> S["Transducer"]
    S --> A["Analog front end: bias, gain, filter"]
    A --> D["ADC: sampling and quantization"]
    D --> CAL["MCU: calibration and validity"]
    CAL --> F["Digital processing"]
    F --> O["Log, display or BLE"]
    T["Clock, reference and power"] -.-> D
    T -.-> S
    classDef phys fill:#DBEAFE,stroke:#2563EB,color:#10223D;
    classDef ana fill:#FFF0D8,stroke:#C17C12,color:#4B3311;
    classDef digi fill:#DCFCE7,stroke:#15803D,color:#123528;
    class P,S phys;
    class A,D ana;
    class CAL,F,O digi;
```

## Part I — Electrical foundations

### 1. Quantities, units and electrical models

| Quantity | Unit | Meaning | Common confusion |
| --- | --- | --- | --- |
| Voltage V | volt (V) | Energy difference per charge | An absolute node voltage needs a reference |
| Current I | ampere (A) | Charge per second | Current must have a path |
| Resistance R | ohm (Ω) | Voltage/current relationship for an ohmic element | Not every element has constant R |
| Power P | watt (W) | Energy transferred per second | Power is not battery capacity |
| Energy E | joule (J) | Accumulated power over time | Convert Wh to J using 3600 J/Wh |
| Capacitance C | farad (F) | Charge per voltage in simple model | Capacitor voltage cannot step instantly under finite current |
| Inductance L | henry (H) | Relationship between current change and voltage | Inductor current cannot step instantly under finite voltage |

Ohm's law V=IR for an ohmic resistor. Under lumped-circuit assumptions, Kirchhoff's current law (KCL) balances currents entering and leaving a node, and Kirchhoff's voltage law (KVL) balances voltage changes around a closed loop. These models have limits at high frequency, when distributed fields and parasitics become important.

Using passive sign convention, DC resistor P=VI=I²R=V²/R, positive power dissipated. Energy E=∫Pdt; for constant power E=Pt. For changing current or voltage, use instantaneous product then integrate/average as appropriate.

**Unit practice:** 3.3 V × 0.6 mA =1.98 mW, not 1.98 W. Similarly, 2.2 kΩ =2200 Ω, 100 nF=10^−7 F, 1 ms=10^−3 s. Always convert before comparing.

### 2. Divider, loading and source impedance

For two series resistors R1 (above node), R2 (below node), no extra load:

$$I=\frac{V_{in}}{R_1+R_2},\qquad V_{out}=V_{in}\frac{R_2}{R_1+R_2}$$

**E1.** Vin=3.3 V, R1=2.2 kΩ, R2=3.3 kΩ. Total R=5.5 kΩ, I=0.6 mA, unloaded Vout=1.98 V. Total power=1.98 mW.

```mermaid
flowchart TB
    V["3.3 V"] --> R1["R1: 2.2 kOhm"]
    R1 --> X["Vout: 1.98 V without load"]
    X --> R2["R2: 3.3 kOhm"]
    R2 --> G["GND"]
    X -.-> LOAD["ADC input / additional load"]
    LOAD -.-> G
```

**New worked example: loading.** Add a 3.3 kΩ load from Vout to ground. The effective lower resistance is (3.3 kΩ || 3.3 kΩ)=1.65 kΩ. New Vout=3.3×1.65/(2.2+1.65)=1.414 V (rounded). The original output changes by about 0.566 V. A high-impedance instrument reduces loading but is not necessarily ideal.

Thevenin viewpoint: replace a linear two-terminal subnetwork with open-circuit Vth and series Rth. For the unloaded divider, Vth=1.98 V, Rth=R1||R2=1320 Ω (ideal source shorted for this calculation). A 3.3 kΩ load yields Vth×3300/(1320+3300)=1.414 V. This equivalent is particularly helpful when considering an ADC's dynamic sampling load.

**Measurement caution:** A multimeter in voltage mode is high impedance, but current mode is not. Follow the meter's instructions and suitable educational lab supervision. This workbook does not provide mains, hazardous power or high-energy equipment procedures.

### 3. Pull resistors, logic levels and interface loading

An undriven input may float at an unknown level. A pull-up biases a released signal high, pull-down biases it low. A push-pull output drives both levels. An open-drain output commonly pulls a line low or releases it; another path biases a released line high.

**E2.** A 3.3 V ideal supply and 4.7 kΩ pull-up, line pulled ideally to zero: I=3.3/4700=0.702 mA. Lower resistor means more low-state current and generally faster passive rise. Actual I²C rise-time, input levels, sink capability and capacitance constraints are specified in [NXP UM10204](https://www.nxp.com/docs/en/user-guide/UM10204.pdf) and device datasheets.

| Parameter | Why it matters |
| --- | --- |
| VIH / VIL thresholds | Guaranteed receiver interpretation |
| VOH / VOL levels | Guaranteed driver levels at specified loading |
| Absolute maximum ratings | Stress limits, not normal operating targets |
| Input leakage / capacitance | Static bias error and dynamic timing |
| Pull resistor and bus capacitance | Rise time and current trade-off |
| 5 V tolerance | Must be explicitly documented, never inferred from logic-high recognition |

**Illustration:** If a pull-up R=4.7 kΩ and hypothetical line capacitance=100 pF, RC=0.47 µs. Ideal first-order 30-to-70% rise time is RC ln(0.7/0.3)≈0.398 µs. This is a model; real device input/output, board parasitics and bus timing constraints need measurement. Do not turn this one estimate into approval of a particular bus.

A digital signal is still analog voltage/current underneath. Register configuration cannot fix an incompatible electrical interface. Review [Logic Design](Logic_Design.md) for noise margins and [Embedded System Design](ESE_Core/01_Embedded_System_Design.md) for buses.

#### 3.1 Schmitt-trigger input, leakage and release timing

A sensor interrupt pin may be open-drain and active-low: the sensor pulls the line low to signal an event, then releases it. When released, the pull-up charges the capacitance of the line. A slow or noisy edge can cause ordinary CMOS receivers to switch repeatedly or draw extra supply current if their input transition requirements are violated. A **Schmitt trigger** uses two different switching thresholds to reduce unwanted toggling, but cannot make a weak pull-up reach the required voltage. See [TI SCEA046B, Understanding Schmitt Triggers](https://www.ti.com/lit/ab/scea046b/scea046b.pdf) and [TI SCBA004E, Implications of Slow or Floating CMOS Inputs](https://www.ti.com/lit/an/scba004e/scba004e.pdf), especially the discussion of pull resistors.

**Two thresholds, one bit of history.** With an ideal non-inverting receiver, a rising transition crossing the upper threshold V(T+) sets the output high; a falling transition crossing the lower threshold V(T−) sets it low. Between them the output retains its preceding state. The hysteresis width is V(T+)−V(T−). For a classroom state model, use fixed thresholds of 2.0 V and 1.0 V, inclusive comparisons and an initial low state. These are illustrative, not a particular MCU's guarantees.

| Input (V) | 0.2 | 1.7 | 2.0 | 1.7 | 1.1 | 1.0 | 1.7 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Output | 0 | 0 | 1 | 1 | 1 | 0 | 0 |

At 1.7 V the same input can produce either output; history matters. A real datasheet specifies ranges for the switching thresholds and sometimes a minimum hysteresis width. Use a specified guarantee with margin, not the typical value or equality to a nominal threshold. For ordinary inputs, VIH(min) / VIL(max) define guaranteed logic-level regions, not exact switching voltages. Hysteresis can suppress bounded noise that does not cross the opposite threshold, not arbitrary contact bounce or asynchronous sampling hazards. Debounce and synchronization remain separate design decisions (see [Logic Design](Logic_Design.md#ch11--cdc-reset-debounce-and-verification)).

**Why a pull-up can fail even with unlimited waiting.** Model the released output and receiver as a total constant leakage current I(L) *leaving* the node toward ground, with capacitance C and pull-up R to a supply V(S). This is a simplified DC/worst-case leakage model; use the actual signed leakage limits and power states of all connected devices. Kirchhoff's current law gives C dv/dt=(V(S)−v)/R−I(L). Thus the final voltage is V(final)=V(S)−I(L)R, the time constant is τ=RC, and for initial voltage V0:

- v(t)=V(final)−(V(final)−V0) exp(−t/τ).
- For a rising edge with V0 below the target T, the finite crossing time exists only if V(final)>T. Then t(T)=τ ln((V(final)−V0)/(V(final)−T)).
- If V(final) equals T, the ideal rising curve only approaches T asymptotically; if below T, it never reaches T. Increasing the firmware delay cannot solve either case. A line already above a threshold does not require another rising-edge wait, but the initial logical state must still be established.

**Worked release:** Assume V(S)=3.3 V, V0=0.2 V, C=100 pF, R=10 kΩ and I(L)=50 µA (a hypothetical aggregate worst-case current, not a GPIO default). For a hypothetical rising-threshold range 1.6–2.2 V:

| R | Final voltage | τ | Earliest / latest crossing in this model |
| --- | ---: | ---: | --- |
| 10 kΩ | 2.8 V | 1.0 µs | 0.773 / 1.466 µs |
| 47 kΩ | 0.95 V | 4.7 µs | Neither finite crossing exists |

The 10 kΩ example needs a margin above the upper threshold, and a sample/decision deadline after the latest crossing plus propagation and synchronization time. For leakage alone the strict feasibility condition is R < (3.3−2.2)/50 µA =22 kΩ; that limit does not meet a finite timing requirement at equality. At 10 kΩ with a held-low voltage of 0.2 V, the resistor draws (3.3−0.2)/10 kΩ=310 µA. This is the pull-up branch current, not necessarily the sensor output's whole sink current, because leakage and other paths also contribute. A smaller R costs more asserted-state power and can exceed the driver's rated sink capability. Check VOL at actual load, worst-case supply/resistor tolerances, leakage direction and magnitude, input thresholds/capacitance, edge-rate limits, and operating/absolute-maximum voltage limits. Do not assume a powered-off input tolerates a pull-up.

**Practice and evidence:** Start with the hysteresis trace; change 1.1 V to 0.9 V and predict where the output falls. For the release circuit, solve with a swept R, C, leakage and upper threshold, explicitly mark unreachable targets, and compare each finite result with a numerical search on v(t). Test the equality case and a high-impedance pull-up that never reaches the threshold. On a real board, use an oscilloscope to measure the analog edge and logic output under representative loading, then check the actual device's specified margins and timing. A logic analyzer alone cannot establish analog voltage margin. These are board-free teaching models, not measurements or approval of a specific component combination.

### 4. Capacitors, inductors, RC and frequency response

For ideal C, i=C dv/dt. For ideal L, v=L di/dt. Finite current into C and finite voltage across L cause gradual changes. Energy stored in the ideal elements:

$$E_C=\tfrac12 CV^2,\qquad E_L=\tfrac12 LI^2$$

Assume a resistance R driving a capacitor C to ground, initially vC=0. A step Vs gives

$$v_C(t)=V_s(1-e^{-t/(RC)}),\quad \tau=RC$$

| Elapsed time | Fraction of final value |
| --- | --- |
| 0 | 0% |
| 1τ | 63.2% |
| 3τ | 95.0% |
| 5τ | 99.3% |

For initial value V0 rather than zero, vC(t)=Vs+(V0−Vs)e^−t/τ. Residual error decreases exponentially, not linearly.

**E3.** R=10 kΩ, C=1 µF, τ=10 ms. For 3.3 V step, after 10 ms vC≈2.086 V. Frequency-domain cutoff fc=1/(2πRC)=15.9 Hz for the RC low-pass measured across C.

```mermaid
flowchart LR
    VIN["Input voltage"] --> R["Series resistor R"]
    R --> VOUT["Output across C"]
    VOUT --> C["Capacitor C"]
    C --> GND["Ground"]
```

**Frequency response and impedance.** For sinusoidal steady state, capacitor impedance ZC=1/(jωC), inductive ZL=jωL, ω=2πf. In the ideal low-pass above,

$$H(j\omega)=\frac{1}{1+j\omega RC},\qquad |H|=\frac{1}{\sqrt{1+(f/f_c)^2}}$$

At f=fc, amplitude ratio 1/√2≈0.707 or about −3.01 dB; phase is −45°. At 10fc, amplitude≈0.0995 (−20.04 dB). Cutoff is not a brick wall. For voltage amplitude ratios, dB=20 log10(|Vout/Vin|); for power ratios, dB=10 log10(Pout/Pin). When using voltage ratios to infer power, impedance assumptions matter.

**New worked example:** Choose a teaching RC with R=3.3 kΩ,C=100 nF. τ=330 µs, fc≈482.3 Hz. A 1 kHz component is reduced to 1/sqrt(1+(1000/482.3)^2)≈0.434 (−7.24 dB). This may be inadequate anti-alias attenuation for a particular sample rate; define desired passband and required stopband before choosing a filter.

An ideal first-order high-pass (series C, output across R) has H=jωRC/(1+jωRC). At DC its response is zero, so it can remove constant offset but also attenuate meaningful slow phenomena. Real component tolerance and source/load impedances alter these results.

**Exercise:** A first-order RC has R=100 kΩ,C=100 nF. τ=0.01 s. A 1% residual error from a step requires e^−t/τ≤0.01, so t≥4.605τ≈46.1 ms. A vague statement such as “wait five milliseconds” is not enough; derive timing from required error and actual model.

### 5. Analog front ends: gain, offset and sensor protection

An analog front end (AFE) prepares a signal for conversion. Examples include amplification, buffering, biasing into ADC input range, differential sensing and analog filtering. A sensor's output may be too small, too noisy, at the wrong common-mode voltage, or too high impedance for an ADC.

For an ideal negative-feedback non-inverting op-amp with Rf feedback and Rg to a reference ground, gain=1+Rf/Rg. Ideal inverting gain=−Rf/Rin. These formulas assume linear, unsaturated operation with suitable supply rails, bandwidth and feedback. Real amplifiers have input bias currents, finite open-loop gain, input common-mode limits, output swing limits, slew rate, offset, noise, and stability requirements with load capacitance.

**New example:** Gain four (Rf=30 kΩ,Rg=10 kΩ in ideal model) maps a 0.1–0.5 V signal to 0.4–2.0 V. With a 3.3 V conversion range, this fits the ideal input span; actual amplifier output range and reference need checking. If input reaches 1 V, predicted 4 V cannot fit and can clip. Clipped data cannot be recovered by later scale conversion.

```mermaid
flowchart LR
    SENSOR["Small sensor signal"] --> BUF["Buffer / gain"]
    BIAS["Offset and reference"] --> BUF
    BUF --> LPF["Analog anti-alias filter"]
    LPF --> ADC["ADC"]
    ADC --> CAL["Calibrate to physical units"]
```

| Design concern | Question to ask |
| --- | --- |
| Input impedance | Does the AFE load the sensor or divider? |
| Common-mode and differential range | Can both input pins operate in their valid ranges? |
| Gain and full-scale | Will meaningful signals use enough codes without clipping? |
| Noise bandwidth | How much unwanted noise reaches conversion? |
| Settling and stability | Does output reach required accuracy during acquisition? |
| Reference integrity | Is the conversion scale stable under supply/load changes? |
| Protection | Is the interface within normal operating and stress specifications? |

For wearable analog channels (e.g. light sensors), signal-specific sensor datasheets, privacy and safety requirements matter. Use synthetic offline data for early study, not unvalidated physiological decisions. More domain context is in [Wearable Systems](ESE_Core/10_Wearable_Systems_and_Embedded_AI.md).

## Part II — Acquisition and signals

<a id="s1"></a>

### 6. Measurement, calibration and uncertainty

A transducer converts a physical phenomenon into a signal. The output may be resistance, voltage, current, charge, pulses or digital codes. Sensor electronics convert and communicate data; firmware maps raw output to units, checks validity and timestamps it.

| Term | Meaning | Example |
| --- | --- | --- |
| Resolution | Smallest representable distinguishable step under a defined model | ADC code spacing |
| Accuracy | Closeness to a reference value | A scale reading near known mass |
| Precision | Repeatability/spread under specified conditions | Similar readings over repeats |
| Offset | Additive error | Nonzero reading at known zero |
| Gain error | Scale/slope differs from desired relationship | Measures twice expected change |
| Nonlinearity | Deviation from chosen linear relationship | Curvature across range |
| Drift | Slow change over time/environment | Bias changes with temperature |
| Hysteresis | Reading depends on prior history | Different response when increasing/decreasing |
| Saturation | Input or output outside useful operating range | Clipped ADC or amplifier |
| Uncertainty | Quantified limits of measurement knowledge | Reference, repeatability and calibration contributions |

High resolution does not prove high accuracy or precision. An ADC can produce many distinct codes around an incorrect offset. Repeated averaging can reduce suitable random variation but does not remove a constant bias.

#### 6.1 Two-point calibration

Let y=a x+b, where x raw code and y reference quantity. For distinct x1,x2,

$$a=\frac{y_2-y_1}{x_2-x_1},\qquad b=y_1-ax_1$$

**M1.** 0 °C→100 counts, 100 °C→3100 counts. a=100/3000=1/30 °C/count, b=−100/30 °C. At 1600 counts, T=50 °C.

**Additional E4 calibration example:** 1000→10 units, 3000→30 units gives slope 0.01 and intercept zero. Code 2500 maps to 25 units. These two anchors define a model, not proof that every intermediate point is linear or that extrapolation is valid.

Calibration procedure in a safe educational measurement context: define reference and units, collect paired measurements at distinct stable conditions, fit the model, inspect residuals, validate against held-out points, record sensor identity, timestamp, environmental conditions and reference uncertainty. Keep calibration coefficients versioned. Different sensors can require nonlinear models or temperature compensation.

Example residuals: references 10,20,30; calibrated values 10.2,19.7,30.1. Errors +0.2,−0.3,+0.1; bias average=0; RMSE=sqrt((0.04+0.09+0.01)/3)≈0.216 units. Zero mean error does not mean each reading is correct.

#### 6.1a A calibration is not yet a validation: a board-free review

Continue the fictional M1 temperature conversion. Two reference points fix the line exactly, so obtaining zero error at both fitted points says little about how well the model predicts new readings. Separate the data used to establish the coefficients from observations used to check the result. A **check standard** is an independent reference measurement used to detect bias or changes in the measurement process. See the [NIST handbook on check standards](https://itl.nist.gov/div898/handbook/mpc/section1/mpc12.htm) and [control of linear calibration](https://itl.nist.gov/div898/handbook/mpc/section3/mpc37.htm).

In this simple teaching example the raw code must be an integer in the range 0–4095, the two anchors are 100 counts at 0 °C and 3100 counts at 100 °C, and the declared interpolation domain is deliberately limited to these anchors. The held-out check rows below were invented separately to illustrate residuals; they are not collected data or evidence of physical linearity. Predict temperature as (raw − 100)/30 °C. This is algebraically equivalent to the slope/intercept form, and evaluating relative to the first anchor makes its units and offset easier to see.

| Purpose | Raw count | Independent reference (°C) | Predicted (°C) | Error predicted − reference (°C) |
| --- | ---: | ---: | ---: | ---: |
| Fit anchor | 100 | 0.0 | 0.0 | 0.0 |
| Fit anchor | 3100 | 100.0 | 100.0 | 0.0 |
| Held-out check | 850 | 24.8 | 25.0 | +0.2 |
| Held-out check | 1600 | 50.3 | 50.0 | −0.3 |
| Held-out check | 2350 | 74.9 | 75.0 | +0.1 |

| Statistic on the three held-out checks only | Result | What it tells us |
| --- | ---: | --- |
| Mean signed error (bias estimate) | 0.0 °C | Positive and negative errors cancel |
| Root mean squared error (RMSE) | 0.216 °C | Typical squared-error magnitude of these checks |
| Maximum absolute error | 0.30 °C | Worst observed check residual, not a general worst-case bound |

If a fictional requirement allows at most 0.25 °C absolute error on **every check**, the dataset fails even though mean signed error is zero and RMSE is below 0.25 °C. Do not declare success just because an aggregate metric looks good. Choose acceptance criteria before inspecting results. A real validation demands adequate independent reference points, repeated measurements over operating conditions, stated reference uncertainty and a justified decision rule (for example, a guard band for uncertainty). A few check points, or a perfect fit on two anchors, cannot establish an uncertainty bound across the whole range. See [NIST uncertainties of calibrated values](https://itl.nist.gov/div898/handbook/mpc/section3/mpc3672.htm).

**Firmware contract for this exercise:** First require a valid acquisition status; next require an integral raw code in the ADC range; only then require the raw count to fall in the documented interpolation domain. Return an explicit status and value; an invalid result has no numeric measurement. Do not silently clamp or extrapolate. A valid endpoint mapping to 0 °C is not an error. A device may signal saturation even when the raw code is within the integer range, so inspect its actual validity/status fields separately.

| Input or situation | Expected teaching behavior |
| --- | --- |
| 100, status valid | 0 °C, valid |
| 3100, status valid | 100 °C, valid |
| 99 or 3101, status valid | Reject: outside calibrated domain |
| −1 or 4096 | Reject: outside ADC code range |
| 1600, status invalid or saturated | Reject: acquisition invalid |
| Identical raw anchors | Reject calibration: no nonzero count interval |
| Nonfinite reference, or endpoints implying an unusable zero slope | Reject calibration rather than silently use it |

**Independent implementation exercise:**

1. Trace 100, 850, 1600, 2350 and 3100 by hand, then implement the conversion and return the status separately from the value. Include units in variable names. The integer raw interval and calibrated physical interval are different requirements.
2. Write tests from the table first. Compare every integer from 100 through 3100 with an independently evaluated rational reference (raw − 100) × 100 / 3000. In C, make intermediate arithmetic wide enough and specify rounding if using fixed point; never rely on implicit integer truncation.
3. Test a second fictional sensor with the same raw anchors but reversed references (100 and 0 °C). A negative slope is not necessarily invalid; reject it only if your actual sensor contract requires an increasing response.
4. Recompute bias, RMSE and maximum absolute error from the held-out rows, and write a regression check that fails for the 0.25 °C per-point criterion. Show that accidentally averaging the signed residuals alone would have incorrectly accepted the example.
5. Keep sensor identity, calibration version, raw and converted values, timestamps, reference uncertainty and operating conditions in a report. If you later use real hardware, collect independent reference observations and repeat at different conditions under appropriate supervision, rather than claiming the simulated residuals as measured accuracy.

The competency target is to distinguish **raw code**, **calibration model**, **validation residual**, **measurement uncertainty**, and **acceptance criterion** in both code and a clear engineering explanation. The numeric table is a model verification exercise, not a certified calibration or validation of a physiological sensor.

#### 6.2 Error budgets

**M2.** Independent zero-mean random uncertainties σ1=0.2 °C, σ2=0.3 °C. Combined standard deviation sqrt(0.2²+0.3²)=0.3606 °C under those assumptions. Treating the same numbers as worst-case magnitudes aligned in sign, a conservative bound is 0.5 °C. Correlations change the variance calculation:

$$Var(X+Y)=Var(X)+Var(Y)+2Cov(X,Y)$$

Do not use root-sum-square (RSS) for arbitrary systematic biases. Record whether each contribution is a bound, standard deviation, reference uncertainty or spec at a defined condition. A more detailed uncertainty budget may include quantization, calibration reference, temperature drift, nonlinearity and timing.

### 7. ADC: from voltage to a code

<a id="s2"></a>

Sampling chooses a point in time; quantization approximates amplitude with one of a finite set of codes. A unipolar ideal n-bit converter with span [0,Vref) has 2^n bins and max code 2^n−1. Let q=Vref/2^n. One useful teaching mapping is floor(V/q) clipped to valid codes; reconstruct using bin midpoint (code+0.5)q. Another simplified mapping uses code×q; full-scale endpoint calibration sometimes instead uses code×Vref/(2^n−1). They represent different conventions. The real device transfer characteristic governs.

**E4/M3.** 12 bits, Vref=3.3 V. q=3.3/4096=0.000805664 V or 0.805664 mV. In the simple code×q model, code 2048→1.65 V. For bin-midpoint reconstruction in the non-saturated interior of ideal floor quantization, error bound ±q/2≈0.402832 mV. Real ADC offset/gain, nonlinearity, noise, reference and acquisition errors add to the budget.

**Temperature conversion example.** Hypothetical sensor V=0.5+0.01T with T in °C and V in volts. Input code 2048 using code×q gives V≈1.65 V and T≈115 °C. This arbitrary linear model is not a real device's transfer characteristic; temperature/heart rate/acceleration cannot be inferred if sensitivity, offset, unit and reference are unknown.

| Property | Interpretation |
| --- | --- |
| Offset error | Transfer characteristic shifted |
| Gain error | Effective slope error after offset correction |
| DNL (differential nonlinearity) | Width of code bin relative to ideal LSB |
| INL (integral nonlinearity) | Departure from chosen reference straight line |
| Missing codes | Some output codes not produced under specified behavior |
| Reference accuracy/noise | Scale and time variation of conversion |
| Effective number of bits (ENOB) | Noise/distortion performance metric; not simply bit count |

For an ideal uniform error model with appropriate distribution, quantization RMS=q/√12. For a full-scale sine and ideal quantization noise assumptions, SNR≈6.02N+1.76 dB. For 12 bits ≈74.0 dB. ENOB=(SINAD−1.76)/6.02 using compatible measurement assumptions. Measured SINAD includes noise and distortion; real ENOB depends on frequency, sample rate, frontend and conditions. For SINAD=62 dB, ENOB≈10.0 bits. Do not declare a noisy 12-bit converter 12-bit accurate because it reports 4096 codes.

See [Analog Devices MT-001](https://www.analog.com/media/en/training-seminars/tutorials/MT-001.pdf) for the derivation and assumptions rather than generalizing the ideal formula to every signal.

#### 7.1 ADC architectures and firmware concerns

| Architecture | Typical trade-off | Firmware concern |
| --- | --- | --- |
| SAR (successive approximation) | Discrete conversion, good general-purpose latency | Acquisition time, reference settling, channel switching |
| Sigma-delta | Oversampling/noise shaping and digital filtering | Output rate, filter group delay, settling, alias considerations |
| Flash | Parallel comparison; fast, high hardware cost for high resolution | Interface, throughput and power |
| Integrated digital sensor converter | Analog details internal, output codes/registers | Configured ODR, full scale, status/validity and calibration |

These are categories, not guaranteed specs. Use actual datasheet values. Sampling rate, conversion rate, throughput and delivered output data rate can differ.

#### 7.2 Sampling capacitor and acquisition settling

A simplified sample/hold capacitor charged through source resistance sees RC settling. If initial step is full range and target error ≤q/2, e^−t/RC≤1/2^(n+1), so t≥(n+1)ln2 · RC. This is a first-order lumped approximation only; ADC input switches, differential/common-mode behavior, amplifier settling, nonlinear resistance and recommended external networks can matter.

**New example:** Effective R=2 kΩ, C=20 pF -> τ=40 ns. For 12 bits the modeled half-LSB criterion requires 13 ln2×40ns≈360.4 ns. If configured acquisition is 100 ns, model predicts about e^−2.5≈8.2% residual for a full-scale step, far larger than half LSB. Do not rely on this simplified number as the actual device timing; consult its datasheet and measure channel-to-channel settling.

```mermaid
flowchart LR
    SRC["Sensor source"] --> RES["Source / switch resistance"]
    RES --> SW["Acquisition switch"]
    SW --> C["Internal sampling capacitor"]
    C --> CONV["Conversion logic"]
    CLK["ADC timing"] -.-> SW
    CLK -.-> CONV
```

#### 7.2a Channel switching: the previous channel can bias the next sample

A multiplexer (MUX) connects different analog sources to one converter. Suppose the simplified sampling capacitor holds voltage h from its previous acquisition, and the next source has a constant voltage v. For one acquisition interval t with effective time constant τ=RC, its final voltage is

**h_next = v + (h − v)e^(−t/τ).**

Define α = e^(−t/τ), the fraction of the initial error remaining; then h_next = αh + (1−α)v. A larger source resistance, other things equal, makes τ larger, and at fixed t leaves more residual error. This is a **settling error**, not an ADC quantization error. This example assumes a single capacitor that retains the last acquired voltage between acquisitions, a linear effective RC path and no other reset, precharge, charge-injection or loading effects. Actual ADCs need not follow this state model. See [Analog Devices' multiplexed acquisition article](https://www.analog.com/en/resources/analog-dialogue/articles/demystifying-data-acquisition-systems.html) and [ST AN2834](https://www.st.com/resource/en/application_note/an2834-how-to-optimize-the-adc-accuracy-in-the-stm32-mcus-stmicroelectronics.pdf) for real channel switching and input-impedance considerations.

**Worked model:** two steady channels A=0.2 V and B=1.4 V; hypothetical 4-bit converter with 1.6 V span (ideal LSB 0.1 V). Take α=1/4 on both channels, h initially settled to A. Use an acquisition error budget of half an LSB (0.05 V) for illustration; the actual design may allocate less than this to settling alone.

| Acquisition | Selected voltage (V) | Held voltage at end (V) | Absolute residual (V) | Meets settling budget? |
| --- | ---: | ---: | ---: | --- |
| B1 | 1.4 | 1.100000 | 0.300000 | No |
| B2 | 1.4 | 1.325000 | 0.075000 | No |
| B3 | 1.4 | 1.381250 | 0.018750 | Yes |
| A1 | 0.2 | 0.495313 | 0.295313 | No |
| A2 | 0.2 | 0.273828 | 0.073828 | No |
| A3 | 0.2 | 0.218457 | 0.018457 | Yes |

Notice that the bias reverses direction: the first B measurement is too low and the first A measurement is too high. Even if the inputs themselves are perfectly steady, their conversion results can depend on scan order. Averaging the switching transient as if it were random noise does not solve the problem.

For a constant target and identical acquisition intervals in this fictional model, after m intervals the residual magnitude is |h_initial−v|α^m. Discarding conversions can help only if the hardware's documented behavior supports comparable cumulative settling; one discarded result is not a universal fix. Here three acquisitions are required from the full 1.2 V channel step (retain the third, discard the first two). If each acquisition plus conversion and overhead consumes 1 ms, repeating A,A,A,B,B,B retains one sample of each channel per 6 ms or about 166.7 samples/s **per channel**; this is not 1,000 retained samples/s.

For an ideal 12-bit 3.3 V span, q = 3.3/4096 V and q/2 ≈ 0.402832 mV. With τ=80 ns, initial step 1.2 V, and the entire half-LSB budget allocated to settling, require t ≥ τ ln(1.2/(q/2)) ≈ 639.945 ns using volts consistently. A full 3.3 V step requires about 720.873 ns. Round a configured acquisition time upward to a supported setting after checking clock uncertainty and reserve margin for other errors. If the initial error is already within the budget, the mathematical RC bound is zero additional time, but the ADC still needs its specified minimum acquisition/conversion timing. Being within half an LSB in analog settling does not guarantee the exact ideal digital code when the true input is near a code boundary.

**Independent practice:** repeat the table with α=1/2 and find the number of B acquisitions required starting from settled A: residual at the fourth is 0.075 V (fails) and at the fifth is 0.0375 V (passes). Build an independent spreadsheet or small model that carries h across every channel selection. Check same-channel repeat, A→B and B→A, initial conditions, unequal source resistance and different acquisition times. A mutant that resets h to zero before each measurement or replaces h with v before computing the transient must fail a suitable trace. For a real board, use safe known in-range inputs, the reference manual and sensor-drive requirements, compare alternating-channel versus single-channel conversions and vary acquisition duration. Record settings, source/reference tolerance, retained conversion rate and residual differences before deciding whether to increase sample time, change scan order, buffer the source, or redesign the front end. Treat the above values only as a host-side first-order model, not a measured analog circuit or a recommendation for a specific sensor.

#### 7.3 Calibration in firmware and data quality

Use explicit scale, offset, units, signedness and conversion model. For integer calculations, avoid overflow by widening before multiply; for scaled negative values use deliberate rounding. Validate range, treat saturated or stale readings appropriately, and do not substitute previous value without indicating freshness. Store raw and converted values where practical, along with calibration version.

```mermaid
flowchart TD
    RAW["Raw code with acquisition timestamp"] --> V{"Range and status valid?"}
    V -->|No| ERR["Mark invalid; record reason"]
    V -->|Yes| CAL["Apply versioned calibration"]
    CAL --> F["Optional DSP filter"]
    F --> OUT["Value, units, quality, timestamp"]
    ERR --> OUT
```

#### 7.4 From a code to a decision: threshold uncertainty

A code does not identify one exact input voltage. In the **floor-quantizer teaching model** introduced above, an in-range code `c` represents the entire half-open bin [c q, (c+1)q), where q=Vref/2^n. The lower endpoint belongs to that bin; the upper endpoint belongs to the next bin. Midpoint reconstruction is an estimate, not an observation of the precise analog input. This convention is chosen for transparent arithmetic, not as a universal ADC specification. For example, the [TI ADCS7476 datasheet, Figure 27](https://www.ti.com/lit/ds/symlink/adcs7476.pdf) uses a half-LSB first transition instead. Always obtain the actual transfer characteristic and endpoint behavior from the selected device.

Imagine an educational 3-bit converter with an 8 V mathematical span (not a recommendation to apply 8 V to any board). Each bin is 1 V wide; code 3 represents [3,4) V. A fictional software requirement asks whether a reading is **at or above 3.5 V**. Code 3 alone cannot tell us; the input might have been 3.2 V or 3.8 V. The estimate 3.5 V would misleadingly imply certainty.

| Code | Possible input interval in the model | Decision relative to 3.5 V |
| ---: | --- | --- |
| 2 | [2,3) V | BELOW |
| 3 | [3,4) V | AMBIGUOUS |
| 4 | [4,5) V | AT_OR_ABOVE |

Let L=c q and U=(c+1)q be the bin limits, and let T be the threshold. For a valid in-range sample and exact model parameters, return BELOW when U ≤ T; return AT_OR_ABOVE when L ≥ T; otherwise return AMBIGUOUS. In particular, U=T is BELOW since the upper endpoint is excluded. The distinction is important when implementing comparisons: replacing ≤ with < misclassifies a whole boundary bin as ambiguous.

**12-bit example:** Use the same ideal 3.3 V span as E4/M3 and a hypothetical 1200 mV threshold. The table uses *rounded display values*; compare the exact limits, not the printed decimal values.

| Code | Lower limit (mV) | Exclusive upper limit (mV) | Midpoint (mV) | Decision |
| ---: | ---: | ---: | ---: | --- |
| 1488 | 1198.828 | 1199.634 | 1199.231 | BELOW |
| 1489 | 1199.634 | 1200.439 | 1200.037 | AMBIGUOUS |
| 1490 | 1200.439 | 1201.245 | 1200.842 | AT_OR_ABOVE |

Code 1489's midpoint is above 1200 mV while part of its bin is below 1200 mV. A two-state comparison of the midpoint therefore loses useful information. For integer millivolt reference and threshold values, avoid division and rounding by comparing (c+1)×Vref_mV ≤ T_mV×2^n and c×Vref_mV ≥ T_mV×2^n. The products have units of mV·counts; choose a sufficiently wide integer type *before* multiplication. This is a mathematical decision on a simplified converter, not a medical alert algorithm.

**Validity comes first.** Reject malformed codes or invalid acquisition status. Endpoint codes alone do not establish whether a sample clipped: in-range voltage near a rail and over-range input may produce the same returned code. If saturation or range validity cannot be established, preserve the uncertainty instead of inventing an exact voltage. The model above assumes the input actually lies in the nominal range, the reference is exact and the transfer curve ideal. To analyze real decisions, include reference tolerance, settling, offset/gain/linearity error, noise and any sensor calibration error. A band around the threshold designed for these effects may widen the ambiguous region. Hysteresis (separate rising and falling thresholds) can avoid repeated toggling, but does not make uncertain measurements accurate. See the [Analog Devices converter linearity tutorial](https://www.analog.com/en/resources/technical-articles/inldnl-measurements-for-types-of-highspeed-adcs.html) for code-transition and bin-width concepts.

**Independent practice (no sensor required):**

1. Draw an eight-bin staircase for the 3-bit model. Change the threshold to exactly 4 V: code 3 must be BELOW and code 4 must be AT_OR_ABOVE. Explain which endpoint is included.
2. Implement a three-state decision function with a separate INVALID result. Validate the code range, threshold range and acquisition status first. Choose an arithmetic width based on the supported resolutions and voltage units. Test the 12-bit cases above, a rejected code 4096, an invalid status with code 1489, and the two exact-transition cases from step 1. Assume the threshold lies in [0,Vref] for this exercise.
3. Independently enumerate test voltages at the lower edge, midpoint and just below the upper edge of each small-model bin. Verify that every returned BELOW or AT_OR_ABOVE is consistent with all inputs represented by that code. Check exact transition thresholds and thresholds within a bin. Deliberately replace the three-state classifier with a midpoint-only Boolean comparison and show the failure on code 3 with T=3.5 V.
4. Describe why repeating a DC conversion does not automatically recover an exact voltage; averaging and noise behavior require their own assumptions. Before adapting this exercise to a real board, identify the converter's documented transfer convention and how the acquisition system reports range/error status.

The goal is to explain **quantization bin**, **code transition**, **reconstruction**, **threshold comparison**, and **ambiguous decision**, and demonstrate boundary tests before using ADC values in a firmware decision.

#### 7.5 Ratiometric sensing: when the supply voltage is not the measurement

A resistive sensor may be read as part of a voltage divider. Suppose a known resistor Rtop connects the excitation voltage Vexc to the measurement node, and the unknown sensor resistance Rs connects that node to ground. Under the ideal unloaded DC model of §2, Vnode=Vexc·Rs/(Rtop+Rs). An ADC measures a ratio to its reference voltage Vref. A **ratiometric measurement** deliberately uses the same excitation as the ADC reference, so that common changes in the two voltages cancel in that ratio:

- General ratio: x=Vnode/Vref=(Vexc/Vref)·Rs/(Rtop+Rs).
- For Vexc=Vref>0: x=Rs/(Rtop+Rs). Solving for resistance gives Rs=Rtop·x/(1−x), for 0≤x<1.

This is why a battery-dependent voltage can still encode a stable resistance ratio. It does not mean the ADC or sensor is independent of every possible power-supply effect. See [Analog Devices, A Simple Thermistor Interface to an ADC](https://www.analog.com/en/resources/design-notes/a-simple-thermistor-interface-to-an-adc.html) and [TI SBAA338A](https://www.ti.com/lit/an/sbaa338a/sbaa338a.pdf) for physical implementation considerations.

**Board-free trace:** Rtop=10 kΩ, Rs=10 kΩ; use the ideal 12-bit floor quantizer from §7, so M=4096 and code=floor(M·x) for an in-range input. These are hypothetical quantities, not a selected actual sensor or converter.

| Excitation (V) | Reference (V) | Node (V) | Code | Estimated Rs (kΩ), assuming common excitation |
| ---: | ---: | ---: | ---: | ---: |
| 3.3 | 3.3 | 1.65 | 2048 | 10.005 |
| 3.0 | 3.0 | 1.50 | 2048 | 10.005 |
| 3.0 | 3.3 | 1.50 | 1861 | 8.331 (wrong model) |

The estimates above reconstruct x=(code+0.5)/M, then apply the resistance formula. The third row demonstrates an error caused by violating the shared-reference assumption: the sensor did not change resistance. If the excitation/reference ratio is independently known, it can be included in the model instead.

**Quantization is still present.** For a valid unsaturated sample with code c, x lies in [c/M,(c+1)/M). Since Rs increases monotonically with x, the corresponding resistance interval is [Rtop·c/(M−c), Rtop·(c+1)/(M−c−1)) when c<M−1. For code 2048, this is [10,000,10,009.77) Ω; the midpoint *in ratio space* estimates 10,004.88 Ω. For the maximum code, the ideal upper bound is unbounded; do not divide by zero or treat an endpoint code as proof of a specific resistance or disconnection. In a real design, range validity and fault diagnosis require independent evidence.

**What remains in the error budget?** Rtop tolerance and drift, sensor self-heating (its dissipated power changes with excitation), leakage/loading, sampling and reference settling, quantization, noise and ADC errors still matter. Common excitation cancels in the ideal ratio only when the relevant input and reference track together; unequal filtering and dynamic changes can prevent cancellation. A thermistor also requires its actual resistance-to-temperature calibration model, not an arbitrary linear conversion. Check device-specific operating limits before connecting hardware.

**Independent practice:** With the same Rtop and shared reference, predict the codes for 5 kΩ and 20 kΩ (1365 and 2730). Change both supply and reference from 3.3 to 2.5 V; predict the same codes in the ideal model. Independently enumerate small integer resistances and resolution levels, test that reconstruction intervals contain the original resistance, and handle max code, out-of-range code, invalid status and zero reference explicitly. Finally, deliberately assume a constant reference while changing only excitation; explain why that software can incorrectly report changes in sensor resistance. For a real board, validate the transfer convention, error budget and fault behavior before interpreting physical data.

### 8. Sampling, aliasing and timestamps

Taking fs samples/s at uniform interval Ts=1/fs. 50 Hz means one sample every 20 ms; 200 Hz means 5 ms. An ideal band-limited signal can be reconstructed under appropriate sampling theorem assumptions when fs exceeds twice its highest relevant frequency. In practical design, unwanted high-frequency components and a real anti-alias filter transition band mean extra margin.

**E5.** 70 Hz sampled at 100 Hz has a 30 Hz alias (|70−100|). The sign/phase of the sampled sinusoid can differ, but the ambiguity remains. **M4.** 900 Hz sampled at 1000 Hz aliases to 100 Hz. A spectral peak at 100 Hz does not establish a physical 100 Hz source.

For a tone, folding to [0, fs/2] can be computed using f_alias=abs(((f+fs/2) mod fs)−fs/2). For 65 Hz sampled at 100 Hz, 35 Hz. More generally, shifted spectra overlap if bandwidth is not properly constrained. A digital filter applied after conversion cannot generally identify which physical frequency produced a given alias.

```mermaid
flowchart LR
    HIGH["70 Hz physical sinusoid"] --> SAMPLE["100 samples/s"]
    LOW["30 Hz candidate sinusoid"] --> SAMPLE
    SAMPLE --> AMBIG["Ambiguous discrete-time frequency (phase may differ)"]
    AA["Analog anti-alias attenuation before conversion"] -.-> SAMPLE
    classDef warn fill:#FEE2E2,stroke:#B91C1C,color:#611A1A;
    class AMBIG warn;
```

Example design reasoning: want signals below 20 Hz. Sampling at 40 Hz leaves no practical transition band. Choosing 100 Hz places Nyquist at 50 Hz; still define permissible attenuation and interference above that, evaluate filter order and phase response. A one-pole cutoff alone may not suppress a nearby interfering source adequately. Higher sample rate can help but increases data volume, CPU, radio/storage or power costs.

**Timestamp distinction:** Sensor ODR is internal data generation rate; ADC triggering is sampling; software polling reads whatever is available; logging time may be delayed by a queue. Polling a 50 Hz sensor at 100 Hz can duplicate samples. A 100 Hz sensor polled at inconsistent intervals can miss samples or return multiple in FIFO. Use data-ready event, monotonic timestamps, sequence numbers and overflow counters.

If period is intended to be 10 ms but observed intervals are 9,11,10,15,5 ms, average 10 ms is not enough to describe jitter. Record interval distribution, missing counts and timing source. An FFT computed under uniform sampling assumptions may be misleading with highly irregular timestamps; resampling or methods designed for irregular data may be necessary.

#### 8.1 Design the analog filter from requirements, not from cutoff alone

Imagine an offline, synthetic sensor signal where the wanted frequency band is 0–20 Hz and the ADC samples at 100 samples/s. An unwanted 80 Hz tone folds to 20 Hz, inside the wanted band. Suppose the requirement is at most 1 dB of attenuation at 20 Hz and at least 40 dB at 80 Hz. Here attenuation is a positive number: 40 dB means the output tone amplitude is at most 1/100 of its input amplitude, not 1/40.

The **passband edge** is the highest wanted frequency; the **stopband edge** is the lowest frequency at which the required rejection must hold. The cutoff (−3 dB point) is neither edge automatically. For this example, use an ideal analog unity-DC-gain Butterworth low-pass of integer order N, with cutoff f_c. Its magnitude decreases monotonically; from the [Texas Instruments filter introduction, SNOA224A, Butterworth section](https://www.ti.com/lit/an/snoa224a/snoa224a.pdf) and [Analog Devices AN-945](https://www.analog.com/media/en/technical-documentation/application-notes/532705545AN_945.pdf):

$$|H(f)|=\frac{1}{\sqrt{1+(f/f_c)^{2N}}},\quad A(f)=-20\log_{10}|H(f)|=10\log_{10}(1+(f/f_c)^{2N}).$$

For f_p=20 Hz, f_st=80 Hz, maximum passband loss A_p=1 dB and minimum stopband attenuation A_st=40 dB, solve the two inequalities separately:

$$f_c\ge\frac{f_p}{(10^{A_p/10}-1)^{1/(2N)}},\qquad f_c\le\frac{f_{st}}{(10^{A_{st}/10}-1)^{1/(2N)}}.$$

| Butterworth order N | Minimum cutoff to preserve wanted signal (Hz) | Maximum cutoff to reject 80 Hz (Hz) | Feasible? |
| ---: | ---: | ---: | --- |
| 1 | 39.30 | 0.80 | No |
| 2 | 28.04 | 8.00 | No |
| 3 | 25.05 | 17.24 | No |
| 4 | 23.68 | 25.30 | Yes |

With the first-order RC from section 4, raising the cutoff helps the passband but hurts rejection. Lowering it helps rejection but harms the wanted signal. No cutoff can satisfy both specified requirements with one pole. For f_st>f_p>0 and A_st>A_p>0, the minimum order within this filter family is:

$$N_{min}=\left\lceil\frac{\log((10^{A_{st}/10}-1)/(10^{A_p/10}-1))}{2\log(f_{st}/f_p)}\right\rceil.$$

Here the expression before rounding is 3.809, giving N=4. Any consistent logarithm base works.

Choose a nominal f_c=24.5 Hz. The ideal loss at 20 Hz is about 0.782 dB; at 80 Hz it is 41.114 dB. This meets the two illustrative magnitude constraints, not a complete sensor specification.

The first stopband edge relevant to folding into 0–20 Hz is 100−20=80 Hz; components strictly between 50 and 80 Hz can still cause aliases outside that desired band, and the ADC/front end must not overload. Real design needs a full interference/noise budget, headroom, tolerance, amplifier bandwidth, settling and phase/group delay checks. For example, an interferer 100 times larger than the wanted tone can remain comparable after 40 dB rejection. A Butterworth response of order four is not obtained by simply connecting four identical RC stages; section pole locations and loading matter ([Analog Filter Design Demystified](https://www.analog.com/en/resources/technical-articles/analog-filter-design-demystified.html)). See [Analog Devices anti-aliasing filter basics](https://www.analog.com/en/resources/technical-articles/guide-to-antialiasing-filter-basics.html). Digital filtering cannot separate two already-superimposed tones at the same discrete-time frequency.

**Practice:** Use a spreadsheet or a short independent script to sweep cutoff for N=1 through 4, calculate both losses and check the table. Plot 0–150 Hz, label the two constraints and the cutoff, then recompute for a 200 samples/s ADC with the first in-band alias edge now at 180 Hz. Compare filter order, data rate and potential power cost (check: the ideal minimum order becomes 3 if the two magnitude limits stay unchanged). Try an erroneous brick-wall model and show why it falsely reports zero unwanted amplitude. These are steady-state calculations for a fictional input, not measured ADC performance or medical-device accuracy.

### 9. Discrete-time systems, convolution and spectra

Signals can be studied in time domain (sample values and transients) or frequency domain (periodic components and response). For a linear time-invariant (LTI) system, superposition and time-shift invariance hold. The impulse response h defines output for arbitrary input by convolution:

$$y[n]=\sum_k h[k]x[n-k]$$

A causal FIR uses a finite number of past/present samples. Example h=[0.5,0.5], x=[2,4,8], zero padding before start: y0=1,y1=3,y2=6. If the output includes the final zero-padded tail, y3=4. Define boundary and alignment; this is different from computing an average divided by actual sample count during warm-up.

Transfer function in z-domain for y[n]=0.5x[n]+0.5x[n−1] is H(z)=0.5+0.5z^-1. Evaluate z=e^(jΩ) for frequency response. At DC Ω=0, H=1. At Nyquist Ω=π, H=0. This gives intuition for moving-average smoothing.

#### 9.1 Fourier and FFT interpretation

A length-N uniformly spaced record sampled at fs has duration N/fs under the DFT periodic-window convention and bin spacing Δf=fs/N. For real input, positive/negative frequency magnitudes mirror. At N=256, fs=100 Hz, spacing≈0.390625 Hz. A bin's spacing is not a universal guarantee of frequency estimation accuracy or ability to distinguish close tones under noise/windowing.

Discrete Fourier transform:

$$X[k]=\sum_{n=0}^{N-1}x[n]e^{-j2\pi kn/N}$$

An FFT is an efficient way to compute this transform, often O(N log N); it does not change what the DFT means. Rectangular windows have leakage for off-bin tones. A Hann window reduces sidelobes but changes amplitude normalization and widens the main lobe. Zero padding increases plotted frequency-grid density, not actual information or observation length. Distinguish amplitude spectrum, power spectrum and power spectral density (units differ).

| Term | Practical interpretation |
| --- | --- |
| DC bin | Sum/mean-related component |
| Nyquist frequency | fs/2 for real uniform sampling |
| Bin spacing | fs/N grid |
| Leakage | Energy spread due to finite observation and noninteger cycles |
| Window coherent gain | Scale factor relevant to a tone amplitude |
| PSD | Power per frequency bandwidth, with normalization dependent on estimator |

#### 9.2 Lab A — prove alias ambiguity without a board

Save as alias_demo.py. A simple O(N²) DFT at selected bins is adequate for a small educational test. The complex factors and sign are explicit.

```python
import cmath
import math

def tone(f, fs, count):
    return [math.cos(2 * math.pi * f * n / fs) for n in range(count)]

def dft_bin(samples, k):
    n = len(samples)
    return sum(x * cmath.exp(-2j * math.pi * k * i / n)
               for i, x in enumerate(samples))

def peak_positive(samples, fs):
    n = len(samples)
    k = max(range(1, n // 2 + 1),
            key=lambda i: abs(dft_bin(samples, i)))
    return k * fs / n

if __name__ == "__main__":
    fs, n = 100, 100
    high = tone(70, fs, n)
    low = tone(30, fs, n)
    error = max(abs(x-y) for x,y in zip(high, low))
    assert error < 1e-10
    peak = peak_positive(high, fs)
    assert peak == 30
    assert peak_positive(tone(65, fs, n), fs) == 35
    print(f"Maximum sample difference: {error:.3g}")
    print(f"Alias peaks: {peak:g} Hz and 35 Hz")
```

![Two verified synthetic examples: aliasing and filter step response](ESE_Core/assets/sampling_filter_comparison.svg)

*Figure: generated from the model in Lab A and the actual fixed-seed CSV in Lab C. The upper curves match exactly at the marked sample times even though their frequencies differ. The lower chart shows the relative delay of causal filters around the step. Neither panel is measured hardware data.*

This uses cosine with matching phase; sinusoids can differ by a sign/phase. The program confirms equality of sampled arrays within floating-point tolerance for the selected pair. It does not simulate analog circuitry. Extend by trying fs=200, then changing observation length and investigating leakage. Keep original sampling conditions explicit.

## Part III — Digital filtering, numeric implementation and sensors

### 10. Moving averages, FIR and IIR

For complete N-sample windows, moving average:

$$y[k]=\frac{1}{N}\sum_{j=0}^{N-1}x[k-j]$$

**E6.** Samples 8,12,15,9,11, N=3. Complete outputs: (8+12+15)/3=11.67; (12+15+9)/3=12; (15+9+11)/3=11.67. Warm-up alternatives: no result until full, average available samples, or specified padding. Never divide by zero. Label the choice.

| N | Benefit | Cost |
| --- | --- | --- |
| 1 | No smoothing delay | No reduction of noise |
| 3 | Simple averaging | Changing signal lags |
| 10 | Stronger smoothing for some frequencies | Brief events may be attenuated |

For uniform independent white-noise samples with variance σ², average of N has variance σ²/N and std σ/√N. Correlated noise, slow drift, bias, signal changes and overlapping windows complicate this. **M5.** N=5, fs=100 Hz: nominal linear-phase group delay=(5−1)/(2×100)=20 ms, ideal independent noise standard deviation reduces by √5. N=11 at 100 Hz gives 50 ms. N=9 at 200 Hz gives 20 ms. Group delay is meaningful in frequency regions with well-defined phase; it is not end-to-end product delay.

FIR convolution with arbitrary coefficients b0..bM can implement low-pass, high-pass or other response. Linear-phase symmetry (or antisymmetry with applicable constraints) provides predictable group delay, but magnitude varies. A moving average can null selected frequencies yet have poor stopband attenuation elsewhere.

IIR example:

$$y[k]=\alpha x[k]+(1-\alpha)y[k-1],\qquad 0<\alpha\le1$$

Small α makes response slower, larger α follows input more quickly. The discrete pole is 1−α. With fixed sample spacing and continuous first-order RC target τ, an exponential-step matched coefficient is α=1−exp(−Ts/τ). This relation assumes a held-step type input model between updates; alternative discretizations have different response. Example Ts=0.01 s, τ=0.1 s → α≈0.09516.

**Step response:** x changes from 0 to 1, y initial zero, α=0.25. Outputs 0.25,0.4375,0.578125,0.683594. The filter will approach one, not reach it instantly. A median of an odd-width neighborhood can reject isolated spikes, but is nonlinear and has different response. Define causal/trailing median vs offline centered median.

```mermaid
flowchart LR
    X["Incoming sample"] --> B["Ring buffer"]
    B --> SUM["Remove old + add new"]
    SUM --> DIV["Divide by valid count"]
    DIV --> Y["Rolling mean"]
    B --> STAT["Window count and validity"]
    STAT --> DIV
```

#### 10.1 Lab B — fixed-capacity C rolling mean

This is a self-contained host-side educational model with capacity 10, input int16_t, running int64_t sum, partial-window policy and status for empty. It intentionally avoids dynamic memory, unbounded loops per update and division by zero. It is single-threaded; concurrent access needs an appropriate synchronization/ownership design. This is an example of a later learning milestone, not an implementation claim about your personal sensor-processor project.

```c
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <math.h>

enum { CAPACITY = 10 };
typedef struct {
    int16_t data[CAPACITY];
    size_t next;      /* slot to overwrite next */
    size_t count;     /* number of valid slots */
    int64_t sum;
} MovingMean;

static void mean_init(MovingMean *m) {
    *m = (MovingMean){0};
}
static void mean_push(MovingMean *m, int16_t sample) {
    if (m->count == CAPACITY) {
        m->sum -= m->data[m->next];
    } else {
        ++m->count;
    }
    m->data[m->next] = sample;
    m->sum += sample;
    m->next = (m->next + 1U) % CAPACITY;
}
static bool mean_get(const MovingMean *m, double *result) {
    if (m->count == 0) return false;
    *result = (double)m->sum / (double)m->count;
    return true;
}
static void require(bool ok, const char *what) {
    if (!ok) {
        fprintf(stderr, "FAIL: %s\n", what);
        exit(EXIT_FAILURE);
    }
}

int main(void) {
    MovingMean m;
    double y = 123.0;
    mean_init(&m);
    require(!mean_get(&m, &y), "empty rejected");
    require(y == 123.0, "empty preserves output");
    for (int i = 1; i <= 14; ++i) {
        mean_push(&m, (int16_t)i);
        require(mean_get(&m, &y), "nonempty");
        int oldest = i > CAPACITY ? i - CAPACITY + 1 : 1;
        require(fabs(y - (double)(oldest + i) / 2.0) < 1e-12,
                "mean matches independent arithmetic");
    }
    mean_init(&m);
    for (int i = 0; i < 40; ++i) {
        mean_push(&m, i % 2 != 0 ? INT16_MIN : INT16_MAX);
        require(m.count <= CAPACITY && m.next < CAPACITY,
                "bounds preserved");
    }
    require(mean_get(&m, &y) && fabs(y + 0.5) < 1e-12,
            "extrema mean");
    puts("PASS: empty, warm-up, wrap and signed extrema");
    return EXIT_SUCCESS;
}
```

```sh
cc -std=c11 -Wall -Wextra -Werror -O0 moving_mean.c -lm -o moving_mean
./moving_mean
cc -std=c11 -Wall -Wextra -Werror -O2 -DNDEBUG moving_mean.c -lm -o moving_mean
./moving_mean
```

Why it works: count increases until full, then stays at capacity. next always points at the slot reused on push. During fill, never subtract an invalid slot; at full remove exactly the oldest value. Sum is maintained across updates. Maximum 10×32767=327670, minimum 10×(−32768)=−327680, both safely within int64_t. If you change capacity, sample type or update order, redo the bound analysis. Empty returns false without writing output; a caller must check success. A production API should document non-null pointer preconditions or handle invalid pointers explicitly.

Reference test idea: keep a separate slow list or deque of the last ten values, calculate each mean by direct sum, and compare every push. Include capacity boundary, wrap many times, same repeated value, negative values and reset. Extend with serialization and exact timestamp policy before claiming it is a sensor component.

#### 10.2 Lab C — compare filter trade-offs on a synthetic signal

The following reproducible Python program creates a synthetic signal with a change in level and independent Gaussian noise from a fixed seed. Compare raw, trailing moving average, causal median and first-order IIR. It writes CSV for optional plotting, and reports both steady-region RMSE and mean step threshold crossing after the known transition. The threshold is an illustrative metric, not a medical event definition.

```python
import csv
import math
import random
import statistics

def rolling_mean(values, width):
    if width < 1:
        raise ValueError("width")
    return [sum(values[max(0, i-width+1):i+1]) /
            min(i+1, width) for i in range(len(values))]

def rolling_median(values, width):
    if width < 1:
        raise ValueError("width")
    return [statistics.median(values[max(0, i-width+1):i+1])
            for i in range(len(values))]

def one_pole(values, alpha):
    if not 0 < alpha <= 1:
        raise ValueError("alpha")
    if not values:
        return []
    y = values[0]
    result = [y]
    for x in values[1:]:
        y = alpha*x + (1-alpha)*y
        result.append(y)
    return result

def rmse(xs, ys):
    if len(xs) != len(ys) or not xs:
        raise ValueError("paired nonempty data required")
    return math.sqrt(sum((a-b)**2 for a,b in zip(xs,ys))/len(xs))

def first_crossing(values, start, threshold):
    return next((i-start for i in range(start, len(values))
                 if values[i] >= threshold), None)

if __name__ == "__main__":
    assert rolling_mean([8,12,15,9,11], 3)[2:] == [35/3,12,35/3]
    assert one_pole([0,1,1], 0.25) == [0,0.25,0.4375]
    assert rolling_median([1,99,1],3)[-1] == 1
    fs, step, n = 100, 200, 500
    rng = random.Random(2026)
    truth = [0.0 if i < step else 1.0 for i in range(n)]
    noisy = [x+rng.gauss(0,0.12) for x in truth]
    estimates = {
        "raw": noisy,
        "mean_11": rolling_mean(noisy,11),
        "median_11": rolling_median(noisy,11),
        "iir": one_pole(noisy,0.15)
    }
    steady = list(range(50,step-20))+list(range(step+50,n))
    for name, values in estimates.items():
        noise_error = rmse([values[i] for i in steady],
                           [truth[i] for i in steady])
        delay = first_crossing(values,step,0.5)
        delay_ms = None if delay is None else 1000*delay/fs
        print(name, "steady RMSE", round(noise_error,5),
              "first 0.5 crossing (ms)", delay_ms)
    with open("filter_comparison.csv","w",newline="") as f:
        w=csv.writer(f)
        w.writerow(["time_s","truth",*estimates])
        for i in range(n):
            w.writerow([i/fs,truth[i],*(v[i] for v in estimates.values())])
```

**Observed host results for this fixed seed (December 2026):**

| Estimate | Steady-region RMSE (normalized units) | First 0.5 crossing after step |
| --- | ---: | ---: |
| Raw | 0.12305 | 0 ms |
| Mean 11 | 0.03583 | 50 ms |
| Median 11 | 0.04354 | 50 ms |
| IIR alpha 0.15 | 0.03399 | 40 ms |

The fixed seed supports reproduction. Noise varies within this one generated dataset; do not generalize its ranking to all kinds of noise or sensors. A single first crossing may occur from a noise spike; event detection validation needs a more explicit specification. For meaningful research, report number of seeds/trials, input signal assumptions, delay distribution, false events, and uncertainty. Plot CSV on your Mac or use the data to produce your own report. CPU timing is a separate experiment; a Python performance comparison is not MCU execution timing.

### 11. Fixed-point arithmetic for firmware

A fixed-point representation stores integer r then interprets x=r/S using an explicitly defined positive scale S. Example signed 16-bit S=256: r=256→1.0, r=384→1.5; range −128 to +127.99609375; resolution 1/256.

Original fixed-point arithmetic example: 384×128=49152, divided by 256 gives 192 representing 0.75. Intermediate exceeds signed 16-bit even though final result fits. Widen before multiplying, choose rounding and saturation deliberately. C signed overflow is undefined; unsigned wrap is not automatically desired for measurement.

| Operation | Scaling | Risk |
| --- | --- | --- |
| Addition | Same units and scale before sum | Intermediate overflow |
| Multiplication | Product scale S1×S2 | Widen then rescale |
| Division | Need preserve desired output scale | Divide by zero, truncation |
| Saturation | Clamp to representable or defined range | Clipping can hide physical overflow if unmarked |
| Conversion | Quantize to chosen scale | Rounding and unit mismatch |

**New example:** Signed milli-g values at full-scale 16-bit counts, N=128 moving mean. Sum range [−4194304,4194176] fits signed 32-bit; then consider fractional output. For C11, integer division of negative values truncates toward zero. If a result −3/2 is expected to represent nearest integer, define tie rule instead of assuming arithmetic shift equals division.

**New C fixed-point multiply example:** For a signed stored input with eight fractional bits, multiply two int16_t values using int32_t; worst product 32768²=1,073,741,824 < INT32_MAX. Divide by 256 with specified toward-zero rounding; clamp to signed 16-bit. Note INT16_MIN×INT16_MIN produces 16384 in physical units, outside input representation range, so output saturates.

```c
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

static int16_t mul_scaled_256(int16_t a, int16_t b) {
    int32_t product = (int32_t)a * (int32_t)b;
    int32_t scaled = product / 256;
    if (scaled > INT16_MAX) return INT16_MAX;
    if (scaled < INT16_MIN) return INT16_MIN;
    return (int16_t)scaled;
}
int main(void) {
    if (mul_scaled_256(384, 128) != 192 ||
        mul_scaled_256(384, -64) != -96 ||
        mul_scaled_256(-1, 128) != 0 ||
        mul_scaled_256(INT16_MIN, INT16_MIN) != INT16_MAX ||
        mul_scaled_256(INT16_MIN, INT16_MAX) != INT16_MIN) {
        fputs("FAIL\n", stderr);
        return EXIT_FAILURE;
    }
    puts("PASS: signed scale, rounding and saturation");
    return EXIT_SUCCESS;
}
```

For a real system, return a saturation indication when clipping matters. Quantization and arithmetic scaling errors must be included in numeric validation. Compare with a higher-precision reference over valid and boundary inputs, record max absolute/relative errors (relative error is ill-defined near zero), and do not silently compare incompatible units.

<a id="s3"></a>

### 12. Sensor types, signal conditioning and selection

| Type | Measures / illustrates | Important limitations |
| --- | --- | --- |
| Thermistor | Temperature-dependent resistance | Nonlinearity, self-heating |
| RTD | Temperature-dependent resistance, often approx linear in narrow range | Lead resistance, excitation/self-heating |
| Thermocouple | Potential difference related to temperature difference | Reference junction compensation, small voltage, noise |
| Shunt / Hall sensor | Current | Voltage drop or magnetic geometry, offset, bandwidth, isolation |
| Optical / magnetic encoder | Position increments and estimated speed | Edge/count convention, noise, direction, quantization |
| IMU accelerometer | Specific force in sensor axes | Bias, scale, gravity, vibration and alignment |
| IMU gyroscope | Angular velocity in sensor axes | Bias integration drift, saturation, temperature |
| Light/optical sensor | Optical intensity or spectral-band response | Ambient light, geometry, spectral sensitivity |
| Pressure sensor | Pressure relative to specified reference | Range, units, temperature drift, response time |

The historical [ECEN 5853 public page](https://sites.google.com/colorado.edu/ecen5853/home) discusses energy-system sensing/motors including EV, wind and solar contexts. This workbook focuses on transferable measurement and control foundations; actual syllabus and lab hardware may differ.

#### 12.1 Read datasheets as engineering contracts

Before choosing a sensor, compare range (including expected extremes), bandwidth, noise density/units, errors, sampling and output-data-rate settings, power modes, digital interface voltage, availability, package, calibration support, timestamp/FIFO capacity, and environmental parameters. Typical spec values are not guaranteed maxima. Look for test conditions and min/typ/max columns.

Example hypothetical IMU at ±4g with signed 16-bit scale mapped to ±32768 codes: nominal 8192 counts/g. Raw +4096 counts→+0.5g. Use the actual device's sensitivity and output alignment; some sensors output fewer effective bits left aligned, and signed raw decoding mistakes are common. Calibrate offsets and axis directions. For acceleration vector (0.3,0.4,0.0) in g, magnitude sqrt(0.09+0.16)=0.5g, not arithmetic average.

If a gyroscope has constant measured bias 0.5 deg/s at true zero, integrating for 60 s yields 30 degrees of false rotation before correction under this model. Averaging doesn't remove the bias; calibration, periodic correction, reference fusion and error characterization matter. See [Wearable Systems](ESE_Core/10_Wearable_Systems_and_Embedded_AI.md) for sensor fusion and motion applications.

#### 12.1.1 Decode signed accelerometer bytes before converting units

A digital sensor can send two bytes per axis even when only part of that word contains measurement bits. **Byte order** tells you which byte has the higher significance; **alignment** tells you where the valid bits are inside the word; **signed encoding** tells you how to interpret the negative values. These are three separate questions. Do not assume that two bytes always mean 16-bit measurement resolution.

A concrete datasheet-reading exercise uses the ST LIS3DH in high-resolution mode, ±2 g full-scale setting and default little-endian register order. [ST AN3308 Rev 3, §§3–4](https://www.st.com/resource/en/application_note/cd00290365-lis3dh-mems-digital-output-motion-sensor-ultra-low-power-high-performance-3-axis-nano-accelerometer-stmicroelectronics.pdf) describes a 12-bit signed value left-aligned inside a 16-bit output word. The [LIS3DH datasheet, Table 4](https://www.st.com/resource/en/datasheet/lis3dh.pdf) lists typical sensitivity 1 mg/digit in this configuration. Here mg means milli-g (acceleration), not milligram (mass). The following bytes are synthetic test vectors, not samples collected from hardware.

1. Assemble the unsigned word from the byte at the low-address register (lo) and byte at the high-address register (hi) under this configured byte order: word = 256 × hi + lo.
2. Extract the upper 12 bits: u = floor(word / 16), equivalent to shifting the unsigned word right by four. The lower four bits do not belong to the 12-bit measurement.
3. Decode the 12-bit **two's complement** sign explicitly: if u is below 2048, count = u; otherwise count = u − 4096. The result lies in [−2048, 2047].
4. Apply the configured sensitivity in the correct units. With the stated typical 1 mg/digit setting, acceleration in g = count / 1000. The digital endpoint codes do not establish the usable physical measurement range or accuracy.

| Low byte | High byte | Assembled word | Extracted 12 bits | Signed count | Nominal g |
| --- | --- | --- | --- | ---: | ---: |
| 0x00 | 0x00 | 0x0000 | 0x000 | 0 | 0 |
| 0x40 | 0x1F | 0x1F40 | 0x1F4 | 500 | +0.500 |
| 0xC0 | 0xE0 | 0xE0C0 | 0xE0C | −500 | −0.500 |
| 0xF0 | 0xFF | 0xFFF0 | 0xFFF | −1 | −0.001 |
| 0xF0 | 0x7F | 0x7FF0 | 0x7FF | 2047 | +2.047 |
| 0x00 | 0x80 | 0x8000 | 0x800 | −2048 | −2.048 |

**Why this matters in C:** keep the bytes and assembled word unsigned; promote to a sufficiently wide unsigned type (e.g. uint32_t) before shifting the high byte by eight, and explicitly convert the extracted u to a signed type (e.g. int32_t) before subtracting 4096. Avoid interpreting the two bytes by casting a byte-array pointer to a signed integer pointer: this can introduce alignment, aliasing and host-endianness issues. Also avoid depending on conversion of an out-of-range unsigned word to a signed 16-bit integer or a negative signed right shift. These are implementation-defined in the C11/C17 language model; see [WG14 N1570 §§6.3.1.3, 6.5.7](https://www.open-std.org/jtc1/sc22/wg14/www/docs/n1570.pdf). Explicit arithmetic on representable values makes the intended result portable on a target that provides these fixed-width types.

**Independent practice:** low byte 0xA0 and high byte 0xF9. Find the count and nominal acceleration; then calculate the nominal acceleration at ±4 g high-resolution using the datasheet's 2 mg/digit sensitivity. Explain why reading unsigned or swapping the bytes produces a different result. Write your own decoder and test all 4096 possible signed codes by encoding each into a 12-bit field, left-aligning, splitting into bytes and checking exact recovery. Include zero, −1, the sign boundary and positive/negative endpoints. If examining arbitrary words, verify that the four discarded bits do not affect the decoded count. This exercise needs no purchase or sensor connection.

<details>
<summary>Check the trace</summary>

Word 0xF9A0 → u = 0xF9A = 3994 → count = −102. Nominally −0.102 g at ±2 g; at ±4 g with 2 mg/digit the same code represents −0.204 g. Forgetting sign decoding yields +3994 counts; treating the bytes in the opposite order yields 0xA0F9 → 0xA0F → −1521 counts. Each error can look like a plausible numeric reading rather than a program crash.

</details>

The actual device changes resolution and sensitivity with operating mode; do not apply this particular 12-bit rule to the normal or low-power mode. Use the device's supported coherent output-read mechanism (e.g. LIS3DH block data update and appropriate multibyte read sequence) so the two bytes are not unintentionally taken from different samples; verify the register configuration, data availability, overrun handling, calibration and axis orientation before interpreting a physical measurement. A decoder test demonstrates byte and arithmetic correctness, not the timing, bus integrity, health inference or measurement accuracy of an actual wearable.

#### 12.2 Encoders and speed estimation

**M6.** Suppose decoder reports 1024 counts per revolution, already including chosen x4 quadrature decoding. In 50 ms count change=256. Revolutions/sec=(256/1024)/0.05=5; rpm=300. Never multiply by four again unless the count convention requires it. PPR (pulses/revolution), CPR (counts/revolution), and manufacturer terminology may differ.

A quadrature encoder provides two phase-offset channels. Direction is inferred from valid transition order. A four-state cycle in one direction might be 00→01→11→10→00, reverse direction opposite. Simultaneous two-bit change may be invalid under the assumed model; missed transitions, noise and sampling/edge processing affect counts. Determine actual sensor phase convention and direction. Use timestamp and count rollover semantics.

Low speed: fixed window may yield zero counts much of the time; period measurement between successive valid edges may improve resolution but can update slowly and must handle timeout at zero motion. High speed: count over a window or hardware capture often useful. If combining methods, specify switch threshold, wrap behavior, stale result and zero-division guard.

**New exercise:** 2048 counts/rev, 0.1 s interval, 1024 net counts: 300 rpm. If count estimate quantizes by one count, that window's speed increment is 60/(2048×0.1)≈0.293 rpm. Shortening window to 0.01 s increases quantized step to 2.93 rpm. This simple calculation illustrates a responsiveness versus resolution trade-off, ignoring edge timing uncertainty.

## Part IV — Feedback and motor concepts (simulation-first)

<a id="s4"></a>

### 13. General DC motor theory

An actuator changes a physical process. Sensing done well does not guarantee control done well. This section uses generic educational DC motor, fan or thermal process models to explain units and feedback. It contains no commissioning procedure or device-specific drive tuning.

For a simplified brushed DC motor with linear torque/back-EMF and viscous loss:

$$V=L\frac{di}{dt}+Ri+K_e\omega$$
$$J\frac{d\omega}{dt}=K_t i-b\omega-\tau_L$$

| Symbol | Meaning | Unit |
| --- | --- | --- |
| V | Applied voltage | V |
| i | Winding current | A |
| L | Inductance | H |
| R | Resistance | Ω |
| ω | Angular speed | rad/s |
| Ke | Back-EMF constant | V/(rad/s) |
| Kt | Torque constant | N·m/A |
| J | Moment of inertia | kg·m² |
| b | Viscous friction coefficient | N·m/(rad/s) |
| τL | Load torque | N·m |

With consistent SI conventions Ke and Kt can be numerically equal but not interchangeable units. The model omits magnetic saturation, nonlinear friction, heating, gearing/backlash, switching effects, driver and mechanical constraints.

**M7.** 6 V source, R=2 Ω, stalled speed zero, simplified steady winding-current model ignoring driver: I=V/R=3 A. This does not mean current instantly becomes 3 A; winding inductance limits its rate of change. Real actuator startup and stall conditions are safety/thermal/power concerns, not derived from the normal no-load current alone.

PWM specifies switching duty. Average-voltage approximation depends on topology and sufficiently suitable switching/plant assumptions. Duty is not equal to speed percentage due to torque, load, back EMF and losses. A bidirectional bridge provides alternate current paths; hardware requires qualified design, appropriate protection, dead-time/recirculation considerations and safe constraints. A microcontroller GPIO is a logic signal, not a motor power supply. Do not infer a physical driver or supply from these teaching numbers.

#### 13.1 Public textbook model and steady-state calculation

University of Michigan [Control Tutorials for MATLAB and Simulink: DC Motor Speed, System Modeling](https://ctms.engin.umich.edu/CTMS/?example=MotorSpeed&section=SystemModeling) provides an open educational model using J=0.01, b=0.1, K=0.01, R=1, L=0.5 in consistent SI units and a linear no-load assumption. This workbook paraphrases the concept and separately derives the steady-state value, not a reproduction of their entire lesson.

**M8.** At steady no-load (derivatives zero, τL=0), i=bω/Kt. Substitute into V=Ri+Keω:

$$\omega=\frac{VK_t}{Rb+K_eK_t}$$

At V=1, numbers above give ω≈0.0999001 rad/s, consistent with the public teaching model's ~0.1 rad/s. This is a modeled value, not a measurement of a real motor or a recommended controller setting. With a load term, the expression changes; real systems are constrained by current, heating and mechanical response.

For an introductory controls course, differentiating both state equations or applying the Laplace transform to zero-initial linear systems yields a transfer function from voltage to speed with denominator (Js+b)(Ls+R)+KtKe. Transfer function is a model of input/output dynamics under assumptions, not of every physical effect.

<a id="s5"></a>

### 14. Feedback, error, PI and saturation

```mermaid
flowchart LR
    R["Reference r"] --> ERR["Error e = r - y"]
    ERR --> C["Controller"]
    C --> SAT["Bounded control output u"]
    SAT --> P["Process / plant"]
    P --> Y["Measured result y"]
    Y --> ERR
    DIST["Disturbance"] --> P
```

| Term | Definition |
| --- | --- |
| Setpoint/reference r | Desired measured variable value |
| Measurement y | Observed/estimated variable |
| Error e | Often r−y |
| Control output u | Command to plant interface, in specified units/range |
| Plant | Physical process or mathematical model |
| Disturbance | External influence |
| Saturation | Limit on output or process range |

P response is proportional to current error. I accumulates error×time, reducing some persistent deviations. D responds to change rate and can amplify measurement noise. A feedback loop includes sensor and filter delay, computation and actuator response; increasing gains is not universally beneficial.

**P example:** desired speed 100 rpm, measured 90 rpm, e=10 rpm. With arbitrary educational Kp=0.02 per rpm and output normalized 0..1, P term=0.2. That number is a control command, not instant physical speed.

Discrete PI may be formed as I[k]=I[k−1]+Ki Ts e[k], u[k]=Kp e[k]+I[k] before saturation. Ki units must be consistent with output/error·time. Alternatively integrate eTs in an accumulator and multiply by Ki. Keep the convention consistent; do not apply Ki twice.

**E7 — PI update:** Kp=0.5, Ki=2/s, Ts=0.1 s, initial I=0, error sequence 1,1,0.5. I=[0.2,0.4,0.5], u=[0.7,0.9,0.75] under normalized units without output clipping.

**M9 — Saturation and windup.** Desired=10, measurement=0, Kp=0.2, Ki=0.5, dt=0.1, integrated error initially zero. Integrated error updates to 1; u_raw=0.2×10+0.5×1=2.5. Output clamp [0,1] gives 1. Integral state still increased. Repeated clamping alone does not prevent accumulation, which may delay recovery after setpoint changes. Anti-windup strategies include conditional integration (avoid accumulating further into saturation) or a back-calculation approach tied to the actual bounded command. Each is part of a specified numerical model, not a universal tuning recipe.

#### 14.1 Conceptual performance metrics

| Metric | Meaning | Caution |
| --- | --- | --- |
| Rise time | Time to move through defined fraction range | Specify bounds (such as 10–90%) |
| Overshoot | Amount above target relative to stated baseline | Need target/sign and definition |
| Settling time | Enter and stay within chosen tolerance band | Finite test does not prove future behavior |
| Steady-state error | Residual difference after transient | Integral may reduce some biases; saturation can prevent it |
| Stability | Bounded response under model conditions or other formal criterion | One good step plot is insufficient |
| Control effort | Command magnitude / duration / energy proxy | Not automatically physical actuator energy |

First-order response y(t)=1−e^(−t/τ) has roughly 63.2% rise by τ and 95% by 3τ. The analogy with RC circuit is useful: finite-rate processes cannot change instantly. Real feedback can oscillate, saturate, encounter delay and have nonlinearities. Model stability and physical safety require different evidence. Do not connect this workbook's numerical gains to real equipment.

#### 14.1.1 Why sample interval and numerical integration are different decisions

Consider a **software-only** linearized thermal-like process near a feasible equilibrium. Let x be a normalized deviation from that equilibrium, v the normalized input deviation, and τ > 0 the time constant in seconds. Its teaching model is dx/dt = (v − x)/τ. For this exercise only, ignore input/output limits, disturbances, delays, sensor noise and nonlinear behavior. The model is not a physical-device controller or a recommended gain for equipment.

Suppose the simulated controller measures x at t = kTs, sets v[k] = −K x[k], and holds that input unchanged until the next sample. Here Ts is the controller sample interval, and K ≥ 0 is dimensionless negative-feedback gain in this normalized model. This is called a **zero-order hold**. Solving the first-order differential equation on that interval gives:

- a = exp(−Ts/τ)
- x[k+1] = a x[k] + (1−a) v[k]
- With the specified feedback, x[k+1] = p x[k], where p = a − (1−a)K.

The discrete-time **pole** p is a multiplier from one sample to the next. Repeated substitution gives x[k] = p^k x[0]. For this scalar model, asymptotic stability (every initial deviation converges to zero) requires |p| < 1. A negative stable pole alternates the sign of the deviation while decreasing its magnitude, while p = −1 alternates indefinitely. A bounded trace in a limited-duration test does not establish asymptotic stability. See [MIT 6.011, lecture 7](https://ocw.mit.edu/courses/6-011-signals-systems-and-inference-spring-2018/resources/mit6_011s18lec7/) for discrete-time stability, and [MathWorks' zero-order-hold description](https://www.mathworks.com/help/control/ug/continuous-discrete-conversion-methods.html) for exact sampled values with staircase inputs.

**Worked trace:** choose Ts = τ ln 2 so a = 0.5, and x[0] = 0.1. The following values are dimensionless and refer only to this abstract mathematical model.

| K | Exact sampled pole p | x[1] | x[2] | x[3] | Model behavior |
| ---: | ---: | ---: | ---: | ---: | --- |
| 0.5 | 0.25 | 0.025 | 0.00625 | 0.0015625 | decays without alternating |
| 2 | −0.5 | −0.05 | 0.025 | −0.0125 | decays with alternating sign |
| 3 | −1 | −0.1 | 0.1 | −0.1 | no decay |
| 4 | −1.5 | −0.15 | 0.225 | −0.3375 | magnitude grows |

Now compare this exact held-input model with a single forward Euler approximation over the whole sample interval. Euler approximates x[k+1] = x[k] + Ts(v[k] − x[k])/τ. Its pole becomes p_E = 1 − (Ts/τ)(1+K). At K = 2 in the table, p_E = 1 − 3 ln 2 ≈ −1.07944, which predicts increasing oscillations even though the exact sampled model has p = −0.5. The disagreement comes from integration error, not an experimentally measured instability.

Keep Ts and the command v[k] fixed when refining the plant integration. If you subdivide each held-input interval into m Euler steps of length h = Ts/m without recalculating the controller inside it, the approximation for a becomes (1−h/τ)^m, which tends to exp(−Ts/τ) as m increases. Recomputing v at every smaller step instead changes the controller itself and answers a different question. With K = 2 here, m = 2 gives p approximately −0.7191; increasing m further approaches −0.5.

**Independent check:** Let Ts = τ ln 4, so a = 0.25. Compute the exact poles and classify convergence for K = 1 and K = 2. Then compare the closed-form expression with a numerical plant simulation which holds the controller period constant while separately refining its integration step. Check signs and errors at the sample instants. A simulated saturation can keep a variable within limits even when the unsaturated linear model would diverge; that is a different nonlinear system, not confirmation of the linear pole analysis.

<details>
<summary>Check the result</summary>

K = 1 gives p = −0.5 (alternating decay); K = 2 gives p = −1.25 (growing magnitude). The exact first-order model and the numerical approximation should approach agreement when the held input is the same and h decreases. A physical thermal or other feedback system needs its own validated dynamics, limits, uncertainty and independent safety analysis; do not apply these illustrative gains to real hardware.

</details>

#### 14.2 Lab D — software-only generic thermal-like process

A normalized first-order plant is modeled by dy/dt=(u−y)/τ with bounded u in [0,1]. The setpoint is temporarily above plant capability, then falls to a reachable value; the observation lasts 20 s. Compare unrestricted integral accumulation and a conditional-integration PI. No actual hardware interaction occurs. Constants are arbitrary for illustration. This lab does not control a motor or other physical device.

```python
import math

def clip(x, lo=0.0, hi=1.0):
    return max(lo, min(hi,x))

def simulate(dt, antiwindup):
    if not 0 < dt <= 0.1:
        raise ValueError("simulation step out of teaching range")
    tau, kp, ki = 0.8, 0.7, 0.9
    y = integral = 0.0
    rows = []
    for k in range(round(20/dt)):
        t = k*dt
        reference = 1.5 if t < 5.0 else 0.3
        error = reference-y
        candidate = integral + ki*dt*error
        raw = kp*error+candidate
        pushing_high = raw > 1 and error > 0
        pushing_low = raw < 0 and error < 0
        if not antiwindup or not (pushing_high or pushing_low):
            integral=candidate
        command=clip(kp*error+integral)
        rows.append((t,reference,y,command,integral))
        # Forward Euler for a software-only strictly first-order process.
        y += dt*(command-y)/tau
        if not (math.isfinite(y) and 0 <= y <= 1+1e-12):
            raise RuntimeError("plant state outside modeled bounds")
    return rows

def recovery_time(rows, tolerance=0.03):
    # First sampled time after the change when the rest of this finite
    # observed run remains within tolerance. Not an infinite-time proof.
    suffix_ok=True
    first=None
    for t,r,y,u,i in reversed(rows):
        if t < 5:
            break
        suffix_ok = suffix_ok and abs(y-r) <= tolerance
        if suffix_ok:
            first=t-5
    return first

if __name__ == "__main__":
    for dt in (0.02,0.01):
        base=simulate(dt,False)
        guarded=simulate(dt,True)
        print("dt",dt,
              "recovery without guard",recovery_time(base),
              "with guard",recovery_time(guarded))
        assert all(0 <= row[3] <= 1 for row in base+guarded)
        assert max(row[4] for row in guarded) < max(row[4] for row in base)
        a,b=recovery_time(base),recovery_time(guarded)
        assert a is not None and b is not None and b < a
```

**Observed software-only results:** dt=0.02 s: recovery 7.04 s without conditional integration, 1.64 s with it. dt=0.01 s: 7.03 s versus 1.67 s. These are finite simulated settling measurements under the stated metric and arbitrary normalized plant, not physical response times.

Simulation uses separate plant and controller calculations. It does not set the measurement equal to desired value. Euler integration has step-size error; repeat with half step and compare trajectories and metrics. Changing dt in this simple model changes both controller sample interval and numerical integration; a more rigorous simulation holds controller period fixed and separately refines plant integration. Distinguish an observed recovery over the finite run from stability guarantees. Do not export arbitrary gains or loop timing to a physical system.

## Part V — Evidence, measurement and study

### 15. Measurement and statistics

| Quantity | Definition / use | Common mistake |
| --- | --- | --- |
| Mean | Sum/count, center | Outlier sensitivity |
| Median | Middle sorted sample or middle-pair average | Computing it on unsorted values |
| Standard deviation | Spread using declared estimator (population n or sample n−1) | Treating it as bias |
| Bias | Mean paired error relative to reference | Assuming reference exact |
| MAE | Mean absolute error | Mixing units or removing hard cases |
| RMSE | sqrt(mean squared paired error) | Combining unmatched timestamps |
| Latency | Event to output time across defined boundaries | Reporting only average |
| Precision | Repeatability under stated conditions | Equating with ADC bits |

Example errors −2,0,1 (units): bias=−1/3, MAE=1, RMSE=sqrt(5/3)=1.291. A reference may itself be uncertain; state it. Sample rate and timestamp integrity affect how comparisons align. For tasks like detecting a motion event, define expected event, true/false positives, false negatives, operating conditions and delay; use held-out data, not only convenient synthetic stimuli.

#### 15.1 Build a practical reproducible report

1. State question and hypothesized effect, e.g. whether a longer averaging window decreases steady noise while increasing step delay.
2. Fix input, sample rate, units, reference, seeds, test duration and output alignment.
3. Keep raw CSV and transformed output with parameter/version record.
4. Report both noise metric and transient metric. Add startup/warm-up, invalid data and saturation cases.
5. Plot labeled axes and units, avoid visual cherry-picking; include repeated trials or group variation.
6. Separate measured on-host time from modeled embedded time and future physical measurements.
7. Reflect on assumptions, variance, systematic error and limits of generalization.
8. For real hardware later, record exact board/sensor part and firmware commit, conditions, calibration, clock basis, measured transaction timing and data-loss evidence.

No synthetic physiological signal proves diagnostic accuracy. No simulated electronics proves a PCB works. See [Verification](ESE_Core/09_Verification_and_Reliability.md) for evidence levels and project criteria.

<a id="s6"></a>

## Exercises and worked answers

Attempt before expanding. State assumptions, show units, and check that input and output quantities are not confused.

### A. Electrical and analog foundations

1. 200 Hz sample rate: sample interval in ms?
2. 3.3 V divider R1=R2=10 kΩ unloaded: output?
3. RC with 100 kΩ and 100 nF: time constant?
4. 10-bit ADC, 3.3 V span: ideal bin width?
5. 100 Hz sampling, 65 Hz tone: alias?
6. Moving average N=5→11: what changes in delay and smoothing?
7. Why reading a sensor at 100 Hz doesn't prove new samples generated at 100 Hz?
8. Gain three, input 0.8 V: modeled output? Can a 2.0 V input range accept it?
9. A first-order low-pass at f=fc: magnitude ratio and phase?
10. A 3.3 V unloaded 10 kΩ/10 kΩ divider is loaded by another 10 kΩ to ground. New Vout?

<details>
<summary>Answers</summary>

1. 5 ms.
2. 1.65 V.
3. 0.01 s=10 ms.
4. 3.3/1024≈3.223 mV.
5. 35 Hz.
6. More smoothing in relevant regions, nominal group delay increases from 2 to 5 samples for full linear-phase windows with uniform spacing. Brief events may be reduced.
7. Internal ODR, duplicates, lost records, interrupts and queue delays differ; use acquisition timestamps/status.
8. Ideal output 2.4 V exceeds 2.0 V conversion range, so must consider clipping and valid electrical input conditions.
9. 1/√2 about −3.01 dB, phase −45°.
10. Lower branch 5 kΩ effective; Vout=3.3×5/(10+5)=1.1 V.

</details>

### B. Sensor acquisition and filtering

11. Ten-bit ADC, 2.5 V span: ideal LSB?
12. 2048 counts/rev, 0.1 s window, 1024 counts: speed?
13. Moving average N=9, fs=200 Hz: group delay?
14. Why might increasing Ki worsen feedback?
15. For q=3.3/4096, quantify ±half-LSB in mV under ideal midpoint reconstruction.
16. A digital signal is sampled at 80 Hz, with unwanted 68 Hz tone. Alias frequency and earliest place to attenuate it?
17. Raw codes 500 and 2500 map to references 2 and 12 units, respectively. Slope, intercept, and predicted 1500 code?
18. Independent zero-mean σ=0.4,0.3 units: combined std? If worst-case aligned bounds?
19. fs=256 Hz, N=512: DFT bin spacing and duration?
20. For α=0.25, previous filtered 0.4, new input 1.2: update?
21. Why should startup partial windows be excluded or labeled when comparing steady noise?

<details>
<summary>Answers</summary>

11. 2.5/1024=2.4414 mV.
12. 1024/2048/0.1=5 rev/s=300 rpm.
13. (9−1)/(2×200)=0.02 s.
14. Can increase overshoot, oscillation and windup due to dynamics/limits/delay.
15. ±0.402832 mV.
16. 12 Hz; use appropriate analog filtering before sampling.
17. a=10/2000=0.005 units/count, b=2−2.5=−0.5, code 1500→7.
18. RSS=sqrt(.16+.09)=0.5; aligned worst bounds=0.7.
19. 0.5 Hz; N/fs=2 s.
20. 0.25×1.2+0.75×0.4=0.6.
21. Partial averaging has different variance and transient behavior, and IIR initialization can dominate early samples.

</details>

### C. Engineering application

22. N=10 signed 16-bit sensor samples: compute sum's extrema and minimum signed bit count.
23. ADC output code near full scale most of the time. What checks distinguish physical high signal from AFE clipping, poor reference and decode error?
24. A 100 Hz stream has 17 missed samples out of 1000 expected. What fraction lost? Why are evenly spaced synthetic replacement samples not equivalent to measured samples?
25. A 0.1 s encoder window has zero pulses. Can you report instantaneous physical speed exactly zero?
26. Compare latency of an algorithm (2 ms), sample interval (10 ms), linear-phase filter delay (50 ms), queued output (15 ms modeled). What is the modeled total waiting bound using nearly a full period sampling wait if all terms apply sequentially? Is group delay a hard event bound?
27. Plan a calibration experiment without a board: which evidence can you simulate and which requires a reference sensor?
28. Why compare PI controller with/without anti-windup using unreachable setpoint and subsequent reachable setpoint in a software-only process?

<details>
<summary>Answers</summary>

22. Min=−327680, max=327670. Signed 20 bits covers −524288 to +524287; 19 bits would be insufficient. Use an appropriate supported integer width and check arithmetic promotions.
23. Inspect raw status and validity, actual configured full scale/reference, known test inputs, conversion interpretation and AFE/documented operating limits. A calibrated value alone cannot distinguish them.
24. 17/1000=1.7%. Interpolated or filled samples introduce assumptions, not new physical observation; label missing data.
25. No. Motion slower than the quantization step, transition outside window, missing edge or invalid sensor may yield zero counts. Define resolution and timeout.
26. Rough modeled total nearly 10+2+50+15=77 ms under sequential assumptions, ignoring other costs. Group delay refers to frequency-domain phase, not a universal worst-case threshold response bound; measure end-to-end under realistic events.
27. Synthetic truth, perturbations, fitting and residual calculations can be tested; reference uncertainty, actual nonlinearity/drift, device behavior and environmental dependence require appropriate physical measurement.
28. Sustained saturation exposes integral accumulation; later recovery differentiates strategies. Results are model-specific, not real-hardware gains or safety proof.

</details>

## Portfolio progression

- [ ] Explain every block of the signal chain from a raw code to named units.
- [ ] Calculate RC settling, ideal ADC quantization and a divider under load.
- [ ] Run alias demonstration and analyze what information is lost.
- [ ] Implement a rolling window in C with independent reference tests and demonstrated safe arithmetic.
- [ ] Compare three filters on repeatable synthetic data; plot CSV and report noise/transient trade-offs.
- [ ] Compare fixed-point arithmetic with an appropriate reference and log saturation.
- [ ] Complete a software-only process/feedback simulation with explicit assumptions and recovery metric.
- [ ] Later choose a sensor supported by actual target board; read datasheet, establish timestamps and verify calibrated measurements.
- [ ] Write a README naming observed results, tested cases, original contribution and limitations instead of implying hardware work not done.

## Primary sources and learning materials

| Source | Recommended focus |
| --- | --- |
| [MIT 6.002 Circuits and Electronics](https://ocw.mit.edu/courses/6-002-circuits-and-electronics-spring-2007/) | Resistive networks, analog/digital abstraction, energy storage, first/second-order dynamics, amplifiers |
| [MIT 6.003 Signals and Systems](https://ocw.mit.edu/courses/6-003-signals-and-systems-fall-2011/) | Continuous/discrete signals, LTI, Fourier, Laplace/Z transforms, sampling and feedback |
| [MIT lecture: Convolution](https://ocw.mit.edu/courses/6-003-signals-and-systems-fall-2011/resources/lecture-8-convolution/) and [Sampling](https://ocw.mit.edu/courses/6-003-signals-and-systems-fall-2011/resources/lecture-21-sampling/) | Direct derivation and illustrations from the public course |
| [UT Austin embedded systems](https://users.ece.utexas.edu/~valvano/Volume1/IntroToEmbSys/) | Sensor data acquisition, GPIO, ADC, timers and embedded control |
| [UT Austin ADC chapter](https://users.ece.utexas.edu/~valvano/mspm0/ebook/Ch7_ADC.htm) / [Data Acquisition](https://users.ece.utexas.edu/~valvano/Volume1/E-Book/C14_ADCdataAcquisition.htm) | Acquisition models and platform-specific examples |
| [NXP UM10204 rev. 7.0](https://www.nxp.com/docs/en/user-guide/UM10204.pdf) ([identical revision hosted on NXP Community](https://community.nxp.com/pwmxy87654/attachments/pwmxy87654/other/18306/1/UM10204_I2CSpec.pdf?inline=true)) | I²C electrical levels, timing and transfer conditions |
| [TI low-power MCU article](https://www.ti.com/document-viewer/lit/html/sszta01) | Clock and duty-cycle energy considerations |
| [Analog Devices MT-001](https://www.analog.com/media/en/training-seminars/tutorials/MT-001.pdf) | Derivation of ideal ADC quantization SNR under stated assumptions |
| [Analog Devices Types of ADCs and DACs](https://www.analog.com/en/resources/technical-articles/types-of-adcs-and-dacs.html) | Acquisition/settling and converter categories |
| [Analog Devices Data Acquisition Signal Chains](https://www.analog.com/en/resources/analog-dialogue/articles/ac-and-dc-data-acquisition-signal-chains-made-easy.html) | Sampling, reference, analog front end and noise |
| [ECEN 5853 historical course page](https://sites.google.com/colorado.edu/ecen5853/home) | Subject context; check current course details separately |
| [Michigan CTMS Motor Speed: Modeling](https://ctms.engin.umich.edu/CTMS/?example=MotorSpeed&section=SystemModeling) and [System Analysis](https://ctms.engin.umich.edu/CTMS/?example=MotorSpeed&section=SystemAnalysis) | Generic educational plant equations and modeled steady-state response; official indexed content supports the comparison when direct page access fails |

The original E/M examples are retained as distinct worked models plus new questions and code. The numerical examples are not paid textbook solutions, physical measurements or course-specific guaranteed exams. Source links are for study; follow the particular model assumptions and vendor documentation when applying a result. [check_practical_models.py](ESE_Core/examples/check_practical_models.py) contains additional host-only numerical checks.


**Verification record, December 2026:** both C examples compiled and passed with C11, strict warnings, debug and optimized NDEBUG flags. All three standalone Python labs ran successfully, including CSV generation and two simulation time steps. Nine Mermaid diagrams parsed successfully, and the synthetic signal chart was visually inspected. No board, circuitry, analog capture or physical actuator validation was performed.
