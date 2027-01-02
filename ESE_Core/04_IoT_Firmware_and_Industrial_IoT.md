# IoT Firmware, Embedded Networking, Security and Industrial IoT

**Move trustworthy data from a resource-constrained device to a useful application, including when links and components fail.**

[Study guide](README.md) · [Embedded firmware design](01_Embedded_System_Design.md) · [Low power and PCB](05_Low_Power_Embedded_Design.md) · [Wearable systems](10_Wearable_Systems_and_Embedded_AI.md) · [Verification](09_Verification_and_Reliability.md)

This workbook integrates ECEN 5823 IoT firmware preparation and related industrial/networking/security foundations. Industrial IoT is a related extension rather than a claim that the courses form one mandatory sequence. Begin with a simulated sensor and local messages; use real radio hardware and external deployment only when you can define and test the interfaces responsibly.

## 1. What a connected embedded system actually does

Sending a sample is the beginning, not the end. The receiving system needs to know the originating device, measurement time, units, validity, and whether the record is new, repeated, or stale. Network delivery, persistent storage, and real-world effects are different responsibilities.

```mermaid
flowchart LR
  A["Sensor and MCU"] -->|Local wireless link| B["Gateway"]
  B -->|Authenticated network transport| C["Message broker"]
  C --> D["Persistent consumer"]
  C --> E["Dashboard"]
  D -->|Application acknowledgement| B
  E -->|Authorized configuration| C
  classDef deviceStage fill:#DBEAFE,stroke:#2563EB,color:#10223D;
  classDef serviceStage fill:#DCFCE7,stroke:#15803D,color:#143B24;
  class A,B deviceStage;
  class C,D,E serviceStage;
```

| Component | Responsibility | Example |
| --- | --- | --- |
| Sensor node | Acquisition, local processing, bounded storage | Battery-powered motion sensor |
| Gateway | Connect different networks or application protocols | Phone forwarding BLE observations |
| Broker | Route published messages to subscribers | Local MQTT server |
| Consumer | Validate, store, analyze and deduplicate | Measurement database |
| Application | Present results or issue authorized requests | Monitoring dashboard |
| Operations | Update, observe, secure and recover systems | Configuration and firmware lifecycle |

Not every sensor needs a direct Internet connection. A gateway may provide the IP connection, identity mapping and buffering. Establish where each function runs and what happens when a component is absent.

### Layering

| Layer | Main question | Example |
| --- | --- | --- |
| Physical/link | How do nearby peers exchange bits and frames? | Radio, Ethernet, Bluetooth LE |
| Network | How are packets delivered across networks? | IPv4/IPv6, router |
| Transport | How do endpoints exchange data? | TCP stream, UDP datagram |
| Application | What does the information mean? | MQTT, HTTP, application schema |
| Security and operations | Who can access and manage it? | Authentication, authorization, update |

BLE can exchange application data without IP. An IP address is a network-layer locator; a port identifies a transport endpoint. A MAC address is a link-layer identifier and should not be treated as an authenticated application identity. A packet at one layer may contain part of, or multiple pieces of, another layer's data.

## 2. Network fundamentals: addressing, streams and datagrams

A network protocol defines message formats and state transitions. A socket is a programming interface through which a program accesses transport services. It does not itself guarantee that a complete application message has been received.

| Property | TCP | UDP |
| --- | --- | --- |
| Data abstraction | Ordered byte stream | Individual datagrams |
| Reliability | Retransmission and ordered delivery within the connection; connection can fail | No general retransmission/ordering guarantee |
| Application boundaries | Must be implemented by the application | Datagram boundaries are preserved |
| Resource considerations | Connection state, buffering, flow/congestion control | Application must implement required reliability and rate control |
| Usual use | MQTT over TCP, HTTP | Protocols requiring datagram semantics |

TCP's reliable byte stream does not promise that one send call produces one receive call. A receive may return a portion of a message or multiple coalesced messages. A local socket success does not prove the remote application persisted the message. Applications must handle short writes, partial reads, EOF, timeouts and reconnects.

### Framing example

Define a sample application frame as two big-endian bytes giving payload length (0–256 permitted in this illustrative protocol), followed by exactly that many bytes. Receiving [0x00] alone is not a complete header. Receiving [0x03, 0x41, 0x42] next completes the header and provides two payload bytes. Receiving [0x43] completes the message ABC. Multiple frames may arrive in one chunk.

```mermaid
flowchart LR
  A["Incoming byte stream"] --> B["Accumulate two-byte header"]
  B --> C{"Length within bound?"}
  C -->|No| D["Reject or close according to contract"]
  C -->|Yes| E["Wait for complete payload"]
  E --> F["Validate schema and dispatch"]
  F --> B
  classDef readStage fill:#DBEAFE,stroke:#2563EB,color:#10223D;
  classDef rejectStage fill:#FEE2E2,stroke:#B91C1C,color:#611A1A;
  class A,B,E,F readStage;
  class D rejectStage;
```

