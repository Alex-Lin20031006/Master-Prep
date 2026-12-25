# Master-Prep

**A practical graduate-level preparation library for embedded systems, firmware, wearable devices and hardware–software engineering.**

An independent, English-language learning resource built around clear explanations, original worked examples, diagrams, exercises and reproducible implementations. This is not an official university syllabus, a completed personal portfolio, or evidence of real-device testing. Closely related subjects are integrated; the earlier editions remain available in Git history.

## Start here

Begin with [Computing Foundations, C/C++ and Firmware Development](C_Programming_and_Debugging.md) if implementation experience is limited. Work one example at a time: predict, implement, run, debug and explain. Use the independent project specifications only after you understand the corresponding fundamentals.

### Integrated workbooks

| Stage | Workbook | What you should be able to demonstrate |
| --- | --- | --- |
| 1 | [Computing Foundations, C/C++ and Firmware Development](C_Programming_and_Debugging.md) | Build and debug a C program; explain arrays, pointers, types, tests and Git |
| 2 | [Data Structures and Algorithms for Embedded Systems](Data%20Structures%20notes.md) | Select representations, reason about complexity, implement a bounded buffer |
| 3 | [Logic Design and Programmable Logic](Logic_Design.md) | Design combinational and sequential circuits, FSMs, RTL and testbenches |
| 4 | [Computer Organization, Architecture and Embedded Systems](Computer_Architecture.md) | Trace ISA execution, memory, caches and system data flow; quantify budgets |
| 5 | [Electronics, Signals, Sensors and Feedback](Electronics_and_Signals.md) | Explain circuits, ADC, sampling, calibration, filters and generic process models |
| 6 | [Embedded System Design and Peripheral Driver Engineering](ESE_Core/01_Embedded_System_Design.md) | Define interfaces and trace registers, I/O, interrupts, DMA and integration |
| 7 | [Embedded Software, Operating Systems, Concurrency and Real-Time Systems](ESE_Core/03_Embedded_Software_and_Linux.md) | Analyze scheduling, synchronization, POSIX, Linux and resource bounds |
| 8 | [IoT Firmware, Embedded Networking, Security and Industrial IoT](ESE_Core/04_IoT_Firmware_and_Industrial_IoT.md) | Design delivery, framing, recovery, networking and security boundaries |
| 9 | [Low-Power Embedded Design, Power Delivery and PCB Signal Integrity](ESE_Core/05_Low_Power_Embedded_Design.md) | Model energy, sleep and wake costs, electrical constraints and PCB considerations |
| 10 | [Verification, Reliability and Reproducible Engineering](ESE_Core/09_Verification_and_Reliability.md) | Specify test criteria, check invariants and report limitations |
| 11 | [Wearable Systems, Embedded AI and Computer Vision](ESE_Core/10_Wearable_Systems_and_Embedded_AI.md) | Analyze motion and optical signals, inference, data quality and embedded trade-offs |
| 12 | [Applied Mathematics and Digital Signal Processing](Applied_Mathematics_and_DSP.md) | Derive calibration, discrete filters, spectral features and synthetic estimation; quantify uncertainty |
| 13 | [Graduate Curriculum and Advanced Elective Foundations](ESE_Core/11_Graduate_Curriculum_and_Electives.md) | Connect fundamentals to coursework, compiler construction, scale and formal methods |
| Practice | [Mac-First Portfolio Projects](ESE_Core/Projects.md) | Plan nine projects including an optional wearable capstone; build and verify one at a time |
| Language | [Technical English Vocabulary and Phrases](Technical_English_Vocabulary_and_Phrases.md) | 144 specialized terms and natural academic/workplace expressions, English definitions, usage and distinctions |

For detailed curricular coverage, read the [ESE core reading guide](ESE_Core/README.md). Six older filenames are retained as navigation pages for compatibility: Foundations, Computer Organization, Real-Time Systems, Sensors and Motors, Programmable Logic, and Embedded Systems Architecture. Use the canonical workbooks above for current content.

