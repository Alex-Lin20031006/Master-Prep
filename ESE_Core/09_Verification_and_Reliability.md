# Verification & Reliability｜韌體測試、可靠性與研究方法

[總覽](README.md) · [C/C++ 實作](../C_Programming_and_Debugging.md) · [實作專案](Projects.md)

## 1. 不只寫出能跑的程式，要知道怎樣才叫正確

以感測節點為例。「平均值正確」不夠明確：要定義輸入合法範圍、取樣單位、滿緩衝策略、空資料、超時、錯誤回報。需求（requirement）應該能被實際觀察與驗收。

~~~mermaid
flowchart TB
 A["需求：可驗收條件"] --> B["設計：狀態、介面、預算"]
 B --> C["實作：可測的模組"]
 C --> D["Unit tests"]
 D --> E["Integration / system tests"]
 E --> F["Hardware / timing evidence"]
 F --> G["結果：已驗證與限制"]
 G -.->|發現差異| B
 classDef step fill:#DCEAFE,stroke:#2563EB,color:#10223D;
 classDef ev fill:#DDF5E9,stroke:#16855D,color:#123528;
 class A,B,C step;
 class D,E,F,G ev;
~~~

| 名詞 | 中文／白話 |
| --- | --- |
| Verification | 有沒有正確地按照規格做？ |
| Validation | 這個規格是否符合真正需要？ |
| Unit test | 一小個模組／函式的行為檢查 |
| Integration test | 兩個以上模組之間的契約與互動 |
| System test | 完整系統在定義的情境下表現如何 |
| Regression test | 修改後先前已正確的功能是否仍正常 |
| Fault injection | 刻意模擬合理錯誤，驗證系統處理 |
| Traceability | 需求、設計、測試與結果可以互相追溯 |

## 2. 從規格到 test cases（自編例）

以數值處理器為例：允許 0 到 N 筆資料，0 筆不得計算平均；非法筆數必須拒絕；正確資料須算出結果。若較大型的 API 用 status 區分無資料和錯誤，先約定狀態碼和 output 在失敗時是否保持。

| ID | 要測什麼 | Input | Expected |
| --- | --- | --- | --- |
| T01 | Nominal 正常 | 100,104,98,103 / 4 | avg 101.25 |
| T02 | Singleton 邊界 | 100 / 1 | avg 100 |
| T03 | Empty | count 0 | 明確 EMPTY 或 false，不能除零 |
| T04 | Invalid length | capacity 4, count 5 | 拒絕，不讀陣列 |
| T05 | Null argument | ptr NULL | 回錯誤，不解參照 |
| T06 | Overflow boundary | 最大單樣本值 × 最大數量 | 使用足夠寬 sum |
| T07 | Failure contract | 先成功再給非法資料 | 遵守已定義輸出不改變的規格 |

可執行示例：[host_stats_lab.c](examples/host_stats_lab.c)。程式用 CHECK 宏回傳非零 exit code，測試在 debug 和定義 NDEBUG 的 optimized 設定皆執行。練習：在自己的程式中為每個 case 寫獨立 test，不直接複製參考答案；每次測試失敗記錄輸入、實際輸出和預期輸出。

~~~sh
cc -std=c17 -Wall -Wextra -Wpedantic -Werror -g -O0 ESE_Core/examples/host_stats_lab.c -o /tmp/host_stats_lab
/tmp/host_stats_lab
~~~

**測試常見誤解：** 若測試僅重複執行實作的同一公式，即使公式錯誤也可能通過。理想做法是用獨立設計的 reference（手算、已知表格、清楚且簡單的演算法）比較。不要只檢查「程式沒有 crash」，也要檢查資料、單位、行為和錯誤路徑。

## 3. Property 與邊界測試

當輸入太多，不能只靠一兩個數值。先找不變量（invariant）：不管怎麼操作都應為真的條件。

