# Verification, Reliability and Reproducible Engineering

**How to prove what a firmware system does, and know what has not yet been proven**

[Study guide](README.md) · [C/C++ foundations](../C_Programming_and_Debugging.md) · [Project specifications](Projects.md)

This notebook connects software testing, firmware fault recovery, measurement, and graduate research. Use it alongside every implementation notebook. A functioning demonstration is useful, but it is not the same as evidence that the system meets its requirements.

## 1. From a requirement to evidence

"The sensor average is correct" is not a testable requirement by itself. Define the legal input domain, units, empty data behavior, capacity, overflow policy, timing, and status reporting. A requirement should refer to observable behavior.

```mermaid
flowchart TB
  A["Requirement with acceptance criteria"] --> B["Design: states, interfaces and budgets"]
  B --> C["Implementation"]
  C --> D["Unit tests"]
  D --> E["Integration and system tests"]
  E --> F["Hardware and timing evidence"]
  F --> G["Results and limitations"]
  G -.->|Discrepancy| B
  classDef designStage fill:#DBEAFE,stroke:#2563EB,color:#10223D;
  classDef evidenceStage fill:#DCFCE7,stroke:#15803D,color:#143B24;
  class A,B,C designStage;
  class D,E,F,G evidenceStage;
```

| Term | Meaning | Example |
| --- | --- | --- |
| Verification | Did we build it according to specification? | Check exact average against known data |
| Validation | Is the specification appropriate for the actual need? | Does the selected metric reflect the intended activity? |
| Unit test | Behavior of a small testable module | Statistics calculation |
| Integration test | Contract between components | Driver status forwarded to an application |
| System test | Behavior across complete defined scenarios | Recover after a network outage |
| Regression test | Previously working behavior still works | Re-run a fixed overflow case |
| Fault injection | Introduce a controlled failure | Mock sensor returns timeout |
| Traceability | Link requirement, implementation and evidence | Requirement R-003 mapped to test T-003 |

### Requirements example

| ID | Requirement | Acceptance evidence |
| --- | --- | --- |
| R-01 | Accept 1–32 valid unsigned 16-bit samples | T01, T02, T06 |
| R-02 | Reject count=0 and count>capacity | T03, T04 |
| R-03 | Reject null pointers without accessing them | T05 |
| R-04 | Preserve output on failure | T07 |
| R-05 | Retain newest N samples in order | Rolling window property tests |
| R-06 | Finish each processing operation within its stated deadline on target | Timestamp data on representative workloads |

The last requirement cannot be satisfied by testing the host executable alone. A requirements-to-test matrix reveals untested behaviors and avoids conflating different evidence.

## 2. Design tests from the contract

| ID | Case | Input | Expected result |
| --- | --- | --- | --- |
| T01 | Nominal | 100,104,98,103 | mean 101.25 |
| T02 | Singleton | 100 | mean 100 |
| T03 | Empty | count=0 | Explicit EMPTY or false; no division |
| T04 | Invalid length | count=5, capacity=4 | Reject before accessing array |
| T05 | Null | Null input or output pointer | Failure |
| T06 | Numeric boundary | Max sample × max count | Sufficiently wide total |
| T07 | Failure contract | Valid call, then invalid call | Output remains as specified |

Read and run the [host_stats_lab.c](examples/host_stats_lab.c) reference from the root:

```sh
cc -std=c17 -Wall -Wextra -Wpedantic -Werror -g -O0 ESE_Core/examples/host_stats_lab.c -o /tmp/host_stats_lab
/tmp/host_stats_lab
cc -std=c17 -Wall -Wextra -Wpedantic -Werror -O2 -DNDEBUG ESE_Core/examples/host_stats_lab.c -o /tmp/host_stats_release
/tmp/host_stats_release
```

The reference returns a nonzero exit code on failure. Use this to make CI and local test runners observe errors. Distinguish an internal debug assertion from an always-executed test. If assert is disabled by NDEBUG, expressions inside it may not execute. A program that performs all tests only inside assert and then prints PASS can give false confidence.

A repaired example in [firmware_core.c](examples/firmware_core.c) uses a CHECK macro that always evaluates the expression. Verify the negative test harness deliberately:

