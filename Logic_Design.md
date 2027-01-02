# Logic Design and Programmable Logic for Embedded Systems

> A complete learning workbook from binary representation and logic gates through synchronous circuits, finite-state machines, RTL, FPGA data paths and verification. The former Programmable Logic Embedded System Design notes are integrated into Chapters 9–11. All numerical examples are teaching models unless otherwise labeled. No commercial FPGA timing or physical board measurement is implied.

[Study roadmap](README.md) | [Computer organization and architecture](Computer_Architecture.md) | [Embedded system design](ESE_Core/01_Embedded_System_Design.md) | [Verification](ESE_Core/09_Verification_and_Reliability.md) | [Project roadmap](ESE_Core/Projects.md)

## How to use this workbook

A digital circuit is a specification implemented in physical components. Start with an ordinary requirement, decide which values are inputs and outputs, and write their meaning. Then ask whether the output depends on the current input alone or requires remembering earlier events. That question determines whether a combinational circuit suffices or a state machine is needed.

For example, an indicator lights if a door is closed (D=1) and a button is pressed (S=1): M=D AND S. Only one of four input combinations lights it. If a momentary press should keep the indicator on until another event, introduce state and define reset and transition rules.

| Route | Concepts | Evidence of learning |
| --- | --- | --- |
| CH0–1 | Digital levels, encoding, addition, signedness | Decode bit patterns and compute full-width results |
| CH2–3 | Boolean identities, canonical expressions, Karnaugh maps | Derive and check a minimized expression |
| CH4 | MUX, decoding, adders, comparators, ALU | Draw a combinational datapath |
| CH5–6 | Latches, flip-flops, timing, counters | Predict state at each edge and compute timing slack |
| CH7–8 | Finite-state machines, memory and data paths | Design a stream-processing controller and trace it |
| CH9–11 | SystemVerilog, FPGA, valid/ready, FIFO, CDC and tools | Run self-checking testbenches and make evidence-based claims |

```mermaid
flowchart TD
    R["Requirement in words"] --> S["Truth table or state table"]
    S --> B["Combinational equations"]
    S --> Q["State register if needed"]
    Q --> B
    B --> Q
    B --> Y["Outputs"]
    C["Clock and reset"] --> Q
    Y --> V["Check against expected behavior"]
```

Notation: X denotes an input, Y an output, Q present state and Q+ next state. A prime or overbar means NOT, juxtaposition AND, plus OR and XOR is exclusive OR. A minterm sum uses OR; a maxterm product uses AND. In this workbook an effective edge is the sampling edge specified by the interface. Trace the inputs immediately before that edge, then update state after it. Do not infer hardware order from the order of software-like statements.

## CH0 — Digital abstraction and basic logic

### 0.1 A bit is implemented by a physical signal

Analog signals vary continuously. Digital abstraction assigns ranges of physical quantities to logic values, not just single exact voltages.

| Quantity | Meaning |
| --- | --- |
| VIL,max | Highest guaranteed LOW input voltage |
| VIH,min | Lowest guaranteed HIGH input voltage |
| VOL,max | Highest guaranteed LOW output voltage |
| VOH,min | Lowest guaranteed HIGH output voltage |

The range between guaranteed input thresholds is not promised to decode consistently. The output guarantee and input requirement determine noise margin. Logic 1 need not be equal to the supply, and different families have different thresholds. Never infer an input's absolute-maximum rating from a logic-level margin.

**L01 — Noise margin.** Let VOH,min=2.9 V, VIH,min=2.0 V, VIL,max=0.8 V and VOL,max=0.3 V.

$$NM_H=2.9-2.0=0.9\ V,\qquad NM_L=0.8-0.3=0.5\ V$$

