# Technical English: Embedded Systems, Firmware and Research

**144 high-value terms and expressions for advanced English learners** · Definitions and original examples in English · Designed for graduate coursework, engineering documentation, lab work and collaboration.

This notebook complements, rather than replaces, the technical workbooks. It assumes a solid English foundation and concentrates on specialized engineering vocabulary and natural academic/workplace collocations. General CEFR labels are not reliable classifications of highly technical terms; the language is broadly upper-intermediate through advanced (B2–C2) with discipline-specific terminology. No mock interviews or scripted interview answers are included.

[Study roadmap](README.md) | [Core embedded guide](ESE_Core/README.md) | [Portfolio specifications](ESE_Core/Projects.md)

## How to study

- Learn approximately 8–12 entries in one session. Cover the meaning, read the example out loud, then use the expression in a sentence about your own project.
- Review again after one day, one week and one month. Focus on distinctions such as latency versus throughput, accuracy versus repeatability, and verification versus validation.
- In class or lab, collect one authentic usage from a datasheet, lecture, source-code comment or paper; paraphrase and add context. Do not memorize an expression without understanding its underlying technical meaning.
- Prefer precise concrete details over fancy words. If you can point to an observed test, an actual tool/setting, a numerical result and its assumption, your technical English becomes much stronger.

## Contents

