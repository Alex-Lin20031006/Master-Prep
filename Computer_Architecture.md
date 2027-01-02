# Computer Organization, Architecture, and Embedded Systems

> **Purpose:** Understand how source code becomes processor activity, how processors move data, and how to choose and evaluate an architecture for a real embedded product. This workbook integrates the former Computer Organization and Design, Computer Architecture and Embedded Systems Architecture notebooks. Start with Parts I–II before committing to hardware or performance claims. For CU Boulder ECEN 5803 preparation, see the [ECEN catalog](https://catalog.colorado.edu/courses-a-z/ecen/); this is preparation, not a claim to reproduce any semester's full syllabus.

[Back to the study roadmap](README.md) | [C programming](C_Programming_and_Debugging.md) | [Embedded system design](ESE_Core/01_Embedded_System_Design.md) | [Verification](ESE_Core/09_Verification_and_Reliability.md)

## Learning route

| Stage | What to learn | Evidence of understanding |
| --- | --- | --- |
| I. Representation and organization | Bits, logic, ISA, calling conventions, datapath, I/O | Trace an array sum from C to register values |
| II. Architecture and performance | CPI, pipelining, cache, VM, parallel execution | Calculate speedup and simulate cache traces |
| III. Embedded integration | MCU boot, memory layout, interrupts, DMA, budgets, accelerators | Build a documented architecture for a wearable logger |
| IV. Lab and review | Reproduce examples, measure cautiously, solve problems | A testable report with baseline and limitations |

A good starting mental model: a processor is not a C interpreter. The compiler translates your source into operations the instruction set exposes. The processor implements these with state, arithmetic circuits, memory and timing. A compiler, linker, runtime, operating system and device can all affect behavior. GHz is just one input to a performance model.

```mermaid
flowchart LR
    SRC["C source"] --> CC["Compiler"]
    CC --> ASM["Assembly and object code"]
    ASM --> LINK["Linker"]
    LINK --> IMG["Executable or firmware image"]
    IMG --> CPU["CPU instructions, registers, and control"]
    CPU <--> MEM["Memory hierarchy"]
    CPU <--> IO["Peripherals and I/O"]
    CPU --> OBS["Measure time, energy, and correctness"]
```

## Part I — Computer organization

<a id="org-01"></a>
<a id="arch-01"></a>

### 1. Four layers of machine design

| Layer | Question | Example |
| --- | --- | --- |
| Instruction set architecture (ISA) | What operations and architectural state are visible to software? | RV32I instructions, registers and exceptions |
| Microarchitecture | How is the ISA implemented? | Pipeline depth, execution units, branch prediction |
| Memory architecture | How are instructions and data supplied? | SRAM, cache, DRAM, TLB |
| System architecture | How do processors and devices cooperate? | DMA, multicore, buses, power domains |

A CPU is a processor core or processor; an MCU is a microcontroller with a processor and integrated memory/peripherals. An SoC integrates multiple system components, potentially including a CPU, GPU, memory controllers and many peripherals. These terms overlap in product marketing; consult the actual block diagram.

RISC does not mean every instruction takes one cycle. CISC does not automatically mean slower. Identical ISAs can have very different internal execution hardware; identical C source can produce different dynamic instruction counts on different targets.

**Warm-up:** To add 7 and 5, place values into registers, select an arithmetic operation, compute 12, then save the result. This requires no disk or network. The processor still needs instructions, temporary state and a clock or other sequencing mechanism.

<a id="org-02"></a>

### 2. Representation: bits, integers, addresses and floating point

Bits themselves are not signed or unsigned. Instructions and language types determine interpretation.

| Representation | n-bit range | 8-bit example |
| --- | --- | --- |
| Unsigned | 0 through 2^n − 1 | 0 through 255 |
| Two's complement | −2^(n−1) through 2^(n−1) − 1 | −128 through 127 |

For two's complement, the most significant bit has negative positional weight. In mathematical notation:

$$x=-b_{n-1}2^{n-1}+\sum_{i=0}^{n-2}b_i2^i$$

**O1. Encode −18 in eight bits.** +18 is `00010010`. Complement each bit to get `11101101`, then add one to get `11101110`. The weights give −128+64+32+8+4+2 = −18. Sign-extend to 16 bits as `11111111 11101110`; zero extension instead gives +238. The same bytes can represent different values in different contexts.

| Addition in 8 bits | Low result | Interpretation |
| --- | --- | --- |
| Unsigned 255 + 1 | 0x00, carry out | Modulo 256 unsigned result 0 |
| Signed 100 + 60 | 0xA0, no carry out | Mathematical 160 is out of range; low bits decode as −96 |
| Signed −1 + 1 | 0x00, carry out | Correct mathematical result 0, no signed overflow |

**Carry and signed overflow are different.** In fixed-width two's-complement hardware, equal-sign operands producing an opposite-sign result indicate signed overflow. C signed arithmetic outside its representable range has undefined behavior; do not rely on a particular wraparound. Unsigned operations have modular semantics, subject to the usual integer promotions.

Sensor application: the bytes 0xEE, 0xFF can represent signed −18 in a little-endian 16-bit field. If the sensor's format is signed, treating the same field as an unsigned integer yields 65518.

#### 2.1 Addressing, alignment and endianness

Assume byte-addressed memory and a four-byte element at array index i. Its byte address is base+4i. A pointer conveys a C element type, so C pointer arithmetic already incorporates its size. Assembly byte offsets do not.

Store 0x12345678 starting at 0x1000:

| Address | Little endian | Big endian |
| --- | --- | --- |
| 0x1000 | 78 | 12 |
| 0x1001 | 56 | 34 |
| 0x1002 | 34 | 56 |
| 0x1003 | 12 | 78 |

Endianness changes the order of bytes in a multi-byte object, not the bits within a byte. Four-byte natural alignment means an address divisible by four. Misaligned access behavior depends on the ISA, execution environment, and address type; an unaligned C pointer cast can be invalid even if the processor can load unaligned data.

**O13. Cross-layer example.** A little-endian uint16_t array starts at 0x2000 and holds 0x1234, 0x5678. Bytes at 0x2000–0x2003 are 34 12 78 56. Element 1 is at 0x2002. If x10 holds the base, RV32I `lhu x11, 2(x10)` yields 0x00005678. A byte load reads a different amount. Element 2 would begin at 0x2004, but it is only legal to read if the array actually contains it.

**Lab 1 — inspect the representation safely.** Save as inspect_bits.c; assumes eight-bit bytes and availability of uint32_t.

```c
#include <inttypes.h>
#include <limits.h>
#include <stdint.h>
#include <stdio.h>

int main(void) {
    _Static_assert(CHAR_BIT == 8, "Requires 8-bit bytes");
    uint32_t value = UINT32_C(0x12345678);
    const unsigned char *bytes = (const unsigned char *)&value;
    for (size_t i = 0; i < sizeof(value); ++i) {
        printf("%02x%s", (unsigned int)bytes[i],
               i + 1 == sizeof(value) ? "\n" : " ");
    }
    uint32_t flags = 0;
    flags |= UINT32_C(1) << 3;
    printf("set bit 3: %" PRIu32 "\n", flags);
    flags &= ~(UINT32_C(1) << 3);
    printf("clear bit 3: %" PRIu32 "\n", flags);
    return 0;
}
```

```sh
cc -std=c11 -Wall -Wextra -Werror inspect_bits.c -o inspect_bits
./inspect_bits
```

Expected on little endian: 78 56 34 12; then 8 and 0 in the labeled outputs. Big endian reverses the first line. Character-type access to object representation avoids an incompatible typed-pointer alias. A bit mask changes logical bits independently of byte order. When defining a wire protocol, encode bytes explicitly instead of transmitting a C struct with unspecified padding.

#### 2.2 Fixed point and IEEE 754 binary32

Fixed-point representation combines an integer with a documented scale. Raw 2534 at 0.01 degrees per count gives 25.34 °C. It makes resolution controllable; the programmer must budget range, rounding, intermediate width and saturation or rejection.

For IEEE binary32, s is one sign bit, E is an eight-bit exponent and F is a 23-bit fraction. Normal values are

$$(-1)^s(1+F/2^{23})2^{E-127},\qquad 1\le E\le254.$$

| E | F | Meaning |
| --- | --- | --- |
| 0 | 0 | Signed zero |
| 0 | Nonzero | Subnormal: (−1)^s (F/2^23) 2^−126 |
| 1–254 | Any | Normal |
| 255 | 0 | Signed infinity |
| 255 | Nonzero | NaN |

**O2. Encode 13.25.** 13.25 = 1101.01₂ = 1.10101₂ × 2³. Sign=0; biased exponent=130=10000010; fraction=10101000000000000000000. Hex word 0x41540000. Do not confuse the word with its byte order. Decimal 0.1 is generally not exact in binary floating point. Use tolerances derived from the problem, not an arbitrary universal epsilon. C float is not required by every implementation to use binary32.

**New application:** A milli-g accelerometer uses a signed 16-bit count. Adding 128 maximal positive samples requires 4,194,176; a signed 16-bit sum is too narrow. A signed 32-bit accumulator covers this bound including 128 × −32768 = −4,194,304. Define rounding for averages; integer division truncates toward zero in C. Fixed-point arithmetic saves a floating representation only when scale and range are appropriate.

<a id="org-03"></a>

### 3. Logic, registers and timing

| Component | Type | Purpose |
| --- | --- | --- |
| Adder | Combinational | Add current inputs |
| Multiplexer | Combinational | Select an input |
| Decoder | Combinational | Decode a binary selector |
| Register | Sequential | Save data at an appropriate timing event |
| Finite-state machine | Sequential system | Choose output and next state from state/input |

A full adder receives A, B and carry-in.

$$Sum=A\oplus B\oplus C_{in},\quad C_{out}=AB+C_{in}(A\oplus B)$$

Here + means Boolean OR and juxtaposition means AND. A=1, B=0, carry-in=1 yields sum=0 and carry-out=1, binary 10. A ripple-carry adder chains these; carry propagation limits speed. Other adders reduce this delay using additional hardware.

```mermaid
flowchart LR
    CLK["Clock"] -.-> R1["Launching register"]
    CLK -.-> R2["Capturing register"]
    R1 --> L["Combinational logic"]
    L --> R2
```

Simplified register-to-register setup constraint (ignoring additional uncertainty):

$$T_{clk}\ge t_{clk\to Q}+t_{logic,max}+t_{setup}$$

**O3.** clk-to-Q=30 ps, logic max=180 ps, setup=40 ps. Minimum modeled period=250 ps; ideal upper frequency=4 GHz. Actual design also checks minimum delay/hold, skew, uncertainty, process/voltage/temperature corners and legal clocks. Changing a frequency setting cannot make a failing physical path magically meet timing.

For gate simplification, state machines and RTL practice, read [Logic design](Logic_Design.md).

<a id="org-04"></a>

### 4. ISA and RV32I instructions

We use RV32I as a transparent teaching ISA. It is not the native Arm ISA on the Mac M2 or Raspberry Pi 3.

RV32I provides thirty-two 32-bit integer registers x0–x31. Reading x0 returns zero, writes to it are discarded. The program counter (PC) identifies the instruction. In base RV32I without compressed instructions, ordinary sequential instructions advance the PC by four bytes. Multiplication and division instructions are in the M extension, not base RV32I.

| Instruction | Effect |
| --- | --- |
| add x5, x6, x7 | x5 receives the low 32 bits of x6+x7 |
| addi x5, x6, -3 | x5 receives x6−3, modulo 2³² |
| lw x5, 8(x6) | Load a 32-bit value at x6+8 |
| sw x5, 8(x6) | Store low 32 bits of x5 at x6+8 |
| beq x5, x6, label | Change PC to target if values equal |
| jal x1, label | Save return PC and jump |
| lhu x5, 2(x6) | Load an unsigned 16-bit value, zero extending |
| lh x5, 2(x6) | Load a signed 16-bit value, sign extending |

**O4. Encode addi x5, x0, 13.**

| Bit positions | Field | Bits |
| --- | --- | --- |
| 31:20 | imm | 000000001101 |
| 19:15 | rs1 | 00000 |
| 14:12 | funct3 | 000 |
| 11:7 | rd | 00101 |
| 6:0 | opcode | 0010011 |

(13 << 20) OR (5 << 7) OR 0x13 = 0x00D00293. Little-endian memory holds 93 02 D0 00. The machine code is a word, not a text character sequence. Source: [RV32I v2.1 specification (20240411)](https://docs.riscv.org/reference/isa/v20240411/unpriv/rv32.html).

#### 4.1 ISA versus ABI

An application binary interface specifies how compiled modules cooperate: calling convention, preserved registers, alignment, object format and other target-specific agreements. RISC-V standard integer conventions use a0–a7 for arguments, a0/a1 for return values, ra=x1 and sp=x2. Caller-saved values may be destroyed by a call; callee-saved values must be restored by a function that modifies them. The standard ABI's stack alignment is typically 16 bytes (check ABI variants). Arm uses different conventions.

#### 4.2 PC-relative branches: trace a loop backward

When a loop repeats, the processor changes the **program counter (PC)** rather than moving the instructions in memory. In base RV32I, an untaken conditional branch continues at PC+4; a taken branch adds a signed byte displacement to the **branch instruction's own address**, not PC+4. A label is resolved to that displacement by the assembler/linker. This is separate from the comparison that decides whether to branch.

For the B-type instruction format, the offset has 13 logical bits including an implicit zero at bit 0. The twelve stored bits occupy noncontiguous fields. Reconstruct the fields before sign-extending; do not interpret them as an ordinary contiguous I-type immediate.

| Instruction word bits | Meaning |
| --- | --- |
| 31 | offset[12], sign |
| 30:25 | offset[10:5] |
| 24:20 / 19:15 | rs2 / rs1 |
| 14:12 | comparison selector; BEQ=0, BNE=1 |
| 11:8 | offset[4:1] |
| 7 | offset[11] |
| 6:0 | branch opcode 0x63 |
| (implicit) | offset[0]=0 |

**Trace:** At PC 0x1010, suppose the loop's earlier label is 0x1004 and the instruction compares x5 with x0 for equality. The byte displacement is 0x1004−0x1010=−12. Its 13-bit two's-complement representation is `1111111110100`. Place its bits into the table above: offset[12]=1, [10:5]=111111, [4:1]=1010, [11]=1. With rs1=5 and rs2=0, the resulting instruction word is 0xFE028AE3 (on a little-endian instruction-byte listing: E3 8A 02 FE). If x5=0, next PC=0x1004; if x5=1, next PC=0x1014. The register value does not change.

| Relative displacement | Encodable? | Base RV32I, aligned starting PC and taken branch |
| --- | --- | --- |
| −4096 | Yes | Aligned target |
| +4092 | Yes | Aligned target |
| +4094 | Yes | Misaligned target exception |
| +2 | Yes | Misaligned target exception |
| +1 or +4096 | No | Cannot encode as a single B-type offset |

The exact encodable signed range is −4096 to +4094 bytes in steps of two; base RV32I requires four-byte instruction alignment. For a conditional branch the misaligned-target exception occurs only if it is taken. Implementations supporting 16-bit instruction alignment have a different alignment constraint. These facts concern the actual instruction, not assembler relaxation or the validity of a target address in memory. See [RV32I v2.1 §§1.2–1.3, 1.5.2](https://docs.riscv.org/reference/isa/v20240411/unpriv/rv32.html) and the [RISC-V opcode definitions](https://github.com/riscv/riscv-opcodes/blob/master/extensions/rv_i).

**Practice:** Start at 0x2008 and branch on inequality between x6 and x7 to 0x2000. Predict the displacement, encoding and next PC for equal and unequal values; then independently reverse the bit fields. Check: −8, 0xFE731CE3; equal → 0x200C, unequal → 0x2000. Test zero, both displacement endpoints, odd and out-of-range values, and a taken versus untaken misaligned target. A useful independent check is assembling/disassembling on a configured RV32I toolchain; the hex trace here is a mathematical example, not an execution trace measured on the Mac or an MCU.

<a id="org-05"></a>

### 5. From a C array loop to instructions

Assume a[i] += 3 for a valid four-byte element, base 0x1000, i=2, old value 7. Compute 0x1008, load 7, add 3, store 10. Three separate operations do not make one atomic read-modify-write for threads.

**O5. Unsigned array sum.** This RISC-V assembly function receives base in a0 and element count in a1, returns modulo 2³² sum in a0. Input storage is valid and aligned, and the address progression does not wrap.

```asm
.text
.globl sum_u32
sum_u32:
    addi t0, x0, 0
loop:
    beq  a1, x0, done
    lw   t1, 0(a0)
    add  t0, t0, t1
    addi a0, a0, 4
    addi a1, a1, -1
    jal  x0, loop
done:
    addi a0, t0, 0
    jalr x0, 0(ra)
```

| Completed elements | t0 | a1 | a0 before return |
| --- | --- | --- | --- |
| 0 | 0 | 3 | base |
| 1 | 4 | 2 | base+4 |
| 2 | 11 | 1 | base+8 |
| 3 | 20 | 0 | base+12 |

The zero-element path returns zero without reading memory. This leaf function calls no other function and uses caller-saved temporary registers, so it needs no stack frame. A non-leaf function must preserve its incoming return address if another call overwrites it; if it modifies callee-saved registers, it must restore them. Recursion can exhaust a thread's stack even when physical memory remains.

**New lab:** Compare these stages with your own C sensor mean. Compile a leaf function to assembly on the Mac using `cc -S -O0 example.c` and `cc -S -O2 example.c`. Keep outputs separate and identify loads, additions, branches, and return. Native output is Arm; do not compare register names literally to RISC-V. Explain removed loop overhead or unrolling without assuming the optimized sequence is always faster. For the RISC-V function, use an RV32I assembler/emulator configured for the expected ISA/ABI; the fragment is not a complete standalone firmware or Linux executable.

<a id="org-06"></a>

### 6. Datapath and control

```mermaid
flowchart TD
    PC["Program counter"] --> IR["Instruction fetch"]
    IR --> DEC["Decode and control"]
    DEC --> RF["Register file"]
    DEC --> IMM["Immediate generator"]
    RF --> ALU["Arithmetic/logic unit"]
    IMM --> ALU
    ALU --> DM["Data memory"]
    ALU --> WB["Writeback selection"]
    DM --> WB
    WB --> RF
    DEC --> NPC["Next-PC selection"]
    NPC --> PC
```

This diagram omits many control wires, memory interfaces and timing registers. For lw x5,8(x6), decode selects a load, register file reads x6, immediate generator creates signed byte offset 8, ALU forms address, memory returns the value, and write-back selects memory data for x5.

| Instruction | RegWrite | ALU input 2 | MemRead | MemWrite | Writeback | Next PC |
| --- | --- | --- | --- | --- | --- | --- |
| add | 1 | rs2 | 0 | 0 | ALU | PC+4 |
| addi | 1 | imm | 0 | 0 | ALU | PC+4 |
| lw | 1 | imm | 1 | 0 | Memory | PC+4 |
| sw | 0 | imm | 0 | 1 | Unused | PC+4 |
| beq | 0 | rs2 | 0 | 0 | Unused | Target if equal |

These are invented teaching-model signals, not ISA-required port names. A separate branch-target adder is assumed. If sw accidentally enables RegWrite, it can corrupt an architectural register even though address arithmetic and bus activity look correct.

<a id="org-07"></a>
<a id="arch-04"></a>

### 7. Single-cycle, multi-cycle and pipelined execution

| Organization | Operation | Cost |
| --- | --- | --- |
| Single-cycle | Every instruction completes in one long cycle | Clock period must accommodate longest allowed path |
| Multi-cycle | One instruction advances through shorter steps | Can reuse hardware; variable CPI |
| Pipeline | Several instructions occupy different stages | Better throughput; dependent work must be managed |

Classic teaching stages: IF (fetch), ID (decode/register read), EX (execute), MEM (data memory), WB (writeback). This is a model, not the universal organization of processors.

**O6. Throughput versus latency.** Five combinational stages cost 180,120,150,200,100 ps; register overhead=20 ps; no stalls or memory delays.

| Quantity | Non-pipelined | Five-stage pipeline |
| --- | --- | --- |
| Clock period | 750+20=770 ps | 200+20=220 ps |
| Cycles for 20 instructions | 20 | 20+5−1=24 |
| Total time | 15,400 ps | 5,280 ps |
| One instruction's latency | 770 ps | 1,100 ps |

Speedup 15,400/5,280≈2.92. The pipeline is faster for a stream but slower for one instruction. Ideal N instructions in k stages need N+k−1 cycles only for a single-issue, balanced timing model with no stalls. A pipelined multiplier may take many cycles from input to output while accepting one new input each cycle.

**O7. Load-use hazard.** Assume data becomes available at end of MEM and dependent add needs it at start of EX, ordinary forwarding and no cache miss.

```asm
lw  x5, 0(x6)
add x7, x5, x8
```

| Instruction | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| lw | IF | ID | EX | MEM | WB | — | — |
| add | — | IF | ID | ID stall | EX | MEM | WB |

A bubble pauses EX in cycle 4, and forwarding supplies the load result in cycle 5. With different forwarding or memory timing the stall count can change.

| Hazard | Explanation | Possible treatment |
| --- | --- | --- |
| Structural | Required shared resource is busy | Stall, duplicate resource, schedule differently |
| Data | Needed output has not become available | Forward, stall, schedule independent operation |
| Control | Correct next PC is not yet known | Stall, predict, squash speculation on misprediction |

#### 7.0a Forward the newest value, not just any matching register

A **forwarding unit** (bypass network) selects an operand that has been calculated but has not yet reached the architectural register file. A **load-use interlock** holds a consumer when the value it needs is not available in time. These are separate decisions: matching register numbers tells us which value is required; readiness tells us when it can be used.

Use the same five-stage single-issue, in-order model as O7. Assume separate instruction/data memory, no misses, no branches or exceptions in the traces, ALU results available after EX, load data after MEM, forwarding from EX/MEM and MEM/WB to EX, and a WB write visible to a same-cycle ID read. A load's EX result is its address, **not** the loaded data. Consider only ADD, ADDI and LW here; stores, branch comparisons and multi-cycle operations may need other forwarding paths or stall rules.

**O7a. Two earlier writes to the same register.** I1 = `addi x1,x0,4`; I2 = `addi x1,x0,9`; I3 = `add x3,x1,x1`. Both I1 and I2 produce x1, but I3 logically follows I2.

| Instruction | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| I1 (x1=4) | IF | ID | EX | MEM | WB | — | — |
| I2 (x1=9) | — | IF | ID | EX | MEM | WB | — |
| I3 (x3=18) | — | — | IF | ID | EX | MEM | WB |

At the start of I3's EX in cycle 5, the EX/MEM latch holds I2's result (9); the MEM/WB latch holds I1's result (4). Pick 9 independently for both actual source operands. Picking 4 on either path produces the wrong arithmetic result even though that producer's destination register matches. No stall is needed.

**O7b. A newer but not-ready load.** Replace I2 with `lw x1,0(x2)`, with x2=8 and the word at address 8 equal to 44. In cycle 4 I2 is in EX and I3 is in ID; I3 must wait because the required new x1 is not ready for cycle 5.

| Instruction | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| I1 (x1=4) | IF | ID | EX | MEM | WB | — | — | — |
| I2 (load x1=44) | — | IF | ID | EX | MEM | WB | — | — |
| I3 (x3=88) | — | — | IF | ID | ID stall | EX | MEM | WB |

Hold the fetch PC and IF/ID state for one cycle; insert an invalid bubble into ID/EX, letting older instructions advance. In cycle 5 I2 reads the word while EX is empty; I3 receives 44 from MEM/WB in cycle 6. The older 4 is not a fallback, nor is address 8 the correct operand. Under these stated assumptions, three instructions take eight rather than seven cycles, including filling and draining the pipeline.

**Operand selection and stall contract.**

- Read only decoded source operands (ADD reads rs1 and rs2; ADDI and LW read rs1, not an rs2 register). A bit pattern that happens to equal an earlier rd inside an immediate is not a register dependency.
- A producer must be valid, actually write a register and have nonzero rd equal to the source. RV32I x0 always reads zero; a write to x0 is not a dependency. A valid LW into x0 must still perform its memory access and retain ISA-required exceptions and side effects.
- For each true EX source, check a matching valid EX/MEM producer before MEM/WB, then the register-file operand captured in ID. If the newest match is not ready, it cannot be replaced with an older match. In this model the separate ID interlock already prevents a consumer from entering EX immediately after a matching load. Invalid bubbles have no architectural register or memory effects.
- At ID: stall when the valid instruction currently in EX is a load with nonzero rd also read by the valid decoded consumer. Do not discard or execute the held consumer twice. If memory or the execution stage has variable latency, readiness/backpressure must be extended beyond this one-cycle rule.

**Independent practice.** First draw cycle tables for O7a and O7b without looking back. Then model just these three instructions using a small stage-state simulator, and compare final registers and the sequence of retired register writes with a sequential interpreter of the same instructions. Separately predict each instruction's earliest EX cycle from program order and its latest earlier writer (ALU result: one cycle later; load result: two cycles later). Test a repeated destination, both operands sharing a destination, a load followed by an independent ADDI whose low immediate bits resemble rd (e.g. `lw x1,0(x0); addi x3,x0,1`: no dependency under the model), and `lw x0,0(x0); add x3,x0,x0` (no dependency, one memory read, x3=0). Include empty input and initial register values that distinguish stale from correct results. Deliberately reverse bypass priority, remove the load-use check, ignore x0 or interpret unused fields as operands; check that either result or predicted timing rejects each change.

Competency: explain why a forwardable value is different from a correct value, demonstrate both EX- and WB-path dependencies with an independently predicted cycle table, and identify the assumptions before extrapolating to the MCU in a lab. This is an abstract teaching datapath, not timing measured on an ARM or RISC-V product.

Primary reading: [MIT 6.5900, Fall 2023, Lecture 5, slides 7–21](https://csg.csail.mit.edu/6.5900F23/Lectures/L05.pdf) (stalling, read/write qualification and bypass timing); [RISC-V RV32I v2.1, January 2026 manual](https://docs.riscv.org/reference/isa/v20260120/unpriv/rv32.html) (register x0 and loads). ISA semantics do not prescribe this particular pipeline.

#### 7.1 Branch prediction and out-of-order execution

Predict next fetch address early rather than wait for the branch to resolve. Direction and target are separate prediction problems. A wrong guess squashes younger wrong-path instructions and restores correct architectural execution. A two-bit saturating counter is a small educational model: states 0,1 predict not-taken; 2,3 predict taken. Increment on taken, decrement otherwise, clamp at 0 and 3. Starting at 2, outcomes T,T,N,T produce 3,3,2,3, with one wrong prediction.

**A4.** Base CPI=1, branch fraction=0.2, misprediction fraction=0.05, added penalty=4 cycles, penalties nonoverlapping. CPI=1+0.2×0.05×4=1.04. At misprediction fraction 0.20, CPI=1.16. More accurate predictor speedup≈1.115 with unchanged instruction count and frequency.

| Technique | Benefit | Limitation |
| --- | --- | --- |
| Superscalar | Issue or finish multiple instructions per cycle under favorable conditions | Units may be idle |
| Out-of-order execution | Execute independent ready work while another waits | Cannot remove true dependencies |
| Register renaming | Separate versions of architectural register names | RAW dependencies remain |
| In-order retirement | Confirm architectural results in program order | Execution internally may be reordered |

RAW: read after write, true producer-to-consumer dependency. WAR: write after read, often a naming conflict. WAW: write after write, another naming conflict. Renaming can remove false register dependencies, not actual data flow.

**A5.** In the following sequence, second instruction needs loaded x5; the third is independent of the first two register operands and may execute early if resources allow. Architecturally visible exceptions and memory ordering must still be correct.

```asm
lw  x5, 0(x10)
add x6, x5, x7
add x8, x11, x12
```

Multiple independent accumulators may improve instruction-level parallelism. But rearranging floating-point additions changes rounding, so validate numerical output as well as execution time.

<a id="org-08"></a>
<a id="arch-05"></a>

### 8. Memory hierarchy, cache organization and policies

Registers are very fast and small; caches exploit locality; SRAM/DRAM provide larger working storage; persistent storage has radically different latency and durability. Specific costs depend on the platform. A microcontroller might not have conventional data cache or DRAM at all.

```mermaid
flowchart TD
    R["Registers: small, directly referenced"] <--> L1["L1 instruction/data cache (if present)"]
    L1 <--> L2["L2 or shared cache (if present)"]
    L2 <--> RAM["Main memory"]
    RAM <--> STORAGE["Persistent storage via OS or controller"]
```

Temporal locality: reuse the same location soon. Spatial locality: access nearby locations soon. A cache line brings a block of adjacent bytes. The **working set** is the useful collection of data/instructions active over a chosen interval.

**O8. Decode a cache address.** 32-bit byte address, 32 KiB data capacity, 64-byte lines, four ways. Sets=32768/(64×4)=128. Offset=6 bits, index=7 bits, tag=19 bits. For 0x12345678:

| Field | Operation | Result |
| --- | --- | --- |
| Offset | address & 0x3f | 0x38 (56) |
| Set index | (address >> 6) & 0x7f | 0x59 (89) |
| Tag | address >> 13 | 0x91A2 |

Reconstruct with (tag << 13) OR (index << 6) OR offset. Search valid ways in the selected set and compare tags. Data capacity excludes tag/valid/dirty metadata in this problem. For a 16-bit byte address, 128 direct-mapped lines and 32-byte blocks, the original [Dive Into Systems read example](https://diveintosystems.org/book/C11-MemHierarchy/caching.html) illustrates the following address calculations:

| Address | Tag | Index | Offset | Initially empty trace |
| --- | --- | --- | --- | --- |
| 0xA064 | A | 3 | 4 | Miss |
| 0xA067 | A | 3 | 7 | Hit |
| 0x9020 | 9 | 1 | 0 | Miss |
| 0xF065 | F | 3 | 5 | Miss |

Same index is not enough for a hit. The valid bit and tag also matter.

| Miss type | Explanation | Candidate response |
| --- | --- | --- |
| Compulsory | First access to that block | Prefetch or reuse if useful |
| Capacity | Working set exceeds capacity | Blocking/tiling, reduce working set |
| Conflict | Blocks compete for constrained sets | Better layout, more associativity |
| Coherence-related | Other agents invalidate or move data | Reduce sharing and ownership changes |

**A6. Same capacity, different mapping.** Sixteen-byte data cache, four-byte line, initially empty, read-only sequence 0,16,0,16.

| Address | Block | Direct-mapped index | Direct-mapped | 2-way, 2 sets |
| --- | --- | --- | --- | --- |
| 0 | 0 | 0 | Miss | Miss |
| 16 | 4 | 0 | Miss | Miss |
| 0 | 0 | 0 | Miss | Hit |
| 16 | 4 | 0 | Miss | Hit |

The first two accesses are compulsory; the later direct-mapped misses result from conflict. Each organization stores four lines total.

Two independent policy dimensions:

| Decision | Choices | Consequence |
| --- | --- | --- |
| Write hit | Write-through / write-back | Send changes below immediately or mark dirty and defer |
| Write miss | Write-allocate / no-write-allocate | Bring block into cache or bypass allocation for the store |

Dirty means modified and requiring appropriate propagation, not corrupted. Real systems may use buffers and multiple levels. A cache miss is not necessarily a complete stall.

#### 8.1 Average memory access time

$$AMAT=T_{hit}+r_{miss}P_{miss}$$

Here P is additional time after a hit lookup; do not add it twice if the given miss time includes that lookup.

**A7.** Hit=1 ns, miss rate=5%, additional penalty=60 ns. AMAT=1+0.05×60=4 ns.

**A8.** L1 lookup=1 ns, miss fraction=0.10; L2 lookup=5 ns, local miss fraction=0.20; additional memory penalty=50 ns. AMAT=1+0.10(5+0.20×50)=2.5 ns. Global fraction of requests missing both caches=0.10×0.20=0.02. L2 local miss rate uses only requests reaching L2.

CPI and AMAT are not interchangeable. Some memory delay can overlap other instructions or memory requests.

**A9.** A 64-byte line holds sixteen four-byte elements. For row-major C arrays with 1024 elements per row, stepping to adjacent columns in a row advances four bytes, stepping to the next row at the same column advances 4096 bytes. The first pattern often enjoys spatial locality; actual speedup depends on prefetch, cache size, optimizer and workload.

#### 8.2 Lab 2 — cache simulator

This original expanded model compares direct-mapped and set-associative read-only caches with least-recently-used replacement. It deliberately omits timing, write policies, prefetch, VM and coherence.

```python
def cache_trace(addresses, capacity_bytes, block_bytes, ways=1):
    if min(capacity_bytes, block_bytes, ways) <= 0:
        raise ValueError("Sizes and ways must be positive")
    if capacity_bytes % (block_bytes * ways):
        raise ValueError("Capacity must divide into whole sets")
    sets = capacity_bytes // (block_bytes * ways)
    tags = [[] for _ in range(sets)]
    result = []
    for address in addresses:
        if address < 0:
            raise ValueError("Addresses must be nonnegative")
        block = address // block_bytes
        index = block % sets
        tag = block // sets
        line = tags[index]
        hit = tag in line
        if hit:
            line.remove(tag)
        elif len(line) == ways:
            line.pop(0)
        line.append(tag)
        result.append((address, index, tag, "hit" if hit else "miss"))
    return result

def direct_mapped_trace(addresses, capacity_bytes, block_bytes):
    return cache_trace(addresses, capacity_bytes, block_bytes)

if __name__ == "__main__":
    trace = [0, 16, 0, 16]
    for ways in (1, 2):
        rows = cache_trace(trace, 16, 4, ways)
        print(ways, rows)
        expected = ["miss"] * 4 if ways == 1 else ["miss", "miss", "hit", "hit"]
        assert [row[3] for row in rows] == expected
    rows = direct_mapped_trace([0, 4, 0, 4], 16, 4)
    assert [r[3] for r in rows] == ["miss", "miss", "hit", "hit"]
    # Three competing blocks, two ways: LRU evicts block zero.
    rows = cache_trace([0, 8, 16, 8, 0], 16, 4, 2)
    assert [r[3] for r in rows] == ["miss", "miss", "miss", "hit", "miss"]
    for args in (([0], 15, 4, 1), ([-1], 16, 4, 1)):
        try:
            cache_trace(*args)
        except ValueError:
            pass
        else:
            raise AssertionError("Invalid input accepted")
```

Predict the traces, then execute. Record misses separately from any performance measurement. Add a get-hit-rate helper; handle the empty trace explicitly rather than divide by zero. Write-back behavior would require dirty state and memory-traffic accounting.


#### 8.3 Write policy: trace data movement, not just hit rate

A **write-back** cache can hold newer data than the next memory level. Each valid line has a dirty state: an allocating read fills a clean line; a cached store marks it dirty. Before replacing a dirty line, propagate its modified data to the **victim block's address** (not the incoming block's address). A **write-through** cache propagates each store to the next level, even on a hit. Write allocation is a separate decision about a store miss. See [Cornell CS 3410, Handling Stores](https://www.cs.cornell.edu/courses/cs3410/2026sp/notes/caches.html).

**Worked example — a tiny sensor log cache.** Assume a cold 8-byte data cache, two direct-mapped sets, 4-byte lines, one-byte loads/stores, initially zero backing memory, and no prefetch, merging, write buffers, extra coherence traffic or other writers. Count data bytes crossing only the cache-to-next-level boundary; do not treat them as time or actual bus transfers. A block number is floor(address/4), set = block mod 2, and tag = floor(block/2).

| CPU operation | Write-back, write-allocate result and traffic | Set contents after operation (block:state) |
| --- | --- | --- |
| Store byte 1 at address 0 | Miss; fill block 0 (4 B), modify byte | 0:dirty, — |
| Store byte 2 at address 1 | Hit; modify another byte, no traffic | 0:dirty, — |
| Load address 8 | Miss; write back victim block 0 (4 B), fill block 2 (4 B); returns 0 | 2:clean, — |
| Load address 0 | Miss; clean victim needs no write-back, fill block 0 (4 B); returns 1 | 0:clean, — |
| Store byte 3 at address 4 | Miss; fill block 1 (4 B), then modify | 0:clean, 1:dirty |
| Store byte 4 at address 5 | Hit; modify, no traffic | 0:clean, 1:dirty |

After the last operation, the CPU sees bytes 3 and 4 at addresses 4 and 5, but the next level still holds zeros at those addresses. An explicit end-of-trace **clean** writes the remaining dirty line back (4 B) without necessarily invalidating it. Include that extra traffic when the experiment requires all updates to have reached the next level. Simply invalidating the dirty line without suitable write-back would lose data.

| Policy | Hits / misses | Fills (in) | Writes during trace (out) | End clean (out) | Total including clean |
| --- | --- | --- | --- | --- | --- |
| Write-back + write-allocate | 2 / 4 | 16 B | 4 B | 4 B | 24 B |
| Write-through + write-allocate | 2 / 4 | 16 B | 4 B | 0 B | 20 B |
| Write-through + no-write-allocate | 0 / 6 | 8 B | 4 B | 0 B | 12 B |

The first two policies have identical hit rates but different traffic. With no write allocation, the four store misses bypass the cache; only two load misses fill lines. Conversely, twelve one-byte stores to address 0 alone result in 8 B total for write-back + write-allocate (one 4 B fill and one final 4 B clean) and 16 B for write-through + write-allocate (one fill and twelve 1 B stores). These simplified models show why access pattern and measurement boundary matter. Real caches can fetch ownership, merge stores, use write buffers, have different transfer granularity or employ other optimizations.

**Independent implementation exercise.** Extend the read-only lab above to track the block identity, valid state, dirty state and bytes. Keep an uncached reference array which applies every store directly; the modeled CPU's loads must always agree with that array. Test cold loads, multiple byte stores to one line, clean and dirty conflict replacements, both write-allocate and no-write-allocate misses, and end-of-trace cleaning. Verify that after a clean the modeled backing array equals the reference and a second clean adds zero bytes. Record fill bytes, eviction writes, ordinary write-through writes and final clean bytes separately. A useful negative test is to remove the dirty eviction: the next load of address 0 in the worked example must fail.

Before claiming an optimization on an actual device, identify its implemented cache and memory attributes (not every MCU has a data cache), the transfer sizes and counters you can observe, and the exact timed region. Data-byte totals from this model are not memory latency, execution cycles, energy, physical bus transaction counts or device measurements. The DMA-coherency rules in §18.1 address a different problem; use the target's documented maintenance and synchronization operations rather than substituting this toy clean step for a hardware API.

### 9. I/O, interrupts and DMA

<a id="org-09"></a>

MMIO maps peripheral control/status registers into an address space. Reads and writes can have device side effects. A memory address can refer to a UART data register rather than SRAM. Access width, ordering and read-modify-write safety depend on the peripheral manual. The OS normally mediates application device access through drivers.

| Method | What happens | Trade-off |
| --- | --- | --- |
| Polling | CPU checks device status periodically | Simple, but consumes time or delays detection |
| Interrupt | Event triggers an exception/handler mechanism | Asynchronous event service with entry/exit/jitter costs |
| DMA | Controller performs data transfer | Less copying by CPU, setup/completion/error costs |

An interrupt typically arrives asynchronously relative to executing instructions; synchronous exceptions arise from executing an instruction. Exact vocabulary differs by ISA. An OS signal, a C function call and a hardware interrupt are not equivalent.

**O9.** Polling every 10 ms, events uniformly distributed, negligible service costs: waiting is between zero and nearly 10 ms, average 5 ms. Real service latency includes masking, higher-priority events and scheduling.

A DMA controller needs a buffer, transfer length/address and appropriate configuration. A CPU virtual address need not equal the address a device uses. IOMMUs, bus mappings and cache coherence matter. See the [Linux DMA mapping guide](https://docs.kernel.org/core-api/dma-api-howto.html) for Linux, and the MCU's reference manual for a Cortex-M implementation. Volatile by itself neither makes operations atomic nor maintains DMA coherence.

## Part II — Architecture and performance

<a id="arch-02"></a>

### 10. Define the metric before optimizing

| Metric | Meaning | Example |
| --- | --- | --- |
| Latency | Time to complete one item | Time from a motion sample to a display update |
| Throughput | Completed items per unit time | Records processed/s |
| CPU time | CPU execution cost attributed to work | Time spent computing |
| Wall-clock time | Actual elapsed time | Includes I/O wait and scheduling |
| Jitter | Variation in timing | Variation of consecutive sample intervals |
| Tail latency | Slow-end distribution statistic | p99, with enough observations and defined method |

Multithreaded CPU-time sums can exceed elapsed time. High throughput does not prove low latency. Batching usually amortizes overhead but can increase waiting for the earliest item.

$$T_{CPU}=IC\times CPI\times T_{cycle}=\frac{IC\times CPI}{f}$$

IC counts dynamically executed instructions, not program lines. f is cycles/s. CPI is average cycles/instruction for the workload and may be below one on a superscalar processor. A clock that changes frequency requires suitable effective values or measured counters rather than an assumed constant.

**Warm-up:** 1000 instructions × 2 cycles/instruction =2000 cycles. At 1 MHz, 0.002 s; doubling frequency halves this only if everything else remains unchanged.

**A1.** Same workload and 10⁹ dynamic instructions:

| CPU | Frequency | CPI | Time |
| --- | --- | --- | --- |
| A | 2 GHz | 1.2 | 0.60 s |
| B | 3 GHz | 2.0 | 0.667 s |

A beats B by about 1.11× despite its lower frequency. If compiler or ISA changes instruction count, recalculate.

**A2. Weighted CPI.** Arithmetic 50% at one cycle, load/store 30% at two, branches 20% at three. CPI=0.5×1+0.3×2+0.2×3=1.7. Improve load/store to 1.5; CPI=1.55 and speedup=1.7/1.55≈1.097. This cost model assumes the average per category includes the relevant effects; avoid double-counting overlapping stalls.

```mermaid
flowchart TD
    T["Total elapsed time"] --> COMP["Computation"]
    T --> WAIT["Data and event waits"]
    COMP --> INST["Instructions, CPI, frequency"]
    WAIT --> LAT["Cache, I/O, queues, scheduling"]
    INST --> MEAS["Measure total again"]
    LAT --> MEAS
```

A credible benchmark records workload, correctness check, baseline, CPU/OS, compiler flags, data layout, input sizes, number of repeats and chosen metric. With a parallel version, record the original serial baseline and the parallel program with one thread so framework overhead is visible.

<a id="arch-03"></a>

### 11. Amdahl's law

Normalize original time to one. If fraction p can be accelerated by factor s and everything else stays constant:

$$Speedup=\frac{1}{(1-p)+p/s}.$$

p is fraction of **original time**, not fraction of source lines. This is fixed workload with no added parallelization overhead and unchanged memory cost.

**A3.** Ten-second task, 80% perfectly parallelizable, four cores: serial cost=2 s, parallel cost=8/4=2 s, total=4 s, speedup=2.5×, efficiency=2.5/4=62.5%. Infinite cores yield at most 5×. If only half a task can be improved, even zero time for that half yields at most 2×.

The public [Dive Into Systems performance example](https://diveintosystems.org/book/C14-SharedMemory/performance_basics.html) uses a 60 s baseline and a 30 s parallel run. Speedup is 2 for both two and four cores; efficiencies are 100% and 50%, respectively. Identical speedup need not mean identical resource consumption. Superlinear observations can occur when additional memory capacity changes workload behavior, outside this model.

**New design problem:** Original processing spends 3 ms copying, 4 ms filtering, 3 ms waiting for I/O. A twice-as-fast filter saves 2 ms, yielding 8 ms and 1.25× speedup. Eliminating only half the copying instead saves 1.5 ms, yielding 8.5 ms. Combining both saves 3.5 ms if changes are independent. Measure, then re-evaluate assumptions.

<a id="arch-06"></a>

### 12. Virtual memory, TLBs and protection

Virtual memory supports mappings and protections, not merely moving data to disk when RAM is full. A process issues virtual addresses; a translation mechanism maps them to physical resources based on page tables and access permissions. OS kernels can also operate through virtual mappings. An MCU without an MMU may instead use an MPU to enforce region-based protection; an MPU is not a page-table translator.

| Item | Meaning |
| --- | --- |
| VA / PA | Virtual address / physical address |
| VPN / PPN | Virtual page number / physical page number |
| Page offset | Position within a page |
| PTE | Page table entry |
| TLB | Cached translations and associated attributes |

```mermaid
flowchart LR
    VA["Virtual address"] --> VPN["Virtual page number"]
    VA --> OFF["Page offset"]
    VPN --> TLB{"Matching TLB entry?"}
    TLB -->|Yes| PERM["Check translation and access"]
    TLB -->|No| WALK["Resolve through page tables or software"]
    WALK --> PERM
    PERM -->|Allowed| PPN["Physical page number"]
    PERM -->|Not allowed or unmapped| FAULT["Fault handling"]
    PPN --> PA["Physical address"]
    OFF --> PA
```

**A10.** Page size=4096=2¹² bytes. VA 0x12345ABC has VPN 0x12345, offset 0xABC. Mapping PPN 0xABCDE with valid access gives PA 0xABCDEABC. Offset remains unchanged. Address width and supported page sizes vary by implementation.

| Event | Missing or invalid | Common outcome |
| --- | --- | --- |
| Cache miss | Desired block absent from this cache | Fetch from lower level |
| TLB miss | Translation absent from TLB | Hardware page-table walk or software refill |
| Page fault | Translation/access does not satisfy requested operation | Allocate, load, copy-on-write, signal or other fault handling |

**TLB miss does not imply page fault; page fault does not imply disk I/O.** First-touch memory allocation, demand paging, cache warm-up and TLB warm-up can all affect benchmarks. For Linux mapping experiments, define whether measurements include first touch and page faults. Do not assume a single virtual address identifies one physical page across processes or over time.

**New exercise:** Four-level hypothetical radix page table with 9 index bits per level and 12-bit offset covers a 48-bit VA region; 512 entries per 4 KiB table if entries are eight bytes. Each page-table level selects the next table or a leaf according to platform rules. In a simplified model with every level uncached and one memory operation per level, a TLB miss may require four translations reads plus the data access. Real processors use caching, huge pages and optimized walkers.

#### 12.1 Address-space identity and stale translations

A virtual address is meaningful within an **address space**: the set of mappings and permissions associated with a process or other memory context. An address-space identifier (**ASID**) can distinguish cached translations from different address spaces. It is not necessarily the process ID; the OS manages these identifiers, and not every processor supports tagged translations.

Consider one hardware thread switching between address spaces, 4 KiB pages, two distinct ASIDs, non-global mappings, and simplified user read/write permissions. The same virtual address `0x4ABC` splits into VPN 4 and offset `0xABC`. Physical page numbers (PPNs) are hexadecimal below.

| Address space | PPN for VPN 4 | Page permission | Read at VA 0x4ABC | Write at VA 0x4ABC |
| --- | --- | --- | --- | --- |
| A (ASID 3) | 0x12 | Read + write | 0x12ABC | Allowed at 0x12ABC |
| B (ASID 9) | 0x34 | Read only | 0x34ABC | Protection fault |

The table gives the translated byte address, not the stored data. Two applications can print the same pointer value while accessing different physical frames; they can also deliberately share a frame. A tagged TLB lookup in this model needs both ASID and VPN, and a hit must still satisfy the requested access permission.

Now suppose the OS changes A's mapping to PPN 0x56, read-only, while an old A translation is cached. Updating the PTE in memory alone does not guarantee that the cached mapping or permissions immediately change. Before the required translation synchronization, a stale entry could still permit a write to 0x12ABC. After the affected translation is synchronized, A's read reaches 0x56ABC, its write faults, and B's mapping remains 0x34ABC. The transition is a teaching trace, not a prediction that all processors always use stale entries.

On an MMU-enabled RISC-V system, privileged software uses `SFENCE.VMA` to coordinate page-table changes with local address translation; the scope depends on its operands and the type of mapping. Other affected harts (hardware execution threads) may also need synchronization, often called a **TLB shootdown**. ASIDs may be reused only with the required translation management; global mappings and page-table hierarchy changes need appropriate scope. A normal application should use OS memory APIs rather than execute a privileged fence, and a data-cache flush or ordinary C `volatile` is not a substitute. Sources: [RISC-V Supervisor-Level ISA v1.13, 20240411 edition](https://docs.riscv.org/reference/isa/v20240411/priv/supervisor.html) and [Linux cache and TLB flushing](https://docs.kernel.org/core-api/cachetlb.html).

**Practice:** Draw two page tables and a small TLB keyed by (ASID, VPN). Trace A read, B read, B write, A remap and synchronization, and A write. Then add an unmapped page and check both addresses at offsets 0 and 4095. Your simulator should agree with a direct page-table lookup after each completed mapping change; deleting the ASID from the cache key or omitting the modeled invalidation should fail at least one test. This simplified single-hardware-thread exercise does not implement real page faults, privileges, global mappings, concurrent page walks or interprocessor ordering. Being able to distinguish translation, permission, and data-cache state is the learning goal.

<a id="arch-07"></a>

### 13. Multicore: coherence, consistency and synchronization

```mermaid
flowchart TD
    C0["Core 0"] <--> L0["Private cache 0"]
    C1["Core 1"] <--> L1["Private cache 1"]
    L0 <--> IC["Coherence interconnect"]
    L1 <--> IC
    IC <--> MEM["Shared memory system"]
```

Coherence addresses observations of a given memory location among caches. Consistency specifies allowed ordering of operations across memory locations. Neither alone makes a compound language-level operation indivisible.

| Illustrative MESI state | Meaning |
| --- | --- |
| Modified | Dirty copy with ownership |
| Exclusive | Clean copy with exclusive ownership |
| Shared | Clean copies may exist elsewhere |
| Invalid | Unusable entry |

Actual protocols may include additional states, transient states, different topologies and directories.

**A11. False sharing.** Two threads repeatedly update separate eight-byte counters located in a single 64-byte coherence line. The values are logically separate but the write ownership may move back and forth. Each thread can accumulate locally and merge periodically or arrange data in separate cache lines when the platform supports it. Padding trades memory footprint for less ownership traffic; measure both.

#### 13.1 Trace false sharing before changing a data layout

For a multicore sensor gateway, suppose core 0 alone increments a received-record counter and core 1 alone increments a processed-record counter. They update different objects; no other thread accesses them until both workers have finished, with appropriate synchronization before reading final results. Assume a simplified coherent, write-allocate, write-invalidate model with two private caches and 64-byte lines, initially absent, no eviction, no reads except the increment's own read, no other traffic. Count **write-ownership acquisitions** when a core first obtains a line for writing or takes it from the other core; count **handoffs** only when a previous owner changes. These are abstract events, not bus messages or cycles.

Two naturally aligned eight-byte counters at addresses 0x1000 and 0x1008 share the line starting at 0x1000. Move the second to 0x1040 and the two lines are separate. Use the same six increments in each layout (the actual scheduling of writes is fixed for this example).

| Step | Writer | Counter values (received, processed) | Shared line owner | Separate line owners (received, processed) |
| --- | --- | --- | --- | --- |
| Start | — | (0, 0) | — | (—, —) |
| 1 | Core 0 | (1, 0) | 0, first acquisition | (0, —), first acquisition |
| 2 | Core 1 | (1, 1) | 1, handoff | (0, 1), first acquisition |
| 3 | Core 0 | (2, 1) | 0, handoff | (0, 1) |
| 4 | Core 1 | (2, 2) | 1, handoff | (0, 1) |
| 5 | Core 0 | (3, 2) | 0, handoff | (0, 1) |
| 6 | Core 1 | (3, 3) | 1, handoff | (0, 1) |

Both layouts compute the same result. The shared-line layout has six acquisitions and five handoffs; the separate layout has two acquisitions and no handoffs. Now group the increments as 0,0,0,1,1,1: the same shared line needs just two acquisitions and one handoff in this model. The effect depends on access order, not merely the presence of adjacent counters. Two read-only copies may coexist in a real coherence protocol; a frequently written field can also invalidate another core's copy of an unrelated *read-only* field on the same line. A reader can therefore suffer false sharing even though it never writes. See [Cornell CS 3410, Cache Coherency, Spring 2026](https://www.cs.cornell.edu/courses/cs3410/2026sp/notes/cachecoherency.html) and [Linux kernel documentation, False Sharing, v6.11](https://docs.kernel.org/6.11/kernel-hacking/false-sharing.html).

**Independent practice:** Build a host trace model mapping each naturally aligned counter address to floor(address / line size), retaining the last writing core for each line. Compare acquisitions against a simpler reference which groups the writes by line and counts runs of consecutive equal core IDs in each group. Test no writes, one core only, alternating writers, long batches, and two addresses on opposite sides of the line boundary. For a 64-byte line, addresses 56 and 64 are separate, whereas 48 and 56 are not. Confirm both final counter values against an uncached tally; changing the count key to individual variable address should incorrectly hide the five handoffs above. This model omits readers, transient protocol states, cache capacity and thread migration.

**Engineering check:** On a supported coherent multicore Linux target, compare adjacent counters, deliberately line-isolated counters and local aggregation under the same validated work, core placement, compiler, timing region and repeat count. Check actual addresses and coherence-line size rather than just inserting an assumed 64-byte padding field; allocator alignment and object stride matter. Inspect generated code so compiler removal or aggregation of stores does not invalidate your comparison. Linux documents tools such as `perf c2c` and layout inspection with `pahole`; platform support and access permissions vary. Report elapsed time and available coherence evidence separately, along with memory footprint. Padding does not repair data races, and this trace does not predict a speedup or establish behavior on a single-core MCU.

A plain counter++ is a read-add-write and can lose increments when unsynchronized. At the C language level a data race on ordinary shared memory is undefined behavior. Hardware coherence does not fix that. Use a mutex or appropriate atomics. A producer publishing a data-ready flag must establish the intended synchronization with the consumer; C volatile is not a replacement. See [OS, RTOS and concurrency](ESE_Core/03_Embedded_Software_and_Linux.md) for mutexes and atomic operations.

<a id="arch-08"></a>

### 14. SIMD, GPUs, DSPs and the Roofline model

| Parallel mechanism | Parallel unit | Example |
| --- | --- | --- |
| Instruction-level | Independent instructions | Several accumulators |
| SIMD/vector | Data elements within a vector operation | Filtering multiple values |
| Thread-level | Concurrent threads/tasks | Process separate buffers |
| Hardware pipeline | Stages with independent records in flight | FPGA signal-processing path |

GPU acceleration is most attractive for substantial data-parallel work. Launch, transfers, irregular access and divergent control flow reduce gains. DSP instructions may provide multiply-accumulate or saturation operations useful in signal processing. A tiny model may run more efficiently on a CPU than on an accelerator once movement and setup are included.

The Roofline model gives a simplified upper bound for throughput:

$$P\le\min(P_{peak},BW\times I)$$

Operational intensity I is FLOPs per byte moved at the chosen memory boundary. BW must be measured at that same boundary. If I refers to DRAM bytes, L1 bandwidth is the wrong BW.

**A12.** Peak compute=100 GFLOP/s, memory BW=20 GB/s, intensity=2 FLOP/byte. Bandwidth roof=40 GFLOP/s, bound=40. If reuse increases intensity to 8, bandwidth roof=160 and modeled bound=100. Crossover I=100/20=5 FLOP/byte. These are bounds, not guaranteed achieved speeds.

```mermaid
flowchart LR
    W["Workload"] --> I["Compute operations per byte"]
    W --> BW["Bandwidth at chosen boundary"]
    I --> M["Memory roof"]
    BW --> M
    P["Peak compute roof"] --> B["Smaller bound"]
    M --> B
    B --> TEST["Compare measured performance"]
```

For original technical context see the [Roofline technical report](https://www2.eecs.berkeley.edu/Pubs/TechRpts/2008/EECS-2008-134.html).

#### 14.1 Fuse two processing stages: fewer bytes, same useful work

A practical way to improve a streaming sensor pipeline is **loop fusion**: perform consecutive independent stages on one sample before moving to the next sample. The goal here is to avoid storing a temporary array, not to claim that a faster CPU or an FPGA automatically saves energy.

Suppose N=1,000,000 synthetic binary32 samples x are calibrated as y=scale*x+bias, then transformed into a squared residual z=(y-baseline)^2. Count two floating-point operations (FLOPs) in calibration and two in the residual stage. Assume the constants stay in registers, input/output arrays do not overlap, all samples are independent, and the required output is z, not y. The two versions must use equivalent numerical semantics.

| Separate passes | Fused pass |
| --- | --- |
| Read x, calculate y, store y array | Read x, calculate y |
| Read y, calculate z, store z array | Keep y locally, calculate and store z |
| Intermediate array must be available for the second pass | No full intermediate array needed |

Start with a deliberately simple data-movement model: every array read/write listed below crosses the same modeled memory boundary exactly once, with no cache-line refill, write allocation, writeback overhead, or other traffic. Real DRAM traffic may be lower if y stays cached or higher due to extra transactions. Requested bytes are not necessarily actual memory-controller bytes.

| Metric, for N=1,000,000 | Separate | Fused |
| --- | ---: | ---: |
| Useful FLOPs | 4,000,000 | 4,000,000 |
| Array transfers per sample (4 bytes each) | 4 | 2 |
| Modeled traffic (decimal MB) | 16 MB | 8 MB |
| Operational intensity (FLOP/byte) | 0.25 | 0.50 |
| Bandwidth roof at 8 GB/s | 2 GFLOP/s | 4 GFLOP/s |
| Roofline at 4 GFLOP/s compute peak | 2 GFLOP/s | 4 GFLOP/s |
| Ideal lower bound on runtime | 2 ms | 1 ms |

Derive both bounds: with F useful operations and B bytes, the compute time cannot be less than F/P_peak, and the transfer time cannot be less than B/BW when those ceilings apply. The roofline time bound is the larger of these two times, not their sum. It is not a latency prediction: work and transfers may not overlap completely, and dependencies, cache locality, launch overhead and instruction mix all matter. The two-fold improvement is in an ideal modeled bound, not proof of a two-fold application speedup. Use FLOP/s consistently; a fused multiply-add instruction counts as two conventional FLOPs and need not have the same rounding as a separate multiply and add.

**Correctness before measurement:** establish the required numerical contract, including NaNs/infinities if they are accepted, rounding and tolerance, and whether y is part of the public result or a diagnostic. A streaming rewrite may change floating-point contraction or intermediate precision. For example, in binary32 with round-to-nearest, scale=1+2^-23, x=1-2^-23, bias=-1: a multiply rounded to binary32 followed by an add produces y=0; a correctly rounded fused multiply-add produces y=-2^-46. Neither result licenses silently changing the expected behavior. Select and document the floating-point mode, and test the outputs against an independent reference. See [Clang floating-point options](https://clang.llvm.org/docs/UsersManual.html#controlling-floating-point-behavior) and [NERSC Roofline guidance](https://docs.nersc.gov/tools/performance/roofline/).

**Independent practice:** calculate the new traffic and roofline if the final product also needs the entire y array. The fused version must store y as well as z, so it moves 12 MB in the stated model, has intensity 1/3 FLOP/byte, and the bandwidth roof is about 2.67 GFLOP/s. Its ideal time bound increases to 1.5 ms. Implement separate and fused host versions independently; verify N=0 (no operations or transfers; do not divide by zero to calculate intensity), N=1, an irregular tail length, signed/zero and boundary values, and randomized finite inputs. Use a trace or explicit byte-count model and a reference that preserves the required intermediate rounding.

In a later benchmark, preallocate arrays, check output equivalence before timing, prevent dead-work elimination, document compiler flags and workload, vary size across cache levels, and distinguish calculated requested bytes divided by duration from measured memory traffic (if supported counters are available). Record repeated timing, throughput, and variability at the same boundary; report memory footprint separately. An MCU without DRAM uses a different boundary and may have different data formats, so this example is not a board benchmark. See the [NVIDIA CUDA best-practices bandwidth discussion](https://docs.nvidia.com/cuda/cuda-c-best-practices-guide/index.html#effective-bandwidth-calculation) for one example of requested-versus-actual transfer accounting.

<a id="arch-09"></a>

### 15. Measurement-driven architectural choices

| Workload | Metrics worth measuring |
| --- | --- |
| Interactive UI | End-to-end and tail latency |
| Batch transcoding | Throughput, energy, parallel efficiency |
| Database | I/O, locking, cache, persistence |
| Sensor node | Sample timing, missing records, energy and deadline misses |

**A13. Sampling floor.** Sampling every 100 ms, computation/output fixed at 5 ms, event just misses a sample: ideal worst wait approaches 105 ms, ignoring sensor physical response and jitter. A compute optimization from 5 to 1 ms cannot remove sampling delay.

**Supplemental A13b.** 200 records/s with 0.6 ms CPU work per record gives 120 ms CPU time per second, 12% ideal single-core utilization. Twice-as-fast computation reduces it to 6%, excluding ISR, OS, transport and copying. Overall latency may barely change if queued or waiting for communication.

| Symptom | Investigate |
| --- | --- |
| Slow compute | Profile hot functions, instruction count and CPI |
| Slow movement | Bandwidth, copies, cache misses |
| Irregular timing | Queue depth, scheduling, blocking, missed deadlines |
| High energy | Active/sleep duty cycle, energy per record, rail current |

Time from event to visible result requires one clock basis or synchronized timestamps; independent unsynchronized clocks can produce misleading negative or inconsistent delays. Ordinary Linux averages do not prove a hard real-time bound.

## Part III — Embedded systems architecture

<a id="embedded-architecture"></a>
<a id="ese-arch-01"></a>

### 16. Partition a wearable system

Start with requirements: sampling frequency, acceptable delay and loss, RAM, flash, energy, communications and recovery. Then choose a compute platform and assign responsibilities.

```mermaid
flowchart LR
    S["Sensor and sample-ready event"] --> D["Peripheral / DMA"]
    D --> Q["Bounded buffer"]
    Q --> C["CPU / DSP processing"]
    C --> O["BLE / local storage"]
    TIMER["Timer / clock"] --> D
    W["Watchdog / supervisor"] -.-> C
    P["Power supply"] -.-> S
    P -.-> C
    classDef hw fill:#DCEAFE,stroke:#2563EB,color:#172D4E;
    classDef sw fill:#DDF5E9,stroke:#16855D,color:#123528;
    classDef sys fill:#FFF0D8,stroke:#B87812,color:#49310A;
    class S,D,TIMER,P hw;
    class Q,C sw;
    class O,W sys;
```

| Architecture | Fit | Cost or risk |
| --- | --- | --- |
| Bare-metal MCU | Small periodic control and simple events | Explicit scheduling and limited resources |
| MCU + RTOS | Multiple tasks with events and timing | Per-task stacks, context switches, synchronization |
| MCU + DSP/accelerator | Repeated numeric kernels | Data representation, movement and startup |
| Linux SoC | Complex networking, UI and file systems | Boot time, memory and power; ordinary scheduling is not a hard real-time guarantee |
| FPGA | Custom parallel logic and deterministic-cycle datapaths | HDL tools, timing closure, verification |
| Mixed MCU + host | MCU handles timely acquisition, Linux handles UI | IPC, failure isolation, versioning and clocks |

A 200 samples/s low-power node whose UI lives on a phone should first compare MCU bare-metal and RTOS paths against explicit requirements. A desktop Linux-sized board may be appropriate for prototyping, but do not select based on convenience alone.

<a id="ese-arch-02"></a>

### 17. Cortex-M startup and memory mapping

Cortex-M startup provides initial stack/exception vectors and a reset handler. A common CMSIS-based sequence calls system initialization and the runtime, which initializes memory and calls main. A vendor bootloader or secure boot may add earlier steps, and the exact placement/order is platform-dependent.

```mermaid
flowchart TD
    RESET["Reset"] --> VECT["Initial stack and vector table"]
    VECT --> HANDLER["Reset handler"]
    HANDLER --> SYS["Device system initialization"]
    SYS --> RT["C/C++ runtime: data, bss, constructors as applicable"]
    RT --> MAIN["main: application initialization"]
    MAIN --> LOOP["Event loop or scheduler"]
```

| Section / resource | Typical meaning | Typical cost |
| --- | --- | --- |
| .text | Instructions | Flash/ROM storage |
| .rodata | Read-only constants | Often flash/ROM |
| .data | Initialized static objects | RAM at runtime, initialization image often in flash |
| .bss | Zero-initialized static objects | RAM and startup clear, no full initialized flash payload |
| Stack | Calls, locals, saved state | RAM; each task may have a separate stack |
| Heap | Dynamic allocations, if enabled | RAM; allocator overhead and fragmentation possible |

Linker scripts/scatter files define placement, alignment, symbols and load/run addresses; actual addresses are vendor-specific. A map file helps attribute static memory; it cannot prove the worst call-stack depth. A load address is where bytes are stored initially, a run address where they are used.

**E1. RAM budget.** SRAM=32 KiB, static objects 6 KiB, two task stacks each 3 KiB, DMA buffers 4 KiB. Remainder=32−6−6−4=16 KiB before heap and OS metadata. Allocate margin for alignment, ISR stack, metadata and worst-case stack usage. High-water observations complement static analysis but a short test may miss deep paths.

**New worked budget:** 64 KiB SRAM, .data 2 KiB, .bss 10 KiB, application tasks 14 KiB, interrupt/main stack 2 KiB, DMA buffers 8 KiB, RTOS objects 3 KiB, optional bounded heap 8 KiB. Total reserved 47 KiB, remainder 17 KiB. Count heap separately only if not already included in .bss (common static RTOS heap arrays appear there). Validate with map and stack instrumentation; this table is a teaching model.

For a built target, inspect its map file, section summaries and symbols. Example GNU cross-tool commands (replace the toolchain and ELF path with your actual build, not host executable):

```sh
arm-none-eabi-size firmware.elf
arm-none-eabi-objdump -h firmware.elf
arm-none-eabi-nm --size-sort firmware.elf
```

Do not infer MCU peripheral addresses from Raspberry Pi or Mac address maps. Read the specific MCU reference manual.

<a id="ese-arch-03"></a>

### 18. Ping-pong DMA and explicit buffer ownership

```mermaid
sequenceDiagram
    participant S as Sensor
    participant D as DMA
    participant B as Buffer A/B
    participant W as Worker
    S->>D: Samples
    D->>B: Fill A
    D-->>W: A complete
    D->>B: Fill B
    W->>B: Read A
    W-->>B: Release A
    D->>B: Reuse A only if ownership returned
```

**E2.** 200 samples/s, 32 records per buffer, eight bytes/record. Fill time 32/200=160 ms. Two buffers contain 512 data bytes. While B is being filled, worker must finish A before it is required again. A worker requiring 180 ms may conflict with the next DMA cycle; low average runtime does not prove worst-case safety.

Define a buffer state contract: FREE → FILLING → READY → PROCESSING → FREE. Only the DMA owns FILLING; the worker owns PROCESSING. A producer reaching a non-FREE buffer follows an explicit rule: stop sampling with recorded gap when hardware permits, discard with monotonic counters, or use additional bounded buffers. Do not overwrite while read ownership is active. For some hardware fixed circular DMA cannot stop immediately; meet the deadline or choose a supported safe strategy.

If DMA and CPU caches are not hardware coherent, the platform may require cache clean/invalidate with aligned memory ranges, barriers and ownership transitions. Incorrect maintenance can damage adjacent unrelated data if sharing a cache line. Use vendor docs or OS DMA API, not portable-C guesses. A CPU using stale cached data is possible even if physical RAM was updated correctly.

#### 18.1 — Why an aligned, isolated DMA buffer matters

**Mental model.** On a noncoherent device with a write-back CPU data cache, RAM and a cached copy of a line may temporarily contain different values. DMA accesses RAM independently of that CPU cache. A *dirty* line contains a CPU modification not yet written to RAM; a *clean* operation writes the modified line back; an *invalidate* operation discards the cached copy, so a later CPU read must obtain the current contents from memory. These describe different operations, not interchangeable ways to "refresh" a buffer. The granularity is a **cache line**, not an individual C variable.

Suppose a cache line holds 32 bytes, including a one-byte CPU-owned flag at offset 0 and a DMA receive payload at offsets 8–23. Initially RAM has flag = 0 and payload bytes 0x11. The CPU caches the entire line and changes only its flag to 1; the line becomes dirty. The DMA then writes a new payload 0x72 directly into RAM while the CPU cache retains the previous payload. The two agents have incorrectly been allowed to own different bytes of one maintenance unit.

| View immediately after DMA completes | CPU flag | First payload byte |
| --- | --- | --- |
| Cached copy (dirty) | 1 | 0x11 |
| RAM | 0 | 0x72 |
| If the dirty entire line is written back now (bad) | 1 | 0x11: new sample lost |
| If the dirty line is instead discarded now (bad) | 0: flag lost | 0x72 |

The last two rows are **alternative** hypothetical outcomes in a simple line-wide write-back model, not sequential operations or a recommended procedure. The problem is the shared line, not a missing call to one universal cache routine. Do not let another CPU-owned object or another active DMA slot share a line that may be maintained for this receive buffer.

**Trace the footprint before choosing an allocation.** Consider a 48-byte payload beginning at illustrative byte address 0x1018 (not a real MCU address). With 32-byte lines, its half-open byte range is [0x1018, 0x1048). The maintenance footprint covers [0x1000, 0x1060): three complete lines, extending 24 bytes before and 24 bytes after the payload. Rounding the start down and the exclusive end up is not sufficient for safety if those extra bytes belong to independent data.

| Allocation | Payload | Whole-line reserved storage | DMA byte count |
| --- | --- | --- | --- |
| Bad placement | [0x1018, 0x1048) | Overlaps unrelated storage in [0x1000, 0x1060) | 48 |
| Example isolated slot | [0x1020, 0x1050) | [0x1020, 0x1060), including 16 padding bytes | 48 |

For the isolated example, a second active slot or mutable metadata must begin outside that reserved range. The allocated size and the transfer length are different: never increase a receive transfer to include padding unless the peripheral protocol actually requires those additional bytes. Compute aligned extents with checked address/length arithmetic; zero-length operations need a separate policy, and a mathematical end address that cannot be represented must be rejected before rounding. In an actual linker layout or allocator, verify the required alignment and that the selected SRAM is accessible to the specific DMA controller.

**Direction and ownership matter.**

| Phase | CPU-to-device (transmit) | Device-to-CPU (receive) |
| --- | --- | --- |
| Before handing ownership to DMA | Complete payload stores; ensure device sees them | Ensure old dirty lines cannot later overwrite device-written data; follow platform's pre-receive maintenance contract |
| While DMA owns the range | Do not modify or reuse it | Do not read, modify or reuse it |
| After confirmed completion | Reclaim only when device no longer reads it | Establish CPU visibility of device writes before reading; follow required post-receive maintenance, including stale refills where applicable |

On a cacheable noncoherent Cortex-M platform this may involve clean/invalidate operations, ordering barriers, an MPU noncacheable region or another vendor-supported approach. For example, ST describes 32-byte Cortex-M7 cache lines and distinct operations in [AN4839, Rev. 2 (STM32F7/H7)](https://www.st.com/resource/en/application_note/an4839-level-1-cache-on-stm32f7-series-stmicroelectronics.pdf), and [Arm CMSIS Cortex-M7 D-cache functions](https://arm-software.github.io/CMSIS_6/v6.3.0/Core/group__Dcache__functions__m7.html) document alignment requirements. They are not portable C APIs. A Linux kernel driver instead follows the operating system's mapping, direction, sync/unmap and ownership contracts (see [Linux Dynamic DMA mapping guide](https://docs.kernel.org/core-api/dma-api-howto.html#what-memory-is-dma-able)); a userspace pointer must not be substituted for a DMA bus address. Coherent allocations change cache visibility requirements, but do not remove the need for valid device ordering, completion and ownership.

**Independent practice (host model, not hardware):** draw the isolated slots for 23 payload bytes starting at an aligned 32-byte boundary, then for 33 bytes. The minimal full-line storage is 32 and 64 bytes respectively, but the transfer lengths remain 23 and 33. Implement an address-range calculator using integer offsets and compare the computed whole-line set against a slower reference that enumerates each touched byte; test aligned start/end, a one-byte crossing, zero length, and overflow. In a separate abstract model, keep independent cached and RAM byte arrays, repeat the flag/payload example in both orders, and detect wrong final bytes with known patterns. If you cannot explain the mismatch, return to the ownership table and mark which agent holds the latest copy of each line. On a real board, use the specific DMA/cache/MPU documentation, guard patterns before and after allocation, distinct sample sequence numbers, and repeat transfers under CPU load. Record actual addresses, cache settings and observed results; a host model cannot establish target cache behavior.

**New design example:** A producer emits 200/s; a worker may be unavailable for 0.8 s. At least ceil(160)=160 arriving samples need storage during this pause, plus any prior backlog, burst and boundary/metadata margin. At eight bytes each, incoming samples alone need 1280 bytes. A system whose average worker rate is below producer rate cannot solve indefinite overload just by adding finite RAM.

<a id="ese-arch-04"></a>

### 19. Interface throughput and latency budgets

| Interface | Typical use | Read before designing |
| --- | --- | --- |
| UART | Console or serial module | Baud, frame bits, flow control |
| SPI | Flash, display, sensor | CPOL/CPHA, chip select, bit order, max clock |
| I²C | Shared low/moderate-rate sensor bus | Address width, ACK, repeated START, pull-ups, clock stretching |
| Timer/PWM | Periodic sampling and output | Source clock, divider, reload, duty and update timing |

**E3.** UART at 115200 baud with 8N1 uses ten line bit periods per data byte. Ideal payload limit 11,520 bytes/s before gaps and framing. For a 24-byte payload at 9600 baud, ideal time=24×10/9600=25 ms.

I²C ideal 400 kHz read two bytes with register pointer write: address W, register, address R, data1, data2. Each costs eight bits plus ACK/NACK bit, total 45 clocks =112.5 µs; exclude START/STOP constraints, clock stretching, retries, bus contention and driver time.

```mermaid
sequenceDiagram
    participant M as I2C controller
    participant T as Target
    M->>T: START, address plus write
    T-->>M: ACK
    M->>T: Register pointer
    T-->>M: ACK
    M->>T: Repeated START, address plus read
    T-->>M: ACK
    T->>M: First data byte
    M-->>T: ACK
    T->>M: Second data byte
    M-->>T: NACK, STOP
```

This is a representative register read, not a universal sensor protocol. Confirm actual sensor datasheet sequence, including whether reading register(s) causes side effects.

**Lab scope for real board bring-up:** Verify supply and GND, correct I/O voltage and wiring, idle levels, clock and select; then decode a bus transaction and device identity, check driver errors, and measure repeated latency. One valid exchange is not evidence of reliability. Inject a supported NACK/timeout scenario and verify recovery and error counts without unbounded retries. See [Embedded System Design](ESE_Core/01_Embedded_System_Design.md) for driver details.

<a id="ese-arch-05"></a>

### 20. Partition CPU, DSP, FPGA and NPU work

Control path selects operations; datapath carries out operations and moves data. A repeating per-element transform might benefit from vector/DSP operations or a pipelined FPGA. Small batches may not justify transfers or accelerator startup.

**E4.** FPGA pipeline at 50 MHz, latency eight cycles, initiation interval one cycle, no stalls. Each period is 20 ns. First item latency=160 ns. One hundred items: last input arrives 99 cycles after first; output at cycle 107, or 2.14 µs from first input. Steady-state rate=50 million records/s under these assumptions. Valid/ready backpressure and clock-domain crossings change timing. Review [programmable logic](Logic_Design.md) for timing and handshake implementation.

**New accelerator budget:** CPU kernel 2.5 ms per frame. Accelerator compute=0.5 ms, setup=0.6 ms, transfer in/out=0.8 ms total, no overlap. Total accelerator path=1.9 ms (only 1.32× end-to-end kernel speedup, not 5×). Measure energy and numerical behavior too; compression, quantization and memory traffic may alter accuracy.

<a id="ese-arch-06"></a>

### 21. From schematic to evidence

Do bring-up in small steps: confirm rails, reset/clock, minimal debug output, one peripheral, then integration. Define measurable pass conditions and observability before selecting hardware.

| Document or artifact | Question it answers |
| --- | --- |
| Datasheet | Electrical limits, pins, capabilities and variants |
| Reference manual | Register semantics and peripheral behavior |
| Errata | Known silicon issues and applicable revisions |
| Schematic | Board-level wiring and power paths |
| Driver/HAL documentation | Software contract, options and errors |
| Logic-analyzer or oscilloscope capture | What signals and timings occurred under recorded conditions |
| Linker map | Static placement and symbol size |
| Trace/log report | Which version/workload produced which observations |

A portfolio project should record board and MCU model, revision, toolchain, source commit, firmware image checksum, reference-manual sections, test inputs, evidence and limits. Host simulation, target compilation, and on-device operation are distinct evidence levels.

## Part IV — Practical labs, exercises and references

<a id="org-10"></a>
<a id="arch-10"></a>

### 22. Lab 3 — benchmark row-major order without assuming a speedup

Save the following as layout_bench.c on a POSIX host. It allocates a row-major matrix, initializes deterministic values, warms both traversal orders, alternates the order over five repeats, compares results, and prints elapsed monotonic wall-clock time. It is an educational benchmark, not a hardware specification. Use moderate matrix sizes first.

```c
#define _POSIX_C_SOURCE 200809L
#include <inttypes.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <time.h>

enum { ROWS = 1024, COLS = 1024, RUNS = 5 };
static uint64_t sum_row(const uint32_t *a) {
    uint64_t s = 0;
    for (size_t r = 0; r < ROWS; ++r)
        for (size_t c = 0; c < COLS; ++c)
            s += a[r * COLS + c];
    return s;
}
static uint64_t sum_col(const uint32_t *a) {
    uint64_t s = 0;
    for (size_t c = 0; c < COLS; ++c)
        for (size_t r = 0; r < ROWS; ++r)
            s += a[r * COLS + c];
    return s;
}
static double now_s(void) {
    struct timespec t;
    if (clock_gettime(CLOCK_MONOTONIC, &t) != 0) {
        perror("clock_gettime");
        exit(EXIT_FAILURE);
    }
    return (double)t.tv_sec + (double)t.tv_nsec / 1e9;
}
int main(void) {
    const size_t n = (size_t)ROWS * COLS;
    uint32_t *a = malloc(n * sizeof *a);
    if (!a) return EXIT_FAILURE;
    for (size_t i = 0; i < n; ++i) a[i] = (uint32_t)(i % 100);
    uint64_t ref = sum_row(a);
    if (ref != sum_col(a)) {
        free(a);
        return EXIT_FAILURE;
    }
    printf("bytes=%zu checksum=%" PRIu64 "\n", n * sizeof *a, ref);
    for (int k = 0; k < RUNS; ++k) {
        for (int j = 0; j < 2; ++j) {
            int col = (k + j) % 2;
            double t0 = now_s();
            uint64_t s = col ? sum_col(a) : sum_row(a);
            double t1 = now_s();
            if (s != ref) {
                free(a);
                return EXIT_FAILURE;
            }
            printf("%s %.6f ms\n", col ? "col" : "row", (t1-t0)*1000.0);
        }
        // Modify one element between repeats to prevent treating all
        // iterations as an unchanged matrix; maintain expected sum.
        ++a[0];
        ++ref;
    }
    free(a);
    return EXIT_SUCCESS;
}
```

```sh
cc -std=c11 -Wall -Wextra -Werror -O2 layout_bench.c -o layout_bench
./layout_bench
```

Record machine, OS, compiler/version and flags. The optimizer may transform or vectorize loops, and it may recognize redundant work; inspect emitted assembly or use separate compilation if a timing looks implausibly short. The example compares checksums to detect indexing mistakes, not all possible errors. Exclude allocation and initialization from timing as above; optionally measure complete application elapsed time separately. Do not interpret interpreter overhead in a Python loop as a direct cache timing. Repeat with several sizes, e.g. 16×16, 256×256 and 1024×1024; compare median, minimum and maximum with consistent methodology. Use enough samples for a meaningful p99.

| Record | Fill after measuring |
| --- | --- |
| CPU / OS / toolchain / flags | Pending |
| Matrix size / byte footprint | Pending |
| Checksum agreement | Pending |
| Warm-up and run order | Pending |
| Median, min, max of each order | Pending |
| Optimizer inspection | Pending |
| Interpretation and limitations | Pending |

<a id="ese-arch-07"></a>

### 23. Cumulative exercises

Attempt each set before revealing answers. Distinguish model arithmetic from hardware measurements.

**Organization set**

1. Decode 11110110 as signed eight-bit two's complement.
2. Four-byte array base 0x2000: find element index 5.
3. Calculate offset/index/tag widths for an 8 KiB direct-mapped cache, 32-byte line, 32-bit address.
4. Ideal five-stage pipeline, eight instructions: how many cycles?
5. Why cannot a Raspberry Pi shell directly execute the RV32I assembly fragment?
6. Encode signed −1 as a 16-bit word and give its little-endian bytes.
7. A 1 MHz clock, combinational path 950 ns, overhead 80 ns. Can the simplified setup constraint be met?
8. Trace the assembly sum with zero elements and with [0xffffffff, 1]. What is the return?

<details>
<summary>Organization solutions</summary>

1. −10. 2. 0x2014, because 5×4=20. 3. 256 lines; offset 5, index 8, tag 19. 4. 8+5−1=12 cycles. 5. The shell is not an assembler; the Pi 3 CPU is Arm, so use a RISC-V toolchain/emulator and appropriate execution environment. 6. 0xFFFF, bytes FF FF. 7. Period=1000 ns; 950+80=1030 ns exceeds it. No. 8. Zero iterations, no loads, return 0; second case wraps modulo 2³² to 0.

</details>

**Architecture set**

1. IC=2×10⁸, CPI=1.5, clock=2 GHz; CPU time?
2. 90% of original time ideally parallel across eight cores. Speedup and limiting value?
3. Cache hit time 2 ns, miss rate 4%, additional penalty 80 ns; AMAT?
4. 16 KiB, four ways, 64-byte lines, 32-bit byte address; sets and field widths?
5. Page size 4 KiB, VA=0x3456; VPN 3 maps to PPN 9; PA?
6. Peak 200 GFLOP/s, BW 40 GB/s, intensity two FLOP/byte; upper bound?
7. Low CPU utilization yet slow alarm; is CPU necessarily too weak?
8. A 50%-parallel task adds 10% of original time in overhead after acceleration to four workers. New time fraction and speedup?

<details>
<summary>Architecture solutions</summary>

1. 0.15 s. 2. 1/(0.1+0.9/8)=4.706×, limit 10×. 3. 2+0.04×80=5.2 ns. 4. 64 sets, offset 6, index 6, tag 20. 5. Offset 0x456 gives PA 0x9456. 6. min(200,40×2)=80 GFLOP/s. 7. No; inspect device, lock, network and scheduling waits with timestamps. 8. 0.5+0.5/4+0.1=0.725; speedup≈1.379×.

</details>

**Embedded architecture set**

1. 25 samples/s at 12 bytes each, worker stops 0.8 s. Incoming minimum buffer demand?
2. 64 KiB SRAM, globals 12 KiB, stacks 16 KiB, buffers 8 KiB: remainder? Is it proof of stack safety?
3. 9600-baud UART 8N1, 24 payload bytes: transmission time?
4. Why cannot a Linux Arm executable necessarily run on a Cortex-M board with an Arm core?
5. A sensor responds correctly once. Design two timing/recovery tests.
6. Two 48-sample buffers, sampling rate 240/s, 10 bytes/sample. How much total buffer storage and worker time budget between swaps?
7. A block of 40 records arrives every 200 ms and CPU processing needs 15 ms/block. What's the ideal CPU duty percentage? What else matters?
8. How would you detect false sharing without assuming it from runtime alone?

<details>
<summary>Embedded architecture solutions</summary>

1. 20 records, 240 bytes before burst/backlog/metadata margin. 2. 28 KiB; not proof of stack safety because each stack has its own limit and paths. 3. 25 ms ignoring gaps. 4. ISA variant, register width, ABI, loader, runtime, OS and peripheral interfaces can differ. 5. Log latency/jitter across a long normal run; inject NACK/timeout and verify bounded recovery plus error/loss counters. 6. 2×48×10=960 bytes; one fill period=48/240=200 ms, actual guarantee needs scheduling and ownership margin. 7. 15/200=7.5% before ISR, transport and RTOS cost; inspect deadline, power, backlog and jitter. 8. Compare controlled adjacent/separated or per-thread local-counter designs with identical validated workload; use available coherence/performance counters and careful placement. A speed change alone is not proof.

</details>

### 24. Portfolio progression: architecture evidence, not invented claims

- [ ] Trace a small sensor array in C, at least one assembly target, and memory bytes.
- [ ] Build inspect_bits and cache_trace; add invalid-input and boundary tests.
- [ ] Write a hardware-independent timing and storage budget for a wearable logger.
- [ ] Compare two scheduling/buffer architectures using documented assumptions and measured host tests.
- [ ] Reproduce a row/column benchmark with checksum, flags and raw timing table.
- [ ] Later inspect a real MCU linker map, startup source and measured stack margin.
- [ ] Later measure peripheral transactions and record loss statistics on a target board.
- [ ] Document observed versus modeled values and explicit limitations.

The first five tasks can be done on the Mac without a board. The final two require a supported target or appropriately scoped hardware access. No board results are asserted here.

<a id="org-11"></a>
<a id="arch-11"></a>
<a id="ese-arch-08"></a>

### 25. Primary sources and reading plan

Original examples and calculations in this workbook are instructional, with assumptions stated; they are not copied solutions to a paid textbook. For Patterson & Hennessy's *Computer Organization and Design RISC-V Edition*, second edition, the [publisher's catalog](https://shop.elsevier.com/books/computer-organization-and-design-risc-v-edition/patterson/978-0-12-820331-6) maps performance to chapter 1, ISA to chapter 2, arithmetic to chapter 3, processor to chapter 4, memory hierarchy to chapter 5, parallelism to chapter 6 and logic to Appendix A. Consult the actual edition for assigned readings.

| Source | Reading purpose |
| --- | --- |
| [MIT OCW 6.004 (Spring 2017)](https://ocw.mit.edu/courses/6-004-computation-structures-spring-2017/) | Logic through processors and memory |
| [MIT 6.004 tutorial problems](https://ocw.mit.edu/courses/6-004-computation-structures-spring-2009/pages/tutorial-problems/) and [Beta documentation](https://ocw.mit.edu/courses/6-004-computation-structures-spring-2009/resources/mit6_004s09_lab_beta_doc/) | Practice with posted solutions; Beta is its own teaching ISA |
| [MIT pipelining annotated slides](https://ocw.mit.edu/courses/6-004-computation-structures-spring-2017/pages/c7/c7s1/) | Pipeline timing |
| [Cornell CS 3410 course notes](https://www.cs.cornell.edu/courses/cs3410/2026sp/) | End-to-end machine organization |
| [RISC-V RV32I v2.1](https://docs.riscv.org/reference/isa/v20240411/unpriv/rv32.html) and [ELF psABI](https://riscv-non-isa.github.io/riscv-elf-psabi-doc/) | Instruction semantics, encoding and ABI |
| [WG14 N1570 C11 draft](https://www.open-std.org/jtc1/sc22/wg14/www/docs/n1570.pdf) | Language semantics, signed arithmetic, character access, concurrency |
| [GCC volatile documentation](https://gcc.gnu.org/onlinedocs/gcc/Volatiles.html) | Why volatile does not impose general memory ordering |
| [Dive Into Systems](https://diveintosystems.org/book/index.html) | Public textbook chapters 5, 11, 14 |
| [MIT 6.5900 Fall 2023 lecture notes](https://csg.csail.mit.edu/6.5900F23/lecnotes.html) | Advanced architecture after foundations |
| [Roofline report](https://www2.eecs.berkeley.edu/Pubs/TechRpts/2008/EECS-2008-134.html) | Compute and bandwidth limits |
| [Arm CMSIS Core](https://arm-software.github.io/CMSIS_6/latest/Core/index.html), [startup](https://arm-software.github.io/CMSIS_6/latest/Core/startup_c_pg.html), [NVIC](https://arm-software.github.io/CMSIS_6/main/Core/group__NVIC__gr.html) | Cortex-M processor interfaces and boot |
| [Linux DMA API HOWTO](https://docs.kernel.org/core-api/dma-api-howto.html) | CPU/device addresses, coherent and streaming DMA |
| [NXP I²C UM10204](https://www.nxp.com/docs/en/user-guide/UM10204.pdf) | Bus transaction and electrical constraints |
| [UT Austin serial communication](https://users.ece.utexas.edu/~valvano/Volume1/IntroToEmbSys/Ch9_SerialCommunication.htm) | Serial frames and interrupts |
| [AMD UG949 clock-domain crossing](https://docs.amd.com/r/2024.1-English/ug949-vivado-design-methodology/Clock-Domain-Crossing) | Safe CDC structures and timing methodology |
| [Raspberry Pi 3 Model B specifications](https://www.raspberrypi.com/products/raspberry-pi-3-model-b/) and [processor documentation](https://www.raspberrypi.com/documentation/computers/processors.html) | Distinguish concrete Arm targets |

#### Focused reading index

| Original reference ID | Source | Focus |
| --- | --- | --- |
| S1 | [MIT OCW 6.004, Spring 2017](https://ocw.mit.edu/courses/6-004-computation-structures-spring-2017/) | Course structure |
| S2 | [MIT OCW 6.004 Tutorial Problems, Spring 2009](https://ocw.mit.edu/courses/6-004-computation-structures-spring-2009/pages/tutorial-problems/); [Beta documentation](https://ocw.mit.edu/courses/6-004-computation-structures-spring-2009/resources/mit6_004s09_lab_beta_doc/) | Public practice and teaching ISA |
| S3 | [Cornell CS 3410: Numbers](https://www.cs.cornell.edu/courses/cs3410/2026sp/notes/numbers.html) | Two's complement |
| S4 | [RISC-V RV32I v2.1, 20240411 specification](https://docs.riscv.org/reference/isa/v20240411/unpriv/rv32.html) | RV32I instruction semantics and encoding |
| S5 | [Cornell CS 3410: Floating Point](https://www.cs.cornell.edu/courses/cs3410/2026sp/notes/float.html) | Floating-point and fixed-point representation |
| S6 | [Cornell CS 3410: Gates & Logic](https://www.cs.cornell.edu/courses/cs3410/2026sp/notes/logic.html) | Logic gates |
| S7 | [Cornell CS 3410: Stateful Logic](https://www.cs.cornell.edu/courses/cs3410/2026sp/notes/state.html) | Stateful logic |
| S8 | [MIT 6.004: Pipelining annotated slides](https://ocw.mit.edu/courses/6-004-computation-structures-spring-2017/pages/c7/c7s1/) | Pipeline timing |
| S9 | [Dive Into Systems, Chapter 5](https://diveintosystems.org/book/C5-Arch/index.html) | ISA and microarchitecture |
| S10 | [RISC-V ELF psABI](https://riscv-non-isa.github.io/riscv-elf-psabi-doc/) | Calling conventions |
| S11 | [Cornell CS 3410: Calling Conventions](https://www.cs.cornell.edu/courses/cs3410/2026sp/notes/asm-call.html) | Stack and procedure calls |
| S12 | [Cornell CS 3410: CPU Architecture](https://www.cs.cornell.edu/courses/cs3410/2026sp/notes/arch.html) | CPU datapath |
| S13 | [MIT 6.5900 Fall 2023, L05](https://csg.csail.mit.edu/6.5900F23/Lectures/L05.pdf) | Hazards and forwarding |
| S14 | [Dive Into Systems §11.1](https://diveintosystems.org/book/C11-MemHierarchy/mem_hierarchy.html) | Memory hierarchy |
| S15 | [Cornell CS 3410: Caches](https://www.cs.cornell.edu/courses/cs3410/2026sp/notes/caches.html) | Cache mapping |
| S16 | [Dive Into Systems §11.4.1](https://diveintosystems.org/book/C11-MemHierarchy/caching.html) | Read trace |
| S17 | [Linux Kernel: Dynamic DMA mapping Guide](https://docs.kernel.org/core-api/dma-api-howto.html) | DMA mapping and synchronization |
| S18 | [Cornell CS 3410: Interrupts](https://www.cs.cornell.edu/courses/cs3410/2026sp/notes/interrupt.html) | Interrupts |
| S19 | [Elsevier: COD RISC-V, 2nd edition](https://shop.elsevier.com/books/computer-organization-and-design-risc-v-edition/patterson/978-0-12-820331-6) | Edition and public chapter list |
| S20 | [WG14 C11 committee draft N1570](https://www.open-std.org/jtc1/sc22/wg14/www/docs/n1570.pdf) | C arithmetic, object representation and aliasing |
| A1 | [Dive Into Systems, Chapter 5](https://diveintosystems.org/book/C5-Arch/index.html) | ISA and microarchitecture |
| A2 | [Cornell CS 3410, Performance lecture](https://www.cs.cornell.edu/courses/cs3410/2019sp/schedule/slides/08-performance-notes.pdf) | CPU performance equation |
| A3 | [Cornell CS 3410, Parallel Performance](https://www.cs.cornell.edu/courses/cs3410/2026sp/notes/parallel-perf.html) | Parallel performance and measurement |
| A4 | [Dive Into Systems §14.4.1](https://diveintosystems.org/book/C14-SharedMemory/performance_basics.html) | Speedup and efficiency |
| A5 | [MIT 6.5900 Fall 2023, L05](https://csg.csail.mit.edu/6.5900F23/Lectures/L05.pdf) | Pipelining and hazards |
| A6 | [MIT 6.5900 Fall 2023, L08](https://csg.csail.mit.edu/6.5900F23/Lectures/L08.pdf) | Branch prediction |
| A7 | [MIT 6.5900 Fall 2023, L07](https://csg.csail.mit.edu/6.5900F23/Lectures/L07.pdf) | Out-of-order execution and renaming |
| A8 | [Dive Into Systems §11.4](https://diveintosystems.org/book/C11-MemHierarchy/caching.html) | Caching and write policies |
| A9 | [Cornell CS 3410, Caches](https://www.cs.cornell.edu/courses/cs3410/2026sp/notes/caches.html) | AMAT and cache hierarchy |
| A10 | [Dive Into Systems, Locality](https://diveintosystems.org/book/C11-MemHierarchy/locality.html) | Locality |
| A11 | [Cornell CS 3410, Virtual Memory](https://www.cs.cornell.edu/courses/cs3410/2026sp/notes/vm.html) | Virtual memory and translation |
| A12 | [Linux Kernel, DMA mapping Guide](https://docs.kernel.org/core-api/dma-api-howto.html) | CPU and DMA addresses |
| A13 | [MIT 6.5900 Fall 2023, L12](https://csg.csail.mit.edu/6.5900F23/Lectures/L12.pdf) | Coherence |
| A14 | [MIT 6.5900 Fall 2023, L14](https://csg.csail.mit.edu/6.5900F23/Lectures/L14.pdf) | Memory consistency |
| A15 | [Cornell CS 3410, Atomics](https://www.cs.cornell.edu/courses/cs3410/2026sp/notes/atomics.html) | Atomic operations |
| A16 | [L18 Vector Computers](https://csg.csail.mit.edu/6.5900F23/Lectures/L18.pdf); [L19 GPUs](https://csg.csail.mit.edu/6.5900F23/Lectures/L19.pdf) | Vector processors and GPUs |
| A17 | [Williams, Waterman & Patterson, Roofline technical report](https://www2.eecs.berkeley.edu/Pubs/TechRpts/2008/EECS-2008-134.html) | Operational intensity and performance bound |
| A18 | [Raspberry Pi 3 Model B](https://www.raspberrypi.com/products/raspberry-pi-3-model-b/); [Processors documentation](https://www.raspberrypi.com/documentation/computers/processors.html) | Board specifications and cores |
| A19 | [GCC: Volatiles](https://gcc.gnu.org/onlinedocs/gcc/Volatiles.html); [WG14 N1570](https://www.open-std.org/jtc1/sc22/wg14/www/docs/n1570.pdf) | Volatile and C data races |

Use open-course exercises with their own assumptions and processor conventions. Check the exact target's current reference manual and errata before relying on particular timing, cache, power or memory-ordering behavior. Last review: December 2026.
