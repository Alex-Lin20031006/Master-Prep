# C / C++ 實作基本功｜從第一支 C 程式到可測試韌體

> [!NOTE]
> 適合已經上過程式設計課、但不熟悉獨立實作的讀者。閱讀時間以自己的吸收速度為準：每次只做一小個任務，先預測結果、執行，再解釋為什麼。這是獨立自學教材，不是 CU Boulder 的正式講義。

[學習總覽](README.md) · [共通基礎](Foundations.md) · [嵌入式軟體與 Linux](ESE_Core/03_Embedded_Software_and_Linux.md)

## 1. 先知道今天在做什麼

一個模擬感測器讀到數字，電腦將它存入陣列，再驗證長度、累加、取平均值。第一輪在電腦上實作，不需要開發板。之後把資料來源換成真實感測器，計算與測試的核心仍可以重用。

~~~mermaid
flowchart LR
  A["輸入 Input<br/>模擬資料或感測器"] --> B["驗證 Validate<br/>範圍、長度、狀態"]
  B -->|合法| C["處理 Process<br/>累計、濾波、統計"]
  B -->|非法| D["錯誤或狀態回報"]
  C --> E["輸出 Output<br/>資料與單位"]
  F["測試向量 Test cases"] --> B
  classDef source fill:#DCEAFE,stroke:#2563EB,color:#10223D;
  classDef logic fill:#DDF5E9,stroke:#16855D,color:#123528;
  classDef result fill:#FFF0D8,stroke:#B87812,color:#49310A;
  class A,F source;
  class B,C logic;
  class D,E result;
~~~

| 階段 | 需要懂的事 | 小成果（不是背語法） |
| --- | --- | --- |
| 1 | Type、variable、for、if、function | 能讀出每次迴圈的值 |
| 2 | Array、pointer、scope、lifetime | 能解釋值與位址，正確傳入長度 |
| 3 | Struct、enum、const、fixed-width integers | 為資料與錯誤設計契約 |
| 4 | Header、source、linker、CMake、debugger | 能建置、找錯、分檔 |
| 5 | Unit test、boundary cases、regression、Git | 每次修改可驗證與回溯 |
| 6 | C++ RAII、static storage、templates（入門） | 瞭解 C 與 C++ 不同的資源管理 |
| 7 | Ring buffer、interrupt、peripheral adapter | 進入 [ESE 實作](ESE_Core/README.md) |

## 2. 建置與執行：Terminal 和 IDE 是兩個入口

若用 CLion 建立 **C Executable**（C17），主檔為 main.c；CMakeLists.txt 描述建置。若用 macOS Terminal，先確認 clang --version、git --version。CLang 是編譯器，不是 CLion 本身。以下原始教學程式可在有 C17 編譯器的主機執行。

~~~c
#include <stdio.h>

int main(void) {
    int sample = 72;
    printf("Sample: %d bpm\n", sample);
    return 0;
}
~~~

將內容存成 main.c，開啟該資料夾的 Terminal：

~~~sh
cc -std=c17 -Wall -Wextra -Wpedantic -g -O0 main.c -o demo
./demo
~~~

預期輸出 Sample: 72 bpm。macOS 上 cc 通常由系統開發工具提供；其他主機可能使用 GCC。參數 -g 加入除錯資訊，-O0 關閉大部分最佳化，較容易觀察原始碼對應狀態；不是生產環境效能設定。

| 階段 | 輸入 → 輸出 | 常見錯誤 |
| --- | --- | --- |
| Preprocess 預處理 | 原始碼＋include、macro → 展開文字 | header 找不到 |
| Compile / assemble | 程式 → 目的檔（object file） | 語法、型別錯誤 |
| Link 連結 | 目的檔＋函式庫 → executable | unresolved symbol |
| Execute 執行 | executable → 程式行為 | 邏輯、記憶體、輸入錯誤 |

