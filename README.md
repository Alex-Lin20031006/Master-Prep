# Master-Prep

**A practical graduate-level preparation library for embedded systems, firmware, and hardware–software engineering.**

This repository is an independent learning resource, not an official university syllabus. Its purpose is to turn theory into skills that can be demonstrated in reproducible projects and explained in technical interviews. The English-language consolidation is in progress on this study branch; earlier editions are retained in Git history.

## Start here

If implementation experience is limited, start with [Computing Foundations, C/C++ and Firmware Development](C_Programming_and_Debugging.md). Work through one example at a time: predict, implement, run, debug, explain. Do not jump directly to multiple hardware boards or advanced projects without being able to build and test a small C program.

| Stage | Study notebook | What you should be able to demonstrate |
| --- | --- | --- |
| 1 | [Computing Foundations and C/C++](C_Programming_and_Debugging.md) | Build and debug a C17 program; explain arrays, pointers, types, tests and Git |
| 2 | [Data Structures and Algorithms](Data%20Structures%20notes.md) | Choose a representation, trace operations, reason about complexity and implement a bounded buffer |
| 3 | [Digital Logic](Logic_Design.md) | Construct combinational and sequential circuits; reason about timing and state machines |
| 4 | [Computer Organization](Computer_Organization_and_Design.md), [Computer Architecture](Computer_Architecture.md) | Trace instructions, datapaths and memory; quantify performance |
| 5 | [Electronics and Signals](Electronics_and_Signals.md) | Explain voltage, current, RC response, ADC quantization, filtering and fixed point |
| 6 | [Embedded System Design](ESE_Core/01_Embedded_System_Design.md), [Embedded Systems Architecture](ESE_Core/08_Embedded_Systems_Architecture.md) | Draw a system, define its interfaces, and trace I/O, interrupts and DMA |
| 7 | [Real-Time Systems](ESE_Core/02_Real_Time_Embedded_Systems.md), [Embedded Software and Linux](ESE_Core/03_Embedded_Software_and_Linux.md) | Analyze timing, concurrency, synchronization, processes, and device integration |
| 8 | [IoT Firmware](ESE_Core/04_IoT_Firmware_and_Industrial_IoT.md), [Low-Power Design](ESE_Core/05_Low_Power_Embedded_Design.md) | Explain networking failure modes, delivery semantics, and energy budgets |
| 9 | [Sensors and Motors](ESE_Core/06_Embedding_Sensors_and_Motors.md), [Programmable Logic](ESE_Core/07_Programmable_Logic_Embedded_Design.md) | Connect physical signals to computation, control, and parallel hardware |
| 10 | [Verification and Reliability](ESE_Core/09_Verification_and_Reliability.md), [Wearables and Embedded AI](ESE_Core/10_Wearable_Systems_and_Embedded_AI.md) | Design meaningful tests, analyze wearable signals, and evaluate limitations |
| 11 | [Graduate Curriculum and Electives](ESE_Core/11_Graduate_Curriculum_and_Electives.md) | Map foundations to more advanced coursework and research |
| 12 | [Portfolio Project Specifications](ESE_Core/Projects.md) | Plan, implement, test and document progressively more sophisticated systems |

For related course coverage, see the [ESE core reading guide](ESE_Core/README.md). Older filenames are retained as links when overlapping subjects are combined, so previous references remain usable.

## How to study

- **First pass:** read the overview, diagrams, terminology, and the first example. Explain the problem in plain English.
- **Second pass:** reproduce calculations and trace state on paper. Hide the answer until you have tried.
- **Third pass:** build a working example, add normal and failure tests, and record the command and observed result.
- **Fourth pass:** adapt the concept to a project. State what is known from simulation or host tests versus actual hardware measurement.

Use CLion on a Mac for host C/C++ projects. Start with a compiler, CMake, Git, and Python. A Linux environment is needed for genuinely Linux-specific APIs or build systems. RISC-V examples teach ISA concepts and do not execute natively on Apple silicon or Raspberry Pi 3. Confirm actual course-specific tools with the instructor rather than buying a new machine prematurely.

## Reproducible teaching examples

From the repository root:

```sh
python3 ESE_Core/examples/check_models.py
python3 ESE_Core/examples/check_practical_models.py
cc -std=c17 -Wall -Wextra -Wpedantic -Wconversion -Werror -g -O0 ESE_Core/examples/host_stats_lab.c -o /tmp/host_stats_lab
/tmp/host_stats_lab
cc -std=c11 -Wall -Wextra -Werror ESE_Core/examples/firmware_core.c -o /tmp/firmware_core
/tmp/firmware_core
```

| File | Purpose | Evidence and limitations |
| --- | --- | --- |
| [check_models.py](ESE_Core/examples/check_models.py) | Numerical examples, response-time analysis, saturating-adder reference cases | Previously executed numerical checks; not RTL simulation |
| [check_practical_models.py](ESE_Core/examples/check_practical_models.py) | RC, ADC, I2C, UART, moving average, energy, response time and pipeline estimates | Previously executed with Python 3.12 |
| [host_stats_lab.c](ESE_Core/examples/host_stats_lab.c) | Defensive C17 statistics API; normal, empty, null, length and maximum-value checks | Previously passed GCC 14.2 debug/optimized and host sanitizers |
| [firmware_core.c](ESE_Core/examples/firmware_core.c) | Little-endian decoding, overflow guard, bounded FIFO | Single-threaded teaching model, not a driver or lock-free queue |

Earlier preparation exercises include a Python direct-mapped cache model, RISC-V assembly trace, Boolean and FSM models, and a SystemVerilog sequence detector. They are distinguished from full target-tested examples. Prior mathematical verification checked 8,191 bitstreams of lengths zero through twelve against an independent substring matcher and 65,536 saturating-adder reference inputs. These do not establish RTL synthesis correctness or board timing.

## Build a credible portfolio

Each project should contain a concise README, explicit requirements, an architecture or data-flow diagram, build instructions, test cases, and actual results. Include reproducibility details such as compiler/tool versions and configuration. Record limitations and future work. Teach yourself to explain every design decision; do not present reference solutions as your independent work.

Start with simulated sensor data -> fixed-size array -> defensive statistics -> modular project -> bounded rolling window. Next, attach a real sensor when you are able to verify the bus and sampling requirements. Add progressively more advanced scheduling, networking, power and wearable signal processing. The [project guide](ESE_Core/Projects.md) provides eight planned project specifications; a specification is not evidence an implementation is finished.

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

The original Study-Notes branch remains available while the consolidated English edition is being refined. The notes, code examples, and original projects have different maturity levels. Check each file's evidence before relying on a claim.