```mermaid
flowchart TD
    F["C and foundations"] --> D["Data structures"]
    F --> A["Computer architecture"]
    L["Logic and FPGA"] --> A
    E["Electronics and sensors"] --> M["Embedded drivers"]
    A --> M
    D --> M
    M --> R["RTOS and embedded Linux"]
    M --> I["IoT and power"]
    R --> W["Wearable and embedded AI"]
    I --> W
    E --> W
    Math["Applied math and DSP"] --> W
    V["Verification and engineering English"] -.-> F
    V -.-> W
    W --> P["Project and research evidence"]
```

## How to study

- **First pass:** read the overview, diagrams, terminology, and the first example. Explain the problem in plain English.
- **Second pass:** reproduce calculations and trace state on paper. Hide the answer until you have tried.
- **Third pass:** build a working example, add normal and failure tests, and record the command and observed result.
- **Fourth pass:** adapt the concept to a project. State what is known from simulation or host tests versus actual hardware measurement.

Use CLion on a Mac for host C/C++ projects. Start with a compiler, CMake, Git, and Python. A Linux environment is needed for genuinely Linux-specific APIs or build systems. RISC-V examples teach ISA concepts and do not execute natively on Apple silicon or Raspberry Pi 3. Confirm actual course-specific tools with the instructor rather than buying a new machine prematurely.

## Reproducible teaching examples

Use the [host verification runner](ESE_Core/examples/run_host_checks.py) to execute the nine standalone Python checks and four standalone C programs and a C++17 program in debug/release modes. Optional `--rtl` also runs the Icarus Verilog lab, and `--sanitizers` adds supported host ASan/UBSan checks. Run assertion-based Python scripts without `-O`. These are host/reference checks, not target validation.

```sh
python3 ESE_Core/examples/run_host_checks.py
python3 ESE_Core/examples/run_host_checks.py --rtl
```

To run individual examples from the repository root (use the exact compiler and simulator installed on your machine):

```sh
python3 ESE_Core/examples/check_models.py
python3 ESE_Core/examples/check_practical_models.py
cc -std=c17 -Wall -Wextra -Wpedantic -Wconversion -Werror -g -O0 ESE_Core/examples/host_stats_lab.c -o /tmp/host_stats_lab
/tmp/host_stats_lab
cc -std=c11 -Wall -Wextra -Werror ESE_Core/examples/firmware_core.c -o /tmp/firmware_core
/tmp/firmware_core
```

Additional runnable examples:

```sh
# Python 3: standalone models
python3 ESE_Core/examples/signals/math_dsp.py
python3 ESE_Core/examples/signals/alias_demo.py
python3 ESE_Core/examples/signals/feedback_sim.py
python3 ESE_Core/examples/advanced/expression_parser.py
python3 ESE_Core/examples/advanced/bounded_queue_model.py
python3 ESE_Core/examples/advanced/finite_ring_check.py
# C11: host arithmetic and rolling window
cc -std=c11 -Wall -Wextra -Werror ESE_Core/examples/signals/moving_mean.c -lm -o /tmp/moving_mean
/tmp/moving_mean
cc -std=c11 -Wall -Wextra -Werror ESE_Core/examples/signals/fixed_point.c -o /tmp/fixed_point
/tmp/fixed_point
# SystemVerilog: requires Icarus Verilog
sh ESE_Core/examples/rtl/run_sim.sh
```

Run `python3 filter_comparison.py` from the [signals lab folder](ESE_Core/examples/signals) to generate its synthetic CSV for plotting.

