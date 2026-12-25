# Mac-First Embedded Engineering Portfolio Projects

> **Status: all full portfolio projects are planned.** This guide defines requirements, milestones, tests and evidence rather than delivering completed personal projects. Teaching examples in this repository demonstrate concepts and may be used to learn from and test against. They are not a substitute for independently writing and explaining your own implementation. Physical hardware, regulatory, medical-device, production or safety validation is not implied.

[Study roadmap](README.md) | [C and firmware foundations](../C_Programming_and_Debugging.md) | [Verification](09_Verification_and_Reliability.md) | [Graduate curriculum](11_Graduate_Curriculum_and_Electives.md)

## 1. Build the smallest project you understand

Use CLion on macOS with a compatible compiler, CMake, Git and Python 3. Start without purchasing boards or depending on cloud accounts. Learn one skill at a time, save reproducible milestones and make mistakes visible through tests. A project is stronger when you can explain why a boundary condition fails and demonstrate a fix than when you merely have a polished dashboard.

| Foundation milestone | Task | Evidence and success criterion |
| --- | --- | --- |
| M0 — environment | Open CLion project, configure compiler/CMake, run in debugger | Clean build, run, breakpoint observed; record tool version |
| M1 — arrays & averages | Read bounded sequence, calculate sum and mean | Cases 0, normal, oversized, negative and invalid input; no division by zero |
| M2 — functions & pointers | Separate validation and processing, define pointer contract | Header/API, length and ownership rules, normal/negative tests |
| M3 — ring buffer | Fixed capacity ten, append, overwrite oldest per policy | Empty, full, wrap, repeated overwrite; independent reference comparator |
| M4 — module/build | Separate source/tests and update CMake/README | Clean rebuild and test; descriptive Git commits |
| M5 — optional hardware | Read real sensor with supported board/interface | Device ID, acquisition timestamps, error path, measured limitations |

Implement these yourself before attempting a complete P1. The [C workbook](../C_Programming_and_Debugging.md) and [signals workbook](../Electronics_and_Signals.md) provide examples to study, including a verified rolling mean. Solve from the contract first, then compare; don't simply copy reference code into a personal repository and label it your work.

### 1.1 The repeatable workflow

```mermaid
flowchart LR
    R["Write small requirement"] --> P["Predict behavior"]
    P --> I["Implement independently"]
    I --> T["Run normal and failure tests"]
    T -->|Failure| D["Inspect and diagnose"]
    D --> I
    T -->|Pass| C["Commit reproducible milestone"]
    C --> DOC["Explain evidence and limitations"]
```

For each milestone maintain a small specification, tests, build instructions, commit and short notes. Before calling it finished, independently reproduce from clean state, deliberately exercise one failure, record outcome, and remove secrets or unnecessary personal data from the public output.

## 2. Select a coherent sequence

The estimates below are original planning ranges for study time, not course credit hours or committed delivery dates. Installation problems, class obligations and debugging may extend them. At 11–15 self-study hours per week, choose one main project and one small supporting concept, not all projects in parallel. During demanding class weeks reduce project hours.

