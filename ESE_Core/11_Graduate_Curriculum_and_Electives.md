# Graduate Embedded Systems: Curriculum Map and Advanced Elective Foundations

> **Purpose:** A cross-subject preparation guide for CU Boulder's Embedded Systems Engineering (ESE) coursework and subsequent research. This is an independent study resource, not an official syllabus, degree audit, admissions decision or approved course plan. Course lists, instructors and tools may change. The actual academic plan must be confirmed with the applicable catalog and advisor.

[Core study guide](README.md) | [Project specifications](Projects.md) | [Repository roadmap](../README.md)

For additional mathematical prerequisites, [Applied Mathematics and DSP](../Applied_Mathematics_and_DSP.md) develops linear algebra, probability, continuous and discrete system models, Fourier analysis, numerical optimization and estimation through worked calculations and a runnable synthetic lab.

## 1. Where the material fits

The official [CU Boulder ESE program page](https://www.colorado.edu/ecee/academics/graduate-programs/professional-masters/embedded-systems-engineering-and-internet-things), retrieved December 2026, lists seven core choices and twelve numbered elective examples. It describes 30 credits made up of five core courses, two further ESE choices and three open graduate-level electives under its approval rules. Do not infer that each core is individually mandatory or offered every semester. The [degree catalog](https://catalog.colorado.edu/graduate/colleges-schools/engineering-applied-science/programs-study/electrical-computer-and-energy-engineering/electrical-computer-engineering-professional-master-science-msece/) and [ECEN course catalog](https://catalog.colorado.edu/courses-a-z/ecen/) should be checked for the applicable academic year. ECEN 5803 (Mastering Embedded Systems Architecture) appeared in prior catalog/certificate information; it is not in the seven choices on the retrieved departmental page. The [certificate page](https://www.colorado.edu/ecee/academics/graduate-programs/certificates) is a different program requirement source, not automatically a substitute for the degree requirements. Direct catalog page retrieval was unavailable during this review, so no new catalog-specific ruling is inferred.

For an eventual traditional master's or doctorate path, preserve academic options by building strong fundamentals, maintaining accurate course/project records and discussing the current department process with an academic advisor. This notebook does not promise a transfer, admission, funding, job offer or immigration outcome.

```mermaid
flowchart TD
    F["Foundations: number systems, units, time"] --> C["C/C++, Git, test and debug"]
    F --> E["Electronics, signals, sampling"]
    F --> L["Logic and digital design"]
    C --> DS["Data structures and algorithms"]
    L --> O["Computer organization and architecture"]
    C --> O
    E --> S["Sensors and low power"]
    O --> M["MCU, drivers and peripherals"]
    O --> P["FPGA and datapath"]
    C --> M
    DS --> M
    M --> R["RTOS, Linux and IoT"]
    M --> S
    R --> W["Wearables, embedded AI, vision"]
    S --> W
    P --> V["Verification and research"]
    W --> V
    classDef base fill:#E0E7FF,stroke:#4F46E5,color:#24214B;
    classDef core fill:#DBEAFE,stroke:#2563EB,color:#10223D;
    classDef app fill:#DDF5E9,stroke:#16855D,color:#123528;
    class F,C,E,L,DS base;
    class O,M,P,R,S core;
    class W,V app;
```

The three executable advanced-topic examples are available in [the advanced examples folder](examples/advanced): expression parser, bounded queue model and finite ring checker. Run them with Python 3; they are small reference models, not completed graduate assignments.

### 1.1 Core course preparation

Course numbers/titles below are identifiers from the university's public page. The learning outcomes in the right columns are independent preparation suggestions, not official outcomes or requirements.

| Course | Workbook to start | Practice evidence |
| --- | --- | --- |
| ECEN 5613 — Embedded System Design | [C foundations](../C_Programming_and_Debugging.md), [logic](../Logic_Design.md), [architecture](../Computer_Architecture.md), [system design](01_Embedded_System_Design.md) | Register access trace, GPIO/timer state, simple driver/FSM, error handling |
| ECEN 5623 — Real-Time Embedded Systems | [RTOS and Linux](03_Embedded_Software_and_Linux.md), [verification](09_Verification_and_Reliability.md) | RTA, priority/scheduling trace, bounded queues, ISR responsibility |
| ECEN 5813 — Principles of Embedded Software | [C/C++](../C_Programming_and_Debugging.md), [embedded software](03_Embedded_Software_and_Linux.md) | Pointer lifetime, fixed-width arithmetic, modular API, build/debug/tests |
| ECEN 5823 — IoT Embedded Firmware | [IoT firmware](04_IoT_Firmware_and_Industrial_IoT.md), [wearables](10_Wearable_Systems_and_Embedded_AI.md) | Event-driven acquisition, framing, BLE concepts, retry/sequence/loss |
| ECEN 5833 — Low Power Embedded Design Techniques | [Electronics/signals](../Electronics_and_Signals.md), [power and PCB](05_Low_Power_Embedded_Design.md) | Active/sleep/radio energy budget, units, battery-side assumptions, measurement plan |
| ECEN 5853 — Embedding Sensors and Motors | [Electronics, sensors and feedback](../Electronics_and_Signals.md) | Calibrated physical units, sampling, filtering, generic plant models |
| ECEN 5863 — Programmable Logic Embedded System Design | [Logic and FPGA](../Logic_Design.md) | HDL, testbench, timing, stream/FIFO, reset and CDC |
| ECEN 5803 — Mastering Embedded Systems Architecture (additional catalog/certificate reference; confirm degree applicability) | [Computer and embedded architecture](../Computer_Architecture.md) | Processor/OS choices, data flow, IP partition, memory/latency budgets |

The [public ECEN 5613 instructor page](https://www.colorado.edu/faculty/mcclure/ecen-5613-embedded-system-design) identifies processor architecture/assembly, digital design, peripherals and C as relevant prerequisites. Use this to prioritize foundational skill even if a specific course offering or lab format changes. If you are new to pointers and arrays, start C and small host tests before attempting an integrated MCU or RTOS lab.

### 1.2 Elective preparation

| Publicly listed elective example | Reading / module | Starter implementation |
| --- | --- | --- |
| ECEN 5003 — Embedded AI | [Wearables/TinyML](10_Wearable_Systems_and_Embedded_AI.md) | Synthetic IMU features, simple classifier and baseline |
| ECEN 5133 — Fundamentals of Computer Security | [IoT security](04_IoT_Firmware_and_Industrial_IoT.md), §2 | Defensive parser tests and threat model |
| ECEN 5224 — High Speed Digital Design | [Power, PCB and SI](05_Low_Power_Embedded_Design.md), §3 | Edge/return-path considerations and timing calculation |
| ECEN 5593 — Advanced Computer Architecture | [Architecture](../Computer_Architecture.md) | Cache simulator and performance experiment |
| ECEN 5713 — Advanced Embedded Software Development | [RTOS/Linux](03_Embedded_Software_and_Linux.md), §4 | Linux service, framing, synchronization and deployment |
| ECEN 5730 — Practical PCB Design and Manufacture | [Power, PCB and SI](05_Low_Power_Embedded_Design.md), §3 | Schematic and layout reading, ERC/DRC and fabrication documentation |
| ECEN 5763 — Embedded Computer Vision | [Wearables/vision](10_Wearable_Systems_and_Embedded_AI.md), §5 | Synthetic image reference, throughput calculation |
| ECEN 5773 — Developing Industrial Internet of Things | [IoT firmware](04_IoT_Firmware_and_Industrial_IoT.md), §7 | Offline/replay, idempotent storage and lifecycle |
| ECEN 5313 — Concurrent Programming | [RTOS/Linux](03_Embedded_Software_and_Linux.md), §4 | Queue ownership, mutex and memory ordering |
| ECEN 5523 — Compiler Construction | §6 | Tokenizer, expression parser, AST and code generation concepts |
| ECEN 5253 — Datacenter Scale Computing | §7 | Bounded store-and-forward and failure models |
| ECEN 5139 — Computer Aided Verification | [Verification](09_Verification_and_Reliability.md), §8 | Specify invariants and explore small reachable states |

Special topics may change. The same number can refer to a different offering. Confirm actual registration and tools from the current university sources before selecting or spending money on equipment.

## 2. Security foundations and trustworthy systems

This section is defensive: describe what data and code can be trusted, enforce constraints and record failure. The [IoT workbook](04_IoT_Firmware_and_Industrial_IoT.md) contains the integrated security implementation concepts.

| Threat/failure | Defensive mechanism | Pitfall |
| --- | --- | --- |
| Malformed input | Length/limit checks, version handling, validation before use | CRC does not justify out-of-bounds reads |
| Unauthorized firmware | Verified signatures and trusted key policy | Bare checksum doesn't authenticate identity |
| Network interception/change | Reviewed authenticated protocol and correct key handling | Encryption alone doesn't imply all endpoints trusted |
| Interrupted update/outage | Recoverable configuration, version/rollback policy, bounded retry | Infinite retry can exhaust energy/resources |
| Privacy leak | Least privilege, minimization, retention and secure logs | Public repo must not contain secrets or sensitive samples |

**X1.** A message advertises a 100-byte payload but only 12 bytes are present. Validate the available buffer and declared size before decoding. Reject incomplete data or await remaining bytes under a bounded framing protocol. A correct CRC over unrelated or partial data would not make the intended read safe.

### 2.1 Threat modeling for a sensor node

Start with the asset (sensor record, credentials, firmware image, calibration, timestamps), actor and boundary. A BLE radio frame, an untrusted serial message, file content or network packet is not trusted simply because it has a correct shape. Distinguish authentication (identity/origin), authorization (permission), confidentiality, integrity, availability and freshness.

```mermaid
flowchart LR
    P["External packet"] --> B["Trust boundary"]
    B --> V["Check framing, bounds and version"]
    V --> A["Authenticate / authorize as applicable"]
    A --> F["Check freshness and replay policy"]
    F --> S["Application state or bounded storage"]
    V --> X["Reject, count and log safely"]
    A --> X
    F --> X
```

A robust security requirement is observable. Example: a record exceeding a stated payload limit must not be parsed, allocated without bound, or added to accepted-record count. Test before and after parser changes. A key provisioning/revocation process is a lifecycle design issue, not a magic library choice. Use standard reviewed libraries, not newly invented encryption.

A simple error budget for software security: separate invalid-format input, valid but unauthorized input, expired duplicates, unavailable network, and valid authorized input. They may all return errors but require different handling and monitoring. Log safe metadata, not raw secrets.

Read [NISTIR 8259A](https://csrc.nist.gov/pubs/ir/8259/a/final) for baseline IoT device cybersecurity capabilities and [SEI CERT C/C++ standards](https://www.sei.cmu.edu/library/sei-cert-c-and-c-coding-standards/) for language-level defensive programming. The course itself is broader; this is not an attack exercise.

## 3. PCB engineering and signal integrity

See the comprehensive [Low Power, PCB and Signal Integrity workbook](05_Low_Power_Embedded_Design.md) for reference calculations and design review.

| Artifact | What it represents | What it cannot prove alone |
| --- | --- | --- |
| Schematic | Intended electrical connections and components | Physical routing, actual hardware behavior |
| BOM | Specific parts and variations | Layout correctness |
| PCB layout | Footprints, layers, copper, placement and routing | Complete functionality or EMC compliance |
| ERC/DRC | Rule-based electrical/physical checks | Every circuit issue or EMI problem |
| Gerber, drills, other fabrication data | Manufacturing instructions | Functional device validation |
| Bring-up evidence | Measured signals and tests on a specified board | Every operating corner |

```mermaid
flowchart LR
    S["Schematic and net connections"] --> L["Layout: place and route"]
    S --> B["BOM: exact parts"]
    L --> D["DRC and design review"]
    D --> F["Fabrication outputs"]
    F --> T["Bring-up and measurements"]
    T --> REV["Revisions based on evidence"]
```

**X2.** A 10-cm trace with hypothetical 6 ns/m propagation delay yields 0.6 ns one-way delay. A 1 MHz clock has a 1000 ns period, but a driver with a 0.5 ns edge may still excite transmission-line effects because edge duration, trace geometry and return path matter. This is a teaching comparison, not stack-up calculation. Controlled impedance, termination and decoupling are design-dependent. Fast signal edges need continuous return paths even when the repetition rate is low.

### 3.1 A disciplined schematic/layout review

- Compare exact part numbers, supply ranges, I/O compatibility, reset and clock wiring with data sheets.
- Verify reference decoupling and power distribution, connector orientation and pin mapping.
- Define interface impedance/topology, signal return and routing constraints when required.
- Compare netlist, footprint and assembly data through ERC/DRC and manual review.
- Specify safe board bring-up steps and instrument limitations; record what has actually been measured.

Example: trace propagation delay only matters in context of return path, driver timing, receiver thresholds and topology. A numerical length rule that ignores these details is not proof of a signal integrity pass. Do not call a schematic "fabrication ready" based solely on a software rule check.

Open course [MIT 6.002](https://ocw.mit.edu/courses/6-002-circuits-and-electronics-spring-2007/) supplies circuit theory. [KiCad PCB Editor 9.0 documentation](https://docs.kicad.org/9.0/en/pcbnew/pcbnew.html) illustrates layout, DRC and manufacturing outputs; the actual class may require a different platform.

## 4. Operating systems, concurrency and embedded Linux

See [Embedded Software, RTOS, Linux and Concurrency](03_Embedded_Software_and_Linux.md) for the integrated in-depth workbook. It introduces processes, memory, synchronization, task scheduling, priority inversion, buffering and build systems.

| Concept | Why it matters |
| --- | --- |
| Process | Isolated virtual address space under an OS model |
| Thread | Execution context sharing process resources |
| Mutex | Protect ownership/invariants; acquire and release consistently |
| Condition variable | Wait for a predicate while coordinating a mutex |
| Atomic | Language-defined atomic access and ordering, not universal compound transaction |
| Deadlock | Circular or otherwise unsatisfiable wait under specified protocols |
| Starvation | A task may never receive service despite system progress |
| Priority inversion | High-priority task waits due to lower-priority resources |
| File descriptor | OS-managed reference; read/write can be partial |

**X3.** Thread A holds L1 and waits L2, thread B holds L2 and waits L1. Raising one priority doesn't break their dependency. Consistent global lock order can remove this circular-wait configuration. Verify every path (including timeout, cancellation, return and failure) releases ownership. Avoid holding locks during unbounded I/O.

### 4.1 Interfaces and isolation

A process can communicate via pipe, socket, shared memory or message queue. Choose mechanism by ownership, locality, framing, capacity, latency, permissions and failure response. A byte stream does not preserve application message boundaries. Reading the first 12 bytes of a length-prefixed packet does not mean all expected payload is present.

**Exercise:** A header declares 48 bytes payload, read returns 10 then 15 then 23 bytes. Correct receiver accumulates exactly 48 subject to explicit length, timeout and cancellation policy; each read is not automatically a frame. EOF after 25 is incomplete, not success. A writer must also handle partial write and errors. TCP delivery/acknowledgment does not prove durable application persistence.

Linux-specific experiments belong in an appropriate Linux VM or other supported environment, not a native macOS program falsely described as Linux kernel work. [OSTEP](https://pages.cs.wisc.edu/~remzi/OSTEP/) provides process, memory, concurrency and persistence foundations. [Buildroot manual](https://buildroot.org/downloads/manual/manual.html) explains building a target root filesystem/toolchain/kernel image. Confirm actual course target architecture.

## 5. Computer vision and embedded AI foundations

The [Wearable Systems, Embedded AI and Vision workbook](10_Wearable_Systems_and_Embedded_AI.md) covers image processing, sensor fusion and evaluation in context. An image is not an arbitrary RGB byte string: pixel format, dimensions, stride, alignment, channels, color encoding and buffer lifetime define interpretation.

**X4.** 640×480 8-bit grayscale frame requires 307200 bytes=300 KiB, no padding. At 30 fps uncompressed raw input=9.216 MB/s (decimal MB), excluding transport overhead. RGB888 triples this to 27.648 MB/s. MCU RAM may not hold even one entire frame; consider smaller region, line buffers, reduced resolution, external RAM or different architecture. Contrast algorithm compute cost with capture and movement.

**Blur example:** a 3×3 patch centered on 100 with eight neighbors of 10 has total 180, mean 20. Border treatment must be defined if doing a full frame convolution: crop valid region, pad, reflect, clamp, or use another stated policy. These options change outputs near edges.

### 5.1 Camera-to-inference contract

```mermaid
flowchart LR
    CAM["Camera buffers: format and stride"] --> PRE["Crop, resize, normalize"]
    PRE --> IN["Input tensor: shape and quantization"]
    IN --> INF["Inference or vision algorithm"]
    INF --> POST["Postprocess and confidence"]
    POST --> LOG["Metrics and application state"]
    T["Ground truth and timestamps"] -.-> LOG
```

A deployed model may be wrong even if the weights are unchanged: preprocessing channel order, scale, resize geometry, quantization or runtime differences alter inputs. Maintain unit tests with known tensors, compare floating/quantized outputs, and record accuracy, memory, latency, energy and failure behavior on the intended workload. Do not use training data to claim independent test performance.

**Worked budget:** Frame 30 fps =>33.33 ms per frame period. Assume capture transfer 4 ms, preprocessing 6 ms, inference 18 ms, postprocess 3 ms, strictly sequential. Total 31 ms, only 2.33 ms nominal margin, with none budgeted for jitter or queueing. A 2× inference acceleration saves 9 ms, not half the stage chain. Overlap can improve throughput but introduces buffer ownership complexity.

[OpenCV official tutorials](https://docs.opencv.org/4.13.0/d6/d00/tutorial_py_root.html) offer image-processing and core-operation practice. Begin with generated simple images, not sensitive private imagery. Read the actual version's API and supported device/OS requirements.

## 6. Compiler construction

Compiler knowledge matters for embedded systems because tiny changes in source, ABI, language assumptions, build flags and target representation can produce substantially different code size, timing and behavior. The compiler is not just a black box turning C into instructions.

### 6.1 Translation pipeline

```mermaid
flowchart LR
    A["Source text: 2 + 3 * 4"] --> B["Lexer: tokens"]
    B --> P["Parser: AST"]
    P --> S["Semantic checks and IR"]
    S --> O["Optimizations"]
    O --> G["Target code generation"]
    G --> OBJ["Object file"]
    OBJ --> LINK["Link and executable"]
    LINK --> RUN["Runtime / target"]
```

| Stage | Purpose | Possible diagnostic |
| --- | --- | --- |
| Lexical analysis | Recognize valid tokens from characters | Unknown character or invalid literal |
| Parsing | Check grammar and build structure | Missing closing parenthesis |
| Semantic analysis | Types, names, scope, language rules | Undefined identifier/type mismatch |
| IR | Intermediate representation for transformations | Incorrect lowering or metadata |
| Optimization | Transform defined behavior to improved representation | Different debug stepping or code layout |
| Code generation | Choose machine instructions/registers | Target unsupported instruction |
| Assembly/link | Object sections, symbols, relocations and linked image | Unresolved external symbol |
| Runtime | Initialization, libraries, loader/target startup | Runtime contract mismatch |

### 6.2 Grammar, precedence and AST

**X5.** 2+3×4 has AST add(2,mul(3,4)) and evaluates to 14. Incorrect add-first interpretation gives 20. One grammar for nonnegative integer literals, addition, multiplication, and parentheses:

```text
expr   := term ("+" term)*
term   := factor ("*" factor)*
factor := INT | "(" expr ")"
```

Each repetition implements left-associative grouping of that precedence level. The parser reads a token stream, not individual bytes as arbitrary instructions. Unary minus, subtraction, identifiers and overflow policy are deliberately absent; extending this grammar requires deliberate design.

```mermaid
flowchart TD
    ADD["Add"] --> N2["Integer 2"]
    ADD --> MUL["Multiply"]
    MUL --> N3["Integer 3"]
    MUL --> N4["Integer 4"]
```

### 6.3 Executable toy expression parser

The following original Python reference supports only nonnegative ASCII integer literals, plus, multiply, grouping and whitespace. It builds an AST of tuples and evaluates it. Input length, token count, literal size and parenthesis nesting are bounded for this small lab. Its integer arithmetic is Python's exact integer model for these bounded examples, not C overflow or target ISA semantics. It is deliberately not a general language interpreter.

```python
def tokenize(source):
    if len(source) > 256:
        raise ValueError("expression too long")
    ts = []
    i = 0
    while i < len(source):
        ch = source[i]
        if ch.isspace():
            i += 1
        elif "0" <= ch <= "9":
            j = i + 1
            while j < len(source) and "0" <= source[j] <= "9":
                j += 1
            if j-i > 9:
                raise ValueError("literal too long")
            ts.append(("int", int(source[i:j])))
            i = j
        elif ch in "+*()":
            ts.append((ch, ch))
            i += 1
        else:
            raise ValueError("invalid character")
        if len(ts) > 128:
            raise ValueError("too many tokens")
    return ts + [("eof", None)]

class Parser:
    def __init__(self, ts):
        self.ts, self.i = ts, 0

    def take(self, kind):
        token = self.ts[self.i]
        if token[0] != kind:
            raise ValueError(f"expected {kind}, got {token[0]}")
        self.i += 1
        return token[1]

    def factor(self, depth):
        if depth > 16:
            raise ValueError("nesting too deep")
        if self.ts[self.i][0] == "int":
            return ("num", self.take("int"))
        self.take("(")
        value = self.expr(depth+1)
        self.take(")")
        return value

    def term(self, depth):
        node = self.factor(depth)
        while self.ts[self.i][0] == "*":
            self.take("*")
            node = ("mul", node, self.factor(depth))
        return node

    def expr(self, depth=0):
        node = self.term(depth)
        while self.ts[self.i][0] == "+":
            self.take("+")
            node = ("add", node, self.term(depth))
        return node

    def parse(self):
        value = self.expr()
        self.take("eof")
        return value

def evaluate(node):
    if node[0] == "num":
        return node[1]
    a, b = evaluate(node[1]), evaluate(node[2])
    if node[0] == "add":
        return a+b
    if node[0] == "mul":
        return a*b
    raise ValueError("unknown AST node")

def fold_constants(node):
    if node[0] == "num":
        return node
    a,b = fold_constants(node[1]),fold_constants(node[2])
    return ("num", evaluate((node[0],a,b)))

if __name__ == "__main__":
    for text, expected in (("2+3*4",14),("(2+3)*4",20),
                           ("2 * (3+4*5)",46),("1+2+3",6),
                           ("0 * 999",0)):
        ast = Parser(tokenize(text)).parse()
        assert evaluate(ast) == expected
        assert fold_constants(ast) == ("num",expected)
        print(text, "=>", ast, "=", expected)
    for invalid in ("", "1+", "1 2", "2**3", "(1+2", "a",
                    "1234567890", "("*18+"1"+")"*18):
        try:
            Parser(tokenize(invalid)).parse()
        except ValueError:
            pass
        else:
            raise AssertionError("accepted invalid expression")
    print("PASS: precedence, AST, folding and malformed inputs")
```

Extension: add an identifier node and symbol table, then only fold constant subtrees. Example x+(2*3) → add(var(x),num(6)); unknown variables cannot be evaluated without a binding. Produce stack-machine bytecode such as PUSH 2, PUSH 3, PUSH 4, MUL, ADD. Define operand stack bounds and errors before implementing a VM. Compare results on independent semantic tests.

### 6.4 IR, optimization and machine code

Intermediate representations help express program structure independently of target ISA. LLVM IR uses typed values and single static assignment (SSA) form for register-like values: each SSA name has one definition. Control-flow joins may use a phi node choosing incoming value by predecessor. SSA does not mean memory itself is immutable; load/store and aliasing remain relevant.

| Optimization | Example | Limit |
| --- | --- | --- |
| Constant folding | 2+3×4 →14 | Type and overflow semantics must be preserved |
| Dead-code elimination | Remove unreachable or unobservable computation | Must preserve defined observable side effects |
| Common subexpression | Reuse repeated pure calculation | Aliasing/state may change result |
| Inlining | Replace call with body when legal | Can enlarge image and affect debugging |
| Loop unrolling/vectorization | Process multiple elements per iteration | Code size, tails, alignment and semantics |
| Register allocation | Assign live values to registers, spill as needed | Limited registers; memory traffic |

**Worked SSA intuition:** 

```text
if input_valid:
    value = read_sample()
else:
    value = 0
print(value)
```

An abstract SSA representation might use value_true and value_false plus a phi selection after the branch. The compiler cannot simply execute read_sample unconditionally if it has defined side effects. Similarly, volatile MMIO access must follow language and platform guarantees; it is not a general thread barrier. C undefined behavior invalidates assumptions about particular runtime outcomes.

### 6.5 Embedded compiler and linker lab

Compile a small C program with `cc -S -O0 sample.c` and `cc -S -O2 sample.c`, saving files separately. Use `-c` to create object files, inspect symbols/sections with host-appropriate tools, link two source files and observe an intentional unresolved symbol error, then correct it. Compare debug/optimized code and outputs. Apple silicon output differs from Cortex-M target assembly and ABI. Build flags and toolchain version affect results; no example claims a specific target output.

Read the [LLVM Kaleidoscope tutorial](https://llvm.org/docs/tutorial/) in order: tokenizer, parser/AST, code generation, optimization; it uses C++, so first be comfortable with C++ ownership and compilation. For target calling conventions and memory layout, return to [Computer Architecture](../Computer_Architecture.md).

### 6.6 Read a linker map before debugging startup

A **linker map** describes how output sections and symbols occupy target memory. A variable can need storage in two different places: its initial bytes in nonvolatile flash and its writable runtime bytes in SRAM. In a conventional flash-executing bare-metal MCU image, the **load memory address (LMA)** locates the initialized bytes in the load image, while the **virtual memory address (VMA)** is the address used during execution. "Virtual" here does not imply an MMU or virtual memory operating system.

For example, a used, writable static `uint32_t sample_period_ms = 20;` commonly contributes to `.data`; a used static `uint16_t history[128];` commonly contributes to `.bss`, with 256 zero-initialized bytes. Exact placement depends on compilation, references, optimization and the linker script. In this teaching layout the reset/startup sequence copies the initialized data from flash into SRAM and clears the zero-initialized data before application code relies on them. The [GNU ld LMA reference](https://sourceware.org/binutils/docs/ld/Output-Section-LMA.html) explains `AT` and `AT>`; the [CMSIS-Core 6.3 startup template](https://arm-software.github.io/CMSIS_6/v6.3.0/Core/startup_c_pg.html) illustrates entry from reset through system and C/C++ runtime initialization. Actual startup implementations vary.

**Worked map (hypothetical, not a board dump).** Flash starts at 0x08000000 and has 64 KiB; SRAM starts at 0x20000000 and has 16 KiB. All ranges below are half-open: the start is included, the end is excluded. Assume no additional sections, padding or headers in the memory budget; vectors/startup code are included in the code region.

| Section or reserved area | Flash load range | Runtime range | Size |
| --- | --- | --- | ---: |
| Code and vectors | 0x08000000–0x08006000 | same | 24 KiB |
| Read-only data | 0x08006000–0x08006800 | same | 2 KiB |
| Initialized writable data | 0x08006800–0x08006980 | 0x20000000–0x20000180 | 384 B |
| Zero-initialized data | no initialized payload | 0x20000180–0x20001800 | 5,760 B |
| Reserved heap | none | 0x20001800–0x20002000 | 2 KiB |
| Unallocated margin | none | 0x20002000–0x20003000 | 4 KiB |
| Reserved stack | none | 0x20003000–0x20004000 | 4 KiB |

- Flash occupied by load images: 0x6980 = 27,008 B; 38,528 B remains. SRAM reserved: 384 + 5,760 + 2,048 + 4,096 = 12,288 B; 4,096 B remains. Count initialized writable data against both budgets; the zero-initialized data occupies SRAM without a corresponding full flash initialization payload.
- On reset, copy exactly 384 bytes from 0x08006800 to 0x20000000, then clear exactly 5,760 bytes starting at 0x20000180. The final byte cleared is 0x200017FF, not 0x20001800. The assumed startup must leave the heap/stack regions outside the copy and clear ranges.
- A forgotten copy may leave the initialized period wrong; a forgotten clear may leave the history nonzero. These failures can originate before `main`, not in the averaging function. Test with nonzero initial SRAM patterns and check the boundaries, not only a debugger session that happens to start from zero.
- Adding a 5 KiB zero-initialized buffer consumes the 4 KiB margin and exceeds the budget by 1 KiB. A small binary file does not prove SRAM fits. With GNU ld, correctly specified [MEMORY regions](https://sourceware.org/binutils/docs/ld/MEMORY.html) and explicit reservations make static region overflow detectable; a successful link still does not prove the largest runtime stack depth, dynamic heap demand or actual board memory accessibility. Avoid counting a heap or task stack twice if it already lives in a static array within `.bss`.

**Independent check:** instead increase initialized writable data by 512 B and hold all other sizes and the top stack reservation fixed. Derive the new flash image end, zero-initialized data end and spare SRAM. Then inspect a real target's linker map and startup code when a supported MCU toolchain is available. Document the section ranges, alignment, symbols used by startup, toolchain, and evidence from examining initialized and zero-initialized test objects at reset. Do not use the example addresses in a real linker script without checking the part's memory map.

<details>
<summary>Check your calculation</summary>

Flash image end becomes 0x08006B80; the zero-initialized data ends at 0x20001A00, the reserved heap ends at 0x20002200, and the remaining SRAM before the stack is 0xE00 = 3,584 B. The extra initialized bytes consume 512 B of flash and 512 B of SRAM. If your answer subtracts from only one region, revisit the LMA/VMA distinction.

</details>

## 7. Scalable systems and datacenter concepts for IoT

The computational scale differs from an MCU, but queueing, throughput, concurrency, measurement, network failure and resource-budget concepts are transferable. Distributed systems add partial failure, clocks, replication and consistency. A device may deliver samples to a gateway, which batches them to a durable store. A distributed system is not simply one fast CPU.

```mermaid
flowchart LR
    N1["Device A"] --> G["Gateway and bounded queue"]
    N2["Device B"] --> G
    N3["Device C"] --> G
    G --> B["Broker / ingest"]
    B --> P["Processing workers"]
    P --> D["Durable storage"]
    D --> A["Query / analytics"]
    M["Monitoring: rates, queue, errors, latency"] -.-> G
    M -.-> P
    M -.-> D
```

### 7.1 Capacity, queue growth and backpressure

**X6.** A fluid-model input rate 120 messages/s and service rate 100/s gives net growth 20/s while busy. Initially empty, capacity 100, fill after about five seconds under fixed rates and no additional bursts. More memory postpones overload; it does not remove a persistent rate mismatch.

For a 60 s outage from empty with 10 records/s and no service, at least 600 arrivals require storage before extra metadata or burst margin. If service later 30/s while arrival still 10/s, backlog drains at 20/s, ideal 30 s. If service rate equals arrival, backlog won't drain. If queue is full, define producer blocking or rejection/drop and track statistics. At device boundaries, backpressure may not stop the physical phenomenon being sampled; decide whether loss or increased buffering is acceptable.

Little's law relates stable long-run average number in a system L, effective arrival/throughput rate λ, and average sojourn W: L=λW under its conditions. Example λ=100 records/s and W=0.2 s -> L=20 mean records in system. It is not a worst-case capacity guarantee; burst, tail latency and losses need separate characterization. Apply only to consistent boundaries and stable/time-averaged systems.

### 7.2 Reliability: failure and duplicate handling

| Pattern | Benefit | Cost / risk |
| --- | --- | --- |
| Timeout | Limits one wait under a documented time basis | May mistake slow operation for failed one |
| Retry/backoff/jitter | Recover transient errors, reduce synchronized reconnect | Duplicates, load, prolonged retry |
| Idempotency key | Repeated update has intended effect once within contract | Key lifetime, transactional persistence and collisions |
| At-least-once messaging | Retry until acknowledged within protocol semantics | Application must handle duplicates |
| Replication | Availability/fault tolerance under selected assumptions | Consistency, coordination and operational overhead |
| Batch | Amortize request/scheduling overhead | Wait time, memory, larger loss/burst |
| Bounded queues and admission | Protect resources | Define backpressure/rejection fairly |

Example: device_id, boot_id, sample_seq form a record identity. Replayed record should not multiply durable database rows if unique insertion is used and transaction semantics are correct. A network ACK isn't necessarily database durability; define acknowledgement boundary. On restart, new boot ID may reset sequence without conflicting with historical records. If identity is reused incorrectly, deduplication can discard genuinely new data.

Replication is distinct from backup. Consistency definitions differ: linearizability constrains ordering of operations relative to real-time completion; eventual convergence is a much weaker guarantee with particular conditions. During network partitions, availability and consistency choices depend on the specified system model; do not quote a slogan without defining them. Use monotonic local times for local latencies, and calibrated/synchronized timestamps when comparing devices.

### 7.3 Executable bounded-queue model

Model a single discrete-time queue with a fixed depth and drain rate. Record admitted and dropped arrivals and departed records, with conservation checked at every step. This model's order is drain existing records first, then add arrivals, so newly admitted records cannot depart in the same step. It is a simple simulation, not a distributed-system benchmark.

```python
from collections import deque

def model(arrivals, services, capacity):
    if capacity <= 0 or len(arrivals) != len(services):
        raise ValueError("invalid configuration")
    q = deque()
    offered = admitted = departed = dropped = 0
    history = []
    for t,(a,s) in enumerate(zip(arrivals,services)):
        if a < 0 or s < 0:
            raise ValueError("nonnegative rates required")
        for _ in range(min(s,len(q))):
            q.popleft()
            departed += 1
        for _ in range(a):
            offered += 1
            if len(q) < capacity:
                q.append(offered)
                admitted += 1
            else:
                dropped += 1
        assert 0 <= len(q) <= capacity
        assert offered == admitted + dropped
        assert admitted == departed + len(q)
        history.append((t,len(q),offered,departed,dropped))
    return history

if __name__ == "__main__":
    outage = model([10]*6+[10]*6, [0]*6+[30]*6,100)
    assert outage[5][1] == 60 and outage[5][4] == 0
    assert outage[-1][1] == 10 and outage[-1][4] == 0
    overload = model([120]*5,[100]*5,100)
    assert overload[-1][4] == 100
    tight = model([5,5,5],[0,0,10],8)
    assert tight[-1][1] == 5 and tight[-1][4] == 2
    print("PASS: capacity, outage, recovery and drop conservation")
    print("Outage/recovery trace:", outage)
```

Notice the discrete-time order and finite capacity cause differences from the earlier fluid model. If units are one-second ticks, a 120-record burst at each tick can exceed a 100-record buffer even with high service between ticks. The overload case drops 20 per burst in its specific order. Model real arrival distributions separately. Add per-record arrival/departure time for queueing delay and compare p50/p95/p99 with sufficient samples. A benchmark must record hardware, workload, arrival model, data sizes, latency distribution, error rate and run duration.

Further reading: [OSTEP](https://pages.cs.wisc.edu/~remzi/OSTEP/), [MIT distributed systems course](https://pdos.csail.mit.edu/6.824/), [OASIS MQTT 5.0](https://docs.oasis-open.org/mqtt/mqtt/v5.0/mqtt-v5.0.html). The MQTT specification addresses protocol flow/session behavior, not every distributed database or application fault.

## 8. Formal verification and correctness arguments

Testing explores chosen executions. An invariant claims a property for every reachable state under stated assumptions. Model checking systematically explores a particular finite state space, or uses symbolic abstractions, to identify violations. Proof tools can reason about inductive properties under validated assumptions. None automatically proves a physical sensor accurate or that every omitted real-world scenario is covered.

| Technique | Typical result | Limit |
| --- | --- | --- |
| Unit / integration tests | Specific scenarios execute successfully | Untested scenarios remain |
| Property-based tests | Many generated inputs checked against invariant/reference | Finite exploration |
| Exhaustive finite model check | Every reachable state in modeled scope considered | State space and abstraction matter |
| Bounded model checking | No counterexample up to chosen depth, or a counterexample | Not unbounded proof without induction/other argument |
| Inductive proof | Base and transition step establish invariant | Requires correct specification and proof obligations |

A **safety** property says a bad behavior must never occur (e.g. FIFO occupancy outside bounds). **Liveness** says some desired event eventually happens (e.g. queued item eventually delivered), which may depend on fairness and environmental conditions. A permanently stopped consumer makes unconditional delivery liveness impossible. Separately track data consistency, timing and physical behavior.

**X7.** FSM Idle → Collect → Complete, with start required before completion and any error event going to Error. Define transitions for each state/event pair, including unexpected inputs or reset. Check reachable paths, not just happy-path graph. In a capacity-N queue require count∈[0,N], read returns oldest accepted item, no read from empty is accepted, and reset discards old queue when contract says so.

### 8.1 State exploration lab

This small model checks a finite ring abstraction with capacity two, data alphabet {A,B}, transitions push, pop, reset. It compares a two-entry circular implementation state to an independent tuple specification. It explores reachable implementation/reference pairs until no new pair remains, avoiding arbitrary path depth. It accounts for stale slots as implementation state and does not read them when invalid. Code is a reference design lab, not a proof of a C/RTL implementation or concurrent scheduling.

```python
from collections import deque

CAP=2
EVENTS=(("push","A"),("push","B"),("pop",None),("reset",None))
# state = (slots tuple, read index, valid count)
initial=((None,None),0,0)

def impl_step(state,event,bug=False):
    slots,rd,count=state
    op,value=event
    if op == "reset":
        return initial, ("reset",None)
    if op == "push":
        if count == CAP:
            return state, ("reject",None)
        wr=(rd+count)%CAP
        slots=list(slots)
        slots[wr]=value
        return (tuple(slots),rd,count+1),("accept",None)
    if count == 0:
        return state,("empty",None)
    data=slots[rd]
    # Deliberate negative control: fail to advance when popping.
    new_rd=rd if bug else (rd+1)%CAP
    return (slots,new_rd,count-1),("data",data)

def spec_step(q,event):
    op,value=event
    if op == "reset":
        return (),("reset",None)
    if op == "push":
        return (q,("reject",None)) if len(q)==CAP else (q+(value,),("accept",None))
    return (q[1:],("data",q[0])) if q else (q,("empty",None))

def search(bug):
    frontier=deque([(initial,(),[])])
    seen={(initial,())}
    transitions=0
    while frontier:
        impl,ref,path=frontier.popleft()
        for ev in EVENTS:
            a,oa=impl_step(impl,ev,bug)
            b,ob=spec_step(ref,ev)
            transitions+=1
            slots,rd,count=a
            active=tuple(slots[(rd+i)%CAP] for i in range(count))
            if oa!=ob or not 0<=count<=CAP or active!=b:
                return len(seen),transitions,path+[ev]
            if (a,b) not in seen:
                seen.add((a,b))
                frontier.append((a,b,path+[ev]))
    return len(seen),transitions,None

if __name__ == "__main__":
    n,c,trace=search(False)
    assert trace is None
    print(f"PASS: {n} reachable state pairs, {c} transitions")
    n,c,trace=search(True)
    assert trace is not None
    print("Counterexample for missing pointer advance:",trace)
```

This uses breadth-first search, so the first counterexample it returns is short in the modeled transition graph. The negative control intentionally introduces a faulty pointer advance: after two different inputs, a pop leaves the remaining abstract queue disagreeing with storage traversal. Counterexample traces help debugging. They are not a substitute for implementation-level tests, timing or memory ordering.

For deeper study use temporal logic, finite-state abstraction, state-space reduction, induction, SAT/SMT concepts, equivalence and synthesis/formal checks. [Lamport's TLA+ tools](https://lamport.azurewebsites.net/tla/tools.html) explain explicit-state safety/liveness checking, among other methods. [Verification and Reliability](09_Verification_and_Reliability.md) has systematic software tests; [AMD CDC guidance](https://docs.amd.com/r/2024.1-English/ug949-vivado-design-methodology/Clock-Domain-Crossing) addresses safe crossing design checks. These answer distinct questions.

## 9. Research-grade engineering and the traditional graduate path

A master's student should develop both practical implementation skills and independent analytical work. A publishable or defensible research claim needs a precise question, appropriate baseline, experimental controls, methodology, evidence and limitations. A project can begin as coursework and later become research-quality evidence, but publishing is a separate academic process.

```mermaid
flowchart TD
    Q["Question and related work"] --> H["Hypothesis and scope"]
    H --> M["Metric, baseline, experiment design"]
    M --> DATA["Collect and preserve data"]
    DATA --> ANA["Analyze uncertainty, failures and alternatives"]
    ANA --> R["Reproducible report and limitations"]
    ANA -->|Unexpected result| H
```

### 9.1 Evidence checklist

| Research step | Useful artifact |
| --- | --- |
| Problem and motivation | One clear question, intended use and assumptions |
| Related work | Primary-paper reading matrix; limitations and differences |
| Baseline | Simple reference method and same evaluation data |
| Experimental design | Fixed conditions, controlled variable, repetitions/seeds |
| Data provenance | Origin, consent/permissions as applicable, preprocessing |
| Metrics | Accuracy/speed/energy/memory/loss with units and distribution |
| Reproduction | Source version, scripts, environment, inputs and outputs |
| Limitations | What the measurements cannot establish; negative results |
| Next step | Specific hypothesis or missing evidence |

**Example research question:** Under a defined synthetic IMU motion distribution, how does window size affect event detection latency and false positives relative to a fixed threshold? Start with a transparent baseline, separate training/tuning/evaluation data if using ML, compare output under matched conditions, report uncertainty and event definitions. Synthetic data cannot establish real user performance. Actual human-subject data may require institutional review/approval and privacy safeguards; consult the university before collection.

**Read a paper actively:** write problem, assumptions, method, comparison baseline, dataset/workload, key result, limitations and one question. Recompute one reported metric from available data if feasible. Avoid copying protected figures or textbook chapters; cite original source. Reproduction is not necessarily copying the original experiment's entire system.

If considering a future research-track program or doctorate, preserve notes from courses, small research reports, questions and advisor conversations. Consult the official department for transfer procedure, deadlines and research expectations. There is no claim this self-study guide fulfills a thesis requirement.

## 10. Study priorities and competency milestones

| Level | Evidence (not page count) |
| --- | --- |
| Fundamentals | Implement array/function/status guards, understand pointers and units |
| Core I | Read a datasheet, trace registers, test conversion/timing, version changes |
| Core II | Reproducible MCU, Linux or RTL project, clearly labeled level of validation |
| Specialization | Pick wearables, RTOS, embedded Linux or FPGA as focus; pursue deeper evidence |
| Graduate/research | Reproducible study with question, baseline, methodology, results and limitations |

Work 11–15 hours in a typical self-study week if available; class workload and recovery take priority. A sustainable mix before classes might be 5 hours implementing/debugging, 3 hours lectures/readings, 2 hours problem solving and 1–3 hours technical English/explanation and notes. Do not attempt every elective in parallel. For a firmware/wearable direction, choose C, MCU/driver, RTOS, measurement, low power, networking and verification as the main sequence; add advanced Linux/AI/FPGA as supported by current coursework or project goals.

### Practice and worked answers

1. A 12-byte buffer declares payload length 100. Can it be parsed merely because a checksum validates a field?
2. A 10-cm trace at 6 ns/m has what one-way delay? Why might 1 MHz still have fast edge considerations?
3. A mutex acquisition cycle A→L2 and B→L1 exists. What property can a consistent lock order eliminate?
4. A grayscale 800×600 frame (eight bits) at 25 fps, no padding: bytes/frame and raw rate?
5. Parse 1+2×(3+4), then distinguish AST vs machine instructions.
6. Fluid arrivals 150/s, service 125/s, queue empty capacity 75: approximate fill time?
7. Why is proving count in range not proof that FIFO preserves order?
8. Why does checking a model up to ten events not alone establish unbounded correctness?
9. A result reports average 2 ms latency. What additional context is needed to compare with a 5 ms deadline?
10. What evidence distinguishes completing a notebook from demonstrating engineering ability?

<details>
<summary>Solutions</summary>

1. No; check declared vs actual bounds, framing and trust requirements before reading.
2. 0.6 ns. Edge rise/fall and propagation/return-path behavior matter independently of clock repetition rate.
3. Cyclic lock wait for resources subject to that global order; other deadlock sources still require analysis.
4. 480,000 bytes, 12 MB/s decimal.
5. add(1,mul(2,add(3,4)))=15. AST represents program syntax/structure, not physical ISA encoding.
6. 75/(150−125)=3 s under fixed-rate fluid assumptions; bursts alter this.
7. A queue could return the newest instead of oldest while always staying within count bounds. Specify content and sequence properties separately.
8. A violation might require more events; unbounded proof needs a valid induction, exhaustive finite reachability or other appropriate reasoning.
9. Worst/tail latency, measurement boundary and workload, clock/timestamp source, sample count, scheduling and error handling; average alone does not prove deadline.
10. A reproducible independently implemented artifact, source and build settings, expected and observed results, failures and limitations.

</details>

## Sources and scope

Course mapping was checked against [CU Boulder ESE departmental program page](https://www.colorado.edu/ecee/academics/graduate-programs/professional-masters/embedded-systems-engineering-and-internet-things), [professional master's program](https://www.colorado.edu/ecee/academics/graduate-programs/professional-masters), [certificate information](https://www.colorado.edu/ecee/academics/graduate-programs/certificates), [ECEN catalog](https://catalog.colorado.edu/courses-a-z/ecen/) and [degree catalog](https://catalog.colorado.edu/graduate/colleges-schools/engineering-applied-science/programs-study/electrical-computer-and-energy-engineering/electrical-computer-engineering-professional-master-science-msece/). Direct catalog pages were not reachable in the current source check; prior catalog context and official indexed results are retained with that limitation. All exercises and three Python models are original teaching material. No complete university syllabus, assigned exam or textbook reproduction is implied.

**Verification record, December 2026:** All three Python examples executed successfully. The finite ring model explored 29 reachable model/specification state pairs and 116 outgoing transitions, and the deliberately broken pointer update produced the counterexample push A, push B, pop. The bounded-queue and expression examples passed their documented assertions. All eight Mermaid diagrams parsed successfully. This does not establish implementation-level formal proof, distributed-system production behavior or course completion.