| File | Purpose | Evidence and limitations |
| --- | --- | --- |
| [check_models.py](ESE_Core/examples/check_models.py) | Numerical examples, response-time analysis, saturating-adder reference cases | Previously executed numerical checks; not RTL simulation |
| [check_practical_models.py](ESE_Core/examples/check_practical_models.py) | RC, ADC, I2C, UART, moving average, energy, response time and pipeline estimates | Previously executed with Python 3.12 |
| [host_stats_lab.c](ESE_Core/examples/host_stats_lab.c) | Defensive C17 statistics API; normal, empty, null, length and maximum-value checks | Previously passed GCC 14.2 debug/optimized and host sanitizers |
| [modern_cpp.cpp](ESE_Core/examples/modern_cpp.cpp) | Fixed-capacity staging and mock exclusive ownership | Host C++17 debug/release; no target access |
| [firmware_core.c](ESE_Core/examples/firmware_core.c) | Little-endian decoding, overflow guard, bounded FIFO | Single-threaded teaching model, not a driver or lock-free queue |

The [RTL lab](ESE_Core/examples/rtl) was actually simulated with Icarus Verilog 12.0: 65,536 saturating additions, 8,191 sequence-detector streams, 2,018 FIFO test cycles and 2,008 elastic-stage test cycles passed. An intentionally incorrect saturation result failed as expected. The [signals examples](ESE_Core/examples/signals) passed host C/Python tests and generate reproducible synthetic signal comparisons; the [advanced examples](ESE_Core/examples/advanced) check expression parsing, queue conservation and finite ring state exploration. Embedded code blocks in the workbooks have their own evidence and limitations. None of these results establishes FPGA synthesis, static timing closure, board operation or measured device power.

### Verification snapshot (December 25, 2026)

- Repository inventory: 23 English Markdown documents, including 15 substantive workbooks, two README guides and six compatibility navigation pages. All 116 Mermaid blocks passed a Mermaid 11 syntax parse; all 310 local Markdown links and anchors were checked. This is not a claim of checking every GitHub-rendered page visually.
- Standalone suite: nine Python models, four C programs and one C++17 program, strict compiler warnings, debug/release checks, host AddressSanitizer/UndefinedBehaviorSanitizer checks (leak detection disabled in the sandbox), and actual Icarus Verilog simulation passed. Every complete executable C/C++ and Python Markdown example checked in the final pass compiled or ran successfully as appropriate (75 compile/run commands). Partial snippets are teaching fragments; intentional negative examples are not production code.
- Evidence is synthetic or host-based. Hardware power, signal accuracy, MCU timing, FPGA synthesis/STA, target portability and clinical accuracy require separate validation. External links were checked where accessible; some publishers rejected automated requests. Course offerings, requirements and target tools must be confirmed with the university.

## Build a credible portfolio

Each project should contain a concise README, explicit requirements, an architecture or data-flow diagram, build instructions, test cases, and actual results. Include reproducibility details such as compiler/tool versions and configuration. Record limitations and future work. Teach yourself to explain every design decision; do not present reference solutions as your independent work.

Start with simulated sensor data -> fixed-size array -> defensive statistics -> modular project -> bounded rolling window. Next, attach a real sensor when you are able to verify the bus and sampling requirements. Add progressively more advanced scheduling, networking, power and wearable signal processing. The [project guide](ESE_Core/Projects.md) provides nine planned project specifications (eight core projects plus an optional wearable capstone); a specification is not evidence an implementation is finished.

## Course mapping

