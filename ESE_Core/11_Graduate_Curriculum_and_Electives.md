# Graduate Embedded Systems｜課程能力地圖與延伸選修

> [!IMPORTANT]
> 本頁為自學能力地圖，不是學分規定或官方課程大綱。2026-12-24/25 查驗 [ECEE ESE subplan](https://www.colorado.edu/ecee/academics/graduate-programs/professional-masters/embedded-systems-engineering-and-internet-things)、[公開課程目錄](https://catalog.colorado.edu/courses-a-z/ecen/) 及 [PMP catalog](https://catalog.colorado.edu/graduate/colleges-schools/engineering-applied-science/programs-study/electrical-computer-and-energy-engineering/electrical-computer-engineering-professional-master-science-msece/)。系網列 7 門 core，catalog 另出現 5803；選課／必修依入學年度、當期 catalog 與 advisor 確認。不要由一份清單推定每學期都有開所有課。

## 1. 從零到研究所的能力依存圖

~~~mermaid
flowchart TD
 F["共同基礎<br/>數字、單位、時間、邏輯"] --> C["C/C++、Git、debug、test"]
 F --> E["電學、訊號、取樣"]
 F --> L["Logic / Digital Design"]
 C --> DS["資料結構與演算法"]
 L --> O["Computer organization / architecture"]
 C --> O
 E --> S["Sensor、低功耗"]
 O --> M["MCU、driver、I/O"]
 O --> P["FPGA / datapath"]
 C --> M
 DS --> M
 M --> R["RTOS / Linux / IoT"]
 M --> S
 S --> W["Wearable / AI"]
 R --> W
 P --> V["Verification / research"]
 W --> V
 classDef base fill:#E0E7FF,stroke:#4F46E5,color:#24214B;
 classDef core fill:#DBEAFE,stroke:#2563EB,color:#10223D;
 classDef app fill:#DDF5E9,stroke:#16855D,color:#123528;
 class F,C,E,L,DS base;
 class O,M,P,R,S core;
 class W,V app;
~~~

## 2. 核心課程：先備能力與自我驗收

| 課程（系網列） | 先讀 | 可驗收能力 |
| --- | --- | --- |
| ECEN 5613 Embedded System Design | [C](../C_Programming_and_Debugging.md)、[Logic](../Logic_Design.md)、[Architecture](08_Embedded_Systems_Architecture.md)、[01](01_Embedded_System_Design.md) | 解讀 register access，畫 I/O transactions、設計簡單 FSM、debug |
| ECEN 5623 Real-Time Embedded Systems | [02](02_Real_Time_Embedded_Systems.md) 與 [09](09_Verification_and_Reliability.md) | 算 utilization／response time，定義 queue/full、ISR responsibility |
| ECEN 5813 Principles of Embedded Software | [C](../C_Programming_and_Debugging.md)、[03](03_Embedded_Software_and_Linux.md) | C 固定型別、pointer、bit ops、module、Git、host test |
| ECEN 5823 IoT Embedded Firmware | [04](04_IoT_Firmware_and_Industrial_IoT.md)、[10](10_Wearable_Systems_and_Embedded_AI.md) | 事件驅動、BLE、格式、序號與掉線回復 |
| ECEN 5833 Low Power Embedded Design Techniques | [電學](../Electronics_and_Signals.md)、[05](05_Low_Power_Embedded_Design.md) | 電流/能量估算、duty cycle、電源設計閱讀及量測 |
| ECEN 5853 Embedding Sensors and Motors | [訊號](../Electronics_and_Signals.md)、[06](06_Embedding_Sensors_and_Motors.md) | 轉換 code/物理量、取樣、filter、回授與模型 |
| ECEN 5863 Programmable Logic Embedded System Design | [Logic](../Logic_Design.md)、[07](07_Programmable_Logic_Embedded_Design.md) | HDL、波形、pipeline、ready/valid、testbench、CDC |
| ECEN 5803（catalog 提到的架構課） | [08](08_Embedded_Systems_Architecture.md)、[Organization](../Computer_Organization_and_Design.md) | 理解 processor/OS 選擇、資料流、IP、系統預算與測試 |

核心期望是能力可用，不是先把每個主題背起來。第一次未學過 pointer 或電路的人，先由 5813/5613 的先備開始。C/C++ 實作和 debugger 練習尤其重要。

## 3. 選修能力索引（先備，不假裝是每堂課的正式教材）

| 選修方向（課程示例） | 基礎閱讀／補充 | 原創入門實作 |
| --- | --- | --- |
| Embedded AI (5003) | [穿戴式與 TinyML](10_Wearable_Systems_and_Embedded_AI.md) | 合成 IMU 特徵＋分類、compare baseline |
| Computer Security (5133) | §4 安全與 [04](04_IoT_Firmware_and_Industrial_IoT.md) | 在資料解析器模擬壞長度／重試；設計更新真偽檢查測試 |
| High Speed Digital Design (5224) | §5 PCB/SI、[邏輯](../Logic_Design.md) | 畫傳輸線與回流路徑，估算傳播延遲 |
| Advanced Computer Architecture (5593) | [Architecture](../Computer_Architecture.md) | cache/reference model、瓶頸與性能報告 |
| Advanced Embedded Software Development (5713) | [03](03_Embedded_Software_and_Linux.md)、§6 OS | Linux VM 內建立 service，處理短讀、死鎖及 deployment |
| Practical PCB Design (5730) | [電學](../Electronics_and_Signals.md)、§5 PCB/SI | 熟悉 schematic/BOM/layout/ERC/DRC 及製造輸出 |
| Embedded Computer Vision (5763) | §7 Vision | 合成圖、自行實作 threshold/blur，衡量 latency |
| Industrial IoT (5773) | [04](04_IoT_Firmware_and_Industrial_IoT.md) | offline/replay、狀態同步、安全邊界 |
| Concurrent Programming (5313) | §6 OS、[02](02_Real_Time_Embedded_Systems.md) | 比較 lock/atomic、測 lost update（安全 reference） |
| Compiler Construction (5523，課號以 catalog 為準) | §8 Compiler | 手算 token/AST/IR，實作 toy expression parser |
| Datacenter Scale Computing (5253) | §9 系統規模化 | 模擬多 client 與有界 queue；記 throughput/latency |
| Computer Aided Verification (5139) | [09](09_Verification_and_Reliability.md)、§10 | 寫 invariant，small-state search 檢查所有 transitions |

## 4. Computer Security 基礎｜先理解信任邊界

| 威脅 | 對應機制 | 容易誤會 |
| --- | --- | --- |
| 不可信輸入 | 長度／格式檢查、bounded buffer | CRC 正確不代表身份可信 |
| 惡意 firmware | signature authentication + integrity、受信任 key | 單純 checksum 不能證明來源 |
| 通訊資料遭讀取／改寫 | 適合的標準加密與 authenticated protocol | 加密不等於所有端點都可信 |
| 失去網路或更新中斷 | 可恢復配置、版本及 rollback | 重試不能無限進行 |
| 個資外洩 | 最小權限、少收集、限制保存 | public repo 不應存 secret |

**例 X1：** 傳入長度宣稱 payload=100 bytes，但 buffer 只收到 12 bytes。先拒絕，不可讀取後面不存在的資料。CRC 再正確也沒有理由接受越界長度。發版／更新使用現成受審核的標準函式庫，不自行發明加密演算法。

閱讀 [NISTIR 8259A](https://csrc.nist.gov/pubs/ir/8259/a/final)、[SEI CERT C](https://www.sei.cmu.edu/library/sei-cert-c-and-c-coding-standards/)；此處為防護與驗證學習，不含攻擊實作或活體系統操作。

## 5. PCB / Signal Integrity 入門

Schematic 定義元件與電氣連接；PCB layout 將元件與走線具體化；BOM 記實際料號；Gerber／drill 是製造資料之一。ERC/DRC 是規則檢查，不是實板功能與 EMI 證書。

~~~mermaid
flowchart LR
 S["Schematic<br/>net connections"] --> L["Layout<br/>placement, routing"]
 S --> B["BOM / exact parts"]
 L --> D["DRC + review"]
 D --> F["fabrication data"]
 F --> T["bring-up / measurement"]
~~~

**例 X2：** 長度 10 cm 的訊號線，假設 propagation delay 6 ns/m，單程約 0.6ns（此值僅例，實際 depend on stackup）。即使 clock 只有 1MHz，driver edge 的 rise time 若很短，仍可能看見傳輸線效應。理解 signal rise-time、return path、termination、controlled impedance 和 decoupling 的作用，而不按 clock frequency 一概判斷。

閱讀 [MIT 6.002](https://ocw.mit.edu/courses/6-002-circuits-and-electronics-spring-2007/) 和 [KiCad PCB Editor 9.0](https://docs.kicad.org/9.0/en/pcbnew/pcbnew.html) 的 board setup、DRC、fabrication output。商用 PCB/FPGA 工具若課堂指定，另查當期 lab 支援；KiCad 可自學原理，不保證替代任何課堂指定軟體。

## 6. OS / Concurrency / Embedded Linux

Process 有位址空間；thread 共享 process 的資源；atomic 只保證自身操作的特定原子與 ordering 性質；mutex 保護一個明確 invariant。SPSC ring（single producer/single consumer）和 multi-producer queue 需要不同的同步設計，不能在 C 中用普通變數並行讀寫並假設恰好正確。

**例 X3：** A hold lock L1 waiting L2；B hold lock L2 waiting L1。只將 priority 提高無法消除 cyclic wait。改為所有路徑按同一 lock order，並檢查取消、超時與例外路徑是否釋放已取得的資源。不要在鎖內執行未知耗時的 I/O。

OS lab：用 Linux VM（確認實際 target 與 host）做有限長度 pipe/socket 讀寫、確認 partial read/write；在設計中區分 application framing 和 TCP stream。用 [OSTEP](https://pages.cs.wisc.edu/~remzi/OSTEP/) 的 process、memory、concurrency、persistence 及 [Buildroot manual](https://buildroot.org/downloads/manual/manual.html) 補 Linux image、toolchain、rootfs。

## 7. Computer Vision：從 pixel 到 real-time

影像是依格式、stride、尺寸和通道解讀的資料，不是任意連續的 RGB bytes。先學 convolution、threshold、edge、image resize、camera calibration，之後再做 detector/tracker 與效能。

**例 X4：** 640×480、8-bit grayscale 一張 307,200 bytes≈300 KiB；30 fps 純資料率約 9.216 MB/s（不含 padding/metadata）。RGB888 三倍，約 27.648 MB/s。若 MCU SRAM 很小，應評估 line buffers、降解析度、feature-only、外部 RAM、壓縮與加速器，而非假設人人有完整 frame buffer。

原創小練習：給 3×3 灰階圖，中心亮度 100、鄰居八格均為 10。均值核得到 (100+80)/9=20（使用適當邊界策略）。這就是 blur 基礎，並非已部署到 camera。參考 [OpenCV 官方 Python tutorials](https://docs.opencv.org/4.13.0/d6/d00/tutorial_py_root.html) 的 core operations、image processing；逐步做合成影像，不必使用私人照片。

## 8. Compiler Construction：從語法到可執行指令

~~~mermaid
flowchart LR
 A["Source<br/>2 + 3 * 4"] --> B["Lexer<br/>tokens"]
 B --> C["Parser<br/>AST"]
 C --> D["Semantic check / IR"]
 D --> E["Optimization"]
 E --> F["Code generation / object"]
~~~

**例 X5：** parser 要使乘法的優先權高於加法；2+3*4 應建 AST add(2,mul(3,4))，結果 14。若當作 add(2,3) 再乘 4，得到 20，代表 grammar 或 parser 有錯。IR 可簡化常數運算，不能改變程式已定義的觀測行為。C 的 undefined behavior 是重要邊界。

閱讀 [LLVM Kaleidoscope tutorial](https://llvm.org/docs/tutorial/) 的 Lexer、Parser/AST、IR/code generation（C++ 上手後再動手）。先用紙筆 trace expressions、簡單 recursive descent，不要一開始就建完整 compiler。

## 9. Datacenter / scalable systems 的可移植概念

在多裝置或 gateway 場景，latency、throughput、backpressure、queue sizing、batching、cache 及 failure recovery 也很重要。分散式系統另有網路及失敗一致性問題。

**例 X6：** 訊息到達 120/s、消費者處理 100/s，queue 每秒淨增加 20 筆（固定速度模型）。初始空、容量 100 筆，約 5s 到滿；必須定義背壓／丟棄／擴展或調整需求。若有 burst，平均速率小於服務速率也不保證每次都不滿。以 [OSTEP](https://pages.cs.wisc.edu/~remzi/OSTEP/) 的系統概念、[MQTT 5.0](https://docs.oasis-open.org/mqtt/mqtt/v5.0/mqtt-v5.0.html) 的流量配額與 session 規則為起點。非正式分散式系統完整課，本領域還需更深入的一致性、故障模型、網路、storage 與 scheduling。

## 10. Formal Verification 入門

test case 是有限實例；invariant 是所有可達狀態都要滿足的條件；model checking 在指定有限模型／抽象內搜索可達狀態反例。若考慮的環境／initial state 不完整，結果也限制在模型內。

**例 X7：** 小型有限狀態機 Idle→Collect→Complete。規格：沒有啟動事件不允許 Idle→Complete；任何 error event 轉入 Error。列出每一組 state/event，對照是否滿足；未知或非法事件應有明確定義。進階：對有限 N 的 ring，形式化 0≤count≤N、不可讀未寫資料；用狀態探索產生 counterexample。讀 [Verification & Reliability](09_Verification_and_Reliability.md)、[AMD timing/CDC 指南](https://docs.amd.com/r/2024.1-English/ug949-vivado-design-methodology/Clock-Domain-Crossing)，進入 formal tool 前先學數理邏輯及狀態機。

## 11. 路線與進度標準

| 階段 | 合理自評 |
| --- | --- |
| Foundation | 不看範例能實作 C array + function + 0/count guard，能說明指標生命週期 |
| Core I | 能閱讀規格書、用 Git 記錄、測試和算 I/O／相對 timing |
| Core II | 有小型 MCU 或 Linux／RTL project 的可重現驗證，知道哪些仍未測 |
| Specialization | 選擇一組（wearable/AI、RTOS、Linux、FPGA 等）深入 |
| Graduate / research | 有清楚假設、baseline、實驗／分析、limitations 與可重現結果 |

不要一次把所有 electives 學完。先把主線 C、electrical/sampling、computer organization 與 core labs 打紮實，依當期課程及專題選擇延伸。以 independent, reproducible evidence 作為成熟度標準，而不是 Markdown 頁數。

來源皆為已確認可公開取得的官方目錄、原始工具文件或作者公開教材；例題自編。所列課程範圍為預習索引，不是官方逐章重製。2026-12-24/25 查核。
