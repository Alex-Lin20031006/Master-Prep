# Wearable Systems, Embedded AI and Computer Vision

**Build a complete low-power sensing pipeline, from real-world signals to local decisions and trustworthy validation.**

[Computing and C foundations](../C_Programming_and_Debugging.md) · [Electronics and signals](../Electronics_and_Signals.md) · [Drivers](01_Embedded_System_Design.md) · [Operating systems and real-time](03_Embedded_Software_and_Linux.md) · [IoT and security](04_IoT_Firmware_and_Industrial_IoT.md) · [Power and PCB](05_Low_Power_Embedded_Design.md) · [Verification](09_Verification_and_Reliability.md)

This independent study notebook uses general activity recognition and synthetic signal analysis as learning contexts, not clinical diagnosis or medical validation. A wearable engineering project should be able to defend its data quality, embedded implementation, power budget, communication, privacy and test methodology. The examples deliberately start with small mathematical models and artificial signals; only make claims supported by appropriate data and target measurements.

## 1. System requirements and data pathway

Wearables face competing constraints: size, battery, temperature, mounting, comfort, wireless behavior, data quality and processing capability. An accurate sensor alone does not ensure reliable inference. Sensor placement, physical coupling, noise, calibration, sampling, model design and evaluation all matter.

```mermaid
flowchart LR
  A["IMU or optical sensor"] --> B["Driver, FIFO and time"]
  B --> C["Calibration and filter"]
  C --> D["Window and features"]
  D --> E["Classifier and quality"]
  E --> F["Local output or BLE"]
  G["Power and memory budget"] -.-> B
  G -.-> D
  H["Privacy and validation"] -.-> F
  classDef sensorStage fill:#DBEAFE,stroke:#2563EB,color:#10223D;
  classDef processingStage fill:#DCFCE7,stroke:#15803D,color:#143B24;
  classDef outputStage fill:#FEF3C7,stroke:#B45309,color:#452B12;
  class A,B sensorStage;
  class C,D processingStage;
  class E,F,G,H outputStage;
```

Define the intended output before choosing a model. For an illustrative motion detector, requirements might specify a sampling configuration, minimum/maximum event duration, allowed response time, acceptable false-event and missed-event rates for an explicit evaluation dataset, maximum RAM and energy per reported decision. These requirements are design variables; they are not clinical or product performance recommendations.

| Trade-off | Questions to answer |
| --- | --- |
| Sampling and resolution | Does the frequency band and sensor range cover the intended events? |
| Mounting/orientation | How do different placement or axes affect the signal? |
| On-device processing | Which computations can be local, and what RAM/energy do they cost? |
| Communication | What requires delivery, and what can be aggregated? |
| Battery/thermal | How do active and sleep intervals, sensor and radio costs combine? |
| Privacy | Which data are necessary, where are they stored, and who may access them? |
| Validation | What independent references/labels establish a claim? |

## 2. Wearable sensing fundamentals

| Sensor | Measures | Constraints and confounders |
| --- | --- | --- |
| Accelerometer | Three-axis specific force | Gravity-related orientation effects, offset, noise, range, bandwidth |
| Gyroscope | Angular rate | Bias, drift when integrating, scale and temperature |
| Magnetometer | Magnetic field along axes | Hard/soft iron distortion, nearby interference |
| PPG (photoplethysmography) | Optical intensity affected by tissue and blood motion/volume | Motion, fit, light, contact, skin and device conditions |
| Temperature | Temperature at sensing element | Contact, thermal lag, ambient effects; not automatically core temperature |
| Barometric pressure | Pressure at sensor | Temperature, calibration, environment and drift |

A sensor's range is not the same as its resolution or accuracy. If an illustrative signed 16-bit accelerometer range is approximately ±2g with a symmetric code scale, a nominal scale is about 2g/32768 per count. Actual calibration, sensitivity, saturating endpoint handling and device filter configuration must come from the datasheet. A high-range setting tolerates larger readings but, for a fixed code count, represents each count with a coarser physical increment.

### Motion and coordinate frames

An accelerometer at rest on Earth reports a specific-force vector with magnitude approximately g in ideal conditions; the sign and component axes depend on convention/orientation. An ideal accelerometer in free fall reports near zero specific force. During active motion a measured vector cannot simply be interpreted as gravity.

A three-axis magnitude is

$$
m=\sqrt{a_x^2+a_y^2+a_z^2}.
$$

For a pure rotation of an ideal vector, magnitude is invariant to axis orientation; individual components change. Calibration mismatches, clipping, noise and dynamic motion complicate this in actual sensors.

**Worked W1:** Compare an ideal vector (0,0,1g) to (0.6g,0.8g,0). Both magnitudes are 1g, but different components. A static-versus-shaking baseline can examine window variance or changes in magnitude rather than one arbitrary axis. Magnitude loses directional information; an algorithm distinguishing movement direction may need aligned axes or estimated orientation instead.

### Calibration and bias

For a simple one-axis calibration model, physical y = gain × raw + offset. Record the units and sign of both terms. Compare known reference positions under controlled conditions and distinguish bias, scale, cross-axis errors and temperature dependence. A more advanced sensor calibration may use a matrix plus offset instead of three independent scalar gains.

**Worked example.** A synthetic axis sensor gives +1010 counts at +1g and -990 counts at -1g. Offset = (1010-990)/2=10 counts; sensitivity = (1010-(-990))/2=1000 counts/g. In this ideal linear model y=(raw-10)/1000 g. A raw count of 510 corresponds to 0.5g. Additional reference positions reveal errors not captured by this two-point model.

**Worked W3:** A constant gyro bias of 0.1°/s integrated over 60 s causes 6° of modeled drift, ignoring other errors. Integrate using measured time increments and consistent angle units rather than treating nominal sample rate as exact. Sensor fusion can reduce particular errors under assumptions; it is not guaranteed to remove all bias, drift or external accelerations.

### Simple complementary filter intuition

A gyro often tracks short-term angular change while an accelerometer-derived tilt can supply a low-frequency reference when its motion assumptions hold. An illustrative scalar blend:

$$
\theta_k=\alpha(\theta_{k-1}+\omega_k\Delta t)+(1-\alpha)\theta_{acc,k}.
$$

If previous estimate=10°, gyro rate=20°/s, dt=0.05 s, accelerometer estimate=8°, alpha=0.98, prediction is 11°; blended estimate is 0.98×11+0.02×8=10.94°. During rapid motion, the accelerometer-derived estimate may be unreliable. A real 3D orientation algorithm needs coordinate conventions, integration, calibration, observability and validation; Euler angle blending is not a general 3D fusion solution.

A Kalman filter combines a modeled prediction with noisy observations and uncertainty. In a scalar teaching case measuring a stationary value, prior variance P=4 and measurement noise variance R=1 give gain K=P/(P+R)=0.8. If prior is 10 and observation is 12, corrected estimate is 11.6; posterior covariance (1-K)P=0.8 under this simple independent-error model. A full dynamic filter requires a state transition model, observation model and suitable covariance propagation.

## 3. Optical sensing: PPG and signal quality

Photoplethysmography is an optical sensing technique involving light emission and photodetection. The optical path and tissue interaction produce a signal with a relatively slow/DC component and potentially useful time-varying components. It may also include ambient light, movement, contact changes and electronic noise. Deriving a physiological measurement from that signal is a separate calibrated and validated application.

```mermaid
flowchart LR
  A["LED emission"] --> B["Optical path and tissue"]
  B --> C["Photodetector"]
  C --> D["Analog front end"]
  D --> E["ADC and timestamps"]
  E --> F["Signal-quality check and processing"]
  G["Ambient light and motion"] -.-> B
  G -.-> C
  classDef opticalStage fill:#DBEAFE,stroke:#2563EB,color:#10223D;
  class E,F opticalStage;
```

A simplified ambient-rejection design may sample with LED off and LED on, then use a difference, provided the timing and front-end behavior are appropriate. Ambient variation between samples and motion can invalidate the simple subtraction. Do not confuse a clean-looking waveform with a clinically accurate vital-sign reading.

**Signal-quality model:** Synthetic raw values LED-on=1200, LED-off=900 yield difference 300 counts under the arithmetic model. If ambient rises by 100 before the LED-on read, the simple subtraction becomes 400, not a reliable estimate of the same physical contribution. Model synchronized sampling and quality flags; use appropriate front-end documentation for actual designs.