CU Boulder ESE preparation includes ECEN 5613, 5623, 5813/5713, 5823/5773 extension, 5833, 5853 and 5863. The [official program page](https://www.colorado.edu/ecee/academics/graduate-programs/professional-masters/embedded-systems-engineering-and-internet-things) and [ECEN catalog](https://catalog.colorado.edu/courses-a-z/ecen/) are the relevant curricular sources. Earlier review identified an "any five" core-course rule and additional core/elective options; confirm the applicable catalog year and advisor-approved plan. The core list and catalog can differ. Do not infer that all listed classes are individually required or available in a particular semester.

The [graduate curriculum map](ESE_Core/11_Graduate_Curriculum_and_Electives.md) includes routes into advanced operating systems, computer vision, security, compilers, scalable systems, formal verification, and other electives. It is not intended to replace official assignments, exams or graduate-level textbooks.

## Source and verification policy

The notebooks use original teaching examples, transparent assumptions, worked answers, and source references. They are not reproductions of copyrighted textbook chapters or paid question banks. Public textbook examples are identified separately and discussed concisely. A source link does not grant redistribution rights or imply a repository-wide license.

| Resource | Role |
| --- | --- |
| [MIT 6.004](https://ocw.mit.edu/courses/6-004-computation-structures-spring-2017/) and [tutorial problems](https://ocw.mit.edu/courses/6-004-computation-structures-spring-2009/pages/tutorial-problems/) | Digital logic, processors, timing and independent practice |
| [MIT 6.087](https://ocw.mit.edu/courses/6-087-practical-programming-in-c-january-iap-2010/) | Practical C |
| [Open Data Structures](https://opendatastructures.org/) | Algorithms and data structure analysis |
| [Cornell CS 3410](https://www.cs.cornell.edu/courses/cs3410/2026sp/), [RV32I](https://docs.riscv.org/reference/isa/v20240411/unpriv/rv32.html), [RISC-V psABI](https://riscv-non-isa.github.io/riscv-elf-psabi-doc/) | Instructions, calling conventions, cache and memory |
| [Dive Into Systems](https://diveintosystems.org/book/index.html), [Plantz](https://bob.cs.sonoma.edu/IntroCompOrg-x64/bookch5.html), [All About Circuits](https://www.allaboutcircuits.com/textbook/digital/) | Public textbook examples and logic practice |
| [MIT 6.5900](https://csg.csail.mit.edu/6.5900F23/lecnotes.html), [Roofline report](https://www2.eecs.berkeley.edu/Pubs/TechRpts/2008/EECS-2008-134.html) | Advanced architecture and performance reasoning |
| [AMD UG901](https://docs.amd.com/r/2023.2-English/ug901-vivado-synthesis/Always-Procedures), [TI SCEA094](https://www.ti.com/document-viewer/lit/html/SCEA094) | HDL, implementation and practical circuits |
| [Linux DMA API](https://docs.kernel.org/core-api/dma-api-howto.html) and [Raspberry Pi processors](https://www.raspberrypi.com/documentation/computers/processors.html) | Hardware-specific context |
| [Patterson–Hennessy publisher table of contents](https://shop.elsevier.com/books/computer-organization-and-design-risc-v-edition/patterson/978-0-12-820331-6) | Reading map only, not a claim of viewing the paid text |
| [Mermaid syntax](https://mermaid.js.org/syntax/flowchart.html) and [GitHub diagram documentation](https://docs.github.com/en/get-started/writing-on-github/working-with-advanced-formatting/creating-diagrams) | Markdown visualization compatibility |

The original source reviews took place in September and December 2026. Check the latest official version for a specific implementation. Keep modeling assumptions separate from physical measurements. If correcting a note, record the claim, evidence and change. Test any executable example before claiming it passes; if an environment is unavailable, state the limitation.

## Suggested milestones (not completed work)

- [ ] Build and test a sensor statistics program.
- [ ] Implement and document a fixed-capacity rolling window.
- [ ] Explain a simple RISC-V instruction sequence and create a simulation workflow.
- [ ] Extend a cache model to set associativity and replacement policies.
- [ ] Write a SystemVerilog testbench and run RTL simulation.
- [ ] Measure timing and energy on actual hardware and document the test setup.
- [ ] Write a concise project report and explain it in English.

## Working with this edition

Read the Markdown in GitHub or clone the study branch:

```sh
git clone --branch docs/embedded-learning-expansion-2026-12 https://github.com/Alex-Lin20031006/Master-Prep.git
cd Master-Prep
```

The original Study-Notes branch remains unchanged by this edition; this English revision is maintained on the independent study branch. The consolidated notes, runnable teaching examples, and planned personal implementations have different maturity levels. Check each file's evidence before relying on a claim.
