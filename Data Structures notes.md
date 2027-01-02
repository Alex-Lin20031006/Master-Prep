# Data Structures and Algorithms for Embedded Systems

**From choosing a data representation to bounded-memory, testable algorithms**

[Computing foundations and C/C++](C_Programming_and_Debugging.md) · [Study roadmap](README.md)

> [!NOTE]
> Begin with small diagrams and Python as an executable model. Then implement the important structures in C, where ownership, bounds, capacity and integer types become visible. This independent workbook uses original worked examples unless a public source is identified.

## 1. Data, operations, and abstract data types

Data is the information a program manipulates. A data structure organizes that information and its relationships. An algorithm is a sequence of steps that transforms or queries information. The **abstract data type (ADT)** describes allowed operations; the implementation describes how they work. A stack, for example, may be implemented with a fixed array or a linked list.

| Term | Meaning | Example |
| --- | --- | --- |
| Element | An item in a structure | A sensor sample |
| Index | Position | Sample at index 0 |
| Key | Identity or comparison value | Sensor ID |
| Value | Content associated with a key | Latest reading |
| Node | Data and connections | Linked-list item |
| Pointer/reference | Identifies another object | Next node |
| Invariant | Required property after every valid operation | Count cannot exceed capacity |

Choose the structure by listing common operations, their frequency, the maximum input size, and resource limits. Fast index access does not imply fast search by an arbitrary key.

## 2. Complexity and resource bounds

Let n be the number of items. Time complexity analyzes how work grows with n; space complexity analyzes memory use. Big O expresses an asymptotic upper bound; Theta expresses asymptotically matching lower and upper bounds. Neither is the actual runtime in seconds.

| Growth | n=8 | n=1024 | Example under stated assumptions |
| --- | ---: | ---: | --- |
| O(1) | constant | constant | Valid array index |
| O(log n) | 3 | 10 | Binary search in sorted random-access data |
| O(n) | 8 | 1024 | Scan all samples |
| O(n log n) | 24 | 10240 | Merge sorting |
| O(n²) | 64 | 1048576 | All pair comparisons |

These numbers are growth scales, not exact operation counts. Worst-case analysis bounds the most expensive legal input. Average-case analysis assumes a distribution. Amortized analysis divides a sequence's total cost across operations without requiring a random distribution.

**D1:** n iterations with three constant actions each perform 3n operations: Theta(n). Two nested n-length loops perform n². Two sequential n-length loops perform 2n.

**Extended example.** Doubling array capacity from 1 to 2, 4, 8 and 16 copies at most 1+2+4+8=15 previous items over the first 16 append operations, but the resize that copies 8 items is expensive on its own. The amortized cost is constant; the individual resize is not. This matters in systems with deadlines. A static bounded queue guarantees no allocation during normal pushes at the cost of fixed memory usage.

A low asymptotic cost does not prove deadline compliance: cache misses, memory layout, branches, allocation and synchronization have real costs. Benchmark representative and adversarial inputs on the intended target. Use a worst-case execution model where timing guarantees matter.

## 3. Arrays, dynamic arrays and linked lists

```mermaid
flowchart TD
  A["Contiguous array"] --> B["Direct indexed access"]
  A --> C["Middle insertion moves items"]
  D["Linked list"] --> E["Each node stores a link"]
  E --> F["Find a position by traversal"]
  E --> G["Relink at a known predecessor"]
  classDef arrayBranch fill:#DBEAFE,stroke:#2563EB,color:#10223D;
  classDef listBranch fill:#DCFCE7,stroke:#15803D,color:#143B24;
  class A,B,C arrayBranch;
  class D,E,F,G listBranch;
```

| Operation | Dynamic array | Singly linked list |
| --- | --- | --- |
| Read index i | O(1) | O(n) worst case |
| Search unsorted key | O(n) | O(n) |
| Insert in middle in order | O(n) | O(1) given predecessor; search extra |
| Append | Amortized O(1); resize O(n) | O(1) with tail pointer |
| Memory | May reserve extra capacity | Per-node link and allocation overhead |

**D2:** Insert 15 at index one of [10,20,30,40]. Move 40,30,20 one slot right and write 15. In a linked list, with a pointer to the 10 node already available, connect new node to 20 then reconnect 10 to new node. If only the target value 30 is known, locating its predecessor still takes work.

```python
values = [10, 20, 30]
values.append(40)
values.insert(1, 15)
assert values == [10, 15, 20, 30, 40]
assert values[2] == 20
```

Python lists are dynamic containers, not C arrays. C arrays do not automatically expand. Linked-list nodes on a heap may have worse locality than contiguous arrays. On a resource-constrained target, consider fixed pools, arrays of indices, or a bounded data structure before using unbounded allocation. An array of record structs (AoS) may be convenient for reading whole records; separate arrays (SoA) may suit processing one field over many records. Measure rather than assume.

### C insertion exercise

Given a capacity-five integer array holding four elements, insert a value at any index from zero to count inclusive while preserving order. Specify what happens when full, count is invalid, or insertion index exceeds count. Move items from the back toward the insertion point to prevent overwriting unread values.

<details><summary>Solution reasoning</summary>

Validate capacity, count and index before mutation. Starting at i=count, while i>index assign array[i]=array[i-1], then decrement i. Store value at index and increment count. The worst case moves count old items; appending moves none.

</details>

## 4. Stack, queue and deque

A stack is last-in, first-out (LIFO), like a pile of plates. A queue is first-in, first-out (FIFO), like people waiting in line. A deque supports addition and removal at either side. These are interface rules, not a compulsory implementation.

| Structure | Operations | Common application |
| --- | --- | --- |
| Stack | push, pop, peek | Undo, call frames, DFS |
| Queue | enqueue, dequeue | Work pending, BFS, device input |
| Deque | push/pop at both sides | Sliding-window maximum, bidirectional work queue |
| Priority queue | insert, peek/remove best priority | Scheduler or graph algorithm |

```python
from collections import deque
stack = []
stack.append("A")
stack.append("B")
assert stack.pop() == "B"
queue = deque(["A", "B"])
assert queue.popleft() == "A"
```

A Python list pop(0) shifts the remaining objects, so it is O(n). A deque is designed for operations at its ends. An embedded ring buffer wraps a physical index without moving all remaining data. Define full and empty conditions before coding.

**D3:** Insert 1, insert 2, remove, insert 3, remove. A stack returns 2 and 3. A queue returns 1 and 2.

### FIFO with one reserved slot

A common single-threaded ring uses head as the next write index and tail as the next read index. In a physical array of N elements, empty means head == tail. Full means (head+1)%N == tail. This convention deliberately reserves one slot, so usable capacity is N-1. Other designs track a count or an additional state and can use all N slots.

```mermaid
flowchart LR
  A["Index 0"] --> B["Index 1"]
  B --> C["Index 2"]
  C --> D["Index 3"]
  D --> A
  T["Tail: next read"] --> B
  H["Head: next write"] --> D
  classDef occupiedCell fill:#DBEAFE,stroke:#2563EB,color:#10223D;
  class B,C occupiedCell;
```

For N=4 and tail=1, head=3, two elements occupy indices 1 and 2. One more insert at index 3 moves head to 0 and makes the queue full. The reference [firmware_core.c](ESE_Core/examples/firmware_core.c) illustrates this convention with eight physical slots and seven usable slots. It is single-threaded. For interrupt/task use, establish producer/consumer ownership and synchronization explicitly.

