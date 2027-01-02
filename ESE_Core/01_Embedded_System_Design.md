# Embedded System Design and Peripheral Driver Engineering

**Translate requirements into reliable firmware, interface transactions, bounded event handling and demonstrable hardware integration.**

[Study guide](README.md) · [Computing foundations and C](../C_Programming_and_Debugging.md) · [Architecture](08_Embedded_Systems_Architecture.md) · [Electronics](../Electronics_and_Signals.md) · [Verification](09_Verification_and_Reliability.md)

This is independent preparation for embedded system design. It starts with an application-independent architecture and then explains peripheral registers, GPIO, UART, SPI, I2C, timers, interrupts, DMA, drivers and bring-up. For exact register addresses, electrical limits, initialization, and pin configuration, always use the actual target's reference manual and board schematic. Code examples are host-side models unless explicitly stated.

## 1. Requirements and system decomposition

An embedded computer processes events in a physical or distributed environment. Correctness often includes output values, timing, resources, recovery and energy. A result delivered after a required deadline may be incorrect even if numerically perfect.

```mermaid
flowchart LR
  A["Sensor or input"] --> B["Peripheral and driver"]
  B --> C["Validated acquisition"]
  C --> D["Processing and state"]
  D --> E["Output adapter"]
  E --> F["Indicator or report"]
  G["Timing and resource policy"] --> C
  G --> D
  H["Diagnostics"] --- D
  classDef hardwareStage fill:#DBEAFE,stroke:#2563EB,color:#10223D;
  classDef logicStage fill:#DCFCE7,stroke:#15803D,color:#143B24;
  class A,B,E,F hardwareStage;
  class C,D logicStage;
```

| Requirement | Vague statement | Illustrative testable version |
| --- | --- | --- |
| Function | Read temperature | Accept one sequence-numbered sample every 100 ms |
| Timing | Report quickly | Update status within 20 ms of accepting a high sample |
| Fault | Never crash | Enter SENSOR_FAULT if no valid sample for over 500 ms |
| Resource | Use little RAM | A 32-record fixed-capacity queue; report dropped records |
| Evidence | Testing succeeded | Save inputs, expected/actual results and firmware version |

Distinguish delay from physical change to report, which includes sensor response and sampling wait, from delay after accepting a sample. All numerical specifications here are teaching assumptions, not recommended values for a particular physical system.

### Worked E1: end-to-end timing budget

Assume a 100 ms sample period, sensor conversion bounded by 8 ms, queue wait by 3 ms, computation by 2 ms, and output update by 1 ms. A physical change just after a sample may wait nearly 100 ms. Serial delay bound = 100+8+3+2+1=114 ms under stated assumptions. A 50 ms deadline cannot be met merely by optimizing the 2 ms computation. If sample period becomes 20 ms and the remaining bounds stay valid, estimate becomes 34 ms. Shared interference, blocking, sensor dynamics and jitter must be added or shown accounted for.

### Select an implementation platform

| Platform | Strength | Constraint |
| --- | --- | --- |
| MCU (microcontroller) | Integrated CPU, memory, timers and peripheral control; can support low energy | Limited RAM/Flash, hardware-specific interfaces |
| SBC (single-board computer) | Rich OS, network, filesystem, application frameworks | Scheduler and storage variability, power |
| SoC (system-on-chip) | Multiple processing and peripheral functions integrated on one chip | Architecture, memory domains and software ecosystem vary |
| FPGA | Configurable parallel hardware and clocked data paths | HDL, constraints and implementation tools |

