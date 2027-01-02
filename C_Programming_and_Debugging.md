# Computing Foundations, C/C++ and Firmware Development

**From your first executable to a tested, maintainable firmware module**

> [!NOTE]
> This independent study notebook assumes you have attended programming classes but may not have built a program on your own. Start on a Mac with CLion; a development board is not required for Chapters 1–11. The material is preparation, not an official CU Boulder course handout. Examples are original unless explicitly attributed.

[Study guide](README.md) · [Data structures](Data%20Structures%20notes.md) · [Reference projects](ESE_Core/Projects.md)

## Contents

1. [Think like a systems engineer](#1-think-like-a-systems-engineer)
2. [Units and information representation](#2-units-and-information-representation)
3. [Write, build and run your first C program](#3-write-build-and-run-your-first-c-program)
4. [Variables, types and numerical reasoning](#4-variables-types-and-numerical-reasoning)
5. [Control flow, functions and input validation](#5-control-flow-functions-and-input-validation)
6. [Arrays, pointers and memory](#6-arrays-pointers-and-memory)
7. [Structured data, bit operations and contracts](#7-structured-data-bit-operations-and-contracts)
8. [Test a sensor statistics module](#8-test-a-sensor-statistics-module)
9. [Debugging and toolchain diagnosis](#9-debugging-and-toolchain-diagnosis)
10. [Modular C, CMake and Git](#10-modular-c-cmake-and-git)
11. [Modern C++ for embedded development](#11-modern-c-for-embedded-development)
12. [Rolling statistics and firmware interfaces](#12-rolling-statistics-and-firmware-interfaces)
13. [Engineering comprehension review](#13-engineering-comprehension-review)
14. [Sources and learning checklist](#14-sources-and-learning-checklist)

## 1. Think like a systems engineer

A computer receives input, transforms it with a program, stores the result and produces an output. An embedded computer is part of a larger physical system: a watch, an environmental sensor, or an appliance. The program must meet requirements for time, energy, memory, and behavior when something goes wrong.

```mermaid
flowchart LR
  A["Physical world"] --> B["Sensor and input"]
  B --> C["Validate"]
  C --> D["Process"]
  D --> F["Report or control"]
  C --> E["Error status"]
  G["Power and clock"] --> D
  H["Test vectors"] --> C
  classDef inputStage fill:#DBEAFE,stroke:#2563EB,color:#10223D;
  classDef computeStage fill:#DCFCE7,stroke:#15803D,color:#143B24;
  classDef outputStage fill:#FEF3C7,stroke:#B45309,color:#452B12;
  class A,B,H inputStage;
  class C,D computeStage;
  class E,F outputStage;
```

Imagine a wrist-worn device with a sample rate of 50 Hz. A sensor produces numerical readings; firmware records them, filters noise, and sends data to another device. Each step has a contract. A sample can be out of range, a queue can fill, communication can fail, and battery energy is finite. These constraints explain why even a small host-side C project is valuable preparation.

| Layer | Question it answers | Example |
| --- | --- | --- |
| Algorithm | What steps solve the problem? | Sum five samples and divide by five |
| Program | How do we express those steps? | C source code |
| Instruction set architecture (ISA) | Which operations can the CPU execute? | Load, add, store |
| Microarchitecture | How are those instructions implemented? | Pipeline, cache, ALU |
| Circuit | What physical components implement logic? | Gates, flip-flops |
| Firmware | How does the device operate? | Sample acquisition and status handling |
| Driver | How does software operate a particular peripheral? | SPI sensor transactions |
| OS / RTOS | How are shared resources managed? | Tasks, scheduling, synchronization |
| Protocol | How do systems agree on message meaning? | BLE, MQTT |
| Verification | What evidence supports correctness? | Test results and measured timing |

Terms: a CPU executes instructions. Registers hold small amounts of state; CPU registers and peripheral control registers have different roles. RAM is usually volatile working memory. Flash retains contents without power and has different write/erase constraints. A bus transfers addresses, data or control. An API describes a software contract; it is not a hardware pinout.

Learn in three passes: first explain the purpose of a concept aloud; second trace examples on paper; third execute the experiments and evaluate their limitations. Avoid confusing software simulations with physical measurements.

## 2. Units and information representation

A **bit** is either 0 or 1. A byte in the target examples contains eight bits. A bit pattern has no universal meaning: 0101 could mean the unsigned number 5 or a set of enabled switches. An encoding maps information to a pattern; a type constrains the legal values and operations. An address identifies a location, not its contents.

| Representation | Example | Meaning |
| --- | --- | --- |
| Decimal | 13 | Base ten |
| Binary | 1101 | 8 + 4 + 0 + 1 |
| Hexadecimal | 0xD | One hex digit represents four bits |
| Signed two's complement | 11111111 in 8 bits | -1 |
| Unsigned | 11111111 in 8 bits | 255 |
| Address | 0x1000 | A location, not the number stored there |

For n unsigned bits, the representable range is 0 to 2^n - 1. An n-bit two's complement integer ranges from -2^(n-1) to 2^(n-1)-1. C signed overflow is undefined behavior even on machines that use two's complement. Hardware representation and the C abstract machine are different layers.

| Unit | Meaning | Relationship |
| --- | --- | --- |
| Hz | Cycles per second | T = 1/f |
| ms | Millisecond | 0.001 s |
| bit/s vs byte/s | Data rate | Eight bits per byte in this model |
| kB vs KiB | Decimal vs binary capacity | 1000 B vs 1024 B |
| V, A, Ω | Voltage, current, resistance | V = IR for an ohmic resistor |
| W, J | Power, energy | P = VI; E = Pt at constant P |

**Worked example F1.** A node produces 20 bytes at 50 Hz. The payload rate is 20 × 50 = 1000 B/s = 8000 bit/s. This excludes headers, retransmissions and other protocol overhead. The sampling period is 1/50 s = 20 ms.

**Worked example F2.** A device emits a 12-byte record every 20 ms. For two seconds of offline buffering, the minimum payload capacity is 100 records × 12 bytes = 1200 bytes. Metadata may increase this. Specify what happens on the 101st record when the network remains offline.

| Concept | What to ask |
| --- | --- |
| State | What information must survive between operations? |
| Event | What change should software react to? |
| Latency | How long does one request take? |
| Throughput | How many requests finish per unit time? |
| Deadline | By when must a result be ready? |
| Jitter | How much does timing vary? |
| Concurrency | Can different activities make progress in the same interval? |
| Parallelism | Can they actually execute simultaneously? |

**Try it:** Find the period of 2 kHz; calculate the energy of a 3 V, 2 mA load running for 5 s; explain whether one CPU switching between two tasks is necessarily executing them in parallel.

<details><summary>Answers</summary>

0.5 ms; 3 × 0.002 × 5 = 0.03 J; no, time-sharing supports concurrency without simultaneous execution.

</details>

## 3. Write, build and run your first C program

Create a C executable project in CLion, using C17. It normally contains a main.c and CMakeLists.txt. CLion is an IDE; Clang or GCC is the compiler. The terminal and the IDE are two ways to invoke the toolchain.

```c
#include <stdio.h>

int main(void) {
    int sample = 72;
    printf("Sample: %d bpm\n", sample);
    return 0;
}
```

Save as main.c. In the project directory, run:

```sh
cc --version
git --version
cc -std=c17 -Wall -Wextra -Wpedantic -g -O0 main.c -o demo
./demo
```

Expected output: Sample: 72 bpm. The bpm label is an illustrative unit, not a medically validated measurement. -g adds debugging information; -O0 reduces optimization to make source-level stepping easier.

| Stage | Input → output | Common problem |
| --- | --- | --- |
| Preprocessing | Source + headers + macros → expanded source | Missing header |
| Compilation and assembly | Source → object files | Syntax and type diagnostics |
| Linking | Object files + libraries → executable | Undefined symbol |
| Execution | Executable → behavior | Logic, invalid input or memory issue |

**Exercise:** Change the sample to 80. Predict the output before running it. Then deliberately remove a semicolon, read the first compiler diagnostic, repair it and rebuild. Learn to distinguish a compile-time error from a runtime error.

### Inspect individual build stages

```sh
cc -std=c17 -E main.c -o main.i
cc -std=c17 -S main.c -o main.s
cc -std=c17 -c main.c -o main.o
cc main.o -o demo
```

The assembly depends on compiler, target, and chosen options. Do not assume the instructions generated for an Apple silicon host match an STM32 target. Compare two optimization levels as a learning exercise; never infer target timing from host assembly alone.

## 4. Variables, types and numerical reasoning

A declaration introduces a name and type. Initialization provides the first value. Assignment changes the value of an existing object.

| C expression | Plain meaning |
| --- | --- |
| int count = 0; | Create an integer initialized to zero |
| count += 1; | Read, add, write |
| double avg = (double)sum / count; | Floating-point division when count is valid |
| const uint16_t value = 400; | Cannot modify through this object |
| sizeof array / sizeof array[0] | Element count only when array really is an array |

**Worked example C1.** 376 / 5 uses integer division if both operands are integers: the result is 75. Casting this result to double does not restore the fraction. Cast a numerator before division to get approximately 75.2. A debugger may display 75.200000000000002 because not all decimal fractions have finite binary representations. Formatting with %.1f changes presentation, not the underlying value.

> [!WARNING]
> Reject invalid denominators before division. Integer division by zero is undefined behavior. Do not depend on a floating-point divide-by-zero producing the same infinity or NaN on every C implementation.

| Type | Typical use | Caution |
| --- | --- | --- |
| int | Ordinary integer arithmetic | Width depends on target |
| uint8_t, uint16_t, uint32_t | Exact-width unsigned values where supplied | Modular wrap is defined but may violate requirements |
| int32_t | Exact-width signed values where supplied | Signed arithmetic overflow is undefined |
| size_t | Object sizes and nonnegative indices | Validate signed values before casting |
| float, double | Approximate measurements | FPU availability, representation and costs vary |
| bool | Logical conditions in C17 with stdbool.h | False is not necessarily an invalid measurement |
| char | Character and byte-oriented access | Plain char signedness is implementation-defined |

**Worked example C2.** A 12-bit ADC provides codes 0..4095. A 1000-sample total can reach 4,095,000. A uint16_t maximum of 65,535 is insufficient. A uint32_t can represent the bound. For 32 samples of any uint16_t value, the max sum is 2,097,120. Calculate bounds before selecting types.

### Conversion traps

Integer promotions occur before many operations. A cast after an operation cannot repair undefined behavior that occurred during the operation. A negative input cast to size_t becomes a large unsigned value; validate the original signed value first. A right shift of an unsigned value is a logical shift; do not assume identical behavior for negative signed values. In C17 use hexadecimal or decimal integer constants rather than relying on compiler-specific binary literals.


### Worked example C2b — the type of the calculation is not the type of the destination

**Integer promotion** changes certain small integer operands to `int` if it can hold their full range; otherwise they become `unsigned int`. For many binary arithmetic and comparison operators, the **usual arithmetic conversions** then determine a shared operand type. Only after evaluating the expression does assignment convert its result to the destination type. A wider destination alone does not make the earlier arithmetic wider.

Think of three steps: **promote operands → calculate → convert/store**. For this table, assume eight-bit bytes, a 32-bit `int` (as on typical current ARM Cortex-M toolchains), and the exact-width types from `<stdint.h>`. Compare with a hypothetical 16-bit `int` target; check `INT_MAX`, `UINT_MAX` and the toolchain's ABI rather than assuming the host and device agree.

| Original operands | Expression or assignment | 32-bit `int` | 16-bit `int` |
| --- | --- | --- | --- |
| `uint8_t a=250, b=10` | `a+b`, then store as `uint8_t` | 260, then 4 | 260, then 4 |
| `uint16_t a=10, b=20` | `a-b` | `int`: -10 | `unsigned int`: 65526 |
| `uint16_t a=50000, b=50000` | `uint32_t p = (uint32_t)(a*b)` | Undefined behavior: signed overflow in multiplication | 63744: unsigned wrap before conversion |
| Same 50000 operands | `uint32_t p = (uint32_t)a * b` | 2500000000 | 2500000000 |
| `int i=-1; unsigned int n=10;` | `i<n` | False | False |

The first-row calculation is fine; it is the **narrowing conversion** to eight unsigned bits that changes 260 to 4. For the minus example, use `int32_t delta = (int32_t)a - b;` if a signed difference is required. In the multiplication example, the largest possible product of two unsigned 16-bit codes is 65535 × 65535 = 4294836225, which fits `uint32_t`. Widen an operand before multiplying, not the finished product. This exact bound does not generalize to every multiplication.

For an array index, test the original signed value first: if `index` is `int32_t` and `count` is `uint16_t`, use `index >= 0 && (uint32_t)index < count`. Short-circuit evaluation prevents the second test when the index is negative. With count 10, -1 and 10 are invalid; 0 and 9 are valid. Still ensure count reflects actual allocated storage. Unsigned wrap is defined, but accidental wrap or clipping can invalidate a sensor metric; choose and document rejection, saturation or modular arithmetic as appropriate.

**Practice.** A simulated optical sensor stores two consecutive unsigned 16-bit raw readings. Implement functions that compute their signed difference and their nonnegative product without overflow. Explain why resetting the variable type on the assignment's left side is insufficient. Predict the result at (0,65535), (65535,0), (65535,65535) and (50000,50000); then use a 64-bit reference calculation to check each function. Test bounds separately from ordinary values. Enable `-Wconversion -Wsign-conversion` in addition to the usual warnings, and use an undefined-behavior sanitizer on a supported host. A compiler warning is useful evidence, not a complete proof of numeric safety.

<details><summary>Expected results and remediation</summary>

Differences: -65535, +65535, 0, 0. Products: 0, 0, 4294836225, 2500000000. If the product wraps or a sanitizer detects signed overflow, inspect the operand types before multiplication. If a difference unexpectedly becomes a large positive number, trace integer promotions and choose a signed wider operand. If boundaries fail, write explicit max/min ranges before choosing types. To demonstrate competency, explain all three conversion steps and reproduce the test with your own implementation; do not assume a host build guarantees identical target behavior.

</details>

Verification: equivalent signed-difference, widened-product and index-guard helpers passed 1,900,549 explicit checks in each of GCC 14.2's strict-warning C17 debug, optimized and UBSan host builds (32-bit `int`, December 31, 2026). An incorrect cast-after-multiplication variant triggered UBSan. The 16-bit `int` results are derived from the language rules and checked by arithmetic modeling, not a measured 16-bit target build. Technical basis: [WG14 N1570 committee draft](https://www.open-std.org/jtc1/sc22/wg14/www/docs/n1570.pdf), §§6.3.1.1, 6.3.1.3, 6.3.1.8, 6.5.5, 6.5.8 and 6.5.13 (C11 draft; applicable to this C17 example).


## 5. Control flow, functions and input validation

A loop repeats a block. An if statement selects a path. A function packages a responsibility with named parameters and a result. Trace a small program before writing a larger one.

```c
#include <stdbool.h>
#include <stdio.h>

static bool valid_count(int count, int capacity) {
    return count > 0 && count <= capacity;
}

int main(void) {
    const int samples[] = {70, 72, 75, 79, 80};
    const int count = 5;
    int sum = 0;

    if (!valid_count(count, 5)) {
        fputs("Invalid sample count\n", stderr);
        return 1;
    }

    for (int i = 0; i < count; ++i) {
        sum += samples[i];
    }
    printf("Average: %.1f\n", (double)sum / count);
    return 0;
}
```

| Iteration | i | sample | sum after addition |
| --- | ---: | ---: | ---: |
| Initial | - | - | 0 |
| 1 | 0 | 70 | 70 |
| 2 | 1 | 72 | 142 |
| 3 | 2 | 75 | 217 |
| 4 | 3 | 79 | 296 |
| 5 | 4 | 80 | 376 |

Average = 75.2. When i becomes 5, i < count is false. An accidental i <= count reads the sixth element of a five-element array.

A program that receives interactive data must also validate the conversion from text. A stronger approach than atoi is fgets followed by strtol, checking the end pointer, range, and conversion errors. Check any stream read failure, and decide how to handle an incomplete line. Successful parsing of an integer does not mean that the integer is legal for an array length.

### From text to a validated value: string, pointer and status

A keyboard or serial text input is not already a numerical sample. Separate **framing** (obtaining exactly one complete input record), **parsing** (converting its characters), and **validation** (checking the application-specific legal range). This separation also makes the conversion testable without a keyboard or device.

| Expression | What it tells you |
| --- | --- |
| `fgets(line, sizeof line, stdin)` | For an actual array whose size fits the function's `int` argument, reads bounded text and retains a newline if one was read. Check the result before using the array. |
| `strtol(line, &end, 10)` | Converts an initial decimal integer and writes the stopping address into the pointer variable `end`. |
| `end == line` | No integer was converted. A returned value of zero alone does not establish an error. |
| `*end` | The character where conversion stopped, not the parsed number. |
| `errno == ERANGE` | The converted value was outside the range of `long`; clear `errno` before the call. |
| A later bounds check | Enforces the application's domain before narrowing the type or accessing an array. |

**Pointer trace.** For the string `"12x"`, `strtol` returns 12 and `end` points to the character `'x'`. For `"12\n"`, it points to the newline; for `"12"`, to the null terminator. A function returning a boolean status and writing through an `int *out` lets a valid zero be distinguished from a failure. Only change the output on success.

**Worked example C2a — parse a 12-bit ADC code from a complete text record.** Our teaching contract allows 0 through 4095, accepts leading whitespace and an optional sign according to `strtol`, and rejects extra characters after the number except one final newline. The input must be a valid null-terminated string; this isn't a binary packet parser. The 12-bit code range is an illustrative ADC specification, not a statement about every ADC.

```c
#include <errno.h>
#include <stdbool.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

/* Accept one decimal ADC code in [0, 4095]. On failure, leave out unchanged. */
static bool parse_adc(const char *text, int *out) {
    if (text == NULL || out == NULL) {
        return false;
    }
    /* A newline, if present, must end this single logical line. */
    const char *newline = strchr(text, '\n');
    if (newline != NULL && newline[1] != '\0') {
        return false;
    }

    char *end;
    errno = 0;
    long value = strtol(text, &end, 10);

    if (end == text || errno == ERANGE || value < 0 || value > 4095) {
        return false;
    }
    if (*end == '\n') {
        ++end;
    }
    if (*end != '\0') {
        return false;
    }

    *out = (int)value; /* Safe: the checked range fits int. */
    return true;
}

/* Checks remain active in release builds compiled with -DNDEBUG. */
static void require(bool condition) {
    if (!condition) {
        fputs("FAIL: ADC parser\n", stderr);
        exit(EXIT_FAILURE);
    }
}

int main(void) {
    int code = -1;
    require(parse_adc("0", &code) && code == 0);
    require(parse_adc("4095\n", &code) && code == 4095);
    require(parse_adc("  +42", &code) && code == 42);
    require(!parse_adc("12x", &code) && code == 42);
    require(!parse_adc("12\n34", &code) && code == 42);
    require(!parse_adc("12 ", &code) && code == 42);
    require(!parse_adc("", &code) && code == 42);
    require(!parse_adc("abc", &code) && code == 42);
    require(!parse_adc("-1", &code) && code == 42);
    require(!parse_adc("4096", &code) && code == 42);
    require(!parse_adc("999999999999999999999999999999", &code) && code == 42);
    require(!parse_adc(NULL, &code) && code == 42);
    require(!parse_adc("12", NULL));
    puts("PASS: ADC parser (13 checks)");
    return 0;
}
```

Compile the standalone example with `cc -std=c17 -Wall -Wextra -Wpedantic -Wconversion -Wsign-conversion -Werror parse_adc.c -o parse_adc` and run it. On the host, GCC 14.2.0 passed all 13 checks in the normal, optimized `-DNDEBUG`, and undefined-behavior sanitizer builds (December 30, 2026). These tests do not validate real ADC readings or device I/O.

**Framing with `fgets`.** Reading into a fixed buffer limits bytes, but it does not guarantee that an entire input line fits. For a simple, text-only, newline-delimited interactive stream, inspect the returned line for a newline; if absent and EOF is not confirmed, reject the incomplete record and consume remaining characters through the next newline or EOF before attempting another parse. This conservative policy may reject a record whose last character exactly fills the buffer. Use `ferror` to distinguish I/O failure from normal EOF and report or stop appropriately. Treat EOF after a short, complete final record according to the documented protocol. An untrusted binary source that can contain embedded NUL bytes needs explicit length-aware framing instead of these C-string checks.

**Exercise.** Before running this code, predict whether each string is valid and what happens to `out` if it is initialized to 42: `"0"`, `"4095\n"`, `"4096"`, `"12x"` and `""`. Next, design a test for an overlong input line and confirm that it cannot be partially accepted as a valid sample.

Technical basis: [WG14 N1570 C committee draft](https://www.open-std.org/jtc1/sc22/wg14/www/docs/n1570.pdf), sections 7.21.7.2 (fgets) and 7.22.1.4 (strtol). The original example uses these portable C interfaces and was compiled in C17 mode; the cited document is a C11 committee draft, not a newly published C17 standard.

### Worked example C2c — a received byte record is not necessarily a C string

A **byte span** carries an address and an explicit length. A C string uses its first NUL byte (zero) as its end marker. These are different contracts. For example, the four received octets 37 38 00 58 (hexadecimal) represent ASCII '7', '8', NUL, and 'X'. A C-string view beginning at the first octet sees only "78"; it cannot establish that the entire four-octet record is valid. An input NUL is also different from an extra terminator that the receiver appends outside the counted payload. See [WG14 N1570](https://www.open-std.org/jtc1/sc22/wg14/www/docs/n1570.pdf) §§7.1.1, 7.21.7.1–2, 7.22.1.4 and 7.24.6.3 for string length, character and line input, numeric conversion and strlen.

**A separate synthetic wearable protocol.** This example uses octets (8-bit bytes) with an ASCII wire encoding. A frame consists of a payload of one to three ASCII decimal digits followed by LF (0x0A). The payload denotes an integer from 1 through 250; leading zeros within the three-digit limit are allowed. No signs, spaces, CR, NUL or other bytes are accepted. LF terminates the frame and is not part of the payload passed to the parser. This deliberately stricter grammar is different from the previous ADC text example; the range is a software exercise, not a physiological threshold.

| Received bytes (hex; LF included) | Whole-frame meaning | Output, starting from 42 |
| --- | --- | ---: |
| 37 38 0A | "78", valid | 78 |
| 30 37 38 0A | "078", valid | 78 |
| 37 38 00 0A | NUL is a third payload byte, invalid | 42 |
| 37 00 38 0A | NUL inside the payload, invalid | 42 |
| 32 35 30 0A | "250", valid | 250 |
| 32 35 31 0A | "251", out of range | 42 |
| 30 0A | "0", out of range | 42 |
| 30 30 37 38 0A | Four payload bytes, overlong | 42 |
| 37 38 (then EOF) | Unterminated record, invalid | 42 |

**Framing first:** In a finite byte-stream exercise, keep a fixed array of three payload octets and a count from zero to three. On LF, either submit precisely the stored count to the parser or reject an overflowed frame, then reset for the next record. On a non-LF byte when the array is full, enter a discard state until LF; stop increasing the count and never submit the three-byte prefix as a successful record. NUL is an ordinary received octet here, not a frame delimiter. Clean EOF with pending payload or discard state rejects that incomplete frame; clean EOF between frames needs no new result. A read error is separate from clean EOF. On a byte-preserving C binary stream, fgetc returns an unsigned-character value converted to int, or EOF; keep that int result until EOF/error has been handled (do not narrow it first). A live serial transport also needs an explicit timeout/recovery policy for a peer that never sends LF; merely discarding unbounded bytes is not a time bound.

**Parsing second:** Accept a readable span and writable output pointer from the framer; reject null pointers and lengths outside 1–3 before reading or writing. For each octet require the numeric code 0x30–0x39 (ASCII, independent of the implementation's execution character encoding). Let digit = octet−0x30 and accumulator initially zero. If accumulator > floor((250−digit)/10), reject before multiplying; otherwise append the digit with accumulator×10+digit. Here integer division of the nonnegative numerator implements the floor. After examining all bytes, reject zero; publish the accumulator to the output only on success. The checks maintain an invariant of 0≤accumulator≤250, so this bounded arithmetic does not need large integers. A pointer and length do not magically prove memory is accessible; the caller must provide at least that many actual readable bytes. Never derive the received byte count with strlen or rely on strtol to inspect bytes beyond the first NUL.

**Independent practice.** Predict the result for an input stream containing the frames 78, 251, an overlong payload 1234, 090, then an unterminated 81 (each of the first four ends in LF). Starting at 42, expect success 78, failure retaining 78, failure retaining 78, success 90, and failure retaining 90. Implement the byte-span parser and a separate bounded framer in C. Use byte arrays and explicit lengths to exercise NUL, 0xFF, LF, max capacity, empty frame, EOF and valid next-frame recovery. Check exact success/failure status and unchanged prior value, instead of merely printing results. Compare every short test stream with a separate reference that splits the entire synthetic byte sequence at LF and validates each full payload. Test both normal and sanitizer builds, log fixed error reasons/counters rather than untrusted input contents, and do not confuse a storage bound with time or protocol authentication. This is an implementation exercise, not a claim that the current interactive demo handles arbitrary serial traffic.

### Guided practice

1. Predict valid_count(-1,5), valid_count(0,5), valid_count(5,5), valid_count(6,5).
2. Explain how short-circuit evaluation of && avoids evaluating its right operand when the left operand is false.
3. Add a separate calculate_average function with an explicit nonzero-count precondition. Explain which caller enforces that precondition.
4. Design a status result for an empty dataset that is distinct from a valid average of zero.

<details><summary>Answers</summary>

False, false, true, false. The right operand is evaluated only when the left is true. A function may require a validated count; callers must respect and tests must cover this contract. Use a boolean/status plus an output parameter, not a numeric sentinel that overlaps the valid domain.

</details>

## 6. Arrays, pointers and memory

An array is contiguous storage for elements of the same type. Its first index is zero. A pointer identifies an object or function; it is not the target value itself. Assume four uint16_t elements on a machine with eight-bit bytes. The addresses below are illustrative, not actual addresses guaranteed by C.

```mermaid
flowchart LR
  P["p points to the first element"] --> A["Index 0<br/>100<br/>0x1000"]
  A --- B["Index 1<br/>104<br/>0x1002"]
  B --- C["Index 2<br/>98<br/>0x1004"]
  C --- D["Index 3<br/>103<br/>0x1006"]
  D -.- E["One-past boundary<br/>0x1008<br/>Do not dereference"]
  classDef arrayCell fill:#DBEAFE,stroke:#2563EB,color:#10223D;
  classDef boundaryCell fill:#FEE2E2,stroke:#B91C1C,color:#611A1A;
  class A,B,C,D arrayCell;
  class E boundaryCell;
```

| Expression | Meaning |
| --- | --- |
| &sample | Address of sample |
| int *p = &sample; | Pointer to an int object |
| *p = 90; | Store 90 into the referenced object |
| samples[i] | Element at a valid index |
| *(samples + i) | Equivalent element access in bounds |
| const uint16_t *samples | Read through this pointer, not write through it |

An array is not a pointer variable. Many expressions convert an array into a pointer to its first element, but sizeof on the actual array is an exception. A function parameter written as an array is adjusted to a pointer, so sizeof samples in that function measures the pointer. Pass the element count explicitly; if useful, also pass capacity.

```c
#include <stddef.h>
#include <stdint.h>

/* Requires count <= 32 and at least count readable elements. */
static uint32_t sum_samples(const uint16_t *samples, size_t count) {
    uint32_t sum = 0;
    for (size_t i = 0; i < count; ++i) {
        sum += samples[i];
    }
    return sum;
}
```

This is a contract illustration, not a fully defensive public API. See [host_stats_lab.c](ESE_Core/examples/host_stats_lab.c) for a defensive implementation. A non-null pointer does not itself prove that the buffer is long enough.

**Address trace C3.** If p points to the first of four uint16_t objects, p+2 refers to index 2, four bytes after the beginning in this example. p+4 can serve as the one-past boundary in pointer arithmetic and comparison, but it cannot be dereferenced. Pointer arithmetic outside the permitted array boundary is not a general method for manipulating arbitrary addresses.

### Scope, lifetime and storage duration

| Term | Meaning | Typical mistake |
| --- | --- | --- |
| Scope | Where a name is visible | Confusing visibility with object existence |
| Automatic storage duration | Usually ordinary locals | Returning a pointer to a local object |
| Static storage duration | Exists for the entire program execution | Assuming shared writes are automatically safe |
| Allocated storage | Memory obtained via malloc and released by free | Leaks, double free, use after free |
| Ownership | Who is responsible for a resource | Two parts of software both freeing the same object |
| Alignment | Address restrictions for a type | Treating arbitrary byte buffers as aligned structs |

```mermaid
flowchart TB
  A["Executable image"] --> B["Text and read-only data"]
  A --> C["Initialized data and BSS"]
  D["Runtime allocations"] --> E["Heap where supported"]
  D --> F["Stack and call frames"]
  classDef memoryArea fill:#E2E8F0,stroke:#475569,color:#152535;
  class B,C,E,F memoryArea;
```

A linker script arranges sections according to a target memory map. Stack direction and physical placement vary; a compiler may keep local objects in registers or optimize them away. On an MCU, initialized data is commonly copied into RAM and BSS zeroed during startup, while code may execute from Flash. Verify the actual linker map and startup implementation.

**Worked memory budget.** A 10-entry uint16_t buffer occupies 20 bytes of payload. Two size_t fields, a running sum, padding, and other metadata add overhead. Use sizeof on the actual struct and the target linker map; do not blindly add fields without considering alignment. On a tiny MCU, bound stack use and avoid uncontrolled allocation. A fixed buffer is not automatically thread-safe.

### Practice: find the lifetime bug

```c
/* Incorrect example: do not dereference the return value. */
int *bad_pointer(void) {
    int sample = 72;
    return &sample;
}
```

The lifetime of the automatic object ends when the function returns. Return its value, let the caller supply storage, or deliberately manage the lifetime of a resource. A static local object has different lifetime but introduces shared mutable state and reentrancy concerns.

### Safe array moves: elements, bytes, aliases and bounds

A common firmware task is to compact a partly consumed receive buffer or shift samples within a caller-owned array. Two ranges may overlap: different pointer expressions can refer to some of the same objects (**aliasing**). A loop that copies forward is not always correct. Use a defined interface, validate the range, and then choose the correct copying operation.

| Expression | Units / meaning |
| --- | --- |
| `capacity` | Number of live elements supplied by the caller |
| `src`, `dst` | Source and destination element indices |
| `count` | Number of elements to copy, not bytes |
| `sizeof *samples` | Size of one element in C bytes |
| `samples + src` | Pointer to the source element |
| `count * sizeof *samples` | Byte count passed to a C memory-copy function |

The **owner** supplies the valid writable array and its true capacity. The function borrows that storage only during the call; it does not allocate, free, or retain a pointer. Even rigorous validation of integers cannot prove that a non-null pointer refers to a live array of the claimed size. Do not pass a dangling pointer, uninitialized pointer, or fabricated capacity.

Use `memcpy` only when the copied source and destination ranges do not overlap. `memmove` permits overlap, behaving as though the original bytes were preserved before writing the destination. That guarantee describes the result, not necessarily a real temporary heap allocation. Both functions use byte counts, not element counts; both require valid ranges and appropriate pointers. See [WG14 N1570 C11 draft §7.24.1 and §7.24.2](https://www.open-std.org/jtc1/sc22/wg14/www/docs/n1570.pdf). The following program is built as C17.

**Trace — shift three elements one position right.** Initial array: [10,20,30,40,50], source index 0, destination index 1, count 3.

| Step | Incorrect forward loop | Correct overlapping move |
| --- | --- | --- |
| Before | 10,20,30,40,50 | 10,20,30,40,50 |
| Write 0 → 1 | 10,10,30,40,50 | Original source values: 10,20,30 |
| Write 1 → 2 | 10,10,10,40,50 | Destination receives those original values |
| Final | 10,10,10,10,50 | 10,10,20,30,50 |

Observe why `src + count <= capacity` alone is unsafe for unchecked unsigned inputs: the addition can wrap and become small. First reject `src > capacity` and `dst > capacity`; only then check `count <= capacity - src` and `count <= capacity - dst`. Also avoid overflow when converting element counts to bytes. C's short-circuit evaluation of `||` ensures the subtractions are evaluated after the preceding guards succeed. This contract rejects a null pointer even on an empty move, and permits a zero-count no-op at an index equal to capacity.

**Worked example C3a — overlap-safe move and an independent reference check.** Use the original array as an oracle rather than copying from the partially changed array. The tests cover every small index/count combination, and four extreme cases. No hardware reads or writes are attempted.

```c
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>

/* Caller owns capacity live uint16_t elements starting at samples.
 * All indices and count are in elements, not bytes.
 * Return false without writes on invalid arguments.
 */
static bool move_samples(uint16_t *samples, size_t capacity,
                         size_t dst, size_t src, size_t count) {
    if (samples == NULL || capacity > SIZE_MAX / sizeof *samples ||
        src > capacity || dst > capacity ||
        count > capacity - src || count > capacity - dst) {
        return false;
    }
    if (count == 0) {
        return true;  /* No dereference, even at the one-past index. */
    }
    memmove(samples + dst, samples + src, count * sizeof *samples);
    return true;
}

int main(void) {
    const uint16_t original[] = {10, 20, 30, 40, 50};
    const size_t cap = sizeof original / sizeof original[0];
    size_t checked = 0;

    /* Exhaust all small index/count combinations, including invalid ones. */
    for (size_t src = 0; src <= cap + 1; ++src) {
        for (size_t dst = 0; dst <= cap + 1; ++dst) {
            for (size_t count = 0; count <= cap + 1; ++count) {
                uint16_t actual[5];
                uint16_t expected[5];
                for (size_t i = 0; i < cap; ++i) {
                    actual[i] = original[i];
                    expected[i] = original[i];
                }
                /* Small, bounded inputs: these oracle additions cannot wrap. */
                const bool valid = src <= cap && dst <= cap &&
                                   src + count <= cap && dst + count <= cap;
                if (valid) {
                    for (size_t i = 0; i < count; ++i) {
                        expected[dst + i] = original[src + i];
                    }
                }
                if (move_samples(actual, cap, dst, src, count) != valid) {
                    fputs("FAIL: status mismatch\n", stderr);
                    return 1;
                }
                for (size_t i = 0; i < cap; ++i) {
                    if (actual[i] != expected[i]) {
                        fputs("FAIL: contents mismatch\n", stderr);
                        return 1;
                    }
                }
                ++checked;
            }
        }
    }

    uint16_t actual[] = {10, 20, 30, 40, 50};
    if (move_samples(actual, cap, 0, SIZE_MAX, 1) ||
        move_samples(actual, cap, SIZE_MAX, 0, 1) ||
        move_samples(actual, cap, 1, 1, SIZE_MAX) ||
        move_samples(NULL, 0, 0, 0, 0)) {
        fputs("FAIL: invalid argument accepted\n", stderr);
        return 1;
    }
    for (size_t i = 0; i < cap; ++i) {
        if (actual[i] != original[i]) {
            fputs("FAIL: invalid operation modified data\n", stderr);
            return 1;
        }
    }
    printf("PASS: %zu small moves and 4 extreme cases\n", checked);
    return 0;
}
```

Expected output: `PASS: 343 small moves and 4 extreme cases`. Compile with the C17 flags in Chapter 3. Checks remain active in optimized builds with `-DNDEBUG`, because they do not rely on the `assert` macro. The exhaustive test uses additions only for deliberately small bounded test values, while the production-style argument checks use subtraction; this keeps the reference independent from the implementation logic. The extreme cases check that the operation returns failure and preserves the original array. This is a sequential memory model: actual shared DMA/ISR buffers require a separate ownership and synchronization design.

**Independent practice (do not copy the answer first):**

1. Hand-trace `move_samples(x, 5, 0, 1, 3)` from [10,20,30,40,50]. Compare the array and the function's result after running. Expected: [20,30,40,40,50].
2. Predict whether source index 5 with count 0 succeeds, and source index 5 with count 1 fails. Explain why neither case should dereference a one-past pointer.
3. In your own test copy only, replace the move with a forward loop. Identify a case that fails the reference test and restore the overlap-safe operation. To extend the lab, implement a distinct backward/forward algorithm without `memmove`, and compare it against this reference over the same ranges. Do not call `memcpy` on overlapping ranges as an experiment, because its behavior there is undefined.
4. Build a mock UART receive-buffer compaction module with independent tests for zero consumed bytes, all consumed bytes, invalid consumed count and a full buffer. Specify the invariant relating used length and capacity; decide which layer owns the receive buffer. Keep this separate from a rolling-statistics ring buffer, where copying all samples on each insertion is unnecessary. Explain the execution cost and target synchronization limits.

**Competency check:** distinguish pointer and element, explain byte count vs capacity, demonstrate the overlap bug, defend why the arithmetic guards precede pointer formation, and show unchanged data after rejected input.

## 7. Structured data, bit operations and contracts

A struct groups related data. An enum names status values. Do not serialize a struct simply by copying its raw memory across a communication link: padding, alignment, byte order, and ABI can vary.

```c
#include <stdint.h>

enum sensor_status { SENSOR_OK, SENSOR_EMPTY, SENSOR_BAD_INPUT };
struct sample {
    uint32_t sequence;
    uint16_t reading;
};
```

Use a protocol-defined representation. To decode two little-endian octets 0x34 and 0x12, the value is 0x1234 = 4660. Check length before reading.

```c
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

static bool decode_u16_le(const uint8_t *data, size_t n, uint16_t *out) {
    if (data == NULL || out == NULL || n < 2u) {
        return false;
    }
    *out = (uint16_t)((uint16_t)data[0] | ((uint16_t)data[1] << 8));
    return true;
}
```

### Bit masks

Suppose an ordinary RAM variable contains 0x05 (0101). To set bit 1, OR with 1u << 1 and obtain 0x07. To clear bit 0, AND with the complement of 1u and obtain 0x06 if starting from 0x07, or 0x04 if starting from 0x05. For a register of an explicit width, use masks appropriate to that width.

| Operation | Example on ordinary unsigned RAM | Meaning |
| --- | --- | --- |
| Set | flags |= mask; | Set selected bits |
| Clear | flags &= ~mask; | Clear selected bits |
| Toggle | flags ^= mask; | Invert selected bits |
| Test | (flags & mask) != 0u | Is any selected bit set? |

> [!CAUTION]
> Memory-mapped registers can have side effects. A write-one-to-clear (W1C) register may require writing a mask rather than read-modify-write. Some registers clear on read. Read the device manual. volatile alone does not provide atomicity, mutual exclusion, or the hardware memory barriers a platform may require.

### Worked example C3a — extracting and replacing a packed field

A **bit field** in a specified binary format occupies several adjacent bits of a word. It may encode a small number, not just true or false. Imagine an ordinary eight-bit software configuration byte with bit 7 reserved, bit 6 enabling sample display, bits 5–3 holding a mode number, and bits 2–0 holding other settings. Here the layout is defined by our exercise, not by the compiler's C struct bit-field layout or an actual device register.

| Bit index | 7 | 6 | 5 | 4 | 3 | 2 | 1 | 0 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Original 0xB5 | 1 | 0 | 1 | 1 | 0 | 1 | 0 | 1 |
| Field mask 0x38 | 0 | 0 | 1 | 1 | 1 | 0 | 0 | 0 |
| Replacement 0x95 | 1 | 0 | 0 | 1 | 0 | 1 | 0 | 1 |

The mode's **width** is three bits and its **offset** (least significant bit position) is 3. Its unshifted value can range from 0 through 7. To read it, mask and shift: (0xB5 & 0x38) >> 3 = 6. To replace it with mode 2, first clear **only** the mode bits (0xB5 & 0xC7 = 0x85), shift 2 into position (2 << 3 = 0x10), and combine (0x85 | 0x10 = 0x95). All other bits are preserved. Just OR-ing the shifted new value into the original byte would leave 0xB5 unchanged, incorrectly retaining mode 6. OR can set bits, but it cannot reset an old 1 to a new 0.

A three-bit field physically holds numbers 0–7; a protocol can still forbid some of those values. If only modes 0–4 are defined, reject 5–7 as unsupported even though their encodings fit. In a validation API, an excessive field value such as 8 must not be silently truncated to zero. Test both representability and the separate application rule before mutation.

**Generalize to a 32-bit ordinary RAM word.** On a C17 implementation providing uint32_t, accept only a nonnegative offset p<32 and width w between 1 and 32−p, after validating any signed inputs before converting to an unsigned type. Validate p before subtracting it from 32; avoid checking p+w alone in a type where that sum may overflow. Let low be UINT32_MAX if w=32, otherwise (UINT32_C(1) << w) − 1. Only evaluate the selected case: do not shift a 32-bit operand by 32. Form mask by shifting low left by p. The valid range check ensures the mask fits the word. A high bit at p=31, w=1 is legal; p=31, w=2 is not.

- Extract: (word & mask) >> p.
- Replace: require value ≤ low, then combine (word & (UINT32_MAX ^ mask)) with (value << p) using bitwise OR. Use appropriately sized nonnegative operands (e.g. uint32_t for the field value and word), not narrow signed values. The XOR here computes the complement within the 32-bit word, without accidentally introducing unrelated bits from a wider type.
- Publish the result only on success: for an output-pointer API, check the pointer and all descriptor/value constraints first, and preserve the caller's valid object on failure. A non-NULL pointer is not proof that it is valid writable storage.

C applies integer promotions before shifts; the left operand's promoted type matters, not just the assignment target. On a common target with 32-bit int, shifting signed 1 left by 31 cannot represent the positive result in int, and shifting by 32 is invalid even with an unsigned 32-bit operand. Assigning into uint32_t after either problematic expression does not repair it. See [WG14 N1570 §§6.3.1.1, 6.5.7, 6.5.10–12](https://www.open-std.org/jtc1/sc22/wg14/www/docs/n1570.pdf) for promotions, shifts and bitwise operations, and [SEI CERT C INT34-C](https://wiki.sei.cmu.edu/confluence/spaces/flyingpdf/pdfpageexport.action?pageId=87152418) for defensive shift bounds. For a different word format, rederive the bounds rather than assuming that every int has 32 bits.

**Independent practice:** Starting with 0xB5, replace mode 6 with 1, then attempt mode 8. Predict both resulting bytes and success statuses. Implement the fixed-field operations first; then implement the general descriptor with status and unchanged output on failure. Compare the result against an independent bit-by-bit reference, choosing each bit from either the original word or the new value. Include all-zero/all-one words, offset 0/31, width 0/1/32, out-of-range offset or width, maximum value, one above maximum, and unsupported modes. Check both extraction of the inserted value and preservation of every bit outside the field; deliberately use OR without clearing and truncate on invalid input to prove the tests can detect those mistakes.

<details><summary>Check your prediction</summary>

Mode 1 produces 0x8D (0x85 | 0x08) with success. Mode 8 is rejected, leaving 0x8D unchanged. A full-width field has mask 0xFFFFFFFF and valid offset 0. Its maximum uint32_t value is legal; if your input type is wider, reject 4294967296 before narrowing. Never treat a zero-width or out-of-bounds descriptor as a successful update.

</details>

**Transfer to firmware:** bit numbering within an integer is not byte order on a wire. Define both the field layout and serialized octet order explicitly; C struct bit-field allocation order and padding are implementation-defined or otherwise not portable as a wire layout (N1570 §6.7.2.1). This exercise modifies ordinary RAM only. Do not reuse a read-modify-write formula blindly for write-one-to-clear, read-sensitive, or shared peripheral registers. Check the actual manual and ownership/atomicity rules first.

### Document a function's responsibilities

| Contract component | Question |
| --- | --- |
| Input | Is NULL allowed? Is length valid? Are units specified? |
| Success | What result/status is returned? Which outputs are written? |
| Failure | Is output preserved, cleared, or partially written? |
| Ownership | Does the caller or callee own each object? |
| Execution | Can it block? What is the upper bound of work? |
| Concurrency | Can multiple tasks or an ISR call it safely? |

For a sample accumulator, a correct precondition might require 1 ≤ count ≤ capacity ≤ 32 and at least count readable objects. If the requirement includes invalid user input, return an explicit failure state rather than making callers invoke undefined behavior.

## 8. Test a sensor statistics module

Follow the [host statistics lab](ESE_Core/examples/host_stats_lab.c). It is a teaching reference, not a personal portfolio achievement. Write your own implementation, compare behavior, and record the differences.

```sh
cc -std=c17 -Wall -Wextra -Wpedantic -Wconversion -Werror -g -O0 ESE_Core/examples/host_stats_lab.c -o /tmp/host_stats_lab
/tmp/host_stats_lab
```

Expected: PASS: normal, single, empty, bounds, null and maximum-value cases.

| Case | Inputs | Expected |
| --- | --- | --- |
| Normal | 100,104,98,103 | sum 405, min 98, max 104, mean 101.25 |
| Single | 100 | All statistics 100 |
| Empty | count 0 | Failure (no mean) |
| Too many | count 5 / capacity 4 | Failure, output unchanged |
| NULL | Missing pointer | Failure |
| Maximum | 32 × 65535 | Sum 2,097,120 |

An assertion is useful for assumptions and invariants, but an expression inside assert may not execute when NDEBUG is defined. Do not place necessary test operations only inside assert and then report success unconditionally. A test program should always evaluate its check, emit failure information and return a nonzero status on a mismatch. Test the release build too.

### A reusable workflow

```mermaid
flowchart LR
  A["Write requirement"] --> B["Predict normal and error cases"]
  B --> C["Write executable tests"]
  C --> D["Implement"]
  D --> E["Run and inspect"]
  E -->|Failure| D
  E -->|Success| F["Record results"]
  classDef reviewStage fill:#DBEAFE,stroke:#2563EB,color:#10223D;
  classDef resultStage fill:#DCFCE7,stroke:#15803D,color:#143B24;
  class A,B,C reviewStage;
  class F resultStage;
```

For arithmetic, choose test values with clear expected results. Exact floating equality is reasonable for small exactly representable values such as 101.25. For approximate algorithms, define a justified absolute and/or relative tolerance. Avoid declaring success merely because no output appeared.

**Exercise:** Independently implement a count validator and statistics function. Add normal, zero, negative, maximum, over-capacity, and invalid pointer cases as appropriate to the API. Describe how you establish that a failing call does not alter a previously valid output. Add one deliberately incorrect expected value; confirm the test runner returns failure, then restore the real expectation.

### Why the starting value matters in tests

For a function that returns a status and writes through an output pointer, test **both observable results**: the return value and the final contents of the output object. Consider a different fictional heart-rate parser with the contract that a complete decimal input in [1, 250] returns 1 and writes the value, while an invalid input returns 0 and leaves the output unchanged. This interval is a software exercise rule, not a physiological or medical standard.

| Input string | Initial output | Expected status | Expected final output |
| --- | ---: | ---: | ---: |
| `"78"` | 50 | 1 | 78 |
| `"78"` | 78 | 1 | 78 |
| `"abc"` | 50 | 0 | 50 |
| `"abc"` | −7 | 0 | −7 |
| `"0"` | 50 | 0 | 50 |
| `"1"` | 50 | 1 | 1 |
| `"250"` | 50 | 1 | 250 |
| `"251"` | 50 | 0 | 50 |

The second row by itself could pass a broken implementation that returns success but never writes through the pointer. The third row by itself could pass a broken failure path that always writes 50. The first and fourth rows expose those respective defects. Initializing a test output to a distinct, known value is sometimes called using a **sentinel value**. It does not need to be a legal measurement; it must be a valid object value. Checking the final value establishes observable preservation at the call boundary; it cannot establish that no transient write ever happened.

As more cases accumulate, use **table-driven testing**: define a record with input, initial output, expected status and expected output, then iterate over an array of those records. For every row, create/reset the output object to the specified value, call the parser once, compare both outcomes, and include the case ID in any failure report. Separate the setup, call and checks (often called **Arrange, Act, Assert**). Keep the expected results hand-derived from the contract; computing them using the parser under test would not provide an independent oracle.

Include boundary values, no digits, extra characters, empty input, an integer string exceeding the platform's LONG_MAX, a NULL input, and a separately tested NULL output pointer if those cases are covered by the public contract. Use the actual parser's policy for optional signs, spaces and final newline. In this narrow positive range, a conversion exceeding LONG_MAX can also be rejected by the application's range check; a black-box failure on that input does not prove that the internal errno-check branch executed. See [C committee draft N1570, 7.22.1.4](https://www.open-std.org/jtc1/sc22/wg14/www/docs/n1570.pdf) for the conversion contract.

**Test your test:** a definition of a test function alone does not execute it. Call it from the test executable's entry point and make sure the intended test executable is registered and run. Track the number of cases actually run (not merely the number written) and test a deliberate incorrect expectation in a practice copy; the runner must report failure. Restore the correct expectation before committing. Ordinary C assert may be disabled by NDEBUG; a test runner's failure checks must remain active, including in release builds. See N1570 7.2 and [CMake 3.29 add_test](https://cmake.org/cmake/help/v3.29/command/add_test.html) for normal exit status behavior. A green test result is evidence only for tests that really ran.

## 9. Debugging and toolchain diagnosis

| Operation | What to observe |
| --- | --- |
| Breakpoint | Pause near a selected source location |
| Step over | Execute a line without normally entering a called function |
| Step into | Enter the called function |
| Step out | Continue until the current function returns |
| Continue | Resume until a breakpoint, event or termination |
| Variables / watch | Inspect values in the current stack frame |
| Backtrace | Inspect the chain of calls |

Use CLion's Debug action. With a binary built with debug symbols, an LLDB example is:

```text
lldb /tmp/host_stats_lab
(lldb) breakpoint set --name compute_stats
(lldb) run
(lldb) frame variable count capacity
(lldb) next
(lldb) continue
(lldb) quit
```

The prompt (lldb) is not part of the command. Debugger versions and OS permissions affect launch. If the IDE crashes but the executable runs, establish whether system LLDB works, inspect the compiler/SDK version and IDE toolchain, and rebuild the cache after changes. Do not rewrite correct C code solely because a debugging tool is broken.

```sh
cc -std=c17 -Wall -Wextra -g -O1 -fsanitize=address,undefined -fno-omit-frame-pointer ESE_Core/examples/host_stats_lab.c -o /tmp/host_stats_san
/tmp/host_stats_san
```

AddressSanitizer and UndefinedBehaviorSanitizer inspect supported classes of errors reached in a particular execution. They do not prove absence of bugs, and MCU toolchains may not offer the same features. Test the unoptimized and optimized build. Race detection requires additional techniques, and sanitizer results are not target timing measurements.

### Debugging case study

The program prints an implausible average. Check in this order:

1. Reproduce with a short known dataset.
2. Confirm all parse and length checks.
3. Pause before the loop; inspect count and capacity.
4. Step through each iteration; compare i and sum with a paper trace.
5. Inspect the types and denominator before division.
6. Fix the first demonstrated cause, not every suspicious line.
7. Add a test that would have failed before the repair.

When debugging a board, a host-side test isolates calculation errors from peripheral and electrical errors. It cannot establish SPI signal integrity, interrupt latency, or real battery life.

## 10. Modular C, CMake and Git

A maintainable project separates application logic, platform access and tests. Do not split files just to look sophisticated. Split when responsibilities become distinct.

```text
sensor-project/
  CMakeLists.txt
  README.md
  .gitignore
  include/stats.h
  src/stats.c
  src/main.c
  tests/test_stats.c
```

The header contains declarations, types and contracts. A source file provides definitions. The application entry point chooses the flow. The test entry point provides independent checks.

```cmake
cmake_minimum_required(VERSION 3.16)
project(sensor_project C)
set(CMAKE_C_STANDARD 17)
set(CMAKE_C_STANDARD_REQUIRED ON)
set(CMAKE_C_EXTENSIONS OFF)
add_library(stats src/stats.c)
target_include_directories(stats PUBLIC include)
add_executable(sensor src/main.c)
target_link_libraries(sensor PRIVATE stats)
enable_testing()
add_executable(test_stats tests/test_stats.c)
target_link_libraries(test_stats PRIVATE stats)
add_test(NAME stats_unit COMMAND test_stats)
```

This is a template for your own files, not a claim that the repository contains that project. Build with:

```sh
cmake -S . -B build
cmake --build build
ctest --test-dir build --output-on-failure
```

Use different build directories for different build configurations. CLion profiles are an interface to this build process. Include guards prevent repeated header contents; do not define mutable global storage in every translation unit that includes a header. Use static for file-local functions when they are not part of the public interface.

### A small linker lab: declaration, definition and shared state

When CLion reports an undefined reference or duplicate symbol, rewriting the loop may not fix the problem. A **translation unit** is the C source file after preprocessing, including the headers it incorporates. The compiler can compile each unit independently; the linker subsequently resolves references among the resulting object files. An include guard only prevents repeated header text in one unit. It does not prevent a different source file from including the same header. See the [C11 committee draft N1570](https://open-std.org/jtc1/sc22/wg14/www/docs/n1570.pdf), sections 6.2.2 and 6.9, for linkage and definitions (these concepts also apply to C17), and [GCC overall options](https://gcc.gnu.org/onlinedocs/gcc/Overall-Options.html) for the build stages.

Create these three files in an empty practice directory, not in your existing sensor project. A declaration specifies a name and type; a definition provides storage for an object or a body for a function. An object with **external linkage** may be named from several translation units. An object declared `static` at file scope has **internal linkage**, meaning that name denotes an object in its own translation unit.

**counter.h** (public declarations)

```c
#ifndef COUNTER_H
#define COUNTER_H

extern unsigned sample_count;
void record_sample(void);

#endif
```

**counter.c** (one definition of the shared object, one function body)

```c
#include "counter.h"

unsigned sample_count = 0;

void record_sample(void)
{
    ++sample_count;
}
```

**main.c** (caller and a minimal test)

```c
#include "counter.h"
#include "counter.h"  /* Deliberately include twice. */
#include <stdio.h>

int main(void)
{
    record_sample();
    printf("%u\n", sample_count);
    return sample_count == 1u ? 0 : 1;
}
```

Build separately and then link; run from the practice directory. These commands use GCC/Clang-style options; the specific diagnostic wording differs between toolchains.

```sh
cc -std=c17 -Wall -Wextra -Wpedantic -Wconversion -Werror -fno-common -c counter.c -o counter.o
cc -std=c17 -Wall -Wextra -Wpedantic -Wconversion -Werror -fno-common -c main.c -o main.o
cc main.o counter.o -o demo
./demo
```

Expected output: 1, exit status 0. The count is initially zero; `record_sample()` changes the same object that `main()` reads. This tiny single-threaded exercise demonstrates linkage, not a recommended lifetime counter for long-running firmware.

| Change (undertake one variant at a time in a copy) | Expected result | Why |
| --- | --- | --- |
| Link only main.o | Link failure | The declarations do not supply the missing function/object |
| Keep extern in the header but delete the object definition in counter.c | Link failure | Both source files compile, but storage has no matching definition |
| Replace extern declaration with unsigned sample_count = 0; in the header; remove the definition in counter.c | Multiple-definition link failure on the tested toolchain | Each source file now defines the same externally linked name |
| Use unsigned sample_count; in the header instead; keep the definition removed from counter.c | Multiple-definition link failure with -fno-common | A file-scope tentative definition is not merely an extern declaration |
| Use static unsigned sample_count = 0; in the header instead; keep the definition removed from counter.c | Builds, prints 0, exit status 1 | Each translation unit has its own independent count |

The last case is a particularly important trap. The counter in counter.c becomes 1, while the counter in main.c stays 0. Adding a header guard to the static version does not make the two objects into one. Legacy compilers may coalesce certain tentative definitions; that is not a portable solution. GCC 10 changed its default to -fno-common specifically to expose these mistakes ([GCC 10 porting guide](https://gcc.gnu.org/gcc-10/porting_to.html)). Also note that `extern unsigned sample_count = 0;` at file scope is a definition because of its initializer; extern by itself is not a universal synonym for declaration-only.

**Independent improvement:** The lab exposes a mutable global solely to make linkage observable. A preferable module hides a single state object using file-scope static in counter.c; replace the public object declaration with an accessor function that returns the count without allowing the caller to assign it. Verify the same behavior through the accessor. If two independent sensors must have independent counts, move the state into a struct and pass a pointer to the chosen instance. Add tests alternating two instances to prove isolation. For an ISR or multiple threads, separately design safe ownership and synchronization; internal linkage provides no concurrency guarantee.

In your CLion/CMake project, list the implementation in a library or executable target and link dependencies explicitly with target_link_libraries. Including a header provides the declarations, not the implementation. Avoid including a .c file as a shortcut. Predict which steps will succeed in each variant, inspect the exact build command and error, and distinguish a compiler error, a linker error and a failing runtime test. The three-file shared version was checked in host GCC 14.2 debug, optimized and UBSan builds; the missing/duplicated definitions and split-state variants failed as predicted. This is not a target linker-script or hardware test.

### Git and reproducibility

```mermaid
flowchart LR
  A["Working tree"] -->|git add| B["Staged changes"]
  B -->|git commit| C["Local repository"]
  C -->|git push| D["Remote repository"]
  classDef versionStage fill:#DCFCE7,stroke:#15803D,color:#143B24;
  class A,B,C versionStage;
```

Run git status, git diff, stage specific files, inspect git diff --cached, commit, and review git log --oneline. An example commit message is "Add sample count boundary tests". A local commit is not a remote backup, and pushing a public repository publishes the selected files and history.

Ignore generated build folders, IDE-specific artifacts when appropriate, and credentials. Never commit private device identifiers, raw personal data, keys, or tokens. Review your commit identity before publishing, using a GitHub noreply address if desired. If a secret is committed, removing its current file is not enough; rotate/revoke the secret.

Portfolio README checklist: problem, constraints, architecture, reproducible build, test commands, actual outcomes, screenshots or diagrams where helpful, and clear limitations. A good comment explains a reason or precondition rather than restating an obvious operation.

### From host library to firmware library

Define a small portable interface: acquire_sample, process_sample, report_result. On a laptop, the acquisition adapter reads synthetic values. On a board, it calls the real driver. This isolates calculations and unit tests from hardware dependencies. Dependency inversion does not require an elaborate object framework; passing a function or using a simple platform boundary may be enough.

## 11. Modern C++ for embedded development

Learn C memory and numeric behavior first. C++ is a separate language with stronger abstraction and resource-management facilities. It is widely used for host tools and larger firmware, but support for features depends on the target toolchain.

| C technique | C++17 alternative |
| --- | --- |
| struct and functions | struct/class with associated operations |
| Manually acquire/release | RAII: lifetime-managed resources |
| Raw array with explicit length | std::array for fixed-size data |
| Explicit dynamic allocation | std::vector or smart pointers where suitable |
| Status enum | enum class; std::optional when it matches the contract |
| Repeated type-specific functions | Templates with compile-time type checking |

```cpp
#include <array>
#include <cstdint>
#include <iostream>

int main() {
    const std::array<std::uint16_t, 4> samples{100, 104, 98, 103};
    std::uint32_t sum = 0;
    for (auto value : samples) {
        sum += value;
    }
    std::cout << "Average: "
              << static_cast<double>(sum) / samples.size() << '\n';
}
```

Expected average: 101.25. Compile with c++ -std=c++17 -Wall -Wextra -Wpedantic main.cpp -o demo_cpp. Use std::array when the number of elements is fixed at compile time; a vector can grow but may allocate and move storage.

RAII binds resource lifetime to object lifetime. For example, an object holding a lock releases it when its destructor runs. An explicit closing/completion operation may still be needed if the result of closing must be reported. C++ is not inherently slow, nor are all abstractions free: inspect generated code and measure on the actual target. Avoid assuming an MCU supports exceptions, RTTI, iostream or unbounded heap allocation.

### 11.1 Values, references, pointers and const correctness

C++ uses the same fundamental need for valid storage and object lifetime as C. A value parameter receives its own object (subject to the language's copy/move/elision rules); a reference parameter aliases an existing object. A reference is normally non-null and cannot be reseated, but it still must refer to an object whose lifetime has not ended. A pointer may represent absence with nullptr and can be reseated.

| Declaration | Contract |
| --- | --- |
| T value | Own a value; may copy or move at the call boundary |
| T& value | Borrow a mutable object for the call |
| const T& value | Borrow without mutating through this reference |
| T* value | Borrow a possibly absent mutable object, unless contract says otherwise |
| const T* value | Pointer to a value treated as read-only through this pointer |
| T* const value | Pointer itself cannot be reseated |

Prefer passing small arithmetic types by value, potentially large read-only objects by const reference, and a mutable reference when mutation is required. A reference-to-const does not guarantee that the underlying object is immutable or synchronized; another alias may modify it. A temporary bound to a local const reference can have its lifetime extended in specific contexts, but returning a reference to a local object is still invalid.

```cpp
#include <cstdint>
#include <cstdio>

void calibrate(std::int32_t& sample) {
    // This demonstration uses a known safe range.
    sample += 2;
}
std::int32_t corrected(std::int32_t sample) {
    return sample + 2;
}
int main() {
    std::int32_t reading = 8;
    const auto copy = corrected(reading);
    calibrate(reading);
    std::printf("%ld %ld\n", static_cast<long>(copy),
                static_cast<long>(reading));
}
```

Both printed values are 10, but only calibrate modifies reading itself. No general overflow guarantee is implied by the simplistic demonstration. A real calibration API needs specified input/output bounds and possibly saturation.

### 11.2 Classes, invariants and the rule of zero

A class can enforce its representation invariant by controlling modification through public member functions. A fixed-capacity batch should never have count greater than capacity, and reading beyond count should report absence even when allocated storage exists. Private storage helps prevent callers accidentally incrementing count independently.

A constructor establishes the initial state; a destructor ends object lifetime and releases owned resources. Default copy/move/destruction works well for objects that contain standard-library value types and resource handles. Prefer the rule of zero: let those members manage their own resources rather than hand-writing five special member functions. Do not blindly copy an object with raw owning handles, a hardware lock or an exclusive session.

Copying means creating an equivalent separate value according to the type's contract. Moving may transfer resources; std::move itself is a cast that allows move-aware overloads, not an operation that physically copies or moves by itself. A moved-from standard-library object is usually valid but in an unspecified state (unless its type specifies otherwise). Do not assume it is empty. Use the destination, or assign a fresh value to the source.

| Abstraction | Memory ownership | Target considerations |
| --- | --- | --- |
| std::array<T,N> | Fixed-size value storage | Capacity known at compile time; stack/static placement still matters |
| std::vector<T> | Allocating dynamic sequence | Growth may allocate and invalidate views; reserve is not resize |
| std::unique_ptr<T> | Exclusive owning pointer | Allocating is optional but typical creation uses heap; custom deleters possible |
| std::shared_ptr<T> | Reference-counted ownership | Counter/storage overhead; cycles; last release timing |
| std::optional<T> | Optional contained value | Distinguishes absence from valid numeric zero |
| std::span<T> (C++20) | Non-owning contiguous view | Does not extend lifetime or allocate elements |

For example, a vector of uint16_t with reserve(16) but no push_back still has size zero. Index 0 is not valid until an element exists. std::array<T,N> has N elements immediately. A non-owning view can dangle after a vector reallocates, a function returns its local array, or its owner is destroyed. std::span in C++20 carries length but its ordinary indexing still requires an in-range index. In C++17 use a project-approved view abstraction or explicit pointer/length pairs with checked construction and use.

#### 11.2.1 A borrowed sample buffer is not automatically permanent

In a growing sequence, **size** is the number of constructed elements and **capacity** is how many elements could fit before a further growth allocation is needed. **Invalidation** means a previously obtained pointer, reference or iterator can no longer be used as though it still refers to the same valid element. Invalidation is about the contract, not whether an old address still happens to contain familiar bytes.

Consider a `std::vector<std::uint16_t>` containing three heart-rate samples. For this synthetic trace, suppose its observed capacity is exactly four after successful initialization. Capacity growth policies are implementation-dependent; requesting `reserve(4)` does not promise that capacity will be exactly four.

| Operation (each succeeds) | Contents | Size | Capacity | Effect on borrowed element addresses |
| --- | --- | ---: | --- | --- |
| Start | [72, 75, 80] | 3 | 4 | Borrow p pointing to element 1 (75), and a three-element view |
| Append 90 | [72, 75, 80, 90] | 4 | 4 | Existing element references remain valid; the old end iterator is not the new end |
| Append 95 | [72, 75, 80, 90, 95] | 5 | at least 5 | Growth crosses old capacity: all earlier element pointers/references/iterators must be discarded |
| Erase element 0 | [75, 80, 90, 95] | 4 | unchanged | Element identity shifts; references and iterators at/after the erase are invalidated |
| Clear | [] | 0 | retained | No elements remain, regardless of reserved storage |

A view with its own length of three does not become a four-element view when a fourth value is appended. After the growth allocation, even accessing its first element is no longer permitted through the old pointer. Reacquire a pointer and current length only from the live owner, after modifications and before handing out a new view. Erasing elements is another way to invalidate borrows without increasing capacity. Treat an old pointer to an erased or shifted element as unusable for referring to the original sample.

**Why this matters for a sensor driver:** Imagine a mock asynchronous logger receives `data()` and a count, then reports completion later. If the producer clears, destroys or reallocates the vector before the logger has finished accessing it, the logger may read invalid storage. Merely calling `reserve()` first, or passing a read-only pointer, is not a lifetime guarantee.

One straightforward ownership contract for an asynchronous transfer uses a fixed-size buffer and this state discipline:

| State | Owner's permitted operation | Transition |
| --- | --- | --- |
| Free | Fill existing elements; prepare a transfer of a valid length | Submit successfully → In flight |
| In flight | Keep storage alive and do not mutate/recycle submitted data; reject another submit if no separate buffer is free | Confirmed completion → Free |
| Cancellation requested | Keep the same storage alive; do not treat timeout or a request to cancel as proof that the consumer has stopped | Confirmed stop/completion → Free |

If the submit call fails **without retaining the buffer**, the owner may remain Free. If a failure leaves ownership ambiguous, follow the interface's recovery contract until the consumer is known to have stopped. The fixed-size container prevents growth reallocations, not dangling references when the original storage's lifetime ends, racing access, incorrect lengths, or hardware cache-coherency problems. For a double-buffered design, track the state of each buffer independently. See [Computer Architecture](Computer_Architecture.md) for device-accessible memory and cache considerations.

**Independent practice:** suppose the observed capacity is 8 and size is 6. You hold a reference to element 2 and a view of six elements. Append two values, then append one more; explain which operation invalidates the reference and why the original view does not grow. Implement a mock logger that delays completion and rejects reuse while in flight. Test a failed submission, timeout followed by late completion, attempted clear/recycle before completion, and zero/maximum allowed transfer lengths. Avoid deliberately dereferencing invalid pointers as a test. Verify that the submitted data remains unchanged until the mock reports completion. For a real target this still requires the actual driver/RTOS synchronization contract, alignment/cache rules and measurements.

<details>
<summary>Check the trace</summary>

The first two successful appends increase size to eight without reallocation; the ninth element exceeds capacity, so the reference and old view can no longer be used. The original view describes six elements throughout the no-reallocation portion. Cancellation is a request, not a proof that storage is reusable. If your implementation returns a buffer to Free immediately on timeout, a later read by the mock consumer is a reproducible contract violation.

</details>

For exact C++17-era container requirements, read [WG21 N4659 §§26.3.11.3–26.3.11.5](https://www.open-std.org/jtc1/sc22/wg21/docs/papers/2017/n4659.pdf) (historical working draft, `vector.capacity`, `vector.data`, `vector.modifiers`). In particular, the accessible sequence is defined by size, not capacity; taking a pointer to allocated space does not construct objects there.

### 11.3 RAII and explicit error policy

Resource Acquisition Is Initialization binds acquire/release responsibilities to object lifetime. This is useful even in software that deliberately disables exceptions: normal returns, including early error returns, still destroy constructed automatic objects. A failing acquire must not be mistaken for ownership.

```mermaid
flowchart TD
    A["Enter scope and attempt acquisition"] --> B{"Acquired?"}
    B -->|No| C["Report failure; guard owns nothing"]
    B -->|Yes| D["Use resource"]
    D --> E{"Operation succeeded?"}
    E -->|No| F["Return error"]
    E -->|Yes| G["Return success"]
    F --> H["Guard destructor releases once"]
    G --> H
    C --> I["No release by this guard"]
```

The guard is not a mutex and does not automatically establish thread safety. It only encodes the resource's ownership contract. Destruction must not throw, and if a close operation has reportable errors, expose an explicit completion API in addition to best-effort cleanup. Avoid global initialization order dependencies and long blocking operations in destructors on constrained targets.

#### 11.3.1 Moving ownership is not copying a resource

An **owner** is responsible for cleanup; a **borrower** can use an object only while its lifetime and access contract permit it. On a host, a `std::unique_ptr<T>` from `<memory>` provides exclusive ownership of an object. The default deleter uses `delete` for a single object; a custom deleter can represent a different, compatible resource cleanup operation. Unlike copying an integer, copying an exclusive owner is disallowed. A move can transfer the cleanup responsibility without relocating the underlying object. The expression `std::move(A)` (from `<utility>`) only enables move-aware overloads; by itself it neither frees nor transfers a resource.

Suppose two existing unique pointers A and B own distinct mock objects numbered 1 and 2. Every new object receives a fresh identity. Assume ordinary, nonthrowing cleanup, no shared ownership, no concurrent access and successful creation. Track identities, not numerical addresses, because an allocator may reuse an address.

| Operation (in order) | A owns | B owns | Explicit handoff | Objects cleaned up so far |
| --- | ---: | ---: | ---: | --- |
| Start | 1 | 2 | — | none |
| `B = std::move(A)` | — | 1 | — | 2 |
| `A.reset()` | — | 1 | — | 2 |
| A acquires fresh object 3 | 3 | 1 | — | 2 |
| `raw = A.release()` | — | 1 | 3 | 2 |
| `B.reset(raw)`; discard the raw handoff variable | — | 3 | — | 2, 1 |
| `B.reset()` | — | — | — | 2, 1, 3 |

The move assignment disposes of B's previous object and makes A empty. Resetting an empty owner does nothing to a resource. In contrast, `release()` returns the pointer and removes automatic cleanup responsibility **without destroying the object**; the recipient must adopt it or perform the appropriate cleanup. In this table the raw handoff uses the same default deletion policy, and no other owner holds that pointer. Prefer direct moves to explicit raw handoffs. Never adopt `A.get()` into another owning pointer, or call `A.reset(A.get())`; an observation is not a transfer, and the latter can leave a stored pointer referring to a destroyed object. Merely checking that an address is non-null is not a lifetime check.

At an interface, choose a reference when the receiver only needs to use a live object, a pointer for a potentially absent borrowed object, and a by-value unique pointer when the receiver needs ownership. A unique pointer passed by reference can be reseated by the receiver; reserve this interface for a real change of ownership state. For a resource that is tied to a fixed address or an in-flight transfer, keep the guard nonmovable unless relocation of the **guard's responsibility** is explicitly safe. This is why the existing mock session in §11.5 deliberately forbids moving as well as copying.

**Independent host lab:** create a mock object that records its identity when destroyed. Reproduce the table in a small C++17 program, count each destruction exactly once, and try empty-owner reset, overwriting a nonempty destination, moving from an empty owner and normal scope exit. For a negative compile-only test, attempt to copy a unique pointer in a separate translation unit and expect compilation to fail. Do not execute double-delete/dangling-pointer examples. An address that still appears unchanged after cleanup does not prove validity. Use the actual compiler and sanitizers for your experiment; the table is a conceptual trace, not a target timing or allocation test.

Read [WG21 N4659 §23.11.1.2.1–5](https://www.open-std.org/jtc1/sc22/wg21/docs/papers/2017/n4659.pdf) (C++17-era working draft, `unique.ptr.single`) for constructors, cleanup, assignment and observers/modifiers, and §23.2.5 for `std::move`. For interface design, see [C++ Core Guidelines R.32–R.33](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines#Rr-uniqueptrparam). On a constrained MCU, the choice to permit allocation, use a fixed pool, or forbid movable handles is a target-specific engineering policy: verify the resource's lifetime, failure behavior, storage and execution-time budget instead of assuming that this host pattern is suitable.

### 11.4 Compile-time abstractions

A function template or class template is a family of definitions parameterized by types or values. The compiler instantiates the specializations used. A template class Batch<T,Capacity> can hold typed values with capacity known at compile time, and static_assert can reject zero capacity or unsupported element types. A constexpr function can be evaluated at compile time when called in a constant-expression context; merely labeling it constexpr does not guarantee that every call happens at compile time. enum class keeps enumerator names scoped and prevents many accidental integer conversions. [[nodiscard]] can warn that a returned status is ignored; callers still need a real error-handling path.

```cpp
#include <cstddef>
#include <cstdint>
enum class Status : std::uint8_t { ok, busy, invalid };
constexpr std::size_t bytes_for_u16(std::size_t count) {
    return count * sizeof(std::uint16_t);
}
static_assert(bytes_for_u16(16) == 16 * sizeof(std::uint16_t));
int main() {
    const Status result = Status::ok;
    return result == Status::ok ? 0 : 1;
}
```

The byte-count example intentionally uses a small compile-time count; for runtime counts, check multiplication against SIZE_MAX before computing the allocation size. Template code can increase flash due to multiple instantiations. Inspect the link map and measured resource use rather than treating all templates as free or expensive by definition.

#### 11.4.1 Typed time units and rounding at a timer boundary

A bare integer such as 100 may mean microseconds, milliseconds, or timer ticks. In C++17, `<chrono>` allows the unit to be part of a type. A `std::chrono::duration<Rep, Period>` stores a count using representation Rep and a compile-time rational tick period measured in seconds. For instance, `std::chrono::milliseconds{25}` describes 25 ms, while a hypothetical signed integral duration type `using Tick10 = std::chrono::duration<std::int64_t, std::ratio<1, 100>>;` describes units of 10 ms. The number returned by count() is in the object's own units, not automatically seconds or milliseconds. Use the typed duration at an API boundary so the caller cannot silently pass a bare count with the wrong scale.

A duration is an interval; a time_point is a position on a specific clock. Subtract two time points from the same clock to obtain elapsed time. In a host program, prefer steady_clock for elapsed measurements and system_clock for calendar timestamps; wall-clock corrections can disturb elapsed measurements. Even high_resolution_clock is not necessarily steady. See [WG21 N4659 (C++17-era draft), §§23.17.5–23.17.7](https://www.open-std.org/jtc1/sc22/wg21/docs/papers/2017/n4659.pdf). An MCU or RTOS port needs its own verified clock, wrap/reset policy and available library support.

| Conversion to signed 10 ms units (all values representable) | Result count | Nominal duration |
| --- | ---: | ---: |
| duration_cast of +25 ms | 2 | +20 ms |
| floor of +25 ms | 2 | +20 ms |
| ceil of +25 ms | 3 | +30 ms |
| duration_cast of −25 ms | −2 | −20 ms |
| floor of −25 ms | −3 | −30 ms |
| ceil of −25 ms | −2 | −20 ms |
| round of +25 ms (tie to even count) | 2 | +20 ms |

Integer conversion to coarser units by duration_cast truncates toward zero for the signed, representable arithmetic above; floor and ceil round toward negative and positive infinity respectively. These functions are not checked numeric conversions: the intermediate arithmetic and destination range must be safe. Even an implicit conversion to finer units may overflow a narrow representation. The standard's conversion algorithm uses a common arithmetic type, which can still have finite range. See N4659 §23.17.5.7 (`time.duration.cast`). Do not rely on arithmetic overflow or cast a too-large value and then test whether the resulting small number fits.

**A bounded firmware adaptor.** Suppose the caller supplies a signed integer millisecond duration, and a hypothetical interface accepts 0–255 whole 10 ms intervals. Its contract is to encode a nominal duration **at least** the request (not an elapsed-time guarantee) or return INVALID/RANGE without changing the output. Reject negative requests first. For a nonnegative value m in a sufficiently wide integer type, compute quotient q=m/10 and remainder r=m%10; n=q+(r!=0). Compare n with 255 before narrowing. This avoids the potential overflow of rounding by adding 9 to an input that may already be near its type maximum. In this simple case no scaled multiplication is needed before narrowing; for arbitrary rational period ratios, separately check multiplication and representability.

| Requested ms | Encoded count | Nominal interval or result |
| ---: | ---: | --- |
| −1 | unchanged | INVALID |
| 0 | 0 | 0 ms (allowed by this exercise only) |
| 1 | 1 | 10 ms |
| 20 | 2 | 20 ms |
| 25 | 3 | 30 ms |
| 2550 | 255 | 2550 ms |
| 2551 | unchanged | RANGE |

The opposite requirement, encoding an interval **no greater** than a 25 ms budget, permits at most two whole 10 ms units in this nominal model; rounding up would exceed the budget. If both bounds must equal 25 ms, this coarse interface cannot express it. Decide from the requirement, not from whichever rounding API is convenient. A real counter might interpret zero specially or require N−1 rather than N in a register; consult the actual hardware/OS contract before programming it.

**Phase matters:** in a separate idealized periodic tick model, events occur at 10,20,30,… ms. If a request arrives at 9 ms and the system counts three subsequent tick events, the third arrives at 30 ms, just 21 ms after the request. Thus a rounded nominal interval of three ticks does not alone guarantee a 25 ms elapsed delay for a tick-aligned API. A true relative timer may use a different start/compare rule. Check tick phase, scheduling delay, clock tolerance, timeout semantics, counter rollover and whether the target clock advances through sleep; distinguish an earliest permitted time from a latest permissible deadline. See also [Real-Time Embedded Systems](ESE_Core/02_Real_Time_Embedded_Systems.md).

**Independent practice:** calculate the range and rounding for 7 ms ticks, a maximum count of 31, and requested delays 0,1,7,8,217,218 ms. Implement the checked adaptor in C++17 with a typed input duration and explicit status; keep a sentinel output unchanged on rejected values. Compare with a simple wider-arithmetic oracle on a small exhaustive domain, test the largest and smallest input representation values without overflowing, and deliberately substitute truncation or narrow before range checking. Test signed negative floor/ceil separately in a safe domain. For a host clock exercise, compare elapsed time using steady_clock and report the units; the host clock cannot prove MCU timer precision or deadlines. Use the real compiler and board/timer tests before claiming firmware timing or hardware support.

<details><summary>Check your 7 ms results</summary>

The first five requests encode counts 0, 1, 1, 2 and 31 respectively. The 218 ms request needs 32 intervals, so reject it without mutating the output. The highest accepted input is 217 ms. The nominal rounding error for accepted nonnegative requests is between zero and six milliseconds inclusive; this is not a measured timing error.

</details>

### 11.5 Checked host example: bounded staging and exclusive resource lifetime

[modern_cpp.cpp](ESE_Core/examples/modern_cpp.cpp) is a standalone C++17 laboratory. It contains a small fixed-capacity batch that rejects overflow rather than overwriting, returns optional values, and keeps size private. A separate mock-session guard acquires a resource, releases it on both success and early failure, and does not release a resource it could not acquire. It deliberately deletes copy/move operations for the exclusive guard.

```sh
c++ -std=c++17 -Wall -Wextra -Wpedantic -Wconversion -Werror -O0 -g ESE_Core/examples/modern_cpp.cpp -o /tmp/modern_cpp
/tmp/modern_cpp
c++ -std=c++17 -Wall -Wextra -Wpedantic -Wconversion -Werror -O2 -DNDEBUG ESE_Core/examples/modern_cpp.cpp -o /tmp/modern_cpp
/tmp/modern_cpp
```

The checks run even with NDEBUG. Builds and executions previously passed GCC 14.2 debug, optimized and optimized with -fno-exceptions -fno-rtti. The latter two flags are compiler-specific and illustrative, not a universal embedded C++ configuration. No real bus operation, ISR, timing, or target allocation measurement was performed. The mock is single-threaded. Clearing a batch resets its logical length and does not securely erase the stored bytes.

### 11.6 C++ integration and practical trade-offs

C libraries can be called from C++ using the declarations in their headers, commonly guarded by extern "C" when compiled as C++. This specifies language linkage; it does not make arbitrary C++ object layout safe for transmission or interoperable with C. Do not pass STL objects across an ABI boundary without a defined toolchain/ABI contract. For a binary protocol, serialize fields explicitly rather than transmitting raw object representation with padding and machine-dependent ordering.

Virtual dispatch provides runtime polymorphism; templates provide compile-time polymorphism. A virtual member call may be indirect, and virtual objects may have extra per-object storage. Exact code size, object layout, timing and devirtualization depend on the implementation. A template can reduce runtime dispatch but produce larger code through specializations. For single-purpose firmware, start with simple static composition; introduce abstraction when it improves testability or genuinely represents a variable implementation.

A target policy might permit bounded allocation only during initialization, prohibit exceptions, and require status codes at driver boundaries. Other targets allow these features. Neither policy follows automatically from choosing C++. Write down your intended restrictions, compile using the actual cross-toolchain, inspect size/map output, and measure worst-case execution and stack use. A host test cannot establish any of those target results.

**Exercises:** (1) trace what occurs when a third append fills a three-element batch and a fourth is attempted; size remains three and the fourth is rejected. (2) Explain why optional<uint16_t> distinguishes missing from the valid value zero. (3) Trace an early return with the mock guard: one acquisition and one release. (4) Why delete guard copy? Copying an exclusive owner could release the same resource twice. (5) Design a separately tested interface for a read-only sample view; write a test for an empty view and document caller lifetime obligations.

Further reading: [ISO C++ Core Guidelines](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines) for resource management, interfaces and ownership; [WG21 C++ working draft N4971](https://www.open-std.org/jtc1/sc22/wg21/docs/papers/2023/n4971.pdf) for the language/library specification vocabulary. The latter is a historical working draft, not a substitute for your exact target compiler's supported standard.

## 12. Rolling statistics and firmware interfaces

A fixed array stores a finite number of samples. A rolling window retains the most recent N samples and deliberately evicts the oldest when full. A FIFO instead represents events not yet consumed; full means reject, block, or apply a defined loss policy. The difference is a requirement, not an implementation detail.

Capacity three, rolling overwrite model:

| Insert | Physical slots | Next write index | Count | Oldest → newest | Sum |
| ---: | --- | ---: | ---: | --- | ---: |
| 10 | 10,-,- | 1 | 1 | 10 | 10 |
| 20 | 10,20,- | 2 | 2 | 10,20 | 30 |
| 30 | 10,20,30 | 0 | 3 | 10,20,30 | 60 |
| 40 | 40,20,30 | 1 | 3 | 20,30,40 | 90 |
| 50 | 40,50,30 | 2 | 3 | 30,40,50 | 120 |

An O(N) model recomputes the sum using the latest N values. An O(1) model tracks a running total. If full, subtract the oldest value before adding the new one; update the write position modulo N. Maintain count <= N and write_index < N. Check an invalid sample before altering any field. The accumulator must represent the maximum total and its intermediate arithmetic.

**Your portfolio exercise (do not read a solution first):**

- Milestone A: process five samples in an array; test count validation.
- Milestone B: separate parsing, statistics and presentation, and implement host tests.
- Milestone C: retain the latest ten samples, validate inputs, verify wraparound and the running sum against a reference that rescans the latest ten.
- Milestone D: create a mock acquisition interface, record sample timestamps, and simulate an unavailable sensor.
- Milestone E: when hardware becomes available, connect a documented sensor and verify electrical and timing properties separately.

This reference exercise is single-threaded. An ISR/task or multiple-producer implementation requires appropriate synchronization, ownership, publication ordering and bounded operations. Do not label a normal rolling buffer lock-free without demonstrating the actual concurrency contract.

## 13. Engineering comprehension review

Before starting the next workbook, explain the design in your own words: why the conversion to floating point occurs before division; why sizeof cannot recover an array parameter's length; why a boundary test must preserve the output after failure; and why a FIFO differs from a rolling window. Draw the memory and data flow, and rerun the test that demonstrates each claim. Record your own design decisions and limitations in Git.

## 14. Sources and learning checklist

- [MIT 6.087 Practical Programming in C](https://ocw.mit.edu/courses/6-087-practical-programming-in-c-january-iap-2010/): hands-on programming, pointers, memory, and tools; [course calendar](https://ocw.mit.edu/courses/6-087-practical-programming-in-c-january-iap-2010/pages/calendar/) maps the lesson sequence. Use current tool documentation for new compiler behavior.
- [WG14 N1570 public C11 committee draft](https://www.open-std.org/jtc1/sc22/wg14/www/docs/n1570.pdf): language concepts, expressions, arrays, storage duration and standard library. This is not the text of C17.
- [SEI CERT C Coding Standard](https://wiki.sei.cmu.edu/confluence/display/c/SEI+CERT+C+Coding+Standard): safe integer, pointer and error handling guidance; [CERT INT04-C](https://wiki.sei.cmu.edu/confluence/spaces/flyingpdf/pdfpageexport.action?pageId=87152245#page=1) addresses limits on untrusted integer values.
- [CMake tutorial](https://cmake.org/cmake/help/latest/guide/tutorial/index.html), [LLDB tutorial](https://lldb.llvm.org/use/tutorial.html), [AddressSanitizer](https://clang.llvm.org/docs/AddressSanitizer.html), [UBSan](https://clang.llvm.org/docs/UndefinedBehaviorSanitizer.html): consult the version applicable to the actual toolchain.
- [MIT 6.004 Computation Structures](https://ocw.mit.edu/courses/6-004-computation-structures-spring-2017/): logic and computer structure.
- [Valvano and Yerraballi, Introduction to Embedded Systems](https://users.ece.utexas.edu/~valvano/Volume1/E-Book/): microcontrollers, I/O and sampling.
- [OSTEP](https://pages.cs.wisc.edu/~remzi/OSTEP/): virtualization, concurrency and persistence.
- [Open Data Structures](https://opendatastructures.org/): data organization and complexity.
- [Git documentation](https://git-scm.com/doc) and [Pro Git: recording changes](https://git-scm.com/book/en/v2/Git-Basics-Recording-Changes-to-the-Repository): version control, staging and review.
- [C++ Core Guidelines](https://github.com/isocpp/CppCoreGuidelines): interfaces, RAII, ownership and resource management.
- [Mermaid flowchart syntax](https://mermaid.js.org/syntax/flowchart.html): diagrams use descriptive non-reserved class identifiers.

Checkpoints:

- [ ] Build and debug a program in CLion without copying full solutions.
- [ ] Explain units, address versus contents, and numerical capacity.
- [ ] Validate all array lengths and denominators.
- [ ] Trace a pointer using a diagram; explain lifetime and ownership.
- [ ] Test an independently written module on valid and invalid cases.
- [ ] Build and run tests using CMake and at least two configurations.
- [ ] Make clear Git commits with test evidence.
- [ ] Explain and test the next rolling-buffer design independently.

The linked C17 statistics example has previously passed host debug, optimized and sanitizer testing. The new illustrative snippets are subject to the stated assumptions; host tests do not validate hardware. Keep a record of any additional tests you personally execute, including compiler version and configuration.