## 5. Hash tables

A hash function maps a key to a number used to select a bucket. Different keys can map to the same bucket; this is a collision. A hash function is not necessarily cryptographic encryption or even intended to resist adversarial inputs.

| Collision method | Mechanism | Concern |
| --- | --- | --- |
| Chaining | Store multiple entries per bucket | Long chains cost more |
| Open addressing | Probe alternative slots | Load factor, probing, deletion |
| Fixed direct table | Key directly selects slot | Feasible only for a small known key space |

Load factor alpha=n/m, where n is entries and m is buckets or slots. Expected O(1) lookup requires appropriate hashing, load and design assumptions; worst case can be O(n). Rebuilding a table can be costly and may allocate memory.

**D4:** h(k)=k mod 5. Keys 12,7,22 map to bucket 2. Finding the bucket is not enough: compare the full key. A linear probe with no deletions inserts at slots 2,3,4 respectively. Searching for 22 starts at 2 and must inspect all three positions. Removing key 7 by marking slot 3 as never used could make an unsuccessful lookup stop prematurely; a tombstone or other correct deletion scheme is needed.

```python
phone = {"Amy": "123", "Bo": "456"}
phone["Amy"] = "789"
assert phone.get("Amy") == "789"
assert phone.get("Unknown") is None
```

Hash maps suit caches, registries, and symbol tables. If you need ordered ranges, a balanced search tree may be more suitable. For only eight known sensor IDs, a direct indexed table may offer simpler and more predictable behavior.

### 5.1 Fixed-capacity linear probing: deletion, updates, and full-table behavior

Imagine a small firmware registry that maps a nonnegative sensor ID to its most recent status. An open-addressed table of capacity 5 uses home index `key % 5` and advances one slot at a time, wrapping from 4 to 0. Each slot has a separate state: **EMPTY** (never occupied since initialization), **LIVE** (contains a key and value), or **DELETED** (a tombstone). These tags are not reserved sensor values; key 0 and value 0 remain legal. Use a fixed-size table; never allocate or evict implicitly.

| Operation | Algorithm contract |
| --- | --- |
| Look up | Probe at most 5 slots; stop at matching LIVE key or EMPTY; skip DELETED. If no match after the entire table, report NOT_FOUND. |
| Delete | Locate the key, change LIVE to DELETED and decrement live count. Missing keys leave the table unchanged. Do not change the slot to EMPTY. |
| Insert or update | Remember the first DELETED index but continue searching for the key. If found, update its value without changing live count. On reaching EMPTY, insert into the remembered tombstone if present, otherwise the EMPTY slot. If all slots were probed without a match, reuse a remembered tombstone; otherwise return FULL without modifying anything. |

**Worked trace with a wrap and no EMPTY slot.** Insert (key,value) pairs (4,4), (9,9), (14,14), (19,19), (24,24), in that order. All home indices are 4. D denotes DELETED.

| Step | Slot 0 | Slot 1 | Slot 2 | Slot 3 | Slot 4 | Live count |
| --- | --- | --- | --- | --- | --- | ---: |
| Fill | 9:9 | 14:14 | 19:19 | 24:24 | 4:4 | 5 |
| Delete 9 | D | 14:14 | 19:19 | 24:24 | 4:4 | 4 |
| Put 14:140 | D | 14:140 | 19:19 | 24:24 | 4:4 | 4 |
| Put 29:290 | 29:290 | 14:140 | 19:19 | 24:24 | 4:4 | 5 |

Updating 14 probes 4, 0, 1; immediately inserting into tombstone 0 would create a duplicate 14. Inserting 29 probes 4, 0, 1, 2, 3, finds no match and reuses slot 0. In a full live table, updating an existing key is still possible; only insertion of a new key fails. If deletion had changed slot 0 to EMPTY, a lookup of 14 would incorrectly stop there. Valid EMPTY is a stopping point because no existing key could have passed it during insertion; a tombstone preserves that search path.

**Invariants and complexity.** Each live key appears exactly once and can be found from its home index before any EMPTY slot. Live count equals the number of LIVE slots. Track tombstone count separately: live load factor can be low while the non-EMPTY fraction is near 1, increasing unsuccessful-search cost. For a table of capacity m, increment a bounded index and wrap it to zero at m, and terminate after at most m probes. This is worst-case O(m) work, even if expected operations under suitable hashing and load assumptions are much faster. Do not infer a target timing guarantee from the bound alone. A rebuild into clean fixed workspace can remove tombstones, but must be explicitly budgeted; for a tiny known key domain consider direct indexing instead. This example is single-owner and single-threaded; concurrent ISR/task access needs a separately verified synchronization contract.

**Independent practice.** Start from the last row. Delete 24, then look up 19, then insert key 34 with value zero. Trace the probes, result status and live count before opening the answer. Also explain why a table with no EMPTY slot must have a probe limit.

<details><summary>Worked answer and implementation checks</summary>

Delete 24 probes 4, 0, 1, 2, 3, marks slot 3 DELETED and leaves four live entries. Looking up 19 probes 4, 0, 1, 2 and finds the unchanged value 19. Inserting 34 probes all five slots, reuses tombstone 3 and restores five live entries; its value 0 is not an error. A missing key cannot rely on eventually hitting EMPTY, so the fifth probe is the last one in this table. Implement this contract with arrays and explicit status values; compare every operation with an independent dictionary, including updated keys, collisions, first and last tombstone, all-DELETED state, capacity one, absent deletion, zero value, full new insert and wrap. Verify unique keys, lookup reachability, no mutation on FULL/NOT_FOUND, and the m-probe bound. Deliberately replace a DELETED slot with EMPTY or stop insertion at the first tombstone; your regression tests should reject both.

</details>

