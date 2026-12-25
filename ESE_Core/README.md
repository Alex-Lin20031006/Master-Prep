# Embedded Systems Engineering Study Guide

[Repository overview](../README.md) · [Portfolio project specifications](Projects.md) · [Graduate curriculum map](11_Graduate_Curriculum_and_Electives.md)

This is independent preparation for graduate coursework. It combines closely related concepts where possible and proceeds from simple examples to implementation and analysis. The English consolidation is underway; stable links point to the relevant content as it is merged into larger workbooks.

## Core subject map

| Course reference | Study topics | Notebook |
| --- | --- | --- |
| ECEN 5613 | Requirements, MCU/SBC/FPGA, GPIO, bus transactions, interrupts, DMA, FSM and bring-up | [Embedded System Design](01_Embedded_System_Design.md) |
| ECEN 5623 | Latency/deadlines, RM/EDF, response-time analysis, synchronization and ISR/task boundaries | [Real-Time Embedded Systems](02_Real_Time_Embedded_Systems.md) |
| ECEN 5813 + 5713 | C testable modules, memory, POSIX, concurrency, drivers, Embedded Linux and Buildroot | [Embedded Software and Linux](03_Embedded_Software_and_Linux.md) |
| ECEN 5823 + ECEN 5773 extension | BLE, MQTT, resilient networking, OTA and industrial contexts | [IoT Firmware and Industrial IoT](04_IoT_Firmware_and_Industrial_IoT.md) |
| ECEN 5833 | Power, energy, battery, regulator, sleep modes and physical design | [Low Power Embedded Design](05_Low_Power_Embedded_Design.md) |
| ECEN 5853 | Calibration, ADC, aliasing, filter, encoder, motor and PI feedback | [Sensors and Motors](06_Embedding_Sensors_and_Motors.md) |
| ECEN 5863 | RTL, pipeline, FIFO, clock domain crossing, reset and static timing | [Programmable Logic Embedded Design](07_Programmable_Logic_Embedded_Design.md) |
| Additional architecture preparation | Startup, memory maps, bus, cache, architecture selection and system budgets | [Embedded Systems Architecture](08_Embedded_Systems_Architecture.md) |
| Cross-disciplinary | Requirements, testing, fault handling, measurement and reproducible research | [Verification and Reliability](09_Verification_and_Reliability.md) |
| Specialization | Wearable sensing, windowing, embedded inference, BLE, energy and privacy | [Wearable Systems and Embedded AI](10_Wearable_Systems_and_Embedded_AI.md) |
| Elective preparation | Computer security, PCB and signal integrity, OS, computer vision, compilers, scalable systems and formal verification | [Graduate Curriculum and Electives](11_Graduate_Curriculum_and_Electives.md) |

The department's [ESE page](https://www.colorado.edu/ecee/academics/graduate-programs/professional-masters/embedded-systems-engineering-and-internet-things) and [graduate catalog](https://catalog.colorado.edu/graduate/colleges-schools/engineering-applied-science/programs-study/electrical-computer-and-energy-engineering/) are the authoritative curricular scope. Earlier review indicated any five core courses, plus additional ESE and open graduate electives. Confirm the catalog year and approved degree plan. This guide covers the seven original subject areas; it does not claim that every course is required or that any listed version of a course is offered in Spring 2027. ECEN 5773 is a related industrial extension, not an asserted mandatory sequence with 5823.

## Recommended reading order

1. [Computing Foundations and C/C++](../C_Programming_and_Debugging.md): types, memory, functions, build, test and version control.
2. [Data Structures](../Data%20Structures%20notes.md), [Logic Design](../Logic_Design.md), [Computer Organization](../Computer_Organization_and_Design.md): representation, algorithms, timing, instruction execution and memory.
3. [Electronics and Signals](../Electronics_and_Signals.md), hardware integration and architecture: circuits, physical measurement and peripheral interfaces.
4. Real-time and embedded operating systems: release, execution, deadline, blocking, concurrency and resources.
5. Networking and power: communication, delivery semantics, sleep, measurement and recovery.
6. Signal processing and wearable systems: sampling, calibration, windows, inference and responsible use.
7. Programmable logic: spatial parallelism, timing and verification. Explore advanced subjects only after the relevant fundamentals.
8. In every stage, use the verification guide and portfolio exercises to turn concepts into test evidence.

## Mac-first laboratory route

| Environment | Good starting work | What it does not establish |
| --- | --- | --- |
| Native macOS | C/C++, Python models, CMake, Git, local host tools | Hardware timing, bare-metal interrupts, physical power |
| Linux VM or remote Linux | Linux-specific process, device and build workflows | Compatibility with a course-specific x86-64 image on ARM64 |
| University lab/remote machines | Instructor-specified EDA and x86-64 workflows | Access or suitability before checking with the department |
| Development board | Sensors, actual buses, interrupt and power measurement | System reliability without appropriate tests |

The public Spring 2026 ECEN 5713 page previously specified an x86-64 host. ECEN 5833 references Altium, and older ECEN 5853 materials include platform details that may have changed. Treat these as compatibility risks, not confirmed Spring 2027 requirements. Ask instructors before purchasing equipment.

## Reproducible examples

Run from the repository root:

```sh
python3 ESE_Core/examples/check_models.py
python3 ESE_Core/examples/check_practical_models.py
cc -std=c17 -Wall -Wextra -Wpedantic -Wconversion -Werror ESE_Core/examples/host_stats_lab.c -o /tmp/host_stats_lab
/tmp/host_stats_lab
cc -std=c11 -Wall -Wextra -Werror ESE_Core/examples/firmware_core.c -o /tmp/firmware_core
/tmp/firmware_core
```

The existing numerical examples and C host examples were previously exercised in the preparation environment. Separate reference calculations validate mathematical models, not real hardware or actual RTL. Full P1–P8 projects are specifications, not completed implementations. No Buildroot build, target RTOS benchmark, complete network deployment or board measurement is asserted.

## Evidence standard

- Draw the data pathway, state transitions and failure behavior before coding.
- State each assumption, unit, capacity, timing bound and input/output contract.
- Distinguish average latency from hard real-time guarantees.
- Distinguish volatile, atomic operations and mutex synchronization.
- Distinguish radio/link delivery guarantees from application-level deduplication.
- For energy, specify the rail, voltage, time fraction and measurement setup.
- Check models against independent references; validate hardware against datasheets, instrumentation and test results.
- Cite authors' open course materials, standards, primary research and vendor documentation. Label original examples. Where source access was limited (for example CTMS motor model), describe precisely what was checked.
- In project reports, separate actual results from planned features.

## A useful weekly study cycle

With roughly 11–15 hours available per week, allocate 3 hours to reading and worked examples, 5–7 hours to independent implementation and debugging, 2–3 hours to tests and documentation, and 1–2 hours to English explanations and review. Adjust based on actual course deadlines. Do not move ahead just because a chapter was read: use the checklist and explain the result without copying.