```sh
cc -std=c11 -Wall -Wextra -Werror -O0 ESE_Core/examples/firmware_core.c -o /tmp/firmware_debug
/tmp/firmware_debug
cc -std=c11 -Wall -Wextra -Werror -O2 -DNDEBUG ESE_Core/examples/firmware_core.c -o /tmp/firmware_release
/tmp/firmware_release
cc -std=c11 -Wall -Wextra -Werror -O2 -DNDEBUG -DDELIBERATE_TEST_FAILURE ESE_Core/examples/firmware_core.c -o /tmp/firmware_failure
/tmp/firmware_failure
echo $?
```

The first two runs should print PASS. The deliberate negative build should print FAIL, return 1, and not print PASS. These three cases were verified on a host using GCC 14.2 during this English revision. The third run is intentionally failing; it is not a firmware fault.

### Why independent references matter

When the test computes the exact same complicated formula as the implementation, both can share the same incorrect assumption. Use manually calculated results, simple reference algorithms, known calibration input, or a different implementation. Record units as well as numbers.

A test suite should fail when the implementation is deliberately made incorrect. This is a useful small mutation experiment: introduce one intentional off-by-one error in a local test copy and run the suite. Restore the implementation immediately after confirming the failure. If all tests still pass, examine the gap.

## 3. Boundary, equivalence-class and property testing

Equivalence classes group inputs expected to behave similarly. Boundary testing exercises values adjacent to a decision boundary. For a count from 1 through 32, good values include 0,1,2,31,32,33. If input is signed, include negatives. Test the parse/validation boundary before conversion to unsigned.

| Module | Example invariant or property |
| --- | --- |
| Rolling buffer | 0 <= count <= capacity, correct logical order |
| Moving average | For finite bounded values, mean is in [min,max], subject to floating-point tolerance |
| Queue | Accepted and processed event IDs are not duplicated in the defined contract; lost events are accounted for |
| State machine | Only specified transitions occur |
| Serialization | Decoding a valid encoded record restores its fields; invalid lengths are rejected |
| Retry logic | Attempts never exceed configured bound for a single event |

**Worked rolling-window test.** For capacity 3 and count-based overwrite, push 8,12,15,9. Logical order becomes 12,15,9, not the physical order 9,12,15. Test empty, exactly full, wraparound, repeated overwrites, and invalid samples. A FIFO with one reserved slot uses a different effective capacity.

### Model-based comparison

Use a simple list reference that retains the latest N values and rescans them to compute sum. Compare the optimized implementation after every operation. Generate sequences with a deterministic seed and preserve failing inputs, the seed, initial state, first failing step, expected output, and actual output.

```python
from collections import deque
from itertools import product

def oracle(seq, capacity):
    result = []
    q = deque(maxlen=capacity)
    for x in seq:
        q.append(x)
        result.append((len(q), sum(q)))
    return result

def running_model(seq, capacity):
    slots = [0] * capacity
    i = count = total = 0
    result = []
    for x in seq:
        if count == capacity:
            total -= slots[i]
        else:
            count += 1
        slots[i] = x
        total += x
        i = (i + 1) % capacity
        result.append((count, total))
    return result

cases = 0
for cap in range(1, 5):
    for n in range(7):
        for seq in product((-2, 0, 3), repeat=n):
            if oracle(seq, cap) != running_model(seq, cap):
                raise RuntimeError((cap, seq))
            cases += 1
print(f"PASS: {cases} sequence/capacity pairs")
```

Expected pairs: 4 × (1+3+9+27+81+243+729) = 4372. This finite exhaustive model check supports only these capacities and input sequences; it does not prove the full C implementation or concurrent behavior. Generalize by checking your real C implementation via a test interface, including rejected values and fixed-width arithmetic.

### 3.1 Testing combinations without testing every configuration