Concepts: [Open Data Structures, Linear Probing](https://opendatastructures.org/ods-cpp/5_2_Linear_Probing.html) and [MIT 6.006 Lecture 10, Open Addressing](https://ocw.mit.edu/courses/6-006-introduction-to-algorithms-fall-2011/a7f609148928e4a10653d3f3be03a2b5_MIT6_006F11_lec10.pdf). Both illustrate deletion markers and probing; this fixed-capacity, update-or-insert map uses an original example and an explicit termination rule rather than the textbook's resizing strategy.

## 6. Trees and priorities

A rooted tree has a root, parents, children, and leaves. Depth is the number of edges from root to node. Height is the maximum number of downward edges (some books use number of nodes; define your convention).

A binary tree has no more than two children per node. In a binary search tree (BST) with unique keys, all keys in a left subtree are smaller and all keys in a right subtree are larger.

```mermaid
flowchart TD
  A["8"] --> B["3"]
  A --> C["10"]
  B --> D["1"]
  B --> E["6"]
  C --> F["14"]
  classDef searchPath fill:#DCFCE7,stroke:#15803D,color:#143B24;
  class A,B,E searchPath;
```

**D5:** Search for 6: compare with 8, go left to 3, go right to 6. Inserting 1,2,3,4 into an ordinary BST may produce a chain and O(n) search. AVL and red-black trees maintain logarithmic height by additional bookkeeping and balancing.

### Recursion and traversal

A recursive function solves a smaller version of the same problem. Define a base case and show termination. Tree size is zero for an empty tree and 1 + size(left) + size(right) otherwise. Deep recursion uses stack space; a bounded iterative implementation may be necessary on an MCU.

| Traversal | Rule | Diagram output |
| --- | --- | --- |
| Preorder | Root, left, right | 8,3,1,6,10,14 |
| Inorder | Left, root, right | 1,3,6,8,10,14 |
| Postorder | Left, right, root | 1,6,3,14,10,8 |
| Level order | Visit by depth using a queue | 8,3,10,1,6,14 |

Inorder traversal of a BST visits keys in sorted order. This is not guaranteed for an arbitrary binary tree.

### Binary heaps

A binary min-heap is a complete binary tree with each parent no greater than its children. The root provides the minimum. Siblings and subtrees are not necessarily globally ordered. For zero-based array index i, children are 2i+1 and 2i+2 when present; a non-root parent is floor((i-1)/2).

| Operation | Binary min-heap |
| --- | --- |
| Peek minimum | O(1) |
| Insert/remove minimum | O(log n) |
| Search arbitrary key | O(n) in general |
| Bottom-up construction | O(n) |

A heap data structure is unrelated to the memory-allocation heap.

**Worked heap trace.** In heap array [2,5,7,9], insert 1 at index four. Compare with parent index 1 (5), swap; compare with parent index 0 (2), swap. The resulting heap [1,2,7,9,5] meets the parent ordering rule.

#### Worked heap removal: fixed capacity and equal-priority records

A **priority queue** returns the item with the best priority, not necessarily the oldest item. In this min-heap example, smaller numbers are more urgent. Suppose the array has a fixed capacity C and currently holds n records in indices [0,n). We must preserve both the heap property and the valid range. Return an explicit FULL status without changing the existing records when n=C; on removal, return EMPTY without reading index 0 or changing the caller's output when n=0.

To remove the minimum from a nonempty heap, save the root, move the last record to the root (if any remain), and reduce n. A **sift-down** repairs the heap by comparing with the smaller existing child and swapping only when that child precedes the current record. The chosen child's former subtree may now need repair, so continue from that index. Other subtrees remain heaps. Taking the larger child could leave the smaller child below a parent that is too large. See Morin's [Open Data Structures, §10.1](https://opendatastructures.org/ods-cpp/10_1_Implicit_Binary_Tree.html) for the array heap construction and analysis; this exercise deliberately uses fixed capacity rather than dynamic resizing.

| Action | Logical heap array | Explanation |
| --- | --- | --- |
| Start | [1,4,2,8,7,3,9] | Root is minimum; the entire array need not be sorted |
| Remove and replace | [9,4,2,8,7,3] | Return value 1; old last slot is now outside [0,n) |
| Compare children 4 and 2 | [2,4,9,8,7,3] | Exchange root with index 2 (smaller child) |
| Compare only child 3 | [2,4,3,8,7,9] | Index 2 has left child 5 but no right child; repair ends |

**Index safety in C.** Using a nonnegative index type such as size_t, check i < n/2 (integer division) before calculating left = 2*i+1. This condition guarantees the left child is within [0,n), so the calculation itself is representable. If left < n−1, there is a right child at left+1; otherwise do not read that slot. Only subtract one from n when n>0, and only compute the insertion parent when i>0. With capacity zero or one, the same guards handle empty/singleton without reading an invalid child. Capacity must represent actual allocated slots; a valid arithmetic index does not prove a pointer or allocation is valid.

A heap with priorities alone does not promise first-in-first-out order for equal priorities. One design is to store (priority, enqueue sequence, payload), compare priority first, then smaller sequence. The sequence is a unique, increasing logical ID in a single epoch; define a policy before it can wrap or be reused. Compare keys directly rather than subtracting them in a narrow signed type. This tie-break approach is also explained in the [Python heapq implementation notes](https://docs.python.org/3/library/heapq.html#priority-queue-implementation-notes). Do not compare arbitrary payloads or use a wrapping timer value as an unlimited sequence.

For five telemetry requests arriving A:2, B:1, C:1, D:3, E:1 (numbers are priorities), the extraction order with the stated tie-break is B, C, E, A, D. A request that arrives later with smaller priority can precede all waiting records; FIFO applies only within equal priority among pending records. A continuously replenished high-priority workload could starve a lower-priority record.

**Independent implementation.** Use a five-slot C array, no dynamic allocation. Implement push and pop with explicit status and test empty, singleton, full rejection, two children, only left child, duplicate priorities, and repeated fill/drain cycles. Independently compare the complete output with a linear-scan reference queue that selects the lowest priority and earliest arrival; after every change check the parent order and ensure no accepted record is lost or repeated. Reproduce the table above with a deliberately incorrect larger-child swap and observe that the invariant fails. Try a sixth request F:0 when the five items above are pending: FULL must preserve the original five. Explain why a separate cancellation/priority-update operation needs its own repair policy.

Sift-up/down uses at most the tree height in exchanges, so for n≥2 the work is O(log n) and fixed-array storage is O(C), with O(1) auxiliary state in an iterative algorithm. This does not establish actual execution time, thread safety, or a real-time scheduling guarantee. Compare a heap with a simple fixed array and linear minimum scan for the expected small queue sizes; measure target timing and account for synchronization separately.

## 7. Searching and sorting

Linear search scans every element until a match. Binary search eliminates half of a sorted random-access search space on each iteration. The interval [lo,hi) includes lo and excludes hi.

```python
def binary_search(a, target):
    lo, hi = 0, len(a)
    while lo < hi:
        mid = lo + (hi - lo) // 2
        if a[mid] < target:
            lo = mid + 1
        else:
            hi = mid
    return lo if lo < len(a) and a[lo] == target else -1

assert binary_search([2, 5, 9, 12, 17], 12) == 3
assert binary_search([], 12) == -1
assert binary_search([2, 5, 9], 7) == -1
assert binary_search([1, 1, 1], 1) == 0
```

**D6:** Search 12 in [2,5,9,12,17]. Start [0,5), mid=2, value 9; set lo=3. In [3,5), mid=4, value 17; set hi=4. In [3,4), mid=3, value 12; set hi=3. The interval is empty; confirm a[3]==12. This implementation returns the first matching index because it finds a lower bound; it requires sorted input.

### Search boundaries, repeated keys, and time ranges

A binary search for one matching value is not enough when a sorted sensor log can contain several records with the same timestamp. Suppose a read-only snapshot has timestamps [10, 12, 12, 12, 15, 21] in arbitrary integer time units. We need **insertion points**, which are positions between elements. A position of n is legal even though a[n] is not a valid element.

| Boundary | For an ascending integer array | Interpretation |
| --- | --- | --- |
| Lower bound L | First position with value >= x, or n | Number of elements strictly below x |
| Upper bound U | First position with value > x, or n | Number of elements at most x |
| Equal range [L,U) | All occurrences of x | Count U−L; absent if L=U |

For x=12, the unchanged array is partitioned into [10], [12,12,12], and [15,21]. L=1 and U=4, so there are three matching records at indices 1, 2, and 3. For x=13 the two boundaries are both 4, so no match; for x=22 they are both 6, so never read a[6]. For x=9 both are 0. For x=21 the boundaries are 5 and 6: the last record is a valid match.

**Why the half-open loop works.** Start lo=0 and hi=n. For lower bound, the already eliminated indices below lo have values strictly below x, and indices at or above hi have values at least x. The interval [lo,hi) contains the indices still to be inspected, while the answer is a boundary between lo and hi, inclusive. While lo<hi, compare the middle element at lo + floor((hi−lo)/2). If the value is below x, set lo=mid+1; otherwise set hi=mid. Either operation reduces hi−lo, so eventually lo=hi, the desired boundary. To compute upper bound, change the test for moving lo to value <= x. The eliminated-prefix and suffix predicates become <= x and > x, respectively.

| Search for 12 | Before [lo,hi) | mid | Value | After [lo,hi) |
| --- | --- | ---: | ---: | --- |
| Lower | [0,6) | 3 | 12 | [0,3) |
| Lower | [0,3) | 1 | 12 | [0,1) |
| Lower | [0,1) | 0 | 10 | [1,1) |
| Upper | [0,6) | 3 | 12 | [4,6) |
| Upper | [4,6) | 5 | 21 | [4,5) |
| Upper | [4,5) | 4 | 15 | [4,4) |

The original exact-match function above turns a lower bound into a search result only after checking that the index is less than n and the value equals the target. For a half-open timestamp window [start,end), use lower_bound(start) and lower_bound(end); for a closed interval [start,end], use lower_bound(start) and upper_bound(end). Require start<=end in either case. For [12,21), the slice [1,5) contains four records and excludes timestamp 21. For [12,21], it is [1,6), including five records. This avoids computing end+1, which could overflow a fixed-width integer at its maximum.

**Independent practice.** Use [4,4,7,10,10,10,18] and calculate the equal range of 10, the count in [4,10), and the insertion point for 11. Write both boundary functions independently, then compare them with a linear count of values < x and <= x. Include empty, singleton, all-equal, absent between values, outside both ends, and maximum representable key. Make a test that fails if lower bound mistakenly advances on equality. In C, use a compatible index type (such as size_t for a valid array size), avoid a signed sentinel in an unsigned return value, and never read n.

<details><summary>Check your solution</summary>

For 10, L=3 and U=6, so three matching records. For [4,10), the boundaries are 0 and 3, so three records. For 11, both boundaries are 6 and there is no exact match. A search performs O(log n) comparisons and uses O(1) auxiliary state in this iterative random-access array implementation; returning k actual records takes at least O(k) additional work. Inserting into an ordered contiguous array can still take O(n) moves.

</details>

The prerequisite is a stable, nondecreasing sequence under the same comparison used by the search. A physical ring buffer may wrap, and a wrapping device tick counter is not automatically monotone across rollover. Search the logical ordered snapshot with a correct index mapping or first form a sorted snapshot using an explicitly defined time representation. Concurrent writes may invalidate the ordering or length; establish snapshot ownership or synchronization separately. A logarithmic comparison count is not a measured MCU latency. See [Python bisect documentation](https://docs.python.org/3/library/bisect.html) for insertion-point APIs and [WG21 binary search algorithms](https://eel.is/c++draft/alg.binary.search) for comparator/partition assumptions and C++ iterator complexity; C++17 also provides these ordinary lower_bound, upper_bound and equal_range algorithms, though newer draft ranges overloads need later standards.

### Comparing sorting algorithms

| Sort | Main idea | Cost and properties |
| --- | --- | --- |
| Insertion | Insert next item into ordered prefix | Worst O(n²), best O(n), can be stable |
| Merge | Sort halves then merge | O(n log n), commonly O(n) extra array space, can be stable |
| Quick | Partition around pivot then recurse | Expected O(n log n) with suitable randomization; worst O(n²); typical versions unstable |
| Heap | Build heap, remove extremes | O(n log n), typical in-place version unstable |

Stable sorting preserves the order of equal-key records. Sorting can make later searches cheaper, but sorting for only one lookup may not be worthwhile.

**D7:** Merge [2,7] with [3,5]: compare front items and append 2,3,5,7. Each merge layer over n elements costs O(n), with O(log n) layers. In a sensor log sorted by timestamp, stable sorting preserves acquisition order when equal timestamps have distinct sequence IDs.

### Algorithm design patterns

| Pattern | Core idea | Example |
| --- | --- | --- |
| Divide and conquer | Solve smaller independent pieces and combine | Merge sort |
| Greedy | Make a locally optimal choice with a proof of global correctness | Nonnegative-edge Dijkstra selection |
| Dynamic programming | Reuse overlapping subproblem results | Minimum cost on a grid |
| Sliding window | Maintain state for a moving contiguous region | Rolling mean |
| Two pointers | Move boundaries based on an invariant | Merge sorted arrays |

**Worked dynamic-programming example.** For a grid with cell costs [[1,3,1],[1,5,1],[4,2,1]], move only right or down. Let dp[r][c] be min cost to reach that cell including its cost. Fill first row/column by their predecessor; elsewhere add cell cost to min(top,left). The table is [[1,4,5],[2,7,6],[6,8,7]], minimum 7. If you only need the final cost, one row of state may suffice rather than an entire matrix. State compression is a memory trade-off, not a different recurrence.

### Dynamic programming with a bounded memory budget: 0/1 knapsack

A second dynamic programming pattern is useful when the choices compete for one limited resource. Suppose a **simulated** logger may enable optional diagnostic streams. Each has a fixed storage cost in whole allocation units and an arbitrary benefit score. For this exercise, streams are independent and each can be enabled at most once. We want the highest score without exceeding a fixed buffer budget B. Real configurations may have dependencies, variable data rates and hard requirements; this model does not represent those.

This is the **0/1 knapsack** problem: for every item, either choose it once or skip it. Define D(i,b) as the largest total score using the first i items with capacity at most b. Assume positive integer costs w_i, nonnegative integer scores v_i and nonnegative integer B.

- Base case: D(0,b) = 0 for every b; choosing nothing is always allowed.
- If w_i > b, there is no room for item i: D(i,b) = D(i−1,b).
- Otherwise compare skipping it with choosing it: D(i,b) = max(D(i−1,b), v_i + D(i−1,b−w_i)).

The two options exhaust all valid subsets. The expression uses the previous row for both options because an item cannot be chosen again. See [MIT 6.006 recitation 19](https://ocw.mit.edu/courses/6-006-introduction-to-algorithms-spring-2020/7232b0ff982f501556118a8552654762_MIT6_006S20_r19.pdf) and [Stanford CS161 dynamic programming lecture](https://web.stanford.edu/class/archive/cs/cs161/cs161.1208/Handouts/lecture11-dynamicprogramming.pdf) for the formal recurrence and the difference between single-use and unlimited-use items.

**Worked trace:** B = 5 units. Stream A costs 2 and scores 3, B costs 3 and scores 4, C costs 4 and scores 6. Each entry is the best attainable score for that capacity, not the actual amount of storage used.

| Processed items | b=0 | b=1 | b=2 | b=3 | b=4 | b=5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| None | 0 | 0 | 0 | 0 | 0 | 0 |
| A | 0 | 0 | 3 | 3 | 3 | 3 |
| A, B | 0 | 0 | 3 | 4 | 4 | 7 |
| A, B, C | 0 | 0 | 3 | 4 | 6 | 7 |

For the last cell, skipping C preserves score 7 from A+B. Choosing C gives score 6 plus the previous row's capacity-1 score of 0. Choose A+B, cost 5 and score 7.

**Memory compression:** only the preceding row is used in the recurrence. One implementation keeps two arrays of B+1 scores. To use just one array dp, initialize all B+1 entries to zero. Process items one at a time, visiting capacities from B down to w_i; assign dp[b] = max(dp[b], v_i + dp[b−w_i]). Because w_i is positive and b is decreasing, dp[b−w_i] still holds the previous item's row when read. Visiting capacities upward can instead read an entry modified for the current item, permitting accidental repeated use. For example, with only stream A and a budget of four units, an ascending loop would produce dp[4]=6 by taking A twice; the correct best score is 3.

The time bound is O(nB) under a constant-cost integer operation model and for B≥1; there are B+1 entries. A full table requires O(nB) state, while the one-row score-only version requires O(B) reusable state. This is **pseudo-polynomial** time: it grows with the numeric capacity, not the number of bits needed to represent it. If the maximum capacity is 1024 units and each entry is a four-byte score, the score array itself consumes 4100 bytes (not 4096); other storage is extra. Check the budget bounds before reserving or indexing memory, and check that score sums are representable before adding them. In an unsigned C loop, specify a terminating condition that cannot underflow the index. The final compressed score alone does not recover which streams were selected; store decision information, keep a full table or rerun an appropriate reconstruction procedure if the actual choices are required.

**Independent practice:** increase the budget to six units using the same three items. Compute the final row by hand, identify the selected items, then implement the full table and compressed version independently. Compare both to an exhaustive subset enumeration on tiny inputs. Test zero capacity, no items, a cost greater than the capacity, equal-score choices and the one-item ascending-order counterexample. Do not infer a real logger's data accuracy or worst-case latency from this optimization exercise.

<details>
<summary>Check your solution</summary>

The final row for capacities 0 through 6 is [0, 0, 3, 4, 6, 7, 9]. The optimal selection at six units is A+C (cost 2+4, score 3+6). Two copies of B are invalid even though they fit the capacity. A brute-force oracle enumerates subsets and filters by total cost, independently of the recurrence; if the compressed result disagrees, check traversal direction, initialization and bounds.

</details>

## 8. Graphs, graph search and dependencies

A graph has vertices and edges. Edges may be directed or undirected and weighted or unweighted. A general graph may contain cycles. Avoid revisiting already discovered vertices.

| Representation | Space | Best suited to |
| --- | --- | --- |
| Adjacency list | O(V+E) | Sparse graphs and traversing neighbors |
| Adjacency matrix | O(V²) | Dense graphs or constant-time edge-existence query |

Breadth-first search (BFS) uses a queue and visits vertices by distance in number of edges. Depth-first search (DFS) explores a branch then returns. For adjacency lists, a full traversal is O(V+E). In an unweighted graph BFS finds minimum edge count; for arbitrary weighted graphs it need not find minimum total cost.

```mermaid
flowchart TD
  A["A"] --> B["B"]
  A --> C["C"]
  B --> D["D"]
  C --> D
  D --> E["E"]
```

**D8:** Starting at A, BFS layers are {A}, {B,C}, {D}, {E}. The shortest path uses three edges. Mark D discovered when enqueued by B so C does not enqueue it again.

```python
from collections import deque

def bfs_distance(graph, start):
    distance = {start: 0}
    pending = deque([start])
    while pending:
        node = pending.popleft()
        for neighbor in graph.get(node, []):
            if neighbor not in distance:
                distance[neighbor] = distance[node] + 1
                pending.append(neighbor)
    return distance

g = {"A": ["B", "C"], "B": ["D"], "C": ["D"], "D": ["E"]}
assert bfs_distance(g, "A") == {"A": 0, "B": 1, "C": 1, "D": 2, "E": 3}
```

A directed acyclic graph (DAG) can model course prerequisites or firmware startup dependencies. Topological sorting lists vertices after their dependencies. If a cycle exists, a full valid topological order cannot exist.

**Dependency exercise.** Clock initialization precedes sensor initialization; storage is independent; logging requires both sensor and storage. One legal order is clock, sensor, storage, logging. Clock, storage, sensor, logging is also legal. Adding a dependency of clock on logging creates a cycle, so no valid order exists.

### Worked D8a: dependency planning with in-degrees (Kahn's algorithm)

Imagine a wearable firmware with five initialization tasks. An arrow u → v means **u is a prerequisite for v**, not that u depends on v. In this example A=clock, B=sensor, C=storage, D=logger, E=export. The four edges are A→B, B→D, C→D, D→E. The input includes all five tasks, even those with no incoming or outgoing edges.

The **in-degree** of a vertex is the number of incoming edges. Store an array of remaining prerequisite counts, an adjacency list of successors, and a FIFO queue of tasks whose counts are zero. Initially enqueue every zero-count vertex in declared order. Pop one vertex, append it to the planned order, subtract one from each of its successors' counts, and enqueue each successor only when its count reaches zero. This is a static planning algorithm: removing a vertex here does not initialize any hardware.

| Task just planned | Remaining A, B, C, D, E counts (dash = planned) | Ready queue, front first |
| --- | --- | --- |
| None | 0, 1, 0, 2, 1 | A, C |
| A | –, 0, 0, 2, 1 | C, B |
| C | –, 0, –, 1, 1 | B |
| B | –, –, –, 0, 1 | D |
| D | –, –, –, –, 0 | E |
| E | –, –, –, –, – | Empty |

The resulting order A,C,B,D,E is legal; A,B,C,D,E would also work. D must wait for **both** B and C. The invariant is that an unplanned task's count equals its incoming edges from tasks still unplanned. Each vertex enters the queue at most once, and each edge is counted initially and visited once when its source is planned. For an adjacency-list representation and constant-time queue operations, construction plus planning is O(V+E) time and O(V+E) total storage; the counts, queue and result each need at most V entries. Deterministic FIFO ordering requires a stable input order, but is not a requirement for correctness.

**Cycle diagnosis.** Add the edge D→B (sensor now incorrectly requires logger). Start with A,C ready. A reduces B's count from 2 to 1; C reduces D's count from 2 to 1. The queue is empty and only two of five vertices were planned. The remaining {B,D,E} are **blocked**, not all cyclic: B and D form the cycle, while E depends on D. In a nonempty residual graph, every remaining vertex has at least one predecessor in that graph; following predecessors repeatedly must eventually revisit a vertex, proving there is a cycle. A remaining vertex may be downstream of a cycle without belonging to one. A complete plan is valid only if its length is V; an empty graph is valid with an empty order.

**Implementation practice:** Write a host function that returns a complete order or an explicit cycle error with the blocked vertex IDs. Treat the vertex list as authoritative; reject undeclared endpoints and duplicate edges for this exercise rather than silently counting them twice. A self-edge is a cycle. Test an empty graph, isolated vertex, fork/join, disconnected subgraphs, self-edge, cycle with a downstream vertex, and malformed input. For small graphs, generate every permutation independently and check whether any satisfies all edges; check that every planned task has all prerequisites earlier in the returned prefix. Check the residual cycle membership separately with reachability instead of assuming every blocked task is cyclic.

For a Python reference, [Python 3.12 graphlib.TopologicalSorter](https://docs.python.org/3.12/library/graphlib.html) accepts a mapping from a task to its **predecessors**, the opposite orientation of the successor adjacency list above. It allows repeated dependencies and implicitly creates unknown predecessor nodes, so validate the declared graph first if using the stricter exercise contract. Different valid orders are expected, and CycleError can report one cycle rather than all blocked nodes. See also [MIT 6.006 Recitation 18](https://ocw.mit.edu/courses/6-006-introduction-to-algorithms-fall-2011/b62a16b426660ba2c37d1fcbfeb69a37_MIT6_006F11_rec18.pdf), Fall 2007 Quiz 2 Problem 3, for the zero-in-degree approach.

**Firmware transfer:** Validate an entire required startup dependency plan before execution. Then track actual initialization separately (e.g. not started, running, succeeded, failed) and release a dependent only after its required predecessors have succeeded, not merely started or been popped from a planning queue. A sensor may fail to initialize despite a perfectly acyclic graph. Define a timeout, fault report and permitted degraded behavior according to requirements; never advertise logging or data export as ready when a required initialization failed. A host graph test does not validate physical startup, concurrency or timing.

Dijkstra's algorithm uses a priority queue and assumes nonnegative edge weights. It is useful as an algorithm exercise on a network cost graph. With negative weights, choose another suitable algorithm and determine whether reachable negative cycles make minimum distances unbounded.

### Worked D8b: shortest paths with nonnegative costs (Dijkstra)

Suppose a **simulated** gateway can forward a record through a fixed directed graph. Every existing edge has a known nonnegative integer cost in the same artificial units. A lower total cost is preferable; a zero-cost edge is legal and is not a missing edge. We want the cheapest path from one source to each vertex, not the fewest hops. Costs are fixed during the calculation, not measured BLE reliability or real latency.

Use A→B (9), A→C (2), C→B (1), C→D (8), B→D (0), and isolated vertex E. Keep a distance estimate for every vertex, a predecessor ID to reconstruct a path, and a settled flag. Initialize A's estimate to zero and every other estimate to infinity (UNKNOWN so far). Initially no vertex is settled.

- Select an unsettled vertex with the smallest **finite** distance (break ties by declared ID for reproducibility). If none exists, stop; all remaining vertices are unreachable.
- Mark that vertex settled: its minimum distance is now final. For each existing outgoing edge to an unsettled neighbor, compute the candidate distance = current distance + edge cost. If strictly smaller than the neighbor's estimate, replace the estimate and predecessor. This improvement operation is **relaxation**. An equal value need not change the predecessor.
- Iterate until no finite unsettled estimate remains. For a single destination, stopping when that destination is settled is safe; stopping when it first receives an estimate is not.

| Vertex just settled | A | B | C | D | E | Improvement |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| Before any | 0 | ∞ | ∞ | ∞ | ∞ | A is source |
| A | 0 | 9 | 2 | ∞ | ∞ | B from A; C from A |
| C | 0 | 3 | 2 | 10 | ∞ | B and D from C |
| B | 0 | 3 | 2 | 3 | ∞ | D from B, via the zero-cost edge |
| D | 0 | 3 | 2 | 3 | ∞ | No outgoing edge |

The path to D is A→C→B→D, cost 2+1+0=3. The two-hop A→B→D costs 9, and A→C→D costs 10. A BFS hop count cannot distinguish these costs. Freezing B at first discovery would incorrectly report 9 rather than 3. The smallest unsettled estimate can be finalized because any hypothetical cheaper path to that vertex must first cross from the settled region to an unsettled vertex; that crossing was already considered, and remaining nonnegative costs cannot reduce it. A negative edge breaks this reasoning. See [MIT 6.006 Lecture 13](https://ocw.mit.edu/courses/6-006-introduction-to-algorithms-spring-2020/resources/lecture-13-dijkstra/) and [Princeton Algorithms §4.4](https://algs4.cs.princeton.edu/44sp/) for the nonnegative shortest-path method.

**Bounded C design.** For this specific exercise, n is between 1 and 16, vertex IDs are 0 through n−1, there is at most one edge per ordered pair, and 0 ≤ cost ≤ 4000. Validate the whole graph, source ID and all costs before computation; reject malformed or negative costs before any unsigned conversion. Store edge presence separately from weight. A shortest path can be made simple by removing nonnegative cycles, so its cost is at most (n−1)×4000. A single relaxation from a settled vertex has candidate cost at most n×4000 ≤ 64000. Thus a uint16_t distance can reserve 65535 for infinity without conflating a legal finite candidate. Use wider unsigned arithmetic for the candidate, or check representability before adding; never add a cost to infinity. If enlarging the bounds, rederive this proof rather than silently wrapping, saturating, or mislabeling an out-of-range distance as unreachable. See the arithmetic assumptions in [Princeton's DijkstraSP documentation](https://algs4.cs.princeton.edu/code/javadoc/edu/princeton/cs/algs4/DijkstraSP.html).

For a tiny graph, select the minimum by scanning the array and scan its adjacency-matrix row for outgoing edges. This is O(n²) work and O(n²) matrix storage, plus O(n) working state, with no heap allocation required. A sparse adjacency list and indexed binary min-heap can instead give O((V+E) log V) time for V≥2; choose based on data size, fixed memory budgets and measured target costs, not the asymptotic expression alone. Follow predecessor links backwards only for a reachable destination, stop at the source, and bound traversal by n−1 links. Each assigned predecessor was settled earlier, so this version avoids predecessor cycles even with zero-cost edges. Different valid shortest paths may have the same distance.

**Independent practice.** Change C→B to cost 10: predict the distances, settlement order and path to D before implementing a fixed-size C version. Compare its distance results with an independent exhaustive enumeration of all simple paths on tiny graphs. Check reconstructed path costs and edges, not just the distance array. Include a single vertex, disconnected destinations, zero-weight edge/cycle, equal-cost paths, directed asymmetry, invalid source/negative edge, maximum weight, and a test reproducing B's improved estimate in the first trace. Mutate the implementation to refuse improvements after first discovery or treat cost zero as absent: tests should fail. A model that assumes fixed nonnegative edge costs does not establish an actual radio route or deadline.

<details><summary>Check your prediction</summary>

After A, B=9 and C=2. C settles next; B remains 9 (candidate 12), D becomes 10. B settles next and improves D to 9 via B→D; D settles, and E stays unreachable. Final distances A,B,C,D,E are 0,9,2,9,∞. The route to D is A→B→D. The correctness requirement is the minimum cost and a valid path; deterministic tie-breaking is this exercise's optional reproducibility convention.

</details>

### 8.1 Disjoint-set union: incremental undirected connectivity

Suppose a simulated sensor gateway inventories six fixed node IDs, 0–5, and receives a stream of undirected link additions. We want to know whether two nodes belong to the same connected component without searching the entire link graph each time. **Disjoint-set union (DSU)**, also called **union-find**, stores a partition: every node belongs to exactly one group, and groups can merge. It answers connectivity for this addition-only graph, not routing, link quality, direction or actual radio availability.

Use two arrays of length n and a count of components. Initially parent[i]=i, size[i]=1 and count=n. A **root** is a node whose parent is itself. The root represents the whole component; its ID need not be the smallest member. Size is meaningful only at roots. Validate both IDs before accessing arrays or changing any parent link (including compression).

| Operation | Contract |
| --- | --- |
| Find | Follow parent links until a root is reached. Optionally make every visited non-root node point directly to that root (**path compression**). |
| Connected | Find both roots; return whether they agree. Finding may modify parent links, even though the logical partition is unchanged. |
| Union | Find u and v's roots. If equal, return ALREADY_CONNECTED without changing count or root sizes. Otherwise attach the smaller component's root to the larger root, add its size to the surviving root's size, and decrement count once. |
| Invalid ID | Report INVALID before either find; leave arrays, count and any documented output unchanged. |

**Trace.** Use union by size and, only for equal sizes, make the smaller root ID the parent. The parent array is in physical ID order 0–5; the graph edges themselves are not stored by DSU.

| Operation | Parent array | Root IDs : sizes | Components |
| --- | --- | --- | ---: |
| Initialize | [0,1,2,3,4,5] | 0:1, 1:1, 2:1, 3:1, 4:1, 5:1 | 6 |
| Union(0,1) | [0,0,2,3,4,5] | 0:2, 2:1, 3:1, 4:1, 5:1 | 5 |
| Union(2,3) | [0,0,2,2,4,5] | 0:2, 2:2, 4:1, 5:1 | 4 |
| Union(4,5) | [0,0,2,2,4,4] | 0:2, 2:2, 4:2 | 3 |
| Union(0,2) | [0,0,0,2,4,4] | 0:4, 4:2 | 2 |
| Find(3) | [0,0,0,0,4,4] | 0:4, 4:2 | 2 |
| Union(3,5) | [0,0,0,0,0,4] | 0:6 | 1 |
| Find(5), then Union(1,5) | [0,0,0,0,0,0] | 0:6 | 1 |

Before Find(3), the internal path is 3 → 2 → 0; full compression changes parent[3] to 0 but does not merge anything. Parent links are **not** necessarily actual network links. In Union(3,5), attach root 4 to root 0 rather than attaching raw argument 5; otherwise other members of the component could remain disconnected. Union(1,5) is already connected: decrementing count again would falsely report zero components.

**Understanding the bound.** Each time a node becomes one level deeper due to a weighted union, its component size at least doubles. Starting from one, this can happen at most floor(log2 n) times for n≥1; compression never increases that depth. Thus the individual root walks are O(log n) worst case for union by size, with O(n) array storage and O(1) extra state for an iterative, two-pass full compression implementation. The stronger amortized analysis of weighting with path compression gives near-constant work per operation over a sequence (inverse Ackermann growth); it is not a constant latency promise. See [Princeton Algorithms, §1.5](https://algs4.cs.princeton.edu/15uf/) and [MIT 6.046J Lecture 16, disjoint sets](https://ocw.mit.edu/courses/6-046j-design-and-analysis-of-algorithms-spring-2012/dbbca5218779336114dcd3b3195e7783_MIT6_046JS12_lec16.pdf). For example, two arrays of 64 uint16_t entries require 256 bytes on a target with 8-bit bytes, before the count and other storage. Ensure n and all root sizes fit the chosen types. A 0-node initialization has count zero and no legal find/union IDs.

**When links disappear:** after adding (0,1) and (1,2), removing (1,2) disconnects node 2 unless another path exists. DSU cannot split its group. Keep the real edge set and rebuild from the remaining links or use an appropriate dynamic connectivity algorithm. An ALREADY_CONNECTED result does not imply a physical link was redundant forever; that edge may matter after another edge disappears. Do not use addition-only DSU to report current connectivity of a live lossy BLE network. Likewise a DSU representative is not a stable device identity.

**Independent implementation:** implement the fixed-capacity contract in C without recursion or allocation during operations. First use non-compressing find, then add two-pass compression: walk to the root; traverse the original path again, saving each next parent before changing it. Check the trace and compare every pair after each operation with independent BFS on the original edge list. Include self-links, duplicate edges, disconnected groups, invalid IDs (especially valid first ID and invalid second ID), zero nodes, equal-size merges and all nodes connected. Verify root sizes against actual group membership, root count, bounded depth, no mutation for invalid input, and that find does not alter connectivity. Intentionally decrement count for an already-connected pair or link a raw argument instead of the losing root; tests should catch both. For real firmware, separately choose ownership/synchronization (compressed queries are writes), memory limits, link expiration behavior and measured target timing.

## 9. Choosing a structure under embedded constraints

| Requirement | First candidate | Advanced alternative |
| --- | --- | --- |
| Fast valid index | Array | Cache-aware layout |
| Exact key lookup | Hash map | Fixed direct table when keys bounded |
| Range queries | Balanced BST | B/B+ tree for block storage |
| Repeated minimum | Binary heap | Specialized queue |
| Prefix lookup | Trie | Compressed trie |
| Merge disjoint groups | Disjoint-set union | Path compression and union by rank |
| Latest N measurements | Fixed rolling ring | Streaming window aggregate |
| Pending event delivery | Bounded FIFO | Verified concurrency-safe queue |

For each design, write the maximum memory, overflow policy, ownership, worst-case time requirement, and failure cases. The most sophisticated structure is not necessarily the best. For small fixed sets, a linear scan may be predictable and fast enough. Be careful when relying on expected complexity for a hard deadline.

## 10. Rolling window: a wearable sensor example

A FIFO answers "what is the next unconsumed event?" A rolling window answers "what are the newest N measurements?" They can use similar ring storage with different overflow contracts.

| Design | Full behavior | Use |
| --- | --- | --- |
| One-slot-reserved FIFO | Reject or block according to contract | Ordered pending events |
| Count-based rolling window | Evict the oldest, insert newest | Recent mean and trends |
| Growable container | Allocate according to policy | Non-real-time variable capacity |

**D12 trace:** capacity 3, starting empty. Insert 10,20,30,40,50:

| Sample | Physical array | Next write w | Count | Oldest → newest | Total |
| --- | --- | ---: | ---: | --- | ---: |
| 10 | 10,-,- | 1 | 1 | 10 | 10 |
| 20 | 10,20,- | 2 | 2 | 10,20 | 30 |
| 30 | 10,20,30 | 0 | 3 | 10,20,30 | 60 |
| 40 | 40,20,30 | 1 | 3 | 20,30,40 | 90 |
| 50 | 40,50,30 | 2 | 3 | 30,40,50 | 120 |

Mean at the last step is 40. Index wraps using (w+1)%N. When full, w identifies the oldest slot to be replaced. A repeated scan computes sum and mean in O(N) time; a running sum subtracts the outgoing value if full and adds the incoming value in O(1) time. A sum needs enough width to represent every valid total and intermediate operation.

A window of N samples is not necessarily a window of T seconds if sampling intervals vary. Store timestamps or use a time-window policy if that is the actual requirement. Reject invalid samples before mutating state. This single-threaded model says nothing about memory ordering or safe concurrency.

### Guided lab: reference model before implementation

Write the following reference in Python, then hand-write a C implementation without copying a finished answer. The Python reference intentionally rescans the data to make its behavior obvious.

```python
from collections import deque

window = deque(maxlen=3)
expected = [10, 15, 20, 30, 40]
for sample, mean in zip([10, 20, 30, 40, 50], expected):
    window.append(sample)
    assert sum(window) / len(window) == mean
```

Test empty, one item, exactly full, first wrap, repeated wraps, repeated values, negative/maximum allowed values and rejected input according to your contract. After every accepted sample, compare C count, sum, mean and logical ordering to the reference. Check that each rejected sample leaves the complete state unchanged. Run debug and release tests. Only after the host logic is correct should you modify it to acquire data from hardware.

### More advanced: sliding maximum

A monotonic deque stores candidate indices in decreasing value order and discards expired indices. For [2,1,5,3,4] with a window of 3, the maxima are 5,5,5. Expire front indices outside the current window, remove smaller-or-equal trailing values using a stated tie policy, append the new index, then read the front. Each index is inserted and removed at most once: total O(n), amortized O(1) per observation. One insertion may remove several entries, so amortized constant time does not imply a constant worst-case latency.

#### Worked D13: maximum of a fixed-size moving window, with duplicate peaks

A running sum can subtract the outgoing sample because addition has an inverse. Subtracting the old maximum from the current maximum does not reveal the second-largest value. A monotonic deque keeps only the samples that could become future maxima. This is useful for a simulated accelerometer peak or feature extractor, not a clinical threshold.

Define N as the positive window size; accepted observations have increasing logical sequence indices i=0,1,2,... (not physical slot indices modulo N). Keep candidates as pairs (index, value), so expiry is unambiguous. For this exercise report **only full-window** outputs, and break ties by selecting the newest occurrence of the maximum.

1. Before appending index i, expire front entries with index less than the current left boundary L=max(0,i−N+1). In unsigned C arithmetic, avoid subtracting before the index is large enough.
2. While a back candidate's value is less than or equal to the new value, remove it. The new sample is at least as large and will outlive the older candidate. It dominates that candidate in every future window containing both.
3. Append (i,value) at the back. If the window is full, its maximum and newest maximizing index are at the front. For the first N−1 accepted samples, the candidate state exists but the full-window output is not ready.

Expiring **before** inserting is important in a fixed N-slot deque: a previous full decreasing window may occupy all N slots. The post-expiry count is at most N−1, so even an insertion that removes no trailing candidates has room. An append-before-expiry design would need different capacity accounting.

**Trace:** N=3, input [8,8,6,5,4,9,2]. Read the candidate list left to right (front to back).

| i | New value | Left boundary L | Candidates after update (index:value) | Full-window result (index:value) |
| ---: | ---: | ---: | --- | --- |
| 0 | 8 | 0 | 0:8 | not ready |
| 1 | 8 | 0 | 1:8 | not ready |
| 2 | 6 | 0 | 1:8, 2:6 | 1:8 |
| 3 | 5 | 1 | 1:8, 2:6, 3:5 | 1:8 |
| 4 | 4 | 2 | 2:6, 3:5, 4:4 | 2:6 |
| 5 | 9 | 3 | 5:9 | 5:9 |
| 6 | 2 | 4 | 5:9, 6:2 | 5:9 |

At i=3, index 1 is still inside the window; the expiry comparison is strictly less than L, not less than or equal. At i=4 it is expired, so index 2 becomes the maximum. At i=5 the old index 2 expires at the front and candidates 3 and 4 are dominated at the back. The earlier 8 at index 0 was safely removed when the equal but newer 8 arrived. Choosing an oldest-on-tie contract would instead pop only strictly smaller values and keep both 8s until expiry; the maximum values would agree, but the reported indices could differ.

**Invariants and costs.** Candidate indices increase strictly from front to back; for newest-on-tie, values decrease strictly. All candidates are inside the current window and every removed-but-still-live item is dominated by a later retained item of at least its value. Consequently the front provides the maximum. Each accepted index is appended once and removed at most once. Total end operations are O(n), but a single new value can cause O(N) removals: e.g., a decreasing window of N values followed by a new largest value. Storage is at most N pairs (plus metadata), not all past samples; a fixed embedded deque needs explicit front/count and wrap handling. A count-based ring stores all N pairs, whereas a one-slot-reserved ring requires N+1 physical entries for that usable capacity. For a ten-element project, a simple scan may have better predictability and smaller metadata; measure the actual trade-off. Do not equate amortized O(1) with a per-update deadline.

**Independent practice.** Try [3,1,3,2,0,4] with N=3 and newest-on-tie. The four full-window maxima are (2:3), (2:3), (2:3), (5:4). With oldest-on-tie, only the first answer changes to (0:3). Implement the procedure independently with a bounded deque and compare each output with a brute-force scan over the last N *accepted* values. For each step also verify candidate count, order, expiry and no overwrite on insert. Test N=1, all equal, strictly decreasing, repeated peaks, a spike after N decreasing values, negative values and multiple physical wraps. Reject invalid N before allocation or modulo; define whether invalid or missing samples advance the observation index or reset the window. If a time-based window is required, use a valid time/sequence contract instead of assuming N samples cover a fixed duration. A fixed-width sequence counter will eventually wrap; use a justified modular-age contract or explicit rebase/epoch, not naïve ordering across rollover. This model assumes no logical index wrap, one owner and ordered valid observations.

For further reading see [Daniel Lemire's original streaming max-min filter research](https://arxiv.org/abs/cs/0610046) and [Python deque documentation](https://docs.python.org/3/library/collections.html#collections.deque). The simple single-maximum model here does not claim the paper's specific simultaneous min/max comparison bound.

## 11. Practice and worked answers

1. Search for an absent key in 1000 unsorted elements. How many comparisons in the worst case?
2. Does amortized O(1) append imply every append is constant time?
3. Insert 5,4,3,2,1 into an unbalanced BST. What is height in edges?
4. Must every value in a min-heap's left subtree be smaller than every right-subtree value?
5. Why mark a vertex when it is discovered for BFS?
6. Does minimum number of roads imply minimum distance?
7. A physical ring has 16 slots and reserves one. How many items are usable?
8. What happens to sum when a full three-sample window [8,9,10] accepts 11?
9. Is a hash table lookup always constant time?
10. Why is a 50 Hz stream with 10 samples not always exactly 0.2 seconds of measurements?

<details><summary>Worked answers</summary>

1. 1000; O(n).
2. No, resizing can cost O(n).
3. Four.
4. No; only parent-to-child order is enforced.
5. Prevent duplicate enqueuing and nontermination on cyclic graphs.
6. No, use an algorithm appropriate to edge weights.
7. 15.
8. Previous sum 27 minus 8 plus 11 = 30; mean 10.
9. No, expected performance requires assumptions; worst case may be O(n).
10. A nominal 50 Hz interval is 20 ms. Ten timestamps can span nine nominal intervals (180 ms); a ten-sample block represents ten sampling periods in a different accounting convention. Jitter or dropped samples can further change the elapsed time. Define the time interval explicitly.

</details>

## 12. Primary sources and further reading

- [Pat Morin, Open Data Structures](https://opendatastructures.org/): arrays, lists, hash tables, search trees and heaps.
- [Comparison-Based Sorting](https://opendatastructures.org/ods-python/11_1_Comparison_Based_Sorti.html): merge, quick and heap sorting. D7 is an original small merge example.
- [Graph Traversal, Figure 12.4](https://opendatastructures.org/ods-python/12_3_Graph_Traversal.html): follow the book's BFS neighbor order from vertex 0; this notebook's D8 uses a different original graph.
- [BinaryTree basics](https://www.opendatastructures.org/ods-python/6_1_BinaryTree_Basic_Binary.html): base case and recursive tree traversal.
- [MIT Practical Programming in C](https://ocw.mit.edu/courses/6-087-practical-programming-in-c-january-iap-2010/): implement structure operations in C.
- [Python deque documentation](https://docs.python.org/3/library/collections.html#collections.deque): behavior of the reference container.
- [Verification and Reliability](ESE_Core/09_Verification_and_Reliability.md): invariant tests, boundaries and evidence.

Public sources supply concepts and identified examples; the practice problems and illustrations here are independently written. Python code is only a host model, not evidence of MCU implementation or timing.