These are modeled guaranteed margins under the corresponding specified supply, load and temperature conditions. They do not mean it is safe to exceed an input rating by that amount. See [MIT digital abstraction](https://ocw.mit.edu/courses/6-004-computation-structures-spring-2017/pages/c2/c2s1/).

```mermaid
flowchart LR
    A["Output driver: LOW or HIGH guarantee"] --> B["Physical interconnect"]
    B --> C["Receiver input threshold"]
    C --> D{"Within a guaranteed input range?"}
    D -->|Yes| E["Digital 0 or 1"]
    D -->|No| F["Not a guaranteed logic interpretation"]
```

### 0.2 Truth tables and gates

n independent binary inputs have 2^n combinations. A truth table lists every permitted combination.

| A | B | AND | OR | XOR | NAND | NOR | XNOR |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | 0 | 0 | 0 | 0 | 1 | 1 | 1 |
| 0 | 1 | 0 | 1 | 1 | 1 | 0 | 0 |
| 1 | 0 | 0 | 1 | 1 | 1 | 0 | 0 |
| 1 | 1 | 1 | 1 | 0 | 0 | 0 | 1 |

NOT maps 0 to 1 and 1 to 0. XOR of two inputs reports inequality. Chaining XOR over more than two inputs reports odd parity, not exactly one set bit. Example: 1 XOR 1 XOR 1 =1.

### 0.3 Combinational versus sequential

| Class | Mathematical model | Example |
| --- | --- | --- |
| Combinational | Y=f(X) once inputs and outputs settle | Adder, selector |
| Sequential | Q+=g(Q,X), output may depend on Q and X | Counter, protocol controller |

An elevator needs current floor, door state and direction, not just the current requested floor. Those remembered quantities are state. Combinational logic still takes finite time to settle; absence of memory does not imply zero delay.

<a id="ld-1"></a>

## CH1 — Number systems and representation

### 1.1 Binary, hexadecimal, bits and bytes

A binary digit is one bit, a hexadecimal digit groups four bits. This workbook assumes eight-bit bytes. Word size is defined by the representation or device.

$$1011_2=1\times2^3+0\times2^2+1\times2+1=11_{10}$$

| Binary | Hex | Decimal |
| --- | --- | --- |
| 1010 1111 | 0xAF | 175 |
| 0010 1101 | 0x2D | 45 |
| 0000 1111 | 0x0F | 15 |

**L02 — Convert 45 to binary.** Repeated division by two gives remainders 1,0,1,1,0,1. Reverse them: 101101. For an eight-bit unsigned representation, write 00101101. Check 32+8+4+1=45.

### 1.2 Binary addition and half adder

1+1=10₂; 1+1+1=11₂. Keep the carry separately. 1011+0110=10001 (11+6=17); a four-bit result alone is 0001, with carry-out one.

A half adder adds A and B with no incoming carry.

$$S=A\oplus B,\qquad C=AB$$

| A | B | Carry | Sum |
| --- | --- | --- | --- |
| 0 | 0 | 0 | 0 |
| 0 | 1 | 0 | 1 |
| 1 | 0 | 0 | 1 |
| 1 | 1 | 1 | 0 |

The full adder in CH4 adds the carry from the lower position. Use it to construct multi-bit adders.

### 1.3 Leading zeros, sign extension and widths

Unsigned 1011 and 00001011 are both eleven. The second happens to use eight bits; zero extension does not automatically mean eight bits. But signed four-bit two's complement 1011 means −5; to eight bits it sign-extends to 11111011.

| Task | Hardware abstraction |
| --- | --- |
| Represent a value | Bit vector and a type or encoding |
| Evaluate condition | Gates |
| Add or compare | Adder, comparator, ALU |
| Retain result | Register |
| Coordinate a sequence | FSM and datapath |

For n bits, unsigned range is 0 to 2^n−1. Two's complement range is −2^(n−1) to 2^(n−1)−1; the high bit has negative positional weight. Don't interpret it as a detachable sign flag.

**L03 — Eight-bit 13−22.** 13=00001101; 22=00010110. Complement and increment 22 →11101010. Add to 13 →11110111, which means −9. Both operands and mathematical result fit the width; no signed overflow.

**L04 — Carry versus signed overflow.** Four-bit 7+3 =0111+0011=1010, no carry-out, but signed 10 cannot fit (max +7). Four-bit 1111+0001=0000 with carry, yet signed −1+1=0 is valid. Equal-sign addition with opposite-sign result signals two's-complement signed overflow; equivalently, the carry into the most significant bit XOR carry out. HDL fixed-width results and C language arithmetic rules are not identical: C signed overflow is undefined.

### 1.4 Binary fractional values and alternate codes

Fractional positions have weights 2^-1, 2^-2, and so on. **L05:** 10.101₂ =2+1/2+1/8=2.625. Decimal 0.1 has no finite exact binary fraction.

| Code | Example / caveat |
| --- | --- |
| Pure binary | 59 = 00111011 |
| Binary-coded decimal (BCD) | 59 = 0101 1001; digit encodings 1010–1111 are invalid |
| Reflected Gray code | 000,001,011,010,110,111,101,100; adjacent codes differ in one bit |
| Even parity | Add a bit so total number of ones is even; detects odd numbers of flipped bits, not every even number |

**L06 — Gray conversion.** For binary 1011, G=B XOR (B>>1)=1110. Restore binary by cumulative XOR from the most significant bit. The Gray sequence for a four-bit count is different from merely reversing the bits. Gray encoding can support certain FIFO pointer crossings, but alone is not a complete synchronization solution.

**New exercise:** Two independent eight-bit signed accelerometer counts are added. Mathematical range is −256..254, requiring a nine-bit signed sum. If you concatenate a zero rather than sign-extend each input, negative data is misinterpreted. Keep dimensional units and representation separate: ADC counts are not yet calibrated acceleration.

<a id="ld-2"></a>

## CH2 — Boolean algebra

Boolean identities are exact over 0/1. Check them by truth tables whenever a transformation is uncertain.

| Law | OR form | AND form |
| --- | --- | --- |
| Identity | A+0=A | A·1=A |
| Domination | A+1=1 | A·0=0 |
| Idempotence | A+A=A | AA=A |
| Complement | A+A'=1 | AA'=0 |
| Commutative | A+B=B+A | AB=BA |
| Associative | (A+B)+C=A+(B+C) | (AB)C=A(BC) |
| Distributive | A+BC=(A+B)(A+C) | A(B+C)=AB+AC |
| Absorption | A+AB=A | A(A+B)=A |

De Morgan's laws:

$$\overline{AB}=\overline A+\overline B,\qquad \overline{A+B}=\overline A\,\overline B$$

Negating a whole product swaps AND for OR and negates each term; the reverse is also true.

**L07 — Simplify.** A'B+AB=B(A'+A)=B. (A+B)(A+B')=A+BB'=A. A seemingly complex condition may be just a wire. Synthesis and physical mapping determine actual area and time; number of paper terms is not a resource report.

**NAND and NOR are universal.** With NAND, NOT A=NAND(A,A), A AND B=NAND(N,N) with N=NAND(A,B), A OR B=NAND(NAND(A,A),NAND(B,B)). With NOR, NOT A=NOR(A,A); OR uses NOR followed by NOT, and AND uses inverted inputs to NOR.

**L08 — NAND implementation of AB+CD.** N1=NAND(A,B), N2=NAND(C,D), F=NAND(N1,N2). By De Morgan, F=AB+CD. The equivalent NOR implementation can be obtained from a product-of-sums form. Real area, latency and power depend on technology and routing.

<a id="ld-3"></a>

## CH3 — Specifications, SOP/POS and Karnaugh maps

### 3.1 Minterms and maxterms

A canonical minterm contains each variable once and is true on exactly one input row. A canonical maxterm is an OR of every variable and false on exactly one row. Let A be the MSB; for ABC=101 (index 5), m5=AB'C and M5=A'+B+C'.

**L09 — Canonical forms.** Define F=1 for indices 1,2,5,7.

| ABC | Index | F |
| --- | --- | --- |
| 000 | 0 | 0 |
| 001 | 1 | 1 |
| 010 | 2 | 1 |
| 011 | 3 | 0 |
| 100 | 4 | 0 |
| 101 | 5 | 1 |
| 110 | 6 | 0 |
| 111 | 7 | 1 |

$$F=\Sigma m(1,2,5,7)=A'B'C+A'BC'+AB'C+ABC$$

$$F=\Pi M(0,3,4,6)=(A+B+C)(A+B'+C')(A'+B+C)(A'+B'+C)$$

SOP is an OR of products; POS is an AND of sums. Only terms with every variable are canonical. To verify a canonical expression, test every input row rather than sample one.

### 3.2 Karnaugh map rules

Place rows and columns in Gray order 00,01,11,10. Adjacent cells differ by one variable. For SOP, group 1 cells in power-of-two rectangles. Edges wrap; corners can be adjacent via wraparound. Diagonal cells alone are not adjacent. Group terms may overlap, but must never include a specified zero. Eliminate changing variables, retain fixed variables (complement if fixed zero). Cover all required ones; compare candidate covers when several exist. POS may be obtained by grouping zeros.

**L10 — Four-variable minimization.** F(A,B,C,D)=Σm(0,2,5,7,8,10,13,15).

| AB / CD | 00 | 01 | 11 | 10 |
| --- | --- | --- | --- | --- |
| 00 | 1 | 0 | 0 | 1 |
| 01 | 0 | 1 | 1 | 0 |
| 11 | 0 | 1 | 1 | 0 |
| 10 | 1 | 0 | 0 | 1 |

Four corners fix B=0,D=0: B'D'. Center four fix B=1,D=1: BD. Thus F=B'D'+BD = B XNOR D. A and C do not matter. The model later checks all 16 combinations. Remember that K-map simplicity is defined by this Boolean representation, not physical FPGA timing.

### 3.3 Don't-care is not an unknown

A don't-care specifies that either logical output is permitted for certain inputs. An HDL X can describe unknown four-state logic; it is not the same as a stable physical output or a permission to ignore a real invalid input.

**L11 — BCD at least 5.** Valid digits 0–9 only. G=Σm(5,6,7,8,9), d=Σm(10,11,12,13,14,15). A minimized expression is G=A+B(C+D). Check 0–9 only against the specified threshold. If illegal digits can occur, define a separate validity flag or safe behavior instead of assuming their outputs.

### 3.4 Glitches and hazards

**L12 — Static-1 hazard.** F=AB+A'C, B=C=1, only A changes 1→0. Both settled outputs are 1, but mismatched path delays can briefly make both product terms zero. Add consensus term BC:

$$F_{safe}=AB+A'C+BC$$

BC stays one through this single input change. The consensus theorem shows no steady-state change. This does not eliminate all hazards for multiple simultaneous input changes or arbitrary logic networks, and optimization can remove redundant terms. Do not use a general combinational result as a clock; register data with appropriate timing or use dedicated platform clocking resources.

```mermaid
flowchart LR
    A["A"] --> P["A AND B"]
    A --> N["NOT A"]
    N --> Q["NOT A AND C"]
    P --> O["OR output"]
    Q --> O
    B["B"] --> P
    C["C"] --> Q
    B --> CONS["Optional consensus: B AND C"]
    C --> CONS
    CONS --> O
```

<a id="ld-4"></a>

## CH4 — Combinational circuit design

Start with width, signedness, valid inputs and output contract. Derive behavior, simplify, select components, then verify function and timing independently.

### 4.1 Multiplexers and demultiplexers

A 2:1 MUX selects one of two data values:

$$Y=S'D_0+SD_1$$

S=0 selects D0, S=1 selects D1. A DEMUX steers an input to a selected output, with non-selected output behavior specified.

```mermaid
flowchart LR
    D0["D0"] --> M["2-to-1 MUX"]
    D1["D1"] --> M
    SEL["Select S"] -.-> M
    M --> Y["Y"]
```

**L13 — XOR from MUX.** Use A as select; when A=0, output B, when A=1, output B'. Connect D0=B,D1=B'. This is the special case of Shannon expansion F=A'F(A=0)+AF(A=1). A CPU can select an immediate or a register as an ALU input rather than duplicate an ALU.

### 4.2 Decoders and priority encoders

| Block | Behavior | Application |
| --- | --- | --- |
| Decoder | n-bit code selects one of up to 2^n outputs | Address/register select |
| Encoder | Convert selected line to code | One-hot request |
| Priority encoder | Select highest-priority asserted request | Arbitration |

**L14 — Enabled 2-to-4 decoder.** Y0=EA1'A0', Y1=EA1'A0, Y2=EA1A0', Y3=EA1A0. E=0 clears all outputs; E=1 and A1A0=10 produces Y3Y2Y1Y0=0100. This is active-high logic; some real chips use active-low selection.

For a four-input priority encoder, D3 has highest priority.

| D3D2D1D0 | Valid | Code |
| --- | --- | --- |
| 1--- | 1 | 11 |
| 01-- | 1 | 10 |
| 001- | 1 | 01 |
| 0001 | 1 | 00 |
| 0000 | 0 | 00 (specified default) |

Without valid, code zero would be ambiguous. A dash here means that lower-priority inputs do not affect this result, not unconnected hardware pins.

### 4.2a — From a priority encoder to a fair round-robin arbiter

Imagine four sensor/communication clients sharing one memory-write port. A request bit means that the client has one eligible item to transfer; a grant identifies which item is actually accepted. Static priority can repeatedly serve the same client when every client requests continuously. **Round-robin arbitration** keeps a small amount of state so that a persistent eligible request cannot be bypassed forever merely because of its port number.

**Define the service contract first.** This is a teaching model with four ports (0–3), one item per service opportunity, and a shared synchronous resource that reports whether it can accept an item now. Sample the request mask and availability at a decision edge; no grant is issued when the resource cannot accept. It is not a full AXI ready/valid arbiter whose exposed valid and payload must remain stable under backpressure (see CH10). A real non-preemptive multicycle transfer must keep its owner until the documented completion point.

- State: a two-bit pointer p names the first port to examine, initially 0.
- If service is available, examine p, (p+1) mod 4, (p+2) mod 4, (p+3) mod 4 in that order; choose the first asserted request. Wrap from 3 to 0.
- Set exactly that port's grant bit, accept one item and set p to (winner+1) mod 4. A mask of zero or unavailable resource produces no grant and preserves p.
- Grant zero means nobody was accepted, not that port 0 won. One-hot grants distinguish these cases; if an encoded winner is exposed, add a valid bit.

**Worked trace:** mask columns are R3 R2 R1 R0, with 1 meaning request asserted. Each row is one decision edge.

| Requests | Service available? | p before | Grant mask | p after |
| --- | --- | ---: | --- | ---: |
| 1011 | yes | 0 | 0001 | 1 |
| 1011 | no | 1 | 0000 | 1 |
| 1011 | yes | 1 | 0010 | 2 |
| 0000 | yes | 2 | 0000 | 2 |
| 1011 | yes | 2 | 1000 | 0 |
| 1011 | yes | 0 | 0001 | 1 |

A fixed priority encoder as above would choose port 3 on every available row with mask 1011. The rotating pointer instead visits 0, 1, 3, 0; it skips inactive port 2 without wasting a service opportunity.

**Fairness bound, not a clock-time guarantee.** A continuously eligible port is granted within at most four available service opportunities (at most three other accepted items first). To see why, count the ports preceding the target in the current circular order. An accepted competitor must lie before the target; moving the start to immediately after that competitor strictly reduces the number of ports ahead of the target. Newly arriving competitors cannot increase this count, and an unavailable cycle does not change it. The bound requires the target to stay eligible, no intervening reset, equal-priority rotation, and a resource that eventually offers service. An indefinitely busy resource, a disabled request, or an external priority override can invalidate a wall-clock latency bound. Fair access does not imply equal bytes per second if real transactions have different sizes.

**Implementation and verification exercise:** Build a state-transition table first; derive a combinational winner from the current pointer and requests and update the pointer only when the modeled item is accepted. Exhaustively check all 4 × 16 × 2 = 128 one-step input/state tuples. Assert that the grant is zero or one-hot, is a subset of requests, and is zero whenever unavailable. Compare the chosen port with the minimum circular distance from p among eligible ports; assert pointer preservation without service. For a sustained request, vary the other three bits over four available opportunities and insert blocked cycles. Negative controls: rotate even when unavailable, or advance p by one from the old pointer instead of advancing past the accepted winner. Both violate the stated transition contract, even if a few all-requested traces happen to pass.

**Check yourself:** If p=2 and only R0 is asserted, what is the next pointer? Answer: 1 after the transfer, not 3. If the port is blocked, no transfer occurs and p stays 2. In a project, report measured wait distribution and longest observed wait separately from this abstract bound, and document the unit of arbitration (item, beat, or transaction). Do not infer timing closure or bus compliance from a software model.

Sources for the concepts: [University of Cambridge, SoC design and modelling: arbiter](https://www.cl.cam.ac.uk/teaching/1617/SysOnChip/materials.d/sp1-rtl/zhp711199d4d.html); [AMD UG1085, Round-Robin Arbitration](https://docs.amd.com/r/en-US/ug1085-zynq-ultrascale-trm/Round-Robin-Arbitration) describes a real DDR controller's final tie-break stage; its additional priority stages are not modeled here.

### 4.3 Full adder, ripple carry, addition/subtraction

$$S=A\oplus B\oplus C_{in},\quad C_{out}=AB+AC_{in}+BC_{in}=AB+(A\oplus B)C_{in}$$

| A B Cin | Cout | S |
| --- | --- | --- |
| 000 | 0 | 0 |
| 001 | 0 | 1 |
| 010 | 0 | 1 |
| 011 | 1 | 0 |
| 100 | 0 | 1 |
| 101 | 1 | 0 |
| 110 | 1 | 0 |
| 111 | 1 | 1 |

**L15 — Four-bit ripple addition.** A=0111,B=0011,C0=0. Trace from low to high bit.

| Bit | Ai | Bi | Incoming carry | Sum | Outgoing carry |
| --- | --- | --- | --- | --- | --- |
| 0 | 1 | 1 | 0 | 0 | 1 |
| 1 | 1 | 1 | 1 | 1 | 1 |
| 2 | 1 | 0 | 1 | 0 | 1 |
| 3 | 0 | 0 | 1 | 1 | 0 |

Sum=1010; signed overflow=C3 XOR C4=1. The full unsigned result is 10.

```mermaid
flowchart LR
    C0["Cin"] --> F0["Full adder 0"]
    F0 -->|Carry 1| F1["Full adder 1"]
    F1 -->|Carry 2| F2["Full adder 2"]
    F2 -->|Carry 3| F3["Full adder 3"]
    F3 --> C4["Cout"]
    F0 --> S0["S0"]
    F1 --> S1["S1"]
    F2 --> S2["S2"]
    F3 --> S3["S3"]
```

To share one adder for addition and subtraction, let M=0 for add and M=1 for subtract. XOR each bit of B with M, and use M as the initial carry. Compute low n bits of A+(B XOR repeated M)+M. This implements A+B or A+B'+1. Define carry and borrow flags separately; conventions differ.

### 4.4 Carry lookahead

Define Pi=Ai XOR Bi and Gi=AiBi. Then Ci+1=Gi+PiCi. Expanding one level gives C2=G1+P1G0+P1P0C0. This allows carries to be derived from earlier inputs rather than strictly waiting for each lower full adder.

**L16 — Carry and delay.** G1=0,P1=1,G0=1,P0=0,C0=0 produces C2=1. A simplified ripple critical path with three 60 ps carry stages and an 80 ps sum stage has 260 ps delay. Check other paths and actual mapped delay; arbitrary large fan-in is not free.

### 4.5 Comparators and ALU

Unsigned two-bit comparison:

$$EQ=(A_1\operatorname{XNOR}B_1)(A_0\operatorname{XNOR}B_0)$$
$$GT=A_1B_1'+(A_1\operatorname{XNOR}B_1)A_0B_0'$$

Compare the high bit first; if equal, compare low bit. Signed comparison must interpret signedness. For example, 1111 is unsigned 15 and signed −1 at four bits.

**L17 — Four-bit ALU.** A=0101 and B=0011.

| Op | Operation | Low four-bit result |
| --- | --- | --- |
| 00 | A+B | 1000 |
| 01 | A−B | 0010 |
| 10 | A AND B | 0001 |
| 11 | A OR B | 0111 |

Compute candidate results and select by MUX. Define a zero flag as result all zero; signed overflow is meaningful only for signed arithmetic operations under the contract. Do not accidentally retain a flag from a previous operation when computing AND.

**New design exercise:** A wearable sensor's eight-bit magnitude is classified as low (0–63), medium (64–127), high (128–255). Compare against 64 and 128. Rather than arbitrary gates, specify boundaries and verify 0,63,64,127,128,255; include every value in a software reference. If the signal is actually signed or calibrated, those same boundaries need different interpretation.

<a id="ld-5"></a>

## CH5 — Sequential logic and timing

### 5.1 SR latch and D latch

Latch is level-sensitive. For a cross-coupled NOR active-high SR latch:

| S | R | Q |
| --- | --- | --- |
| 0 | 0 | Retain |
| 0 | 1 | Reset to 0 |
| 1 | 0 | Set to 1 |
| 1 | 1 | Forbidden normal input; both NOR outputs zero and not complementary |

Releasing both inputs from the forbidden combination can yield delay-dependent state. NAND-based SR latch uses active-low controls and a different table. A D latch uses D and gate enable: transparent when enabled, holds when disabled. It is not edge-triggered.

### 5.2 Flip-flops

An edge-triggered D flip-flop samples D at the specified edge and retains the sampled state between edges if timing is valid.

**L18 — Latch versus flip-flop.** G/clock goes high at 10 ns and low at 20 ns. D starts zero and changes to one at 15 ns. Ignore propagation delay and assume valid setup/hold.

| Component | After 10 ns | After 15 ns | After 20 ns |
| --- | --- | --- | --- |
| High-transparent D latch | 0 | 1 | Retains 1 |
| Rising-edge D FF | Samples 0 | 0 | 0 |

```mermaid
flowchart LR
    D["D input"] --> L["Latch: transparent while gate enabled"]
    D --> F["Flip-flop: sample only at specified edge"]
    G["Gate / clock"] -.-> L
    G -.-> F
    L --> QL["Q latch"]
    F --> QF["Q flip-flop"]
```

### 5.3 Characteristic and excitation tables

The characteristic equation gives next state at an effective sampling edge, not instantaneous transparent behavior.

| Type | Next state | Interpretation |
| --- | --- | --- |
| D | Q+=D | Load |
| T | Q+=T XOR Q | Toggle when T=1 |
| JK | Q+=JQ'+K'Q | 00 hold; 01 reset; 10 set; 11 toggle |

| Q | Q+ | D | T | J | K |
| --- | --- | --- | --- | --- | --- |
| 0 | 0 | 0 | 0 | 0 | — |
| 0 | 1 | 1 | 1 | 1 | — |
| 1 | 0 | 0 | 1 | — | 1 |
| 1 | 1 | 1 | 0 | — | 0 |

An excitation table works backward from a desired state transition. A dash is a don't-care under that transition.

### 5.4 Setup, hold, propagation and contamination

| Quantity | Meaning |
| --- | --- |
| Setup | Data must be stable this long before sampling |
| Hold | Data must remain stable this long after sampling |
| Maximum clock-to-Q | Latest stable Q after edge |
| Minimum clock-to-Q | Earliest Q may change after edge |
| Propagation delay | Latest stable output after input change |
| Contamination delay | Earliest output may begin changing |

```mermaid
flowchart LR
    CLK["Clock"] -.-> F1["Launch FF"]
    CLK -.-> F2["Capture FF"]
    F1 --> COMB["Minimum and maximum logic delay"]
    COMB --> F2
```

Simplified single-clock, adjacent-edge constraints ignoring skew and uncertainty:

$$T_{clk}\ge t_{cq,max}+t_{logic,max}+t_{setup}$$
$$t_{cq,min}+t_{logic,min}\ge t_{hold}$$

**L19 — Setup can pass while hold fails.** Max clock-to-Q 0.8 ns, logic max 5.5 ns, setup 0.7 ns. Minimum period 7 ns, ideal frequency upper bound 142.86 MHz. Min clock-to-Q 0.1 ns, logic min 0.1 ns, hold 0.3 ns gives hold slack −0.1 ns. Slowing the clock may improve next-edge setup margin but does not repair this same-edge minimum-delay failure.

**New slack exercise:** period 10 ns, clock-to-Q max 0.6 ns, logic max 7.4 ns, setup 0.5 ns, simplified extra uncertainty 0.3 ns. Required 8.8 ns; modeled setup slack 1.2 ns. Minimum path 0.15+0.12=0.27 ns, hold 0.20 ns, margin 0.07 ns before uncertainty/skew. Actual STA considers clock arrival, uncertainties, constraints, corners and multiple paths. Do not substitute hand estimates for timing reports.

**Worked L19a — Clock skew helps one check and hurts the other.** Even two flip-flops driven by the same clock source can receive an edge at slightly different times. Let launch clock insertion delay be $a$ and capture clock insertion delay be $b$; define signed clock skew $s=b-a$ (positive means capture is later). For one same-frequency, rising-edge, single-cycle path, assume these delays are fixed, the launch and capture edges are consecutive for setup and corresponding same-cycle edges for hold, and uncertainty is zero. Write $d_{max}=t_{cq,max}+t_{logic,max}$ and $d_{min}=t_{cq,min}+t_{logic,min}$.

- Setup: data launched at $a$ must arrive by $T+b-t_{setup}$. Latest arrival is $a+d_{max}$.
- Hold: the next value launched at $a$ must not disturb the previous captured value before $b+t_{hold}$. Earliest new arrival is $a+d_{min}$.

$S_{setup}=T+s-d_{max}-t_{setup}$
$S_{hold}=d_{min}-t_{hold}-s$

Slack is the remaining margin; a negative value is a violation of this model. Let $T=10$ ns, $d_{max}=0.6+8.7=9.3$ ns, $d_{min}=0.15+0.12=0.27$ ns, setup $=0.5$ ns and hold $=0.2$ ns.

| Signed skew (ns) | Setup slack (ns) | Hold slack (ns) | Model verdict |
| ---: | ---: | ---: | --- |
| -0.4 | -0.20 | +0.47 | Setup fails |
| 0 | +0.20 | +0.07 | Both pass |
| +0.4 | +0.60 | -0.33 | Hold fails |

For intuition, with launch edge at 1.0 ns and positive skew 0.4 ns, the capture edges are 1.4 and 11.4 ns. Latest arrival is 10.3 ns, setup requires arrival by 10.9 ns (0.60 ns spare). Earliest new change is 1.27 ns, but the same-edge hold window ends at 1.6 ns (0.33 ns too early). The two checks protect different edges. For the fixed model, simultaneous nonnegative slack requires $d_{max}+t_{setup}-T \le s \le d_{min}-t_{hold}$, or -0.20 to +0.07 ns here. Zero is exactly the modeled limit, not a practical timing guard band.

**Practice:** Increase $T$ to 11 ns with +0.4 ns skew. Setup slack becomes +1.60 ns, but hold remains -0.33 ns. Draw the two edge windows with a different skew and check by absolute arrival times before trusting the equations. In a target design, read both maximum- and minimum-delay timing reports, verify constraints and investigate clock routing and the data path; do not manually add arbitrary logic delays or timing exceptions to silence violations. Real static timing analysis (STA) uses different delay corners, uncertainty, common-path pessimism adjustments and potentially other launch/capture edge relationships. See [AMD UG906 timing path details](https://docs.amd.com/r/2020.2-English/ug906-vivado-design-analysis/Timing-Path-Details) and [UG906 hold/removal relationship (2025.2)](https://docs.amd.com/r/2025.2-English/ug906-vivado-design-analysis/Hold/Removal-Relationship). This is a hand calculation, not a device timing report.

### 5.5 Reset and enable

Synchronous reset is sampled at a valid clock edge. Asynchronous reset assertion need not wait for an edge, but release must respect recovery/removal and be coordinated in the relevant clock domain. Enable controls whether a register loads on an edge, not whether a random logic gate chops the clock. Define control precedence. This workbook's RTL examples give reset priority, unless noted. Simulation initialization is not proof of power-up state.

<a id="ld-6"></a>

## CH6 — Registers, counters and timing generation

### 6.1 Registers and shifts

A register groups storage bits with shared control. Shift registers move values between positions at each effective edge.

| Type | Meaning | Example |
| --- | --- | --- |
| SISO | Serial in, serial out | Shift delay |
| SIPO | Serial in, parallel out | Assemble received bits |
| PISO | Parallel in, serial out | Serialize data |
| PIPO | Parallel in, parallel out | Ordinary register |

**L20 — Four-bit shift trace.** Q_next={Q[2:0], serial_in}, initial 0000, serial inputs 1,0,1,1.

| Edge | Input | Q after edge |
| --- | --- | --- |
| 1 | 1 | 0001 |
| 2 | 0 | 0010 |
| 3 | 1 | 0101 |
| 4 | 1 | 1011 |

Explicit connection is clearer than left/right terminology. SPI also needs edge polarity, phase, framing and selection rules.

### 6.2 Ripple and synchronous counters

A ripple counter uses one output as the clock for another stage; change propagates stage by stage. A synchronous counter clocks all bits together, with toggle conditions derived from old state. Physical clock-to-Q and clock skew still differ, so decoded multi-bit transitions can glitch.

For a four-bit synchronous binary up counter, T0=1,T1=Q0,T2=Q1Q0,T3=Q2Q1Q0. AND each condition with E for count enable. In JK form J=K=T implements the toggle behavior.

### 6.3 Public-textbook example: enabled modulo-four counter

[Robert G. Plantz, Chapter 5, Example 5-a](https://bob.cs.sonoma.edu/IntroCompOrg-x64/bookch5.html) uses an enabled counter cycling 0–3 and holding when disabled. The following is an independently derived D-flip-flop alternative to the original JK approach.

$$D_0=Q_0\oplus E,\qquad D_1=Q_1\oplus(EQ_0)$$

| Q1Q0 | E=0 next | E=1 next |
| --- | --- | --- |
| 00 | 00 | 01 |
| 01 | 01 | 10 |
| 10 | 10 | 11 |
| 11 | 11 | 00 |

At 01,E=1, D0=0 and D1=1. Same state behavior, different flip-flop implementation.

### 6.4 Modulo-N and unused states

To represent N states need at least ceil(log2 N) binary state bits. For N not a power of two unused codes exist; define their behavior. N=1 is a constant state conceptually; an HDL implementation cannot declare a zero-width vector without special handling.

**L21 — Modulo-six count.** Three bits. Synchronous reset to 000, enable=0 holds, enable=1 transitions:

| Q | Next |
| --- | --- |
| 000 | 001 |
| 001 | 010 |
| 010 | 011 |
| 011 | 100 |
| 100 | 101 |
| 101 | 000 |
| 110 (illegal) | 000 |
| 111 (illegal) | 000 |

Possible logic: Q>=5 ? 0 : Q+1. With enable disabled, illegal Q holds until reset or enable becomes active. If recovery must be immediate, change precedence. BCD counter similarly defines illegal 10–15 states.

### 6.5 Dividing time: tick and PWM

**L22 — 50 MHz source, 1 kHz tick.** 50,000 source clock periods per tick. Count 0–49,999; 16 bits. A tick pulse one source cycle long may drive clock enables without creating a new clock domain. If output toggles per tick, a full square wave takes two ticks and its frequency is 500 Hz.

For PWM, compare counter 0..N−1 with K. Output high for counter<K. K needs to represent 0 through N. Duty K/N. N=100,K=30 gives 30% duty; 0 and N yield constant low and high respectively. LED brightness perception may not be linear.

```mermaid
flowchart LR
    CLK["Source clock"] --> CTR["Modulo-N counter"]
    CTR --> CMP["counter < K"]
    K["Duty setpoint K"] --> CMP
    CMP --> PWM["PWM output"]
    CTR --> TICK["Tick on rollover"]
```

**New example:** A 48 MHz clock and 2 kHz PWM period require N=24,000 counts (15 counter bits). For 37.5% duty, K=9,000. If prescaling is used, compute actual counter rate first. Changing duty mid-period may create a shortened/extended pulse; a double-buffered duty register updated at period boundary has explicit behavior.

### 6.6 Ring and Johnson counters

| Type | Legal four-bit sequence | Caveat |
| --- | --- | --- |
| One-hot ring | 0001→0010→0100→1000→0001 | All-zero is stuck without reset/recovery |
| Johnson | 0000→0001→0011→0111→1111→1110→1100→1000→0000 | Connection {Q[2:0], ~Q[3]}; other states may be in different cycles |

These encodings trade register bits for potentially simpler decoding. Compare mapped resource, reset strategy and fault handling, not merely count of possible states.

<a id="ld-7"></a>

## CH7 — Finite-state machines

### 7.1 Define state, transition and outputs

A finite-state machine (FSM) consists of a finite state set, inputs, next-state rule and output rule. A synchronous implementation includes a state register and combinational next-state/output logic.

| Model | Output depends on | Consequence |
| --- | --- | --- |
| Moore | Present state | State decoding may still glitch |
| Mealy | Present state and present input | Can respond combinationally to input change; check timing |

Registered output is separate from the choice of logical state/output model.

### 7.2 L23 — Overlapping 1011 sequence detector

Specification: accept one bit at each rising edge. Indicate every occurrence of the last four bits equal to 1011, with overlap permitted. Stream 1011011 has hits on bits 4 and 7.

State is the longest suffix of already accepted bits that matches a proper prefix of 1011.

| State | Meaning | Binary code |
| --- | --- | --- |
| S0 | No meaningful prefix | 00 |
| S1 | Suffix 1 | 01 |
| S2 | Suffix 10 | 10 |
| S3 | Suffix 101 | 11 |

| State | X=0: next / z | X=1: next / z |
| --- | --- | --- |
| S0 | S0 / 0 | S1 / 0 |
| S1 | S2 / 0 | S1 / 0 |
| S2 | S0 / 0 | S3 / 0 |
| S3 | S2 / 0 | S1 / 1 |

When S3 sees 1, the final 1 might start the next match. When S3 sees 0, suffix 10 remains useful. Resetting on every mismatch would incorrectly miss overlapping sequences.

```mermaid
stateDiagram-v2
    [*] --> S0
    S0 --> S0: 0 / 0
    S0 --> S1: 1 / 0
    S1 --> S2: 0 / 0
    S1 --> S1: 1 / 0
    S2 --> S0: 0 / 0
    S2 --> S3: 1 / 0
    S3 --> S2: 0 / 0
    S3 --> S1: 1 / 1
```

Derive the D inputs and combinational Mealy output:

$$D_0=X,\quad D_1=Q_0X'+Q_1Q_0'X,\quad z=Q_1Q_0X$$

| Position | Input | State before | Next | z |
| --- | --- | --- | --- | --- |
| 1 | 1 | S0 | S1 | 0 |
| 2 | 0 | S1 | S2 | 0 |
| 3 | 1 | S2 | S3 | 0 |
| 4 | 1 | S3 | S1 | 1 |
| 5 | 0 | S1 | S2 | 0 |
| 6 | 1 | S2 | S3 | 0 |
| 7 | 1 | S3 | S1 | 1 |

### 7.3 Encoding and minimization

| Encoding | K states | Trade-off |
| --- | --- | --- |
| Binary | ceil(log2 K) storage bits | Fewer storage bits, potentially complex decode |
| One-hot | K storage bits | More storage bits, potentially simpler transition/decode |

State equivalence requires equal observable output for every possible future input sequence, not just equal current output. For a Moore machine, begin with output-equivalent partitions and refine according to destination groups for each input.

**L24 — Equal current output does not imply equivalent states.** P and Q both output 0. Input 1 takes P→R with output 1, but Q→Q with output 0. One input distinguishes them, so do not merge.

A default branch in HDL describes a response to encodings covered by that branch; synthesis optimizations and physical errors may need different analysis. It is not proof of comprehensive fault recovery.

### 7.4 Apply the method to ordinary embedded workflows

| System | State that matters | Requirement easily omitted |
| --- | --- | --- |
| Vending machine | Credit, dispensing status | Cancel, payment overlap, change, out of stock |
| Washer | Cycle phase | Pause, door state, recovery |
| Packet receiver | Header found, bytes collected | Timeout, bad frame, resynchronization |
| Wearable sensor indication | Settling, valid, stale/error | Loss of samples, reset precedence, recovery |

A wearable may expose status as valid only after three consecutive valid samples, and return to invalid on timeout. Define count reset, timeout boundary, whether the current edge qualifies and how the flag is consumed. This is a bounded state exercise, not a claim that existing firmware already implements it.

<a id="ld-8"></a>

## CH8 — Memory and digital systems

### 8.1 Width, depth and address

A memory with 2^a words of w bits holds 2^a×w data bits. Address selects a word in this model. A CPU byte-address interface can require extra low address bits for selection within a word.

**L25 — Build 4K×16 from 1K×8 chips.** Two chips in parallel widen each bank to 16 bits. Four banks expand depth. Total eight chips, 12-bit word address, 16-bit data. Low ten address bits select within chips; high two select bank through decoder. Capacity=4096×16=65,536 bits=8 KiB. Only appropriate selected bank should drive the read bus; actual implementation might use a MUX rather than physical tristate logic.

```mermaid
flowchart TD
    ADDR["12-bit word address"] --> HI["2 high bits"]
    ADDR --> LO["10 low bits"]
    HI --> DEC["Bank decoder"]
    DEC --> B0["Bank 0: two 1K x 8 chips"]
    DEC --> B1["Bank 1: two 1K x 8 chips"]
    DEC --> B2["Bank 2: two 1K x 8 chips"]
    DEC --> B3["Bank 3: two 1K x 8 chips"]
    LO --> B0
    LO --> B1
    LO --> B2
    LO --> B3
    B0 --> M["Select 16-bit data"]
    B1 --> M
    B2 --> M
    B3 --> M
```

### 8.2 Memory technologies and organization

| Structure | Characteristics | Typical use |
| --- | --- | --- |
| FF register | Flexible state bits | Controllers/pipelines |
| Register file | Several registers and designed read/write ports | CPU operands |
| SRAM | No DRAM-style periodic refresh while powered; volatile | Cache or MCU RAM |
| DRAM | charge storage, refresh needed | Dense main memory |
| ROM/table | Read values addressed by input | Constants, lookup functions |

Static RAM is not nonvolatile. ROM behavior can be implemented by RAM loaded at configuration time. Check technology and target rather than inferring from a name.

### 8.3 ROM and LUT as functions

Treat input combination as an address and output vector as stored word. Three inputs and two outputs require 8×2=16 truth-table bits. An arbitrary six-input one-output function takes 64 truth-table bits before routing/control. An FPGA LUT implements supported functions using configurable storage and selection circuitry. Actual device LUT size and split/RAM modes depend on architecture.

### 8.4 Read latency and collisions

| Contract | Description |
| --- | --- |
| Asynchronous read | Address changes produce data after propagation |
| Synchronous read | Edge accepts request, output at specified later time |
| Same-address simultaneous read/write | Old data, new data, held result, or unspecified depending on defined mode |

HDL indexing a memory does not guarantee a particular block RAM resource or read latency. Follow the vendor's inference templates and inspect synthesis reports. A reference model must match the selected collision semantics.

### 8.5 Control and datapath partition

**L26 — Accumulate four unsigned eight-bit samples.** Max total=4×255=1020, at least ten accumulator bits. Use controller state to determine when to clear, accumulate and report.

| State | Control | Datapath |
| --- | --- | --- |
| IDLE | Wait start | Hold previous result |
| INIT | Clear accumulator and count | acc=0, index=0 |
| ACCUM | Enable on accepted sample | Add and update accepted count |
| DONE | Result available | Retain result until contract allows new start |

```mermaid
flowchart TD
    IN["Sample and valid"] --> DP["Adder and registers"]
    CT["Controller FSM"] -->|Clear and enable| DP
    DP -->|Accepted count and status| CT
    CT --> OUT["Done"]
    DP --> RES["Sum"]
```

If input can stall, count only handshakes or specified valid events, not every clock. A memory data response might lag its request; align accumulation decision and data. Reusing one adder can trade area for cycles. This provides a practical foundation for a later hardware sensor average or checksum.

<a id="ld-9"></a>
<a id="s1"></a>

## CH9 — Hardware description and FPGA design

### 9.1 Hardware is concurrent

An FPGA (field-programmable gate array) contains configurable logic and routing, flip-flops, and device-dependent memory/DSP/clocking resources. HDL describes circuit behavior and structure. RTL describes transfers between registers and combinational logic. Synthesis maps eligible RTL to a netlist, placement and routing allocate physical resources and connections, and a bitstream configures a supported device. A bitstream is not a CPU executable.

| Term or construct | Meaning | Pitfall |
| --- | --- | --- |
| HDL | Verilog, SystemVerilog, VHDL, etc. | Simulation semantics do not make every construct synthesizable |
| assign | Continuous assignment | Multiple drivers |
| always_comb | Combinational procedure, use blocking assignment and assign every path | Accidental latch from incomplete assignment |
| always_ff @(posedge clk) | Edge-triggered registers, commonly nonblocking assignments | Reading old values is intentional |
| Static-bound for loop | Can synthesize repeated logic | A loop does not automatically take multiple cycles |
| #delay | Simulation time control | Not a generic synthesizable delay component |
| LUT / FF / block RAM / DSP | Resources on a target FPGA family | Resource inference and availability are target-specific |
| Testbench | Applies input and checks output | No testbench means no demonstrated coverage |
| STA | Checks constrained paths under timing models | Not a functional simulation |

**F1 — Pipeline old values and nonblocking semantics.** For clocked `a <= in; b <= a;` with a=b=0, inputs 3,5,7 at successive edges produce (3,0),(5,3),(7,5). For `a <= b; b <= a;`, a=1,b=0 becomes a=0,b=1. Both right-hand sides evaluate before scheduled nonblocking updates take effect.

The [ECEN 5863 historical public course page](https://sites.google.com/colorado.edu/ecen5863) provides subject context; confirm actual course tools and syllabus with the current offering. The examples here use SystemVerilog and are not a promise that a given semester uses that HDL.

### 9.2 L27 — Registered sequence detector RTL

We implement L23 and put its detection result in hit. Reset is active-high and synchronous. Inputs must meet timing and are one bit per effective cycle. The hit signal is high **after** the edge accepting the last bit of a match, until another edge updates it. It is not the unregistered Mealy signal.

```systemverilog
`timescale 1ns/1ps
module seq1011 (
    input  logic clk,
    input  logic rst,
    input  logic bit_in,
    output logic hit
);
    typedef enum logic [1:0] {
        S0 = 2'b00, S1 = 2'b01,
        S2 = 2'b10, S3 = 2'b11
    } state_t;
    state_t state, next_state;

    always_comb begin
        next_state = S0;
        case (state)
            S0: if (bit_in) next_state = S1;
                else        next_state = S0;
            S1: if (bit_in) next_state = S1;
                else        next_state = S2;
            S2: if (bit_in) next_state = S3;
                else        next_state = S0;
            S3: if (bit_in) next_state = S1;
                else        next_state = S2;
            default: next_state = S0;
        endcase
    end

    always_ff @(posedge clk) begin
        if (rst) begin
            state <= S0;
            hit   <= 1'b0;
        end else begin
            state <= next_state;
            hit   <= (state == S3) && bit_in;
        end
    end
endmodule
```

Tests must include reset, all-zero, all-one, pattern 1011, overlap 1011011, reset mid-prefix and longer streams. A handshake or sample enable would need a separately defined contract. External asynchronous signals cannot be assumed synchronous.

### 9.3 L10/L11/L23 reference model

Save as logic_checks.py and run python3 logic_checks.py. The program checks the K-map expression over all sixteen rows, valid BCD digits, transition equations and matching independently against direct substring comparisons.

```python
from itertools import product


def detector_step(state, x):
    # Columns: input 0, input 1. State codes match L23.
    transitions = ((0, 1), (2, 1), (0, 3), (2, 1))
    return transitions[state][x], int(state == 3 and x == 1)


def equation_step(state, x):
    q1, q0 = state >> 1, state & 1
    d0 = x
    d1 = (q0 & (1 - x)) | (q1 & (1 - q0) & x)
    z = q1 & q0 & x
    return (d1 << 1) | d0, z


def detect(bits):
    state = 0
    result = []
    for x in bits:
        state, hit = detector_step(state, x)
        result.append(hit)
    return result


def check_logic():
    for a, b, c, d in product((0, 1), repeat=4):
        index = (a << 3) | (b << 2) | (c << 1) | d
        original = int(index in (0, 2, 5, 7, 8, 10, 13, 15))
        simplified = int(b == d)
        assert original == simplified

    for value in range(10):  # L11 only specifies valid BCD digits.
        a, b, c, d = ((value >> k) & 1 for k in (3, 2, 1, 0))
        assert (a | (b & (c | d))) == int(value >= 5)

    for state, x in product(range(4), range(2)):
        assert detector_step(state, x) == equation_step(state, x)

    tested = 0
    for length in range(13):
        for bits in product((0, 1), repeat=length):
            expected = [int(i >= 3 and bits[i-3:i+1] == (1, 0, 1, 1))
                        for i in range(length)]
            assert detect(bits) == expected
            tested += 1
    assert detect((1, 0, 1, 1, 0, 1, 1)) == [0, 0, 0, 1, 0, 0, 1]
    print(f"PASS: K-map, BCD, FSM equations, {tested} input sequences")


if __name__ == "__main__":
    check_logic()
```

Expected: PASS: K-map, BCD, FSM equations, 8191 input sequences. This is every bit stream of length zero through twelve, not proof for infinitely long streams, and not execution of the SystemVerilog module by itself.

<a id="s2"></a>

### 9.4 Width, signedness, fixed point and pipelining

**F2 — Eight unsigned 12-bit values.** Maximum 8×4095=32760, fits 15 bits. Widen operands before addition; in HDL, context and expression width rules can truncate intermediate results. For a balanced tree, two 12-bit inputs need 13 bits, four need 14, eight need 15.

**F3 — Signed fixed-point multiplication.** Signed 16-bit stored integer divided by 256 (eight fractional bits). 1.5→384, −0.25→−64. Product integer −24576 with sixteen fractional bits represents −0.375. To restore eight fractional bits, scale by 256 with an explicit rounding and saturation policy, here exactly −96. Right shift of a negative signed quantity can implement a different rounding rule from truncation toward zero. Test near zero and saturation limits.

#### F3a — Match signed fixed-point rounding and saturation in software and RTL

A fixed-point value is a stored integer with an agreed scale; the hardware does not infer the intended physical unit. In this example, signed eight-bit two's-complement storage with four fractional bits means that an integer A denotes A/16, covering −8 through 7.9375. Imagine multiplying a synthetic accelerometer value by a signed calibration coefficient. Both inputs use this same format, and the output must return to it. The exact product is P/256 where P=A×B. The desired output integer before rounding is therefore P/16, not P. Keep the complete signed product: the largest positive product 16384 (−128×−128) already needs a signed 16-bit representation.

Define **round to nearest, ties to even**: choose the nearest integer, selecting the even integer when the exact result is halfway between two integers. Then **saturate**, meaning clamp the rounded integer to [−128,127] before narrowing it to eight bits. Define the optional saturation flag as true if this clamp actually changed the rounded integer. This is a specific teaching contract; truncation toward zero, floor, rounding ties away from zero, wrapping, and symmetric saturation are different choices.

An integer-only way to compute the rounding for this bounded product is to let M=|P|, D=16, q=floor(M/D), and r=M−qD. Increase q by one when 2r>D, or when 2r=D and q is odd. Restore the original sign, then clamp. Choose sufficiently wide types for the magnitude, the rounding increment, and the comparison; taking an absolute value of the minimum value of a signed type in that same type is not generally safe. Here the product bound is known and a wider intermediate is easy to use. In C17 integer division discards the fractional part toward zero, whereas a right shift of a negative signed operand is implementation-defined; neither is automatically this rounding rule. In RTL explicitly specify signed operands, product width and sign extension.

| Input integers A, B | P | P/16 (exact output integer before rounding) | Rounded | Stored output | Saturated? |
| --- | ---: | ---: | ---: | ---: | --- |
| 3, 8 | 24 | 1.5 | 2 | 2 | no |
| 5, 8 | 40 | 2.5 | 2 | 2 | no |
| −3, 8 | −24 | −1.5 | −2 | −2 | no |
| −5, 8 | −40 | −2.5 | −2 | −2 | no |
| −1, 8 | −8 | −0.5 | 0 | 0 | no |
| 127, 17 | 2159 | 134.9375 | 135 | 127 | yes |
| −128, 17 | −2176 | −136 | −136 | −128 | yes |
| 127, 16 | 2032 | 127 | 127 | 127 | no |
| −128, −128 | 16384 | 1024 | 1024 | 127 | yes |

In the first row, the real values are 0.1875 and 0.5; their exact product is 0.09375, and stored 2 represents 0.125. The quantization error is +0.03125 in real-value units. Without clipping, nearest rounding bounds the absolute quantization error to half an output step, here 1/32. Clipping can produce much larger errors; count saturation events separately instead of describing all errors as rounding noise. Ties-to-even avoids always pushing exact midpoints in one direction, but it does not guarantee zero average error for every input distribution.

**Independent lab:** make a slow reference that searches the representable output integers by distance from P/16, using even parity on ties. Separately implement the signed magnitude and remainder rule above, and compare all 65,536 ordered input pairs at F=4, including the negative minimum, both saturation directions, signs near zero and half-step ties. Check the saturation flag against a separate wide rounding calculation. Deliberately remove the tie-parity check or narrow before clamping: your tests should detect both. When you later implement RTL, use the same vectors in a self-checking simulation and align expected data/flags with the accepted transaction's output cycle, including stalls if supported. Software agreement is not evidence of synthesized timing, resource usage or actual sensor calibration.

Vendor example: [AMD Vitis HLS UG1399 (2024.2), quantization modes](https://docs.amd.com/r/2024.2-English/ug1399-vitis-hls/Quantization-Modes) names convergent rounding AP_RND_CONV; [overflow modes](https://docs.amd.com/r/2024.2-English/ug1399-vitis-hls/Overflow-Modes) distinguish saturation from wrapping. Check the exact tool version, assignment boundaries, widths and modes if using vendor fixed-point types. For C rules see [WG14 N1570 §§6.5.5 and 6.5.7](https://www.open-std.org/jtc1/sc22/wg14/www/docs/n1570.pdf) (C11 draft, these arithmetic rules also apply in C17). The arithmetic above is independent of a vendor type or library.

**F4 — Pipeline tradeoff.** One nine-ns combinational path, clock-to-Q 0.4 ns, setup 0.6 ns: T≥10 ns, ideal 100 MHz. Split into three equal three-ns combinational paths with registers: T≥4 ns, ideal 250 MHz. In this simplified model three cycles from input capture to output capture take 12 ns. Throughput may improve while single-record latency increases. Preserve valid, metadata and frame boundaries alongside data.

```mermaid
flowchart LR
    X["Input data and valid"] --> A["Stage 1 logic"]
    A --> RA["Data and valid registers"]
    RA --> B["Stage 2 logic"]
    B --> RB["Data and valid registers"]
    RB --> C["Stage 3 logic"]
    C --> RC["Output registers"]
```

**F9 — Distinguish latency and initiation interval.** 50 MHz, eight-cycle pipeline latency, initiation interval one; period=20 ns. First result 160 ns after first accepted input. One hundred accepted inputs at consecutive cycles produce last result after 8+99=107 cycles, 2.14 µs from first input. This assumes no stalls. Backpressure must be counted explicitly.

<a id="s3"></a>

## CH10 — Streams, FIFOs and FPGA/software integration

### 10.1 Ready/valid handshake

An agreed synchronous interface transfers exactly one record on an edge where both valid and ready are high. The producer offers a record and must hold its valid and payload until accepted. The receiver can apply backpressure by deasserting ready. This local interface contract is inspired by widely used ready/valid protocols; full AXI also imposes additional requirements, so this simple protocol is not a full AXI implementation.

| Valid | Ready | Transfer on edge? |
| --- | --- | --- |
| 0 | 0 or 1 | No |
| 1 | 0 | No, preserve pending data |
| 1 | 1 | Yes |

**F5 — Trace.** valid=[1,1,1,0], ready=[0,0,1,1]. Only edge 3 accepts a record. First three offered payloads must match. Counting valid alone would count three despite just one transfer.

**L30 — Count accepted sensor records.**

| Edge | Valid | Ready | Data | Transfer | Total |
| --- | --- | --- | --- | --- | --- |
| 0 | 1 | 0 | A | 0 | 0 |
| 1 | 1 | 1 | A | 1 | 1 |
| 2 | 1 | 1 | B | 1 | 2 |
| 3 | 0 | 1 | Ignored | 0 | 2 |

```mermaid
sequenceDiagram
    participant P as Producer
    participant R as Receiver
    P->>R: Edge 0: valid A
    R-->>P: ready 0 (hold A)
    P->>R: Edge 1: valid A
    R-->>P: ready 1 (accept A)
    P->>R: Edge 2: valid B
    R-->>P: ready 1 (accept B)
```

A handshake is counted at the edge, not by momentarily seeing both values during a cycle. Define reset termination/cancellation, timing and data stability. Avoid accidental combinational cycles when connecting interfaces.

### 10.2 FIFO capacity and explicit behavior

A synchronous FIFO uses one clock for push and pop. Define depth, full/empty behavior, reset, overflow policy, simultaneous accepted push/pop, data availability and ordering. A ring using one unused slot has usable capacity depth−1; a count-based implementation can use all entries if designed correctly.

**F6 — Capacity.** At most one new record/cycle; consumer stalls 12 cycles; initial occupancy three. Peak occupancy 15 if producer continues and no pop. Depth 16 has one entry remaining when all 16 usable. With a one-slot-empty convention, capacity 15 and now exactly full. A larger finite queue only absorbs bursts; if long-term producer rate exceeds consumer rate, overload is inevitable.

```mermaid
flowchart LR
    P["Source"] -->|Valid and accepted push| Q["FIFO storage and pointers"]
    Q -->|Output valid and accepted pop| C["Sink"]
    Q -.->|Ready based on free capacity| P
    C -.->|Ready| Q
    Q --> S["Occupancy, full and empty"]
```

**Worked timing contract for a depth-four FIFO:** choose a simple registered-storage, non-fall-through FIFO. Pre-edge full rejects a push, even if pop also occurs; this deliberately sacrifices full-boundary throughput for clarity. Pre-edge empty does not offer output even when a push occurs. If not full and not empty, simultaneous accepted push/pop keeps occupancy unchanged. On reset clear pointers and count; stored bits are logically invalid until rewritten. Reading uninitialized storage is not an error if its output valid is false and it is never consumed.

| Pre-edge occupancy | Input valid | Output ready | Events | Next occupancy |
| --- | --- | --- | --- | --- |
| 0 | 1 | 1 | Push only | 1 |
| 1 | 1 | 1 | Push + pop | 1 |
| 3 | 1 | 0 | Push only | 4 |
| 4 | 1 | 1 | Pop only | 3 |
| 4 | 1 | 0 | Neither | 4 |

### 10.3 F8 — Saturating arithmetic

Unsigned eight-bit saturating add should produce min(a+b,255). There are 65,536 ordered input pairs. Widen operands to nine bits, then choose 255 when carry out is set. Wrapping arithmetic instead returns low eight bits; for 255+1, saturating=255 and wrapping=0. Define signed and unsigned saturation separately.

```systemverilog
`timescale 1ns/1ps
module sat_add8 (
    input  logic [7:0] a, b,
    output logic [7:0] y
);
    logic [8:0] full_sum;
    assign full_sum = {1'b0, a} + {1'b0, b};
    assign y = full_sum[8] ? 8'hff : full_sum[7:0];
endmodule
```

### 10.4 One-entry elastic stage

This example is intentionally a simple local ready/valid interface with a combinational ready path; it is not an AXI-compliant stand-alone endpoint. State full indicates one pending record. If empty, accept one. If full and consumer ready, permit replacement at the same edge. A stalled output is retained.

```systemverilog
`timescale 1ns/1ps
module elastic8 (
    input  logic clk, rst,
    input  logic in_valid,
    output logic in_ready,
    input  logic [7:0] in_data,
    output logic out_valid,
    input  logic out_ready,
    output logic [7:0] out_data
);
    logic full;
    assign out_valid = full;
    assign in_ready = !full || out_ready;
    always_ff @(posedge clk) begin
        if (rst) begin
            full <= 1'b0;
            out_data <= 8'b0;
        end else if (in_ready) begin
            full <= in_valid;
            if (in_valid) out_data <= in_data;
        end
    end
endmodule
```

Reset cancels pending data in this teaching interface. The testbench should not count handshakes during reset. A long chain of such stages may form a slow combinational ready path; pipeline control or use an appropriate skid buffer when needed. Do not infer valid data when out_valid=0.

### 10.5 A synchronous FIFO reference RTL

This fixed depth-four, eight-bit example implements the conservative contract from 10.2. The asynchronous read is deliberate; infer actual block-memory style only from platform-specific coding rules. Uninitialized RAM contents are irrelevant until out_valid. This example requires no asynchronous clock or CDC.

```systemverilog
`timescale 1ns/1ps
module fifo4x8 (
    input  logic clk, rst,
    input  logic in_valid,
    output logic in_ready,
    input  logic [7:0] in_data,
    output logic out_valid,
    input  logic out_ready,
    output logic [7:0] out_data
);
    logic [7:0] mem [0:3];
    logic [1:0] wr_ptr, rd_ptr;
    logic [2:0] count;
    logic push, pop;
    assign in_ready = (count < 3'd4);
    assign out_valid = (count != 3'd0);
    assign push = in_valid && in_ready;
    assign pop = out_valid && out_ready;
    assign out_data = mem[rd_ptr];
    always_ff @(posedge clk) begin
        if (rst) begin
            wr_ptr <= 2'd0;
            rd_ptr <= 2'd0;
            count <= 3'd0;
        end else begin
            if (push) begin
                mem[wr_ptr] <= in_data;
                wr_ptr <= wr_ptr + 2'd1;
            end
            if (pop) rd_ptr <= rd_ptr + 2'd1;
            case ({push, pop})
                2'b10: count <= count + 3'd1;
                2'b01: count <= count - 3'd1;
                default: count <= count;
            endcase
        end
    end
endmodule
```

Pointers use two-bit wrap; count uses three bits to represent zero through four. Under this contract, simultaneous push/pop when occupancy is 1–3 writes a different slot from the head read. At full, there is no push, so collision semantics are not needed. Finer optimizations may require explicit same-address read/write behavior.

### 10.5a Full-boundary replacement and the memory collision contract

The preceding RTL is an intentionally conservative FIFO. A related but different design can allow a full FIFO to accept an input **if it is also removing its oldest element on the same edge**. This is called full-boundary replacement here. It can improve throughput immediately after a full-state stall, but it changes the interface and creates a memory access corner case. It does not require that empty-state input be passed straight to the output.

Let D be the usable depth and count the pre-edge occupancy. Outside reset, define output valid as count>0; an accepted pop is output valid AND output ready. In the conservative design, input ready is count<D. In the alternative, input ready is (count<D) OR accepted pop. An accepted push is input valid AND input ready in both cases. The arithmetic contract is next_count = count + push − pop, with 0<=next_count<=D. This is a description of booleans and mathematical integers; the RTL count update must use representable intermediate values or a case on push/pop as above.

| Pre-edge state (D=4) | Offers (input valid, output ready) | Conservative (push,pop,next count) | Full-boundary replacement |
| --- | --- | --- | --- |
| Empty (0) | 1,1 | 1,0,1 | 1,0,1 |
| Interior (2) | 1,1 | 1,1,2 | 1,1,2 |
| Full (4) | 1,0 | 0,0,4 | 0,0,4 |
| Full (4) | 1,1 | 0,1,3 | 1,1,4 |

Notice that both designs have no empty-to-output bypass. Output valid is low before an edge in the empty state, regardless of input valid. Supporting fall-through at empty is another contract, including a data path from input to output and new backpressure interactions.

**Concrete full-state trace.** At depth four, let rd_ptr=wr_ptr=1 and count=4. Physical storage by index [0,1,2,3] is [D,A,B,C], so the logical FIFO order is A,B,C,D. The producer presents E and the consumer is ready.

| Design / edge | Accepted output | Accepted input | New rd, wr, count | New logical order |
| --- | --- | --- | --- | --- |
| Conservative, first edge | A | None (hold E) | 2,1,3 | B,C,D |
| Conservative, next edge, both still offering | B | E | 3,2,3 | C,D,E |
| Replacement, first edge | A | E | 2,2,4 | B,C,D,E |

In the replacement case the pop reads **old A** while the push stores E into the same physical slot 1. With ordinary registers and the stated pre-edge sampling model, this is a straightforward old-head transfer; however, a synchronous RAM with registered read latency or a same-address read/write collision requires an explicit implementation contract to obtain that behavior. Do not assume an asynchronous array read maps to block RAM or that a RAM mode automatically exposes the correct old head at the consumer's accepting edge. A write-first/new-data collision could expose E instead of A in an unsuitable implementation, losing or reordering data. The [AMD UG901 RAM modes](https://docs.amd.com/r/en-US/ug901-vivado-synthesis/Block-RAM-Read/Write-Synchronization-Modes) and [collision guidance](https://docs.amd.com/r/en-US/ug901-vivado-synthesis/RW_ADDR_COLLISION) illustrate why device, port arrangement, read latency and collision semantics must be checked together; a registered head/prefetch stage is one possible architecture, with its own valid and occupancy bookkeeping.

The alternative also introduces a combinational dependence of input ready on output ready when full. It may be suitable for a local synchronous interface, but may lengthen a critical path or create a combinational loop when connected to other components. Full AXI interfaces have additional rules; this change alone is not an AXI implementation (see [Arm's AXI4 introduction](https://developer.arm.com/-/media/Arm%20Developer%20Community/PDF/Learn%20the%20Architecture/102202_0100_01_Introduction_to_AMBA_AXI.pdf)). Compare the simpler existing design with an explicitly specified replacement or buffered architecture; neither is automatically preferable. With an always-ready consumer and continuously valid producer, both can sustain one transfer/edge once they have an interior steady state; replacement avoids the extra input stall when already full.

**Independent practice:** A depth-three FIFO is full. Its rd and wr pointers both equal 2, and physical slots [0,1,2] hold [Q,R,P]. With replacement enabled, a ready consumer and an offered S, trace the output, physical storage, new pointers and logical order. Explain why a naturally wrapping two-bit pointer would be wrong for depth three.

<details><summary>Answer and verification checklist</summary>

Deliver P and accept S in the same edge; physical slots become [Q,R,S], both pointers explicitly wrap from 2 to 0, count remains 3 and logical order is Q,R,S. A two-bit counter naturally wraps from 3 to 0, and index 3 is not a valid slot. Use explicit modulo-D wrapping for a non-power-of-two depth; represent count through D inclusive. Test empty/full, simultaneous transfers, repeated wrap, capacity one, non-power-of-two, stalls with stable pending output, and reset as cancellation. Use a reference software queue updated on the accepted pre-edge events: compare each emitted payload, not just count, and assert count and logical content after every edge. Keep a producer's unaccepted valid/payload stable. Inject a new-data-at-full collision bug and a test where count changes during simultaneous push/pop; a good checker catches both. If implementing this optional contract, verify its actual RTL, memory mapping, reset behavior and timing on the selected FPGA; the abstract trace does not establish synthesis, STA or physical operation.

</details>

### 10.6 CPU and FPGA cooperation

A processor may configure a hardware peripheral via memory-mapped control/status registers and send streams through DMA. Define register access sizes, reset defaults, read side effects, write-one-to-clear semantics, busy/start/done behavior, error reporting and version compatibility. A driver writing start twice must have specified behavior: ignored, error, or queued. Test the software-like transaction sequence in simulation before connecting to a physical bus.

```mermaid
flowchart LR
    CPU["Firmware / driver"] --> REG["Control and status register interface"]
    REG --> CT["Hardware controller"]
    DMA["DMA / stream input"] --> BUF["FIFO"]
    BUF --> DP["Datapath"]
    CT -.-> DP
    DP --> OUT["FIFO / stream output"]
    CT --> IRQ["Completion or error"]
    IRQ --> CPU
```

An actual bus interface has timing and ordering rules beyond abstract register access. For a first project, avoid building a complete custom CPU, AXI subsystem and asynchronous FIFO simultaneously. Start with a small checked block, then integrate.

<a id="s4"></a>

## CH11 — CDC, reset, debounce and verification

### 11.1 Metastability and crossing clock domains

When a changing signal violates a flip-flop's sampling aperture, the resulting analog state may take extra time to settle. Adding appropriately implemented synchronizer stages allows more resolution time and reduces the probability of a failure reaching downstream logic; it cannot eliminate risk or guarantee exactly a two-cycle response. Synchronizer depth and MTBF depend on destination rate, event rates, device technology and constraints.

| Crossing | Candidate mechanism | Critical assumption |
| --- | --- | --- |
| Single slow-changing level | Destination multi-stage synchronizer | Input remains stable long enough; appropriate constraints |
| Short pulse | Stretch, toggle protocol or acknowledged handshake | Event spacing and reset semantics |
| Multiple independent flags | Separate synchronizers | They really are independent |
| Coherent multi-bit word | Handshake with stable data or asynchronous FIFO | Coherent snapshot/ownership and timing |
| Gray-coded FIFO pointer | Correct async FIFO structure and synchronization | Single-change sequence and physical skew constraints |

**F7 — Missed pulse.** Destination edges 20 ns apart, source pulse only 5 ns. If pulse occurs wholly between edges, a two-stage destination synchronizer may never see it. More stages do not stretch the pulse.

Binary count 0111→1000 changes four bits. Independently synchronizing each can deliver a value that never existed in source state. Gray code can reduce simultaneous bit transitions for sequential pointers, but doesn't guarantee safe transfer of arbitrary words. Use validated vendor CDC primitives or carefully reviewed protocol and constraints. Timing exceptions do not implement synchronization.

```mermaid
flowchart LR
    SRC["Asynchronous source level"] --> FF1["Destination FF 1"]
    FF1 --> FF2["Destination FF 2"]
    FF2 --> USE["Destination logic"]
    DCLK["Destination clock"] -.-> FF1
    DCLK -.-> FF2
```

Do not tap the first FF output for ordinary destination logic; the second (or later) stage is the synchronized interface. A two-flop diagram is illustrative only; use target-specific attributes, placement, constraints and rates when implementing. For unrelated clocks, coordinated startup and reset handling also matter.

### 11.1a — Transfer one coherent sensor word using an acknowledged handshake

A single-bit synchronizer helps a receiving clock domain observe a persistent level. For a multi-bit value, the problem is different: all bits must describe the **same sample**. For instance, a source changes a four-bit counter from 0111 to 1000. A receiver that observes each bit independently might see 0000 or 1111, neither the old nor the new value. A *bundled-data* handshake transfers a stable word with synchronized control signals, rather than treating each bit as an independent event.

Think of a mailbox for one outstanding record. The producer writes the payload, raises a request (REQ), and waits. The receiver consumes the payload exactly once and raises an acknowledgement (ACK). The producer lowers REQ, then the receiver lowers ACK. The complete return-to-zero cycle makes the mailbox available again. If a new sample arrives while busy, the source must queue it elsewhere, apply backpressure or account for a deliberate drop; overwriting the pending word is not permitted.

| Source state | Source action |
| --- | --- |
| Idle | Accept one new payload and store it |
| Prepare | Hold payload stable; assert REQ on a later source edge |
| Wait for synchronized ACK=1 | Keep payload and REQ stable |
| Wait for synchronized ACK=0 | Lower REQ; retain payload until the handshake completes |

On the destination side, only the last request synchronizer stage is inspected by a state machine. When synchronized REQ is high and ACK is still low, accept the word on one destination edge **only if the local consumer is ready**, then raise ACK. While ACK is high, do not consume the same request again. Once synchronized REQ is low, lower ACK. Synchronize ACK back to the source; the source never reads the unsynchronized acknowledgement directly.

**Worked trace (ideal digital teaching model):** source edges are 0, 10, 20, ... ns; destination edges are 5, 25, 45, ... ns. Both control directions have two registers. State machines read their second stage's *pre-edge* value, and registers update after the edge. Start from coordinated idle with all four synchronizer registers and REQ/ACK zero. The source prepares 0x72 at 0 ns; assume data reaches the receiver and meets setup/hold before capture. The consumer is stalled at 65 ns and ready at 85 ns.

| Time (ns) | Domain | Event or post-edge state | Accepted records |
| --- | --- | --- | --- |
| 0 | Source | Store 0x72; REQ=0 | 0 |
| 10 | Source | REQ becomes 1; source busy | 0 |
| 25 | Destination | Request stage 1 becomes 1 | 0 |
| 45 | Destination | Request stage 2 becomes 1 | 0 |
| 65 | Destination | Controller sees request; consumer not ready; ACK=0 | 0 |
| 85 | Destination | Consume 0x72 once; ACK becomes 1 | 1 |
| 90, 100 | Source | ACK moves through stages 1 then 2 | 1 |
| 110 | Source | Controller sees ACK high; REQ becomes 0 | 1 |
| 125, 145 | Destination | Request stages 1 then 2 become 0 | 1 |
| 165 | Destination | Controller sees REQ low; ACK becomes 0 | 1 |
| 170, 180 | Source | ACK stages 1 then 2 become 0 | 1 |
| 190 | Source | Controller sees ACK low; returns to idle | 1 |

Why not accept on 45 ns? The controller sees the old second-stage value at that edge. Why not count again at 105 ns while REQ is still observed high? ACK is already high, so the request has been consumed. In this idealized example, capture latency from storage is 85 ns and completion takes 190 ns; neither is a guaranteed real synchronization delay. With the stated state machine the next source acceptance can occur on the 200 ns edge. A stalled destination or stopped clock prolongs the transaction.

This is a **protocol model**, not a complete physical CDC implementation. The data path needs a demonstrated settling margin before capture and hold margin afterward, including routed bus delays/skew; merely delaying REQ in RTL is not proof. The two-stage controls need appropriate synchronizer attributes and implementation constraints. Use the matching vendor primitive and its timing/usage requirements; see [AMD XPM_CDC_HANDSHAKE, Vivado 7 Series UG953 (2022.2)](https://docs.amd.com/r/2022.2-English/ug953-vivado-7series-libraries/XPM_CDC_HANDSHAKE) and [Altera Platform Designer clock-domain adapters (Quartus Prime Pro 26.1)](https://docs.altera.com/r/docs/683609/26.1/quartus-prime-pro-edition-user-guide-platform-designer/reducing-logic-utilization-with-multiple-clock-domains). The table models a separate teaching protocol, not either vendor macro's cycle-accurate behavior. An asynchronous FIFO is usually a better starting point for sustained or bursty streams. Resetting just one endpoint mid-transfer can lose or repeat a record; specify coordinated reset, discard/restart and transaction epoch rules before handling that case.

**Try independently:** implement two state machines in a host event-driven model. Use old register values when both clock edges occur at the same simulation timestamp; do not let whichever function runs first see the other's new state. Drive source payloads from an independent reference list, delay destination readiness for several edges, and record only actual receiver acceptances. Compare the entire ordered output with the input, including repeated equal payloads (equal values can be distinct samples). Check source stability while busy, accepted minus consumed in 0..1, and bounded completion when both clocks keep running and readiness eventually returns. Vary clock periods and phase, then deliberately remove the ACK guard or allow the source to overwrite data while busy; find a trace that violates the specification. If you cannot explain a mismatch, first return to the pre-edge/post-edge convention in CH5. For a real FPGA, collect RTL simulation, CDC reports, constrained timing and board measurements separately.

### 11.2 Debounce versus synchronization

Mechanical switching may create several valid digital transitions around one physical press. Synchronization mitigates metastability propagation; debounce defines when the observed logical level is stable enough. Neither solves the other.

**L28 — Consecutive stable samples.** Assume button has already been synchronized, sample every 1 ms, accept new level after 20 consecutive equal samples. Count 0..20 requires five bits. First through twentieth sample cover 19 sample intervals. Ignoring synchronizer delay, an ideal persistent transition is accepted after about 19–20 ms depending on phase. This is not a guarantee of a full 20 ms after the first observed sample. To require a full duration, count elapsed intervals explicitly. Choose threshold from actual switches and desired behavior, not an arbitrary value.

```mermaid
flowchart LR
    SW["Mechanical switch"] --> SY["Synchronize"]
    SY --> DB["Consecutive-sample debounce"]
    DB --> EDGE["Optional edge detection"]
    EDGE --> CTR["Counter or FSM enable"]
```

### 11.3 Reset and clock enable

Define reset polarity, assertion/deassertion conditions and startup sequencing for every domain. Asynchronous assertion is not tied to a clock edge, but deassertion usually needs synchronization in that domain to satisfy recovery/removal. Synchronous reset must be present at a sampling edge. If FIFO ends reset at different times, decide whether prior data is discarded and how endpoints agree when communication may resume.

For an introductory FPGA design keep one clock and use enables/ticks. If gating really is needed, use platform-supported dedicated resources and constraints. Do not use a normal LUT AND output as a general clock. RTL digital simulation does not model analog metastability in full.

<a id="s5"></a>

### 11.4 Specification to testbench, synthesis and timing closure

| Stage | Evidence | Does not replace |
| --- | --- | --- |
| Specification / reference model | Defined bit-precise behavior and assumptions | RTL correctness |
| Code review | Width, reset, paths and state transition review | Exhaustive or systematic behavioral testing |
| RTL simulation | Stimulus, expected/actual results and protocol timing under modeled conditions | Physical timing, untested input behavior |
| Synthesis | Mapped logic, inferred resources and warnings | Post-route timing |
| Place-and-route / STA | Timing report for clocks, I/O and path constraints under selected models | CDC protocol and application correctness |
| CDC analysis | Structural crossing checks and assumptions | Every unmodeled protocol failure |
| Hardware validation | Observed board conditions/signals | All corners and untested workloads |

A basic testbench drives inputs before sampling edge, captures outputs with correct scheduling, maintains a reference model, and fails loudly on discrepancies. Use directed tests near full/empty/reset, then randomized transactions. Assertions can check invariants (count range, output stability on stall, conservation and ordering). Coverage describes what was explored; even 100% of chosen coverage metric may miss a specification error.

Mac users can run RTL simulation/lint first via supported Verilator installations; Icarus Verilog is another possible open-source simulator. FPGA bitstream toolchains and board-specific programming may need campus facilities or a supported remote Linux/Windows environment. Verify the selected FPGA, license and OS support before assuming M2 compatibility.

### 11.5 Self-checking RTL simulation

All five source files and a runner are available in [the RTL lab folder](ESE_Core/examples/rtl). With Icarus Verilog installed, run `sh ESE_Core/examples/rtl/run_sim.sh` from the repository root. To study or reproduce the lab manually, extract seq1011.sv, sat_add8.sv, elastic8.sv and fifo4x8.sv (one module per file), and save the following testbench as tb_logic.sv. It checks output only when valid, and reference state uses accepted transfers rather than blindly copying RTL internals. It also models the FIFO's specified conservative full behavior. The deterministic pseudo-random stream is a repeatable stimulus, not random physical behavior.

```systemverilog
`timescale 1ns/1ps
module tb_logic;
    logic clk=0;
    always #5 clk=~clk;

    logic rst_d=1, bit_in=0, hit;
    seq1011 detector(clk,rst_d,bit_in,hit);

    logic [7:0] a=0, b=0, y;
    sat_add8 saturate(a,b,y);

    logic rst_f=1, fv=0, fr, ovf, orf=0;
    logic [7:0] fd=0, ofd;
    fifo4x8 fifo(clk,rst_f,fv,fr,fd,ovf,orf,ofd);

    logic rst_e=1, ev=0, er, ove, ore=0;
    logic [7:0] ed=0, oed;
    elastic8 elastic(clk,rst_e,ev,er,ed,ove,ore,oed);

    integer seq_cases=0, sat_cases=0, fifo_cycles=0, elastic_cycles=0;
    integer f_count=0, e_count=0;
    logic [7:0] expected_q [0:3];
    logic [7:0] expected_e;
    logic [31:0] rng=32'h12345678;
    function automatic logic [31:0] next_rng(input logic [31:0] x);
        logic [31:0] t;
        begin
            t=x^(x<<13); t=t^(t>>17); next_rng=t^(t<<5);
        end
    endfunction

    // Drive on falling edge; sample before and after next rising edge.
    task automatic f_step(
        input logic reset_now, offer, take,
        input logic [7:0] data
    );
        logic push_expected, pop_expected;
        begin
            @(negedge clk);
            rst_f=reset_now; fv=offer; orf=take; fd=data;
            #1;
            push_expected=offer && (f_count<4);
            pop_expected=take && (f_count>0);
            if (!reset_now) begin
                if (fr !== (f_count<4) || ovf !== (f_count>0))
                    $fatal(1,"FIFO flag mismatch");
                if (f_count>0 && ofd !== expected_q[0])
                    $fatal(1,"FIFO data mismatch");
            end
            @(posedge clk);
            if (reset_now) f_count=0;
            else begin
                if (pop_expected) begin
                    for (integer k=0;k<3;k=k+1)
                        expected_q[k]=expected_q[k+1];
                    f_count=f_count-1;
                end
                if (push_expected) begin
                    expected_q[f_count]=data;
                    f_count=f_count+1;
                end
            end
            #1;
            if (fr !== (f_count<4) || ovf !== (f_count>0))
                $fatal(1,"FIFO next flags");
            if (f_count>0 && ofd !== expected_q[0])
                $fatal(1,"FIFO next data");
            fifo_cycles=fifo_cycles+1;
        end
    endtask

    task automatic e_step(
        input logic reset_now, offer, take,
        input logic [7:0] data
    );
        logic push_expected, pop_expected;
        begin
            @(negedge clk);
            rst_e=reset_now; ev=offer; ore=take; ed=data;
            #1;
            push_expected=offer && ((e_count==0) || take);
            pop_expected=take && (e_count>0);
            if (!reset_now) begin
                if (er !== ((e_count==0)||take) || ove !== (e_count>0))
                    $fatal(1,"Elastic flags");
                if (e_count>0 && oed !== expected_e)
                    $fatal(1,"Elastic data");
            end
            @(posedge clk);
            if (reset_now) e_count=0;
            else begin
                if (pop_expected) e_count=0;
                if (push_expected) begin
                    expected_e=data; e_count=1;
                end
            end
            #1;
            if (ove !== (e_count>0)) $fatal(1,"Elastic next valid");
            if (e_count>0 && oed !== expected_e) $fatal(1,"Elastic next data");
            elastic_cycles=elastic_cycles+1;
        end
    endtask

    initial begin : run
        integer sum, history, consumed;
        logic expected_hit, pending;
        logic [7:0] payload;
        logic take, accepted;

        // All ordered unsigned 8-bit operand pairs.
        for (integer i=0;i<256;i=i+1)
            for (integer j=0;j<256;j=j+1) begin
                a=i[7:0]; b=j[7:0]; #1;
                sum=i+j; if (sum>255) sum=255;
                if (y !== sum[7:0]) $fatal(1,"Saturation error");
                sat_cases=sat_cases+1;
            end

        // All binary sequences of lengths zero through twelve.
        for (integer len=0;len<=12;len=len+1)
            for (integer word=0;word<(1<<len);word=word+1) begin
                @(negedge clk); rst_d=1;
                @(posedge clk); #1;
                if (hit !== 1'b0) $fatal(1,"Detector reset");
                history=0; consumed=0;
                for (integer k=len-1;k>=0;k=k-1) begin
                    @(negedge clk); rst_d=0; bit_in=word[k];
                    history=((history<<1)|(bit_in ? 1:0))&15;
                    consumed=consumed+1;
                    expected_hit=(consumed>=4 && history==11);
                    @(posedge clk); #1;
                    if (hit !== expected_hit) $fatal(1,"Detector mismatch");
                end
                seq_cases=seq_cases+1;
            end

        // Fill, stall, drain, then randomized source with stable pending data.
        f_step(1,0,0,0);
        for (integer i=0;i<4;i=i+1) f_step(0,1,0,i[7:0]);
        f_step(0,1,0,8'h55);
        f_step(0,1,1,8'h55); // full before edge: pop only
        f_step(0,1,1,8'h55); // now accepted, simultaneous pop
        for (integer i=0;i<4;i=i+1) f_step(0,0,1,0);
        pending=0; payload=0;
        for (integer i=0;i<2000;i=i+1) begin
            rng=next_rng(rng);
            if (!pending) begin pending=rng[0]; payload=rng[15:8]; end
            take=rng[1]; accepted=pending && (f_count<4);
            f_step(0,pending,take,payload);
            if (accepted) pending=0;
        end
        if (pending) begin
            if (f_count==4) f_step(0,1,1,payload);
            f_step(0,1,1,payload);
        end
        for (integer i=0;i<4;i=i+1) f_step(0,0,1,0);
        f_step(0,1,0,8'ha5); f_step(1,0,0,0);

        e_step(1,0,0,0);
        e_step(0,1,0,8'h11);
        e_step(0,1,0,8'h22); // pending while full and stalled
        e_step(0,1,1,8'h22); // consume and replace
        e_step(0,0,1,0);
        pending=0; payload=0;
        for (integer i=0;i<2000;i=i+1) begin
            rng=next_rng(rng);
            if (!pending) begin pending=rng[0]; payload=rng[23:16]; end
            take=rng[1]; accepted=pending && ((e_count==0)||take);
            e_step(0,pending,take,payload);
            if (accepted) pending=0;
        end
        if (pending) e_step(0,1,1,payload);
        e_step(0,0,1,0);
        e_step(0,1,0,8'h37); e_step(1,0,0,0);

        $display("PASS: %0d additions; %0d detector streams; %0d FIFO cycles; %0d elastic cycles",
            sat_cases,seq_cases,fifo_cycles,elastic_cycles);
        $finish;
    end
endmodule
```


Run in a directory containing the five source files with Icarus Verilog supporting SystemVerilog:

```sh
iverilog -g2012 -s tb_logic -o tb_logic.vvp seq1011.sv sat_add8.sv elastic8.sv fifo4x8.sv tb_logic.sv
vvp tb_logic.vvp
```

The addition and detector loops should cover 65,536 ordered input pairs and 8,191 streams, respectively. The FIFO and elastic tests cover directed cases plus 2,000 generated cycles each and reset/drain sequences. A failure calls fatal and exits rather than reporting success. The test does not model asynchronous signals, post-route timing or physical board behavior.

**Recorded host simulation (December 2026):** Icarus Verilog 12.0, SystemVerilog mode, with warnings enabled, compiled the four modules and the testbench without warnings. Result: `PASS: 65536 additions; 8191 detector streams; 2018 FIFO cycles; 2008 elastic cycles`. Changing the saturation limit from 255 to 254 in a temporary negative-control copy produced a fatal saturation mismatch and exit status 1. The Python model independently passed all 8,191 short streams. No target synthesis, place-and-route, STA, CDC tool report or FPGA board test was conducted.

### 11.6 Practical lab progression

1. Implement/test the saturating adder for every input pair.
2. Verify the L27 sequence detector with a direct string-matching reference, including reset.
3. Add a single-clock elastic stage, check deferred acceptance under backpressure.
4. Add FIFO, check order, count bounds, full/empty, simultaneous transfer and reset.
5. Build a sample accumulator with explicit data and valid timing.
6. Optional small board lab: synchronous mod-6 display, input synchronization and debouncing, reset/enable and pin/timing constraints.
7. Later investigate UART or PWM extensions and compare evidence before and after synthesis.

[Project P7](ESE_Core/Projects.md) is a planned learning project, not a claim of board completion. Save testbench, source, tool version, commands, waveform/evidence, expected vs actual, known limits and resource/timing results only when obtained.

<a id="ld-practice"></a>
<a id="s6"></a>

## Appendix A — Problems and worked solutions

### A1. Representation and minimization

1. Decode 11010110 as unsigned and eight-bit signed two's complement, then sign-extend to twelve bits.
2. In eight-bit signed 01111111 + 00000001, is there carry-out or overflow?
3. Simplify F=A'BC+ABC+AB'C by factoring.
4. F(A,B,C)=Σm(0,2,4,6). Find minimal SOP.
5. Even parity of 1011001: parity bit? Are two flipped bits always detected?

<details>
<summary>Solutions</summary>

1. Unsigned 214; signed 214−256=−42. Twelve-bit 111111010110 represents 4054 unsigned and −42 signed.
2. Low result 10000000, carry-out 0, signed overflow 1. 127+1 does not fit.
3. First two terms BC; then C(B+AB')=C(A+B).
4. All four minterms have C=0 and arbitrary A,B; F=C'.
5. Four ones so parity=0. Two flipped bits leave parity unchanged, so not detected by even parity alone.

</details>

### A2. Circuits and timing

6. Three-input majority (at least two ones) using A,B as select for 4:1 MUX, find D0–D3.
7. Max clock-to-Q 0.4 ns, max logic 3.8 ns, setup 0.3 ns. Period and max frequency, ignoring skew? Min clock-to-Q 0.08 ns, min logic 0.07 ns, hold 0.20 ns: pass?
8. Synchronous mod-10 counter: FF count and unused codes?
9. 24 MHz clock, 1-ms single-cycle tick: cycles and bits? Toggle output on each tick: frequency?
10. If four-bit ring counter enters all-zero, can shift alone restore one-hot?

<details>
<summary>Solutions</summary>

6. D0=0, D1=C, D2=C, D3=1.
7. T≥4.5 ns, f≤222.22 MHz. Min path 0.15 ns, hold slack −0.05 ns. Lowering clock rate does not directly fix hold.
8. Four FFs, 1010–1111 unused. Define reset and recovery, including whether enable affects recovery.
9. 24,000 cycles; count 0..23999, 15 bits. Tick 1 kHz, toggle produces 500 Hz square wave.
10. No. All zeros shift into all zeros; reset or explicit recovery needed.

</details>

### A3. Systems

11. L23 input 11011011, at which one-based positions does detection occur?
12. Use 2K×8 chips to build 8K×32. How many chips, bytes and word-address bits?
13. Minimum accumulator width to add sixteen unsigned ten-bit samples exactly?
14. Can independently two-flop-synchronizing each of 16 word bits guarantee coherence?
15. Before edge a=0,b=1, execute a<=b;b<=a. Result? If reset occurs after accepting 101 in L27, then accept 1, hit?

<details>
<summary>Solutions</summary>

11. Hits at 5 and 8; matching suffixes occupy positions 2–5 and 5–8.
12. Four chips per width, four banks; sixteen chips. 8192×4=32 KiB; thirteen word address bits, eleven low to individual chip, two bank bits. Byte address would need fifteen bits.
13. Max=16×1023=16368, fourteen bits.
14. No. Synchronization latency differs and word can be incoherent. Choose protocol and appropriate CDC mechanism.
15. a=1,b=0. Reset clears state/hit; one isolated 1 afterward does not match 1011, so hit=0.

</details>

### A4. Programmable logic practice

16. valid=1, ready=0 for five successive cycles: how many accepted records?
17. 100 MHz clock, tick every 1000 cycles; tick rate and output square-wave rate if toggling each tick?
18. Does an RTL simulation with no X prove no metastability in silicon?
19. A depth-eight FIFO initially has two entries; four cycles of no consumer and one producer record each. Remaining capacity?
20. A pipeline latency=4 cycles and initiation interval=2 cycles. Ten accepted inputs at that interval, no stalls; last output after how many cycles from first input?
21. A signed 16-bit Q-format integer with eight fractional bits represents −64. What real value? What would interpreting raw bits as unsigned do?
22. Design an independent FIFO test with data A,B,C, a full stall, one pop, and then simultaneous push/pop. Which observations verify order?
23. An “all paths meet timing” STA report omits an external input constraint. What evidence is missing?

<details>
<summary>Solutions</summary>

16. Zero; preserve the pending payload.
17. 100 kHz tick, 50 kHz square wave.
18. No; standard RTL simulation is not an analog metastability model.
19. Six stored, two entries remain if all eight usable and no pre-existing in-flight data.
20. 4+9×2=22 cycles; steady-state input rate one per two cycles.
21. −64/256=−0.25. Its 16-bit unsigned representation is 65472, incorrectly decoded as 255.75 if scaled unsigned.
22. Record only accepted transfers, assert output data equals oldest reference queue item after each pop, hold output during stall; check count conservation and wrap. Define supported behavior at full.
23. The arrival-time assumption and appropriate target I/O timing constraints are missing; unconstrained paths weaken the claim. Functional tests do not fill the STA gap.

</details>

### A5. Learning checklist

- [ ] Decode signed/unsigned bit patterns and distinguish signed overflow/carry.
- [ ] Write SOP and POS from a truth table and verify K-map groups.
- [ ] Derive MUX, adder, comparator and counter behavior.
- [ ] Trace latch versus flip-flop at edges and analyze setup and hold separately.
- [ ] Validate FSM behavior against an independent sequence model.
- [ ] Keep reset, enable, bit widths and metadata aligned in HDL.
- [ ] Explain synchronization versus debounce and handshake versus asynchronous FIFO.
- [ ] Verify every accepted record is accounted for or explicitly dropped under a stated policy.
- [ ] Distinguish reference arithmetic, RTL simulation, synthesis, STA and hardware evidence.

<a id="ld-sources"></a>

## Appendix B — Sources and reading route

The examples L01–L28, L30, F1–F9 and appendix exercises are independently derived teaching examples, except the clearly identified Plantz Example 5-a context (independent D-FF solution). They are not presented as official paid textbook questions or answers. Public primary course materials and device documentation support the concepts. Some original supplemental reading links are retained; device and tool behavior must be checked against the actual platform/version.

| Stage | Read next | Practice |
| --- | --- | --- |
| CH0–2 | Cornell Gates/Numbers; MIT Digital Abstraction | Rebuild truth tables |
| CH3–4 | MIT Combinational Logic; K-map supplementary reading | Test every small input combination |
| CH5–6 | MIT Sequential Logic; Plantz Ch. 5 | Mark sampling edges, check timing |
| CH7–8 | MIT FSM; public architecture books | Derive controller/data relationship |
| CH9–11 | Vendor RTL and CDC documentation; simulator manual | Write testbench before board integration |

MIT OCW [tutorial exercises with solutions](https://ocw.mit.edu/courses/6-004-computation-structures-spring-2009/pages/tutorial-problems/) provide additional independent practice. 2009 and 2017 course sequences differ; match topics instead of assuming identical problem numbers.

| ID | Source | Reading purpose |
| --- | --- | --- |
| R1 | [MIT 6.004 — Digital Abstraction](https://ocw.mit.edu/courses/6-004-computation-structures-spring-2017/pages/c2/c2s1/) | Digital abstraction and noise margins |
| R2 | [Cornell CS 3410 — Gates and Logic](https://www.cs.cornell.edu/courses/cs3410/2026sp/notes/logic.html) | Gates and adders |
| R3 | [Robert G. Plantz — Introduction to Computer Organization, Chapter 5](https://bob.cs.sonoma.edu/IntroCompOrg-x64/bookch5.html) | Latches, FFs and enabled counter |
| R4 | [Cornell CS 3410 — Numbers](https://www.cs.cornell.edu/courses/cs3410/2026sp/notes/numbers.html) | Numeric representations |
| R5 | [Cornell CS 3410 — Floating Point](https://www.cs.cornell.edu/courses/cs3410/2026sp/notes/float.html) | Floating-point and binary fractions |
| R6 | [Marie Christiano — Gray Code Basics](https://www.allaboutcircuits.com/technical-articles/gray-code-basics/) | Reflected Gray encoding (supplemental) |
| R7 | [Robert G. Plantz — Chapter 4](https://bob.cs.sonoma.edu/IntroCompOrg-x64/bookch4.html) | Boolean algebra |
| R8 | [All About Circuits — Karnaugh Maps, Truth Tables, and Boolean Expressions](https://www.allaboutcircuits.com/textbook/digital/chpt-8/karnaugh-maps-truth-tables-boolean-expressions/) | K-map grouping (supplemental) |
| R9 | [All About Circuits — Don't Care Cells](https://www.allaboutcircuits.com/textbook/digital/chpt-8/dont-care-cells-karnaugh-map/) | Don't-care specification (supplemental) |
| R10 | [University of Illinois ECE 199 — Combinational Logic notes, §§2.1–2.8](https://courses.grainger.illinois.edu/ece199/fa2012/notes/ece199jl-notes-2.1-to-2.8.pdf) | Propagation delay and hazards |
| R11 | [MIT 6.004 — Combinational Logic](https://ocw.mit.edu/courses/6-004-computation-structures-spring-2017/pages/c4/c4s1/) | Combinational design |
| R12 | [MIT 6.004 — Design Tradeoffs](https://ocw.mit.edu/courses/6-004-computation-structures-spring-2017/pages/c8/c8s1/) | Latency, throughput and tradeoffs |
| R13 | [Cornell CS 3410 — State](https://www.cs.cornell.edu/courses/cs3410/2026sp/notes/state.html) | Storage and registers |
| R14 | [MIT 6.004 — Sequential Logic](https://ocw.mit.edu/courses/6-004-computation-structures-spring-2017/pages/c5/c5s1/) | Sequential timing |
| R15 | [AMD UG949 — Synchronous Reset vs. Asynchronous Reset, 2023.2](https://docs.amd.com/r/2023.2-English/ug949-vivado-design-methodology/Synchronous-Reset-vs.-Asynchronous-Reset) | Reset synchronization |
| R16 | [Introduction to Shift Registers](https://www.allaboutcircuits.com/textbook/digital/chpt-12/introduction-to-shift-registers/); [Ring Counters](https://www.allaboutcircuits.com/textbook/digital/chpt-12/ring-counters/) | Shift, ring and Johnson counters (supplemental) |
| R17 | [All About Circuits — Asynchronous Counters](https://www.allaboutcircuits.com/textbook/digital/chpt-11/asynchronous-counters/) | Ripple counters (supplemental) |
| R18 | [All About Circuits — Synchronous Counters](https://www.allaboutcircuits.com/textbook/digital/chpt-11/synchronous-counters/) | Synchronous counters (supplemental) |
| R19 | [MIT 6.004 — Finite State Machines](https://ocw.mit.edu/courses/6-004-computation-structures-spring-2017/pages/c6/c6s1/) | Finite-state machines |
| R20 | [All About Circuits — Finite-state Machines](https://www.allaboutcircuits.com/textbook/digital/chpt-11/finite-state-machines/) | FSM practice (supplemental) |
| R21 | [Dive Into Systems — §11.2 Storage Devices](https://diveintosystems.org/book/C11-MemHierarchy/devices.html) | SRAM and DRAM |
| R22 | [Always Procedures](https://docs.amd.com/r/2023.2-English/ug901-vivado-synthesis/Always-Procedures); [RAM HDL Coding Guidelines](https://docs.amd.com/r/2023.2-English/ug901-vivado-synthesis/RAM-HDL-Coding-Guidelines) | RTL and RAM inference |
| R23 | [Altera／Intel Quartus Prime — Metastability Analysis, Standard Edition 18.1](https://docs.altera.com/r/docs/683323/18.1/intel-quartus-prime-standard-edition-user-guide-design-recommendations/metastability-analysis-in-the-intel-quartus-prime-software) | Metastability and MTBF |
| R24 | [AMD — XPM_CDC_ARRAY_SINGLE](https://docs.amd.com/r/en-US/pg382-xpm-cdc-generator/XPM_CDC_ARRAY_SINGLE) | Independent versus coherent bits |
| R25 | [Texas Instruments — Debounce a Switch, SCEA094](https://www.ti.com/document-viewer/lit/html/SCEA094) | Switch debouncing |
| R26 | [AMD UG949 — Use Clock Enable Pins of Dedicated Clock Buffers](https://docs.amd.com/r/en-US/ug949-vivado-design-methodology/Use-Clock-Enable-Pins-of-Dedicated-Clock-Buffers) | Dedicated clock enable |
| F1 | [ECEN5863](https://sites.google.com/colorado.edu/ecen5863) | Historical course context; verify current syllabus |
| F2 | [AMD UG901 Always Procedures](https://docs.amd.com/r/2023.2-English/ug901-vivado-synthesis/Always-Procedures) | Synthesis procedures |
| F3 | [AMD UG949 CDC](https://docs.amd.com/r/en-US/ug949-vivado-design-methodology/Clock-Domain-Crossing) | CDC methodology |
| F4 | [Verilator installation](https://verilator.org/guide/latest/install.html) | Mac simulation installation |
| F5 | [Plantz Chapter5](https://bob.cs.sonoma.edu/IntroCompOrg-x64/bookch5.html) | Public textbook example |

For ready/valid behavior, also consult the [Arm AMBA AXI and ACE protocol specification](https://developer.arm.com/documentation/ihi0022/latest/). The teaching interface is intentionally not a full AXI design. Official FPGA CDC and timing documentation should be interpreted for the exact device family.