A periodic signal with nominal frequency 1.5 Hz has period 0.667 s. In a purely synthetic pulse-like waveform, this corresponds to 90 cycles/minute. A noisy or mixed signal can have dominant components unrelated to the intended physiological process, so frequency conversion alone is not validation. A filter may reduce a defined noise component but cannot guarantee separation of overlapping motion and physiology.

For learning, generate artificial periodic signals rather than using identifiable physiological data or making medical conclusions. A real health-related product has additional validation, ethics, privacy and regulatory requirements; this notebook does not determine clinical thresholds or advise personal medical decisions.

## 4. Sampling, synchronization, and embedded data representation

A good data record has a sample time, sequence, source, units, and quality. Capture sample timing as near as possible to acquisition rather than only after processing. Driver FIFO service time can differ from actual sample time.

**Worked W2:** At 100 Hz, three signed 16-bit acceleration channels occupy 6 bytes. A 4-byte timestamp and 2-byte sequence produce 12 serialized bytes per sample, assuming no padding in the protocol. Payload =1200 B/s; two seconds =2400 B. A native C struct might contain padding; report its actual sizeof and ABI separately. Wire formats require explicit signedness, scales, byte order and timestamp meaning.

```mermaid
flowchart LR
  A["100 Hz samples"] --> B["Sensor FIFO"]
  B --> C["Interrupt or scheduled read"]
  C --> D["Clock-aware timestamps"]
  D --> E["Sequence and validity"]
  E --> F["Window buffer"]
```

### Synchronization exercise

Two data streams have nominal rates 100 Hz and 50 Hz from different clocks. Resample or align using timestamp ranges and a defined tolerance. If two clocks differ by 100 parts per million, relative drift can accumulate 100×10^-6×60 = 0.006 s over a minute under a simple constant error model. At 100 Hz, that's 0.6 sample periods. Actual clocks can vary with temperature and time; track clock offsets, drift and dropped data.

Avoid assuming repeated reads are fresh. Check sample indicators, FIFO count, timestamps and sequence policy. If a sensor saturates, do not report the clipped value as a precise measurement outside its valid range; flag validity according to the contract.

### Worked W2a: batch reads do not acquire all samples at the read-completion time

A FIFO can store previously acquired samples until the host retrieves them. A single host timestamp at the end of the transfer describes the arrival of the batch, not each acquisition. Assigning it to every record loses the spacing needed to align another signal or calculate a frequency.

| Term | Meaning |
| --- | --- |
| Acquisition time | Defined instant represented by a measurement, e.g., a sample-clock edge |
| Arrival time | Time the host receives or publishes the data |
| Anchor | Known association between a sample sequence index and a timestamp in a defined clock domain |
| Timestamp uncertainty | Bound or estimate of the error in the assigned time |
| Sample age | Current time minus acquisition time in the same clock domain |

**Teaching model: one uniformly spaced stream.** During one unbroken configuration epoch, nominal period T=10 ms (100 Hz). A hardware-associated event gives a timestamp estimate for sequence k=104 of 1000 ms in the host monotonic clock. Assume its error is at most 0.2 ms, including any event-to-sample mapping error, and every actual interval differs from T by at most 0.01 ms. Sequence numbers represent acquisition slots, not positions in the received byte array. No sequence or clock wrap occurs.

The estimated acquisition time for sequence i is t_hat(i)=t_anchor+(i−k)T. Its absolute error is bounded by e_anchor+|i−k|e_T, where e_anchor bounds the anchor error and e_T bounds the error of each intervening period. A sample before the anchor subtracts intervals; a sample afterward adds them. The bound allows the worst case of errors accumulating in the same direction.

A host finishes reading at 1025 ms, by which time two more samples have arrived since the anchor. Assume every sample in the table is available and read-completion time is exact for this exercise.

| Sequence i | Offset i−104 | Estimated acquisition (ms) | Uncertainty bound (ms) | Estimated age at 1025 ms |
| ---: | ---: | ---: | ---: | ---: |
| 100 | −4 | 960 | 0.24 | 65 ms |
| 101 | −3 | 970 | 0.23 | 55 ms |
| 102 | −2 | 980 | 0.22 | 45 ms |
| 103 | −1 | 990 | 0.21 | 35 ms |
| 104 | 0 | 1000 | 0.20 | 25 ms |
| 105 | +1 | 1010 | 0.21 | 15 ms |
| 106 | +2 | 1020 | 0.22 | 5 ms |

The first-to-last acquisition span is 60 ms, even though the seven records are delivered together. Treating 1025 ms as every sample's timestamp would indicate zero intersample interval and hide the oldest record's 65 ms estimated age. Treating the anchor at 1000 ms as if it referred to the last sample would shift every estimated time by −20 ms. If sequence 103 is missing, retain 990 ms as an **unobserved** expected slot; the estimated 102→104 interval is 20 ms, not 10 ms. Do not renumber later samples to conceal a gap.

**The contract matters more than the formula.** An ordinary FIFO-watermark interrupt may occur after conversion, may be coalesced, and may be serviced late. The number of records may change while reading. Only use this anchor model if the event is associated with a known acquisition sequence and a justified timing bound. If all you know is the read-end time, you generally cannot uniquely infer absolute acquisition times without additional latency/clock information. Store separate arrival and acquisition fields, the anchor source and error budget; flag unknown or discontinuous time rather than inventing a precise timestamp. If a sensor clock is converted to a host clock, budget offset, clock-rate and timestamp quantization uncertainty too. On overflow, reset, sample-rate change or uncertain FIFO consumption, follow the device-specific sequence/clock recovery contract; do not extend the same linear model blindly across epochs.