A test may pass for every option individually yet fail when options interact. **Combinatorial testing** selects complete configurations that collectively exercise specified combinations of factor values. A factor is a setting or input characteristic; a level is one of its chosen values. **Pairwise (2-way) coverage** means every feasible assignment to each pair of factors occurs in at least one test. See [NIST SP 800-142, Practical Combinatorial Testing](https://csrc.nist.gov/pubs/sp/800/142/final) and [NIST's testing guidance](https://csrc.nist.gov/projects/automated-combinatorial-testing-for-software/software-testing-methodology/dos-and-don-ts-of-testing). This is input-space coverage, not proof of correct behavior or code coverage.

**Teaching fixture:** a fictional wearable export queue supports USB (A=0) or BLE (A=1), retries disabled/enabled (B=0/1), and a queue with space/full (C=0/1). Initially assume all eight configurations are feasible. Every attempted enqueue with space must add exactly one record and report acceptance; with a full queue it must return FULL, preserve queued records and not silently overwrite them. Check the result, queue contents and count against that contract in every row; transmission and later retry behavior need their own tests.

| Test | A: transport | B: retry | C: queue full | Expected enqueue |
| --- | --- | --- | --- | --- |
| 000 | USB | Off | No | Accept |
| 011 | USB | On | Yes | FULL, unchanged |
| 101 | BLE | Off | Yes | FULL, unchanged |
| 110 | BLE | On | No | Accept |

There are three factor pairs (AB, AC, BC), each with four possible binary assignments: 12 distinct pair obligations. Read down each pair of columns: every pair contains 00, 01, 10 and 11. These four tests cover 12/12 pairs, but only 4/8 complete configurations. Testing 000 plus each single setting changed (100,010,001) covers only 9/12 pairs: all three pairs lack 11.

**A bug that escapes:** suppose a hypothetical faulty queue overwrites the oldest record only when BLE, retry enabled and queue full are all true (111). The table never exercises 111. All four tests could pass while that bug remains. Add an explicit risk-based 111 case; use 3-way coverage or exhaustive enumeration of this tiny model when appropriate. Pair coverage alone cannot establish that all faults involving two factors are observed either: the chosen representative values, execution path, test oracle and observable effects matter.

**Constraints change the denominator.** Suppose a different target does not support USB with retries enabled (A=0 and B=1). Only six configurations are feasible for its *supported-operation* contract, and AB=01 cannot appear. The feasible pair universe now has 11 obligations. Deleting row 011 from the original suite leaves 9/11 covered: AC=01 and BC=11 are missing. Add 001 and 111 to restore 11/11; this five-row suite is sufficient, not a claim of minimality. Derive feasible tuples from complete configurations satisfying the constraints, not from a list of individually possible factor values. If a caller can request the unsupported configuration, test its rejection separately; a constraint on supported operation is not permission to ignore malformed inputs. [NIST ACTS user guide 3.2](https://csrc.nist.gov/csrc/media/Projects/automated-combinatorial-testing-for-software/documents/acts_user_guide_3.2.pdf) describes constrained and variable-strength test generation.

**Independent practice:** enumerate all eight configurations on paper, then write a host checker that collects distinct (factor index, value) pairs of assignments for each test row. Use separately nested loops over factor pairs and levels as a reference; report uncovered tuples rather than just the number of rows. Delete a row, add a duplicate, apply the USB constraint, and confirm exactly which obligations are lost or recovered. Inject the fictional 111-only overwrite into a test model and verify the four-row suite misses it while the added 111 test catches it. For a real firmware project, select levels from requirements (including boundary values), document unsupported versus invalid cases, record concrete initial state and expected outputs, and separately test event sequences, resets, real timing and resource limits. Save the factor model, constraints, test matrix and actual outcomes. A 100% 2-way result is an exact statement about this chosen finite input model, not a field reliability estimate.

## 4. Layered testing: host, simulation, hardware and field

```mermaid
flowchart BT
  A["Many fast host unit tests"] --> B["Integration and simulation"]
  B --> C["Hardware-in-the-loop"]
  C --> D["System and field testing"]
  classDef hostStage fill:#DBEAFE,stroke:#2563EB,color:#10223D;
  classDef middleStage fill:#DCFCE7,stroke:#15803D,color:#143B24;
  classDef hardwareStage fill:#FEF3C7,stroke:#B45309,color:#452B12;
  class A hostStage;
  class B middleStage;
  class C,D hardwareStage;
```

| Layer | Can reveal | Does not guarantee |
| --- | --- | --- |
| Host test | Arithmetic, input boundaries, protocol parsing, some memory errors | Physical MCU timing or peripheral behavior |
| Mock/simulator | State transitions, injected errors, interface ordering | Signal integrity or target limitations |
| RTL simulation | Logic behavior in simulation | Post-route timing or physical metastability rate |
| Hardware-in-the-loop (HIL) | Board response to controlled stimuli | Every environment and input |
| Field test | Actual usage behavior | All rare or future failures |

A mock replaces a component with controllable behavior. A fake may have a simplified working implementation. An emulator models a target platform. Choose the simplest layer capable of revealing the failure you care about. The names do not guarantee test fidelity: document what has been modeled.

Zephyr Ztest offers test suites and assertions; Twister can exercise different configured platforms. First write a clean C function and independent tests, then adopt the relevant framework instead of learning the entire SDK before implementing anything.

### Example: driver fault simulation

Define an acquisition result as either a valid sample or an explicit timeout/invalid-data status. Feed a mock driver a series of success, timeout, timeout, success. A policy that permits two bounded retries should not spin forever. Verify retry count, that no failed reading is passed to the statistics routine, and that a later success can restore normal operation. On a board, verify actual timeout behavior using documented safe stimuli and instrumentation.

## 5. Fault handling and recovery

| Failure | Design option | Evidence |
| --- | --- | --- |
| Sensor timeout | Bounded retry and explicit status | One/three consecutive mocked failures |
| Queue full | Declared loss or backpressure policy | Dropped count and sequence continuity |
| Clock drift | Timestamp and synchronization policy | Interval distribution and offset |
| Watchdog reset | Recover state and report reset cause | Controlled board test; avoid masking bugs |
| Access or communication failure | Recoverable safe state | No deadlock or infinite retry |
| Interrupted device update | Authenticity checks, recovery and authorized fallback | Controlled board, backup and safe power setup |

Failure Modes and Effects Analysis (FMEA) connects failure, effect, detection, mitigation and evidence. A small illustrative table:

| Failure mode | Effect | Detection | Mitigation | Test |
| --- | --- | --- | --- | --- |
| ADC ready flag never arrives | No new data | Timeout | Bounded retry and error status | Fake ADC timeout |
| Buffer overwritten | Samples lost | Overflow counter and sequence gap | Explicit oldest-drop policy | Wraparound and sequence tests |
| Counter approaches max | Incorrect values or undefined operation | Range pre-check | Adequate width or specified modular behavior | Maximum-boundary case |
| Corrupted saved configuration | Invalid startup parameters | Version and integrity checks | Restore defined safe defaults | Invalid stored record |

This is an engineering teaching template, not evidence of regulatory, medical-device, or functional-safety compliance. Product safety requirements depend on application and standards.

### Quantify bounded retry behavior

A retry scheme starts with a 10 ms wait, doubles up to a 40 ms cap, and permits three waits. Assuming no additional execution or queue delay, the total wait is 10+20+40=70 ms. If a user-facing deadline is 50 ms, this retry plan cannot meet it in the failure case. Either use a shorter policy, asynchronous reporting, or a different failure requirement. Include the initial attempt and processing overhead in a complete analysis.

### Worked V5a: a retry limit is not an end-to-end deadline

Imagine a simulated driver reading a stable configuration ID. The operation is safe to repeat if it returns an explicitly retryable status; reading a destructive FIFO, or an operation with an uncertain side effect, needs a different recovery policy. A malformed request is terminal, not a reason to retry. See [AWS Well-Architected REL05-BP03](https://docs.aws.amazon.com/wellarchitected/latest/framework/rel05-bp03.html) for retry classification and limits. The example below is an original firmware timing contract, not a cloud API specification.

The caller needs a final success or explicit failure report by 50 ms after the request was released. Each started attempt, including timeout and cancellation/cleanup, has a verified-for-the-model upper bound A=8 ms. Permit at most three retries (four attempts including the first). The nominal waits before retries are 10, 20, 40 ms. Assume each wait can overshoot by at most J=2 ms due to scheduling, and reserve R=3 ms after the final attempt or decision to prepare/deliver the report. Assume any other dispatch and decision costs are already included in those bounds. Measure these assumptions separately on a real target.

Let elapsed be the time since request release measured against a monotonic clock. The initial attempt is allowed only if at least A+R remains before the deadline. After a retryable result, proceed only if another retry is permitted and the remaining time is at least next wait + J + A + R. Use inclusive equality for the defined inclusive deadline. Recheck elapsed time after waking and before starting an attempt. If actual timing exceeds an assumed bound, stop and report a timing fault (and mark a deadline miss if the report is late); do not assume cancellation or the report can always finish by the deadline after an unbounded delay. If no attempt fits, return an explicit budget-exhausted status; if the count limit is exhausted, return retry-exhausted. The initial attempt may fail terminally or succeed without waiting.

| Event | Elapsed (ms) | Remaining before deadline (ms) | Decision |
| --- | ---: | ---: | --- |
| Initial attempt starts | 0 | 50 | 8+3 fits |
| First retryable result | 6 | 44 | 10+2+8+3=23 fits |
| First wait ends (no overshoot) | 16 | 34 | 8+3 fits; start attempt 2 |
| Second retryable result | 21 | 29 | 20+2+8+3=33 does not fit |
| Report | ≤24 | ≥26 | Stop; two attempts started |

A fast trace may allow more attempts: if attempt 1 ends at 2 ms and attempt 2 takes 2 ms after the 10 ms wait, the elapsed time is 14 ms. Now 20+2+8+3=33 fits in the remaining 36 ms, so a third attempt can start after the next wait, provided the time check on waking passes. With no overshoot, it starts at 34 ms, can finish by 42 ms and report by 45 ms. A fourth attempt cannot fit the full next wait in this trace. Never decide only from the maximum retry count or restart a fresh 50 ms timeout on every attempt. A timeout per attempt bounds part of the operation; a **deadline** bounds its entire allowed elapsed time. [FreeRTOS xTaskCheckForTimeOut](https://www.freertos.org/media/2018/FreeRTOS_Reference_Manual_V10.0.0.pdf) illustrates preserving a timeout budget across repeated waits; [gRPC's deadline guide](https://grpc.io/docs/guides/deadlines/) explains deducting elapsed time when propagating a deadline. Neither source removes the need to bound scheduling and report costs in this model.

**Independent exercise:** Set the deadline to 31 ms. Attempt 1 takes 8 ms and fails with retryable status; the 10 ms wait overshoots by 2 ms. Can attempt 2 start if its maximum duration is 8 ms? Compute the latest final report time. Then test a one-millisecond smaller deadline, a success on the very first call, a terminal failure, maximum retry count zero, and a wait whose actual overshoot exceeds the assumed bound. Build a fake-clock harness that advances according to a scripted sequence, checks started attempts, terminal status, actual report time and deadline misses, and compares each decision with an independent cumulative-time table. Include a deliberate bug that reserves only the nominal wait without the next attempt/report costs. In this example the work is safe to retry; never treat a timeout alone as proof the previous operation had no effect.

<details><summary>Check the deadline boundary</summary>

With 31 ms, after attempt 1 the remaining time is 23 ms, exactly 10+2+8+3. The second attempt starts at 20, can end at 28 and report by 31. With 30 ms the admission check rejects the second attempt, even though a faster attempt could sometimes fit. The policy is conservative because the contract budgets the maximum, not an optimistic typical duration. If the scheduler wakes after the deadline, no subsequent attempt can restore the lost time; report and measure the miss.

</details>

For C implementation, validate nonnegative duration bounds and compare each cost against remaining time before subtraction, or use checked/wider arithmetic when summing costs; do not let a wrapped integer make an over-budget operation appear cheap. Use the rollover-safe time contract appropriate to the actual timer, not wall-clock time. If another layer retries internally, include those attempts in the end-to-end bound, or choose a single layer to own the retry policy. Multiple clients may also need bounded randomized waits to avoid repeated synchronized contention. Verify measured upper bounds, queueing, scheduler latency and cancellation on the actual target before claiming any real deadline guarantee. A fake-clock result establishes only the modeled policy.

## 6. Timing, energy and measurement methodology

Before testing, record firmware revision, board revision, compiler and flags, clocks, input, supply voltage, temperature/load conditions, sample count, and instrument settings. Preserve raw logs and the analysis script. Use a GPIO marker or appropriate trace facility when measuring on hardware; account for marker overhead, instrument resolution, electrical compatibility and safe grounding. Host elapsed time is not MCU latency.

| Metric | Report |
| --- | --- |
| Latency | Event definition, min/median/p99/max, workload |
| Jitter | Deviation from a defined expected release/interval, clock source |
| Deadline misses | Number of misses / total and deadline definition |
| Current/energy | Rail, voltage, active/sleep/transient, sampling and integration method |
| Flash/RAM | Linker map, target, configuration; separately analyze peak stack |
| Accuracy | Data distribution, baseline, metric and independent test split |

**Worked case.** For five sample latencies in ms [1,2,2,3,12], mean=4, median=2, maximum=12. A deadline of 5 ms is violated once: 20% in this five-sample experiment. Do not claim a 20% population failure rate from such a tiny dataset. A p99 estimate from limited samples may be misleading; disclose the percentile method and sample count.

### 6.1 Zero failures does not mean zero risk

Suppose you are validating whether a wearable logger misses a 5 ms processing deadline. Define a trial before measuring: one scheduled acquisition and its processing result, under a specified workload, within the stated deadline. If a scheduled acquisition produces no record, account for that failure instead of removing it from the denominator. An invalid timing measurement is a separate test-quality problem; report it and state how it was handled.

**Observed rate versus underlying probability.** Zero missed deadlines among 100 trials means the observed miss fraction is 0/100. It is compatible with a small but nonzero underlying probability of failure. If the trials are independent, identically distributed Bernoulli trials (each has two outcomes, the same fixed failure probability p, and does not affect the next), the probability of observing no failures is

$P(X=0\mid p)=(1-p)^n.$

For a fixed number of trials n > 0 and zero observed failures, invert this probability at a one-sided significance level alpha. In a 95% one-sided confidence procedure, alpha = 0.05:

$p_{\mathrm{upper}}=1-\alpha^{1/n},\qquad p_{\mathrm{upper}}\approx\frac{3}{n}\quad(95\%,\ n\text{ large}).$

The approximation follows from -ln(0.05) being close to 3. A frequentist confidence bound is a procedure with a specified long-run coverage under its model, not a 95% posterior probability that this particular device's fixed unknown p lies below the computed value. For exact binomial limits and the model, see [NIST Technical Note 2119, Estimating Instrument Performance](https://nvlpubs.nist.gov/nistpubs/TechnicalNotes/NIST.TN.2119.pdf) and [NIST Dataplot exact binomial confidence limits](https://www.itl.nist.gov/div898/software/dataplot/refman2/auxillar/exacbici.htm). The equation here is the special zero-failure case, not a formula for nonzero failures.

| Independent trials with zero failures | Observed fraction | Exact 95% one-sided upper bound |
| ---: | ---: | ---: |
| 10 | 0/10 | 25.8866% |
| 100 | 0/100 | 2.9513% |
| 1,000 | 0/1,000 | 0.2991% |
| 2,995 | 0/2,995 | 0.09997% |

**Design the experiment before collecting data.** For a hypothetical requirement p <= 0.001 (0.1% miss probability), plan a fixed sample size such that the bound would be at most 0.001 if no failures occur:

$n_{\min}=\left\lceil\frac{\ln(0.05)}{\ln(1-0.001)}\right\rceil=2995.$

At n=2,994 and p=0.001, the probability of zero failures is about 0.0500117, just above 0.05. At n=2,995 it is about 0.0499617. This checks both the chosen n and that one fewer trial does not meet the criterion. If failures occur, use an appropriate general one-sided binomial method or the predeclared acceptance rule; do not keep testing, discarding failures or changing the sample size until a desired answer appears.

| Type of evidence | Justified conclusion |
| --- | --- |
| 4,372 deterministic sequence/capacity cases in Section 3 | Agreement for the enumerated model cases; **not** a random sample of field use |
| 1,000 repeated runs of an identical input/board state | Repeatability in that setup; independence/representativeness not established |
| 2,995 genuinely independent representative trials, zero misses | Hypothetical 95% upper bound of 0.09997% under the stated binomial model |
| Long continuous trace with correlated failures | Report raw misses, run lengths and context; independent-trial bound may be inappropriate |

In embedded work, samples within one run share power levels, temperature, interrupt bursts, data patterns and device state. Some failures cluster. Define meaningful independent experimental units, such as independently initialized runs with representative workloads where suitable. If the unit is a run, its failure probability is per run, not per sample. Do not turn many correlated records from one session into thousands of independent devices or sessions. A field reliability claim also needs representative conditions and device variability. A deterministic deadline or WCET guarantee requires separate reasoning and target evidence; a statistical bound does not replace it.

**Independent practice:** derive the bound for 50 zero-failure trials (about 5.8155%). Compute the minimum fixed n for 1% at 95% (299), then check n-1 and n by evaluating the zero-failure probabilities. Implement the arithmetic in a host script using numerically stable logarithm/exponential differences for large n; reject n <= 0 and invalid alpha. Check the closed-form answer with a simple bisection search on (1-p)^n. Next design a workload matrix with normal load, queue saturation, startup and recovery; report each stratum separately if the probability model differs. If tempted to use deterministic unit-test counts as independent failure data, return to the layered testing table in Section 4. Save the trial definition, failure criterion, denominator, assumptions, raw event log, and exact analysis version. Use real observed counts only when you have run the experiment.

### 6.2 Energy and performance trade-offs

**Energy example.** Constant 3.3 V and 2 mA for 10 s consumes 3.3 × 0.002 × 10=0.066 J under the assumed rail conditions. Real energy is the integral of voltage times current over time. A regulator and battery change the relationship between load-side energy and battery-side energy; record where measurement occurred.

For algorithm A mean 10 ms, algorithm B mean 8 ms with maximum 40 ms, deadline 20 ms, B cannot automatically be considered preferable. Compare the full latency distribution, deadline miss count, input distribution, and evidence about worst-case execution time. For a wearable algorithm include accuracy, per-inference energy, RAM, and response latency. An observed maximum or percentile is not a formal WCET bound.

Separate **estimated**, **simulated**, and **measured** values in reports. Never replace a measurement with a theoretical number without labeling the difference.

### 6.3 Measuring a periodic workload without hiding the backlog

If a sensor produces data every 10 ms, its next sample does not normally wait for your firmware to finish the previous calculation. A benchmark that sends a new request only when the previous one finishes (**closed-loop load**) can therefore understate delays in a fixed-rate input stream (**open-loop load**). In particular, a stall can prevent the benchmark from generating or measuring the very operations that would have waited during that stall. This measurement bias is called **coordinated omission**. The [HdrHistogram project's documentation](https://github.com/HdrHistogram/HdrHistogram/blob/master/README.md) discusses this issue and corrections under a known expected interval; a correction based on an assumed workload is not a replacement for recording the actual schedule.

**Original teaching model.** Six jobs arrive at fixed releases 0,10,20,30,40,50 ms. A single non-preemptive FIFO worker is initially idle; the service durations are [35,2,2,2,2,2] ms. Assume unlimited waiting space for this small trace, no other overhead and one result per job. A job meets its 10 ms response deadline if completion minus release is at most 10 ms. For each row, start=max(release, previous completion), completion=start+service.

| Job | Release (ms) | Start (ms) | Completion (ms) | Queue wait (ms) | Response (ms) | Deadline |
| ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 0 | 0 | 0 | 35 | 0 | 35 | Miss |
| 1 | 10 | 35 | 37 | 25 | 27 | Miss |
| 2 | 20 | 37 | 39 | 17 | 19 | Miss |
| 3 | 30 | 39 | 41 | 9 | 11 | Miss |
| 4 | 40 | 41 | 43 | 1 | 3 | Meet |
| 5 | 50 | 50 | 52 | 0 | 2 | Meet |

Timing only each worker's computation yields [35,2,2,2,2,2] ms and says one of six jobs exceeded 10 ms. The actual response times show four misses of six. A closed-loop generator that waits for completion before issuing the next job also observes no queue wait in this model, but it did not deliver the specified periodic workload. Service time and response time are distinct measurements; the former is useful for optimization, not a substitute for the latter.

For illustration, define the empirical nearest-rank percentile as the ordered observation at one-based rank ceil(pN), for 0<p<=1 and N>0. The sorted response times are [2,3,11,19,27,35]; p50=11 ms by this convention and p99=35 ms. Other percentile estimators may interpolate, and six observations give little information about rare tail events. The [NIST handbook on percentiles](https://www.itl.nist.gov/div898/handbook/prc/section2/prc262.htm) discusses alternative estimation methods; the nearest-rank convention here is the explicitly chosen empirical definition.

**Real firmware measurement contract.** Store an expected sequence ID and release timestamp, start timestamp, completion timestamp and terminal status. Use a clock with known resolution and wrap behavior. Account separately for schedule lateness, lost/dropped jobs, timeouts, unfinished jobs and instrumentation loss. An expected job dropped by a full queue is not a fast zero-latency completion. Under a requirement that every scheduled job produce a result by its deadline, count dropped jobs and verified deadline expirations as misses; report unknown records separately when evidence is insufficient. Report latency percentiles on actual completed records with their denominator, alongside the full expected-job outcome counts. If the device intentionally coalesces jobs or changes its sample rate, define a different requirement rather than silently removing those expected arrivals. Timer-driven Linux latency tools such as [timerlat](https://docs.kernel.org/5.18/trace/timerlat-tracer.html) measure wakeup relative to the intended timer expiration; this is a distinct metric from end-to-end wearable processing.

**Independent practice.** Keep the same releases/deadline and change service times to [2,2,25,2,2,2]. Build a small host model using two approaches: recurrence and a per-tick FIFO simulation. Compare all timestamps, queue waits, deadlines and the outcome ledger after each job. Exercise an exactly-on-deadline completion, an initially empty stream, repeated long jobs, bounded queue overflow and a missing trace record, with clearly specified behavior for each extension. Check actual target behavior separately.

<details><summary>Worked answer</summary>

The completion times are [2,12,45,47,49,52] ms; response times are [2,2,25,17,9,2] ms. Jobs 2 and 3 miss the deadline. A measurement starting at worker dispatch instead of release would miss the queued delay in job 3 and count only one long service. No simulated result demonstrates a physical MCU's actual latency or field reliability.

</details>

## 7. Reproducibility and graduate research

Read a paper and summarize in five points:

1. What problem and setting motivate the work?
2. What method and baseline are compared, under which constraints?
3. What inputs/datasets and metrics are used?
4. What quantitative result supports the main claim?
5. What settings, cases or limitations are not covered?

Recompute a small result or reproduce a limited experiment. If numbers differ, record version, parameters, dataset, platform and uncertainty rather than manufacturing agreement. Cite bibliographic metadata and source links. Public access does not mean complete redistribution is permitted.

### Study report template

```text
Question:
Hypothesis:
Baseline and experiment:
Inputs, units and exclusions:
Environment, toolchain and commit:
Metric and sample count:
Results and raw data location:
Failure cases:
Limitations and threats to validity:
Reproduction command:
```

For a sound comparison, keep the input set fixed, vary one factor at a time, and repeat where nondeterminism matters. Do not tune on a test set and then call it independent evidence. Record the reason for any excluded run before interpreting the outcome.

### From research to portfolio language

Use terms that correspond to the evidence:

| Evidence | Honest wording |
| --- | --- |
| Requirements only | Designed / proposed |
| Functional host implementation | Implemented and tested on host |
| Simulated target behavior | Verified in the stated simulation |
| Physical measurements | Measured on board revision X under conditions Y |
| Published independent work | Reproduced the stated subset, with limitations |

For any test report, describe normal, empty, maximum-length, and rejected inputs with the actual results. Explain what remains untested and what evidence you would collect next.

## 8. Practice

1. Why does a test suite with a shared mistaken formula not establish correctness?
2. An API returns false for count=0. What else should be checked?
3. Can a host sanitizer pass prove the firmware is memory-safe?
4. A 99th percentile latency of 1 ms is measured. Does this prove all deadlines longer than 1 ms are met?
5. In the ring model, how many sequence/capacity pairs were examined, and what does that number not establish?
6. A retry policy with three 10,20,40 ms waits has a 50 ms deadline. What should be changed?
7. What metadata is needed to reproduce an energy result?

<details><summary>Answers</summary>

1. Both could make the same error; compare an independent oracle.
2. No invalid array access or divide-by-zero, the documented output contract, and a valid zero-valued measurement being distinct from no data.
3. No. It covers supported error classes for executed paths on that environment.
4. No. Percentiles do not bound the tail or prove WCET.
5. 4372 pairs. It checks a finite mathematical model; not arbitrary inputs, C overflow, concurrency or hardware.
6. Revise the bounded timing policy or specify asynchronous failure handling; include processing overhead.
7. Board, firmware revision, supply rail and voltage, instrument settings, workload, duration, clocks, environment and raw data/analysis procedure.

</details>

## 9. Primary sources and verification status

- [Clang AddressSanitizer](https://clang.llvm.org/docs/AddressSanitizer.html) and [UndefinedBehaviorSanitizer](https://clang.llvm.org/docs/UndefinedBehaviorSanitizer.html): supported classes of errors and limitations.
- [CMake Testing and CTest](https://cmake.org/cmake/help/latest/guide/tutorial/Testing%20and%20CTest.html): test executable exit status in build workflows.
- [Zephyr Ztest](https://docs.zephyrproject.org/latest/develop/test/ztest.html) and [Twister](https://docs.zephyrproject.org/latest/develop/test/twister.html): version-matched embedded testing infrastructure.
- [NISTIR 8259A](https://csrc.nist.gov/pubs/ir/8259/a/final): foundational IoT security capabilities; not a compliance certificate.
- [AMD UG949 clock domain crossing](https://docs.amd.com/r/2024.1-English/ug949-vivado-design-methodology/Clock-Domain-Crossing): distinguish CDC design and implementation from simulation.
- [ACM Artifact Review and Badging](https://www.acm.org/publications/policies/artifact-review-and-badging-current): terminology and research artifact practice.

Original explanatory examples. Previously verified: C17 host statistics in GCC 14.2 debug and optimized builds. During the English revision, the firmware FIFO/decode/overflow test was fixed and verified in debug and optimized NDEBUG modes, including a deliberate failure run. RTOS, physical HIL, target timing and power measurements remain future experiments.
