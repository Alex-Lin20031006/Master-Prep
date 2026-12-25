# Embedded Systems Architecture｜嵌入式系統架構、組件與設計取捨

> [!NOTE]
> [CU Boulder ECEN 課程目錄](https://catalog.colorado.edu/courses-a-z/ecen/) 列有 ECEN 5803 Mastering Embedded Systems Architecture；系上 ESE 網頁與 catalog 的課程清單可能不同。本章補足系統整合的先備，不宣稱是 5803 當期完整 syllabus。先讀 [計算機組織](../Computer_Organization_and_Design.md)、[計算機架構](../Computer_Architecture.md) 與 [嵌入式系統設計](01_Embedded_System_Design.md)。

## 1. 系統層次與責任分工

電子產品不是只有一顆 CPU。哪個組件負責取樣、運算、多久完成、記錄和回傳，決定了系統的可靠性和電力需求。架構設計從資料流、規格及失敗模式開始，而非從選晶片開始。

~~~mermaid
flowchart LR
 S["Sensor<br/>取樣與資料就緒"] --> D["Peripheral / DMA<br/>搬運"]
 D --> Q["Bounded Queue<br/>有界緩衝"]
 Q --> C["CPU / DSP<br/>處理"]
 C --> O["BLE / Storage<br/>輸出"]
 T["Timer / clock"] --> D
 W["Watchdog / supervisor"] -.-> C
 V["Power supply"] -.-> S
 V -.-> C
 classDef hardware fill:#DCEAFE,stroke:#2563EB,color:#172D4E;
 classDef software fill:#DDF5E9,stroke:#16855D,color:#123528;
 classDef system fill:#FFF0D8,stroke:#B87812,color:#49310A;
 class S,D,T,V hardware;
 class Q,C software;
 class O,W system;
~~~

| 架構 | 合適情形 | 取捨 |
| --- | --- | --- |
| MCU bare-metal | 控制週邊、固定且簡單的工作 | RAM/Flash 有限；要自己管理事件和時間 |
| MCU + RTOS | 多個具期限的工作、事件協調 | 任務 stack、切換與同步成本 |
| MCU + DSP / accelerator | 重複數學運算、濾波或推論 | 資料格式與搬運、啟動成本 |
| SoC + Linux | 複雜網路、檔案系統、應用 | 開機時間與資源；普通 Linux 不保證硬即時 |
| FPGA | 自訂平行 datapath、低且可預期的週期延遲 | RTL、時序、驗證、板級工具門檻 |
| 混合系統 | 硬即時取樣分給 MCU，Linux host 做複雜 UI | IPC、時間同步、故障隔離 |

選擇題：一個低功耗量測節點每秒要處理 200 筆少量資料，UI 在手機上。與其一開始用 Linux 大板，不如先訂 RAM、latency、ADC、通訊及電流預算，再比較 MCU＋RTOS 與 bare-metal。不是說每個低功耗產品都只用 MCU。

## 2. ARM Cortex-M 的開機與 memory map

Cortex-M 的 startup code 會提供 reset/exception handlers 與 vector table；常見流程為 reset handler → system initialization → C runtime 初始化資料區域 → main。實際 vector table 位置、bootloader 與啟動次序須查 device reference manual 和 startup source。Arm CMSIS-Core 定義共同的 NVIC 等存取介面，並不使所有周邊相同。

~~~mermaid
flowchart TD
 R["Reset"] --> V["Vector / startup"]
 V --> I["初始化 clocks / system"]
 I --> C["C runtime<br/>data / bss init"]
 C --> M["main<br/>peripheral init"]
 M --> L["super loop 或 scheduler"]
~~~

設計者用 linker script 把指令、常數、已初始化靜態資料與零初始化資料安排至合適 Flash / RAM。常見 .data 要有執行時 RAM 布局以及載入時映像；.bss 只需在啟動時清零，不宜簡化成「所有 section 都佔兩份 Flash」。map file 可追蹤 module、symbol 與空間，但 stack 使用峰值仍需要適合的分析和量測。

**自編題 A1：** 假設有 32 KiB SRAM，靜態／全域資料 6 KiB、兩個 task stacks 各 3 KiB、DMA buffers 4 KiB，先不計 heap／OS metadata。剩餘 16 KiB。分配到 32 KiB 剛好滿不能代表安全；要留 alignment、RTOS 內部管理、ISR stack、峰值餘裕並驗證 stack high-water mark。

## 3. 記憶體階層、CPU 介面與 buffer 交換

CPU 操作的暫存器、cache、外部記憶體、MMIO 具不同一致性和 latency 特性。DMA 避免 CPU 搬動每筆資料；但仍需 CPU 配置、處理邊界及錯誤。若 cache 與 DMA 的 coherency 沒有由硬體保證，可能需要 clean/invalidate、buffer alignment 和 memory barriers，具體操作由目標 CPU/SoC 文件決定。不能用 volatile 代替同步。

~~~mermaid
sequenceDiagram
  participant S as Sensor
  participant D as DMA
  participant B as Ping/Pong buffer
  participant C as Worker
  S->>D: samples
  D->>B: fill buffer A
  D-->>C: complete event
  D->>B: fill buffer B
  C->>B: process A
  C-->>B: release A
~~~

**例 A2：** 200 samples/s，每個 buffer 32 samples，填滿需 0.16 s=160 ms；兩個 buffer 可一邊寫 B、一邊讀 A。若 worker 某次需要 180 ms，光看平均速度可能沒問題，但此策略可能覆寫未處理的 A。必須明訂滿隊列策略（拒絕、drop oldest 或 degraded mode）、丟樣統計，且實測最壞時間。每筆 8 bytes，雙 buffer 純資料 512 bytes。

## 4. I/O 不是只有 baud rate

| 介面 | 典型用途 | 要讀的資料 |
| --- | --- | --- |
| UART | console 與 serial device | baud、frame、flow control |
| SPI | 螢幕、Flash、sensor | clock mode、CS、bit order、device max clock |
| I²C | 多個低／中速 sensor | 7/10-bit address、ACK/NACK、START/repeated START、電氣拉電阻 |
| Timer / PWM | 週期取樣、一般控制輸出 | clock tree、prescaler、reload、duty、更新時序 |

**例 A3：** 假設 UART 115200 baud、8N1（1 start+8 data+1 stop），理想 payload 上限 11,520 bytes/s，還不含訊息格式、停止或軟體延遲。I²C 假設 400kHz、讀兩個 data bytes 且須先寫 register pointer：address W、register byte、address R、data1、data2，共五個八位元 byte（各加 1 ACK/NACK clock），理想 45 clocks=112.5 µs；不含 START/STOP、stretching、重試及 driver 成本。這是示意交易，不是任何特定感測器的讀取協定。

~~~mermaid
sequenceDiagram
  participant M as I2C controller
  participant T as Target
  M->>T: START, addr + W
  T-->>M: ACK
  M->>T: register pointer
  T-->>M: ACK
  M->>T: repeated START, addr + R
  T-->>M: ACK
  T->>M: data 1
  M-->>T: ACK
  T->>M: data 2
  M-->>T: NACK, STOP
~~~

實機除錯：先確認電源／GND、電平、SCL/SDA 或 SPI 的 CS 是否合理，再看 protocol decode、ACK、sensor ID、錯誤碼。不能僅從一個 driver return code 判定線路正常。

## 5. CPU、DSP、FPGA、NPU 的工作分配

資料路徑（datapath）負責運算與搬動；控制路徑（control path）選擇動作順序。若 N 個元素對每筆做相同計算，DMA＋SIMD / DSP 或 RTL 可能比 CPU scalar 有優勢，但小批次可能被啟動成本吃掉。先量 total latency 與 throughput，別只比較 GHz。

**例 A4：** FPGA 某 pipeline 以 50MHz 工作，深度 8 cycles，穩態每 cycle 接收一筆，沒有 stall。首筆延遲 160 ns，穩態間隔 20 ns；假設送 100 筆，首筆到末筆間隔 99 cycles，從首筆進入到末筆輸出共 107 cycles=2.14 µs（此定義以首筆進入時為 cycle 0）。真實 valid/ready stalls 或 clock crossing 會改變結果。要檢查 [FPGA 筆記](07_Programmable_Logic_Embedded_Design.md) 的 latency 與 initiation interval。

## 6. 板級決策與工程證據

先定義 requirements、架構預算、可觀測性。初始 bring-up 不要一次開啟所有周邊；從供電、reset、clock、最小 serial log、單一週邊、整合逐步增加。開發板的 datasheet、reference manual、errata document、schematic 是不同文件，不能互相替代。

| 文件 | 回答什麼 |
| --- | --- |
| Datasheet | electrical limits、pin、clock、memory、part variants |
| Reference manual | register 及 peripheral 行為 |
| Errata | 已知 silicon 問題與 workaround（版本相關） |
| Board schematic | 接腳、regulator、連接器對應 |
| Driver／HAL API | 軟體的抽象介面、初始化與錯誤回傳 |
| Logic analyzer / oscilloscope capture | 觀測訊號、時序與電氣條件 |

不要只在 README 寫「使用 STM32」。應記錄 board/MCU 型號、compiler/toolchain、firmware commit、測試證據、驅動的資料手冊章節、限制。主機模擬、RTOS port、實板測試是不同階段；不能互相替代。

## 7. 練習：系統預算

1. 25 samples/s，每筆 12 bytes，要求 buffer 能承受 worker 暫停 0.8s，忽略其他因素。最低需要多少 samples／bytes？
2. MCU 64 KiB SRAM，global 12KiB、RTOS stacks 16KiB、buffers 8KiB，剩多少？這是不是堆疊一定不會溢位的證明？
3. UART 9600 baud 8N1，傳 24 bytes 理想需多久？
4. Linux app 與 MCU 都叫 ARM64/Arm，為何不能直接交換 executable？
5. 一個 I²C device 讀取正常一次，能證明每次都準時嗎？設計兩個測試。

<details><summary>解答</summary>

1. 約 20 筆／240 bytes；實際另留 burst、先到達資料和額外 metadata。2. 28 KiB；不是，需考慮各 stack 實際峰值。3. 24×10/9600=0.025 s=25ms。4. ISA、位寬、ABI、OS、peripheral 與 loader 等都需相容；Cortex-M 與 Arm64 主機本來就是不同執行目標。5. 不能；以正常連續負載測 latency/jitter，另注入 NACK／timeout 並驗證 bounded recovery 與錯誤回報。

</details>

## 8. 來源與實作範圍

- [CU Boulder ECEN 目錄](https://catalog.colorado.edu/courses-a-z/ecen/)：課程概念與先備；不代表當期開課或正式大綱。
- [Arm CMSIS-Core: overview](https://arm-software.github.io/CMSIS_6/latest/Core/index.html) · [Startup](https://arm-software.github.io/CMSIS_6/latest/Core/startup_c_pg.html) · [NVIC](https://arm-software.github.io/CMSIS_6/main/Core/group__NVIC__gr.html)：處理器共同介面、reset 與 interrupt。
- [NXP UM10204](https://www.nxp.com/docs/en/user-guide/UM10204.pdf)：I²C 規格，閱讀 electrical/timing/transfer 部分。
- [UT Austin Serial Communication](https://users.ece.utexas.edu/~valvano/Volume1/IntroToEmbSys/Ch9_SerialCommunication.htm)：UART、serial 資料交換及 interrupt。
- [AMD UG949 CDC 指南](https://docs.amd.com/r/2024.1-English/ug949-vivado-design-methodology/Clock-Domain-Crossing)：跨時脈域需實作適合電路和驗證；不要假設 timing exception 可修復同步問題。
- [Linux DMA API HOWTO](https://docs.kernel.org/core-api/dma-api-howto.html)：Linux driver 的 DMA mapping、sync 與 cache 一致性語境。MCU 需查自己的平台文件。

數值例題由 [check_practical_models.py](examples/check_practical_models.py) 重算部分核心運算，硬體與效能資料仍為教學假設。2026-12-24/25 查核。