| 模組 | Invariant / property |
| --- | --- |
| Ring buffer | 0 ≤ count ≤ capacity；按照明定 FIFO／overwrite 規則取資料 |
| Moving average | 在每項有限且正確的數值模型中，均值在 min/max 之間（考量浮點誤差） |
| Queue | 丟棄事件可被統計；每個接受且處理的有效 ID 不應重複 |
| State machine | 只允許規格中定義的 transition |
| Serialization | encode→decode 可還原合法資料；非法長度被拒絕 |

**自編例：** Ring buffer N=3（count-based overwrite oldest：有效 3 筆）。依序 push 8,12,15,9，邏輯讀取序應成 12,15,9，不是 9,12,15。空、剛滿、回繞、多次覆寫、讀空是獨立案例；若使用保留一格的 FIFO，容量規則不同，不要混用。

**練習：** 寫一個每次從 list 重算均值的簡單 reference，再比對 running sum 的輸出。可以用固定 seed 產生假資料；若找到差異，保存 seed、第一個失敗的輸入和步驟。之後每次修改都重跑這個案例。

## 4. 測試金字塔：host、sim、板實驗如何互補

~~~mermaid
flowchart BT
 U["大量快速 host unit tests<br/>純 C、Python reference"] --> M["integration tests / simulation<br/>fake driver、protocol framing、RTOS 模型"]
 M --> H["Hardware-in-the-loop<br/>真 board + controllable stimuli"]
 H --> F["整體情境驗證<br/>電力、時間、恢復、環境"]
 classDef a fill:#DBEAFE,stroke:#2563EB,color:#10223D;
 classDef b fill:#DCFCE7,stroke:#15803D,color:#123528;
 classDef c fill:#FFF0D8,stroke:#C17C12,color:#4B3311;
 class U a;
 class M b;
 class H,F c;
~~~

| 層級 | 可發現 | 不能保證 |
| --- | --- | --- |
| Host test | 運算、邊界、資料契約、某些記憶體問題 | MCU 時序、週邊實際行為 |
| Protocol/OS simulation | I/O 錯誤路徑、事件序 | 實體線路、硬件限制 |
| RTL simulation | 功能與指定時序模型行為 | place/route 後的 STA、異步亞穩態實際 MTBF |
| HIL | 真板對可控輸入反應 | 任何未測過環境與所有輸入 |
| Field test | 真實使用模式 | 全部未來狀況，尤其稀有故障 |

Zephyr Ztest 提供 assertion 和 test suite 結構，Twister 可安排不同配置／平台測試。先有純 C 的需求再學框架，不需要第一天就安裝整套 SDK。LLDB／ASan 是除錯工具，不是規格驗收本身。

## 5. Firmware 的錯誤與恢復

| 失敗場景 | 設計選項 | 測試與記錄 |
| --- | --- | --- |
| Sensor timeout | bounded retry / report error | 設計連續 1、3 次失敗的測試 |
| Queue full | 明確掉資料或背壓策略 | 記 dropped count，驗證次序 |
| Clock 長時間 drift | timestamp 與同步策略 | 量測間隔和偏差，不只平均 |
| Watchdog reset | 開機狀態復原與 reset cause 報告 | 受控測試；不要用看門狗掩蓋 bug |
| 權限或通訊失敗 | 跳入可恢復的安全狀態 | 確認不死鎖、不無限重試 |
| 更新不完整 | 驗證、fallback/rollback | 僅在開發板、備份與可控供電下做 |

小型 FMEA（Failure Modes and Effects Analysis）示意：

| Failure mode | Effect | Detection | Mitigation | Evidence |
| --- | --- | --- | --- | --- |
| ADC 未回報 ready | 沒有新資料 | timeout | 記錄、有限重試 | fake ADC timeout test |
| Buffer overwrite | 失去量測 | overflow counter | 可預期 drop-oldest | sequence 跳號測試 |
| 計數器達上限 | 數值錯誤 | 事前範圍檢查 | 足夠寬型別／明示 wrap | max-value 測試 |

這是概念模板，不代表任何認證／醫療／功能安全合規。

## 6. Timing 與 Energy：如何測，才可寫在履歷

