# Master Prep — Embedded Systems Study Notes

**Independent graduate-study preparation · Computing fundamentals · Embedded systems engineering**

A structured self-study library connecting digital logic, computer organization, computer architecture, data structures and embedded-system design. It is primarily educational documentation with small host-executable demonstrations, not a complete product implementation or official course syllabus.

## Start here

| Topic | Notes | Focus |
| --- | --- | --- |
| Foundations | [Foundations.md](Foundations.md) | Learning map, terminology and shared fundamentals |
| Data structures | [Data Structures notes.md](Data%20Structures%20notes.md) | Data representation, algorithms and introductory programming examples (earlier draft) |
| Logic design | [Logic_Design.md](Logic_Design.md) | Boolean algebra, K-maps, combinational/sequential logic, counters, FSMs and HDL |
| Computer organization | [Computer_Organization_and_Design.md](Computer_Organization_and_Design.md) | Number representation, RV32I, datapaths, control, pipelines, cache and I/O |
| Computer architecture | [Computer_Architecture.md](Computer_Architecture.md) | Performance, Amdahl's law, prediction, memory systems, multicore and Roofline |
| Embedded systems | [ESE_Core/](ESE_Core/README.md) | Seven topic guides on firmware, RTOS, Linux, IoT, power, sensors/motors and programmable logic |

**Language:** The default `Study-Notes` branch uses primarily Traditional Chinese explanations with English technical terms. A separate [expanded English learning edition](https://github.com/Alex-Lin20031006/Master-Prep/tree/docs/embedded-learning-expansion-2026-12) is maintained on its own branch, with integrated workbooks and additional reproducible examples. It has **not** been merged into the default branch.

## What is available

- Structured notes, terminology, diagrams, worked examples, practice questions and source references.
- Small Python reference-model checks (numerical reasoning, response-time analysis, saturating arithmetic).
- A small C host example on decoding byte order, arithmetic overflow guards and bounded ring-buffer behavior.
- [Eight Mac-first project specifications](ESE_Core/Projects.md): requirements, proposed interfaces, milestones and acceptance tests. These describe **planned projects**, not completed portfolio implementations.

The educational examples and checks demonstrate the models and concepts they cover. They do not demonstrate an RTOS deployment, MCU device driver, FPGA implementation, hardware power measurement or target-device benchmark.

## Reproduce the host checks

The notes can be read directly on GitHub. To run the two standalone examples on this branch, use Python 3 and a C11-compatible compiler:

```bash
git clone --branch Study-Notes https://github.com/Alex-Lin20031006/Master-Prep.git
cd Master-Prep
python3 ESE_Core/examples/check_models.py
cc -std=c11 -Wall -Wextra -Werror ESE_Core/examples/firmware_core.c -o /tmp/firmware_core
/tmp/firmware_core
```

Both were independently rerun from the checked-in source:

```text
PASS: ESE arithmetic, RTA pass/fail cases, 65536 adder inputs
PASS: decode, overflow guard, ring full/empty/wrap-around
```

| Example | Scope |
| --- | --- |
| [check_models.py](ESE_Core/examples/check_models.py) | Arithmetic examples, response-time cases and 65,536 comparisons of saturating-adder behavior against a reference |
| [firmware_core.c](ESE_Core/examples/firmware_core.c) | Single-threaded C example with decoding, overflow checks, ring initialization/full/empty/wrap-around checks |

These are host/reference checks, not target-hardware tests. Do not disable assertions when running the examples. RV32I examples illustrate ISA concepts and do not run natively on Apple Silicon or Raspberry Pi's Arm hardware.

## Topic coverage

| Field | Preparation guide |
| --- | --- |
| Embedded system design | [GPIO, UART/I²C, interrupts, DMA and state machines](ESE_Core/01_Embedded_System_Design.md) |
| Real-time embedded systems | [Tasks, deadlines, scheduling and blocking](ESE_Core/02_Real_Time_Embedded_Systems.md) |
| Embedded software/Linux | [C, testing, POSIX, concurrency and Buildroot](ESE_Core/03_Embedded_Software_and_Linux.md) |
| IoT firmware | [Event-driven systems, networking and reliability](ESE_Core/04_IoT_Firmware_and_Industrial_IoT.md) |
| Low-power design | [Energy budgeting, sleep and power](ESE_Core/05_Low_Power_Embedded_Design.md) |
| Sensors and motors | [Calibration, ADC, filters, encoders and feedback](ESE_Core/06_Embedding_Sensors_and_Motors.md) |
| Programmable logic | [RTL, fixed point, pipelines, FIFO, CDC and timing](ESE_Core/07_Programmable_Logic_Embedded_Design.md) |

## Study and evidence policy

- Begin with fundamentals; predict and trace program behavior, then implement, test and explain.
- Distinguish coursework preparation, illustrative models, independently completed projects, and actual hardware measurement.
- Assumptions, worked examples and sources belong to each chapter. The [previous detailed study guide](https://github.com/Alex-Lin20031006/Master-Prep/blob/ec9cbb0c682ad19be4fbd2b6aa7f1e700ae69a42/README.md) retains the earlier source map and reading notes.
- Course mappings are informational and not a substitute for the applicable official degree requirements or advisor-approved plan. Public resources are cited within the notes; their original authors retain their terms. No repository-wide license is implied.