**實作任務：** 改變 sample 的值再重跑，故意少打一個分號並讀 compiler 的檔名、行號、錯誤內容，修好後再編譯。不要把編譯器報錯當成挫敗；它在幫你提早找問題。

## 3. 變數、型別與運算

宣告型別決定物件能表示的資料與運算方式。先辨別三個不同動作：宣告（declaration）、初始化（initialization）、後續賦值（assignment）。

| 例子 | 含義 |
| --- | --- |
| int count = 0; | 建立整數並設定初值 |
| count += 1; | 先讀舊值，加一，寫回 |
| double avg = (double)sum / count; | 在 count 非零前提下做浮點除法 |
| const uint16_t value = 400; | 不透過這個物件修改值 |
| size_t n = sizeof array / sizeof array[0]; | 在 array 真的是陣列時算元素數量 |

**自編例題 C1：** 376 除以 5。整數除法結果是 75，再轉 double 已經失去 0.2；若先把 376 轉成 double，再除 5，就得到約 75.2。浮點小數可能無法用有限二進位精確表示，所以 debugger 顯示 75.200000000000002 不一定是 bug。輸出格式 %.1f 只負責顯示，不改變物件的值。

> [!WARNING]
> 先檢查 count > 0，再執行除法。浮點除零在特定環境可能產生 NaN 或無窮大，但不能依賴所有 C 平台行為一致。整數除零是未定義行為。未定義行為不保證一定出現警告或 crash。

### 型別的工程意義

| Type | 用途 | 注意 |
| --- | --- | --- |
| int | 一般整數運算 | 位寬因平台而異 |
| uint8_t / uint16_t / uint32_t | 固定 8／16／32 bit 無號值（若平台提供） | 回繞是模數運算，不保證符合業務意義 |
| int32_t | 固定位寬有號值（若平台提供） | 有號溢位不得依賴 |
| size_t | 表示物件大小或非負索引 | 比較 signed input 前先拒絕負值 |
| double / float | 小數、近似量測與模型 | 未必有硬體 FPU；float/double 成本依目標 |
| bool | 是非條件 | C17 用 stdbool.h；0 與非法狀態不是同一件事 |

**例 C2：** 12-bit ADC 每筆最大 4095，若累加 1000 筆，最大 4,095,000。16-bit unsigned 最大 65,535，不夠；32-bit unsigned 足夠。先計算最大可能值，才能選型別。

## 4. 陣列、指標與記憶體

陣列是在一塊連續空間放相同型別的元素；索引從 0 開始。用門牌理解指標：變數的內容和它所在的位址是兩件事。假設存在四筆 uint16_t 樣本（每筆 2 bytes；實際位址是純教學假設）。

~~~mermaid
flowchart LR
  P["p 指向首元素"] --> A["index 0<br/>100<br/>0x1000"]
  A --- B["index 1<br/>104<br/>0x1002"]
  B --- C["index 2<br/>98<br/>0x1004"]
  C --- D["index 3<br/>103<br/>0x1006"]
  D -.- E["one-past<br/>0x1008<br/>不能解參照"]
  classDef cell fill:#DBEAFE,stroke:#2563EB,color:#10223D;
  classDef boundaryCell fill:#FEE2E2,stroke:#B91C1C,color:#611A1A;
  class A,B,C,D cell;
  class E boundaryCell;
~~~

| 表達式 | 白話 |
| --- | --- |
| &sample | 取得 sample 的位址 |
| int *p = &sample; | p 是指向 int 物件的指標 |
| *p = 90; | 修改 p 指向的物件 |
| samples[i] | 取得第 i 筆資料（i 必須合法） |
| *(samples + i) | 在陣列合法範圍時同樣能讀該元素 |
| const uint16_t *samples | 可透過此指標讀樣本，不能透過它修改 |

**重要：陣列不是指標變數。** 在許多表達式中，陣列會轉成首元素指標；作為函式參數的陣列寫法也會調整為指標。因此函式內的 sizeof samples 回傳的是指標大小，不是原陣列元素數量。呼叫者應傳入實際長度。

