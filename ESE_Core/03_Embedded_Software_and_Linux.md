# Embedded Software, Operating Systems, Concurrency and Real-Time Systems

**One coherent workbook from portable firmware to RTOS scheduling and Embedded Linux**

[Study guide](README.md) · [C/C++ and computing foundations](../C_Programming_and_Debugging.md) · [Data structures](../Data%20Structures%20notes.md) · [Peripheral drivers](01_Embedded_System_Design.md) · [Verification](09_Verification_and_Reliability.md)

This notebook combines introductory and advanced embedded software, real-time systems, operating systems and concurrent programming. It maps to ECEN 5813, 5623, and 5713 preparation and related OS/concurrency electives, without claiming to reproduce an official syllabus. If arrays, functions or pointers are unfamiliar, finish the C workbook first. Start with host-side models, then move to native Linux exercises, a specific RTOS, and target hardware.

## Contents

- [1. Portable firmware and data contracts](#s1)
- [2. Modular architecture and build workflow](#s2)
- [3. Operating system foundations: processes, threads, memory](#os-foundations)
- [4. Concurrency and synchronization](#s4)
- [5. Real-time requirements and timing model](#timing-model)
- [6. Scheduling policies and schedulability](#scheduling-analysis)
- [7. Fixed-priority response-time analysis](#response-time-analysis)
- [8. RTOS tasks, interrupts and queue ownership](#rtos-workflow)
- [9. POSIX and Linux I/O](#linux-io)
- [10. Embedded Linux build and boot chain](#s5)
- [11. Linux drivers and kernel constraints](#linux-drivers)
- [12. Update, reliability and measurement](#s6)
- [13. Laboratory sequence and worked answers](#labs)
- [14. Open courses and primary references](#sources)

<a id="s1"></a>

## 1. Portable firmware and data contracts

Every function should have a contract. Specify allowed input values, buffer length, ownership, lifetime, units, return status, output validity on failure, and concurrency restrictions.

| Concept | Plain meaning | Common error |
| --- | --- | --- |
| Variable | Object or name associated with typed storage | Expect its address to be a fixed physical address |
| Pointer | Value referring to an object/function | Dereference after the object's lifetime ends |
| Stack | Typical call frames and automatic-data storage | Assume unlimited capacity |
| Heap | Dynamically allocated storage | Confuse with a heap priority queue |
| Lifetime | Interval during which an object exists | Return and read a pointer to an expired local array |
| Undefined behavior | C imposes no requirements on the execution | Assume it merely produces a random value |
| Ownership | Responsibility for the object's resource and lifetime | Double free or use after free |
| Buffer length | Number of valid elements or bytes | Infer length from a pointer |
| Endianness | Ordering of bytes in a multi-byte representation | Cast received bytes directly to a host struct |

A raw uint8_t pointer cannot describe how much readable storage exists. A caller must supply length, and the API must reject invalid length before access. A network byte stream is not necessarily aligned for a native C structure, and padding/endianness vary. Parse each field with the documented representation.

**Worked S1:** Little-endian bytes 0x34 and 0x12 represent value 0x1234 = 4660. A shift-and-OR approach works without assuming host endianness, after checking that at least two bytes are valid. See [firmware_core.c](examples/firmware_core.c) for executable decode and overflow checks.

**Worked S4:** Summing 1000 unsigned 12-bit values can reach 1000×4095=4,095,000. This fits uint32_t but not uint16_t. Compute the maximum possible total and intermediate operations before selecting the representation. Dividing each sample as an integer before summing may introduce needless truncation; sum first in a sufficiently wide accumulator where the contract permits.

### Bounded FIFO and rolling window

A FIFO stores pending events. A rolling window retains recent observations for statistics. Their policies when full need not be the same. A one-slot-reserved FIFO defines:

- head = next write index, tail = next read index.
- Empty when head == tail.
- Full when (head+1)%N == tail.
- Usable capacity N-1 for physical array size N.

**Worked S2:** N=8, head=6, tail=2. Count=(6-2+8)%8=4. Three further pushes reach full (7 valid entries); a fourth must reject or follow an explicitly defined policy. A count-based overwrite buffer may use all N slots and evict the oldest, but that is a different contract.

This calculation applies to a single-threaded model. A concurrent queue must establish which entity owns each index/slot, how writes become visible to the consumer, and how the queue lifetime and synchronization operate. See the [data structures workbook](../Data%20Structures%20notes.md) for trace exercises and the concurrency section below.

<a id="s2"></a>

## 2. Modular architecture and build workflow

Keep genuinely platform-dependent operations at replaceable boundaries. A portable core should process validated samples and explicit time/status inputs without assuming a GPIO memory map, Linux device file, or RTOS scheduler. The hardware adapter accesses a documented peripheral; a host fake adapter provides predictable test values and failures.

```mermaid
flowchart LR
  A["Synthetic test vectors"] --> B["Acquisition interface"]
  C["Real sensor adapter"] --> B
  B --> D["Portable C core"]
  D --> E["Events and result"]
  E --> F["Logging adapter"]
  E --> G["Output adapter"]
  classDef coreStage fill:#DCFCE7,stroke:#15803D,color:#143B24;
  class D,E coreStage;
```

**Worked S3:** A decode API should distinguish SHORT_PACKET, BAD_VERSION, OUT_OF_RANGE and valid result. Returning zero both for a valid 0°C measurement and a read failure makes it impossible for callers to act reliably. Return status and output separately; preserve output on failure if that is the declared contract. Record errors in a bounded and useful way without logging sensitive data.

### Build and link

```mermaid
flowchart LR
  A["Source plus headers"] --> B["Preprocessor"]
  B --> C["Compiler"]
  C --> D["Assembler"]
  D --> E["Object files"]
  E --> F["Linker and libraries"]
  F --> G["Target image or executable"]
```

Header files declare interfaces and types. Source files define functions and objects. The linker resolves symbols, arranges sections and produces an output in the target's format. Cross compilation additionally requires a matching target ISA, ABI, library/sysroot and appropriate linker configuration.

Build portable host examples using the repository root:

```sh
cc -std=c11 -Wall -Wextra -Werror -g -O0 ESE_Core/examples/firmware_core.c -o /tmp/firmware_core
/tmp/firmware_core
cc -std=c11 -Wall -Wextra -Werror -O2 -DNDEBUG ESE_Core/examples/firmware_core.c -o /tmp/firmware_core_release
/tmp/firmware_core_release
```

The reference was repaired to keep necessary checks active when NDEBUG is defined. Both builds and a deliberate failure path were host-tested during the English revision. Where tools support it, add AddressSanitizer/UndefinedBehaviorSanitizer to tests; they only detect supported errors on executed paths. Host runtime results do not prove target behavior. Check compiler and debugger versions, test exit status and target configuration.

Debugging approach: reproduce the shortest failing input, state the contract, observe the first incorrect state (not just the final crash), repair the demonstrated cause, add a regression test, and re-run at multiple build configurations.

<a id="os-foundations"></a>

## 3. Operating system foundations: processes, threads and memory

An operating system manages shared resources such as CPU, memory, devices and persistence. The kernel protects and coordinates access. A system call requests a kernel service; not every library function makes a system call.

```mermaid
flowchart TD
  A["Applications in user mode"] --> B["Libraries and system-call interfaces"]
  B --> C["Kernel"]
  C --> D["Scheduler and virtual memory"]
  C --> E["VFS and device drivers"]
  E --> F["Hardware or virtual device"]
  classDef userStage fill:#DBEAFE,stroke:#2563EB,color:#10223D;
  classDef kernelStage fill:#F1F5F9,stroke:#475569,color:#152535;
  class A,B userStage;
  class C,D,E kernelStage;
```

| Entity | Meaning |
| --- | --- |
| Program | Executable code and associated data on storage |
| Process | Running program instance with an address-space/resource context |
| Thread | Execution path within a process, with its own register/stack state |
| Kernel | Privileged OS component |
| Virtual address | Address as seen by an executing program |
| Physical address | Location in the physical memory system |
| Context switch | Saving one execution context and restoring another |
| System call | Controlled entry into OS service |

Threads in a process share much of its address space and resources but hold distinct execution state, stacks and scheduling attributes. Shared data exchange can be efficient, yet incorrect unsynchronized access can corrupt invariants. Separate processes usually provide stronger isolation; shared memory or communication channels can connect them where necessary.

### Process lifecycle

```mermaid
stateDiagram-v2
  [*] --> Ready
  Ready --> Running: scheduler dispatch
  Running --> Ready: preemption
  Running --> Waiting: blocking operation
  Waiting --> Ready: event becomes available
  Running --> Finished: exit
  Finished --> [*]
```

The simplified model distinguishes ready (can run but waiting for CPU) from waiting (cannot proceed until a resource/event). A Linux task's actual state flags and transitions are more detailed. A process consuming little CPU can still fail a latency requirement due to blocking, queue wait or scheduling interference.

### Virtual memory and translation

Address spaces can isolate applications and allow flexible mapping between a virtual address and physical memory. The MMU and page tables implement translation and permissions on architectures that support them. A TLB caches address translations. A cache stores recently used data/instructions, not necessarily the translation itself. A page fault is a control transfer when a memory reference requires OS handling; it is not always an invalid access or a disk operation.

Suppose a teaching system uses 4 KiB pages. For virtual address 0x12345, the page offset is 0x345 (lower 12 bits) and virtual page number 0x12. If mapped to physical page number 0xAB, physical address is 0xAB345. Permission and mapping checks still apply. Actual page sizes, layout, translation depth and permissions are target-specific.

MCUs may lack an MMU yet offer an MPU that enforces region permissions; an MPU is not a full virtual-memory mechanism. Bare-metal and small RTOS systems may share an address space with limited protection. Do not assume all OS processes, RTOS tasks and bare-metal execution have identical isolation or overhead.

### E3a. Copy-on-write (COW): same virtual address, separate private data

A process created by `fork()` begins with logically duplicated private memory. Linux can postpone copying resident private pages until a write actually requires a separate copy. This is **copy-on-write (COW)**, not ordinary shared mutable memory. See [Linux fork(2)](https://man7.org/linux/man-pages/man2/fork.2.html) and the teaching kernel [MIT 6.1810 COW lab](https://pdos.csail.mit.edu/6.1810/2025/labs/cow.html). These references explain the interface and the concept; the simplified model here is not Linux's actual page-fault implementation.

Imagine a single 4 KiB private anonymous data page, originally writable. P is the parent, C the child, and both use virtual address 0x12345. Physical frame A has page-frame number 0xAB, with byte 7 at offset 0x345. A second byte on that page (offset 0x346) holds 4. Ignore page-table allocation, other pages, swapping, concurrent faults and allocation failures in this first trace.

| Step | P mapping / byte at 0x12345 | C mapping / byte at 0x12345 | Live data frames |
| --- | --- | --- | ---: |
| Before fork | A / 7 | - | 1 |
| Fork succeeds | A / 7 (COW) | A / 7 (COW) | 1 |
| C reads the byte | A / 7 | A / 7 | 1 |
| C writes 9 | A / 7 | B / 9 | 2 |
| P reads its byte | A / 7 | B / 9 | 2 |
| P writes 8, both exclusive | A / 8 | B / 9 | 2 |
| C exits | A / 8 | - | 1 |

With B at frame number 0xCD, C's physical address for that byte becomes 0xCD345 rather than 0xAB345. The virtual address did not change. C's second byte still equals 4: copying only the modified byte instead of preserving the rest of the page would lose data. The data-page allocation count in the table does not include kernel bookkeeping or other allocations.

**Why the first shared write cannot just proceed:** a page-table entry (PTE) records a translation and access controls. A simple COW implementation temporarily prevents writes through both private mappings while they share the frame. A write causes a protection fault; the kernel distinguishes a logically writable COW page from a genuinely read-only mapping. If two private mappings still reference the page, it allocates another frame, preserves the page's bytes, updates the writer's translation/permissions, and retries the access. If the original anonymous frame is exclusive and the implementation can safely reuse it, the kernel can restore write permission without copying. In this model the mapping count changes with fork, copying and exit; frame storage is reclaimed only when its final modeled reference disappears. Real kernel references, pinning, locking, huge pages, fault handling and lifetime rules are more involved.

Do not grant write permission to a page that was never writable merely because a write fault occurred. Do not retain a stale writable TLB translation after revoking permission or moving a mapping. The kernel must ensure translation and permission changes become effective for relevant CPUs; see [Linux page tables](https://docs.kernel.org/mm/page_tables.html) and [cache/TLB flushing](https://docs.kernel.org/core-api/cachetlb.html). A failed allocation cannot justify writing the still-shared private page; a real kernel's failure handling may terminate a process rather than return a recoverable error to the application.

| Access contract | Can C's successful write change P's corresponding value? |
| --- | --- |
| Private writable memory inherited by fork | No; logical isolation must hold |
| Deliberately shared writable mapping (`MAP_SHARED`) | Yes; use appropriate interprocess synchronization |
| Genuinely read-only mapping | Write is not permitted |

See [Linux mmap(2)](https://man7.org/linux/man-pages/man2/mmap.2.html) for private/shared mappings and protections. Shared memory visibility is distinct from persistence of file-backed data. A forked process may also inherit file descriptors pointing to the same open file description, despite having separate private data memory.

**Independent practice:** build a small host-side state model with up to three process slots, each referencing one two-byte data frame and having an additional immutable read-only value. Start with (7,4). Implement fork (share), read, write (split if shared), release/exit and an injected allocation failure (reject a shared write without changing the model's state). Use a separate eager-copy reference model to compare every live process's bytes after each operation, and independently count live references to every frame. Test full process slots, repeat forks, exit order, repeated writes, a write to the truly read-only value, and failed allocation. For example, P forks C, C writes offset 0 to 9, P writes offset 1 to 6: P=(7,6), C=(9,4), two data frames. Then C exits, P=(7,6) is intact and only one frame remains. A model that writes directly to a shared private frame, frees a frame at the first exit, or upgrades read-only protection must fail a test.

For a later user-space Linux exercise, use a disposable environment, a single-threaded program, a checked `fork()` result, and a parent that waits for the child and checks its exit status. Measure actual fault/memory statistics only after recording the page size, kernel, mapping type, and workload. Do not infer physical frame identity from equal virtual addresses or expect a fixed page-fault count. No kernel patch, hardware measurement or real-time guarantee is needed for the first model.

### Memory and persistence

Files and device interfaces expose resource semantics through OS APIs. A successful file write may only update a cache; durability across power loss depends on synchronization/API and underlying filesystem/storage behavior. An application requiring reliable persistent configuration needs specified write, commit, and restart behavior. Storage media can have wear, erase-block, ordering and capacity limitations.

<a id="s4"></a>

## 4. Concurrency and synchronization

Concurrency means multiple activities can make progress in overlapping time; parallelism means simultaneous execution on different execution resources. A single CPU can run concurrent tasks via time-sharing. A race occurs when behavior depends on uncontrolled ordering; a C language data race involves conflicting accesses in different threads without the required synchronization and is undefined behavior when applicable.

### Abstract lost-update example S6

Starting counter=10:

| Step | Thread A | Thread B | Shared value |
| --- | --- | --- | ---: |
| 1 | Read 10 | - | 10 |
| 2 | - | Read 10 | 10 |
| 3 | Compute 11 | - | 10 |
| 4 | - | Compute 11 | 10 |
| 5 | Write 11 | - | 11 |
| 6 | - | Write 11 | 11 |

This abstract interleaving explains the possible lost update. A real C/C++ program with unsynchronized access to an ordinary object has undefined behavior; the table is not a guaranteed outcome. volatile does not turn a compound read-modify-write into an atomic operation or provide mutual exclusion.

| Primitive | Purpose | Important boundary |
| --- | --- | --- |
| Mutex | Protect a shared invariant; generally owner-based | May block; not an ISR mutex |
| Semaphore | Count available resources or signal events | Ownership and priority inheritance differ from a mutex |
| Condition variable | Wait for a predicate while coordinating a mutex | Recheck the predicate in a loop |
| Queue | Transfer messages/ownership between execution contexts | Capacity and overflow policy required |
| Atomic variable | Operations with language-defined atomicity and ordering | Several atomics do not automatically form a transaction |
| Critical section | Exclude relevant local access during a bounded region | Scope and interrupt/multicore semantics are platform-specific |
| Spinlock | Wait by repeatedly checking rather than sleeping | Never hold around arbitrary blocking work |
| Barrier | Coordinate memory ordering or task phases, depending on kind | Memory barrier is not the same as task rendezvous |

### Example: C11 atomics and a mutex

This host example creates two POSIX threads. Each performs 1000 increments on an atomic counter and updates a separate data pair under a mutex. It checks both results without executing unsynchronized conflicting accesses.

```c
#include <pthread.h>
#include <stdatomic.h>
#include <stdbool.h>
#include <stdio.h>
#include <stdlib.h>

static atomic_uint atomic_counter = 0u;
static unsigned paired_count;
static unsigned paired_sum;
static pthread_mutex_t lock = PTHREAD_MUTEX_INITIALIZER;

static void require_ok(int status) {
    if (status != 0) {
        fprintf(stderr, "pthread error: %d\n", status);
        abort();
    }
}

static void *worker(void *unused) {
    (void)unused;
    for (unsigned i = 0; i < 1000u; ++i) {
        atomic_fetch_add_explicit(&atomic_counter, 1u,
                                  memory_order_relaxed);
        require_ok(pthread_mutex_lock(&lock));
        ++paired_count;
        paired_sum += 2u;
        require_ok(pthread_mutex_unlock(&lock));
    }
    return NULL;
}

int main(void) {
    pthread_t a, b;
    require_ok(pthread_create(&a, NULL, worker, NULL));
    require_ok(pthread_create(&b, NULL, worker, NULL));
    require_ok(pthread_join(a, NULL));
    require_ok(pthread_join(b, NULL));
    bool ok = atomic_load_explicit(&atomic_counter,
                                   memory_order_relaxed) == 2000u &&
              paired_count == 2000u && paired_sum == 4000u;
    require_ok(pthread_mutex_destroy(&lock));
    if (!ok) {
        fputs("FAIL: concurrent counter invariant\n", stderr);
        return 1;
    }
    puts("PASS: concurrent counter invariant");
    return 0;
}
```

Compile as a separate concurrency_lab.c using cc -std=c11 -Wall -Wextra -Wpedantic -Werror -pthread concurrency_lab.c -o concurrency_lab. The relaxed atomic counter does not publish other data; it only needs atomic increments and is observed after joining threads. An atomic load/store pair composing a larger update is not automatically one atomic update. The mutex guards the logical pair count and sum; do not read that mutable pair unsynchronized while workers execute.

### Memory ordering and ownership

C atomics can provide several ordering options. Sequential consistency provides a stronger common ordering model; relaxed atomic operations provide atomicity for the object without generally establishing synchronization of other data; release/acquire can establish publication relationships when the applicable atomic reads and writes satisfy language conditions.

Example concept: a producer prepares a buffer, then publishes readiness using an appropriate synchronization mechanism; the consumer observes readiness using the matching mechanism before reading. This requires a correct ownership/lifetime plan and no concurrent modification while the consumer reads. Do not sprinkle memory_order_relaxed or volatile on a queue and label it lock-free. DMA and device ordering also require architecture-specific mechanisms beyond a generic C thread model.

### Condition variables and a bounded queue

A condition variable allows a thread to wait for a predicate, for example "queue count > 0." The predicate is protected by a mutex. Wait in a loop because wakeups, timeouts or another consumer can change the state before this thread regains the lock.

```text
Conceptual consumer:

lock(queue_mutex)
while queue is empty AND not closed:
    wait(condition, queue_mutex)
    # wait releases lock during sleep and reacquires it before returning
if queue is empty AND closed:
    unlock(queue_mutex)
    return closed_status
item = dequeue()
unlock(queue_mutex)
process(item)
```

All state changes determining the predicate must follow the synchronization contract. A separate notification without the protected predicate can introduce lost wakeups in incorrectly designed code. For a bounded producer/consumer queue, define full behavior, shutdown, wait bounds, cancellation and ownership of pending items.

#### Close a bounded queue without losing accepted work

A queue in a wearable host application may connect a sensor simulator (producer) with a feature-extraction worker (consumer). Returning from a condition wait does not prove that an item or a free slot exists. The queue's protected state is the source of truth; a condition variable is a notification mechanism, not a stored count of events.

**Choose a shutdown contract.** Here the queue has fixed capacity K>0, a Boolean closed flag initially false, and FIFO order. One ordinary non-recursive mutex protects all state including slots, indices, count and closed. This example uses **graceful close and drain**, not immediate cancellation. After close no new item is accepted, but every previously accepted item remains available for a consumer. Close is idempotent. A successful enqueue transfers ownership to the queue; a rejected enqueue leaves ownership with the producer. A dequeue transfers the item to its consumer. The queue cannot promise that processing an item after dequeue succeeds; completion acknowledgement is a different contract.

| Operation under mutex | Open queue | Closed queue |
| --- | --- | --- |
| Put, count<K | Accept item at tail | Reject; queue unchanged |
| Put, count=K | Wait for not_full; recheck | Reject; queue unchanged |
| Get, count>0 | Remove oldest | Remove oldest (drain) |
| Get, count=0 | Wait for not_empty; recheck | Return end-of-stream |
| Close | Set closed=true; notify both groups | Already closed; no new effect |

Use two condition variables, not_empty for consumers and not_full for producers, with the same queue mutex. Producers loop while count==K AND !closed, then check closed before accepting anything. Consumers loop while count==0 AND !closed, then return end-of-stream only if closed AND count==0. Otherwise perform the validated FIFO operation, signal the opposite group after each successful insert/remove, and unlock. The condition wait releases the mutex as part of blocking and reacquires it before returning; manually unlocking before waiting introduces a race. Keep predicate changes and notifications inside the lock in this design. Signal at least one eligible waiter after each successful item/slot transition, not merely on the first transition out of empty/full, unless a separate proven handoff protocol wakes the remaining waiters.

**Close wakes everybody.** While holding the mutex set closed=true and broadcast on both condition variables before releasing the lock. A blocked producer must recheck and reject; a blocked consumer must recheck and drain or return end-of-stream. One notification to just one waiter is not enough, because no further insertion may ever occur to wake the others. Threads arriving after close see the persistent flag; no notification is required for them. A spurious wakeup or a competitor taking the slot first is handled by rechecking the predicate, never assuming the notification reserves an item.

| Trace (capacity 2) | State / outcome |
| --- | --- |
| Put A, put B; producer P waits to put C | [A,B], open, P blocked |
| Close | [A,B], closed, P becomes runnable |
| P reacquires mutex | C rejected, [A,B] unchanged |
| Consumer get twice | A then B, [] |
| Consumer get again | Closed/end-of-stream, no item |

Second trace: with an empty open queue, consumers C1 and C2 both wait. Close sets the flag and broadcasts not_empty so both can finish. There is no leftover item and no later producer required. With only signal, a legal execution wakes just C1 and can leave C2 asleep indefinitely.

**Test the contract, not a lucky thread schedule.** Start with one or two slots, two producers, two consumers, and one controller that closes. Enumerate possible operation orderings, including a spurious wake then a return to the wait loop, close before any put, close at full capacity, close while multiple consumers wait, and close after a final put. Track item identifiers and verify that every accepted item is dequeued at most once in FIFO order, no rejected item enters the queue, count stays in [0,K], and no new accept follows close. At close, assert every existing waiter is made eligible to run and no later call goes to sleep on these predicates. Use deliberately broken variants (signal instead of broadcast, closed-get always exits before draining or producer ignores closed) to check that tests can detect failure. Progress assumes the OS schedules runnable workers and they do not block forever in work outside the queue; a finite state model is not a real-time bound or complete pthread verification.

**Resource lifetime:** Request close, arrange that all producers/consumers exit or join, and account for accepted but not yet processed items before destroying condition variables, mutex, buffer storage or pointed-to data. Never destroy synchronization objects just because a broadcast returned. Stop accepting new client calls before destruction. Timed waits, thread cancellation, error returns and application-level processing failures need explicit additional rules; this teaching state machine assumes normal successful synchronization calls and no cancellation or timeout, and performs processing outside the mutex. For a real lab, test shutdown with a watchdog and exact accepted/dequeued identifiers, then use race-detection tooling where supported. Do not substitute this for an ISR-safe RTOS queue or overwrite-on-full moving-average ring buffer.

Primary references: [OSTEP, Condition Variables, §30.2](https://pages.cs.wisc.edu/~remzi/OSTEP/threads-cv.pdf) for the two-predicate bounded buffer; [POSIX Programmer's Manual: pthread_cond_wait](https://man7.org/linux/man-pages/man3/pthread_cond_wait.3p.html) and [pthread_cond_broadcast](https://man7.org/linux/man-pages/man3/pthread_cond_broadcast.3p.html) for synchronization and wakeup semantics. The close-and-drain contract and trace above are an independent application-level teaching design.

### Deadlock, starvation and priority inversion are distinct

**Worked R6 / X3:** A holds bus_lock and waits for log_lock. B holds log_lock and waits for bus_lock. Neither proceeds. A shared total order of locks (everyone takes bus before log) removes this particular cycle; analyze other locks and error paths too.

```mermaid
flowchart LR
  A["Task A holds bus lock"] -->|Waits for log lock| B["Task B holds log lock"]
  B -->|Waits for bus lock| A
  classDef blockedStage fill:#FEE2E2,stroke:#B91C1C,color:#611A1A;
  class A,B blockedStage;
```

Deadlock is a set of agents unable to progress because each depends on the others. Starvation is indefinite delay of an agent despite other progress. Livelock is activity without useful progress. Reducing lock duration and enforcing a consistent order address different aspects; simply increasing priority is not a cure for circular wait. A timeout can limit waiting but creates its own recovery/consistency contract.

Priority inversion: high-priority task H needs a lock currently owned by low-priority L. While L is ready, medium-priority M preempts it, indirectly delaying H. Priority inheritance can boost L's effective priority while H waits, reducing some interference. It does not eliminate the original critical-section blocking or prevent deadlock. Check the actual RTOS implementation, especially multiple locks and nesting. Priority ceiling protocols and scheduling analysis have their own assumptions.

**Worked R6a: what priority inheritance changes (and what remains).** A wearable's low-priority diagnostics task L owns a sensor-bus mutex. Its critical section needs 3 ms of CPU execution, of which 1 ms has already run when the high-priority acquisition task H and medium-priority computation task M become ready at t=1 ms. H immediately requests the same mutex; it needs 1 ms once it obtains it and has a relative deadline of 4 ms (absolute deadline t=5 ms). M needs 5 ms and does not use the mutex. Assume one CPU, preemptive fixed priorities H > M > L, a single mutex, no other tasks/interrupts, no suspension inside the critical section and zero scheduling/locking overhead.

| Policy | CPU execution intervals (ms), from t=0 | H completes | H response time |
| --- | --- | ---: | ---: |
| Lock without inheritance | L [0,1), M [1,6), L [6,8), H [8,9) | 9 ms | 8 ms (miss) |
| Mutex with inheritance | L [0,1), boosted L [1,3), H [3,4), M [4,9) | 4 ms | 3 ms (meets) |

H is **blocked**, not executing or spinning while it waits. Without inheritance, M delays L's remaining 2 ms of CPU work by 5 ms, even though M never touches the resource. With inheritance, L temporarily runs at H's priority, finishes its remaining work, releases the mutex and returns to its base priority in this single-mutex example. H still waits 2 ms; the feature does not make the critical section instantaneous. Both schedules execute the same 9 ms of CPU work overall.

FreeRTOS distinguishes task-owned mutexes (which support priority inheritance) from binary semaphores used for signaling (which do not). Mutexes are not appropriate inside an ISR. The documented inheritance algorithm is simplified for multiple held mutexes, so do not extrapolate this one-lock trace to nested locks or assume all blocking equals one short critical section. Consult the actual kernel version and configuration before using a blocking bound in [response-time analysis](#response-time-analysis). See [FreeRTOS mutex semantics](https://www.freertos.org/Documentation/02-Kernel/02-Kernel-features/02-Queues-mutexes-and-semaphores/04-Mutexes).

**Practice:** First replace M's execution requirement with 10 ms and recompute both response times (13 ms without inheritance, 3 ms with inheritance in this model). Then move M's release to t=3 ms and explain why H now finishes at t=4 ms even without inheritance: L has already finished the protected work and H has higher priority than M. For independent practice, draw a new timeline with H arriving partway through L's critical section. Record timestamped acquire/request/block/release events and effective priorities in a host model, then test whether making M longer changes the result. A target measurement would also have to account for interrupt load, scheduler cost, bus waits, and the actual lock policy; this trace is not a measured timing guarantee.

A useful pattern is to copy the necessary shared snapshot under a lock, release the lock, then perform blocking logging/I/O outside it, provided the snapshot guarantees the needed consistency. Never remove required synchronization just to make a benchmark faster.

<a id="timing-model"></a>

## 5. Real-time requirements and timing model

Real-time correctness includes deadlines. It does not mean high average performance or a particular CPU model.

| Requirement class | Meaning |
| --- | --- |
| Hard real-time | Missing a specified deadline is unacceptable under defined requirements |
| Firm real-time | An expired result has no value; a specification may tolerate some misses |
| Soft real-time | Lateness reduces quality of service |

The classification depends on the application requirements. A batch visualization and a periodic feedback computation can have different timing expectations even with the same processor.

| Symbol | Meaning | Units |
| --- | --- | --- |
| C | Upper bound on job execution time (WCET) excluding CPU waiting | ms, µs |
| T | Period or minimum inter-arrival time for a sporadic model | ms |
| D | Relative deadline | ms |
| r | Release time when job becomes eligible | absolute time |
| R | Completion time minus release | ms |
| J | Release jitter bound | ms |
| B | Bound on lower-priority blocking under specified protocol | ms |
| U | CPU utilization sum of C/T | dimensionless |

A task defines recurring work; a job is one occurrence. Release timing, scheduler decisions, resource blocking and preemption affect response time. WCET is an upper-bound argument, not simply the greatest observed runtime in a finite test.

**Introductory trace:** A releases at t=0 with required CPU time 2 ms. B, higher priority, releases at t=1 and needs 3 ms.

| Interval | Running task | A's accumulated execution |
| --- | --- | --- |
| 0–1 | A | 1 ms |
| 1–4 | B | 1 ms |
| 4–5 | A | 2 ms |

A completes at 5 ms, so C=2 and R=5 under this scenario. If D=4, A misses even though its CPU demand is only 2. A task with C=1 every 5 ms utilizes 20% of the CPU under the ideal model, not a guarantee of response=1 ms on every job.

**Worked R1:** At release r=10, relative deadline D=8, absolute deadline 18 ms. Completion at 17 ms means R=7 and 1 ms slack. If actual execution used 2 ms, the other 5 ms consist of waiting/preemption/blocking under the stated measurement definition.

Hardware can vary execution time through instruction/memory behavior, interrupt latency, locks, bus contention, clock changes, cache, and input-dependent paths. Distinguish a model upper bound from an observed percentile or maximum.

<a id="scheduling-analysis"></a>

## 6. Scheduling policies, utilization, and deadline feasibility

A simple teaching model: one processor, independent periodic jobs, full preemption, deadlines equal periods, known worst-case C, no blocking, no release jitter, and no scheduling overhead. Add practical costs and resource interactions explicitly before applying conclusions to a target.

### Rate Monotonic (RM) and Earliest Deadline First (EDF)

RM assigns a fixed priority according to task period: shorter period gets higher priority. EDF dynamically selects the ready job with the earliest absolute deadline. Pick a deterministic tie policy. Relative deadline alone does not tell EDF which job to run because releases may differ.

| Feature | RM | EDF |
| --- | --- | --- |
| Priority | Static by task period | Dynamic by job's absolute deadline |
| Decision | Highest-priority ready task | Earliest absolute deadline among ready jobs |
| Basic sufficient or exact condition | Liu–Layland sufficient bound for ideal implicit deadlines | U <= 1 is exact feasibility condition in the ideal implicit-deadline model |
| Overload | Lower-priority work can miss | Miss behavior depends on workload/policy |

For n tasks in the stated RM model, the sufficient bound is

$$
U=\sum_i C_i/T_i \le n(2^{1/n}-1).
$$

Exceeding this sufficient bound does not prove unschedulability. Exact response-time analysis can accept task sets with higher utilization. For EDF, U<=1 is not in general sufficient if D<T, blocking, overhead or other model assumptions change. The original Liu and Layland paper develops these results under explicit assumptions; read the assumptions before using its theorems.

**Worked R2:** (C,T)=(1,4),(1,5),(2,10) ms. U=0.25+0.20+0.20=0.65. The n=3 RM bound ≈0.77976; this set passes the sufficient condition under the model. Add target costs later.

**Worked R3:** Tasks A=(1,2), B=(2,4) have U=1 > n=2 bound≈0.82843, but harmonic periods permit every four milliseconds to run A at 0–1, B at 1–2, A at 2–3, B at 3–4. Both finish by deadlines. RM bound is sufficient, not necessary.

### EDF absolute-deadline trace

A job with relative D=10, released at t=0, has absolute deadline 10. A second job with relative D=6, released at t=6, has absolute deadline 12. If both are ready at t=6, EDF selects the first job despite its larger relative deadline. The absolute deadline is what matters.

### Constrained deadlines and demand

For independent sporadic tasks with constrained deadlines on a fully preemptive uniprocessor using EDF and no other interference, processor-demand analysis counts jobs that must have completed within an interval length t. A standard demand-bound expression is

$$
dbf_i(t)=\max\left(0,\left\lfloor\frac{t-D_i}{T_i}\right\rfloor+1\right) C_i.
$$

The demand-bound criterion checks total demand against available interval time over an appropriate set of test points. Do not check an arbitrarily short horizon and claim a universal proof. T=10, C=3, D=2 is impossible even though U=0.3: a release must execute 3 ms within a 2 ms deadline, which the processor cannot supply. The implicit-deadline utilization test cannot be used unchanged.

<a id="response-time-analysis"></a>

## 7. Fixed-priority response-time analysis

For a preemptive uniprocessor, independent periodic/sporadic tasks, constrained deadlines D<=T, no release jitter, and a specified admissible lower-priority blocking bound, analyze each task under higher-priority interference.

$$
R_i^{(k+1)}=C_i+B_i+\sum_{j\in hp(i)}\left\lceil R_i^{(k)}/T_j\right\rceil C_j.
$$

Begin R=C+B. Iterate to a fixed point. If the iteration exceeds D, the test cannot establish meeting the deadline; under its exact modeled conditions it identifies unschedulability, and more conservative blocking/WCET inputs may overapproximate actual behavior. Derive B from the resource-sharing protocol, not from an arbitrary zero assumption.

**Worked R4:** Lowest-priority task of R2, C=2, no blocking, higher-priority C=1,T=4 and C=1,T=5.

| Step | Calculation | R (ms) |
| --- | --- | ---: |
| 0 | 2 | 2 |
| 1 | 2+ceil(2/4)+ceil(2/5) | 4 |
| 2 | 2+ceil(4/4)+ceil(4/5) | 4 |

R=4 <= D=10. Other tasks yield responses 1 and 2 ms. A higher-priority release exactly at completion need not add another execution interval to that job, hence ceiling behavior under the model.

**Worked R5:** High-priority C=1, D=3 and lower-priority blocking bound B=3. C+B=4>D before considering higher-priority interference. The timing guarantee fails even if average CPU utilization is low. If the blocking upper bound is conservative, a tighter valid bound may help; do not simply discard it.

**Worked R8:** Higher-priority task (C,T)=(1,5), lower task C=2, B=1, D=10 (assume compatible T). Start R=3, then 3+ceil(3/5)×1=4, then 4. If C+B=5 and D=4, it immediately fails this analysis.

### Executable arithmetic model

```python
def response(c, deadline, blocking, higher):
    if min(c, deadline) <= 0 or blocking < 0:
        raise ValueError("invalid task")
    if any(hc <= 0 or ht <= 0 for hc, ht in higher):
        raise ValueError("invalid higher-priority task")
    r = c + blocking
    while r <= deadline:
        nxt = c + blocking + sum(((r + ht - 1) // ht) * hc
                                  for hc, ht in higher)
        if nxt == r:
            return r
        r = nxt
    return None

tests = [
    (response(2, 10, 0, [(1, 4), (1, 5)]), 4),
    (response(1, 3, 3, []), None),
    (response(2, 10, 1, [(1, 5)]), 4),
    (response(2, 10, 0, [(1, 5)]), 3)
]
for actual, expected in tests:
    if actual != expected:
        raise RuntimeError((actual, expected))
print("PASS: response-time arithmetic")
```

The helper assumes positive integral time units and the stated analysis model. It is not a real scheduler, a multicore analysis, or a test of measured execution-time bounds. Compare [check_models.py](examples/check_models.py) and [check_practical_models.py](examples/check_practical_models.py).

### Discrete integer-tick simulation

The following reference demonstrates periodic task releases, preemption and deadline decisions in a finite horizon. Full system schedulability requires mathematical analysis under the model or appropriately scoped exhaustive evidence, not merely the finite examples.

```python
def simulate(tasks, horizon, policy):
    # tasks: (name, execution_ticks, period_ticks, relative_deadline_ticks)
    if policy not in ("RM", "EDF") or horizon <= 0:
        raise ValueError("bad configuration")
    if any(min(c, t, d) <= 0 for _, c, t, d in tasks):
        raise ValueError("bad task")
    ready = []
    trace = []
    misses = []
    for now in range(horizon + 1):
        for job in ready[:]:
            if job["deadline"] <= now:
                misses.append((job["name"], job["release"]))
                ready.remove(job)
        if now == horizon:
            break
        for name, c, t, d in tasks:
            if now % t == 0:
                ready.append({"name": name, "remaining": c, "period": t,
                              "deadline": now + d, "release": now})

        if not ready:
            trace.append("-")
            continue
        def priority(job):
            key = job["period"] if policy == "RM" else job["deadline"]
            return (key, job["release"], job["name"])
        job = min(ready, key=priority)
        trace.append(job["name"])
        job["remaining"] -= 1
        if job["remaining"] == 0:
            ready.remove(job)
    return trace, misses

harmonic = [("A", 1, 2, 2), ("B", 2, 4, 4)]
for policy in ("RM", "EDF"):
    trace, misses = simulate(harmonic, 4, policy)
    expected_trace = (["A", "B", "A", "B"] if policy == "RM"
                      else ["A", "B", "B", "A"])
    if trace != expected_trace or misses:
        raise RuntimeError((policy, trace, misses))
_, misses = simulate([("X", 3, 10, 2)], 4, "EDF")
if misses != [("X", 0)]:
    raise RuntimeError(misses)
print("PASS: finite-horizon harmonic and deadline-miss traces")
```

At tick 2 of the harmonic trace, EDF sees two jobs with equal absolute deadline 4 and chooses the earlier-released B, while RM chooses A. Both traces are feasible. This simulator models zero overhead, integral ticks, periodic simultaneous start, and **drops** ready unfinished jobs when their deadline is reached. A different miss policy or arbitrary releases can produce different traces. Add trace records, exercise equal-deadline ties, compare against hand schedules, and state the precise horizon. Never infer real CPU latency from the simulation.

<a id="rtos-workflow"></a>

## 8. RTOS tasks, periodic release, ISR and worker design

A small RTOS generally supplies task scheduling, synchronization, timers and inter-task communication. Exact behavior depends on port, kernel version, configuration and priority/time slicing settings. Some RTOSs use a shared address space, optional memory protection and static or dynamic task allocation. RTOS use does not automatically establish deadline guarantees.

A task may be ready, running, blocked on an event, delayed until a time, or suspended according to the kernel. Static task/queue allocation can bound memory at creation time; dynamic allocation can fail or fragment depending on allocator. Stack depth units differ among APIs. Check high-watermark interpretation and interrupt stack behavior on the chosen port.

```mermaid
sequenceDiagram
  participant T as Timer or peripheral
  participant I as ISR
  participant Q as Bounded queue
  participant W as Worker task
  T->>I: Event
  I->>Q: Nonblocking enqueue or notification
  I-->>T: Acknowledge and return
  Q-->>W: Worker becomes ready
  W->>W: Validate and process
```

Follow target-specific register semantics and documented ISR-safe APIs. FreeRTOS provides designated FromISR functions and requires observing port interrupt-priority restrictions. A waking operation may request a context switch according to port requirements. An ISR cannot wait on a normal task mutex. Avoid expensive formatting, arbitrary delay functions and unbounded retries in interrupt context.

### Periodic task pattern: fixed phase, release drift and missed samples

A **relative delay** begins after the current work finishes. An **absolute periodic release** follows a grid, such as 0, 10, 20, 30 ms, even when different iterations take different amounts of time. The intended phase is the time grid's origin, not the last observed execution time. A timer expiration makes a task eligible to run; it does not guarantee immediate dispatch.

For an illustrative wearable sensor sampling worker, suppose the period is 10 ms and successive jobs take 3, 10, 12 and 2 ms, with no other tasks or overhead in this model. A naive 10 ms delay after each job would start jobs at 0, 13, 33 and 55 ms. Instead, implement a precisely defined **skip-past-releases** policy: execute at the first scheduled grid point at or after the last job finishes. Discard grid releases strictly before that finish time, record how many were discarded, and keep the original phase.

| Job | Release (ms) | Work (ms) | Finish (ms) | Next grid release (ms) | Skipped releases |
| --- | ---: | ---: | ---: | ---: | --- |
| 1 | 0 | 3 | 3 | 10 | none |
| 2 | 10 | 10 | 20 | 20 | none |
| 3 | 20 | 12 | 32 | 40 | 30 |
| 4 | 40 | 2 | 42 | 50 | none |

Completion **exactly** on the next release does not require skipping it in this zero-overhead teaching model. If D=T=10 ms, job 3 has also missed its own deadline; a skipped future release is a distinct observation from a completed job's deadline miss. If D differs from T, evaluate the job's deadline separately.

```text
release = monotonic_now()       # phase origin
repeat:
    wait_until(release)        # no wait if already at the release
    do_bounded_work()
    finish = monotonic_now()
    release, skipped = next_slot(release, finish, period)
    record_missed_releases(skipped)
```

This sketch assumes a job is eligible on its planned release and uses the original schedule for the next slot. A real system must also define what to do if dispatch was late before the job even begins. For a sensor, track the actual acquisition timestamp and sequence gaps, not just the intended time. Do not invent samples to fill gaps. Some applications should queue all events, others skip obsolete work, and safety-critical systems may require an explicit fault action. A skip policy is a requirement choice, not a way to hide deadline failures.

```python
def next_slot(release, finish, period):
    # Return next grid time and the number of skipped releases.
    if any(type(x) is not int for x in (release, finish, period)):
        raise ValueError("use integral ticks")
    if release < 0 or finish < release or period <= 0:
        raise ValueError("invalid time")
    due = release + period
    if finish <= due:
        return due, 0
    late = finish - due
    skipped = (late + period - 1) // period  # integer ceiling
    return due + skipped * period, skipped

def trace_absolute(durations, period):
    release = 0
    rows = []
    for duration in durations:
        finish = release + duration
        following, skipped = next_slot(release, finish, period)
        rows.append((release, finish, following, skipped))
        release = following
    return rows

def check(ok):
    if not ok:
        raise RuntimeError("release schedule check failed")

check(trace_absolute([3, 10, 12, 2], 10) ==
      [(0, 3, 10, 0), (10, 20, 20, 0),
       (20, 32, 40, 1), (40, 42, 50, 0)])
check(next_slot(20, 40, 10) == (40, 1))
check(next_slot(20, 41, 10) == (50, 2))

# Independent slow reference: enumerate grid slots instead of using ceil.
cases = 0
for period in range(1, 8):
    for release in range(8):
        for duration in range(41):
            finish = release + duration
            expected = release + period
            skipped = 0
            while expected < finish:
                expected += period
                skipped += 1
            check(next_slot(release, finish, period) == (expected, skipped))
            cases += 1

for args in [(0, 0, 0), (2, 1, 10), (-1, 1, 2), (0, 2.5, 10)]:
    try:
        next_slot(*args)
    except ValueError:
        pass
    else:
        raise RuntimeError("invalid time accepted")
print(f"PASS: {cases} release-grid comparisons and boundary cases")
```

The reference uses nonnegative, unbounded Python integer ticks and compares ceiling arithmetic to a separate slot-by-slot oracle over 2,296 small combinations. A fixed-width hardware timer can wrap: copying ordinary absolute comparisons directly to a C tick counter is not generally correct. Use the target's wrap-safe time APIs, document range assumptions, and verify wraparound as a separate test.

In FreeRTOS, [vTaskDelay()](https://freertos.org/Documentation/02-Kernel/04-API-references/02-Task-control/01-vTaskDelay) describes blocking relative to the call; [xTaskDelayUntil()](https://www.freertos.org/Documentation/02-Kernel/04-API-references/02-Task-control/03-xTaskDelayUntil) uses the previous scheduled wake time plus a tick increment and can return without delaying if the expected time has passed. Check your installed kernel version and tick configuration. The latter API **does not automatically implement the application skip policy** above, and a return indicating no delay is not by itself proof that a relative deadline was missed (the scheduled wake may have been reached exactly, or the actual deadline may differ). A task can also be ready but delayed by higher-priority activity after an intended wake. Use a monotonic time source rather than a wall clock subject to adjustment.

#### Independent practice: verify timing behavior

- **Trace:** With a 10 ms period, a job released at 20 finishes at 40. Which scheduled releases are lost? Then compare finishing at 41. Explain why the answers differ.
- **Implement:** Independently write a fixed-phase scheduler model with an explicit skipped-release counter and a separate deadline-miss counter. Include exact equality, multi-period overrun, and a simulated delayed dispatch. Compare against a hand schedule and a slow reference implementation.
- **Debug:** Deliberately replace the grid origin with the most recent finish time. Demonstrate that regression tests detect drifting phase. Recheck integer-ceiling arithmetic at exact multiples, zero period and invalid time.
- **Measure only when hardware is available:** Trace scheduled release, actual dispatch, completion and sampled timestamp on an RTOS target. Account for tick resolution, timer wrap, scheduler interference and instrumentation overhead. A finite host trace is not a verified timing guarantee.
- **Competency check:** Explain (without copying) relative delay versus periodic release, release jitter, skipped releases, response time, deadlines and measurement limitations. State why a wearable's dropped observation must remain visibly missing.

### Worked R7: bounded queue sizing

At 200 samples/s, a consumer stall lasting 0.25 s accumulates about 50 records. At 16 bytes per record payload is 800 bytes. A queue with 64 usable slots contains 1024 payload bytes plus metadata. If it is a 64-physical-slot ring with one reserved slot, actual usable capacity is 63. When consumer recovers at 400 samples/s and arrivals stay 200/s, net drain is 200/s, so the backlog of 50 takes about 0.25 s to clear in the simplified model. Account for burst behavior, phase, scheduler interference, and explicit full policy.

### RTOS lab sequence

1. Implement two periodic task models with hand-checked schedules.
2. Add a bounded queue and simulate a burst or consumer stall.
3. Write a producer/consumer contract and distinguish FIFO from latest-sample window.
4. Demonstrate safe task/ISR data ownership rather than treating shared volatile variables as synchronized.
5. When a target RTOS is available, create two tasks of documented priorities, inspect event traces, record stack configuration and memory, and check deadline/miss behavior.
6. Add a resource-sharing demonstration with bounded critical sections and a priority-inversion model. No physical execution claim until actually measured.

A Zephyr native_sim build generates a Linux executable with simulated facilities. Its virtual time and wall time can differ; this is not an emulation of a specific MCU. On an Apple silicon Mac, start with pure Python/C host models, then verify appropriate Linux environment and simulator target support before installing the RTOS SDK.

<a id="linux-io"></a>

## 9. POSIX and Linux I/O

A file descriptor is an integer referring to an opened I/O resource in a process. A descriptor may represent a file, pipe, socket or device interface, with varying operation semantics. Closing the resource at the proper time is part of ownership.

| Interface | Typical use | Important boundary |
| --- | --- | --- |
| File | Byte-oriented persistent data | Partial writes and durability semantics |
| Pipe | Byte stream between processes/threads | No inherent application frame boundaries |
| Socket | IPC or network communication | TCP stream segments do not preserve application messages |
| Shared memory | Efficient shared-data access | Synchronization and ownership needed |
| poll/select | Readiness across descriptors | Readiness does not necessarily mean a full message |
| epoll | Linux-specific scalable readiness mechanism | Not a native macOS API |

For a positive requested byte count, read returning zero for a normal stream represents EOF; a zero-count call is different. A negative result means inspect errno; EINTR may require retry according to operation semantics. Nonblocking EAGAIN/EWOULDBLOCK indicates temporary lack of readiness. Readiness and successful completion can differ because other threads or operations change resource state. Always define timeouts, termination, short I/O and shutdown behavior.

**Worked S5:** Two ten-byte messages are sent over TCP. The receiver might read 4,9,7 bytes. The first read is insufficient; after the second, the buffer holds 13 bytes, so parse the first ten and keep three pending; the final seven complete second frame. Application message boundaries must follow protocol framing, not receive call length.

**Worked S9:** Fixed 12-byte frame arrives as 5,4,3 bytes. Accumulate exactly 12 before interpreting fields. EOF after nine bytes is truncated record, not a valid frame. If the message has a length field, validate length and arithmetic before allocation or reading payload. See the [networking workbook](04_IoT_Firmware_and_Industrial_IoT.md) for a length-prefixed stream decoder.

### File-descriptor ownership: shared offsets versus separate opens

Imagine a Linux sensor gateway reading a saved, immutable six-byte log containing `abcdef`. A **file descriptor (FD)** is the process-local handle; an **open file description (OFD)** is the kernel's open-instance state, including the current byte offset and file status flags. The stored file is a separate object. Two handles can refer to the same open instance; two separate opens of the same file normally create separate instances.

- `open()` creates a new OFD; `dup()` creates another FD pointing to the existing OFD. For ordinary seekable regular files, successful sequential reads advance the shared offset by the actual number of bytes returned.
- `pread()` reads at a specified byte offset without advancing the OFD's current offset. It can return short or fail and requires a seekable object; it is not a solution for pipes or sockets.
- `close()` releases the caller's descriptor, not every other descriptor referring to the same open instance. The numeric handle may be allocated again, so it is not a permanent identity. Coordinate shutdown and ownership rather than closing a handle while another worker may use it.

**Worked trace (single process, no concurrent modifications, illustrative FD numbers).** A and B share one OFD; C is an independent open of the same file.

| Operation | Returned bytes / outcome | A offset | B offset | C offset |
| --- | --- | ---: | ---: | ---: |
| A=open(file), B=dup(A), C=open(file) | three handles, two OFDs | 0 | 0 | 0 |
| read(A, 2) | ab | 2 | 2 | 0 |
| read(B, 1) | c | 3 | 3 | 0 |
| pread(B, 2, offset=0) | ab | 3 | 3 | 0 |
| read(C, 2) | ab | 3 | 3 | 2 |
| close(A) | A invalid, B still usable | — | 3 | 2 |
| read(B, 2) | de | — | 5 | 2 |

The example uses conceptual read calls; real C calls also supply a buffer and check each return value. If a new `open()` reuses A's old integer, that number now refers to a new OFD at offset zero. Keeping a stale copy of the integer can therefore cause a worker to read from the wrong resource.

**Flags and leakage.** `O_NONBLOCK` is an OFD status flag, so changes to it can affect duplicates (it does not make ordinary regular-file I/O reliably nonblocking). `FD_CLOEXEC` is a per-descriptor flag; plain `dup()` does not copy the close-on-exec setting. On Linux, prefer requesting `O_CLOEXEC` at creation (or an atomic close-on-exec duplication operation) when a handle should not be inherited by a subsequently executed program. Setting it later can race with process creation in a multithreaded program. Close-on-exec does not close the handle merely because of a fork, and it does not replace ordinary descriptor cleanup or access controls.

**Independent practice.** In a disposable local directory or VM with synthetic bytes only, predict and test the trace, then repeat with two separate opens instead of a duplicate. After reading two bytes from A, a separate B starts at zero and returns ab on a two-byte read, whereas a duplicate starts at two and returns cd. Include EOF, invalid-handle errors when the integer has not been reused, and a deliberate wrong-offset comparison. For an indexed log reader, explain why positional I/O may fit better than shared sequential offsets. Do not treat FD reuse or a concurrent close as a safe synchronization protocol.

Primary Linux interface references: [open(2)](https://man7.org/linux/man-pages/man2/open.2.html), [dup(2)](https://man7.org/linux/man-pages/man2/dup.2.html), [pread(2)](https://man7.org/linux/man-pages/man2/pread.2.html), [close(2)](https://man7.org/linux/man-pages/man2/close.2.html). Check the actual target's semantics for special devices, errors, and descriptor lifetimes. The trace models ordinary sequential file reads; it does not measure OS or hardware timing.

### Executable short-read model using a pipe

This POSIX C example creates a local pipe, sends a 12-byte record in pieces, closes the writer, then reads with maximum request size five. The helper does not busy-wait for nonblocking I/O.

```c
#include <errno.h>
#include <stddef.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

static int write_all(int fd, const unsigned char *src, size_t n) {
    size_t sent = 0u;
    while (sent < n) {
        ssize_t rc = write(fd, src + sent, n - sent);
        if (rc < 0 && errno == EINTR) continue;
        if (rc <= 0) return -1;
        sent += (size_t)rc;
    }
    return 0;
}

static int read_frame(int fd, unsigned char *dst, size_t n) {
    size_t received = 0u;
    while (received < n) {
        size_t remaining = n - received;
        size_t chunk = remaining < 5u ? remaining : 5u;
        ssize_t rc = read(fd, dst + received, chunk);
        if (rc < 0 && errno == EINTR) continue;
        if (rc < 0) return -1;
        if (rc == 0) return received == 0u ? 0 : -2;
        received += (size_t)rc;
    }
    return 1;
}

int main(void) {
    int fds[2];
    const unsigned char input[12] = "abcdefghijkl";
    unsigned char output[12] = {0};
    if (pipe(fds) != 0) return 1;
    if (write_all(fds[1], input, 5u) != 0 ||
        write_all(fds[1], input+5u, 4u) != 0 ||
        write_all(fds[1], input+9u, 3u) != 0) {
        close(fds[0]); close(fds[1]);
        return 1;
    }
    if (close(fds[1]) != 0) {
        close(fds[0]);
        return 1;
    }
    int frame = read_frame(fds[0], output, sizeof output);
    int eof = read_frame(fds[0], output, sizeof output);
    int close_status = close(fds[0]);
    if (frame != 1 || eof != 0 || close_status != 0 ||
        memcmp(input, output, sizeof input) != 0) return 1;
    puts("PASS: complete bounded frame and EOF");
    return 0;
}
```

This is a small, blocking, local pipe exercise with a known finite writer. The sender writes only 12 bytes, below ordinary supported pipe buffering in the target learning environment. An interactive or nonblocking service needs timeout/readiness handling, safe resource bounds and an appropriate cancellation/shutdown policy. Do not extend this into an indefinitely blocking event loop without defining termination.

### Nonblocking reads: readiness, hang-up and a single timeout budget

A Linux gateway may read observations from a local pipe whose writer can pause or exit. This exercise uses an anonymous pipe, one owner of its read descriptor, and a fixed four-byte record. It is separate from the blocking 12-byte example above. Configure the read descriptor for nonblocking I/O and maintain a four-byte staging buffer with a count of valid bytes. Returning to the event loop must not reset that count.

The [Linux poll(2) manual](https://man7.org/linux/man-pages/man2/poll.2.html) distinguishes the requested event mask (events) from the returned event mask (revents). Polling reports whether to attempt I/O; it does not report a byte count or promise a full record. One descriptor can report several flags at once, so test individual bits rather than comparing the whole mask with a single flag.

| Reported condition | Action in this pipe exercise |
| --- | --- |
| poll returns positive | Inspect revents for each descriptor; the return value counts descriptors reporting events, not bytes. |
| POLLIN | Attempt a nonblocking read of the remaining buffer space. |
| POLLHUP, possibly together with POLLIN | The writers have gone away; drain outstanding bytes and classify the eventual end of stream rather than discarding the data. |
| POLLNVAL or unexpected POLLERR | Follow the descriptor-specific error/cleanup policy. Here, stop with an error and do not emit an incomplete record. |
| poll returns zero | Waiting interval expired; check the original operation's deadline. |
| poll or read fails with EINTR | Reassess the deadline and cancellation state before retrying. Do not erase previously collected bytes. |
| read returns a positive count | Increase the staging count by the returned value. When full, deliver one record and reset count to zero. |
| read fails with EAGAIN/EWOULDBLOCK | No data can be obtained without waiting at this moment; return to readiness waiting, not a tight read loop. |
| read returns zero after a positive request | End of stream. If count is zero, report clean EOF; otherwise report TRUNCATED and discard the unfinished record. |

Use the [read(2) manual](https://man7.org/linux/man-pages/man2/read.2.html) for the signed return value and error codes. Inspect errno only on error; casting -1 to an unsigned byte count is a bug. Limit read requests to available staging space, never call with a zero count to detect EOF, and check the deadline between reads even when data keeps coming. An event loop serving multiple descriptors may also need per-visit work limits for fairness.

**Worked trace.** Attempt the next record beginning at monotonic time 100 ms with a 50 ms budget, so the deadline is 150 ms. In this illustrative trace, the writer closes after making all four bytes available. The policy accepts completion observed before the deadline and terminates the operation with TIMEOUT if the deadline is reached first.

| Time | Observation | Valid staged bytes after handling | Time left |
| --- | --- | --- | ---: |
| 100 | Start, ask poll to wait up to 50 ms | None | 50 ms |
| 108 | poll fails with EINTR | None | 42 ms |
| 120 | POLLIN; read returns two bytes A,B | A,B | 30 ms |
| 128 | Tested nonblocking read with writer still open returns EAGAIN | A,B | 22 ms |
| 132 | POLLIN and POLLHUP together; read returns C,D | Emit A,B,C,D; count=0 | 18 ms |
| 133 | Nonblocking read requests four bytes; returns zero | Clean EOF | 17 ms |

The original operation completed one valid record. Its remaining pipe data was consumed before EOF. Closing immediately on the HUP flag would have lost C,D; trying to decode the two-byte prefix would have produced an invalid record. If no additional bytes ever arrive and the writer remains open, the deadline remains 150 ms even after EINTR or a short read. Passing the original 50 ms again at 120 ms would instead allow a single wait until 170 ms.

**Time accounting.** Use a monotonic clock to form the deadline once (check arithmetic and units); recompute the positive remaining interval before every wait or retry. For a finite poll timeout in integer milliseconds, round a positive fractional millisecond up and cap it to INT_MAX rather than risking a negative timeout. A zero remaining interval should trigger the declared timeout policy before another wait. Recheck after poll/read because scheduling and clock granularity can delay a wakeup, and decide how to treat data consumed but not delivered before a deadline; this example discards the incomplete staging buffer and ends the stream operation on timeout, rather than silently restarting at a new record boundary. On Linux, CLOCK_MONOTONIC excludes system suspension; if timestamps must include suspension, choose an appropriate clock and document the semantics (see [clock_gettime(2)](https://man7.org/linux/man-pages/man2/clock_gettime.2.html)). This bounds the requested wait budget, not OS scheduling latency or MCU worst-case response time.

**Independent practice:** Trace a second stream in which the writer supplies three bytes X,Y,Z and then exits. A nonblocking read returns 1 followed by 2 with HUP present, followed by zero; classify each state. For a separate 30 ms record timeout starting at 200 ms, calculate the next maximum wait after EINTR at 211 ms and after temporary lack of data at 229 ms.

<details><summary>Answers and verification plan</summary>

Pending counts are 1, then 3, then TRUNCATED at EOF; emit no record. The remaining budgets are 19 ms and 1 ms, respectively, and the deadline stays 230 ms. First implement a mock byte-source model which treats read results and time as explicit input. Compare emitted complete records with an independent grouping of the accepted byte sequence. Test empty EOF, 1–3 byte truncated EOF, exactly one record, two records, several short reads, EINTR, empty nonblocking EAGAIN, simultaneous readable/hang-up, and deadline expiration when repeated events arrive. Deliberately handle HUP by discarding the remaining data or reset the deadline after EINTR; tests should reject both. Then use a disposable Linux local pipe with controlled writes, nonblocking flags and actual poll observations; record environment, event flags, requested wait, monotonic elapsed time and results. An abstract trace is not evidence of actual system-call ordering, socket behavior or driver timing.

</details>

### Replace a configuration file: visibility is not durability

A Linux gateway stores a small synthetic sensor configuration (for example, a sampling interval and schema version). It must not silently report "saved" if the replacement is incomplete. **Atomic visibility** concerns what readers see while the system is running; **durability** concerns what survives a crash or power loss. They are different requirements.

For one writer, an existing durable file, a private trusted local directory, and a filesystem/storage combination supporting the required synchronization, use a separate temporary file in the **same directory**. Make its name unique (for example, safely created with `mkstemp()`); check permissions and required metadata before publication. Encode and validate the complete new configuration before saving. This example concerns a single file, not a multi-file transaction, sensitive health data handling, or a database.

| Stage | Purpose | What to do if the operation fails |
| --- | --- | --- |
| Create temporary file | Avoid modifying the current configuration in place | Report failure, preserve existing configuration |
| Write all bytes to temporary file | Handle actual positive write counts, not merely requested lengths | Stop on unrecoverable I/O error or lack of progress; do not publish a partial file |
| Synchronize temp file with `fsync(fd)` | Request persistence of data and necessary file metadata | Do not publish on error |
| Close and check temp file | Catch deferred I/O errors before publication | Report failure; do not blindly retry Linux `close()` on the same integer |
| Rename temporary file over target | Publish the new file at the target pathname | Report error, reconcile uncertain state if applicable; do not assume success |
| Synchronize directory FD with `fsync(dir_fd)` | Request persistence of the changed directory entry | New file may be visible, but persistence is unconfirmed; report that distinction |

Only acknowledge a successful save after the required stages succeed. `write()` may accept fewer bytes than requested; continue from the actual offset, with a documented bounded policy for recoverable interruptions and zero progress. Using `FILE *` instead introduces a user-space buffer: check `fflush()` before synchronizing the underlying descriptor. A successful `close()` does not substitute for synchronization. See the Linux man-pages project's [write(2)](https://man7.org/linux/man-pages/man2/write.2.html), [fsync(2)](https://man7.org/linux/man-pages/man2/fsync.2.html), and [close(2)](https://man7.org/linux/man-pages/man2/close.2.html).

On a suitable local filesystem, successful [rename(2)](https://man7.org/linux/man-pages/man2/rename.2.html) replacement switches the destination name atomically for live lookups; a reader that already opened the old file can still have an FD for that old object. Rename does not itself promise crash persistence. After successful rename but failed directory synchronization, do not promise the old file remains in place or claim that rolling back is harmless. Report the uncertain persistence outcome, preserve diagnostics, and re-open and validate on recovery. Use a controlled cleanup policy for abandoned temporary files.

**Trace exercise (a deliberately simplified crash model).** Start with durable old bytes O; new bytes N consist of six bytes. Write calls return 2, 1, 3, so the offsets are 2, 3, 6. Assume the model preserves a durable old namespace until rename, permits old or new namespace recovery after rename but before directory sync, and makes successful file/directory sync effective. These are model assumptions, not portable guarantees for every filesystem or device.

| Crash boundary | Target visible just before crash | Model's recovered target | Acknowledged? |
| --- | --- | --- | --- |
| After two bytes written to temp | O | O | No |
| After temp complete and synced, before rename | O | O | No |
| After rename, before directory sync | N | O or N, both complete | No |
| After directory sync, before success response | N | N | No |
| After success response | N | N | Yes |

A caller may receive no response even when the new value has become durable. To retry safely, design a suitable idempotent configuration operation (repeating the intended setting has the same logical effect), rather than blindly toggling a value. At restart validate length, version, fields and any integrity checks before applying the configuration. A checksum can detect some corruption; it is not authentication.

**Independent practice:** use a disposable folder and mock call outcomes before a Linux-only lab. For six bytes, write returns 2, 1, then error: the published file must not be intentionally replaced. For complete writes followed by file-sync error, no rename; for completed rename with directory-sync error, report visible-but-unconfirmed rather than old or saved. Test permission/disk-space failures and a short-write mutant. Predict the crash table again with an early-success mutant that acknowledges on rename; an old recovered version would violate its promise. A process-kill test can check user-space interruption and restart logic, but it cannot demonstrate storage behavior under actual power loss (the kernel/page cache can survive). For real durability evidence identify kernel/filesystem, mount options, storage cache/power-loss protection and sync behavior, then test an isolated target with an appropriate crash or power-fault harness. [Linux 6.8 ext4 documentation](https://docs.kernel.org/6.8/admin-guide/ext4.html) describes filesystem-specific mitigation for some unsynced replacements; do not depend on such heuristics across filesystems. On macOS or network filesystems, recheck the platform's actual APIs and failure semantics.

### Linux vs macOS

macOS supports many portable C and POSIX APIs, so basic process, file, socket, mutex and pipe exercises can begin there. However, epoll, Linux-specific /proc, Linux device trees, kernel modules and Linux driver interfaces are not macOS facilities. Use a suitable disposable Linux VM or documented remote environment for these exercises. Do not run Linux kernel commands blindly on your native Mac. Raising a normal Linux/macOS thread priority does not by itself prove hard real-time timing.

<a id="s5"></a>

## 10. Embedded Linux system build, boot and deployment

Embedded Linux systems commonly include early firmware/bootloader, a kernel with drivers, hardware description data where required, and a root filesystem. Init starts user-space services. The boundary between each startup component depends on the target boot architecture.

```mermaid
flowchart LR
  A["Reset and boot firmware"] --> B["Bootloader"]
  B --> C["Kernel and hardware description"]
  C --> D["Root filesystem"]
  D --> E["Init and system services"]
  E --> F["Application"]
```

| Component | Role |
| --- | --- |
| Boot firmware / bootloader | Perform necessary early initialization and load the next component |
| Kernel | Scheduling, virtual memory, device access, filesystems, networking |
| Device tree | Describe hardware that cannot necessarily be self-enumerated |
| Root filesystem | Executables, libraries, configuration, init/service data |
| Init system | Start and supervise user-space services under configured policy |
| Toolchain | Compiler, assembler, linker, libraries, tools matched to target |
| Buildroot | Generate embedded Linux system components from reproducible configuration |
| Yocto Project | Framework for constructing customized Linux distributions and images; not another name for Buildroot |

Device tree supplies data-driven hardware description and bindings, not the peripheral driver's implementation. A driver reads matched properties and uses kernel facilities to operate the device. Avoid treating device tree properties as unrestricted universal register operations.

### Cross-compilation and ABI

**Worked S7:** A Mac-built arm64 Mach-O executable cannot be assumed runnable on an arm64 Linux board. The instruction set may match, but OS ABI, executable format, system calls, dynamic linker and libraries must also match. Even two Linux systems using different architectures or target libc configurations can require different executables.

For an illustrative C project:

```text
Host C source + headers
    -> selected target compiler
    -> target object files
    -> linker and target sysroot
    -> target executable
    -> target loader and libraries
```

A cross-toolchain prefix and sysroot select the intended architecture and development headers/libraries. Linkers may report missing symbols or wrong object types; understand whether the error is a compile, link, loader or runtime problem. Inspect artifacts with appropriate commands such as file or readelf (available in Linux toolchain environments). On macOS, local artifact tooling is different; use tools matching the file format and target.

### Buildroot workflow

Read the official [Buildroot manual](https://buildroot.org/downloads/manual/manual.html). Use a supported Linux build host and an explicitly documented board or QEMU configuration. Save the Buildroot version, defconfig, board-specific settings, source hashes/versions, overlays, custom package definitions, and the build command. Buildroot supports customization and external trees; which layout is appropriate depends on version and project.

A saved SD-card image alone is not a reproducible system build. Document how to generate, boot and recover the image. QEMU emulates a chosen machine model and supported device facilities; a random Raspberry Pi image may not be compatible. Select a supported configuration rather than assuming emulation covers physical peripherals.

### Mac-first progression

The published Spring 2026 ECEN 5713 page indicated an x86-64 host requirement at that time. It is not a guarantee of Spring 2027 requirements. An ARM64 Linux VM on an M2 can support many Linux concepts, but confirm actual course/SDK architecture and lab resources. Start native C, then user-space Linux, then a documented Linux image workflow.

<a id="linux-drivers"></a>

## 11. Linux drivers, kernel context and user-space responsibilities

A driver translates device operations into appropriate kernel interfaces. User space should normally use documented interfaces and permission controls rather than treat kernel pointers as ordinary user pointers.

```mermaid
flowchart LR
  A["User process"] -->|read, write, ioctl or subsystem API| B["Kernel interface"]
  B --> C["Driver and subsystem"]
  C --> D["Bus or device abstraction"]
  D --> E["Hardware"]
```

Linux driver APIs evolve. Use kernel documentation for the version and subsystem actually targeted. Distinguish driver probe/bind, initialization, runtime access, interrupt handling, power management and removal/cleanup. A device file may be exposed by a driver or subsystem; it is not necessarily a memory-mapped device itself.

| Context concern | Reason |
| --- | --- |
| May the current context sleep? | Some interrupt/atomic contexts forbid blocking operations |
| Which lock is held? | A sleeping operation while holding an unsuitable lock may violate kernel rules |
| Which address space is used? | User pointers require appropriate kernel APIs/checks |
| How is data transferred? | Copy, mapping and DMA have distinct constraints |
| What can happen during removal? | Pending operations and references must be safely handled |
| Which privilege is required? | Loading drivers and configuring systems can be consequential |

An application driver boundary and a kernel driver boundary are different. Start with a user-space program in a disposable VM, learn file descriptors and error paths, then review kernel driver code and subsystem documentation. Do not load unknown modules or modify an active system to learn an API.

### Failure-case checklist

- Device discovery fails: inspect supported configuration, device description and documented logs.
- Open fails: distinguish missing device, permissions and busy state.
- Read returns short, EOF or error: follow interface contract rather than assuming complete data.
- Interrupt completes late: validate request ownership/generation and timeout policy.
- Device removal: stop pending work and safely release resources as documented.
- Power transition: preserve/reinitialize state according to target's driver and system policy.

<a id="s6"></a>

## 12. Reliability, update, and timing evidence

Reliable software must handle malformed input, unexpected hardware status, race-free shutdown, controlled retries and incomplete updates. A checksum only detects certain corruption; a digital signature verified under an authorized key policy establishes a different kind of authenticity/integrity. Use the [networking/security workbook](04_IoT_Firmware_and_Industrial_IoT.md) for lifecycle and OTA design.

**Worked S8:** A planned A/B image layout includes two 64 MiB images: 128 MiB for images alone. Bootloader, metadata, boot-control state, data/logs, erase alignment and reserve require additional storage; a 128 MiB flash is not enough just because the images sum to 128. A physical update requires supported bootloader, authenticated validation, safe metadata update and recovery policy. Do not infer a fully secure OTA from a slot diagram.

An interrupted update may leave a partial inactive image. A candidate must be verified before activation, and a trial boot must have defined health criteria and recovery. Rollback/fallback policy must not authorize a prohibited version. Use an abstract state model and a safe controlled target when progressing from theory to hardware.

### Measure timing and resource usage

| Evidence | Record |
| --- | --- |
| Scheduler simulation | Model assumptions, horizon, algorithm and event trace |
| Host concurrency | OS, hardware/VM, compiler flags, workload and contention |
| RTOS target | Board/clock, port/version, tick, priorities, queue/stack settings |
| Deadline | Precise release and completion definitions, miss count, target |
| Latency | min, median, percentile method, observed max, sample count |
| Stack and memory | Map/configuration, measured peak analysis, interrupt nesting |
| Reproduction | Source revision, command, raw logs and analysis script |

A million observed jobs without a miss are useful evidence but not a proof for the next job. A p99 measurement is not a WCET. Simulation is a mathematical model, host workloads are affected by host scheduling, and physical boards have additional hardware behavior. Report them separately.

<a id="labs"></a>

## 13. Laboratory progression and worked answers

### Projects

| Milestone | Deliverable | Acceptance |
| --- | --- | --- |
| Portable core | C library, status contract, deterministic tests | Valid and invalid input cases pass |
| Concurrency | Mutex/atomic demonstration | Preserved invariant; clean error handling |
| Scheduler model | RM/EDF and response-time calculations | Hand-example traces and miss cases match |
| Bounded queue | Producer/consumer or event model | Overflow policy, count bounds and shutdown behavior |
| Linux service | Local frame parser and file/socket/pipe handling | Short reads, EOF, retry and timeout contracts |
| Embedded image | Documented Buildroot/QEMU or supported target workflow | Reproducible configuration and boot evidence |
| Board integration | Real sensor/RTOS or Linux adapter | Bus, timing, error, target memory and logs measured |

The existing [Projects](Projects.md) specifies P1, P2, P3 and P8 directions. Full projects are planned until independently implemented and tested. Use the original code examples as references, not as your own claimed portfolio implementation.

### Conceptual and quantitative questions

1. A one-slot-reserved ring has N=16. What is usable capacity?
2. A TCP sender transmits 100 bytes; the receiver's read returns 30. Is this necessarily packet loss?
3. Why is calling a sleeping API in an ISR or while holding an inappropriate spinlock problematic?
4. Why is a mutex not sufficient to rule out deadlock?
5. For tasks (C,T)=(1,5),(2,10), calculate U and the low-priority response with B=0, D=T.
6. If D for one task becomes 2 ms while T stays 10 ms, can the EDF implicit-deadline U<=1 result be applied unchanged?
7. A task releases at t=20, executes 3 ms, waits 4 ms, then finishes. D=6. What are R and deadline status?
8. A FIFO receives 200/s and stalls 0.25 s. How many records and payload bytes at 16 B/record?
9. In the timing trace, explain why sampled maximum response is not a WCET or proof of all future deadlines.
10. Why is an arm64 Mac binary not automatically executable on an arm64 Linux target?
11. Why is device tree not the same as driver code?
12. What test evidence is required before claiming reliable recovery from an interrupted firmware update?

<details><summary>Answers</summary>

1. Fifteen.
2. No: TCP is a stream. Continue receiving, using protocol framing and handling EOF/timeout.
3. These contexts can restrict sleeping or task rescheduling; violating the rules may cause deadlock or kernel failure.
4. Locks provide mutual exclusion, not guaranteed acquisition ordering or progress. Define lock order and bounded handling.
5. U=1/5+2/10=0.4. Low R starts 2, becomes 2+ceil(2/5)×1=3, then 3. It meets D=10 under the model.
6. No. Its implicit-deadline assumption fails; use an applicable demand/response analysis.
7. R=3+4=7 ms from release; absolute deadline=26 and completion at 27, so it misses.
8. Approximately 50 records and 800 payload bytes, plus metadata and phase/burst margin.
9. Execution varies across paths, timing and interference; finite observations do not establish a bound.
10. ISA is only one requirement; executable format, OS ABI, loader and libraries must match.
11. It describes hardware and configuration; driver code implements the device interaction.
12. A defined authenticity and version policy, recovery-state tests with controlled interruptions, and actual target evidence with relevant storage/bootloader behavior. A model does not prove board-level recovery.

</details>

<a id="sources"></a>

## 14. Open courses and primary documentation

| Source | Study direction |
| --- | --- |
| [Operating Systems: Three Easy Pieces](https://pages.cs.wisc.edu/~remzi/OSTEP/) | Processes, virtual memory, concurrency introduction, locks, condition variables and persistence. The lost-update example above uses independently chosen values. |
| [Liu & Layland, 1973](https://www.cs.ru.nl/~hooman/DES/liu-layland.pdf) | Original scheduling model, fixed priority and deadline-driven results; study assumptions before theorem use. |
| [Baruah/Burns/Davis, RTSS 2011 author slides](https://www-users.york.ac.uk/~rd17/papers/RTSS2011_MC_slides.pdf) | Response-time recurrence in stated model; a blocking term requires an applicable bounded-blocking model. |
| [FreeRTOS mutexes](https://www.freertos.org/Documentation/02-Kernel/02-Kernel-features/02-Queues-mutexes-and-semaphores/04-Mutexes), [task notifications from ISR](https://freertos.org/Documentation/02-Kernel/04-API-references/05-Direct-to-task-notifications/07-xTaskNotifyFromISR), [queue receive from ISR](https://www.freertos.org/Documentation/02-Kernel/04-API-references/06-Queues/10-xQueueReceiveFromISR) | Priority inheritance, task ownership and version/port-specific ISR operations. |
| [Zephyr native_sim](https://docs.zephyrproject.org/latest/boards/native/native_sim/doc/index.html) | Linux simulation environment and distinction between simulation and target timing. |
| [POSIX specification](https://pubs.opengroup.org/onlinepubs/9799919799/) | Portable process, thread, synchronization and I/O APIs. |
| [Clang ASan](https://clang.llvm.org/docs/AddressSanitizer.html) | Supported memory bug detection and limitations. |
| [Buildroot manual](https://buildroot.org/downloads/manual/manual.html), [Yocto Project documentation](https://docs.yoctoproject.org/) | Build/target system construction and customization. |
| [QEMU Arm system documentation](https://www.qemu.org/docs/master/system/target-arm.html) | Supported machine models and emulation limits. |
| [Linux driver basics](https://docs.kernel.org/driver-api/basics.html), [Linux and devicetree](https://docs.kernel.org/devicetree/usage-model.html) | Kernel context and data-driven hardware configuration. |
| [Public ECEN 5713 course site](https://sites.google.com/colorado.edu/ecen5713/home) | Historical course scope and host requirement; confirm current term. |

Examples and exercises are original teaching material, not commercial textbook question reproductions. The earlier host examples passed debug/release testing; this chapter's runnable examples are designed for a compatible C/POSIX and Python host. No Linux image boot, physical RTOS scheduling guarantee, kernel-driver deployment or measured hardware performance is asserted.