| Project | Environment | Estimated hours | Preparation relevance |
| --- | --- | ---: | --- |
| [P1 — Virtual sensor and testable firmware core](#p1) | Mac native | 18–28 | 5613, 5813 |
| [P2 — RM/EDF timing analyzer](#p2) | Mac native | 16–24 | 5623 |
| [P3 — Linux sensor ingestion service](#p3) | Linux VM/host | 24–36 | 5813, 5713 |
| [P4 — Recoverable local IoT pipeline](#p4) | Mac native | 20–32 | 5823, 5773 |
| [P5 — Low-power energy model](#p5) | Mac native | 12–20 | 5833, 5823 |
| [P6 — Sensor noise and feedback simulator](#p6) | Mac native, software only | 18–30 | 5853, 5623 |
| [P7 — RTL stream and FIFO verification](#p7) | Mac-compatible simulator | 24–40 | 5863 |
| [P8 — Rebuildable Embedded Linux image](#p8) | Linux build host/QEMU | 30–50 | 5713, 5613 |
| [P9 — Optional wearable capstone](#p9) | Start on host, target later if suitable | 35–60+ | Integrates primary wearable track |

Recommended sequence for firmware/wearables: M0–M4 → P1 → P2 (timing) → P4 (connectivity) + P5 (energy) → optional P9. P3/P8 are excellent alternatives for a Linux specialization. P6 reinforces signals, and P7 provides hardware/RTL evidence after logic foundations.

```mermaid
flowchart TD
    BASE["Foundation milestones M0-M4"] --> P1["P1: sensor core"]
    P1 --> P2["P2: real-time analysis"]
    P1 --> P3["P3: Linux ingestion"]
    P1 --> P4["P4: recoverable IoT"]
    P1 --> P5["P5: energy budget"]
    P1 --> P6["P6: signal and process simulation"]
    LOG["Digital logic study"] --> P7["P7: RTL streaming"]
    P3 --> P8["P8: Linux image"]
    P2 --> P9["Optional P9: wearable capstone"]
    P4 --> P9
    P5 --> P9
    P6 --> P9
```

### 2.1 Evidence levels

| Level | Claim you may support | Evidence |
| --- | --- | --- |
| Specification | Requirements are defined | Written input/output contract, tests planned |
| Reference model | Expected behavior under assumptions | Reproducible independent model |
| Host tested | Function on stated host/toolchain | Actual command output, tests, sanitizer where supported |
| Target built | Compiled/linked for specified target | Exact toolchain, config, image and build logs |
| Target observed | Worked on stated hardware/conditions | Logs/traces, setup, test cases and conditions |
| Hardened / verified | Specific defined properties and realistic failure tests | Scope, coverage, known gaps, measurement results |

Never jump from one level to the next based on a reference notebook or a screenshot. In particular, host simulation is not MCU timing, RTL simulation is not board timing, and an educational sensor classifier is not medical accuracy.

<a id="p1"></a>

## P1 — Virtual sensor and testable firmware core

**Status: planned. Mac native. Entry level. Estimated 18–28 hours.**

### Objective

Use one portable C core for repeatable synthetic sensor input, bounded storage, statistics, hysteresis, fault handling and output events. It is a reusable foundation for a benign educational temperature/measurement monitor, not a life-safety alarm.

### Tools and environment

CLion, a C11/C17 compiler, CMake, Git and Python 3. Optional AddressSanitizer/UndefinedBehaviorSanitizer when supported. Start without physical devices, Docker or cloud account.

### Architecture and ownership

```mermaid
flowchart LR
    CSV["CSV replay adapter"] --> VAL["Validate sample"]
    VAL --> RB["Capacity-bounded ring"]
    RB --> AVG["Running statistics"]
    VAL --> FSM["Monitor state machine"]
    AVG --> FSM
    FSM --> OUT["Event log"]
    RB --> COUNTS["Dropped/overwritten counters"]
    COUNTS --> OUT
```

Keep parsing and hardware access outside the core logic. A sample record is copied or passed under documented ownership; no hidden global shared state for the first version. Decide whether buffer intentionally overwrites the oldest record or rejects the newest. Distinguish intended history eviction from unintentional data loss and count separately if appropriate.

### Input/output contract

Input CSV fields: t_ms, seq, temperature_c, valid. First version: monotonic timestamps, ideal 100-ms nominal spacing, finite valid temperatures within a modeled range; document handling of invalid/missing rows. Do not silently accept malformed text or stale readings. Output t_ms, state, reason, count, dropped_count. Additional mean/quality fields may be nullable/explicit status at warm-up.

Choose a fictional demonstration threshold (e.g. enter HIGH at 30 units, exit under lower 28 units; use arbitrary synthetic measurements). Treat it as tutorial thresholds, not physical safety or medical standards. Define equal-boundary behavior and invalid timeout. For example: state NORMAL→HIGH on valid average ≥ high threshold and state HIGH→NORMAL on valid average ≤ low threshold, with explicit warm-up/fault policy. The exact thresholds are learning inputs.

| State | Event | Next | Note |
| --- | --- | --- | --- |
| NORMAL | Valid, measurement below high threshold | NORMAL | No duplicate transition output |
| NORMAL | Qualified high event | HIGH | Record trigger and timestamp |
| HIGH | Qualified low event | NORMAL | Hysteresis separate thresholds |
| Any active state | Invalid or timeout according to contract | SENSOR_FAULT | Distinguish reason |
| SENSOR_FAULT | Recovery condition satisfied | NORMAL or evaluated state | Specify number/validity of samples |
| Any state | Explicit reset | Defined initial state | Clear or preserve history by contract |

### Milestones

| Step | Deliverable | Stop/go check |
| --- | --- | --- |
| P1.1 | Schema and state-transition table | Trace at least six hand-made scenarios |
| P1.2 | Portable C validator, ring, running statistics | Compile and test as pure host module |
| P1.3 | Evaluated state machine, reset/hysteresis | Independently confirm boundary behavior |
| P1.4 | CSV replay and error-injection fixture generator | Same input yields same output |
| P1.5 | CLI and logs | Explicit counts, clear error/status values |
| P1.6 | Clean documentation, short demo, test report | Another reader can reproduce |

[firmware_core.c](examples/firmware_core.c), [host_stats_lab.c](examples/host_stats_lab.c) and [moving_mean.c](examples/signals/moving_mean.c) are reference teaching material. Implement your own API and compare against an independent list/deque model. Review memory preconditions and use error returns instead of arbitrary global sentinel values.

### Acceptance tests (planned)

| ID | Case | Required observable result |
| --- | --- | --- |
| P1-T01 | No samples | Explicit absent mean/status, no divide by zero |
| P1-T02 | One valid sample | Exact mean under defined warm-up behavior |
| P1-T03 | Ten valid samples | Count=10, correct sum/mean |
| P1-T04 | Eleventh sample | Oldest eviction or new-rejection as specified |
| P1-T05 | Many wraps | Contents match last-capacity reference per policy |
| P1-T06 | Signed extrema/negative values | No unintended overflow; correct bounds |
| P1-T07 | Truncated or malformed CSV | Explicit rejection/error, no out-of-bound read |
| P1-T08 | Unknown valid flag/stale sequence | Policy applied and counter updated |
| P1-T09 | Equal high threshold | Exactly specified transition |
| P1-T10 | Near thresholds oscillation | Hysteresis prevents unintended repeated events |
| P1-T11 | Missing/timeout | Defined SENSOR_FAULT transition |
| P1-T12 | Reset while full | Defined reset state, correct count/history |
| P1-T13 | Fault recovery after valid samples | No premature reset, transition exactly as contract |
| P1-T14 | Duplicate sequence or nonmonotonic time | Reject/mark according to policy |

At least twelve named exact-output fixtures; build with strict warnings, both debug and optimized configuration; run supported sanitizers; compare independent expected output. Do not name a test passing before running it.

### GitHub deliverables

src/, include/, tests/fixtures/, docs/spec.md, sample-output.csv, test-results.txt and README. Include build commands and architecture, supported host and limitations. Save a short terminal demo with synthetic inputs. For a personal project, write in your own words what was learned and what choices you made.

### Optional target extension

If already using Raspberry Pi 3B, later replace CSV adapter with a supported digital sensor adapter while preserving core/pure tests. Confirm logic voltage and interface requirements; analog sensing requires appropriate ADC/AFE. For an MCU version, record target flags, timing and bus evidence; use no actual life-safety alerts. Host model is not proof of sampling, interrupt timing or sensor accuracy.

Read: [C](../C_Programming_and_Debugging.md), [embedded design](01_Embedded_System_Design.md), [verification](09_Verification_and_Reliability.md), [Clang AddressSanitizer](https://clang.llvm.org/docs/AddressSanitizer.html).

<a id="p2"></a>

## P2 — Rate-monotonic / earliest-deadline-first analysis and visualization

**Status: planned. Mac native. Entry/intermediate. Estimated 16–24 hours.**

### Objective and model

Create an educational scheduler simulator and exact arithmetic checker under explicit assumptions. Compare utilization bounds, response-time analysis (RTA) and simulation traces. This project develops timing reasoning, not a production operating system.

Tools: Python 3, JSON/CSV standard library; optional matplotlib for clear timeline plots. First version single core, independent periodic tasks, integer time ticks, preemptive schedule, zero context-switch cost/interrupt cost/blocking/release jitter, D=T, synchronous offsets default zero. If supporting offset or D≠T, label valid analysis applicability accordingly.

```mermaid
flowchart LR
    J["Task JSON"] --> V["Validate assumptions"]
    V --> M["RM / EDF scheduler model"]
    M --> D["Check deadlines and completion"]
    D --> T["Timeline CSV and Gantt plot"]
    V --> R["Utilization / RTA"]
    R --> REP["Compare scope and results"]
    T --> REP
```

### Contract and event order

Each task fields id, C, T, D, offset. C≥1,T≥1, legal D and nonnegative offset. Unique task IDs. A job releases at offset+nT and needs C ticks. Deadline is absolute release+D. Tie-breaking deterministic and documented. At time t, process completed work for interval ending t, check deadlines for already released jobs due t (completion exactly at deadline succeeds), release new jobs due at t, then select ready job for interval [t,t+1). Never silently drop overdue jobs except under a stated policy.

Output every scheduled interval (task/job/release/deadline/execution), response times for completed jobs, count of observed misses, unfinished jobs and horizon. RM tie-breaking stable by task ID at same period; EDF choose earliest deadline with deterministic documented tie-breaker. RTA's analytical assumptions need checking before compare.

### Milestones

1. Define task schema, validity and model assumptions; hand-draw two-task trace for ticks 0–20.
2. Implement event ordering and ready jobs; test idle, preemption, release/deadline coincidence.
3. Compute utilization and RM bound; RTA for B=J=0 with applicable priority/period assumptions, compare paper example.
4. Generate side-by-side RM/EDF timeline and response/miss summary.
5. Demonstrate harmonic utilization case and intentionally overloaded taskset; mark horizon and unfinished jobs.
6. Compare simulation results and analytical checks, including a case where a simple sufficient bound does not decide schedulability.

### Acceptance test matrix

| Test | Task(s) / condition | Expected |
| --- | --- | --- |
| P2-T01 | (C,T)=(1,4),(1,5),(2,10), D=T | RM RTA response times [1,2,4] in priority order |
| P2-T02 | Harmonic (1,2),(2,4) | U=1; can schedule in ideal assumptions |
| P2-T03 | Overload (3,4),(3,5) | Report deadline miss for sufficient horizon |
| P2-T04 | C=0 or negative T | Reject under stated schema |
| P2-T05 | Two identical deadlines | Deterministic tie handling |
| P2-T06 | Job finishes exactly at deadline | Not a miss |
| P2-T07 | Taskset ending with unfinished jobs | Display pending work; don't label successful |
| P2-T08 | Nonzero offset or different deadline | Simulate if supported; flag analytical assumptions if violated |

Include six or more tasksets, independent paper answers for representative cases, and two RM/EDF comparison charts. Plot time in simulated ticks, not measured hardware time. A finite horizon with no miss is not proof of all possible cases; RTA and other schedulability results depend on task model. On Linux VM or actual RTOS, later measure timing/jitter as separate empirical study.

Read: [RTOS/Linux](03_Embedded_Software_and_Linux.md), [Liu and Layland original scheduling paper DOI](https://doi.org/10.1145/321738.321743), [Zephyr native simulation documentation](https://docs.zephyrproject.org/latest/boards/native/native_sim/doc/index.html), [verification](09_Verification_and_Reliability.md).

<a id="p3"></a>

## P3 — Linux sensor data ingestion service

**Status: planned. Mac + appropriate Linux VM/host. Intermediate. Estimated 24–36 hours.**

### Objective

Extend P1 stream into a Linux user-space service with framing, bounded queue, persistence, thread ownership and graceful shutdown. Distinguish receiver acceptance from durable write. Linux-only APIs run on Linux, not implicitly on macOS.

Tools: Linux ARM64 VM compatible with Mac M2 for general user-space learning, C compiler, pthreads, TCP sockets, SQLite or append-only log. Course handouts or image may require x86-64; previous public course environment specified x86-64 and an ARM64 VM is only an independent learning route. Confirm ECEN 5713's current requirements.

```mermaid
flowchart LR
    CLIENT["Synthetic producer"] --> TCP["TCP receiver"]
    TCP --> F["Frame decoder and validator"]
    F --> Q["Bounded work queue"]
    Q --> WR["Writer thread"]
    WR --> DB["Durable log / database"]
    SIG["Shutdown notification"] --> CT["Stop accept, drain or discard"]
    CT --> TCP
    CT --> WR
```

### Wire and persistence contract

Specify header layout independent of C struct padding and host endianness. Example teaching protocol: version (1 byte), flags (1 byte), payload length (two-byte big-endian), sequence (four-byte big-endian), then payload length bytes, maximum 256. Fixed header eight bytes. Input fragmentation across TCP reads legal. Reject frames whose declared lengths exceed cap, unsupported version or malformed fields; define what happens to connection on error. Define sequence scope (connection or device/boot ID), logging, duplicates and durable commit.

Acknowledge persisted record only at chosen durability boundary, not immediately upon receiving a header. An append-only log/database still needs explicit error behavior for disk full, permissions and transactions. For thread communication, mutex/condition wait with predicate loop; bounded capacity; avoid blocking application indefinitely.

### Milestones and tests

| Milestone | Implementation | Required evidence |
| --- | --- | --- |
| P3.1 | Single-threaded decoder with partial read/write | Every split length including 1-byte chunks |
| P3.2 | Receiver and writer with bounded queue | Explicit ownership and condition predicate |
| P3.3 | EOF/disconnect, slow client, full queue, disk error | Counters and no unbounded memory growth |
| P3.4 | Shutdown signal notification and join | Document drain vs discard with actual counts |
| P3.5 | Fixed workload benchmark | Latency distribution, correctness and environment |

| Test | Expected behavior |
| --- | --- |
| 1000 records fragmented into one-byte writes | Reassembled identically |
| Multiple frames coalesced in one read | All complete frames delivered correctly |
| Header declares oversized payload | Rejected before unbounded allocation |
| EOF mid-frame | Incomplete frame not persisted as valid |
| Replayed sequence | Documented duplicate policy |
| Writer intentionally delayed | Bounded queue policy and counters |
| Simulated disk/persistence error | Error reported, no false durable acknowledgment |
| SIGTERM while data pending | Specified drain or counted discard, threads joined |
| Malformed/non-ASCII text if payload is structured text | Validated per schema |

Return from signal handler without blocking or complex logging; use a chosen POSIX-safe notification mechanism and let worker perform shutdown. For a portable C example, read official platform contracts before relying on a signal API.

Deliver protocol spec, src, tests, ownership graph, at least eight integration scenarios, test log and latency distribution with version/OS/CPU/load record. Keep test bind address local unless explicitly designing a secured network deployment. Do not expose an unsecured service publicly.

Optional: move service to Raspberry Pi 3B and manage over SSH within your authorized environment, later use service manager and observe restarts. Linux driver work belongs in an appropriate disposable test environment.

Read: [OS/RTOS/Linux](03_Embedded_Software_and_Linux.md), [OSTEP](https://pages.cs.wisc.edu/~remzi/OSTEP/), [Linux kernel documentation](https://docs.kernel.org/), [UTM](https://mac.getutm.app/); confirm current [ESE course listing](https://www.colorado.edu/ecee/academics/graduate-programs/professional-masters/embedded-systems-engineering-and-internet-things).

<a id="p4"></a>

## P4 — Recoverable local IoT pipeline

**Status: planned. Mac native. Intermediate. Estimated 20–32 hours.**

### Objective

Build local virtual sensor publisher, MQTT broker and idempotent storage consumer. Demonstrate outage recovery, replay, duplicates, stale data and bounded offline retention, not just a dashboard. Later add BLE or real sensor if justified.

Tools: Python 3, Eclipse Mosquitto, SQLite. CLI first, optional simple dashboard. Local-only broker, no paid cloud or external account required. Verify current library versions and install instructions when beginning.

```mermaid
flowchart LR
    DEV["Virtual device(s)"] --> OB["Bounded offline outbox"]
    OB --> BR["Local MQTT broker"]
    BR --> CO["Validated consumer"]
    CO --> DB["Idempotent SQLite storage"]
    DB --> REP["Report and counters"]
    BR -.->|Disconnect / reconnect| OB
```

### Schema and semantics

Minimum fields device_id, boot_id, seq, sample_time, value, unit, quality, schema_version. Additional reception time separate from sample time. Unique compound key (device_id, boot_id, seq); choose boot identity lifecycle and who assigns it. Store only synthetic data for first MVP. Specify valid numeric/nonfinite values, max field/message sizes, allowed units and quality codes.

Outbox capacity and overflow policy explicit. Consider what happens on application restart: in-memory outbox may lose data; persistent queue needs atomic/durable update rules. Retries bounded and spaced; duplicated delivery possible. MQTT QoS 2 is a protocol guarantee within scope, not application database/actuator exactly-once processing. Database unique key + transaction can support defined idempotency. Handle expired records by policy, not silently rewriting timestamp.

### Milestone plan

1. Publish and ingest ten valid records on localhost; validate schema, verify count in DB.
2. Implement bounded outbox and explicit retransmission/reconnect/backoff; keep retry counters.
3. Stop local broker for 60 s, restart, verify accepted/replayed record identities.
4. Add duplicate, out-of-order, reboot, stale, malformed/oversized and full-outbox cases.
5. Add permissions/TLS test configuration in a local environment using reviewed tools, without publishing secrets. Document what protection is and is not enabled.
6. Generate outage/recovery time line and record maximum queue occupancy; compare expected conservation equation.

**Capacity calculation before running:** 10 records/s ×60 s outage=600 records from empty before metadata/burst margin. If capacity 400, lossless claim is impossible for that outage unless producer is explicitly stopped or external storage used. If 600 valid records return to service 30/s with continued arrivals 10/s, fluid estimate backlog drain 30 s. Measure actual timestamps and storage boundary.

### Acceptance tests

| Test | Observable condition |
| --- | --- |
| Ten normal records | Exactly expected unique persisted keys |
| Same key repeated | Does not add another DB row under tested transaction policy |
| New boot with seq=0 | Accepted under distinct boot ID |
| Broker outage and recovery | All intended retained records replayed or explicit recorded loss |
| Capacity deliberately too small | Correct overflow policy + counters; no hidden losses |
| Out-of-order sample | Correct documented treatment |
| Expired data | Mark/reject per age/timebase policy |
| Restart publisher/consumer | Document whether bounded persistent state survives |
| Invalid or oversized packet | Rejected before use |
| Unauthorized local test | Configured access restriction observed; no secrets in repo |

Artifacts: schema, synthetic fixtures, broker config without credentials, DB verification query, simple fault-injection scripts, accepted/duplicate/expired/drop report, recovery time line and limitations. Include explicit configuration and version. A virtual sensor is not proof of a connected physical device or radio performance. Later use Pi as gateway and a mock characteristic byte stream before live BLE; measure actual radio behavior separately.

Read: [IoT firmware](04_IoT_Firmware_and_Industrial_IoT.md), [MQTT 5.0 specification](https://docs.oasis-open.org/mqtt/mqtt/v5.0/mqtt-v5.0.html), [Bluetooth SIG primer](https://www.bluetooth.com/bluetooth-resources/intro-to-bluetooth-low-energy/), [Mosquitto documentation](https://mosquitto.org/documentation/).

<a id="p5"></a>

## P5 — Low-power node energy budget

**Status: planned. Mac native. Entry/intermediate. Estimated 12–20 hours.**

### Objective

Turn active/sleep/radio profiles into a reproducible energy and runtime estimate with uncertainty and defensible units. Compare batching, sensing and wake frequency. First version needs no battery, instrument or purchased board.

Tools: Python 3, JSON/CSV, optional matplotlib for plots and KiCad for schematic-reading practice. Use vendor data only for specific documented assumptions, not fabricated measurements.

```mermaid
flowchart LR
    S["State durations and rail currents"] --> V["Validate units & interval coverage"]
    B["Battery, voltage, usable fraction"] --> M["Charge / energy model"]
    V --> M
    E["Efficiency, regulator quiescent current"] --> M
    M --> SW["Parameter sweep / uncertainty"]
    SW --> OUT["Runtime estimate and assumptions"]
```

### Contract

Per state duration_ms, current_mA, rail_voltage_V, rail identifier and whether states overlap. For mutually exclusive modes, verify durations sum to period. For parallel rails, compute power/energy separately and use correct conversion efficiency; do not simply sum current at different voltages. Battery capacity and usable fraction, supply voltage, regulator efficiency and quiescent draw are independent assumptions. Positive times and valid ranges required. State whether estimate uses battery-side or load-side current.

**Reference calculation:** workbook [Low Power](05_Low_Power_Embedded_Design.md), L1 average current 159.81 µA. Assuming it is battery-side average current, 1000 mAh battery, usable 70%: 700/0.15981 hours≈4380.2 h≈182.51 days idealized. This is not measured life. Temperature, battery chemistry, cutoff, internal resistance, self-discharge, aging, burst load and conversion can change outcome.

### Milestones and verification

| Step | Implement | Verify |
| --- | --- | --- |
| P5.1 | Constant-voltage state-weighted model | Recalculate L1 independently |
| P5.2 | Separate rails, conversion efficiency and Iq | Dimensional consistency and comparable battery-side estimate |
| P5.3 | Batching, sample period and transition-energy break-even | Clearly identify baseline and fixed workload |
| P5.4 | Parameter grid for leakage, radio current/duration, capacity | Sensitivity plots, lower/central/upper scenario |
| P5.5 | Report | Units, assumptions, source/date/conditions, measured vs modeled |

| Test | Expected |
| --- | --- |
| All sleep/one state | Average equals corresponding modeled current |
| L1 scenario | 159.81 µA under stated model |
| 1000 mAh, 70% usable, L1 battery-side current | ~182.51 modeled days |
| Negative duration, zero period, invalid efficiency >1, zero capacity | Reject or explicitly defined special case |
| Two rails at different voltages | Convert via power rather than raw mA sum |
| Lower power but much longer runtime workload | Energy can be higher despite lower instantaneous watts |
| Zero load with nonzero regulator draw | Nonzero battery current if included in model |
| Doubled radio frequency | Recompute duty ratio/energy, do not simply double whole-node current |

A sensitivity chart should show how changing one variable while holding agreed assumptions affects estimate. Record when model stops being valid. Do not report an impressively precise multi-year runtime without real capacity/leakage evidence.

Deliver Assumptions.md, units/validation tests, input data and its vendor/reference sources, two alternative profiles, sensitivity plots and independent arithmetic checks. Optional later: measure suitable low-voltage development board with supported equipment and supervision; log instrument bandwidth/range and integrate waveform with units. Pi 3B is not a substitute for evaluating ultra-low-power MCU behavior. No PCB DFM/EMI/battery safety claim from a schematic.

Read: [Electronics & Signals](../Electronics_and_Signals.md), [Low Power, PCB & SI](05_Low_Power_Embedded_Design.md), [TI low-power MCU article](https://www.ti.com/document-viewer/lit/html/sszta01), [KiCad docs](https://docs.kicad.org/).

<a id="p6"></a>

## P6 — Sensor noise and generic feedback-process simulator

**Status: planned. Mac native, software-only MVP. Intermediate. Estimated 18–30 hours.**

### Objective

Combine calibrated synthetic data, quantization, filtering, encoder measurement concepts and generic process dynamics to observe delay, saturation and recovery. A software model teaches control theory, not commissioning an actual motor. This project may use the open educational DC motor model for steady-state analysis, and normalized first-order plant for feedback exercises. It does not include actuation of real equipment.

Tools: Python 3, standard library initially; optional NumPy/SciPy/matplotlib for numerical work. No MATLAB, board or motor required.

```mermaid
flowchart LR
    R["Synthetic reference"] --> E["Compute error"]
    E --> PI["Discrete PI model"]
    PI --> L["Clamp / saturation"]
    L --> P["Generic mathematical process"]
    P --> S["Synthetic noisy sensor"]
    S --> F["Calibration and filter"]
    F --> E
    P --> LOG["Record truth and control"]
    F --> LOG
```

### Input/output contract

Deterministic random seed, sample interval, model parameters and units, input/reference sequence, saturation bounds, calibration/quantization/filter parameters; for generic open-loop motor example use published educational J,b,K,R,L assumptions. Output time, true state, synthetic measurement, estimate, control, error, integral, validity and metadata. Distinguish physical units of an open-loop educational model from normalized arbitrary closed-loop model.

Start with [signals examples](examples/signals) as learning references: aliasing, rolling means, fixed-point, filtering and software-only feedback. Design your own simulation and compare to independent calculations. In any model, separate the controller from the plant; assigning output equal to desired is not a plant simulation.

### Milestone plan

1. Derive steady-state generic educational motor model (no-load reference ≈0.0999001 rad/s at V=1 for published parameters) or first-order normalized step solution; verify software-only numerical model against analytical result.
2. Add synthetic measurement, offset and quantization; verify known units and clipping. Explore encoder count/window arithmetic independently.
3. Compare one or more causal filters for noise and event/test-step latency. Add invalid/stale sample handling.
4. Compare PI with and without conditional integration in a normalized first-order plant with unreachable setpoint then reachable setpoint, explicit saturation.
5. Reduce numerical time step and compare response metrics; if controller period is held fixed separately, state that. Measure overshoot, finite-observation settling, steady error and saturation time under model.
6. Report assumptions, random seed, reference, CSV, figures and failure cases.

### Acceptance tests

| Case | Planned evidence |
| --- | --- |
| Analytical open-loop baseline | Steady modeled result within a predeclared tolerance (e.g. 1%) for stated context |
| Known raw-to-units conversion | Output exact/within tolerance with units |
| Sensor sample invalid / timeout | Explicit quality status and model response |
| Signal step and noise comparison | Same seed and input, report RMSE and delay |
| Deliberate unreachable setpoint | Output remains bounded; compare integral and recovery |
| Smaller numerical step | Document convergence or discrepancy; no false stability claim |
| Disturbance / reference change | Record transient without conflating with sensor's own response |
| Out-of-range calibration or quantization | Explicit error/clip and interpretation |

Deliver source, independent reference, assumptions and parameter units, seeds, CSV, at least four informative comparison plots or panels, three specified fault cases and actual observed result record. If a future supervised, benign low-voltage fan/motor course lab is appropriate, use only supported educational equipment with qualified instructor approval; hardware design, electrical protection and mechanical constraints are separate work. This guide neither recommends hardware parameters nor claims physical stability or safety.

Read: [Electronics, Sensors and Feedback](../Electronics_and_Signals.md), [Michigan CTMS generic motor model](https://ctms.engin.umich.edu/CTMS/?example=MotorSpeed&section=SystemModeling), [Analog Devices MT-001](https://www.analog.com/media/en/training-seminars/tutorials/MT-001.pdf).

<a id="p7"></a>

## P7 — RTL stream processing and FIFO verification

**Status: planned. Mac-compatible simulator. Intermediate/advanced. Estimated 24–40 hours.**

### Objective

Develop a small RTL streaming datapath with explicitly timed valid/ready protocol, saturating arithmetic and a bounded synchronous FIFO. Verify ordering, reset and backpressure using independent reference and reproducible testbench.

Tools: SystemVerilog, Icarus Verilog or Verilator supported by chosen environment, Python golden model, simulator waveform viewing. Start with one supported toolchain and record version. The repository's [RTL lab](examples/rtl) is a tested instructional reference of four modules with testbench, not a completed integrated P7 personal project. In particular the reference FIFO depth is four; P7 target depth sixteen is a separate implementation.

```mermaid
flowchart LR
    SRC["Testbench source"] --> ST["Ready/valid register stage"]
    ST --> ADD["8-bit saturating add"]
    ADD --> FIFO["Depth-16 synchronous FIFO"]
    FIFO --> SINK["Consumer with backpressure"]
    SRC --> REF["Independent scoreboard"]
    SINK --> REF
    REF --> TEST["Expected vs observed transfers"]
```

### Interface contract

Two unsigned eight-bit operands per accepted input; eight-bit saturated result min(a+b,255). Accept only on agreed active edge with both valid and ready. Hold offered payload/valid stable until accepted. Define latency, reset polarity and cancellation, output timing, depth convention, empty/full, simultaneous push/pop, backpressure and memory collision policy. Choose a conservative FIFO design before optimizing. Full and empty use prior occupancy under specified model. Do not equate the local educational interface to all AXI channel requirements.

### Implementation milestones

1. Combinational saturating adder. Independent exhaustive 65,536 pair reference; verify expected output width.
2. Registered or elastic stage. Explain old-state update semantics; check stall stability and simultaneous consume/replace.
3. Depth-16 FIFO with reference deque/scoreboard not duplicating internal pointers. Check ordering across wrap.
4. Integrate datapath. Randomized valid/ready with valid data held on stall; verify each accepted input maps to expected result order.
5. Reset while partially full and full; check defined cancellation and restarting. Inject deliberately wrong arithmetic or pointer logic in a temporary test copy and verify tests report failure.
6. Save deterministic seeds, short failing trace when applicable, waveforms, commands and tool version.

### Acceptance

| Test | Required |
| --- | --- |
| All 65,536 operand pairs | No discrepancy against min(a+b,255) |
| Boundary sums 254,255,256,510 | Saturation correct |
| Stalls of variable duration | Output payload and valid remain stable when required |
| Empty/full, simultaneous accept/pop | Occupancy and flags follow specified policy |
| Wrap with distinct data | Queue order preserved |
| At least 10,000 accepted streamed transactions | Scoreboard matches all observed outputs; check pending queue |
| Reset at partial/full occupancy | Defined flush, no pre-reset record erroneously emitted |
| Negative control | Intentional bug produces nonzero failure or explicit assertion |
| Clean rerun | Same seed produces reproducible result |

Do not count cycles as accepted transactions. Record offered, accepted, delivered, reset-discarded and pending separately. E.g. accepted=delivered+pending+explicit reset discards under a no-other-loss contract. Keep functional assertions separate from target timing claims. If using waveform screenshots, annotate the expected edge and handshake values.

Deliver rtl/, tb/, golden/, commands, test summary, protocol/latency specification and key waveforms. For an optional board stage confirm school device/tool support and borrow approved hardware if possible; synthesize, constrain clocks/I/O, run STA and board tests separately. Do not infer analog metastability, pin voltage or timing closure from RTL simulation. Do not call a synchronous FIFO asynchronous.

Read: [Logic/FPGA](../Logic_Design.md), [AMD synthesis guide](https://docs.amd.com/r/2023.2-English/ug901-vivado-synthesis/Always-Procedures), [AMD CDC guide](https://docs.amd.com/r/2024.1-English/ug949-vivado-design-methodology/Clock-Domain-Crossing), [Verilator installation](https://verilator.org/guide/latest/install.html).

<a id="p8"></a>

## P8 — Rebuildable Embedded Linux image

**Status: planned. Linux build host and QEMU. Advanced/optional. Estimated 30–50 hours.**

### Objective

Integrate the P3 service into a minimal supported Linux image with versioned build config, toolchain/kernel/rootfs provenance and boot/integration evidence. Learn what makes a system rebuildable and how deployment changes differ from application edits.

Tools: Linux build host, Buildroot, QEMU, target-supported defconfig. Evaluate Mac M2 VM RAM/disk first; if exact toolchain requires x86-64, use supported campus/available remote environment rather than assuming native compatibility or purchasing a new machine.

```mermaid
flowchart LR
    CFG["Pinned release, defconfig and external tree"] --> BUILD["Linux build host"]
    BUILD --> K["Kernel and target toolchain"]
    BUILD --> FS["Root filesystem and packages"]
    K --> G["QEMU guest"]
    FS --> G
    G --> APP["P3 service"]
    APP --> T["Host-side integration tests"]
    BUILD --> MAN["Manifest and build logs"]
```

### Inputs/outputs and staged plan

Inputs: chosen Buildroot version/config, verified source hashes, target boot setup, external tree/package recipe, overlay with no private secrets, service start configuration, tests. Outputs: image files locally or permitted artifact storage, manifest/checksums, exact build and boot commands, logs, expected/actual test results. Do not put large generated build/cache trees in public Git.

| Step | Task | Acceptance |
| --- | --- | --- |
| P8.1 | Boot unmodified supported QEMU target | Shell and recorded boot command |
| P8.2 | Configure BR2_EXTERNAL and package recipe | Rebuild without handwritten changes to generated target dir |
| P8.3 | Add P3 service and config | Starts with specified behavior in guest, safe host network test |
| P8.4 | Verify persistence/error policy | Guest reboot/error scenarios tested |
| P8.5 | Clean build directory rebuild and retest | Same defined functionality and recorded toolchain/config |
| P8.6 | License/source provenance and documentation | Manifest, known limits, failure recovery plan |

Bit-for-bit reproducibility requires controlling timestamps, toolchain and other nondeterministic inputs; matching boot behavior and tests is functional rebuildability, not byte-for-byte identity. If checksums differ, investigate documented causes and avoid broad claim. Build time and disk vary by target config; measure actual consumption and check availability before starting.

Optional Pi3B target if specifically supported, validate boot and interfaces separately. A/B update concepts may be modeled with files/config first. Do not modify a critical production system or device bootloader as an initial project.

Read: [Buildroot manual](https://buildroot.org/downloads/manual/manual.html), [QEMU system Arm documentation](https://www.qemu.org/docs/master/system/target-arm.html), [OS/RTOS/Linux](03_Embedded_Software_and_Linux.md), [ESE course listing](https://www.colorado.edu/ecee/academics/graduate-programs/professional-masters/embedded-systems-engineering-and-internet-things).

<a id="p9"></a>

## P9 — Optional wearable motion logger and quality-aware analytics

**Status: planned, optional integration project. Host first; hardware later if appropriate. Advanced. Estimated 35–60 or more hours based on existing completed components.**

### Objective

Integrate measurement validity, timestamps, buffered firmware, deterministic processing, low-energy estimates and resilient communication into one coherent motion-data pipeline. Use synthetic or properly authorized non-sensitive motion data. This is an engineering learning prototype, not a medical, diagnosis, tracking or personal surveillance device.

```mermaid
flowchart LR
    S["Synthetic IMU samples"] --> V["Validate units, time, quality"]
    V --> W["Bounded window / filter"]
    W --> FEAT["Features and simple event baseline"]
    FEAT --> LOG["Event + sample identity"]
    LOG --> OB["Bounded outbox"]
    OB --> DB["Local storage"]
    POW["Modeled power profiles"] -.-> W
    POW -.-> OB
    MET["Test metrics"] -.-> V
    MET -.-> DB
```

### MVP contract and evidence

Sample fields time, seq, acceleration vector in declared unit, angular-velocity vector optional, valid, frame orientation/coordinate convention, quality. A deterministic synthetic scenario changes motion state between stationary and controlled motion; define independent ground truth. First baseline might use feature variance or threshold with explicit windowing, no ML needed. If adding a classifier later, separate training/validation/test datasets and report preprocessing/normalization.

A window is not all history; choose duration, sample rate and capacity. Example assumed 100 Hz, one second window: 100 records; at 12 data bytes/record =1200 bytes raw payload, plus time/quality/metadata and other memory. This is a model budget. State handling of loss, nonuniform interval, warm-up, saturation and stale input.

| Milestone | Evidence required |
| --- | --- |
| P9.1 | Synthetic dataset contract + independent labeled test scenarios |
| P9.2 | Parser/ring/feature unit tests derived from P1 |
| P9.3 | Compare baseline features/filter delays and invalid input |
| P9.4 | Model acquisition/task response and bounded buffer using P2 |
| P9.5 | Offline/outbox replay and duplicate handling using P4 |
| P9.6 | Energy scenarios using P5 with assumptions and sensitivity |
| P9.7 | Controlled end-to-end host integration, final reproducible report |
| P9.8 | Optional target-only extension, actual sensor acquisition and power observations separately labeled |

Evaluate output correctness and failure recovery, event timing, precision/recall or other appropriate defined metrics on independent scenarios, data loss, memory and CPU budget, modeled energy. Include simple baseline. A model trained on synthetic data cannot establish real-user motion recognition accuracy. Human participant data collection may require consent and institutional approval; do not include personally identifying data or infer medical outcomes.

Deliver architecture diagram, documented schema and test criteria, reference model/preprocessing tests, firmware/host build, synthetic fixtures, failure logs, power assumptions, end-to-end demonstration, evidence labels and future work. Use target hardware later only after interface and tools are verified.

Read: [Wearable Systems and Embedded AI](10_Wearable_Systems_and_Embedded_AI.md), [Verification and Reliability](09_Verification_and_Reliability.md), [Graduate Curriculum and Electives](11_Graduate_Curriculum_and_Electives.md).

## 3. Example 12-week progression

Relative study weeks, not a promise to finish by a particular date. Estimates are original rough hours; active classes may alter pace. Focus on one main artifact rather than opening all projects.

| Weeks | Main focus | Evidence to keep |
| --- | --- | --- |
| 1–2 | P1 spec, C core, unit tests | Limiting cases, expected/observed output |
| 3–4 | P1 replay and P2 hand calculation/simulator | Demo and analysis vs simulation |
| 5–6 | P4 localhost normal path, schema | Message and persisted-key query |
| 7–8 | P4 outage, deduplication, stale data | Recovery trace and counters |
| 9 | P5 energy budget | Assumptions and sensitivity |
| 10 | P6 open-loop/calibration or P7 adder | Independent reference checks |
| 11–12 | Polish one flagship project and add missing tests | Build/run instructions, architecture, limitations |

If Linux specialization is the priority, substitute P3 then P8 for the later sequence. If coursework is intense, stretch the schedule. Avoid doing six partial projects with no working, explained artifact. A smaller project with a rigorous reference model, robust tests and reproducibility is often more educational than a sprawling incomplete system.

## 4. Hardware purchasing decision

Use your existing Mac first. P1, P2, P4, P5, P6 and P7 MVPs do not require new hardware. Verify RAM/storage for Linux build VM before configuring it. Raspberry Pi 3B can support selected gateway/Linux user-space projects, but it is not equivalent to a low-power Cortex-M MCU. Later confirm course-specific equipment/toolchain; borrow when available before spending. No current prices, device compatibility, university loan availability or license guarantees are asserted here.

## 5. Final README template for your own project

Use a concise English README; the aim is clear, factual evidence rather than promotional prose. Keep technical terms readable and define abbreviations on first use.

```text
# Project title
One sentence: problem, scope, implementation status.

## Requirements
Inputs, outputs, timing, capacity, invalid behavior, assumptions.

## Architecture
Block diagram and module ownership.

## Setup
OS, compiler/tool versions, dependencies and exact configuration.

## Build and run
Commands that actually work on specified setup.

## Tests
Case IDs, normal/boundary/failure cases and commands.

## Results
Actual results, metrics with units, environment and dates.
Separate reference model, simulation, host and target evidence.

## Known limitations
What has not been measured or is outside model scope.

## Planned extensions
Useful next milestones, explicitly uncompleted.

## References and acknowledgements
Primary sources, reused teaching material and your original changes.
```

Principle: keep at least one example of a fault, reproduced failure, fix and regression test. Avoid uploading keys, private data, course-prohibited solutions or copyrighted materials. For team/course work, follow collaboration and academic-integrity requirements. Demonstrate your own reasoning, implementation and testing; credit reference examples appropriately. Do not claim generated teaching material as work you personally completed.

### A simple results table to fill after doing a project

| Measurement / check | Baseline | New result | How verified | Scope / limitation |
| --- | --- | --- | --- | --- |
| Build | Pending | Pending | Exact command | Target/tool version |
| Correctness | Pending | Pending | Named test / independent reference | Inputs tested |
| Timing | Pending | Pending | Clock/instrument/workload | Host or target |
| Resource / energy | Pending | Pending | Model or measurement | Explicit assumptions |
| Failure handling | Pending | Pending | Fault injection, log | Tested conditions |

No project is marked complete merely because these specifications are written, or because the referenced learning examples already pass. Finish the user's own small milestones, then decide together which planned project to extend.