~~~c
#include <stddef.h>
#include <stdint.h>

static uint32_t sum_samples(const uint16_t *samples, size_t count) {
    uint32_t sum = 0;
    for (size_t i = 0; i < count; ++i) {
        sum += samples[i];
    }
    return sum;
}
~~~

此片段僅示範迴圈與傳參數；契約為 samples 指向至少 count 個有效元素、count ≤ 32。完整加入防護的版本見 [host_stats_lab.c](ESE_Core/examples/host_stats_lab.c)。對外部輸入不能相信指標會自動知道容量。若語意需要讓呼叫者輸入錯誤時得到狀態，應同時傳出結果與成功／失敗訊號。

**自編追蹤題 C3：** p 指向陣列開頭，有四個 uint16_t 樣本。p+2 是第幾個元素？位址相對首位址增加幾個 bytes？

<details><summary>解答</summary>

第 3 個元素（索引 2），增加 4 bytes（假設 uint16_t 正常提供、8-bit byte）。指標加一是移動一個被指型別的元素，不是必定一 byte。p+4 是 one-past，可以用來比較／界定結束，但不能解參照。

</details>

### Scope、lifetime 與 allocation 不一樣

| 名詞 | 白話 | 易錯 |
| --- | --- | --- |
| Scope 作用域 | 名稱在何處可見 | 作用域不是生命週期的所有定義 |
| Automatic storage | 常見為函式內普通區域物件 | 函式結束後不可回傳該物件指標來讀取 |
| Static storage | 存在於程式執行期間 | 若共享寫入，仍需要同步 |
| Dynamic allocation | malloc/free 管理的空間 | 配置可能失敗，不可 double free 或 use-after-free |

概念圖（通常 OS 主機上的配置；方向、位置依平台與 linker 而異）：

~~~mermaid
flowchart TB
 S["程式映像"] --> T["text / rodata<br/>指令、常數"]
 S --> D["data / bss<br/>具有靜態生命週期的資料"]
 R["執行時資源"] --> H["heap<br/>動態分配"]
 R --> K["stack<br/>呼叫框架與部分自動變數"]
 classDef block fill:#E2E8F0,stroke:#475569,color:#152535;
 class T,D,H,K block;
~~~

在 MCU 上，linker script 依 Flash／RAM 與 board 的 memory map 排列 sections；不能把以上主機配置當成每個 MCU 的固定實體位址。局部陣列可能放 stack，也可能被最佳化，並不保證物理位置。

## 5. Struct、enum、bit mask 與資料契約

Struct 將相關欄位放在一起；enum 用名稱表示狀態。不要把記憶體中的 struct 直接當成通訊協定，因為 padding、alignment、byte order 和 ABI 可能不同。

~~~c
#include <stdint.h>

enum sensor_status { SENSOR_OK, SENSOR_EMPTY, SENSOR_BAD_INPUT };
struct sample {
    uint32_t sequence;
    uint16_t reading;
};
~~~

**例 C4：** 假設一個普通 RAM 變數 status=0b0101（5），要設 bit 1，mask 為 1u << 1，status | mask 得 0b0111（7）。若要清 bit 0，status & ~1u 得 0b0100（4）。這是普通 RAM 的運算；真實 MMIO 的 W1C 寄存器不能照抄 read-modify-write。請先讀 [Embedded System Design](ESE_Core/01_Embedded_System_Design.md)。

| 問題 | 建議寫在函式契約 |
| --- | --- |
| 輸入 | 指標是否可為 NULL、長度、合法範圍 |
| 成功 | 回傳 true／結果單位、是否寫入輸出 |
| 失敗 | 回傳 false／狀態，輸出保持不變或明確清除 |
| 所有權 | 誰配置、釋放；是否借用 input |
| 時間 | 最多幾筆、是否可能阻塞 |