The following Python reference demonstrates bounded stream reassembly. It is not a production socket server. [RFC 9293, §2.2](https://www.rfc-editor.org/rfc/rfc9293.html#section-2.2) defines TCP's stream abstraction; the [Python socket programming guide](https://docs.python.org/3/howto/sockets.html) describes partial reads and end-of-stream behavior. Our length-prefix protocol and recovery policy are original teaching choices.

**Key terms:** A *frame* is one complete application message; a *chunk* is the piece of data returned to the program on one read. A *terminal status* ends this decoder instance. *EOF* (end of file/stream) means no more inbound bytes, not just that the peer is temporarily quiet. Do not confuse a legal zero-length payload with an empty socket receive signaling EOF.

| Input, in order (hex; ASCII shown as letters) | Pending after input | Complete frames returned | Status |
| --- | --- | --- | --- |
| `00` | `00` | none | open |
| `03 41 42` | `00 03 41 42` | none | open |
| `43 00 01 58` | empty | ABC, X | open |
| `01 01` | empty | none | invalid length |
| `00 01 59` (after invalid length) | empty | none | invalid length |

A length of `01 01` is 257, outside our 0–256 bound. This protocol has no reliable resynchronization marker, so do not guess where the next header starts after an invalid length. End this stream, and create a new decoder only for a new connection. Crucially, if a valid frame A and then an invalid header arrive within the same chunk, A must still be returned before reporting the error. Otherwise the result would change depending on where the network happened to split its reads.

```python
class Decoder:
    MAX_PAYLOAD = 256
    MAX_CHUNK = 1024

    def __init__(self):
        self.pending = bytearray()
        self.status = None  # None means that the stream is still open.

    def feed(self, chunk):
        # Return (complete frames, terminal status or None).
        if self.status is not None:
            return [], self.status
        if len(chunk) > self.MAX_CHUNK:
            raise ValueError("input chunk too large")
        self.pending.extend(chunk)
        frames = []
        while len(self.pending) >= 2:
            length = int.from_bytes(self.pending[:2], "big")
            if length > self.MAX_PAYLOAD:
                self.pending.clear()
                self.status = "invalid length"
                break
            if len(self.pending) < 2 + length:
                break
            frames.append(bytes(self.pending[2:2 + length]))
            del self.pending[:2 + length]
        return frames, self.status

    def finish(self):
        # Call only on actual end-of-stream, not on a temporary timeout.
        if self.status is None:
            self.status = "truncated frame" if self.pending else "eof"
            self.pending.clear()
        return self.status


def check(condition):
    if not condition:
        raise RuntimeError("framing check failed")


decoder = Decoder()
check(decoder.feed(b"\x00") == ([], None))
check(decoder.feed(b"\x03AB") == ([], None))
check(decoder.feed(b"C\x00\x01X") == ([b"ABC", b"X"], None))
check(decoder.feed(b"\x00\x00") == ([b""], None))
check(decoder.finish() == "eof")
check(decoder.feed(b"\x00\x01Y") == ([], "eof"))

# Known wire bytes and expected outcome, independent of Decoder.
cases = [
    (b"\x00\x03ABC\x00\x00\x00\x01X", [b"ABC", b"", b"X"], "eof"),
    (b"\x00\x01A\x01\x01\x00\x01X", [b"A"], "invalid length"),
    (b"\x00\x01A\x00", [b"A"], "truncated frame"),
    (b"\x00\x01A\x00\x02B", [b"A"], "truncated frame"),
]

# Try all ways of placing cuts between bytes in each short stream.
partitions = 0
for wire, expected_frames, expected_status in cases:
    for mask in range(1 << (len(wire) - 1)):
        cuts = [0] + [i for i in range(1, len(wire))
                      if mask & (1 << (i - 1))] + [len(wire)]
        d = Decoder()
        received = []
        for start, stop in zip(cuts, cuts[1:]):
            frames, status = d.feed(wire[start:stop])
            received.extend(frames)
            check(len(d.pending) <= 257)
        check(received == expected_frames)
        check(d.finish() == expected_status)
        check(d.finish() == expected_status)
        check(d.feed(b"\x00\x01Z") == ([], expected_status))
        partitions += 1

# Exact maximum payload; rejected oversized chunk leaves state intact.
d = Decoder()
check(d.feed(b"\x01\x00" + b"Q" * 255) == ([], None))
try:
    d.feed(b"X" * 1025)
except ValueError:
    pass
else:
    raise RuntimeError("oversized chunk accepted")
check(d.feed(b"Q") == ([b"Q" * 256], None))
check(d.finish() == "eof")
d = Decoder()
check(d.feed(b"\x00" * 1024) == ([b""] * 512, None))
check(d.finish() == "eof")
print(f"PASS: {partitions} stream partitions and boundary cases")
```

Calling code should dispatch the complete frames first (after validating their application schema), act on the terminal status, and stop reading from that decoder. A temporary timeout or would-block is not EOF; the caller has a separate timeout/reconnect policy. A real socket receive returning an empty byte string calls `finish()`, which reports clean EOF only when no partial header or payload remains. An empty `feed(b"")` in the model has no such meaning.

**Memory bound calculation:** At most 257 unconsumed bytes remain after a successful feed (two-byte header plus 255 of a maximum 256-byte payload). Before parsing a new allowed chunk, pending data is at most 257 + 1024 = 1281 bytes; the temporary returned frames and interpreter/object overhead are additional memory. A C microcontroller can use a fixed-size header and payload buffer instead. Front deletion and copies in this Python example favor clarity, not optimum performance. Establish total memory and dispatch budgets, timeouts, and backpressure for the actual driver; this code tests host-level framing only, not hardware, real sockets, or authentication.

#### Independent practice: verify a parser before using it

- **Trace first:** Without running the example, list the pending bytes and output after feeds `00 02`, `41`, and `42 00 00`. Then verify that one empty payload is a real message.
- **Implement separately:** Write a decoder using an explicit header/payload state and a fixed-size buffer, using the same wire format. Do not carry a partial frame into a new stream.
- **Test the contract:** Feed identical golden wire bytes in different chunk partitions, including valid frames followed by an invalid header. Verify the exact accepted prefix and terminal result. Try EOF after one header byte, after the last full frame, and during a payload; then test lengths 0, 256, 257, and oversized chunks.
- **Debug:** If a coalesced read loses an earlier valid message, inspect when the completed list is returned. If a partial payload passes EOF, check the retained-data invariant. Deliberately introduce one of these bugs and demonstrate a failed regression test before fixing it.
- **Engineering checkpoint:** Explain why a read boundary is not a protocol boundary, what memory is bounded (and what is not), why the framing layer cannot establish semantic validity or authentication, and how the same test vectors can later be applied to a C implementation.

The short known-byte tests above cover **680 distinct chunk partitions** plus boundary checks. These are deterministic test cases, not a probability claim about real network delivery or a proof against all failures.

### Delivery rate and bottlenecks

Assume ten devices each produce two samples per second at 100 serialized bytes per sample. Aggregate payload is 10×2×100=2000 B/s, or 7,200,000 bytes per hour ≈6.87 MiB. Network headers, acknowledgment traffic, retransmissions, application indexes, and encryption overhead add costs.

Backpressure means preventing an overloaded receiver from accumulating unlimited work. Suppose arrival rate is 120 records/s, service is 100 records/s, and a queue initially has room for 100 records. Under a constant-rate fluid model the queue fills in 100/(120-100)=5 s. For a bursty system, average arrival rate alone does not establish a safe capacity.

## 3. Event-driven firmware and device state

Firmware often reacts to timers, incoming messages, sensor-ready events, or radio status. Event handlers should perform bounded work and delegate long operations to a worker when necessary. Avoid burying retries and long waits inside an event loop; they can block unrelated operations.

```mermaid
stateDiagram-v2
  [*] --> Boot
  Boot --> Idle: initial setup succeeds
  Idle --> Sampling: sample timer
  Sampling --> Reporting: valid result
  Sampling --> Recovering: timeout or error
  Reporting --> Idle: queued locally
  Reporting --> Recovering: failure
  Recovering --> Idle: safe recovery
  Recovering --> Fault: retry limit reached
  Fault --> Idle: authorized recovery
```

**Worked I1:** An illustrative ADC request is expected to complete in 10 ms; firmware declares a 15 ms timeout. At timeout, classify the request as unsuccessful and perform defined cleanup. A completion arriving late must not be mistaken for the next read. Associate the event with a request ID or generation. A timeout value must come from device behavior and scheduling analysis in a real system.

| State | Event | Action |
| --- | --- | --- |
| Idle | Sample timer | Issue one request and start deadline tracking |
| Sampling | Valid current completion | Generate record and move to reporting |
| Sampling | Old completion | Reject or log without modifying the new request |
| Sampling | Timeout | Mark error, perform bounded recovery |
| Reporting | Queue full | Apply documented drop/backpressure policy |
| Any active state | Reset | Reinitialize local state according to recovery contract |

An event-driven model is not inherently nonblocking, real-time or concurrency-safe. Specify event ownership, queue capacity, timing, and synchronization. Use an independent test model to exercise each edge in the state diagram.

## 4. Bluetooth Low Energy (BLE)

Bluetooth LE is a low-energy wireless technology with multiple layers. Advertising allows a device to send discovery or broadcast information. A connected link enables scheduled communication. GAP defines roles and procedures associated with discovery and connection. ATT provides attribute operations and GATT organizes attributes into services and characteristics.

| Layer | Question | Terms |
| --- | --- | --- |
| GAP/link | Who advertises, scans or establishes a connection? | Peripheral, central, broadcaster, observer |
| ATT/GATT | How are attributes arranged and accessed? | Client, server, service, characteristic, descriptor |
| Application | What does an attribute represent? | Version, units, scale, flags and validity |

A central/peripheral role is not the same as a GATT client/server role. A GATT server provides attributes that a client can access. A connected device can participate in different application roles. A characteristic may expose read, write, notify or indicate properties subject to access rules.

```mermaid
sequenceDiagram
  participant P as Wearable GATT server
  participant C as Phone GATT client
  P->>C: Advertising data
  C->>P: Establish connection
  C->>P: Discover service and characteristics
  C->>P: Configure notifications
  P-->>C: Characteristic value notification
  P->>C: Characteristic value indication
  C-->>P: ATT confirmation
```

Notifications do not require an ATT confirmation. Indications do. A notification is not necessarily equivalent to unacknowledged physical-layer delivery: other layers have their own reliability. Even an ATT confirmation does not prove that an application database stored the measurement.

### Worked I2: payload limits

For an ordinary ATT Handle Value Notification, an ATT_MTU=23 permits up to 20 bytes of value after subtracting one opcode byte and two handle bytes (assuming the implementation and attribute permit that value). At ATT_MTU=247, the analogous value limit is 244 bytes. This calculation does not establish link-layer packet count, actual throughput, device negotiation, or available resources.

**Extended example:** A reading contains six 16-bit channels at 100 Hz, so raw payload is 12×100 = 1200 B/s. At most one such reading fits in a 20-byte notification payload before any additional metadata. With 244 bytes, twenty complete 12-byte readings occupy 240 bytes before metadata. Batching changes delay and loss behavior. If the link cannot deliver the required payload reliably, consider a different data representation, feature calculation, rate, or negotiated parameters. Do not assume a particular notification rate or physical link capacity without measuring it.

#### Worked I2a: size a batch for capacity **and** latency

A **batch** groups consecutive samples into one application value. The usable value length is not the advertised MTU: for one ordinary Handle Value Notification, the one-byte opcode and two-byte handle already use three bytes. The Bluetooth SIG [Core 7.0 ATT specification](https://www.bluetooth.com/wp-content/uploads/Files/Specification/HTML/Core_v7.0/out/en/host/attributeprotocol-att--specification.html), §§3.2.8–3.2.9 and 3.4.7.1, also limits attribute values to 512 bytes; on the fixed ATT bearer, exchanged receive MTUs use the smaller value. For this example, select the actual established MTU M, and cap value length at V = min(M − 3, 512, application/stack value limit). Other procedures have different overhead. Do not rely on a long value being automatically delivered in multiple ordinary notifications.

Suppose a hypothetical 100 Hz wearable sends six 16-bit channels (S = 12 bytes per sample) with an 8-byte application header H (version, sample count, starting sequence, and a time anchor under a separately defined wire format). Samples arrive every T = 10 ms. The oldest sample may wait at most A = 50 ms **just for local batching**. Assume that acquisition is perfectly periodic and that a batch is released immediately when filled, before queueing or radio service.

- Size limit: H + B × S ≤ V; therefore B_size = floor((V − H) / S).
- Age limit: the first of B samples waits (B − 1) × T, not B × T. Thus B_age = floor(A / T) + 1.
- If H > V or a complete sample cannot fit, no batch is feasible. Otherwise choose B = min(B_size, B_age) or a smaller positive batch. A shorter batch trades more headers for less waiting.

| Effective ATT MTU | Value budget V (B) | Size-only samples | Chosen B | Value bytes used | Oldest wait | Full batches/s (long-run ideal) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 23 | 20 | 1 | 1 | 20 | 0 ms | 100 |
| 64 | 61 | 4 | 4 | 56 | 30 ms | 25 |
| 100 | 97 | 7 | 6 | 80 | 50 ms | 16.67 |
| 247 | 244 | 19 | 6 | 80 | 50 ms | 16.67 |
| 517 | 512 | 42 | 6 | 80 | 50 ms | 16.67 |

The table assumes no lower application/stack limit. At MTU 247 the size-only choice of 19 waits 180 ms; even though it fits, it violates the local deadline. Increasing MTU beyond what the latency budget permits does not reduce this ideal batch rate. Neither the table's batch rate nor the local age is measured BLE throughput or end-to-end latency.

**Independent practice.** Recalculate with MTU 64 and A = 25 ms: 4 samples fit by size, 3 by age, using 44 value bytes; the oldest waits 20 ms. Build a small integer function returning zero for infeasible inputs; test exact fits, one-byte-too-small limits, A = 0, A just below T, and a reduced stack limit. Independently enumerate feasible batch sizes and compare the largest; deliberately omit H or the +1 and find a failing test. Validate unsigned subtraction before computing capacity and reject nonpositive sample size/period. In a real implementation, flush partial batches at their oldest-sample deadline (also if acquisition stalls), define overflow/reconnect and loss policy, and measure queue delay, actual radio service and receiver arrival separately. Explain those distinct measurements and why a larger batch increases the number of samples affected if an application record is lost.

### Worked I3: a binary characteristic

Define a signed 16-bit, little-endian temperature value in increments of 0.01 °C. A value of 25.34 °C is 2534 decimal = 0x09E6 = wire bytes E6 09. -5.00 °C is -500 = 0xFE0C in 16-bit two's-complement representation = bytes 0C FE.

```python
import struct

def check(ok):
    if not ok:
        raise RuntimeError("encoding mismatch")

check(struct.pack("<h", 2534) == bytes.fromhex("e609"))
check(struct.pack("<h", -500) == bytes.fromhex("0cfe"))
check(struct.unpack("<h", bytes.fromhex("0cfe"))[0] == -500)
print("PASS: binary temperature encoding")
```

Document the signedness, byte order, scaling, valid physical range, version, and representation of unavailable data. A UUID identifies an attribute type; it does not communicate all encoding and validity semantics.

### Discovery, timing and power

Short advertising intervals typically trade faster discovery for more radio activity. Connection parameters, PHY, data length, MTU and connection-event scheduling affect effective throughput and energy. Parameters depend on the peer and controller; an application request is not a guarantee that the peer accepts particular settings. Measure end-to-end timing and energy on real hardware.

Pairing, bonding, link encryption and application authorization are different mechanisms. Pairing establishes security relationships/keys under a chosen method, bonding involves retaining keys for future use, and encryption protects a link; application logic must still enforce who may read or change particular data. Follow official stack and profile guidance.

## 5. MQTT messaging and persistent applications

MQTT is a publish/subscribe protocol. A publisher sends application messages to a topic and a broker forwards them according to subscriptions. The payload carries application-defined bytes, not a universally understood measurement format. Topic conventions, identity, quality and timestamp handling are system decisions.

| QoS level | Protocol delivery semantics | Application concern |
| --- | --- | --- |
| 0 | At most once | Missing messages are possible |
| 1 | At least once | Duplicate deliveries are possible |
| 2 | Exactly-once delivery within the defined MQTT protocol flow | Does not provide a distributed transaction with a database or physical effect |

A retained message stores the latest retained value for a topic under the configured rules. It is not the full history. A retained measurement may be stale, so clients must evaluate its timestamp, validity and applicable expiry. A Last Will can signal an abnormal disconnect under specific conditions; detection depends on connection behavior and configured intervals and is not necessarily immediate. MQTT 5 Clean Start and Session Expiry distinguish starting a new session from how long state survives disconnection.

### Worked I4: repeated operations

A client sends the command "toggle". The receiver toggles the indicator, but the reply is lost. Retrying toggles it again, reversing the intended effect. A command "set indicator ON" is idempotent: repeating it aims for the same resulting state.

For an effect that cannot be made naturally idempotent, an application protocol may use a durable command ID, authorization, state transitions, and recorded result. Acknowledging receipt before durably recording an operation yields different recovery behavior from acknowledging a committed result. Deduplication alone cannot ensure exactly-once physical actuation when the effect and its durable record cannot be made atomic; design explicit reconciliation or idempotent device behavior.

For measurements, a composite key (device_id, boot_id, sequence) can identify one logical sample if sequence values are never reused within that boot. A database unique constraint can reject repeated insertion of the same identity. Assign boot identity carefully so reboots cannot accidentally reuse prior IDs. Do not use MQTT Packet Identifier or DUP flag as a permanent application-level sample identity.

```mermaid
flowchart LR
  A["Record with application ID"] --> B["Bounded local outbox"]
  B --> C["Transport and broker"]
  C --> D["Validate and persist"]
  D --> E["Application acknowledgement"]
  E -.-> B
  classDef storageStage fill:#DBEAFE,stroke:#2563EB,color:#10223D;
  class B,D storageStage;
```

### Sample schema

Use a versioned representation; below is an example synthetic record, not collected personal data.

```json
{
  "schema_version": 1,
  "device_id": "sim-01",
  "boot_id": "boot-a",
  "seq": 17,
  "sample_time_ms": 340,
  "time_basis": "device_monotonic_since_boot",
  "value": 2534,
  "scale": 0.01,
  "unit": "degC",
  "quality": "valid"
}
```

A gateway may append receive time and estimate UTC using synchronization. The device's monotonic sample time is not the same as the gateway's wall-clock receive time. Define clock uncertainty and timestamp wrap/restart behavior.

**Original application trace:** A consumer receives sample IDs 10,11,11,12 from the same authenticated device boot session. The expected inserted logical IDs are 10,11,12. A repeat with different content for the same ID is a conflict requiring a policy; blindly accepting or silently replacing it may hide corruption.

```python
import sqlite3

db = sqlite3.connect(":memory:")
db.execute(
    "CREATE TABLE samples (device TEXT, boot TEXT, seq INTEGER, value INTEGER, "
    "PRIMARY KEY (device, boot, seq))"
)
records = [("node-1", "boot-a", 10, 72),
           ("node-1", "boot-a", 11, 74),
           ("node-1", "boot-a", 11, 74),
           ("node-1", "boot-a", 12, 75),
           ("node-1", "boot-b", 0, 76)]
for device, boot, seq, value in records:
    with db:
        previous = db.execute(
            "SELECT value FROM samples WHERE device=? AND boot=? AND seq=?",
            (device, boot, seq)
        ).fetchone()
        if previous is None:
            db.execute("INSERT INTO samples VALUES (?, ?, ?, ?)",
                       (device, boot, seq, value))
        elif previous[0] != value:
            raise ValueError("conflicting payload for duplicate ID")
rows = db.execute("SELECT device, boot, seq FROM samples ORDER BY boot, seq").fetchall()
if rows != [("node-1", "boot-a", 10), ("node-1", "boot-a", 11),
            ("node-1", "boot-a", 12), ("node-1", "boot-b", 0)]:
    raise RuntimeError("unexpected stored rows")
print("PASS: application deduplication trace")
```

The in-memory database is only a single-process illustration. It is not crash-persistent and does not prove concurrency correctness or durable acknowledgements. A real system needs applicable transaction isolation, conflict handling, persistent storage and a defined acknowledgement protocol.

### Worked I4a: sequence rollover is not a reboot or a duplicate

A small counter on a sensor is useful for tracking order, but it eventually repeats. An 8-bit counter runs 254, 255, 0, 1. Comparing raw integers would label 0 older than 255. For a b-bit **serial number** (wrapping counter), define M = 2^b and the forward modular distance from the latest accepted number a to candidate c as `d = (c - a) mod M`, in the range 0 through M-1.

| Distance | Interpretation within the stated bounded window |
| --- | --- |
| 0 | Same counter value; not proof of the same logical sample |
| 0 < d < M/2 | Ahead |
| d = M/2 | Ambiguous; do not choose an order |
| M/2 < d < M | Behind |

This is the comparison idea in [RFC 1982, Section 3.2](https://www.rfc-editor.org/rfc/rfc1982.html#section-3.2), applied here to a hypothetical telemetry protocol, not an MQTT requirement. Only use it for an authenticated, known stream epoch when the true separation is strictly less than half the counter space. A very old delayed record or a long receiver outage can look new after wrap; the half-range rule cannot prove freshness. Do not sort an arbitrary unbounded history using this pairwise relation. Implement modulo arithmetic explicitly with a wide enough type; C signed remainder of a negative value is not mathematical modulo.

**Trace, M=256.** Latest=253. Receive 254, 255, 0, 255, 1, 129. A latest-only receiver advances to 254, 255, 0, leaves latest at 0 for the late 255, then advances to 1. The 129 has a distance of 128 and must trigger an ambiguity/resynchronization policy, not advance the watermark. A receiver that promises delivery of out-of-order measurements needs a separate bounded reorder buffer and a gap/expiry policy; a latest-only receiver is not a lossless logger.

A 16-bit counter incremented for every 100 Hz sample wraps in 655.36 seconds and reaches half-range after 327.68 seconds. Budget the maximum separation in **sample counts**, including lost samples and disconnection, not just delivered-packet delay. If an outage can violate the bound, require a reliable new anchor/epoch before trusting order.

**Separate identity from order.** The earlier database key (device, boot, seq) is unique only if seq is never reused during that boot. With a wrapping counter, (device, boot, 0) could designate many different samples from a long-running device. Use a sufficiently wide non-repeating logical sample ID with an enforced rollover policy, or include a producer-managed generation/epoch that changes before reuse (and survives or is replaced safely after reboot). A retry carries the original logical ID, not a freshly generated one. Reconstructing generation from receiver arrival order alone is unsafe with late packets and long disconnects. Deduplication, authentication, freshness and ordering are separate guarantees.

**Practice.** Before implementing anything, trace 253 to 0 across wrap and compare 0 with 128. Create a pure comparison function returning SAME, AHEAD, BEHIND or AMBIGUOUS; exhaust all 65,536 pairs of 8-bit values, including reversed pairs. Use a nonwrapping reference timeline to test every valid separation from -127 to +127; deliberately substitute ordinary integer comparison and demonstrate the failure. Simulate three complete 8-bit wraps and a retry after wrap to test that distinct logical samples are not discarded and that retries keep their identity. Explain the chosen counter width and recovery contract. A host model evaluates arithmetic and identity only; radio behavior, time synchronization, persistence and security must be validated separately.

## 6. Disconnection, queueing, and recovery

**Worked I5:** One sample per second serialized to 120 bytes produces 86,400×120=10,368,000 B after 24 hours, approximately 9.89 MiB. Filesystem and database metadata increase this amount. On a small MCU, a full day may be impossible; decide whether to retain aggregates, store recent records, use external storage, or intentionally record loss.

| Fault | Design choice | Test |
| --- | --- | --- |
| Broker unavailable | Bounded outbox and backoff | Stop local broker and restart |
| Duplicate record | Application identity and deduplication | Replay known ID |
| Out-of-order data | Sequence/timestamp and defined reorder policy | Deliver adjacent events reversed |
| Stale state | Expiry/quality metadata | Replay old state |
| Full storage | Reject/newest-drop/oldest-drop according to requirement | Fill capacity |
| Device reboot | Boot ID, persistent state and recovery | Reinitialize with synthetic state |
| Invalid certificate | Reject and log cause without disabling verification | Local test invalid peer configuration |
| Interrupted update | Verification and controlled recovery | Model interrupted stages before board testing |

**Worked I6:** Exponential full-jitter backoff with base 1 s and cap 32 s. At attempt k=0..5, choose a random delay from zero to min(32,2^k) seconds, with upper bounds 1,2,4,8,16,32. Reset the attempt count after relevant success. This is an illustrative engineering policy, not an MQTT requirement. Define count, cap, lifetime, cancellation and retryable conditions; not every error should be retried.

Estimate backlog recovery. A node accumulates 600 records offline; the consumer can drain 20/s while new records arrive at 5/s. Under a constant-rate approximation, recovery of the queued backlog takes 600/(20-5)=40 s. If the producer matches or exceeds service capacity, the backlog never drains without a policy change.

## 7. Embedded system security foundations

Security begins with trust boundaries and a threat model, not merely encryption. Identify what must be protected: device identity, firmware authenticity, access rights, private data, and product availability. Identify the external input paths, authorized users and update process.

```mermaid
flowchart LR
  A["Authorized device"] --> B["Validate frame and identity"]
  B --> C["Authenticated encrypted transport"]
  C --> D["Authorization and schema checks"]
  D --> E["Protected storage"]
  F["Verified update manifest"] --> G["Device update policy"]
  G --> A
  classDef trustStage fill:#DCFCE7,stroke:#15803D,color:#143B24;
  class B,C,D,G trustStage;
```

| Mechanism | Purpose | Does not by itself establish |
| --- | --- | --- |
| Bounds/schema validation | Reject malformed input | Source authenticity |
| CRC/checksum | Detect certain accidental errors | Identity or cryptographic integrity |
| Cryptographic hash | Fingerprint data | Who created the data |
| MAC (message authentication code) | Integrity/authenticity with shared secret | Public verifiability or access rights |
| Digital signature | Verify integrity and authenticity with a trusted key | Confidentiality |
| TLS | Protect channel and authenticate peer as configured | Application authorization or data retention |
| Secure boot | Authenticate permitted boot software | Complete application security |
| Authorization | Grant specific permitted actions | Identity unless established separately |
| Rollback policy | Restrict disallowed old software versions | Recovery of every possible failure state |

Use established, maintained cryptographic libraries and platform security mechanisms. Do not design custom encryption. Correct certificate validation includes trusted CA/key policy, intended peer identity and relevant certificate validity; turning verification off is not a repair. Administrative credentials and device keys must not be committed to a repository or emitted in logs. Use unique identities, restricted permissions, credential provisioning and revocation workflows appropriate to the product.

### NIST IoT security capability baseline

NISTIR 8259A provides a useful starting point for requirements, not a product certification. Consider the following capability areas:

| Capability area | Example requirement for learning project |
| --- | --- |
| Device identification | Unique logical identity with secure provisioning plan |
| Device configuration | Only authorized entities may change settings |
| Data protection | Protect sensitive records in transit and storage as appropriate |
| Logical access to interfaces | Disable or restrict unused interfaces and privileges |
| Software update | Verify authorized updates and handle interruptions |
| Cybersecurity state awareness | Record relevant events without disclosing secrets |

For a wearable, minimize sensitive data collection and retention. In this repository, use synthetic data. If a product later handles personal measurements, consider consent, access control, retention/deletion, threat model and relevant legal/product requirements.

### Safe parsing as a security boundary

Given a received buffer of 12 bytes with an application field claiming 100 payload bytes, reject before accessing the purported payload. A valid accidental-error checksum does not make missing bytes present or prove trust. Check both actual length and maximum protocol length, integer arithmetic, schema version and legal values before allocation or processing. Use fuzz or exhaustive small-case tests restricted to your own parser and model.

### Worked I5 (preparation): bind metadata to the protected reading, not just the reading itself

**Authenticated encryption with associated data (AEAD)** protects the confidentiality of plaintext and checks its integrity together with **additional authenticated data (AAD)**, which remains visible. A receiver supplies the expected AAD and nonce/key context to the chosen protocol/library when opening a protected message. Successful authentication means the protected message and associated bytes match that cryptographic context under its security assumptions; it does not establish application permissions, freshness or a true physical measurement.

Suppose an established authenticated wearable protocol carries a synthetic reading of 78 BPM. The receiver needs to interpret the message using an authenticated schema version, message type, stream/session identity (when not already bound by the protocol) and sequence number. If a header affects security or interpretation, that header must be bound to the message, either by the established protocol or by its documented application-level authenticated-data mechanism. A header left outside the protection must not be trusted for the eventual decision. AAD is not secret: do not put a real patient's name, health reading or unnecessary persistent identifier in a visible header merely because it is authenticated. Metadata, lengths and traffic timing can also reveal information.

**The byte representation matters.** If several variable-length fields are concatenated without a defined boundary, distinct field tuples can have identical bytes. The following deliberately tiny encoding exercise uses two ASCII strings, each 0–3 bytes; the length fields are one unsigned byte each. It demonstrates unambiguous serialization only, not a network message format or an encryption implementation.

| Tuple of synthetic fields | Naive concatenation (hex) | Length-prefixed representation (hex) |
| --- | --- | --- |
| ("A", "BC") | 41 42 43 | 01 41 02 42 43 |
| ("AB", "C") | 41 42 43 | 02 41 42 01 43 |
| ("", "ABC") | 41 42 43 | 00 03 41 42 43 |

A cryptographic library sees bytes, not the intended tuple. The naive representation fails to bind the field boundaries, even if the bytes themselves are authenticated. The length-prefixed example includes the boundaries in the authenticated bytes. The decoding rule reads a bounded length and exactly that many bytes for each field, then requires the end of the input; it does not accept a prefix followed by unparsed bytes. Fixed-size fields with a specified byte order and width are another way to avoid ambiguity. Use your chosen standard's exact encoding rules. The requirement for a uniquely decodable representation of the protected data is described in [RFC 5116 §3.3](https://www.rfc-editor.org/rfc/rfc5116.html#section-3.3).

| Receiver stage | A safe teaching-level contract |
| --- | --- |
| Frame bounds | Verify available bytes, maximum lengths and supported framing before allocating or reading; header claims remain untrusted. |
| Cryptographic open | Let the standard protocol/reputable library authenticate ciphertext and required metadata, using its prescribed nonce and key selection rules. Never consume provisional plaintext on failure. |
| Application policy | Check that the established identity may send this record type, that it belongs to the intended stream and that the freshness/replay and semantic checks pass. |
| Commit application state | Only a permitted, valid, new synthetic reading may update the rolling average or stored readings. Keep failure diagnostics bounded and avoid revealing payloads or keys. |

The precise ordering of authorization, replay bookkeeping and schema checks depends on the established protocol. For instance, a protocol can reject an obviously stale candidate without cryptographic work, and may remember a valid authenticated sequence even if its application payload is unusable. The invariant in this exercise concerns *application data*: a rejected or duplicate record never changes the accepted-reading count or sum. The previous replay-window exercise concerns a separate security-state invariant. A successful cryptographic open is not a license to bypass either policy. See [RFC 5116 §§2.1–2.2](https://www.rfc-editor.org/rfc/rfc5116.html#section-2.1) and [libsodium's AEAD documentation](https://doc.libsodium.org/secret-key_cryptography/aead) for the distinction between protected plaintext and visible authenticated metadata. Follow the algorithm-specific nonce requirements, including safe restart and rekey handling; do not build your own AEAD or invent a new protocol from these illustrations.

**Independent practice:** First implement only the toy field encoder/decoder in a host test (no cryptography). Enumerate strings of 0–3 bytes over a small alphabet, including the zero byte, verify each tuple round-trips uniquely, compare against naive concatenation, and reject truncated encodings and trailing bytes. A valid encoding of a different tuple is not a parsing failure; authenticating those bytes is a separate job. Next model an application decision with independently supplied test flags for structural validation, cryptographic verification, authorization, freshness and semantic validity. Start at count=2, sum=168; a permitted valid new 80 BPM yields count=3, sum=248. Flip each flag independently and verify count=2, sum=168. Try a repeated delivery with valid authentication but freshness rejected. Never substitute this Boolean test harness for cryptography. In an actual implementation, separately test the maintained library's documented success/failure behavior using its known-answer tests and your own synthetic integration fixtures, including changed protected metadata.

Competency checkpoint: explain why authenticated metadata is not necessarily confidential, why an authentication tag cannot repair ambiguous serialization, and why valid authentication and application acceptance are different outcomes. The example verifies no actual encryption, device identity or health accuracy.

### Worked I5: authenticated replay rejection with a bounded window

A replay is a copy of an earlier valid message. If a captured encrypted heart-rate record is sent again, it may still authenticate correctly: authentication establishes that the protected bytes match an authorized key, not that this delivery is new. A receiver needs a freshness/replay policy in addition to its cryptographic library. A sequence number or epoch used for security decisions must itself be authenticated (for example, by a protocol's associated authenticated data); an unauthenticated field is only a candidate for a preliminary check. See [RFC 5116 §1.2](https://www.rfc-editor.org/rfc/rfc5116.html#section-1.2).

**Teaching model (not a production protocol).** Consider one authenticated sender and one established security context (epoch), positive nonwrapping sequence numbers, and a fixed four-entry receive window. The receiver stores the highest authenticated accepted sequence H and a W-bit bitmap; bit 0 represents H, bit 1 represents H−1, etc. The bitmap records which numbers within the window have already been accepted, including gaps. In this example, reject an incorrect context, invalid sequence or failed authentication without changing either state variable. Real standardized protocols manage keys, nonces, identity and state recovery themselves; do not implement encryption or a wire protocol from this model.

- The first authenticated packet initializes H and the bitmap to one. For a verified new high sequence s > H, advance by d = s−H; clear the bitmap if d ≥ W, otherwise shift left by d and retain only W bits. Set bit 0 and H = s.
- For a verified sequence s ≤ H, calculate d = H−s. If d ≥ W, discard as too old. Otherwise, if bit d is already set, discard as a duplicate; if not, accept the late packet and set that bit. Never shift by an out-of-range count in C. Use an unsigned type that can represent the entire window; define maximum value and avoid wrap within the modeled context.
- A pre-authentication rejection can sometimes save work, but never advance a committed receive window before successful authentication. With concurrent workers, recheck and commit replay state atomically; otherwise two workers may independently accept the same event. This is separate from durably committing application side effects.

| Incoming sequence (W=4) | Verified context and authentication? | Decision | H | Bitmap (H is rightmost bit) |
| --- | --- | --- | ---: | --- |
| 100 | Yes | First | 100 | 0001 |
| 102 | Yes | Advance by 2 (101 not yet seen) | 102 | 0101 |
| 101 | Yes | Accept late arrival | 102 | 0111 |
| 100 | Yes | Duplicate | 102 | 0111 |
| 106 | Yes | Advance by 4, discard old window | 106 | 0001 |
| 102 | Yes | Too old: difference = 4 | 106 | 0001 |
| 1000 | No (bad authentication) | Reject without advancing | 106 | 0001 |
| 105 | Yes | Accept late arrival | 106 | 0011 |
| 107 | No (wrong context) | Reject without advancing | 106 | 0011 |
| 107 | Yes | Accept new high | 107 | 0111 |

The four-bit window is deliberately tiny for a hand trace; it is not a protocol recommendation. Larger windows allow more legitimate reordering at the cost of state and complexity. After a reset, a device must not simply forget replay history and reuse old keys/nonces as if the previous context did not exist; use an established protocol's safe state-restoration or authenticated fresh-context procedure. Replay filtering is also not a substitute for a real timestamp/age requirement, application authorization, or durable idempotency. For standards-based examples see [RFC 4303 §3.4.3](https://www.rfc-editor.org/rfc/rfc4303.html#section-3.4.3) (ESP window after integrity verification) and [RFC 8613 §§7.2–7.5](https://www.rfc-editor.org/rfc/rfc8613.html#section-7) (OSCORE replay state, atomicity, freshness and reset). Neither standard is implemented in this exercise.

**Practice without hardware.** Implement only this state model using an externally supplied test Boolean for verified authentication and a synthetic context ID, never a homemade authenticator. Compare decisions and complete window state after each event against an independent set of previously accepted sequence numbers, discarding numbers outside the current window. Try window sizes 1, 2, 4 and 8; cover invalid/zero inputs, duplicates, out-of-order arrivals, jumps equal to or greater than W and an invalid high sequence followed by a valid late record. Deliberately move the state update before authentication and show why the valid late packet is then wrongly rejected. Explain why accepting a packet once per context does not, by itself, make stored health readings confidential or the product secure. This is a model-only test; it establishes no actual encryption, BLE security, persistent replay protection, or product compliance.

### Worked I5a: useful diagnostics without copying private readings

A **diagnostic** describes what happened to the system; a measurement describes what happened to the person or environment. The same firmware may need both, but they do not need the same destination. Printing a synthetic BPM for a learner in an interactive demo is different from recording an actual person's BPM in an operational log. A terminal, crash report, exported debug file or cloud log may be retained and viewed by someone else. Treat these as additional trust boundaries. For guidance see [MITRE CWE-532](https://cwe.mitre.org/data/definitions/532.html), [OWASP Logging Cheat Sheet: Data to exclude and Verification](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html#data-to-exclude), and [NIST IoT cybersecurity state awareness](https://pages.nist.gov/IoT-Device-Cybersecurity-Requirement-Catalogs/technical/state/).

**Board-free contract:** use fictional heart-rate lines only. The application classifies each complete input attempt exactly once: accepted sample, rejected input, or overlong line. An overlong line is drained to its boundary and classified once, even if its prefix looks like a valid number; a quit command and normal end-of-stream are control events, not samples. This example assumes successful input acquisition except for the stated validation failures; an actual I/O error needs its own policy. Separate the authorized demo display and sample buffer from an operational diagnostic summary. Pass only an internal outcome code to the diagnostics module, not the raw line, the parsed value, a patient identifier, or arbitrary error text.

| Synthetic input in order | Application action | Diagnostic category |
| --- | --- | --- |
| 78 | Accept into sample buffer | ACCEPTED |
| TEST_NOT_REAL | Reject without changing sample buffer | INVALID |
| 78 followed by 35 letters | Drain one overlong line; reject | TOO_LONG |
| 90 | Accept into sample buffer | ACCEPTED |
| q | Finish the session | None |

For the fictional example, the sample buffer receives two numbers and the local demo may display their mean (84 BPM). The operational summary instead contains only accepted=2, invalid=1, too_long=1, plus any required bounded-counter flags. It must contain neither the readings nor rejected input. This is data minimization: collect only what is justified for the specific purpose. It is not anonymity; even activity counts may disclose behavior and must be protected and retained only as necessary.

**Bound memory and counter range.** Repeated malformed samples must not create an indefinitely growing log or wrap a counter into a misleading small count. For a one-session outcome summary, define three counters and three overflow flags, initially zero. When an outcome arrives, increment its counter if below the chosen cap; otherwise hold at the cap and set its flag. A flag means additional events occurred beyond the reported count, not that the cap itself was reached. Ignore control events. In an implementation, validate the event code before indexing; choose an unsigned counter width based on the real observation interval and event rate. The toy cap of 3 below is intentionally small.

| Outcome sequence | Accepted count / overflow | Invalid count / overflow | Too-long count / overflow |
| --- | --- | --- | --- |
| Start | 0 / false | 0 / false | 0 / false |
| A, I, A | 2 / false | 1 / false | 0 / false |
| Then A | 3 / false | 1 / false | 0 / false |
| Then A, L | 3 / true | 1 / false | 1 / false |
| Then I, I, I, control | 3 / true | 3 / true | 1 / false |

Each row after Start is cumulative; A = ACCEPTED, I = INVALID, L = TOO_LONG. If counters are shared among tasks or copied for reporting, use a coherent synchronization/snapshot policy; a new session must reset counts and flags together. An exact total cannot be reconstructed from saturated counts. Real security/audit reporting may also require specific event metadata, protected time, access controls, integrity, rate limits and retention; these aggregate counters alone are not a complete audit trail. Do not disable required incident reporting just to minimize logs.

**Independent practice:**
1. Predict the two tables before implementing the module. Define three outcome codes and a summary function; use a fixed output schema and constant message templates. The diagnostic module should not accept sample text or BPM as arguments.
2. Test each counter at cap−1, cap, cap+1; verify independent flags, control-event nonmutation, invalid outcome rejection, reset, zero samples and repeated overlong-line handling. Compare your results with a separate full-count tally of the test events, clipped to the cap only when producing expected results.
3. Feed two synthetic sessions with different accepted values and different rejected strings, but the same outcome sequence. Their diagnostic summaries must match byte-for-byte. Use invented marker strings, including delimiter/control-character tests in the parser/log boundary. Redirect input and capture program stdout, stderr and any actual diagnostic file separately, so terminal input echo is not confused with application output. Check the diagnostic sink for exact expected fields and absence of rejected input; accepted measurements may appear only in the intentionally authorized demo display.
4. Deliberately test a counter that wraps, a logger that echoes rejected text, and an overflow flag set when the cap is first reached. Your regression tests should fail for each defect. Explain why a successful synthetic test does not prove that real health records, crash dumps, BLE packets or storage are protected.

A portfolio claim for this stage should be limited to the implemented and tested data-handling contract. Do not claim encryption, clinical validation, hardware security, or compliance from a log-minimization exercise.

## 8. Secure software update and lifecycle

An over-the-air (OTA) update changes device software through a remote communication channel. Secure delivery is not enough; verify the update authorization, authenticity, integrity, compatibility and version at the device before booting it.

```mermaid
stateDiagram-v2
  [*] --> Current
  Current --> Downloading: authorized update
  Downloading --> Checking: complete candidate
  Downloading --> Current: interrupted transfer
  Checking --> Candidate: verification succeeds
  Checking --> Current: verification fails
  Candidate --> TrialBoot: activate safely
  TrialBoot --> Confirmed: health criteria pass
  TrialBoot --> Recovery: health criteria fail
  Recovery --> Current: authorized recovery
  Confirmed --> Current: new current version
```

An A/B design may retain a current slot and a candidate slot. It must define update metadata, activation and recovery with appropriate atomicity, trust and power-loss behavior. A recovery version must still be authorized; rollback protection and fallback recovery have to be designed together. Do not claim support for any boot chain without testing target platform specifics.

**Board-free exercise:** Model these abstract states with a table of accepted events. Inject incomplete download, failed signature verification (a synthetic boolean in the model), interruption before activation, failed candidate health check and repeated recovery. State which transitions are legal and check that the model never activates an unverified candidate. This exercise is about control-state correctness; it does not implement signature verification or prove a physical device is secure.

## 9. Industrial IoT and operational reliability

Industrial devices often have long service lives, intermittent connectivity, asset identity requirements, maintenance windows and calibration obligations. An application dashboard may support monitoring and analytics, but generic network/cloud connectivity does not provide a bounded real-time control channel. Place time-critical physical feedback in an appropriate local controller and use network telemetry/management under defined constraints.

| Concern | Implication |
| --- | --- |
| Asset identity | Associate measurements with correct machine, component and calibration |
| Offline operation | Define what functionality continues without network |
| Maintenance | Versioning, diagnostics and safe scheduled updates |
| Safety/security boundaries | Constrain remote privileges; local fail-safe behaviors |
| Quality | Track missing, stale, uncertain or invalid data |
| Scale | Broker capacity, queueing, backpressure and observability |

**Worked I7:** A synthetic normalized vibration RMS changes from 0.2 to 0.6. This may justify an inspection alert if a threshold is specified, but it does not by itself establish a fault or predict bearing life. Separate raw signal, derived feature, alert, inspection and outcome. Quantify false alerts and missed detections against relevant independent evidence.

A digital twin is a model associated with a physical asset and data. A purely synthetic system is more accurately described as a simulator or virtual node until an actual asset is connected and modeled. A visually impressive dashboard is not proof of prediction accuracy.

### Monitoring metrics

| Metric | Define before collecting |
| --- | --- |
| Delivery success | Logical accepted records / eligible generated records |
| End-to-end latency | Sample event to specified consumer application event |
| Duplicate rate | Duplicate logical record arrivals / total arrivals |
| Drop rate | Number intentionally discarded / generated in a stated window |
| Data age | Consumer time minus estimated sample time with clock uncertainty |
| Reconnection time | Start event, success event and network conditions |
| Energy per useful record | Energy boundary and successful record count |

## 10. Practical portfolio lab: resilient local telemetry

The [project guide](Projects.md) describes a planned offline-capable local IoT pipeline. Work in stages.

1. **Synthetic device.** Produce deterministic sensor records; version the format and include sequence, boot identity, units and quality.
2. **Parser tests.** Validate lengths, malformed fields, invalid ranges and partial stream chunks.
3. **Local consumer.** Confirm duplicate identity handling and explicit payload conflicts.
4. **Bounded outbox.** Define capacity, drop policy, persistence and application acknowledgement.
5. **Fault simulator.** Disconnect/reconnect, replay, reorder, expire and restart. Use a repeatable event schedule.
6. **Local broker.** Run an appropriately configured Eclipse Mosquitto instance on localhost and send synthetic records; do not expose unauthenticated services.
7. **Measurement.** Save timestamps, generated/accepted/dropped counters, resource use and configuration. Compare QoS settings under the same conditions and report the scope of the guarantees.
8. **Optional real BLE.** Connect a compatible development board and phone only when available; verify actual GATT and radio behavior. Add measured power and throughput separately.

Acceptance criteria: no invalid record is dereferenced beyond its bounds; duplicates follow declared application semantics; disconnection never produces unbounded growth; queue-full behavior is observable; reboot/replay behavior is documented; time basis, units and quality are preserved; tests can be rerun. The local examples do not demonstrate completed BLE hardware, real secure transport, OTA deployment, or production-level industrial reliability.

## 11. Exercises

1. ATT_MTU=100. What is the ordinary notification value bound assuming other limits allow it?
2. A receiver performs "toggle indicator" twice because of a lost acknowledgement. What is a more robust command semantics?
3. Ten nodes each produce two 100-byte records per second. How many payload bytes per hour?
4. Does a retained temperature necessarily represent the current temperature?
5. A TCP read returns only one of two header bytes. Should the application discard the stream data or process it as a complete message?
6. A connection with TLS is authenticated but a user requests a forbidden configuration change. What additional mechanism is required?
7. A queue has 50 records, incoming rate 5/s and outgoing rate 15/s. When does backlog reach zero in the constant-rate model?
8. Why might application-level deduplication still be insufficient for a non-idempotent external effect?
9. What evidence distinguishes a host-based IoT simulation from a tested wearable communication system?
10. A value reported at gateway receipt time may have been measured much earlier. Which fields are needed to establish freshness?

<details><summary>Worked answers</summary>

1. 97 bytes under the stated overhead/assumptions; other protocol and stack constraints remain.
2. Set the indicator to a specified state. For other effects use a documented identity, durable state and recovery protocol.
3. 7,200,000 bytes, about 6.87 MiB before overhead.
4. No. Evaluate timestamp, validity and expiry.
5. Neither: accumulate the partial header, validate after receiving it, then wait for the declared payload.
6. Application authorization, scoped to the identity and requested operation.
7. 50/(15-5)=5 seconds.
8. A crash between the physical effect and durable completion record can leave ambiguity. The architecture needs idempotency, transactional support where possible, or reconciliation.
9. Board and peer identification, negotiated link parameters, actual radio observations, measured throughput/latency/energy, test inputs and limitations.
10. Device identity/boot ID, sequence, sample timestamp and time basis, synchronization/uncertainty, receive timestamp, validity and expiry policy.

</details>

## 12. Open standards, official references, and scope

- [CU ECEE graduate course catalog](https://catalog.colorado.edu/graduate/colleges-schools/engineering-applied-science/programs-study/electrical-computer-and-energy-engineering/) and [ECEN course descriptions](https://catalog.colorado.edu/courses-a-z/ecen/): ECEN 5823 embedded firmware scope.
- [Bluetooth SIG LE Primer](https://www.bluetooth.com/bluetooth-le-primer/) and [GATT specification](https://www.bluetooth.com/wp-content/uploads/Files/Specification/HTML/Core_v6.3/out/en/host/generic-attribute-profile--gatt-.html): BLE roles, attribute procedures and supported behaviors; select actual stack/core version for implementation.
- [RFC 9293: TCP](https://www.rfc-editor.org/rfc/rfc9293.html), [RFC 768: UDP](https://www.rfc-editor.org/rfc/rfc768.html), [RFC 8446: TLS 1.3](https://www.rfc-editor.org/rfc/rfc8446.html): transport and channel security specifications.
- [OASIS MQTT 5.0](https://docs.oasis-open.org/mqtt/mqtt/v5.0/os/mqtt-v5.0-os.html): protocol flows, QoS, session state, retained messages and Will.
- [NISTIR 8259A](https://csrc.nist.gov/pubs/ir/8259/a/final) and [NISTIR 8259 Rev. 1](https://csrc.nist.gov/pubs/ir/8259/r1/final): IoT device security capabilities and manufacturer activities.
- [SEI CERT C](https://wiki.sei.cmu.edu/confluence/display/c/SEI+CERT+C+Coding+Standard): safe C input and memory handling.
- [CU Developing Industrial IoT specialization](https://www.colorado.edu/ali/developing-industrial-internet-things-specialization): related public industrial learning direction, not a substitute for a specific graduate syllabus.
- [Eclipse Mosquitto](https://mosquitto.org/download/): local broker tooling.

All numerical examples, diagrams and synthetic records are independently constructed for teaching. Device hardware, network deployment and production security require separate evidence; no real measurements or deployment are claimed by this notebook.