The [ST AN6120 Rev. 1, §7.11 Timestamp correlation](https://www.st.com/resource/en/application_note/an6120-st1vafe6ax-biosensor-with-vafe-vertical-analog-frontend-for-biopotential-signals-and-6axis-imu-inertial-measurement-unit-with-ai-and-sensor-fusion--stmicroelectronics.pdf) discusses sensor timestamp entries, interval-based reconstruction and a hybrid approach, including overrun limits. The fictional interrupt anchor used here is not its documented algorithm. The [Linux IIO buffer API](https://docs.kernel.org/driver-api/iio/buffers.html) accepts a timestamp from its caller when publishing a sample. Inspect the particular driver's timestamp source before equating that timestamp with physical acquisition time.

**Independent practice.** Anchor sequence 20 at 2000 ms, nominal T=12.5 ms, anchor uncertainty 0.1 ms, interval bound 0.025 ms. Received sequences 18,20,21 (19 missing) arrive together at 2020 ms. Estimate each acquisition time, bound and age. Answer: 1975,2000,2012.5 ms; bounds 0.15,0.1,0.125 ms; ages 45,20,7.5 ms, respectively. The missing slot remains at estimated 1987.5 ms. Use a synthetic exact-timestamp generator and independently sum actual intervals forward/backward from the true anchor, then compare every reconstructed timestamp against its bound. Include an anchor in the middle, lost records, arrivals later than the event, early/late periods, duplicate or reversed sequence IDs, and a change of epoch; reject invalid inputs and refuse unavailable anchor associations. Check timestamp arithmetic widths, units and wrap assumptions before porting to C. On real hardware compare captured events and data-ready/FIFO behavior against the reference timing method; the examples establish arithmetic only, not actual clock accuracy or physiological validity.

### Worked W2b: joining asynchronous sensor records without looking into the future

A **backward as-of join** attaches the most recent measurement at or before a query timestamp, rather than matching array positions or using the closest timestamp in either direction. A **tolerance** limits how old a measurement may be. This is useful when aligning a synthetic optical stream with a slower motion sensor for Python-based analysis. A **causal** feature must also respect when a sample became available to the algorithm.

Assume one device/session/clock epoch, exact nonnegative integer millisecond timestamps, valid records, no duplicate measurement times and no wraparound. Let t be a motion record's acquisition time, a its arrival time (a ≥ t), q the optical query's acquisition time, and d the time the decision is made (d ≥ q). Given age limit H=12 ms, a live candidate must satisfy t ≤ q, q−t ≤ H, and a ≤ d. Among eligible records choose the largest t. An offline backward join ignores the arrival condition, so its result may differ from the live feature. It is not evidence that the device could have produced that feature at the earlier decision time.

**Original synthetic trace:** Motion records arrive as (acquisition, arrival) pairs (10,12), (20,27), (30,31), all in milliseconds. The live decision is immediate (d=q); dash means unavailable, never zero acceleration.

| Optical query q (ms) | Offline matched t (ms) | Live matched t (ms) | Live age (ms) | Explanation |
| ---: | ---: | ---: | ---: | --- |
| 5 | — | — | — | No past record |
| 10 | 10 | — | — | Exact-time sample has not arrived |
| 17 | 10 | 10 | 7 | Past sample is available |
| 21 | 20 | 10 | 11 | Newer sample still in transit |
| 29 | 20 | 20 | 9 | Sample at 30 is closer but in the future |
| 30 | 30 | 20 | 10 | Exact-time sample still in transit |
| 43 | — | — | — | Latest sample at 30 is older than H |

For an offline Python implementation, validate and sort complete records by acquisition timestamp within each group, find the insertion position after q using [Python 3.12 bisect_right](https://docs.python.org/3.12/library/bisect.html#bisect.bisect_right), and inspect the preceding record only if the position is greater than zero. Check age before returning. Search is O(log n) on the prepared sorted array; sorting and insertion are separate costs. A negative index from subtracting one at position zero would select the last Python list element instead of indicating no match. For a batch analysis, [pandas 2.2.3 merge_asof](https://pandas.pydata.org/pandas-docs/version/2.2/reference/api/pandas.merge_asof.html) offers backward matching on sorted numeric/time keys with a tolerance and optional grouping keys. Its timestamp join alone does **not** enforce arrival by a separate decision deadline; keep both timestamps and check availability or replay arrivals. Neither library call establishes synchronization or causal hardware performance.

For live replay, process arrivals up to d, then choose the latest acquisition at or before q among those now available; an older late arrival must not replace a newer eligible record for that same query (do not infer that it is safe to discard the record for all possible future historical queries). A simple scan is a trustworthy first reference. With ordered queries and acquisition-ordered arrivals, a streaming pointer can avoid repeated scans, but out-of-order arrivals require an explicit buffering/reordering policy and a memory bound. Do not silently cross participant, device, session or reset epochs. Reject malformed time values, duplicate acquisition IDs and ambiguous equal acquisition times unless a documented tie rule identifies the authoritative row. Preserve missing values with reasons; the age bound assumes exact shared-clock timestamps. With uncertain clock alignment, budget the error before certifying age, and do not match across incomparable clock domains.

**Independent practice:** Let the record acquired at 20 arrive at 35 instead. Predict the live matches for (q,d)=(29,29), (30,32), and (21,35) without running your code. Implement the offline lookup and a live replay independently, comparing them against a brute-force filter over each candidate. Answer: missing (10 is too old), 30, and 20 respectively. At q=21 and d=35 the result is historical with a 14 ms decision delay, not an immediate prediction. Verify empty streams, exact matches, age exactly H and H+1, an earlier query than the first record, missing data, delayed or out-of-order arrivals, duplicate time rejection and independent epoch partitions. Report the number of missing matches and decision delays, not just accuracy on retained pairs. Start from synthetic files with no personal information; this exercise establishes software alignment semantics, not sensor accuracy.

### Sampling and aliasing

An ideal band-limited signal with highest frequency B requires sampling above 2B for reconstruction under the sampling-theorem conditions. Practical filters need a guard band before Nyquist. A 60 Hz sinusoid sampled at 100 Hz appears as a 40 Hz alias because f=60 folds around 50 Hz. Digital filtering after sampling cannot recover information already aliased into the band. Check the sensor's actual output data rate, internal filtering and bandwidth rather than assuming a configured sampling rate is the true usable bandwidth.

## 5. Windowing and feature extraction

A window is a finite span of data used to compute a feature or decision. A hop is the shift between successive windows.

| Feature | Definition/intuition | Example use |
| --- | --- | --- |
| Mean | Sum/count | Baseline level |
| Population variance | Average squared deviation from mean | Motion variation |
| Sample variance | Sum squared deviations divided by n-1 for n>1 | Estimate under sampling assumptions |
| Range | max - min | Approximate excursion |
| RMS | Square root of mean squared value | Amplitude-related statistic |
| Zero crossing rate | Defined sign-change count per time or samples | Periodic/noisy signal properties |
| Spectral features | Selected transformed frequency quantities | Periodic motion contexts |
| Correlation | Co-variation under stated normalization | Compare related signals |

**Worked W4:** 100 Hz, N=100, hop=25: the first full block requires around one second of acquisition (its first-to-last sample timestamp span is 0.99 s for ideal regular timestamps). Then each 25-sample hop yields an output every 0.25 s. Overlap=75%. Decision latency includes window formation, queueing, inference, communication and output.

```mermaid
flowchart LR
  A["Samples 0 to 99<br/>Window A"] --> B["Samples 25 to 124<br/>Window B"]
  B --> C["Samples 50 to 149<br/>Window C"]
  B -.-> D["75 percent overlap<br/>25-sample hop"]
```

**Worked statistics:** For [1,2,3,4], mean=2.5, population variance=((1-2.5)²+(2-2.5)²+(3-2.5)²+(4-2.5)²)/4=1.25. Range=3, RMS=sqrt((1+4+9+16)/4)=sqrt(7.5)≈2.739. Sample variance=5/3≈1.667. Choose the definition before comparing software libraries.

For a length-N uniformly sampled DFT, frequency bin spacing fs/N. At fs=100 Hz and N=100, spacing is 1 Hz; a longer window yields finer bin spacing at the cost of acquisition time. Window weighting alters leakage and amplitude estimates. Bin spacing alone does not guarantee frequency estimation accuracy for an arbitrary signal.

### Moving average and low latency

The N-point causal moving average smooths readings but delays changes and attenuates selected frequency content. With N=4 and initial window [2,2,2,2], mean=2. Replacing one 2 with 10 raises mean to 4, not immediately to 10. After four 10s the mean reaches 10. Specify startup behavior, count, saturation, and output timing. Compare smoothing against detection deadlines, not just visual smoothness.

### Synthetic feature model

```python
import math

def features(xs):
    if not xs or not all(math.isfinite(x) for x in xs):
        raise ValueError("empty or invalid window")
    mean = sum(xs) / len(xs)
    variance = sum((x - mean) ** 2 for x in xs) / len(xs)
    rms = math.sqrt(sum(x*x for x in xs) / len(xs))
    return mean, variance, rms

mean, var, rms = features([1.0, 2.0, 3.0, 4.0])
if not (math.isclose(mean, 2.5) and math.isclose(var, 1.25)
        and math.isclose(rms, math.sqrt(7.5))):
    raise RuntimeError("feature mismatch")

rest = [1.0] * 20
motion = [1.0 + 0.4 * math.sin(2 * math.pi * i / 10)
          for i in range(20)]
if features(rest)[1] > 0.03 or features(motion)[1] <= 0.03:
    raise RuntimeError("unexpected synthetic classification")
print("PASS: feature calculation and two artificial cases")
```

The threshold and synthetic classes were selected solely for a simple demonstration; they are not validated motion thresholds. Actual thresholds need training/calibration, independent evaluation, and product-specific requirements. An embedded implementation must also choose bounded numeric types and validate overflow, NaN if relevant, and missing data.

## 6. Embedded AI: train offline, infer on device

A machine learning pipeline transforms input data to an estimate using a learned model. Start with a simple rule-based baseline. If a more complex model cannot improve useful performance under resource constraints, it is not an automatic upgrade.

```mermaid
flowchart LR
  A["Representative labeled training set"] --> B["Fit preprocessing and model"]
  B --> C["Holdout validation"]
  B --> D["Convert and quantize"]
  D --> E["Target inference"]
  E --> F["Independent target measurements"]
  C --> F
  classDef trainStage fill:#DBEAFE,stroke:#2563EB,color:#10223D;
  classDef targetStage fill:#DCFCE7,stroke:#15803D,color:#143B24;
  class A,B,C trainStage;
  class D,E,F targetStage;
```

| Method | Strength | Trade-off |
| --- | --- | --- |
| Threshold/hysteresis | Understandable and cheap | Limited generalization across varied signals |
| Linear or small tree model | Few parameters, explicit features | Feature quality and model assumptions matter |
| Lightweight neural network | Learns more flexible patterns | Training data, memory, operations, power, inference compatibility |
| Hardware accelerator | Can accelerate supported operations | Model/operator support, transfer overhead and target dependencies |

Define data and feature shapes, units, preprocessing, labels, training/validation/test configuration and uncertainty. Never randomly split strongly overlapping windows from the same original recording into both training and test sets: shared samples can leak information. Split by recording/session or subject where appropriate; fit normalization and any learned preprocessing on training data only. Synthetic demo accuracy is not population accuracy.

### Worked simple model

For features x=[variance, range], an illustrative linear score s=2×variance+0.5×range-0.3. At variance=0.08 and range=0.4, s=0.16+0.2-0.3=0.06. A nominal rule score>0 labels the artificial class positive. A real model needs training, calibration, objective, decision threshold and validation; this hand-selected score is not a trained model.

A tiny dense layer with m inputs and n outputs has m×n weight values and n biases. With 12 inputs and 8 outputs, 96 weights and 8 biases. It requires approximately 96 multiply-accumulate operations per inference plus bias and activation work, assuming a simple dense implementation; actual instruction count and time depend on optimized libraries and hardware.

### Quantization and representable range

LiteRT for Microcontrollers supports deployment of compatible models onto constrained targets. Review the actual version, operator support, platform and runtime memory requirements rather than relying on a framework's promotional minimum footprint.

A simplified affine quantization model:

$$
real=scale\,(q-zero\_point).
$$

If scale=0.02, zero point=0 and real=1.23, the nearest code is about 62 under a chosen tie rule; dequantized value 1.24 differs by 0.01. An int8 code lies from -128 through 127 in this simplified representation, so a larger magnitude may clip. Framework kernel requirements can have specific symmetric/asymmetric and per-axis rules. Always check the actual operator quantization specification.

**Storage:** 10,000 float32 weights occupy 40,000 bytes; int8 weights occupy 10,000 bytes before metadata. This four-to-one weight-storage ratio does not prove total memory or execution time shrinks by four. Intermediate activation storage, model metadata, alignment, code, stack, tensor arena and conversion overhead also matter.

### Integer inference lab: centered inputs, bias, and requantization

The quantized input code is not the physical input, and an int8 weight is not the real weight. Consider one dense output (no fused activation). Let input scale and zero point be sx and zx, the symmetric weight scale be sw (weight zero point = 0), and output scale and zero point be sy and zy. The int32 bias code qb is expressed in accumulator units, so its real value is qb × sx × sw. All scales must be positive and finite.

- **Center:** convert each input code to the wider signed value qx - zx before multiplication.
- **Accumulate:** A = qb + Σ (qx[i] - zx) × qw[i]. Do not accumulate in int8. The real-valued dot-product approximation including bias is sx × sw × A.
- **Requantize:** use multiplier M = sx × sw / sy, calculate round(A × M), then add output zero point zy in a sufficiently wide type. Clamp to the destination range [-128, 127] before converting to int8. An operator with a fused activation may specify different output clamp limits.

This is a reference arithmetic model with nearest rounding, halfway values rounded away from zero; it is not a bit-exact kernel for a specific inference runtime. Fixed-point multiplier/shift implementations may approximate the real multiplier and use different rounding behavior. Use the deployed operator's actual implementation and quantization metadata to produce or validate golden vectors.

**Worked example.** Use sx=0.10, zx=-3, sw=0.05, qb=4, sy=0.01, zy=5, qx=[-1,2,-4], qw=[6,-4,3]. Assume the codes are already valid. These are hypothetical dimensionless features and weights, not health data.

| Step | Calculation | Result |
| --- | --- | --- |
| Center | [-1-(-3), 2-(-3), -4-(-3)] | [2,5,-1] |
| Products | [2×6,5×(-4),(-1)×3] | [12,-20,-3] |
| Accumulator | 12-20-3+4 | -7 |
| Real-valued reference | 0.10×0.05×(-7) | -0.035 |
| Requantize | round(-7×0.5)+5 = -4+5 | 1 |
| Dequantize | 0.01×(1-5) | -0.04 |

The pre-clamp error is -0.005 in the illustrative real units. Omitting input zero-point correction instead gives accumulator -22 and output code -6 (real -0.11). So a test using only zero-centered examples would miss an important implementation defect. An exact input code equal to zx represents real zero; it contributes zero even if its code is not zero.

**Accumulator and output bounds.** With qx and zx in [-128,127] and symmetric qw in [-127,127], one product magnitude can reach 255×127=32,385. For n products, a conservative sufficient bound for a signed int32 accumulation is n×32,385 + |qb| ≤ 2,147,483,647. With qb=0 this gives n≤66,311; real model bounds may be tighter. Compute this bound in a wider integer type (even |INT32_MIN| needs care); before signed overflow, choose a compatible kernel/model, wider checked reference, or a justified tighter bound. The centered difference can exceed the int8 range but fits in int16. In C, promote both operands and the accumulator before arithmetic; do not use unchecked signed-overflow or narrow-and-wrap as saturation. When output clips, its dequantized error is not bounded by half a quantization step.

For multiple output channels, each may use its own weight scale and bias scale. M must then be calculated for the corresponding channel; do not assume all channels share one multiplier. Check the version-specific operator contract, array shapes, bias type, quantization dimension, supported operators, normalization order, and output activation before matching host and target values. Preserve the exact scale/zero-point metadata with the trained artifact.

**Independent practice and acceptance criteria.** Hold the worked input and weights fixed. Replace qb with 500, then -300. Calculate raw accumulator, output before clamp, final code and dequantized output. Design regression cases with nonzero zx and zy, extreme signed codes, a nonzero bias, both saturation endpoints, positive and negative half ties, multiple weight scales, and an invalid scale or malformed shape. Independently compare real-valued dot products of dequantized inputs and weights against the wide-integer arithmetic; compare deployed reference output codes using that runtime's documented rounding and tolerances.

<details><summary>Worked answer</summary>

For qb=500: A=489, round(244.5)+5=250, clamp to 127, dequantize to 1.22 (rather than the unbounded pre-quantization approximation 2.445). For qb=-300: A=-311, round(-155.5)+5=-151, clamp to -128, dequantize to -1.33 (rather than -1.555). A pre-clamp conversion to int8 would risk wrapping to an incorrect result. Record the expected raw A and code, not just the predicted class, so an offset, bias, rounding or clamp mistake is localizable.

</details>

Sources for the actual operator conventions: [Google LiteRT 8-bit quantization specification](https://developers.google.com/edge/litert/quantization/quantization_spec), especially the symmetric weight and fully connected operator descriptions, and [Arm CMSIS-NN fully connected support functions](https://arm-software.github.io/CMSIS-NN/latest/group__supportFC.html), which expose input/output offsets, multiplier, shift and activation bounds. Consult the documentation for the deployed library release; the example above is an original host-arithmetic exercise, not measured MCU behavior.

### Worked inference budget

Model weights use 24 KiB of Flash; runtime code 48 KiB of Flash; application code 40 KiB. Total 112 KiB Flash before metadata and reserve. Tensor arena needs 32 KiB RAM, driver/buffers 12 KiB and stacks/other data 8 KiB: 52 KiB RAM before reserve. A device with 128 KiB Flash and only 48 KiB RAM cannot fit this RAM estimate even if its Flash budget appears sufficient. Separate memory domains and verify the actual map and runtime arena use.

If inference requires 10 ms every 250 ms (one window hop), its ideal compute duty cycle is 4% assuming only inference active time. It does not include acquisition, preprocessing, task interference, radio, simulator overhead or hardware wake cycles. Measure end-to-end latency and energy per useful output.

## 7. Embedded vision: images, filtering and pipeline resources

This section introduces the related computer-vision elective and general edge processing. An image is a sampled spatial signal with shape, pixel format, channels, bit depth, stride and coordinate conventions. A buffer may include padding between rows, planes, color conversion or metadata. Never assume every image contains tightly packed RGB bytes.

| Term | Meaning |
| --- | --- |
| Pixel | Discrete image sample |
| Channel | Component such as grayscale intensity or R/G/B |
| Stride | Bytes between consecutive row start addresses |
| ROI | Region of interest |
| Frame rate | Frames produced per second |
| Spatial filtering | Local weighted/neighborhood combination |
| Detection | Estimate object/class location |
| Tracking | Associate observations across time |
| Calibration | Relate image coordinates to camera model and scene geometry |

### Worked X4: memory and bandwidth

640×480 grayscale (8 bit) with no padding requires 307,200 B = 300 KiB per frame. At 30 fps, payload 9,216,000 B/s = 9.216 MB/s decimal. RGB888 triples these values to 921,600 B/frame and 27.648 MB/s. If grayscale stride is 672 bytes, row storage becomes 672×480=322,560 B, not width×height. Temporary buffers or double buffering increase memory.

A device with 128 KiB SRAM cannot hold an uncompressed full grayscale frame in this example. Consider lower resolution, a line buffer, tiling, streaming features, external memory, or a suitable accelerator. Three tightly packed 640-byte line buffers for a 3×3 filter use 1920 bytes of pixel storage, not a full frame; additional indexing, border handling and output requirements remain.

### Image operations

| Operation | Concept | Limitation |
| --- | --- | --- |
| Threshold | Compare intensity to threshold | Uneven illumination defeats constant threshold |
| Mean blur | Average neighborhood | Removes detail and blurs edges |
| Edge filter | Detect spatial differences | Sensitive to noise |
| Morphology | Neighborhood min/max on binary or grayscale signal depending on operation | Depends on structuring element and boundary |
| Resize | Resample image | May discard details or alias without suitable filtering |
| Normalize | Scale/shift features with documented statistics | Training/test leakage if statistics fitted on test set |

For a 3×3 grayscale neighborhood where center=100 and eight neighbors=10, mean filter at center yields (100+8×10)/9=20. A small original synthetic example:

```python
image = [[10, 10, 10], [10, 100, 10], [10, 10, 10]]
center_mean = sum(sum(row) for row in image) / 9
binary = [[1 if p >= 50 else 0 for p in row] for row in image]
if center_mean != 20 or binary != [[0,0,0], [0,1,0], [0,0,0]]:
    raise RuntimeError("unexpected synthetic image result")
print("PASS: 3x3 mean and threshold")
```

This synthetic example intentionally avoids an image library; when progressing to OpenCV, compare the library's convolution/correlation, border, datatype and rounding behavior to independently calculated cases. A convolution kernel generally flips indices compared with correlation; symmetric kernels such as the mean filter are identical under the two operations.

### Camera geometry and model limitations

A simplified pinhole camera model projects a point (X,Y,Z) to u=fx X/Z+cx, v=fy Y/Z+cy for Z>0 under stated coordinate conventions. If fx=500 pixels, cx=320 pixels, X=0.2 m and Z=2 m, horizontal projection u=370 pixels. Real cameras have distortion, calibration uncertainty, mounting and lighting variation. A pixel distance is not a physical distance without additional geometric information.

### Pipeline latency and throughput

```mermaid
flowchart LR
  A["Camera exposure and readout"] --> B["Acquisition buffer"]
  B --> C["Preprocessing"]
  C --> D["Inference"]
  D --> E["Postprocessing"]
  E --> F["Result"]
```

For sequential stages of 5, 8, 18 and 3 ms after acquisition, compute processing latency=34 ms before acquisition/output delay. A 30 fps stream has approximately 33.33 ms per frame. Sequential processing cannot sustain that input rate under the stated times. Independent pipelined resources might achieve an initiation interval dominated by the slowest 18 ms stage once filled, but actual memory contention, transfers, buffering and scheduling can change the result. Latency remains distinct from steady-state throughput. Specify what happens when a frame misses its deadline.

### Detection quality

An intersection-over-union (IoU) score compares overlap of predicted and reference bounding boxes. If areas are 100 and 100 pixels² with intersection 60, union=140, IoU=60/140≈0.429. Evaluation protocols define acceptable overlap, confidence handling, class, matching, and metrics; do not choose a performance claim after seeing results.

Use synthetic shapes or properly authorized images. An embedded vision demo is not evidence of a general object detector or medically useful observation. Evaluate independently on representative conditions and respect privacy, storage and permission.

## 8. BLE and energy in a wearable architecture

A wearable may serve as BLE peripheral and a phone as central. GATT client/server operation is a different role distinction. Notifications and indications have different ATT confirmation semantics, and neither automatically proves durable application storage.

```mermaid
sequenceDiagram
  participant W as Wearable
  participant P as Phone
  W-->>P: Advertising
  P->>W: Connect and subscribe
  W-->>P: Data sequence 10
  W-->>P: Data sequence 11
  Note over W,P: Link interrupted
  W->>W: Store bounded pending records
  P->>W: Reconnect and synchronize IDs
  W-->>P: Replay retained records
```

Keep relevant state while offline only within a bounded capacity. Define whether old records are lost, aggregated or persisted; record loss and application acknowledgements. See the [IoT workbook](04_IoT_Firmware_and_Industrial_IoT.md) for detailed deduplication and protocol security.

**Worked W5:** Mutually exclusive 1 s states on one modeled battery rail: radio 9 mA×4 ms, MCU 3 mA×6 ms, sleep 0.012 mA×990 ms. Weighted mean = (36+18+11.88)/1000=0.06588 mA=65.88 µA. Ideal 120 mAh / 0.06588≈1821.49 h (75.9 days). This is not physical runtime. If a 2 ms 9 mA retry replaces 2 ms sleep, add (9-0.012)×2/1000=0.017976 mA, new 0.083856 mA ≈83.856 µA. Ideal duration falls to about 1431.02 h. Model sensor current, regulator, wake-up, transmission overhead, actual battery capacity, and peak current separately.

For an event detector reporting once a second versus batching once every ten seconds, compare energy per successfully stored event and detection-to-display delay. If a longer connection interval or local inference reduces radio usage, measure the changed compute/sensing energy as well. Do not assume all processing-on-device designs save power in every workload.

## 9. Evaluation: data, errors, and embedded constraints

A useful classification evaluation compares labeled references to predictions with an explicit definition of a positive event.

| Reference / predicted | Predicted positive | Predicted negative |
| --- | --- | --- |
| Actual positive | True positive (TP) | False negative (FN) |
| Actual negative | False positive (FP) | True negative (TN) |

Accuracy=(TP+TN)/total; precision=TP/(TP+FP); recall=TP/(TP+FN); F1=2×precision×recall/(precision+recall) when defined. Report the convention when a denominator is zero. Do not arbitrarily interpret a zero denominator as perfect performance.

**Worked metrics:** TP=8, FP=2, FN=4, TN=86. Accuracy=94%; precision=80%; recall≈66.67%; F1≈72.73%. High accuracy hides missed events: 4 of 12 actual positives were missed. Choose metrics matching the specified task. If event detection is time-dependent, define matching tolerance, how multiple detections match one event, and whether missed/late events are distinct.

| Measure | Evidence |
| --- | --- |
| Generalization | Independent evaluation by recording/session/subject as appropriate |
| Data quality | Missing/clipped/invalid values and how excluded samples are counted |
| Model quality | Labeled reference, class balance, metrics and uncertainty |
| Timing | End-to-end window/acquisition-to-result, distribution, misses |
| Memory | Target Flash/RAM, actual configuration and activation arena |
| Energy | Measurement rail, conditions, energy per useful output |
| Robustness | Movement, sensor range, placement, disconnection and recovery |
| Privacy | Authorized data, minimal collection, retention and access restrictions |

Use synthetic or properly licensed and authorized inputs. Personal data and health-related signals are sensitive; do not publish raw identifiable records in a learning repository. Product validation must go beyond unit tests, and technical metrics are not a clinical claim.


### Select an operating point for an imbalanced binary classifier

A classifier's **score** ranks a window as more or less likely to belong to the positive class; a **decision threshold** turns that score into a label. The score is not necessarily a calibrated probability. An **operating point** is the resulting set of error rates at one chosen threshold. For this original, synthetic motion-window exercise, the labels describe movement, not a health condition. Each reference label is known and each score is a valid integer code from 0 to 3; use the explicit rule "positive if score ≥ threshold." Threshold 4 is a useful no-positive sentinel in this code domain. Do not assume a library's default decision rule uses the same equality convention.

| Score code | Actual positive windows | Actual negative windows |
| ---: | ---: | ---: |
| 3 | 1 | 0 |
| 2 | 0 | 2 |
| 1 | 2 | 0 |
| 0 | 0 | 5 |

There are three positive and seven negative windows. Starting above the highest score, lower the threshold one distinct score at a time. Add **all** windows with that score to the predicted-positive set before recording a point. A threshold cannot distinguish two windows with identical scores. For example, at threshold 2 both score-2 negatives become false positives together. Recording a point after only the first would describe a rule the classifier cannot implement using its score alone.

| Threshold | TP, FP, FN, TN | Precision | Recall (TPR) | False-positive rate (FPR) |
| ---: | --- | ---: | ---: | ---: |
| 4 (none) | 0, 0, 3, 7 | Undefined | 0 | 0 |
| 3 | 1, 0, 2, 7 | 1 | 1/3 | 0 |
| 2 | 1, 2, 2, 5 | 1/3 | 1/3 | 2/7 |
| 1 | 3, 2, 0, 5 | 3/5 | 1 | 2/7 |
| 0 (all) | 3, 7, 0, 0 | 3/10 | 1 | 1 |

Recall (also called true-positive rate, TPR) is TP/(TP+FN); FPR is FP/(FP+TN), the fraction of actual negatives falsely flagged. Neither is precision. Lowering the threshold for a fixed set of scores cannot decrease TP or FP, but precision may rise or fall (compare thresholds 2 and 1). The precision-recall curve describes reachable pairs of precision and recall; its plotting endpoint with precision 1 and recall 0 in some APIs is a convention, not evidence that an empty prediction set has measured precision 1. If there are no actual positives, recall is undefined; if no actual negatives, FPR is undefined. A model that always predicts negative has 70% accuracy here but detects no movement.

**Choose the rule on development data.** Suppose an illustrative acceptance requirement is recall ≥ 2/3 and FPR ≤ 0.30. Only threshold 1 meets both here. Threshold 3 has the highest defined precision but misses too many positives. If no reachable point meets the requirements, report that result and improve the data/model or revisit the requirements; do not silently ignore one constraint. Fit the model on training groups, choose the threshold on separate validation groups, then lock the model and comparator and measure on held-out test groups (see subject-disjoint evaluation below). Re-evaluate the exact quantized scores/comparator used by the target, since rounding may create ties or move a score across the threshold.

**Prevalence matters.** The positive-class prevalence is the fraction of evaluated windows that are actually positive. Even with unchanged TPR and FPR, precision can change when the prevalence changes. For example, if TPR=90% and FPR=1%, a balanced set of 100 positive and 100 negative windows yields 90 TP and 1 FP (precision=90/91 ≈ 98.9%). A set of 100 positive and 9,900 negative windows, at the same conditional rates, yields 90 TP and 99 FP (precision=90/189 ≈ 47.6%). These are constructed counts, not an assumption that real-world rates remain constant. Evaluate on representative usage, report prevalence and the confusion matrix, and separate per-window errors from the number of actual notification events after debounce or merging. A window-level false-positive rate is not automatically false alerts per hour.

**Independent implementation.** Write a brute-force evaluator that scans each labeled score at every threshold. Then independently implement a grouped sweep by counting positive and negative labels per score, accumulating these counts from high to low. Test both against the table, compare every candidate, reverse the input order, and verify that TP+FN and FP+TN remain constant. Reject malformed score codes and labels rather than treating missing data as negative. Include empty input, all-positive/all-negative sets, no predicted positives, tied scores containing both labels, and thresholds just outside the code domain. Return an explicit "no feasible threshold" when the requirements are undefined or unsatisfied; do not treat undefined values as passing. For practice, change one score-0 negative window into a positive without changing its score. Predict whether either constraint still allows a threshold before running the evaluator.

<details><summary>Check your reasoning</summary>

There are now four positives and six negatives. At threshold 1, recall=3/4 but FPR=2/6 > 0.30; threshold 0 has FPR=1, and thresholds 2, 3 and 4 have recall at most 1/4. No feasible operating point exists. A strict greater-than comparison at threshold 1 in the original table instead produces the same labels as the inclusive threshold 2. Keep comparison semantics and score units with the deployed model's metadata.

</details>

Use [Google ML Crash Course: classification metrics](https://developers.google.com/machine-learning/crash-course/classification/accuracy-precision-recall) for imbalanced-class metric definitions, [scikit-learn precision_recall_curve](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.precision_recall_curve.html) for tied thresholds, inclusive score comparison and its plotting endpoints, and [scikit-learn threshold tuning](https://scikit-learn.org/stable/modules/classification_threshold.html) for separating classifier fitting from threshold selection. The integer exercise is a host evaluation model, not a measured device or clinical benchmark.

### Match detected events one-to-one before computing event metrics

A detector may report the time of each pulse-like event rather than a class for every sample. A measurement of average rate can look correct even if the individual events are wrong: two missed events and two false detections can cancel in the total count. **Event-level evaluation** compares detected event times with independent reference event times over an explicitly defined observation interval. The [PhysioNet WFDB annotation-comparison guide](https://www.physionet.org/physiotools/wag/evnode10.htm) and [bxb documentation](https://www.physionet.org/physiotools/wag/bxb-1.htm) illustrate the concept of matching annotations within a time tolerance. The simpler rule below is our own board-free exercise, not the WFDB comparator or a medical standard.

**Contract for this exercise:** one synthetic event class, two finite lists of strictly increasing integer timestamps in milliseconds on the same clock, and nonnegative tolerance T. Match a reference r with a detection d only when |d−r| ≤ T. No event may belong to two pairs. All evaluated timestamps are inside a predefined interval; invalid or duplicate timestamps within either list are rejected explicitly under this toy contract, not silently deleted. If a real detector can produce multiple events with identical timestamps, define how to count those separate detections before evaluating. Do not silently remove extra detections to improve a score.

| Reference events (ms) | Detected events (ms) | T (ms) |
| --- | --- | ---: |
| 100, 200, 300 | 95, 103, 205, 340 | 10 |

| Comparison using the earliest remaining reference and detection | Action |
| --- | --- |
| r=100, d=95 | Match; signed error −5 ms |
| r=200, d=103 | Detection too early; unmatched false positive |
| r=200, d=205 | Match; signed error +5 ms |
| r=300, d=340 | Reference too early; unmatched false negative |
| Reference list exhausted, d=340 remains | Unmatched false positive |

The result is TP=2, FP=2, FN=1. Precision is 2/4=0.5, recall is 2/3≈0.667, and F1 is 2×TP/(2×TP+FP+FN)=4/7≈0.571. Matched-event mean signed timing error is 0 ms and matched-event mean absolute timing error is 5 ms, not zero. These timing errors are conditional on a match and must not substitute for detection precision and recall. Without an explicitly defined collection of negative opportunities, this task does not naturally have a true-negative count. If one list is empty, all events in the other list are unmatched; when a metric has a zero denominator, report it as undefined.

**Two-pointer matching policy (maximum number of matched pairs under this specific tolerance model):**

1. Compare the earliest remaining r and d. If d < r and r−d > T, consume d as a false positive: it is too early for every remaining reference. If r < d and d−r > T, consume r as a false negative: it is too early for every remaining detection.
2. Otherwise the pair is permitted. Consume both and record one match. Repeat until either list ends, then count the remaining events in the other list as unmatched.
3. In C, when comparing nonnegative timestamps, subtract the smaller timestamp from the larger after comparison rather than forming unchecked r+T or d+T. Use a signed type sufficiently wide for signed timing errors before subtraction, and check count/error-sum bounds. No need to scan each list repeatedly: each cursor only advances, so the matching pass needs O(R+D) time (R and D are list lengths), assuming sorted validated inputs. Reporting all matched pairs takes additional output memory.

Why match the earliest permitted pair? In this one-dimensional problem, an early event too far from the opposing early event cannot match a later one. When the earliest two can pair, an optimal-cardinality pairing can always be rearranged to include them: if both were unmatched, add the pair (contradicting optimality); if exactly one was unmatched, replace the other's pair; if both were matched to later events, exchange those two partners. The later-to-later pair stays within T because both timestamps are in sorted order and their old cross-pairs were within T. This preserves the number of matches. The policy maximizes the count, not necessarily the smallest combined timing error; timing-error statistics can depend on the chosen pairing. For instance R=[10,17], D=[4,12], T=6 gives two matches (10↔4, 17↔12); selecting the globally closest pair (10↔12) first leaves only one possible match in that example.

**Independent implementation and checks:** first trace both examples. Implement this matching rule with separate indices and report the counts and paired timing errors. For short inputs, independently enumerate allowed one-to-one assignments and calculate the maximum cardinality, then compare with the two-pointer result. Test exact ±T, T=0, empty lists, duplicate/unsorted inputs, close events competing for one detection, extra detections, timestamps near the maximum stated integer value, and the unmatched tail. Assert TP+FN=R and TP+FP=D. A deliberate mutation that permits reuse of one reference or uses strict < T rather than ≤ T must fail tests. Separately compare annotation time (the event's estimated occurrence) with output availability time (when the detector emits it); a detector that emits a correct timestamp late may still violate a real-time latency requirement.

For actual wearable studies, [Wrist PPG During Exercise v1.0.0](https://physionet.org/content/wrist/1.0.0/) provides ECG reference R-peak annotations, not automatically ground-truth wrist optical peak times. Physiological delay between electrical cardiac activity and peripheral optical pulse, clock alignment, missing reference intervals and a detector's own processing delay complicate matching; specify the target event definition, time basis, inclusion policy and justified tolerance before examining held-out results. Do not increase T after inspecting test discrepancies to make results look better. This exercise establishes only a synthetic matching/evaluation method, not validated PPG beat detection, clinical accuracy, or latency on hardware.

### Evaluating a signal-quality gate: accuracy is not availability

A wearable estimator can return a fresh estimate or explicitly decline to report one (**abstention**). A signal-quality gate is a decision about whether to report, not proof that a reported value is correct. A stale value displayed from an earlier window is not a fresh result. Store the timestamp, status and reason for a missing or rejected output as well as the value, rather than representing every failure as zero.

For a fixed schedule of expected windows, count the following separately. Establish the evaluation schedule and reference-validity rules before reviewing the estimator's predictions; do not remove difficult or missing sensor windows from the denominator.

| Quantity | Meaning |
| --- | --- |
| N | All expected output windows in the evaluation schedule |
| R | Windows with a valid independent reference |
| A | Windows with a fresh estimate accepted by the gate, even if a reference is unavailable |
| P | Accepted windows with a valid reference |
| E | Sum of absolute estimation errors in the P paired windows |

**Fresh-output coverage** = A/N; **reference availability** = R/N; **paired coverage among reference-valid windows** = P/R. Conditional mean absolute error (MAE) = E/P. If a denominator is zero, that particular metric is undefined, not zero error or perfect availability. Always retain the counts, and report the units (here, cycles/min). A quality score is an illustrative ranking, not necessarily a calibrated probability.

**Original synthetic example.** All eight equal-duration windows are expected to produce a result. The estimator sometimes produces a candidate and a score q from 0 to 1. Accept a finite candidate with finite q in [0,1] at or above the threshold. Treat missing or nonfinite reference values as unavailable; keep the window in the schedule. A dash is missing, not zero.

| Window | Activity | Reference | Candidate | Quality q |
| --- | --- | ---: | ---: | ---: |
| A | Rest | 72 | 73 | 0.9 |
| B | Rest | 74 | 76 | 0.8 |
| C | Motion | 80 | 88 | 0.5 |
| D | Motion | 90 | 70 | 0.2 |
| E | Motion | 100 | 104 | 0.7 |
| F | Motion | 105 | — | — |
| G | Unknown | — | 110 | 0.9 |
| H | Unknown | — | — | — |

| Gate threshold | N, R, A, P | Fresh coverage | Paired coverage | Conditional MAE |
| --- | --- | ---: | ---: | ---: |
| 0.0 (accept all available candidates) | 8, 6, 6, 5 | 75% | 83.3% | (1+2+8+20+4)/5 = 7 |
| 0.7 | 8, 6, 4, 3 | 50% | 50% | (1+2+4)/3 ≈ 2.33 |
| 0.9 | 8, 6, 2, 1 | 25% | 16.7% | 1 |
| 1.0 | 8, 6, 0, 0 | 0% | 0% | Undefined |

At threshold 0.7, G contributes to fresh coverage but cannot contribute to error. F has a reference but no candidate; it still counts toward N and R. H remains in N. The reference availability stays at 6/8=75%. At 0.7, the fresh-output coverage for rest alone is 2/2 versus motion 1/4; overall MAE can look better while the motion use case becomes less useful. This is a **risk–coverage trade-off**, not evidence of better overall sensing. Rejecting a hard window is different from improving its estimate.

**Independent exercise.** Compute all four counts and the metrics at threshold 0.8. Implement one small evaluator using integer counts and a sum of absolute errors; validate missing data, equality at the threshold, NaN/infinity, and the no-reference or no-accepted-window cases. Verify it against the table with an independent calculation. Then create a hypothetical data stream where raising the threshold increases conditional MAE and explain why a quality score does not guarantee that the accepted errors are smaller. Fix thresholds on a development set, not after looking at test errors.

<details><summary>Answer and troubleshooting</summary>

At 0.8, A, B, G are accepted. N=8, R=6, A=3, P=2, E=3; 37.5% fresh coverage, 33.3% paired coverage, conditional MAE=1.5. If the denominator is the number of nonmissing candidates, missing windows disappear and coverage is overstated. If you include G in the MAE denominator, it incorrectly appears to have zero error. A counterexample: two paired estimates with q=0.2 and 0.9, errors 1 and 10 respectively. Their conditional MAE rises from 5.5 to 10 when only the high-score estimate remains.

</details>

**Path to reproducible wearable research.** An independently published dataset, [PhysioNet Wrist PPG During Exercise v1.0.0](https://physionet.org/content/wrist/1.0.0/) ([original dataset paper](https://doi.org/10.3390/data2010001)), includes wrist PPG, motion channels and reference chest ECG beat annotations from eight participants during exercise. Follow its license and citation terms. Use only paired, time-aligned reference windows for calculating error; check the annotations' time origin, sample units, activity groups and alignment rather than matching array indices blindly. The cycling PPG has already undergone offline zero-phase filtering, so do not claim that those records prove a causal on-device filter's latency or raw-signal performance. In a first study, compare a baseline to a motion-aware gate at a common schedule using held-out participants, report coverage and conditional error for each activity and participant, and distinguish offline replay from real-device acquisition and resource measurements. A small dataset cannot establish population-wide or clinical accuracy. A general research precedent for the reject-option trade-off is [SelectiveNet (Geifman and El-Yaniv, 2019)](https://arxiv.org/abs/1901.09192); the table here is a separate synthetic regression evaluation, not an implementation of that model.


### Subject-disjoint evaluation: whose performance is being averaged?

For a model intended for a **new wearer**, use the participant as the group, not the window. Suppose a synthetic recording has four-sample windows and hop 2. Windows [0,1,2,3] and [2,3,4,5] share two raw samples. If one goes into training and the other into testing, the test is partly familiar even if the row IDs differ. Different sessions of the same person can also share person-specific patterns without overlapping sample indices. In general, equal-length windows of N samples, starts iH and jH, in the same continuous recording overlap by max(0, N−|i−j|H) samples.

| Intended deployment | Evaluation split |
| --- | --- |
| New wearer | Hold out entire participants, including all their sessions |
| New session of a known wearer | Hold out complete sessions; explicitly limit the claim to known wearers |
| Future part of a stream | Chronological split; discard windows crossing the boundary and account for any preprocessing context |

Assign groups before deriving windows and keep recording and participant identifiers. For each development fold, fit scaling, feature selection and model parameters only on its training groups; transform validation groups using those fitted parameters. Use validation results for choices such as filter parameters, hyperparameters and quality thresholds, then lock those choices before evaluating a separately reserved test group set. If estimating performance while tuning with grouped cross-validation, use a nested grouped evaluation or an untouched test set. Overlap is not the only dependence: avoid treating adjacent windows as independent people, and do not use future samples in a claimed causal on-device estimator. See the official [scikit-learn grouped cross-validation guide](https://scikit-learn.org/stable/modules/cross_validation.html#cross-validation-iterators-for-grouped-data) and [preprocessing leakage guidance](https://scikit-learn.org/stable/common_pitfalls.html#data-leakage).

**Worked synthetic report.** All expected windows have valid independent references. Here P is the number of accepted fresh paired estimates and E is their accumulated absolute error; a rejected or absent output has no estimation error to add. Each participant is held out from model fitting and tuning. The numbers below are invented, not clinical data.

| Held-out participant | Expected N | Paired P | Absolute error total E | Paired coverage | MAE on paired windows |
| --- | ---: | ---: | ---: | ---: | ---: |
| A | 8 | 8 | 8 | 100% | 1 |
| B | 4 | 2 | 18 | 50% | 9 |
| C | 2 | 0 | 0 | 0% | Undefined |

**Window-weighted (pooled) MAE** = ΣE / ΣP = 26/10 = 2.6. **Participant-weighted (macro) MAE** among the two participants with defined MAE = (1+9)/2 = 5. State explicitly that only 2 of 3 participants contribute to this conditional macro error; C is not a zero-error success. Overall pooled paired coverage = 10/14 ≈ 71.4%; equal-participant coverage = (1+0.5+0)/3 = 50%. Coverage includes C in both aggregations. With unavailable references, separately retain the R and A counts defined above; state the coverage denominator.

The two averages answer different questions. A long, easy recording can dominate pooled error, while equal weighting gives each eligible participant the same influence. Neither replaces the per-person table, the number of people tested or uncertainty across independent participants. Report errors in the original measurement units; do not claim reliable population-wide performance based on a few wearers. [Mean absolute error](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.mean_absolute_error.html) is an ordinary per-sample loss; the participant aggregation described here is a separate reporting choice, not the library's default multioutput option.

**Independent practice.** Draw the first three windows with N=4 and H=2, then label the train/test assignments alternating by row. Identify the shared raw sample indices. For the report above, imagine C provides one valid paired estimate with absolute error 20 instead of abstaining from both windows. Recalculate both MAEs and both coverage rates. Implement an evaluator that rejects empty train/test splits and overlapping participant IDs across splits, reports per-group counts, and checks pooled and macro metrics against independent row-wise calculations. Include unequal recording lengths, a group with no paired estimates, an all-abstaining run, multiple sessions from one participant and a preprocessing calculation with an extreme held-out value. Never fit the preprocessing on that held-out value.

<details><summary>Answer and interpretation</summary>

Windows start at 0, 2 and 4; the middle shares indices 2 and 3 with the first and indices 4 and 5 with the third. With the modified C row, P=1, E=20 and coverage=50%. Pooled MAE = 46/11 ≈ 4.18, macro MAE = (1+9+20)/3 = 10, pooled coverage = 11/14 ≈ 78.6% and macro coverage = (1+0.5+0.5)/3 ≈ 66.7%. More coverage with worse conditional error is possible; do not interpret either metric in isolation.

</details>

## 10. Portfolio progression: a wearable project that grows safely

Each phase is a separately testable capability. Do not describe a planned feature as already implemented.

| Phase | Independent deliverable | Acceptance criteria |
| --- | --- | --- |
| A | C sample simulator and validation | Empty, invalid count, maximum bounds checked |
| B | Fixed-size ring and rolling average | Wrap, overwrite/reject behavior, independent reference |
| C | Synthetic IMU features | Deterministic input, expected stats and unit labels |
| D | Rule-based classifier and lightweight model comparison | Independent split, metrics, preprocessing records |
| E | Mock BLE record schema and replay | Format, bounded buffering, duplicate/reconnect policy |
| F | Real sensor/board integration | Board identity, waveform/data capture, actual timing and resources |
| G | Power and research report | Measurement method, raw results, limitations and English documentation |
| Optional vision | Synthetic images then authorized camera feed on suitable target | Pixel format, measured pipeline, explicit memory budget |

### Formalize one prototype

For a hypothetical 100 Hz, 100-sample classifier, write an acceptance table with sample scale, frame format, queue cap, classification hop, signal quality flag and tested decision latency. Draw the software layers: acquisition adapter, calibration, window buffer, feature/model, decision logic, reporting, persistence. Build the host model first and preserve the tests in Git. At each phase, compare the actual observation with the previous model; explain discrepancies instead of silently editing the target numbers.

A graduate research extension could compare a low-compute baseline, compact neural model and target quantization under fixed data splits and the same physical workload. Report measured trade-offs without claiming a universally best method. Use a reproducible baseline, explicit hypothesis and documented limitations.

## 11. Exercises

1. Two accelerometer vectors are (0,0,1) and (0.6,0.8,0). What are their magnitudes, and what information does magnitude lose?
2. A sensor has +0.1°/s bias for 60 s. What is ideal integrated bias error?
3. At 100 Hz with 12 serialized bytes/sample, how much raw payload in five seconds?
4. With a 100-sample window and 25-sample hop, what are overlap percentage and output interval?
5. A synthetic signal of 60 Hz is sampled at 100 Hz. Which alias frequency appears under ideal uniform sampling?
6. What is the raw-storage reduction for 10,000 weights going from float32 to int8, and what costs are omitted?
7. A 640×480 grayscale image uses a 672-byte stride. Calculate one frame's allocated pixel-storage bytes.
8. A sequential vision compute path takes 34 ms per frame; can it sustain 30 fps under the same assumptions?
9. What is the additional average current when replacing 2 ms of 0.012 mA sleep by 9 mA radio activity per second?
10. If TP=8, FP=2, FN=4, TN=86, why is accuracy incomplete as a measure of positive-event detection?
11. Why can overlapping windows invalidate a random train-test division?
12. Why is a simulated PPG-like waveform not evidence of clinical validity?

<details><summary>Worked answers</summary>

1. Both equal 1 in the chosen units. Magnitude discards direction and axis sign.
2. 6°, ignoring other errors.
3. 100×12×5=6000 bytes.
4. 75%, 0.25 s nominal.
5. 40 Hz.
6. 40,000 to 10,000 bytes, a 75% reduction in raw weight storage; metadata, activations, runtime, stack and buffers are omitted.
7. 672×480=322,560 bytes.
8. No; 34 ms exceeds 33.33 ms frame interval before further overhead.
9. (9-0.012)×2/1000 mA = 17.976 µA.
10. Accuracy is 94%, but recall=8/12≈66.7%; important positives are missed.
11. Nearly identical/shared raw samples can appear in both training and evaluation; split at session/subject level as appropriate.
12. It does not represent real optical/tissue conditions, motion, calibration, population diversity or validated outcome labels.

</details>

## 12. Open courses, official tool and industry references

- [MIT 6.003 Signals and Systems](https://ocw.mit.edu/courses/6-003-signals-and-systems-fall-2011/): signals, frequency, filters and sampling.
- [MIT 6.006 Introduction to Algorithms](https://ocw.mit.edu/courses/6-006-introduction-to-algorithms-fall-2011/): foundational algorithmic reasoning.
- [ST AN5551, Tilt Sensing](https://www.st.com/resource/en/application_note/an5551-precise-and-accurate-tilt-sensing-in-industrial-applications-stmicroelectronics.pdf) and [ST DT0140 tilt design note](https://www.st.com/resource/en/design_tip/dm00753522-tilt-computation-using-accelerometer-data-for-inclinometer-applications-stmicroelectronics.pdf): accelerometer calibration/tilt assumptions and fusion concepts.
- [Analog Devices PPG reflectometry note](https://www.analog.com/en/resources/design-notes/using-reflectometry-for-a-ppg-waveform.html) and [optical-sensing error sources](https://www.analog.com/en/resources/design-notes/how-common-noise-and-error-sources-affect-optical-biosensing.html): optical pathway, ambient effects and motion limitations.
- [Google LiteRT for Microcontrollers](https://developers.google.com/edge/litert/microcontrollers/overview), [build/convert models](https://developers.google.com/edge/litert/microcontrollers/build_convert), [8-bit quantization specification](https://developers.google.com/edge/litert/quantization/quantization_spec): deployment, supported operators, memory and numeric contracts.
- [OpenCV official Python tutorials](https://docs.opencv.org/4.13.0/d6/d00/tutorial_py_root.html): image formats, filtering, geometry and processing; check the installed version.
- [Bluetooth SIG LE Primer](https://www.bluetooth.com/bluetooth-le-primer/): link/GATT concepts, with actual version-specific implementation.
- [TI low-power MCU design guidance](https://www.ti.com/document-viewer/lit/html/sszta01): activity and power mode budgets.
- [NISTIR 8259A](https://csrc.nist.gov/pubs/ir/8259/a/final): security capability baseline; not compliance certification.
- [CU ESE program electives](https://www.colorado.edu/ecee/academics/graduate-programs/professional-masters/embedded-systems-engineering-and-internet-things): related embedded AI, computer vision and security study directions.

The numbers and demonstrations are original and synthetic. No real physiological data, clinical validation, TinyML board deployment, camera benchmark, BLE radio test or physical battery measurement is claimed. See [practical numerical models](examples/check_practical_models.py) and the verification workbook for host reference calculations and test methodology.