## 6. 小型實驗：建立獨立可測試函式

[完整 C17 教學程式 host_stats_lab.c](ESE_Core/examples/host_stats_lab.c) 算四筆原創模擬樣本 100、104、98、103 的 sum、min、max、mean。與個人作品集不同：這是閱讀與測試用參考例，不要把它直接當自己的專案。

~~~sh
cc -std=c17 -Wall -Wextra -Wpedantic -Wconversion -Werror -g -O0 ESE_Core/examples/host_stats_lab.c -o /tmp/host_stats_lab
/tmp/host_stats_lab
~~~

預期：PASS: normal, single, empty, bounds, null and maximum-value cases

它故意不使用 assert 作為唯一驗收，因為 NDEBUG 可能關閉 assert 表達式。測試失敗時 fprintf(stderr, ...) 並 return 1，可由自動測試判斷失敗。也有測試失敗後不改寫輸出。浮點數是否可用精確相等要看值是否可精確表示；一般比較用明示適合的容許誤差。此例 101.25 可精確以二進位表示。

| Case | Input | Expected |
| --- | --- | --- |
| Normal | 4 values | sum 405、min 98、max 104、avg 101.25 |
| Single | 1 value | sum/min/max/avg 都是 100 |
| Empty | count 0 | 回傳 false（此函式定義為無統計值） |
| Over-capacity | count 5 / capacity 4 | 回傳 false |
| NULL | 沒有可讀資料或無輸出位置 | 回傳 false |
| Maximum | 32 values × 65,535 | sum 2,097,120，32-bit 無號可表示 |

> [!TIP]
> 寫測試的順序：先寫條件與預期結果，再去實作。程式可讀不等於符合規格；一次正常輸入成功不等於所有邊界都通過。不要為了不顯示 NaN 而只把 printf 隱藏，真正的除法必須被防護。

練習（先做再看解答）：
1. 不看參考程式，寫出 is_valid_count(count,capacity) 並列出 -1、0、capacity、capacity+1 的預期結果。
2. 設計自己的模式：有資料才能算平均，空資料回傳 EMPTY；不要把合法的平均值 0 和空資料混成一個結果。
3. 將程式改成每筆先印出資料，最後印統計。接著用 1 筆和最大值兩種輸入驗證。
4. 實作最近 N 筆的平均值前，先畫出寫入位置與回繞；先用紙筆，不急著抄 [既有環形緩衝範例](ESE_Core/examples/firmware_core.c)。

## 7. Debugging｜有系統地找第一個錯誤

| 操作 | 停住在哪裡／看什麼 |
| --- | --- |
| Breakpoint | 通常在某行指令前暫停，用來觀察狀態 |
| Step Over | 執行目前一行、通常不進入被呼叫函式內 |
| Step Into | 進入函式，檢查參數和回傳 |
| Continue / Resume | 持續到下一個中斷點、終止或事件 |
| Watch / Variables | 在目前堆疊框架觀看變數 |

CLion 用 Debug 執行。命令列 LLDB 的入門操作（假設已以 -g 取得 executable）：

~~~text
lldb /tmp/host_stats_lab
(lldb) breakpoint set --name compute_stats
(lldb) run
(lldb) frame variable count capacity
(lldb) next
(lldb) continue
(lldb) quit
~~~

以上是命令示意；(lldb) 是提示字樣，不用輸入。除錯器能否啟動受工具版本與系統權限影響。若 IDE 崩潰但程式一般 Run 正常，先獨立測系統 LLDB、編譯器版本與 SDK，再決定是否更新。不應因工具錯誤亂改 C 程式。

進一步使用支援的 sanitizer：

~~~sh
cc -std=c17 -Wall -Wextra -g -O1 -fsanitize=address,undefined -fno-omit-frame-pointer ESE_Core/examples/host_stats_lab.c -o /tmp/host_stats_san
/tmp/host_stats_san
~~~