量測之前，寫清楚 firmware commit、board revision、compiler flags、clock、輸入、電壓、溫度／負載、樣本數、授權使用的量測設定。保存 raw logs 和處理腳本。GPIO pulse 與 logic analyzer 可觀察測量區段；要先確認 marker 本身的 overhead、正確儀器與接地。不可把主機 elapsed time 當 MCU latency。

| Metric | 測試建議 |
| --- | --- |
| Latency | 同一實驗輸入到輸出的時間，報 min/median/p99/max |
| Jitter | 相對預期週期的偏差；記 timestamp 及 clock 來源 |
| Deadline miss | miss count/total，同時記錄 deadline 的定義 |
| Current / energy | 觀察 active/sleep/transient，記 rail、電壓、儀器與 sampling |
| Flash/RAM | map file＋配置；stack 峰值另測 |
| Accuracy | 使用相同資料集、baseline、預先定義指標 |

工程上要區分 estimated（估算）、simulated（模擬）、measured（實測）。例如 p99 latency 1 ms 表示某個實驗中的 99th percentile；不是 WCET bound。估算電池可用時間需要明示理想容量、電壓／電流 rail、溫度、regulator efficiency 及實際可用容量差異。

**研究取捨題：** 演算法 A 平均 10 ms，B 平均 8 ms，但 B 最大 40 ms、期限 20 ms。你還不能宣稱 B 整體更好；需比較 deadline miss、輸入分布與最壞時間依據。若做穿戴式感測演算法，再加誤差、每次推論能量和 RAM。

## 7. 研究閱讀與可重現性

看 paper 時先寫五句自己的話：
1. 問題與使用情境（Why）。
2. 比較的 baseline、限制、方法（How）。
3. 輸入／資料集與指標（What）。
4. 主要結果（用數字＋單位）與適用範圍。
5. 作者沒有驗證哪些狀況（Limitations）。

接著獨立重算一個圖表或做小型 reproduction。若和論文數值不同，記 version、參數、平台差別，別捏造成功。引用 paper 的 bibliographic metadata 與原始連結，自己的例題與原作者內容分開。公開教材、手冊、論文的可讀性不代表可整份轉載。

### 小型 study report 模板

~~~text
Question:
Hypothesis:
Baseline and experiment:
Inputs/units:
Environment and commit:
Results with sample count:
Failure cases:
Limitations:
Reproduction command:
~~~

**作品集英文 prompt：** "How did you test the boundary cases?" 不只回答「I tested everything」；說明正常輸入、空資料、最大長度、錯誤碼及證據。對未完成部分誠實表述 designed/proposed；對主機範例使用 implemented and tested on host。

## 8. Sources and checks

- [Clang ASan](https://clang.llvm.org/docs/AddressSanitizer.html) / [UBSan](https://clang.llvm.org/docs/UndefinedBehaviorSanitizer.html)：tool 可檢測問題的類型與 runtime 限制。
- [CMake Testing and CTest](https://cmake.org/cmake/help/latest/guide/tutorial/Testing%20and%20CTest.html)：如何將 test executable 的 exit status 接入 build/test 流程。
- [Zephyr Ztest](https://docs.zephyrproject.org/latest/develop/test/ztest.html)：嵌入式 test framework、integration、assertions 與 Twister（按使用版本查文件）。
- [NISTIR 8259A](https://csrc.nist.gov/pubs/ir/8259/a/final)：IoT 產品 security capabilities baseline，對照 device identification/configuration/data protection/update/security state 等；不是合規證書。
- [AMD UG949 CDC](https://docs.amd.com/r/2024.1-English/ug949-vivado-design-methodology/Clock-Domain-Crossing)：實際 RTL／CDC 的設計與驗證，區分 simulation 和 implementation。

原創教學範例；C17 host_stats_lab 已在 Linux GCC 14.2 通過 debug 與 optimized build 的測試。RTOS/HIL/真板測試與功耗量測尚屬後續實驗。2026-12-24/25 查驗。