A platform may combine several of these categories. A Linux SBC can be a useful gateway or driver-learning system; it is not the same as bare-metal MCU firmware. The host (developer's computer) and target may use different ISA, ABI, OS, endianness or memory map. Select a cross toolchain matched to the actual target.

## 2. Memory-mapped I/O and register behavior

The CPU exchanges information with memory and peripherals via buses/interconnects. Some peripherals are controlled through memory-mapped I/O (MMIO): particular addresses have device-defined read/write semantics. These addresses must not be accessed in a host program as if they were local RAM.

| Register property | Question to ask |
| --- | --- |
| Address and offset | Where is the documented register in the peripheral? |
| Width and alignment | Which access widths are permitted? |
| Reset value | What is the state after the specified reset? |
| Field encoding | What values and bits mean specific states? |
| Access type | Read/write, read-only, read-to-clear, write-one-to-clear, etc. |
| Reserved fields | What value/access policy is required? |
| Sequence | Must clocks be enabled or another action occur first? |
| Side effect | Does reading or writing change other hardware state? |

### Read-to-clear and write-one-to-clear

```mermaid
flowchart TD
  A["CPU or debugger access"] --> B{"Register semantics"}
  B --> C["Ordinary read/write: stored value changes"]
  B --> D["Read-to-clear: read may clear event"]
  B --> E["Write-one-to-clear: ones acknowledge bits"]
  B --> F["Other device-specific effects"]
  classDef cautionStage fill:#FEF3C7,stroke:#B45309,color:#452B12;
  class D,E,F cautionStage;
```

| Mode | Read behavior | Write behavior (if supported) |
| --- | --- | --- |
| R/W | Return current state | Set writable fields |
| RO | Return status | Not a normal writable field |
| RC | Return then clear specified state | Consult manual |
| W1C | Consult readable-field behavior | A written 1 clears corresponding bit; 0 leaves it |
| W1S | Consult readable-field behavior | A written 1 sets corresponding bit; 0 leaves it |

Suppose a register consists solely of W1C flags, with value 101. Bits 2 and 0 indicate events. Acknowledge only bit 0 by writing 001, producing 100, assuming no new concurrent event. Writing 000 leaves 101. A normal read-modify-write operation STATUS |= 001 reads 101, writes 101, and accidentally clears both flags. This is a teaching model; real mixed-access registers may have additional field behavior and simultaneous-event rules.

| Before | Operation | Read/written value | After |
| --- | --- | --- | --- |
| RC 101 | First read | 101 | 000 |
| RC 000 | Second read | 000 | 000 |
| W1C 101 | Write mask | 001 | 100 |
| W1C 101 | Read OR mask then write | 101 | 000 |

A debugger's register view may itself read a read-sensitive register. When a flag unexpectedly disappears, verify which software or debug action accessed it. For pure W1C, direct mask write can be appropriate where the manual specifies it; never copy a generic sequence onto mixed R/W and W1C fields.

### Worked E2: field masking in ordinary C data

Set bits 6:4 of an ordinary 32-bit configuration value to 5, preserving all other bits. The field mask is binary 111 shifted left by four positions, and the encoded value is 5 shifted left by four.

```c
#include <stdint.h>
#include <stdio.h>

static uint32_t configure(uint32_t reg) {
    const uint32_t mask = UINT32_C(7) << 4;
    return (reg & ~mask) | (UINT32_C(5) << 4);
}

int main(void) {
    if (configure(UINT32_C(0xFFFF)) != UINT32_C(0xFFDF)) {
        return 1;
    }
    puts("PASS: field replaced");
    return 0;
}
```

Masking ordinary RAM is not the same as a real register write. Use dedicated set/clear registers where applicable and respect prescribed access width, semantics and synchronization.

volatile can require particular accesses to be treated as observable according to the C implementation and compiler. It does not automatically make read-modify-write atomic, ensure a lock, order other memory, perform a DMA cache maintenance operation, or provide hardware memory barriers. Use platform-specified register helpers and synchronization.

### Startup and memory

A typical bare-metal startup configures the initial execution state, initializes .data and .bss, performs required clock and pin setup, and calls main. A Linux-based platform may additionally run firmware, bootloader, kernel and user-space initialization. The exact sequence and responsibilities vary by target. See the architecture notebook for a detailed boot and memory-map model.

**Worked E3:** 32 KiB RAM, 8 KiB static, three 2 KiB stacks, 6 KiB buffers and 4 KiB reserve: 32-8-6-6-4=8 KiB remains in this model. Check linker map and actual stack demand, including interrupt nesting. Total free heap bytes do not guarantee that a contiguous request of that size succeeds.

## 3. GPIO, pin multiplexing, and digital electrical interfaces

A GPIO pin can often be configured as input, output, or another peripheral function. The pin multiplexer selects function; direction and electrical settings select behavior. Check voltage domain, current limits, pull-up/down options, open-drain/push-pull behavior, output speed and whether the pin is shared with debug/clock/reset.

```mermaid
flowchart LR
  A["Software register"] --> B["Pin multiplexer"]
  C["Timer or serial peripheral"] --> B
  B --> D["Digital output or input path"]
  D --> E["Physical pin and load"]
```

An input must have a defined logic level. A floating input is not a reliable zero. Electrical switch contacts may bounce; logic can debounce with a timed stable-state rule. Use a pull resistor appropriate to voltage, device leakage, and rise-time needs. Never drive a motor or relay directly from a GPIO output; consult the hardware circuit design and ratings.

### Debounce worked trace

A sampled input sequence is 0,0,1,0,1,1,1. Require three consecutive samples of the opposite level before changing stable state. Starting at 0, first isolated 1 does not change output; the run of three final 1 values changes stable state at the last sample. At 1 ms sampling, this is a bounded rule for observed samples, not a guarantee about unobserved contact behavior.

### Debug pin selection

If firmware writes an output but the physical pin does not change, check in order: correct board/pin map; peripheral clock and reset state; mux and electrical direction; register write semantics; conflicting peripheral ownership; wiring and measurement. A correct CPU register value alone does not prove a signal reaches the pin.

## 4. UART: asynchronous serial communication

UART encodes a serial frame using configured baud rate, data bits, parity and stop bits. In a typical 8N1 binary UART frame there is one start bit, eight data bits, no parity, and one stop bit. This is ten transmitted bits for each eight payload bits, ignoring gaps and higher-level overhead.

```mermaid
flowchart LR
  A["Idle"] --> B["Start"]
  B --> C["Data bits 0 through 7"]
  C --> D["Stop"]
  D --> E["Idle or next frame"]
```

```text
Simplified 8N1 ordering (common LSB-first configuration)

idle  start    d0 d1 d2 d3 d4 d5 d6 d7   stop
 1      0      [ eight payload bits ]     1
```

Use appropriate voltage levels and interface circuitry. Logic-level UART is not automatically electrically compatible with RS-232 or RS-485. Both endpoints must agree on baud and framing; TX/RX routing and a compatible reference are needed.

**Worked E4:** 115,200 baud, 8N1: ideal payload rate 115,200/10=11,520 bytes/s. A continuous 40-byte packet requires 400/115,200=3.472 ms. If a consumer may stop for 20 ms, a continuously arriving stream could produce approximately 230.4 bytes during that gap, so allow at least 231 plus margin for phase, bursts and the actual effective buffer capacity. A physical ring with 256 slots but one reserved slot holds only 255 bytes.

Common faults: framing mismatch, incorrect pin mux, electrical-level mismatch, overrun due to slow consumption, buffer wrap, blocking debug output in an ISR. Distinguish a byte-receive error from an application message decode error.

## 5. SPI: clocked peripheral transactions

SPI transfers data with a clock and data lines. Common signals are SCK, MOSI, MISO and chip select (names and directions vary). A controller selects a peripheral and clocks data. Some devices transfer simultaneously in both directions; some use a half-duplex or device-specific mode.

| Signal/setting | Role |
| --- | --- |
| SCK | Clock driven by controller in common configuration |
| MOSI | Controller-to-peripheral data |
| MISO | Peripheral-to-controller data |
| CS | Select a device; polarity and timing depend on interface |
| CPOL | Idle clock level |
| CPHA | Which clock edge samples data relative to phase |
| Bit order | MSB-first or LSB-first per device |

```mermaid
flowchart LR
  A["SPI controller"] -->|SCK| B["Selected sensor"]
  A -->|MOSI and CS| B
  B -->|MISO| A
```

Unlike a single universal device register protocol, each peripheral's datasheet defines its command, address, dummy bytes, response, chip-select behavior, maximum clock rate and other constraints. Some sensors combine read/write flags with the address; do not assume a specific flag for all devices.

**Worked transaction:** An illustrative device requires one command byte, one dummy byte and two returned data bytes (32 clocks total) at 4 MHz. Transfer clock time = 32/4,000,000=8 µs. It excludes chip-select setup/hold, driver/DMA overhead and extra device latency. Use the target timing diagram to check exactly which response bytes correspond to the requested data.

| Symptom | Possibilities to check |
| --- | --- |
| Always 0xFF or 0x00 | Unselected device, missing power, lines pulled, pin mapping, read command |
| Repeated wrong pattern | CPOL/CPHA, bit order, field width, response offset |
| Works at slow speed only | Timing limits, signal integrity, electrical configuration |
| First byte right, rest wrong | Chip-select boundaries, burst register behavior, dummy bytes |
| Stalls forever | Completion/interrupt/DMA state, timeout and driver error paths |

Use a verified register such as an identification register when the actual manual provides one. Save logic analyzer traces on real hardware, but do not claim hardware observation from the host mock.

### Worked SPI example: trace a real register read before touching hardware

For a concrete sensor example, consider the ADXL345 three-axis accelerometer (not a hardware requirement for your project). Its [Rev. G datasheet, pp. 14–16 and 27](https://www.analog.com/media/en/technical-documentation/data-sheets/adxl345.pdf) defines four-wire SPI with clock idle high, CPOL=1/CPHA=1 (mode 3), data updated on falling edges and sampled on rising edges. The specified 5 MHz maximum assumes the stated electrical loading and timing conditions; select the clock from the actual board requirements. The manufacturer [no-OS command definitions](https://github.com/analogdevicesinc/no-OS/blob/main/drivers/accel/adxl345/adxl345.h) confirm the command fields: bit 7 = read (1) or write (0); bit 6 = multiple-byte transfer (1); bits 5:0 = register address. This is a device protocol, not an SPI-wide convention.

In four-wire full-duplex SPI, each transmitted byte also clocks one received byte, even if one direction is irrelevant. For a **burst read** (one transaction addressing consecutive registers), the controller sends a single command, then clocks the six measurement bytes. For this device there is no extra turnaround byte to discard after the command. To start at DATAX0 (0x32), combine 0x80 | 0x40 | 0x32 = 0xF2, and keep CS low for all seven bytes.

| Byte index | MOSI (controller transmits) | MISO (controller receives, invented example) | Meaning |
| ---: | --- | --- | --- |
| 0 | F2 | ignore | Read command; no measurement in this position |
| 1 | 00 | 2C | DATAX0, low byte |
| 2 | 00 | 01 | DATAX1, high byte |
| 3 | 00 | 38 | DATAY0, low byte |
| 4 | 00 | FF | DATAY1, high byte |
| 5 | 00 | 00 | DATAZ0, low byte |
| 6 | 00 | 01 | DATAZ1, high byte |

The six transmitted zero bytes are filler used to generate clock edges, not six additional discarded receive bytes. The sensor's response comes **during** those clocks. A full-duplex API that returns seven bytes includes the ignored first byte; an API that separately returns only the payload may instead return six. Know the API contract before choosing an array index. At 2 MHz, 7 × 8 / 2 MHz = 28 µs of ideal clock time, before chip-select setup/hold, software overhead and scheduling. If an API automatically toggles CS between its write and read calls, a command-only call followed by a separate receive call is not this transaction.

Assuming the sensor is configured for right-justified signed output (check DATA_FORMAT first), join each low/high pair as u = low + 256 × high. Interpret as signed by subtracting 65536 if u ≥ 32768. In C, perform the assembly and signed subtraction in a type wide enough for 65535 and −65536 (for example, int32_t), rather than relying on unsigned wrap or an out-of-range signed conversion. The invented raw X/Y/Z counts are +300 (0x012C), −200 (0xFF38), +256 (0x0100). See [ADI AN-1077, data construction](https://www.analog.com/en/resources/app-notes/an-1077.html) for format and scale; counts are not acceleration in g until the configured sensitivity and calibration are applied. Do not assume the host is little-endian or cast an arbitrarily aligned byte buffer into a signed integer pointer.

**Build and test before connecting a board.** First trace the complete TX/RX bytes for a single-byte DEVID read (command 0x80, expected device byte 0xE5), then a six-byte burst. Write a mock that checks the exact command, CS boundaries and length and returns the invented seven-byte RX sequence, with an arbitrary nonzero ignored first byte. Confirm all three signed values; independently test payload FF FF 80 FF 00 01 (−1, −128, +256), negative limits supported by the selected configuration, short/incomplete response, and unchanged output on transport failure. Try the deliberate wrong offset, swapped high/low bytes and missing multibyte bit; the checks must fail. A physical FIFO read can also change device state; consult the datasheet's p. 21 FIFO retrieval rules, including the required 5 µs gap before the next FIFO or FIFO-status read. A retry after uncertain execution is not automatically safe.

**Engineering evidence:** A successful host mock establishes command construction, response alignment and signed decoding only. On actual hardware, capture CS, SCK, MOSI and MISO over the entire transaction; confirm clock mode, byte count, setup/hold and register response against the manual. Record board, configuration, tool settings and failed cases; separately validate data freshness, physical scale and sensor calibration.

## 6. I2C: addressing, acknowledgment, and transactions

I2C uses SDA and SCL and normally open-drain signaling with pull-up resistors. Open-drain outputs actively pull low; high is established by the pull-up. Choose pull-up and interface voltage according to all connected devices, bus capacitance and the chosen speed mode.

A common 7-bit device address is distinct from the byte sent on the bus containing that address and the R/W bit. Driver APIs vary: some accept a 7-bit address and some expect a shifted address. Always read API documentation.

### Worked D7: register-pointer read

Illustrative transaction: START, address+write, register pointer, repeated START, address+read, read two bytes, NACK final byte, STOP.

```mermaid
sequenceDiagram
  participant M as Controller
  participant S as Sensor
  M->>S: START + address W
  S-->>M: ACK
  M->>S: Register pointer
  S-->>M: ACK
  M->>S: Repeated START + address R
  S-->>M: ACK
  S-->>M: Data byte 0
  M->>S: ACK
  S-->>M: Data byte 1
  M->>S: NACK + STOP
```

Five 8-bit byte transfers each include one ACK/NACK clock, so 45 clocks; at 400 kHz the ideal clock time is 112.5 µs. This excludes START/STOP timing, stretch, repeated software scheduling, arbitration and driver overhead. Verify the actual peripheral's required transaction; an I2C transfer can NACK for multiple reasons.

| Event | Record |
| --- | --- |
| Valid transaction | Device ID/address, operation, length, request ID, timestamp |
| NACK | Phase and error policy |
| Timeout | Deadline, status and recovery |
| Bus busy/error | Which documented condition occurred |
| Old data | Data-ready and sequence/timestamp status |

I2C specification defines electrical/transaction requirements and modes. The peripheral's device datasheet specifies the register protocol. If something hangs, do not blindly keep retrying forever; check safe target-specific recovery steps and actual waveform.

### Electrical estimate

An RC pull-up with total capacitance 100 pF and resistance 4.7 kΩ has approximate 30%–70% rise time 0.8473 RC≈398 ns for a simple first-order model. This is slower than the 300 ns Fast-mode maximum, although it meets the 1000 ns Standard-mode maximum rise-time requirement alone. The actual mode also specifies other electrical and timing limits.

#### Worked D7a: choose a pull-up using both electrical limits

A pull-up resistor does two opposing jobs. When the output transistor releases a line, the resistor charges its capacitance toward the supply. When any device pulls low, the resistor supplies current that the device must sink. A smaller resistor charges faster but is harder to pull low. A larger resistor is easier to pull low but charges slower. Choose a **range**, not a universal “correct” resistor.

| Term | Meaning |
| --- | --- |
| Bus capacitance (C_b) | Effective capacitance of one line, including device pins, wiring, board traces, connectors and measurement setup |
| Rise time (t_r) | Time for the released line to rise from 30% to 70% of its supply in this model |
| Sink current (I_OL) | Current a device is guaranteed to handle at its specified low output voltage (V_OL) |
| Effective pull-up resistance (R_p) | Combined parallel pull-ups on that line; treat SDA and SCL separately |

For a first-order RC rise from zero, the time to reach fraction f of the supply is -RC ln(1-f), so the difference between the 70% and 30% threshold times is RC ln(0.7/0.3) ≈ 0.8473 RC. The upper resistance limit is R_max = t_r(max)/(0.8473 C_b). At low voltage the pull-up current is (V_pullup - V_OL)/R_p; to stay within the guaranteed sink capability at the specified V_OL(max), require R_min = (V_pullup(max) - V_OL(max))/I_OL. Use the weakest participating device's guarantees and the appropriate mode. For actual electrical details consult [NXP UM10204 Rev. 7, table 10 and §7.1](https://www.nxp.com/docs/en/user-guide/UM10204.pdf) and [TI SLVA689A, §2](https://www.ti.com/lit/an/slva689a/slva689a.pdf).

**Fictional design:** a 3.3 V ± 0.1 V pull-up rail, worst-case bus capacitance 140 pF per line, Fast-mode 300 ns maximum rise time, all devices guaranteed to sink 3 mA at V_OL ≤ 0.4 V under the stated conditions.

- R_min = (3.4 - 0.4)/0.003 = 1000 Ω.
- R_max = 300 ns/(0.8473 × 140 pF) ≈ 2529 Ω.
- With a ±5% resistor tolerance, compare the *lowest* possible resistance with R_min and the *highest* with R_max.

| Nominal resistor | Worst-case rise time | Required sink at 0.4 V, worst case | Result in this model |
| --- | ---: | ---: | --- |
| 820 Ω | 102 ns | 3.85 mA | Fails sink guarantee |
| 2.2 kΩ | 274 ns | 1.44 mA | Passes both checks |
| 3.3 kΩ | 411 ns | 0.96 mA | Fails rise time |
| 4.7 kΩ | 585 ns | 0.67 mA | Fails rise time |
| Two 4.7 kΩ in parallel | 293 ns | 1.34 mA | Passes, with little rise-time margin |

An assembled board may already have pull-ups; adding a breakout module can change the effective resistance, even when its firmware does not change. Two equal 4.7 kΩ pull-ups on one line give 2.35 kΩ nominal, not 9.4 kΩ. The table's current is the current required to hold the line at 0.4 V with maximum supply voltage and minimum resistance, not a measurement of actual average battery current. At a larger 400 pF capacitance and the same other assumptions, R_max ≈ 885 Ω, below R_min: no single passive resistor satisfies both limits. Consider reducing capacitance, a supported slower mode or an appropriately engineered bus arrangement; do not just keep reducing resistance.

**Independent practice and acceptance checks.** Calculate the permitted interval again at 200 pF. Then evaluate a nominal 1.5 kΩ ±5% part, and explain why evaluating only nominal values can give a false pass. Answer: R_max ≈ 1770 Ω; the actual range 1425–1575 Ω stays inside 1000–1770 Ω. Worst-case rise ≈ 267 ns and current ≈ 2.11 mA at 0.4 V. Independently build a small calculator with positive finite input validation and an explicit “no feasible interval” result. Test the boundary, no-overlap case, and parallel combination; test the rise-time and sink-current constraints separately: 820 Ω passes rise time but fails the sink check; 3.3 kΩ does the opposite. Reversing either inequality must break at least one test. For a real board, record device and mode specifications, supply, component tolerance, measured 30%–70% rise and low level on *both* lines with a suitable oscilloscope, and compare with all required electrical/timing limits. A decoded logic-analyzer transaction alone does not establish analog margin. The table is a calculation, not a measured board or validated sensor design.

See the [power delivery and signal integrity workbook](05_Low_Power_Embedded_Design.md).

## 7. Timer, capture, compare, PWM and scheduling

A hardware timer counts clock ticks, often after a prescaler. A compare event occurs when the count matches a value. Input capture records the counter value at an event; output compare can affect an output at a specified count. PWM uses periodic switching, often by comparing counter and duty value.

**Worked E5:** Timer input 48 MHz; PSC=47 so division 48; tick=1 MHz. Up-counter counts 0..ARR=999 inclusive, 1000 ticks. Update = 1 kHz. For this specified mode, f_update=f_timer/((PSC+1)(ARR+1)). Do not apply the formula to center-aligned modes or special clock multiplier rules without consulting the actual timer manual.

### Worked E5a: a requested rate may not fit the timer exactly

A **prescaler** divides the timer input clock; the **auto-reload register (ARR)** sets the last count in this simple up-counter model. For fixed division D = PSC+1, define N = ARR+1 (ticks per period). The nominal period is D × N / f_timer and the nominal rate is f_timer / (D × N). N must be an integer. This is **timer quantization**: the requested real-valued period is mapped to a legal discrete count.

Use an ideal 48 MHz timer input and a requested 44,100 Hz periodic event (an illustrative signal-sampling rate, not a wearable requirement). Calculate N_ideal = f_timer / (D × f_request), then evaluate both neighboring legal integer counts. Choose the one with the smaller absolute rate error. If neither fits, evaluate the closest legal endpoint or change D. For a fixed D, the rate decreases monotonically with N, so no more distant count can have smaller error.

| PSC | Tick clock | N_ideal | Candidate N | Nominal rate (Hz) | Signed error (Hz) |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 47 | 1 MHz | 22.6757 | 22 | 45,454.545 | +1,354.545 |
| 47 | 1 MHz | 22.6757 | 23 | 43,478.261 | -621.739 |
| 0 | 48 MHz | 1088.4354 | 1088 | 44,117.647 | +17.647 |
| 0 | 48 MHz | 1088.4354 | 1089 | 44,077.135 | -22.865 |

For PSC=0, select ARR=1087, not 1088; the nominal rate error is about +400 ppm (parts per million: signed difference divided by requested rate, multiplied by one million). For PSC=47, select ARR=22. A finer tick can improve resolution if the required period still fits. Do not merely round N_ideal if your requirement is closest frequency: for a 1000 Hz tick and request of 410 Hz, rounded N=2 yields 500 Hz (90 Hz error), whereas N=3 yields 333.333 Hz (76.667 Hz error). The latter has the smaller absolute error. If the requirement is closest **period** rather than frequency, the optimization objective changes.

**Practice:** With a 16-bit ARR and 48 MHz input, request a 10 Hz update. At PSC=47 the ideal N is 100,000, beyond the 65,536-count upper bound. Find a legal prescaler and exact rate. Check: PSC=95 produces 500 kHz, ARR=49,999 gives 50,000 ticks and exactly 10 Hz in the nominal model. When the target clock or divider is not exact, calculate and report the remaining error instead of promising exact timing.

On STM32, consult [ST AN4776 Rev. 5, §1.2.2 and §2.6](https://www.st.com/resource/en/application_note/an4776-generalpurpose-timer-cookbook-stmicroelectronics.pdf) and the chosen MCU reference manual for actual clock-tree, prescaler/reload limits (including special cases such as ARR=0), repetition count, preload and update-event behavior. Nominal quantization error is distinct from oscillator tolerance and software/interrupt latency or jitter. For hardware evidence, measure the event interval or an appropriate timer output with a suitable reference, and distinguish a timer event from the time the application actually handles it.

**PWM example:** In this ideal up-counting model, a compare value of 250 yields 250 active ticks out of 1000 if the configured output mode is active for count < compare. The nominal duty cycle is 25%. Other output modes, polarity, zero/full duty and update behavior differ.

**Input capture example:** A full-range 16-bit up-counter runs at 1 MHz. Two captures occur at 65,000 and 464, with a known elapsed interval strictly less than 65,536 ticks (one complete counter period). The unsigned modular interval is (464−65000) mod 65536 = 1000 ticks = 1 ms. A longer gap needs an extended timestamp or independently reliable wrap tracking.

### Worked E5b: elapsed time and deadline comparisons across counter wrap

A **free-running counter** returns to zero after its maximum value. Let M be the number of distinct counter values (0 through M−1) in a fixed, continuously advancing up-counter mode. The remainder of elapsed ticks is the forward modular distance: if now ≥ start, use now−start; otherwise use M−start+now. It is the true elapsed time only if the two observations are ordered and the true elapsed interval is known to satisfy 0 ≤ elapsed < M. Neither the register width alone nor the order of the displayed values establishes that bound.

| Counter M=256 (illustrative 8-bit full-range), start | Now | True elapsed ticks | Modular elapsed |
| ---: | ---: | ---: | ---: |
| 250 | 1 | 7 | 7 |
| 5 | 9 | 4 | 4 |
| 5 | 9 | 260 | 4 |
| 5 | 5 | 256 | 0 |

The third row has exactly one counter wrap but elapsed exceeds a full period. Merely knowing "at most one wrap" is not a sufficient general interval guarantee. The raw pair 5 and 9 cannot distinguish the second and third histories. Record an explicit bound (or a wider timebase) instead of guessing that a small difference means a short delay. At 1 MHz the full-range 16-bit period is 65.536 ms, not 65.535 ms.

**C integer semantics.** If start and now are valid `uint16_t` captures from a full-range 16-bit counter, the expression `(uint16_t)(now - start)` obtains the modulo-65,536 difference. On many C targets, the subtraction of the two 16-bit operands is promoted to signed `int`; with start=65000 and now=464, an int capable of representing all uint16_t values gives −64,536, not 1000. The conversion of this result back to `uint16_t` is intentional and well-defined modulo 65,536. It is not equivalent to comparing the promoted subtraction directly with a timeout. A narrower hardware reload modulus is different: for ARR=999 (M=1000) and captures 998 and 3, elapsed=5 ticks in the bounded model, not 64,541 from a uint16_t conversion. Compute the forward distance using the actual modulus and arithmetic wide enough for its range, with a fixed timer configuration and coherent snapshots. See WG14 [C11 draft N1570, §§6.2.5, 6.3.1.1, 6.3.1.3 and 6.3.1.8](https://open-std.org/jtc1/sc22/wg14/www/docs/n1570.pdf) for unsigned arithmetic, integer promotions, conversion and usual arithmetic conversions, and [ST AN4776 Rev. 5](https://www.st.com/resource/en/application_note/an4776-generalpurpose-timer-cookbook-stmicroelectronics.pdf) for timer modes and reload behavior.

**Timeout versus ordering.** A relative timeout of D ticks (0 ≤ D < M) can be evaluated as modular_elapsed ≥ D if the actual elapsed time since start stays strictly below M until the decision is made. With M=256, start=250, D=10, expiry is at raw count 4. Polling at raw 250, 3, 4, 5 yields elapsed 0, 9, 10, 11 and expired false, false, true, true. Comparing now ≥ 4 directly would incorrectly report expiry at start. A threshold can be missed if the system polls only after an entire counter period has passed; use a wider clock or supported timeout API rather than relying on a wrapped remainder in that case.

Sometimes two wrapped timestamps are given without a known earlier/later ordering, such as a current tick and a scheduled deadline. For an even M, assume their true signed separation is strictly between −M/2 and +M/2. Let d=(now−deadline) mod M, in [0,M−1]. d=0 means equal, 0<d<M/2 means now is later, M/2<d<M means earlier, and d=M/2 is ambiguous. At M=256, deadline=4, now=132 is exactly half the range, so this model cannot tell which is later. The ordering rule requires the half-period separation bound; the relative elapsed rule above requires a known start and the full-period elapsed bound. These are different contracts. See [RFC 1982 §§3.1–3.2](https://www.rfc-editor.org/rfc/rfc1982.html) for analogous power-of-two serial-number ordering; it does not establish an MCU timer's clock, rollover, or concurrency behavior. On RTOS targets prefer the documented timing APIs, such as FreeRTOS [xTaskCheckForTimeOut](https://github.freertos.org/Documentation/02-Kernel/04-API-references/03-Task-utilities/10-xTaskCheckForTimeOut) with its associated timeout state, especially if repeated blocking and wakeups must share one budget.

**Independent practice:** Draw the last three counter values and first four after wrap for M=256. Fill the timeout decision table yourself. Build an abstract model in two ways: first simulate elapsed ticks by advancing a separate unbounded counter; then implement modular distance and the half-range ordering rule. Compare only within each stated contract, test equality, before/at/after expiry, durations 0 and M−1, exactly half range, reload M=1000, and an intentionally ambiguous full-period delay. Verify that plain timestamp comparison fails across rollover and using a full-width cast for an ARR-limited timer is wrong. In hardware, establish that the timebase runs through the interval (sleep, reset, prescaler/reload changes and asynchronous capture reads matter); use the target's documented overflow handling or a coherent extended timestamp if longer observation gaps are allowed. A host arithmetic trace is not evidence of hardware timing.

### Relative delay causes drift

A task performs computation for 7 ms then sleeps 100 ms. Under the simplified model the next release occurs about 107 ms after the previous. For a 100 ms fixed-rate release, compute the next absolute deadline/release time and sleep until it, with a policy for missed releases.

```mermaid
flowchart LR
  A["Release at scheduled time"] --> B["Run bounded work"]
  B --> C{"Before next release?"}
  C -->|Yes| D["Wait until absolute release"]
  D --> A
  C -->|No| E["Record overrun and apply policy"]
  E --> A
```

A general-purpose host OS does not guarantee exact timing. An RTOS delay API has specified tick resolution and timing/scheduling conditions. See [Real-Time Embedded Systems](02_Real_Time_Embedded_Systems.md) for schedulability and blocking analysis.

## 8. Polling, interrupts, DMA and ownership

Polling repeatedly examines status. An interrupt is hardware signaling that causes an interrupt service routine (ISR) to execute with target-defined priorities and masking behavior. DMA moves data between supported endpoints under configuration with little per-byte CPU handling. Choose according to event rate, latency requirements, power, resource budget and complexity.

| Method | Advantage | Cost and cautions |
| --- | --- | --- |
| Polling | Simple state machine | CPU time and power, potential delay between polls |
| Interrupt | Respond to asynchronous event without continuous polling | ISR time, priority, synchronization and nesting |
| DMA | Reduced per-byte CPU copying | Setup, completion, ownership, bus use, cache maintenance |
| Timer-triggered DMA | Regular acquisition with less CPU scheduling | Hardware-specific triggers and buffering |

A DMA completion is not always equivalent to a peripheral having finished all electrical activity (for example, a serial transmitter may still be sending). Check status defined for the actual driver.

```mermaid
flowchart TD
  A["Peripheral event"] --> B["Bounded ISR captures necessary status"]
  B --> C["Queue or task notification"]
  C --> D["Worker handles processing"]
  C --> E["Full or overflow policy"]
  D --> F["Result and diagnostics"]
  E --> F
  classDef realtimeStage fill:#DBEAFE,stroke:#2563EB,color:#10223D;
  classDef recoveryStage fill:#FEE2E2,stroke:#B91C1C,color:#611A1A;
  class B,C realtimeStage;
  class E recoveryStage;
```

Avoid unbounded loops, blocking calls, arbitrary mutex use and expensive formatted logging in an ISR. Use only APIs documented as suitable for that context and interrupt priority range. Sometimes callbacks execute in task context rather than an ISR; determine the actual execution context before choosing synchronization.

### Worked E6a: one interrupt notification does not mean one sample

An interrupt is a request for service, not automatically a record of every physical event. A simple **edge-triggered** source signals a transition; a **level-sensitive** source signals while a condition remains asserted. An event latch with just one pending bit can merge multiple events before service (**coalescing**). A level held asserted may lead to more service attempts until the source condition is resolved. Actual edge capture, status clearing, masking, and re-pending semantics depend on the peripheral and interrupt controller.

On Cortex-M, [CMSIS-Core 6.3.0 NVIC documentation](https://arm-software.github.io/CMSIS_6/v6.3.0/Core/group__NVIC__gr.html) distinguishes pending, enabled and active states; clearing the controller's pending state does not itself remove data from a peripheral FIFO. Do not assume the interrupt-controller pending bit is a sample counter. At the software layer, [Zephyr 4.2.0 workqueue documentation, Work Item Lifecycle](https://docs.zephyrproject.org/4.2.0/kernel/services/threads/workqueue.html) explains that repeat submissions of an already queued work item are combined, and the handler may submit itself again to divide work into bounded stages.

**Fictional sensor model:** a FIFO holds four records; it drops new records when full, counting each drop. A successful insertion sets a one-bit worker notification. During a scheduled service opportunity, the worker handles at most two records, in arrival order; if the FIFO remains nonempty, it keeps a notification pending for another service opportunity. Each batch of arrivals occurs before service in the same row. These are deliberately serialized model operations, not an ISR-safe implementation.

| Step | New records | FIFO before service | Worker opportunity | Consumed | FIFO after | Pending | Cumulative drops |
| --- | --- | --- | --- | --- | --- | ---: | ---: |
| 1 | A, B, C | A, B, C | No | — | A, B, C | 1 | 0 |
| 2 | D, E | A, B, C, D | Yes | A, B | C, D | 1 | 1 (E) |
| 3 | None | C, D | Yes | C, D | Empty | 0 | 1 |

Five generated records, four delivered records, one explicit drop and two worker runs. The notification means **work remains**, not four individual notifications. If the worker clears its notification after step 2 and never arranges another opportunity, C and D remain unread despite no new data arriving. Conversely, retrying only because a stale flag remains set can cause needless service attempts.

**Engineering contract:** use the FIFO occupancy or another documented source-of-truth for records, and preserve the invariant generated = delivered + queued + dropped for this model. Keep service bounded (a batch limit); arrange continuation when records remain and account for every overflow. A real device may overwrite old records, have sticky status, supply only a watermark, or not expose an exact drop count; record what is actually observable. Clearing a flag and checking for new work are not atomic by default: a record arriving between the last check and sleeping can be missed. Establish a target-specific race-free notification/acknowledgment protocol, checking device register semantics, interrupt configuration, synchronization, execution context and submission return values. An unprotected Boolean or volatile alone is not that protocol.

**Practice:** use capacity 3, arrivals per step 2, 2, 0, 0, service budgets 0, 1, 1, 1. Label the records A–D. Predict each queue state, notification and overflow before building a small independent host model. Check: A, B, C delivered in order, D dropped, queue empty, three worker runs. Try zero service budget, capacity 1, a burst above capacity, and a final service opportunity with no new arrivals. A mutant that clears the notification without arranging continuation must fail a backlog test. A mutant that counts worker calls instead of records must fail a two-record batch test. Then add one injected arrival at every boundary between observation and notification/acknowledgment; identify which transition requires synchronization. On a real board, compare generated or sequence-numbered test records with received records, documented overflow indication, ISR count and worker count, and measure worst-case service latency. The abstract trace does not prove a hardware interrupt implementation, real data rate or power consumption.

### Worked E6: burst buffer sizing

Producer supplies one record each ms. Consumer stops for 30 ms. Roughly 30 records accumulate; phase and endpoint events can add one. If the consumer resumes at the same 1000 records/s, it cannot reduce backlog. At a recovery rate 1500/s, the approximate net drain rate is 500/s, so 30 queued records need about 60 ms. This simple constant-rate model does not account for short bursts, priority interference or further stalls.

### Double buffering

With two acquisition buffers, a DMA engine can fill one while the CPU processes another, when the architecture supports this. Ownership is a protocol.

```mermaid
flowchart LR
  A["Available buffer"] --> B["DMA owns buffer"]
  B --> C["Completion and publication"]
  C --> D["CPU owns completed buffer"]
  D --> A
```

Publishing an index from an ISR or thread needs appropriate ordering so data are ready before the consumer sees it. If a cache is not coherent with DMA, use platform-defined memory attributes or correct clean/invalidate procedures and alignment. A normal volatile counter alone does not establish that DMA and CPU can safely share a buffer.

## 9. Design a driver abstraction

A driver is the software boundary that translates a logical device operation into the required register/bus transactions. Separate device protocol, platform-specific transport and application interpretation.

```mermaid
flowchart LR
  A["Application state machine"] --> B["Sensor driver API"]
  B --> C["Transport adapter"]
  C --> D["Mock transport on host"]
  C --> E["Target SPI or I2C implementation"]
  classDef apiStage fill:#DCFCE7,stroke:#15803D,color:#143B24;
  class B,C apiStage;
```

| Layer | Responsibility |
| --- | --- |
| Application | When to sample, what the result means, what to do on failure |
| Device driver | Register protocol, ID/configuration, field decoding |
| Transport adapter | Submit a documented bus transaction, handle platform status |
| Hardware abstraction | Pin, clock, interrupt/DMA and peripheral API configuration |

For each operation specify success result, failure status, input/output ownership, maximum allowed length, time bound, retries, and whether callers can use it concurrently.

### Board-free C driver contract

The following model uses a fake transport; it does not access any actual GPIO/MMIO. The sample format is two little-endian bytes. On failure the output remains unchanged.

```c
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>

enum status { OK, NACK, TIMEOUT, BAD_ARGUMENT };

typedef enum status (*read_fn)(void *ctx, uint8_t reg,
                               uint8_t *data, size_t len);

static enum status read_sample(read_fn read, void *ctx, uint16_t *out) {
    uint8_t data[2] = {0u, 0u};
    if (read == NULL || out == NULL) {
        return BAD_ARGUMENT;
    }
    enum status rc = read(ctx, UINT8_C(0x10), data, sizeof data);
    if (rc != OK) {
        return rc;
    }
    *out = (uint16_t)((uint16_t)data[0] |
                      ((uint16_t)data[1] << 8));
    return OK;
}

struct fake_context {
    enum status result;
    unsigned calls;
};

static enum status fake_read(void *ctx, uint8_t reg,
                             uint8_t *data, size_t len) {
    struct fake_context *f = ctx;
    if (f == NULL || reg != UINT8_C(0x10) || len != 2u) {
        return BAD_ARGUMENT;
    }
    ++f->calls;
    if (f->result != OK) {
        return f->result;
    }
    data[0] = 0x34u;
    data[1] = 0x12u;
    return OK;
}

#define CHECK(x) do { \
    if (!(x)) { \
        fprintf(stderr, "FAIL: %s\n", #x); \
        return 1; \
    } \
} while (0)

int main(void) {
    struct fake_context context = {OK, 0u};
    uint16_t sample = 0u;
    CHECK(read_sample(fake_read, &context, &sample) == OK);
    CHECK(sample == UINT16_C(0x1234));
    context.result = NACK;
    CHECK(read_sample(fake_read, &context, &sample) == NACK);
    CHECK(sample == UINT16_C(0x1234));
    context.result = TIMEOUT;
    CHECK(read_sample(fake_read, &context, &sample) == TIMEOUT);
    CHECK(sample == UINT16_C(0x1234));
    CHECK(read_sample(NULL, &context, &sample) == BAD_ARGUMENT);
    CHECK(context.calls == 3u);
    puts("PASS: mocked sensor success and failures");
    return 0;
}
```

This mock assumes the transport fills exactly len bytes on success. The driver does not automatically retry; policy belongs at a chosen layer, with explicit limits. In real code validate actual transfer count and convert status according to the transport API. This model is single-threaded; a real platform transport can have more complex ownership and cancellation requirements.

### Worked D9a: a timeout does not always mean the sensor did nothing

The host output parameter and a device's internal state are different things. In the previous fake driver, a failed call leaves the caller's sample unchanged. That does **not** establish that the device's FIFO, event flags or configuration remained unchanged.

| Term | Meaning |
| --- | --- |
| Idempotent operation | Repeating the operation has the same intended effect on state as doing it once (under the specified conditions) |
| Destructive read | Reading changes device state, such as removing a FIFO item or clearing a flag |
| Ambiguous completion | The host cannot establish whether the requested device-side operation took effect |
| Resynchronization | Re-establish a trustworthy shared state using a documented recovery protocol |

Reading a stable identification register with no side effects can usually be retried after a transient transport fault within a bounded policy. A changing measurement register may return a newer observation even if reading has no side effect. Reading a FIFO, acknowledging a flag or triggering a conversion can change device state; repeating the same bus request may perform a second logical operation. An error code alone is not proof of no effect. See [Linux I2C/SMBus fault codes](https://docs.kernel.org/i2c/fault-codes.html) for the distinction between transient faults, retryable operations and faults needing recovery.

**Fictional teaching device:** the FIFO contains complete sequence-numbered samples A=72, B=75, C=80. A read removes exactly one sample as soon as the device accepts it. A successfully received response includes all bytes of that sample. There is one host owner, no new arrivals in this trace, and no automatic retry below the driver. These are model assumptions, not a particular sensor protocol.

| Attempt outcome | Device FIFO afterward | Host evidence | Safe next decision in this model |
| --- | --- | --- | --- |
| Definite no execution (e.g., mock fault before delivery) | A, B, C | No sample delivered; verified no pop | Retry once if budget remains |
| Success | B, C | Complete A, verified result | Publish A once |
| Timeout after device pops A | B, C | No complete, trustworthy sample | Mark uncertain; do not publish or silently retry |
| Blind retry after that timeout succeeds | C | B | A was lost, even though the retry succeeded |

Start with host output=60 and published_count=0. If the first timeout has unknown completion, the real FIFO might still be A,B,C **or** B,C. The host cannot distinguish those cases from the timeout report. Keep output=60 only as the previous value, return an explicit uncertain status, keep published_count=0, and prevent it from being advertised as a fresh sample. A retry budget of two attempts limits duration/traffic, but cannot by itself establish exactly-once sample acquisition.

**Design the API contract.** Distinguish OK with a complete verified sample, NO_EFFECT proven by the adapter, and UNCERTAIN when the device-side effect cannot be ruled out. A second attempt is allowed only after NO_EFFECT and within the same overall time/attempt budget. On UNCERTAIN stop ordinary acquisition until the device-specific recovery procedure succeeds; record continuity as unknown. If the protocol cannot recover the missing data, begin a new stream epoch with an explicit gap rather than inventing sequence numbers or repeating the last valid BPM. A real adapter must derive these statuses from its documented guarantees; do not arbitrarily rename every NACK as NO_EFFECT. Treat partial data, status flags, overflow, retries in lower layers and asynchronous timeout/cancel completion explicitly.

A concrete wearable example is the [MAX30102 data sheet, Rev. 1, FIFO registers and read flow, printed pp. 13–17](https://www.analog.com/media/en/technical-documentation/data-sheets/max30102.pdf): the FIFO cursor advances during sample retrieval, and the device supports a documented pointer-based reread mechanism. This is not the same as repeatedly reading an ordinary identification register. Use the actual data sheet, configured sample width, cursor state, retention/overflow policy and serialized ownership before relying on such recovery. The fictional model above neither implements that mechanism nor establishes real MAX30102 timing or physiological accuracy.

**Independent practice.** Begin with sequence numbers 10,11,12 and old host output=99. A definite no-effect failure is followed by a complete response for sample 10. What remains? Answer: 11,12; publish 10 exactly once. If instead the first call took effect but the response was lost, the caller may not know whether 10 was removed. Output stays 99 but is not fresh; return uncertainty and enter recovery. Build a mock that can fail on either side of the pop and compare the remaining queue, delivered samples, number of attempts and output validity with a simple independent oracle. Inject a short response after the first byte as well as a failure before the pop. Confirm a blind-retry mutant fails the ambiguous-completion case. Verify a second definite no-effect failure exhausts the two-attempt budget without changing the FIFO. Test a timeout before completion whose side effect is unknown to the host, as well as a successful recovery boundary with a new epoch; never count an old output as a valid measurement. On a target, collect transaction and error traces with the actual transport contract before claiming no loss or duplication.

## 10. Finite-state machines, fault recovery, and watchdogs

State is not just the latest sampled value. Define the system's operating state, relevant events, allowed transitions and outputs, with explicit priority for faults and recovery conditions.

```mermaid
stateDiagram-v2
  [*] --> Normal
  Normal --> Alarm: threshold reached
  Alarm --> Normal: below reset threshold
  Normal --> SensorFault: sample timeout
  Alarm --> SensorFault: sample timeout
  SensorFault --> Normal: valid recovery criterion
```

An illustrative hysteresis rule turns an indicator on at a measured temperature of at least 30 °C and off only below 28 °C. This avoids frequent transitions near a single threshold. Example sequence 27,30,29,28,27.9 produces off,on,on,on,off. A sensor fault changes behavior under its own rule and should not be treated as a numerically valid low temperature.

Valvano/Yerraballi's publicly available Chapter 10, Table 10.2, presents a four-state traffic-signal controller. Read the original table to observe that state determines both outputs/time and next-state selection. A learning exercise is to model the transition timing as timer events, then test the invariant that conflicting green indications never occur. This is a state-machine reference model, not instructions to deploy a real safety-critical traffic controller.

A watchdog should be serviced only when meaningful health/progress conditions are satisfied. An independent task that services it regardless of main work health can defeat its purpose. Recover reset cause and initialize output behavior according to the product's documented requirements. A watchdog is not a replacement for timing analysis, robust drivers or safety design.

### Worked E10a: keep a valid configuration through an interrupted save

A wearable may need to remember a sampling rate after a reset. RAM alone does not provide persistence. **Nonvolatile storage** retains information without power, but a write may be interrupted. A **torn write** is an incomplete storage operation; the bytes left behind need not form a valid record. Ordinary flash often requires erasing a larger unit before programming it. Erasing the only valid copy before saving its replacement creates a window in which neither version is recoverable.

Use a two-slot *teaching model* for one synthetic configuration, not a flash-driver implementation. Each slot is in an independent erase unit and stores a format identifier, generation number, length, payload (here a sampling rate), integrity check over the header and payload, and a separate commit indication. Assume one serialized writer, nonwrapping generations, reliable reads of the untouched slot, durable ordered completion of storage operations, and a storage contract that rejects any incomplete new record (including an interrupted erase or commit indication). An interrupted erase may also leave a still-valid older record; it must not produce a valid newer one. These are model assumptions, not universal flash guarantees.

Start with slot A committed at generation 7, 100 samples/s, and slot B committed at generation 6, 50 samples/s. Save 20 samples/s at generation 8 in B, preserving A until the replacement is committed. Boot recovery first validates format, bounded length, allowed settings, commit indication and integrity, then chooses the highest valid generation.

| Power loss at this stage | Slot A | Slot B | Restored sampling rate |
| --- | --- | --- | ---: |
| Before erasing B | g7 valid | g6 valid | 100 samples/s |
| While erasing B or immediately after | g7 valid | older or invalid | 100 samples/s |
| During body/header write | g7 valid | incomplete | 100 samples/s |
| Body and check written, commit not complete | g7 valid | g8 uncommitted | 100 samples/s |
| New g8 commit durable | g7 valid | g8 valid | 20 samples/s |
| Power lost before success is reported to caller | g7 valid | g8 valid | 20 samples/s |

The **commit point** is the storage event after which recovery may expose the new version, not the moment the caller sees a success message. If a reset happens after this point but before acknowledgment, read back the recovered state rather than assuming that the save failed. After reboot, determine the active slot by scanning valid records; do not rely on an active-slot variable that existed only in RAM. The next update targets the other slot. If neither record is valid, signal missing/corrupt configuration and use a documented safe fallback or refuse to start. A tied or ambiguous generation needs an explicit recovery policy; this exercise deliberately excludes wraparound.

Real flash needs driver-specific erase/program alignment, error detection and completion guarantees. A CRC can catch many accidental corruptions but can collide, does not authenticate data, and alone cannot guarantee that a write is atomic. A commit marker placed in an unsupported programming unit or read without checking errors can invalidate this model. Check the actual chip manual and errata for interrupted writes, ECC, permitted reprogramming, endurance, erase size, execution stalls and brownout behavior. Prefer a documented, tested storage library instead of inventing a flash format for production. For security-sensitive counters, keys or configuration, also specify authenticated protection, rollback/replay policy and recovery; this simple sampling-rate example is not such a mechanism.

**Independent host exercise:** write a fake persistent store with two slots, explicit durable stages, and a reset that discards all RAM state. Inject a reset before/during each stage, including a cut after durable commit but before acknowledgment. Check that recovery returns exactly the last committed configuration, never an uncommitted one. Repeat across successive updates starting from two valid slots and from an empty store. Deliberately change the target to the current active slot, and separately remove the commit check; your tests should catch lost or premature configuration. Include bad length, invalid sampling rate, failed integrity check and both slots invalid cases. When implementation moves to hardware, repeat power-interruption tests under the actual storage contract; this host model does not prove electrical resilience.

For a practical example of the ordering principle, [Zephyr NVS documentation](https://docs.zephyrproject.org/latest/services/storage/nvs/nvs.html) describes writing data before metadata and ignoring records with missing or invalid metadata on initialization; its optional payload CRC is separate. [ST AN4894 Rev. 12 (July 2026), EEPROM emulation robustness](https://www.st.com/content/st_com/en/technical-documents/an4894-how-to-use-eeprom-emulation-on-stm32-mcus-stmicroelectronics_asset/chunk-003-topic-an4894-high-cycle-data-area-of-flash-memory.html) explains device-dependent interruption, CRC/ECC, recovery and real-time limitations. This two-slot trace is an original simplified contract, neither an implementation of Zephyr NVS nor a guarantee for the STM32 part you will use.

## 11. Board bring-up and debugging practice

Before connecting hardware, read its schematic, supported supply, pin assignments, debug interface and peripheral datasheets. The [power/PCB notebook](05_Low_Power_Embedded_Design.md) covers controlled low-voltage board bring-up and appropriate measurements.

| Stage | Evidence |
| --- | --- |
| Host baseline | Testable core with deterministic synthetic samples |
| Build target | Correct ISA/ABI/toolchain and linker memory map |
| Electrical baseline | Documented voltage/current conditions, board inspection |
| Reset and clock | Stable target startup |
| Minimal application | Verified debug or low-risk observable output |
| One peripheral | Identification or documented transaction, bounded error paths |
| Integration | Sample timing, queue behavior, reporting, recovery |
| Resource tests | Actual stack/memory use, timing and energy under specified workloads |

Maintain a known-good firmware version and record changes one at a time. If a defect appears after combining modules, test each interface with a mock and a known small hardware transaction. Host unit tests can verify arithmetic, parser bounds and state logic; they cannot measure digital edges, bus arbitration, actual interrupt latency, EMI or physical operating conditions.

### Portfolio stages

- Write a portable C sensor statistics core with explicit validation and fixed capacity.
- Factor acquisition behind a fake adapter. Simulate valid results, NACK, timeout and stale completions.
- Add a release schedule and bounded queue; demonstrate full/backpressure behavior with a host reference.
- Use a compatible documented sensor and development board when available; verify waveform and transaction.
- Record actual build commands, test inputs, logic traces (when measured), version, data model, resource evidence, and limitations.

See [P1](Projects.md#p1) for the planned virtual sensor and firmware core. Do not put device credentials or sensitive personal recordings into public logs.

## 12. Exercises and worked answers

1. At 9600 baud, 8N1, what is the ideal serialization time for 50 bytes?
2. Given timer input 16 MHz, PSC=15, desired update 2 kHz in simple up-counter mode, what ARR?
3. Why can volatile int count; count++; still produce a race?
4. A periodic task works 7 ms then sleeps 100 ms. How can you reduce drift?
5. A pure W1C register contains 101; what write acknowledges only bit 2? What result under no concurrent event?
6. SPI transfer has one command, one dummy and three data bytes at 2 MHz. Ideal active clock duration?
7. I2C register read as above reads four instead of two data bytes. At 400 kHz, ideal clock duration?
8. A buffer receives 400/s with no consumption for 50 ms. What minimum approximate payload records accumulate?
9. A full-range 16-bit up-counter at 1 MHz captures values 65530 and 14; the true elapsed interval is known to be less than 65,536 ticks. Interval?
10. Why should a mocked driver success not establish actual bus reliability?

<details><summary>Answers</summary>

1. 50×10/9600 = 52.083 ms.
2. Tick rate 1 MHz. Need 500 ticks, ARR=499.
3. Increment is a read, add and write. Another agent can interleave; volatile does not provide atomicity or synchronization.
4. Track absolute release times and apply an explicit overrun policy. Scheduler jitter remains.
5. Write 100. Result 001 under these assumptions.
6. 5×8 / 2 MHz = 20 µs, excluding additional timing.
7. Three addressing/register bytes plus four data bytes = seven byte transfers, 63 clocks; 157.5 µs excluding timing extras.
8. 20 records in the constant-rate approximation; allow phase and burst margin, and check effective capacity.
9. (14-65530) mod 65536 = 20 ticks = 20 µs.
10. The mock exercises specified application/driver behavior, not electrical signals, peripheral configuration or device timing.

</details>

## 13. Primary sources and verification limits

- [Lee & Seshia, Introduction to Embedded Systems](https://ptolemy.berkeley.edu/books/leeseshia/): public cyber-physical system foundations and modeling.
- [Valvano/Yerraballi, UT Austin Embedded Systems E-Book](https://users.ece.utexas.edu/~valvano/Volume1/E-Book/): Chapters 6, 7 and 12; [Chapter 11 UART](https://users.ece.utexas.edu/~valvano/Volume1/E-Book/C11_SerialInterface.htm), [Chapter 10 FSM](https://users.ece.utexas.edu/~valvano/Volume1/E-Book/C10_FiniteStateMachines.htm), Table 10.2 original example.
- [NXP I2C bus specification UM10204](https://www.nxp.com/docs/en/user-guide/UM10204.pdf): addressing, signaling, acknowledgments and timing by mode.
- [Arm CMSIS-SVD register semantics](https://arm-software.github.io/CMSIS_5/SVD/html/elem_registers.html) and [CMSIS-Core](https://arm-software.github.io/CMSIS_6/latest/Core/index.html): memory-mapped device descriptions and architecture interfaces; actual target manual is required.
- [Microchip Register Bit Types](https://onlinedocs.microchip.com/oxy/GUID-7A87AF7C-8456-416F-A89B-41F172C54117-en-US-10/GUID-28A3C34B-707C-4315-8908-0B68D7C5BE72.html): examples of device-defined register access behavior.
- [Practical numerical models](examples/check_practical_models.py) and [check_models.py](examples/check_models.py): host teaching calculations.

All hardware values are explicit teaching assumptions. The sample C programs have no physical register addresses. Complete board validation remains separate from the host examples, and full projects are planned until implemented and tested.