這是主機測試建議。ASan／UBSan 只能捕捉工具支援且本次實際執行到的問題，不能證明所有記憶體或並行問題都不存在；也不可假設 MCU 支援相同工具。浮點除零不是所有 UBSan 配置的預設檢查項，因此正確性仍必須從契約與測試確認。

## 8. 分檔、CMake、Git 與產業習慣

當 main.c 逐漸變長，依責任拆分，但不要只為了看起來專業而過度抽象：

~~~text
sensor-project/
  CMakeLists.txt
  README.md
  .gitignore
  include/stats.h        # 宣告、struct、契約
  src/stats.c            # 函式實作
  src/main.c             # 輸入輸出及流程
  tests/test_stats.c     # 原創測試；獨立的 main
~~~

以下是完成檔案拆分後的 CMake 示意，**不是本 repo 已存在的子專案**：

~~~cmake
cmake_minimum_required(VERSION 3.16)
project(sensor_project C)
set(CMAKE_C_STANDARD 17)
set(CMAKE_C_STANDARD_REQUIRED ON)
add_library(stats src/stats.c)
target_include_directories(stats PUBLIC include)
add_executable(sensor src/main.c)
target_link_libraries(sensor PRIVATE stats)
enable_testing()
add_executable(test_stats tests/test_stats.c)
target_link_libraries(test_stats PRIVATE stats)
add_test(NAME stats_unit COMMAND test_stats)
~~~

建置指令：cmake -S . -B build；cmake --build build；ctest --test-dir build --output-on-failure。若是 CLion，可用 CMake profile 進行相同流程。重點不是記住某一版 IDE UI，而是能重現建置。工具更新後若 SDK 路徑改變，先重新載入／重建 CMake cache。

~~~mermaid
flowchart LR
 W["Working tree<br/>編輯檔案"] -->|"git add"| S["Staging area<br/>選取這次變更"]
 S -->|"git commit"| L["Local history<br/>可回溯快照"]
 L -.->|"git push（確認後）"| R["GitHub remote"]
 classDef item fill:#DDF5E9,stroke:#16855D,color:#123528;
 class W,S,L item;
~~~

Git 建議練習：git status → git --no-pager diff → git add 指定檔案 → git commit -m "Describe the change" → git log --oneline。不要把 .idea、build、cmake-build-*、金鑰、帳號密碼、裝置的個人資料上傳。public repository 的作者 email 也可能公開，先檢查 commit identity 或使用 GitHub noreply address。git commit 只在本機建立紀錄，不等於公開或備份到 GitHub。

作品集每個重要版本至少能回答：改了什麼、為什麼做、如何建置、測了哪些 case、未驗證何處。短英文 commit message 用動詞開頭，如 Add boundary tests；註解說明原因與前置條件，不只寫「function 1」。

## 9. C++ 入口：為何還會需要它？

C 是許多 firmware、driver 與 ABI 的基礎；C++ 常用於大型 firmware、host 工具與應用框架。先學 C 的記憶體與數值，再用 C++ 改善資源管理。兩者語言規則不同，不能完全混用。

| C | C++（建議由 C++17 起學） |
| --- | --- |
| struct 保存資料，另寫函式 | class／struct 可將資料和責任綁定 |
| 手動開啟／關閉資源 | RAII 利用物件生命週期自動清理 |
| 原生陣列另傳 length | std::array 固定長度；std::vector 動態（配置成本） |
| status/out-parameter | 依工具鏈使用 enum class、std::optional 等 |
| 函式宏或不同函式 | templates，編譯期型別約束／重用 |

~~~cpp
#include <array>
#include <cstdint>
#include <iostream>

int main() {
    const std::array<std::uint16_t,4> samples{100,104,98,103};
    std::uint32_t sum = 0;
    for (auto value : samples) {
        sum += value;
    }
    std::cout << "Average: "
              << static_cast<double>(sum) / samples.size() << '\n';
}
~~~