1. [Firmware and systems programming](#english-01)
2. [Toolchains, debugging and computer architecture](#english-02)
3. [RTOS, scheduling and concurrency](#english-03)
4. [Sensors, analog electronics and signal processing](#english-04)
5. [Peripherals, device communication and data integrity](#english-05)
6. [Power, hardware bring-up and physical design](#english-06)
7. [Digital design, FPGA and verification timing](#english-07)
8. [Connectivity, embedded security and data pipelines](#english-08)
9. [Validation, reliability and failure analysis](#english-09)
10. [Research, measurement and academic writing](#english-10)
11. [Design reviews, requirements and technical decisions](#english-11)
12. [Engineering collaboration, issue reports and project updates](#english-12)

<a id="english-01"></a>

## 1. Firmware and systems programming

Words used when discussing C/C++ memory, interfaces and control flow. Learn the term with its usual verb or noun partner; do not translate it as an isolated dictionary entry.

| Term / expression | Plain-English meaning | Natural engineering use | Usage distinction |
| --- | --- | --- | --- |
| 001. **object lifetime** | Interval during which an object exists and can be accessed according to language rules. | The pointer outlives the object it refers to, so the callback has a lifetime bug. | lifetime is not merely scope; a name can go out of scope while dynamic storage still exists. |
| 002. **dangling pointer** | A pointer value that no longer designates a live object that can be validly accessed. | We eliminated a dangling pointer by transferring ownership of the buffer. | Use dangling for lifetime errors, not every null or invalid pointer. |
| 003. **aliasing constraint** | Rule or assumption limiting how different references may access the same object. | The optimization relies on aliasing constraints that our original cast violates. | Aliasing can be legal; strict-aliasing violations are not equivalent to all shared references. |
| 004. **integer promotion** | A language-defined conversion of certain smaller integer types before arithmetic or other operations. | Integer promotions changed the effective width of the bitwise complement. | Distinguish integer promotion from a deliberate cast or sign extension. |
| 005. **undefined behavior** | Execution situation for which the language specification imposes no prescribed behavior. | The optimized build exposed undefined behavior in the signed accumulator. | Do not describe this as merely an unspecified result or guaranteed wraparound. |
| 006. **implementation-defined behavior** | Behavior the standard permits an implementation to choose and requires it to document. | Check the toolchain's implementation-defined behavior before relying on the signed representation detail. | Different from undefined and from unspecified behavior. |
| 007. **ownership transfer** | An explicit change in responsibility for the lifetime or exclusive use of a resource. | The callback transfers ownership of the completed buffer to the worker. | State who may free, reuse or modify the resource. |
| 008. **invariant-preserving update** | A state change that keeps a defined correctness property true. | We use an invariant-preserving update so the ring count never exceeds capacity. | Name the invariant instead of saying the update is safe. |
| 009. **bounds-checked access** | Access preceded by a valid range check under the relevant storage contract. | Every variable-length field uses bounds-checked access before decoding. | Check arithmetic overflow and actual storage extent, not just the final index. |
| 010. **sentinel value** | A distinguished value indicating a condition rather than normal data. | The interface replaces a potentially valid integer sentinel value with a separate status result. | Do not pick a sentinel that can also be a valid sample. |
| 011. **short-circuit evaluation** | Evaluation rule that skips a later logical operand when the result is already determined. | Short-circuit evaluation prevents dereferencing the pointer after a failed null check. | Applies to specific language operators, not arbitrary expression evaluation order. |
| 012. **fail-fast validation** | Rejecting invalid state or input at a well-defined early boundary rather than continuing with it. | Fail-fast validation rejects an oversized frame before allocating its payload. | Fail-fast does not mean crashing a system unnecessarily; decide recovery policy. |

<a id="english-02"></a>

## 2. Toolchains, debugging and computer architecture

Terms for explaining how code becomes firmware and how performance evidence is gathered.

| Term / expression | Plain-English meaning | Natural engineering use | Usage distinction |
| --- | --- | --- | --- |
| 013. **linker map** | Report describing placed sections and symbols in a linked image. | The linker map attributes the unexpected SRAM usage to a static lookup table. | A linker map does not by itself reveal worst-case runtime stack depth. |
| 014. **relocation entry** | Object-file information used to adjust an address/reference when final placement is determined. | The unresolved relocation entry points to a symbol supplied by another module. | A relocation is not necessarily an error; it is normal during linking. |
| 015. **symbol resolution** | Matching references to definitions of symbols during linking or related processing. | The build fails at symbol resolution because the driver object is missing. | A compile error occurs before this stage; a link error can involve undefined references. |
| 016. **cross-compilation** | Building code intended for a target different from the machine running the compiler. | We use cross-compilation to generate the Cortex-M image from a Mac. | A cross-compiled binary does not necessarily execute on the host. |
| 017. **debug information** | Metadata mapping program locations and types to source-level debugging context. | The release build retains debug information so we can inspect the fault address. | Debug information is distinct from optimization level. |
| 018. **watchpoint** | Debugger condition that stops execution when a specified memory access or change occurs, subject to supported implementation. | Set a hardware watchpoint on the corrupted counter if the target supports it. | A breakpoint usually stops at code execution; a watchpoint concerns data. |
| 019. **postmortem analysis** | Investigation using records captured after a failure, such as fault state or dumps. | The team performed postmortem analysis of the crash dump before changing the driver. | Record exact firmware build before interpreting addresses. |
| 020. **instrumentation overhead** | Extra computation, memory or timing cost caused by collecting observations. | We measured the instrumentation overhead before trusting the timing trace. | Logging can alter the system being observed. |
| 021. **instruction-level parallelism** | Ability to overlap or execute independent instructions within processor execution. | Independent accumulators may expose instruction-level parallelism. | Different from thread-level parallelism and SIMD. |
| 022. **cache-line contention** | Competition or ownership movement involving a cache line accessed by multiple agents. | Adjacent counters caused cache-line contention even though they were distinct variables. | False sharing is one cause; do not infer it from timing alone. |
| 023. **memory-mapped I/O** | Device registers accessed through addresses in a processor/system address space. | The driver uses memory-mapped I/O with the platform's required access semantics. | Device registers may have side effects and are not equivalent to ordinary RAM. |
| 024. **critical path** | Sequence of dependent operations or timed logic determining a limiting completion time. | The trace identifies the copy operation on the end-to-end critical path. | In digital timing, critical path usually refers to the path limiting timing under the analyzed constraints; specify context. |

<a id="english-03"></a>

## 3. RTOS, scheduling and concurrency

These near-synonymous terms often describe different failure mechanisms.

| Term / expression | Plain-English meaning | Natural engineering use | Usage distinction |
| --- | --- | --- | --- |
| 025. **preemption point** | Place or event at which running work may be interrupted so another task can execute. | At the documented preemption point, the scheduler can switch to a higher-priority ready job. | Preemption depends on scheduling and architecture; not every source line is a point. |
| 026. **priority inversion** | A situation where higher-priority work is delayed by lower-priority work, typically through a shared resource. | Priority inheritance reduces certain forms of priority inversion in the mutex protocol. | Do not confuse with ordinary delay by a higher-priority task. |
| 027. **bounded blocking** | A waiting delay with a justified upper limit under stated assumptions. | The response-time analysis assumes bounded blocking on the shared bus. | A timeout value does not necessarily bound every blocking source. |
| 028. **release jitter** | Variation in the time at which a job becomes available relative to its modeled release. | We included release jitter when estimating deadline margins. | Distinguish release jitter from execution time and clock frequency variation. |
| 029. **deadline miss** | Failure to complete a required job by its specified deadline. | The simulator records a deadline miss even when the job completes one tick late. | A dropped sample and deadline miss are distinct unless the requirement equates them. |
| 030. **worst-case execution time (WCET)** | Upper bound or analyzed maximum for computation time under defined execution assumptions. | A short benchmark is insufficient evidence of WCET. | Measured maximum is not automatically a justified WCET bound. |
| 031. **happens-before relationship** | Formal ordering relation used by a memory model to constrain the effects of operations. | The producer establishes a happens-before relationship before the consumer reads the payload. | It is not simply wall-clock order or an arbitrary delay. |
| 032. **acquire-release semantics** | Memory-ordering guarantees associated with supported synchronization operations. | The queue publishes data using acquire-release semantics under its SPSC contract. | Use the language's actual synchronization rules; volatile is not a substitute. |
| 033. **spurious wakeup** | A wait returning even though the condition the waiter needs is not established. | The condition-variable loop handles a spurious wakeup by rechecking the predicate. | Do not assume waking means work is available. |
| 034. **lock contention** | Multiple execution contexts competing to acquire the same synchronization resource. | Lock contention increases tail latency under burst traffic. | Contention may occur without deadlock. |
| 035. **livelock** | Repeated active responses that prevent useful progress. | Both workers keep retrying and yielding, creating a possible livelock. | Deadlock often involves waiting; livelock involves activity without progress. |
| 036. **work deferral** | Moving work from a timing-sensitive context into an appropriate later execution context. | Work deferral keeps the interrupt handler short and moves processing to a task. | Document how the deferred job is queued and what happens if capacity is exhausted. |

<a id="english-04"></a>

## 4. Sensors, analog electronics and signal processing

Focus on measurement words that cannot be replaced with simply accurate, noisy or fast.

| Term / expression | Plain-English meaning | Natural engineering use | Usage distinction |
| --- | --- | --- | --- |
| 037. **sensor transfer characteristic** | Relationship between physical input and measured signal or digital code under specified conditions. | The sensor transfer characteristic is nonlinear near the ends of its range. | Do not assume a raw code already has physical units. |
| 038. **input-referred noise** | Noise expressed as an equivalent amount at the input of a circuit/system. | We compare input-referred noise over the same measurement bandwidth. | State bandwidth and units; output-referred noise is a different representation. |
| 039. **common-mode voltage** | Signal component shared by the inputs of a differential interface, defined with its reference. | The differential signal is small, but the common-mode voltage exceeds the amplifier's operating range. | A small differential voltage does not guarantee valid input conditions. |
| 040. **acquisition settling** | Process by which an acquisition path approaches its required value before sampling/conversion. | Shorter acquisition time increased settling error after switching ADC channels. | Distinguish acquisition time from overall conversion throughput. |
| 041. **quantization step** | Spacing between adjacent representable levels in a specified quantization model. | The ideal quantization step is determined by the conversion span and number of bins. | Resolution does not imply accuracy or effective number of bits. |
| 042. **alias component** | Discrete-time frequency component indistinguishable from another continuous-time source under sampling. | The 30 Hz component could be an alias of a 70 Hz physical input at 100 samples/s. | A digital filter cannot generally recover the original source after aliasing. |
| 043. **anti-alias attenuation** | Reduction of unwanted analog frequencies before sampling to limit their folded contribution. | We specify anti-alias attenuation at frequencies that can fold into the passband. | Cutoff frequency is not a brick-wall rejection limit. |
| 044. **group delay** | Rate of negative phase change with angular frequency; often describes delay of narrowband modulation where meaningful. | The symmetric FIR has constant group delay across its useful band. | Do not treat group delay as a universal event-threshold or system-latency bound. |
| 045. **spectral leakage** | Spread of spectral energy across DFT bins due to finite observation/windowing. | The off-bin tone produced spectral leakage with a rectangular window. | Different from sampling aliasing. |
| 046. **calibration residual** | Difference between a calibrated estimate or fitted model and a reference observation. | Plot the calibration residuals to reveal systematic curvature. | A small fitted residual on calibration points does not establish held-out accuracy. |
| 047. **drift compensation** | Adjustment intended to reduce slow systematic changes in measurement response. | Temperature-dependent drift compensation improved the stability of the estimated offset in the model. | Compensation must be validated; it does not eliminate uncertainty. |
| 048. **noise-equivalent bandwidth** | Bandwidth of an ideal rectangular filter that passes equivalent noise power under stated assumptions. | The two filters have different noise-equivalent bandwidths despite similar cutoff frequencies. | Specify normalization and noise model; not simply the signal bandwidth. |

<a id="english-05"></a>

## 5. Peripherals, device communication and data integrity

Common collocations in sensor datasheets, driver source and fault logs.

| Term / expression | Plain-English meaning | Natural engineering use | Usage distinction |
| --- | --- | --- | --- |
| 049. **repeated-start condition** | An I²C START condition issued without a preceding STOP, allowing another transaction phase under the bus protocol. | The register read uses a repeated-start condition between address phases. | Name protocol context; UART has no such I²C condition. |
| 050. **clock stretching** | I²C behavior in which an applicable device holds the clock line low to delay progression. | The timeout policy accounts for supported clock stretching. | Not the same as permanently stalled bus or general clock jitter. |
| 051. **bus turnaround** | Transition interval or change of driving direction on a shared communication interface. | Bus turnaround overhead reduces effective payload throughput. | Specify protocol and whether line control or timing turnaround is meant. |
| 052. **write-one-to-clear (W1C)** | Register-bit behavior in which writing a one clears the corresponding defined status bit. | The driver handles the write-one-to-clear flags without an unsafe generic read-modify-write. | Never infer this behavior without the device register definition. |
| 053. **read-to-clear status** | Register field whose defined status is cleared by reading it. | Reading the read-to-clear status register twice can obscure the original event. | Logging or debugger reads may affect status under this contract. |
| 054. **DMA descriptor** | Control data describing a DMA transfer, buffer or chain according to controller/interface rules. | The DMA descriptor is initialized before buffer ownership is handed over. | Its address, structure and flags are platform-specific. |
| 055. **cache maintenance** | Explicit cache operations used where required by the platform's memory/coherency protocol. | The DMA buffer requires cache maintenance under this noncoherent configuration. | Do not prescribe clean versus invalidate independently of direction and platform. |
| 056. **ping-pong buffering** | Alternating between two buffers so one may be processed while another fills, subject to ownership. | Ping-pong buffering failed when the worker missed the reuse deadline. | Two buffers alone do not prove data cannot be overwritten. |
| 057. **data-ready indication** | Hardware or protocol signal/status declaring that data is available under a stated sensor contract. | The acquisition timestamp is captured at the data-ready indication. | A read request can occur at a different time from actual sampling. |
| 058. **sample freshness** | Whether a record represents sufficiently recent/new data for the application. | Sequence numbers help assess sample freshness after a reconnect. | Freshness is not the same as value validity or cryptographic authenticity. |
| 059. **frame alignment** | Identification of the intended start and structure of a record within a stream. | The decoder restores frame alignment after the malformed record according to its resynchronization policy. | Framing is distinct from byte order. |
| 060. **payload integrity** | Property that a received payload matches the expected original contents under a defined protection mechanism. | The parser checks payload integrity before handing it to application code. | An integrity check alone does not always authenticate sender identity. |

<a id="english-06"></a>

## 6. Power, hardware bring-up and physical design

Words used in lab notes, schematics, vendor documentation and energy estimates.

| Term / expression | Plain-English meaning | Natural engineering use | Usage distinction |
| --- | --- | --- | --- |
| 061. **quiescent current** | Current drawn by a circuit in a defined inactive/no-load operating state as specified by its device documentation. | The regulator's quiescent current dominates our modeled sleep budget. | Do not assume it is zero or identical in every mode. |
| 062. **inrush current** | Transient current drawn when an electrical system is energized or connected. | The power budget considers inrush current separately from steady-state consumption. | Not necessarily the same as normal active current. |
| 063. **brownout condition** | Supply voltage below the range needed for reliable operation or reset threshold according to the system. | The log records a brownout condition during the simulated power-failure test. | A brownout differs from a complete loss of supply; device thresholds matter. |
| 064. **power-domain isolation** | Hardware mechanisms intended to prevent inappropriate interactions across differently powered logic domains. | The design review checks power-domain isolation during low-power transitions. | Different from galvanic isolation or a software security boundary. |
| 065. **retention state** | Low-power state in which selected information is preserved by supported hardware or software mechanism. | The wake-up path validates retained state before reusing it. | A retention state does not imply every peripheral/register survives. |
| 066. **wake-up latency** | Time from a specified wake event to a defined operational state. | Wake-up latency must fit the first-sample deadline. | State both timing endpoints and sleep mode. |
| 067. **duty-cycle budget** | Allocated fractions/time across operating modes within a defined period. | The radio burst consumes more of the duty-cycle budget than anticipated. | Distinguish PWM duty from system active fraction. |
| 068. **derating factor** | Reduction applied to a nominal rating/capacity under specified conditions or design margin. | We include a battery usable-capacity derating factor in the runtime model. | Not a universal constant; justify conditions. |
| 069. **return-current path** | Physical path followed by signal/power return currents through a circuit. | The layout review identifies a discontinuity in the return-current path. | This is not simply the shortest visible ground trace. |
| 070. **impedance discontinuity** | Change in effective transmission-line impedance that can lead to reflection behavior. | The connector introduces an impedance discontinuity worth evaluating. | Effects depend on geometry, edge, frequency and termination. |
| 071. **decoupling network** | Components and connections providing local power integrity over relevant frequencies. | The schematic review checks the decoupling network against the device requirements. | Capacitor count alone doesn't demonstrate power integrity. |
| 072. **board bring-up** | Early staged process of making a newly assembled board operate and verifying basic subsystems. | During board bring-up, we recorded the reset and clock observations before enabling additional peripherals. | Bring-up is initial operation, not production qualification. |

<a id="english-07"></a>

## 7. Digital design, FPGA and verification timing

Precise language for circuits, RTL, timing and streaming interfaces.

| Term / expression | Plain-English meaning | Natural engineering use | Usage distinction |
| --- | --- | --- | --- |
| 073. **combinational path** | Logic path whose output depends on current inputs, with physical propagation delay rather than intentional state storage. | The combinational path limits the achievable clock period in this model. | Not a zero-delay path. |
| 074. **clock-to-Q delay** | Time from a specified clock event to register output response under defined conditions. | The timing model includes maximum and minimum clock-to-Q delay. | Separate from external combinational logic delay. |
| 075. **setup violation** | Failure to satisfy a receiving register's data stability requirement before its sampling edge. | The post-route report identifies a setup violation on the data path. | Slowing a clock may help setup but is not a general timing fix. |
| 076. **hold violation** | Failure to satisfy required data stability after a sampling edge. | A hold violation remains even though the setup slack is positive. | Same-edge minimum-delay problems differ from next-edge setup. |
| 077. **timing slack** | Difference between allowed and required timing as defined by the timing analysis. | The report shows negative timing slack for the constrained path. | Positive slack is meaningful only with valid constraints and conditions. |
| 078. **timing closure** | Process of satisfying applicable timing requirements after appropriate implementation and constraints. | We cannot claim timing closure from RTL simulation. | A clean report with unconstrained relevant paths is insufficient. |
| 079. **metastability propagation** | Risk that an unresolved storage-element state affects downstream logic. | The synchronizer structure reduces the chance of metastability propagation. | Reduction of risk is not elimination of risk. |
| 080. **clock-domain crossing (CDC)** | Transfer of a signal between domains whose clock relationships require explicit handling. | The CDC review distinguishes independent flags from coherent multi-bit data. | Timing exceptions do not themselves implement safe transfer. |
| 081. **backpressure** | Mechanism through which a downstream stage indicates it cannot accept more data at that time. | Backpressure requires the upstream stage to retain the pending payload. | Define acceptance edge; high valid alone is not a transfer. |
| 082. **initiation interval** | Time or cycle spacing between new operations entering a pipeline under stated conditions. | Initiation interval is one cycle even though the datapath latency is eight cycles. | Latency of an individual record is different from steady-state acceptance spacing. |
| 083. **scoreboard** | Verification reference that tracks expected transactions and compares them to observed outputs. | The scoreboard compares output sequence against an independent reference queue. | Do not duplicate the DUT implementation so exactly that both share the same bug. |
| 084. **saturating arithmetic** | Arithmetic that clips values at prescribed bounds rather than wrapping around. | The saturating arithmetic block returns 255 for an unsigned eight-bit sum above range. | Specify signedness, width and policy; saturation may need explicit reporting. |

<a id="english-08"></a>

## 8. Connectivity, embedded security and data pipelines

Use these expressions to describe resilient behavior without overstating what a protocol guarantees.

| Term / expression | Plain-English meaning | Natural engineering use | Usage distinction |
| --- | --- | --- | --- |
| 085. **idempotency key** | Identifier permitting repeated requests or messages to be recognized under a defined deduplication policy. | The consumer uses a device, boot and sequence idempotency key for transactional insertion. | Idempotence depends on lifetime and implementation; a random key alone is insufficient. |
| 086. **replay protection** | Mechanism intended to reject or appropriately handle reuse of previously valid messages in a defined trust model. | Replay protection considers freshness and sequence after reconnect. | Deduplication of database rows is not necessarily cryptographic replay protection. |
| 087. **trust boundary** | Point where data or control crosses between differing security assumptions. | The message decoder enforces bounds at the trust boundary. | A trusted transport does not make every payload valid. |
| 088. **least-privilege principle** | Grant only permissions required for a component or actor to perform defined work. | The ingestion process follows the least-privilege principle by writing only the required storage area. | The principle covers users, services, credentials and device capabilities. |
| 089. **credential rotation** | Replacing credentials through an authorized lifecycle while maintaining defined access/revocation behavior. | The deployment plan specifies credential rotation and revocation. | Do not expose actual keys or tokens in examples or repositories. |
| 090. **authenticated encryption** | Encryption mode or scheme providing confidentiality and authentication/integrity under its defined security assumptions. | The protocol uses an established authenticated encryption scheme rather than inventing its own format. | Use reviewed libraries and protocol/key/nonce rules; encryption alone is not authentication. |
| 091. **rollback protection** | Mechanism preventing unauthorized return to an older software version under a defined policy. | The update design includes rollback protection while preserving authorized recovery. | Recovery capability and anti-rollback policy must be reconciled. |
| 092. **store-and-forward** | Retaining information temporarily before sending it onward when connectivity/resource availability permits. | Store-and-forward handles a short network outage with an explicit buffer capacity. | A finite store does not guarantee losslessness during arbitrary outages. |
| 093. **exponential backoff** | Retry-delay policy increasing delay multiplicatively up to defined limits. | Exponential backoff bounds retry pressure after broker failure. | Include maximum, jitter policy and stop conditions; not infinite retry. |
| 094. **durability boundary** | Point at which a result has met the defined persistence requirement. | The service acknowledges records only after the specified durability boundary. | Network receipt and durable database commit are distinct. |
| 095. **eventual consistency** | Consistency model in which replicas are expected to converge under specified conditions, rather than requiring immediate identical observations. | The gateway status view is designed for eventual consistency during brief disconnects. | State the guarantee and conditions; not simply no consistency. |
| 096. **tail-latency budget** | Allocated limit or target for slower-percentile response times under a workload. | We report p99 against the tail-latency budget, with sample count and load. | A percentile target does not establish a hard worst-case bound. |

<a id="english-09"></a>

## 9. Validation, reliability and failure analysis

Vocabulary for practical test plans, regression notes and engineering evidence.

| Term / expression | Plain-English meaning | Natural engineering use | Usage distinction |
| --- | --- | --- | --- |
| 097. **acceptance criterion** | Specific observable condition deciding whether a requirement is satisfied. | The acceptance criterion requires zero duplicate persisted keys in the replay fixture. | Make it measurable; avoid 'works well'. |
| 098. **boundary condition** | Input/state at or near a specified limiting case. | The full queue is a boundary condition distinct from empty. | A boundary case may be legal or illegal depending on the contract. |
| 099. **adversarial test input** | Deliberately unusual or difficult input intended to challenge correctness and resilience in an authorized test. | An adversarial test input includes a length exceeding the allowed buffer. | Use controlled defensive tests, not unauthorized live systems. |
| 100. **fault injection** | Intentional introduction of a defined failure condition during controlled testing. | Fault injection simulates a lost connection and records recovery behavior. | Test at a safe boundary; do not disrupt an unrelated live service. |
| 101. **negative control** | Test condition expected to fail or not produce the claimed effect, used to check the procedure. | A deliberately incorrect saturation result is a negative control for the testbench. | It is evidence about test sensitivity, not proof of complete coverage. |
| 102. **regression test** | Test retained to detect recurrence of a prior bug or unintended change. | We added a regression test for the off-by-one error at wraparound. | A test is more useful when it fails on the original faulty scenario. |
| 103. **minimal reproducer** | Smallest practical isolated case that reliably demonstrates a problem. | The minimal reproducer removes networking and still triggers the parser failure. | Preserve necessary triggering conditions rather than reducing it until failure disappears. |
| 104. **root-cause analysis** | Evidence-driven investigation into underlying cause(s), not just symptoms. | Root-cause analysis separated a scheduling delay from a device timeout. | Avoid prematurely attributing a problem to one component. |
| 105. **fault containment** | Preventing a fault from propagating beyond defined system boundaries or resources. | The parser's bounded queue supports fault containment during malformed input bursts. | Containment is not the same as fault prevention or full recovery. |
| 106. **graceful degradation** | Controlled reduction of functionality or service when full operation is not possible. | The logger uses graceful degradation during an outage by marking unavailable output. | State remaining guarantees and user-visible limitations. |
| 107. **traceability matrix** | Structured mapping between requirements, implementation or test artifacts and supporting evidence. | The traceability matrix links each timing requirement to a validation test. | A traceability matrix does not prove listed tests are adequate or passed. |
| 108. **evidence-backed claim** | Claim tied to an observable, reproducible result and its scope. | We make an evidence-backed claim about host correctness, not board timing. | Keep modeled, simulated and measured evidence distinct. |

<a id="english-10"></a>

## 10. Research, measurement and academic writing

Advanced collocations suited to lab reports, papers and graduate courses. Learn how they constrain a claim, not just how they sound.

| Term / expression | Plain-English meaning | Natural engineering use | Usage distinction |
| --- | --- | --- | --- |
| 109. **under stated assumptions** | Indicates a result is valid only with explicitly listed modeling or experimental conditions. | Under stated assumptions, the response-time bound is below the period. | Name the important assumptions nearby. |
| 110. **threats to validity** | Factors that could weaken a study's inference, internal/external validity or measurement interpretation. | Limited motion conditions are threats to validity for generalizing the classifier results. | These are research limitations, not cybersecurity threats. |
| 111. **confounding variable** | Variable that may offer an alternative explanation for an observed relationship. | CPU frequency is a possible confounding variable in the timing comparison. | Randomization/control can help; do not assert causation from one correlation. |
| 112. **ablation study** | Controlled comparison removing or changing selected components to investigate their contributions. | An ablation study omits the filter while holding other preprocessing constant. | Change one factor at a time or state interactions and experimental design. |
| 113. **out-of-distribution performance** | Behavior under data conditions differing from the distribution used for development/evaluation. | We report out-of-distribution performance on an unseen motion condition separately. | Do not equate one held-out random split with distribution shift. |
| 114. **measurement uncertainty** | Quantified uncertainty associated with a measurement based on its method and available knowledge. | The uncertainty budget includes the reference and repeatability contributions. | Error and uncertainty are related but not interchangeable. |
| 115. **repeatability under fixed conditions** | Agreement of repeated measurements while relevant conditions are kept the same. | We assessed repeatability under fixed conditions using the same instrument and setup. | Reproducibility may involve changed operators, instruments or environments depending on definition. |
| 116. **sensitivity analysis** | Evaluation of how outcomes vary with changes in selected inputs or assumptions. | Sensitivity analysis shows that sleep leakage dominates the runtime estimate in this range. | Distinguish from local derivative or classification sensitivity when relevant. |
| 117. **confidence interval** | Interval constructed by a method with specified repeated-sampling coverage under assumptions. | The report includes a 95% confidence interval for the mean measured difference. | In frequentist inference, do not treat a computed interval as a direct probability statement about a fixed parameter. |
| 118. **statistical versus practical significance** | Distinction between evidence against a statistical hypothesis and whether the effect is meaningful in context. | The 0.1 ms improvement may be statistically detectable but not practically significant for this budget. | A small p-value is not an engineering impact measure. |
| 119. **generalize beyond the benchmark** | Extend an inference from a test workload or sample to other settings. | We cannot generalize beyond the benchmark without evaluating additional operating conditions. | Do not claim universal speedups from a single workload. |
| 120. **consistent with the hypothesis** | Observed result agrees with a proposed explanation without necessarily establishing it uniquely. | The observed decrease is consistent with the hypothesis, but scheduling remains a confounder. | Consistent with is more careful than proves. |

<a id="english-11"></a>

## 11. Design reviews, requirements and technical decisions

Natural B2–C2 phrases for writing and speaking in design discussions; each is useful as a complete collocation.

| Term / expression | Plain-English meaning | Natural engineering use | Usage distinction |
| --- | --- | --- | --- |
| 121. **spell out the preconditions** | State conditions callers or users must satisfy before invoking a behavior. | Let's spell out the preconditions for the buffer API before adding a concurrent producer. | More precise than say how it works. |
| 122. **reconcile conflicting constraints** | Find a workable way to address requirements that pull in different directions. | We must reconcile conflicting constraints on memory footprint and burst retention. | State the trade-off; do not claim every constraint can be simultaneously maximized. |
| 123. **make the trade-off explicit** | Clearly identify benefits gained and costs accepted by a choice. | The design note makes the trade-off between filter delay and noise attenuation explicit. | Trade-off is usually hyphenated as a noun. |
| 124. **separate concerns at the interface** | Keep responsibilities distinct through a well-defined contract. | We separate concerns at the interface by moving parsing out of the state machine. | Avoid needless abstractions; name actual responsibility. |
| 125. **factor in the overhead** | Include additional cost in a calculation or judgment. | Factor in the overhead of the ISR and data transfer when budgeting CPU time. | Use factor in as a phrasal verb. |
| 126. **leave sufficient headroom** | Preserve usable margin for variability or future demand. | We leave sufficient headroom in SRAM for worst-case stack usage. | Headroom is not a substitute for a quantified margin. |
| 127. **constrain the problem space** | Limit the task/model to defined assumptions and cases. | The first milestone constrains the problem space to one clock domain. | Avoid framing an excluded case as impossibility. |
| 128. **defer until the baseline is stable** | Postpone an enhancement until foundation behavior is understood and reliable. | We defer wireless integration until the baseline sensor core is stable. | Use defer until, not delay to when. |
| 129. **assess the feasibility of** | Evaluate whether a plan is achievable given conditions and resources. | We need to assess the feasibility of running the model within the available RAM. | Feasible doesn't mean optimal or already approved. |
| 130. **substantiate the performance claim** | Support a stated performance result with relevant evidence. | The benchmark must substantiate the performance claim with matching workload and flags. | Claims need more than plausible reasoning or screenshots. |
| 131. **document the rationale for** | Record the reasoning or criteria behind a decision. | Document the rationale for choosing a trailing window rather than a centered window. | Rationale is usually singular for one decision; rationale for, not rationale of. |
| 132. **subject to further validation** | Indicates that a conclusion remains conditional on additional checks. | The proposed energy estimate is subject to further validation on the target. | Use only when meaningful next validation is needed; don't imply approval. |

<a id="english-12"></a>

## 12. Engineering collaboration, issue reports and project updates

Workplace and academic collaboration expressions. Example sentences are ordinary project communication, not scripted interview responses.

| Term / expression | Plain-English meaning | Natural engineering use | Usage distinction |
| --- | --- | --- | --- |
| 133. **narrow down the failure mode** | Reduce plausible explanations or behaviors to a smaller identifiable set. | The trace helped narrow down the failure mode to an incomplete frame. | Distinguish identification of symptom from proven root cause. |
| 134. **isolate the variable** | Change or control one relevant factor to understand its contribution. | We isolated the variable by keeping the input and build flags unchanged. | Not always possible if variables interact; document limits. |
| 135. **reproduce consistently** | Obtain the same defined failure/result across repeat runs under conditions. | I can reproduce the boundary failure consistently with the attached fixture. | State environment and triggering conditions. |
| 136. **follow up on an unresolved issue** | Return to a question or problem not yet settled and check its progress. | I'll follow up on the unresolved timestamp issue after confirming the clock source. | Follow up on is a verb phrase; follow-up is adjectival/noun. |
| 137. **flag a discrepancy** | Draw attention to a mismatch requiring investigation. | I flagged a discrepancy between the datasheet and the current driver configuration. | Flag is neutral: not proof one side is wrong. |
| 138. **clarify the ownership model** | Make responsibility and allowable lifetime/access of resources explicit. | Could we clarify the ownership model for the DMA buffers before integrating the driver? | Useful when asking precise design questions rather than vague help. |
| 139. **align on a definition** | Reach shared understanding of the exact meaning of a term or metric. | Let's align on a definition of 'accepted record' before comparing the counts. | A natural design-meeting collocation; follow with the actual definition. |
| 140. **scope the initial deliverable** | Define what the first delivered version includes and excludes. | We scoped the initial deliverable to host verification and documented the target extension. | Scope is not the same as a deadline. |
| 141. **walk through the trace** | Review sequential observations or transitions step by step. | Could you walk through the trace from the first valid edge to completion? | Use walk through for explanation; a walkthrough is the review noun. |
| 142. **address the outstanding blocker** | Resolve a specific remaining obstacle that prevents progress. | The next step is to address the outstanding blocker in the target build. | Blocker implies materially preventing progress, not just an optional improvement. |
| 143. **incorporate feedback into the revision** | Use review comments to improve a later version. | The revision incorporates feedback into the interface contract and adds the missing test. | Respond with evidence where disagreeing rather than silently accepting an unverified suggestion. |
| 144. **provide a concise status update** | Communicate completed work, current problem and next action briefly. | The status update covers the passing host tests, the remaining timing uncertainty and the next measurement. | Separate actual completed work from planned steps; avoid vague 'almost done'. |

## A quick guide to commonly confused technical words

| Pair | Distinction |
| --- | --- |
| **Correctness / performance** | Correctness concerns meeting the functional contract. Performance may be time, rate, power or resource cost; a faster incorrect result is not an improvement. |
| **Verification / validation** | Verification checks against specified requirements; validation considers intended use/needs in context. State the applicable framework where definitions are formalized. |
| **Latency / throughput** | Time for one item versus number of completed items per unit time. |
| **Deadline / period** | Required completion time relative to an event/release versus interval between recurring events. They need not match. |
| **Race condition / data race** | A race condition is a wider class of behavior depending on timing/order. A C/C++ data race has a precise memory-model meaning. |
| **Precision / accuracy** | Repeatability or spread versus closeness to reference. State measurement conditions and uncertainty. |
| **Aliasing / spectral leakage** | Loss of distinct continuous-time frequency information when sampled versus frequency spreading in a finite-window spectral estimate. |
| **Compile / link / deploy** | Translate source to object, resolve and assemble linked artifact, then place/start it in target environment. |
| **Simulation / emulation / target validation** | Simulation uses a model; emulation imitates some system behavior/environment; actual target validation requires tested target conditions. |
| **Throughput / bandwidth** | Achieved rate of useful work/transfers versus stated capacity or frequency span (context dependent). |
| **Saturate / overflow** | Clamp to defined bounds versus value exceeds representable range; a system may wrap, reject, signal or saturate. |
| **Reliability / availability** | Ability to operate without failure for a specified interval versus fraction/probability of being serviceable under defined conditions. |
| **Measured / modeled** | Observed with a stated measurement method versus computed using assumptions. Never present modeled numbers as hardware measurements. |
| **Reproduce / replicate** | Reproduction commonly uses given artifacts/method to obtain results; replication may be an independent study. Terminology varies among research communities. |

## Compact phrase patterns for clear engineering prose

These are adaptable writing structures, not interview scripts. Fill brackets with concrete project details and evidence rather than copying a sentence blindly.

| Purpose | Pattern |
| --- | --- |
| Define a boundary | “This implementation assumes [condition] and rejects [invalid case].” |
| Compare two alternatives | “Compared with [baseline], [method] reduces [metric] at the cost of [trade-off].” |
| Describe uncertainty | “The observed result is consistent with [explanation]; however, [alternative] has not been excluded.” |
| State a verified result | “Under [conditions], [test] passed [count/scope], with [command/version] recorded.” |
| Report an unresolved issue | “We have reproduced [symptom] under [conditions]; [cause] remains unverified.” |
| Request technical context | “Could you clarify whether [term] refers to [option A] or [option B] in this interface?” |
| Distinguish evidence | “The model predicts [value]; the corresponding on-target measurement is still pending.” |
| Record a design decision | “We chose [approach] because [requirement], with [limitation] explicitly documented.” |
| Specify a next step | “The next experiment will vary [factor] while keeping [controls] constant.” |
| Limit a conclusion | “These findings apply to [workload or model] and should not be generalized to [excluded scope].” |

## Technical reference reading

The explanations and usage examples here are original paraphrases and illustrative sentences rather than verbatim glossary extracts. Use these primary references to deepen domain meaning and verify the exact version-specific behavior:

- [WG14 C11 committee draft N1570](https://www.open-std.org/jtc1/sc22/wg14/www/docs/n1570.pdf) — object lifetime, integer conversion, pointer access, expression and memory-model rules.
- [GCC volatile documentation](https://gcc.gnu.org/onlinedocs/gcc/Volatiles.html) and [Clang AddressSanitizer](https://clang.llvm.org/docs/AddressSanitizer.html) — compiler access semantics and memory-error testing.
- [RISC-V specifications](https://docs.riscv.org/reference/isa/unpriv/rv32.html), [RISC-V psABI](https://riscv-non-isa.github.io/riscv-elf-psabi-doc/) — ISA, registers and calling conventions.
- [Linux DMA mapping guide](https://docs.kernel.org/core-api/dma-api-howto.html), [Linux kernel documentation](https://docs.kernel.org/) — ownership, mapping, coherency and driver interfaces.
- [OSTEP](https://pages.cs.wisc.edu/~remzi/OSTEP/), [FreeRTOS documentation](https://www.freertos.org/Documentation/RTOS_book.html), [Zephyr documentation](https://docs.zephyrproject.org/latest/) — scheduling, synchronization, RTOS and embedded software concepts.
- [MIT Signals and Systems](https://ocw.mit.edu/courses/6-003-signals-and-systems-fall-2011/) and [Analog Devices MT-001](https://www.analog.com/media/en/training-seminars/tutorials/MT-001.pdf) — sampling, frequency response, ADC noise and quantization.
- [NIST TN 1297 terminology](https://www.nist.gov/pml/nist-technical-note-1297/nist-tn-1297-appendix-d1-terminology) — measurement terminology and uncertainty.
- [NXP I²C specification](https://www.nxp.com/docs/en/user-guide/UM10204.pdf) — bus timing and transaction vocabulary.
- [AMD timing closure and CDC guidance](https://docs.amd.com/r/2024.1-English/ug949-vivado-design-methodology/Clock-Domain-Crossing) — FPGA timing/synchronization context.
- [OASIS MQTT 5.0](https://docs.oasis-open.org/mqtt/mqtt/v5.0/mqtt-v5.0.html) and [NIST IoT security baseline](https://csrc.nist.gov/pubs/ir/8259/a/final) — protocol scope, lifecycle and security terminology.
- [Lamport's TLA+ tools](https://lamport.azurewebsites.net/tla/tools.html) — model checking, safety/liveness and proof concepts.

Return to the [technical workbooks](README.md#start-here) when a term is not fully understood. Update your personal vocabulary notes when a new authentic use or distinction matters.