這個主機示例輸出 101.25；MCU 專案未必啟用 iostream、exceptions、RTTI 或動態 heap，選用功能前依 compiler/linker、RAM、Flash、最壞執行時間與產品要求決定。C++ 不是天然比 C 慢，也不代表自動無成本。

**進階題：** RAII handle 在 constructor 獲得 mutex 或開啟資源，destructor 釋放。若操作失敗還需要回報錯誤，為何不能只依賴 destructor？答：清理由生命週期保障，但需要回報的失敗結果應有明確可檢查的完成／關閉操作。

## 10. 技術英文與檢核

| Word | English meaning | 中文 |
| --- | --- | --- |
| precondition | a requirement that must hold before calling a function | 前置條件 |
| boundary case | input at or near the allowed limit | 邊界案例 |
| out-of-bounds | outside the valid index range | 越界 |
| reproducible | possible to reproduce from documented steps | 可重現 |
| regression test | a check that a previously working behavior still works | 回歸測試 |
| ownership | responsibility for managing a resource | 所有權 |
| lifetime | the time during which an object exists | 生命週期 |
| breakpoint | a specified location where execution pauses | 中斷點 |

用自己的話解釋：「I validate the length before reading the array.」接著用英文解釋 fail case，問自己：What happens when the count is zero? How do I avoid reading outside the buffer? What tests show that the logic works? 不要把閱讀過範例當成已實作的 portfolio 成果。

## 11. 公開來源與驗證

| 來源 | 如何搭配 |
| --- | --- |
| [MIT 6.087 Practical Programming in C（2010）](https://ocw.mit.edu/courses/6-087-practical-programming-in-c-january-iap-2010/)；[課程進度](https://ocw.mit.edu/courses/6-087-practical-programming-in-c-january-iap-2010/pages/calendar/) | 依序閱讀函式、pointer、memory、debugging、concurrency 與作業。教材年代較早；工具版本用當前官方文件。 |
| [WG14 N1570 C11 公開委員會草案](https://www.open-std.org/jtc1/sc22/wg14/www/docs/n1570.pdf) | 語言基礎型別、轉換、scope、storage duration、pointer、array、stdlib。草案不是完整 C17 版；此篇例子遵循 C17 時用實際編譯器測。 |
| [SEI CERT C INT04-C](https://wiki.sei.cmu.edu/confluence/spaces/flyingpdf/pdfpageexport.action?pageId=87152245) | 外部整數作為長度或索引前應驗證；業界安全程式設計參考。 |
| [CMake testing tutorial](https://cmake.org/cmake/help/latest/guide/tutorial/Testing%20and%20CTest.html) · [LLDB tutorial](https://lldb.llvm.org/use/tutorial.html) · [Clang ASan](https://clang.llvm.org/docs/AddressSanitizer.html) · [UBSan](https://clang.llvm.org/docs/UndefinedBehaviorSanitizer.html) | 查實際版本的 build/debug/test 選項，不照抄舊 screenshot。 |
| [Pro Git: recording changes](https://git-scm.com/book/en/v2/Git-Basics-Recording-Changes-to-the-Repository) | 追蹤、stage、commit 與比較變更。 |
| [ISO C++ Core Guidelines](https://github.com/isocpp/CppCoreGuidelines) | 介面、RAII、資源管理、ownership 與安全性建議。 |

例題、圖解、範例程式、練習皆為本次自編，未重製課程題庫。2026-12-24/25 查核；已在 Linux 主機以 GCC 14.2 C17 的嚴格編譯警告 編譯、執行 host_stats_lab（debug 與 -DNDEBUG -O2）；另以 GCC/G++ 14.2 驗證本篇最小 C17 程式與 C++17 std::array 程式輸出；主機 ASan/UBSan lab 也通過（執行環境限制，關閉 LeakSanitizer，未做 leak 檢查）。不是 MCU 韌體、也不代表 CLion／macOS 已實測這個新範例。
