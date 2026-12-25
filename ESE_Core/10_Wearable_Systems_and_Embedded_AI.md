# Wearable Systems & Embedded AI｜穿戴、低功耗感測與端側推論

> [!NOTE]
> 以運動動作辨識與一般健康資訊記錄作為學習情境。例題全為模擬／教學假設，並非醫療裝置、臨床驗證或人體診斷。先學 [Electronics & Signals](../Electronics_and_Signals.md)、[C/C++](../C_Programming_and_Debugging.md) 與 [Low Power](05_Low_Power_Embedded_Design.md)。

## 1. 從配戴裝置到可用資料

穿戴系統同時要求感測品質、尺寸、功耗、舒適度、資料隱私及可靠通訊。感測器技術正確是第一關，資料處理、驗證與產品條件同樣重要。

~~~mermaid
flowchart LR
 A["IMU / Optical sensor<br/>感測與時間戳"] --> B["Driver / FIFO<br/>資料與錯誤處理"]
 B --> C["Filter / calibration<br/>校正"]
 C --> D["Feature / inference<br/>特徵或模型"]
 D --> E["Event + confidence<br/>狀態"]
 E --> F["BLE to phone / log"]
 G["Power budget"] -.-> A
 G -.-> D
 H["Privacy and validation"] -.-> F
 classDef sensor fill:#DBEAFE,stroke:#2563EB,color:#10223D;
 classDef processing fill:#DDF5E9,stroke:#16855D,color:#123528;
 classDef output fill:#FFF0D8,stroke:#B87812,color:#49310A;
 class A,B sensor;
 class C,D processing;
 class E,F,G,H output;
~~~

| 感測方式 | 量測訊號 | 工程限制 |
| --- | --- | --- |
| Accelerometer (加速度計) | 三軸 specific force，包含重力相關表現 | orientation、bias、noise、range、ODR |
| Gyroscope (陀螺儀) | 角速度 | offset/bias 積分造成 drift |
| PPG (Photoplethysmography) | 光強隨組織、血流等變化 | 活動、配戴位置、環境光、皮膚及裝置條件；不直接等於已驗證生命徵象 |
| Temperature | 感測元件所在位置溫度 | thermal lag、接觸、環境；皮膚與核心溫度不同 |
| Pressure | 壓力變化 | 校正、溫度、動態範圍 |

**例 W1：** 要辨識裝置在靜止與晃動時的差異，可以從三軸加速度計的 magnitude 或 window variance 開始，不急著做 neural network。只看某一軸可能受佩戴方向影響；實驗時記 sample rate、orientation、units 與參考標籤。

## 2. 資料表示與同步

一筆加速度樣本示意包含 timestamp、sequence number、x/y/z 三軸。用英文字段說明單位，避免忽略 endian、對齊與缺樣；網路傳輸使用明確定義的序列化，而非直接將 struct 記憶體傳送。

**自編例 W2：** 100 Hz，三軸 int16_t 共 6 bytes，加 4 bytes timestamp、2 bytes sequence（線上格式不含 padding）=12 bytes/sample。資料 payload 1200 bytes/s。儲存 2 s 原始資料需 2400 bytes。BLE link 還有 framing、metadata、協定與重傳消耗；C struct 可能比線上格式大，需看 sizeof/ABI。

### 校正與觀察

用靜止條件觀察各軸 bias、重新旋轉裝置、比較已知 reference。線性模型若 y = gain × raw + offset，先驗證 gain/offset 的單位。簡單移動平均平滑 noise，不能保證改善所有情境；真實運動訊號和環境變動可能互相混淆。

**例 W3：** 0.1°/s gyro bias 若直接積分 60s，理想累積誤差為 6°（其他誤差忽略）。這顯示離散積分需要時間戳與 bias/ drift 處理，不代表實際裝置只會有上述誤差。

## 3. Feature、window、latency

Window 是決策用的連續資料區間；feature 是從這段資料萃取的描述。

| Feature | 算法直覺 | 用途 |
| --- | --- | --- |
| Mean | 加總 / 筆數 | 平均變化 |
| Variance | 平方差均值（明示母體/樣本定義） | 變動大小 |
| Range | max - min | 粗略峰值跨度 |
| RMS | sqrt(mean(x²)) | 訊號能量相關幅度（不是直接電功率） |
| Spectral feature | 時域訊號轉到頻率域後選成分 | 週期性活動、雜訊分析 |

**例 W4：** 100Hz、窗口 N=100、hop=25：首次完整 window 需約 1s 量測資料，之後每 0.25s 產生一個窗口（100 samples 首尾時間跨度為 0.99s）。決策 latency 不只 inference 時間，還包括 window 建立、排隊、通訊及輸出。

~~~mermaid
flowchart LR
 A["0–99<br/>Window A"] --> B["25–124<br/>Window B"] --> C["50–149<br/>Window C"]
 B -.-> D["重疊 75%<br/>每 25 筆推進"]
~~~

訓練與測試資料不可因重疊 window 被隨機分到兩邊而洩漏。對人體／運動資料，按受試者或 session 分組討論；只用合成資料的 demo 不可宣稱在真實人群的準確率。

## 4. 從 rule-based 到 TinyML

先做一個 baseline（例如 magnitude threshold + hysteresis）和測試資料，再比較 ML 模型。在 MCU 部署模型通常先離線訓練，再將模型轉換成裝置可執行的格式；推論時需要模型權重、activation/intermediate arena 和 runtime/stack。Flash 和 RAM 不是一個合計數字可互換。

| 方法 | 初學實作 | 風險／取捨 |
| --- | --- | --- |
| Rule / threshold | 可明確定義門檻、容易追蹤 | 不同動作／配戴條件可能不穩定 |
| Linear/decision model | 小型特徵、少量參數 | 特徵品質決定結果 |
| Lightweight NN | 可處理較複雜模式 | 需要資料、運算、空間與驗證 |

Google 的 LiteRT for Microcontrollers（原 TensorFlow Lite Micro 生態）提供 microcontroller inference 路線。參考 [官方概覽](https://developers.google.com/edge/litert/microcontrollers/overview)；所需算子、RAM arena、compiler 與 board 支援以具體版本和模型為準。不可從 runtime 的宣傳大小直接推定整個 firmware 的 memory budget。

### Quantization（量化）的直覺

簡化 affine 模型：real = scale × (q − zero_point)。例如 scale=0.02、zero_point=0，real=1.23 的最近整數 q≈62（rounding 0.5 的規則需明訂），反量化約 1.24。誤差約 0.01。若 int8 q 範圍 -128…127，超出則按策略 clip。實際模型的 per-axis、activation、zero-point 和 operator quantization 合約須看 framework 文件。

**練習：** 比較 float32 權重 10,000 個與 int8 權重 10,000 個的原始 weight storage：40,000 bytes vs 10,000 bytes 約四分之一；整個模型還有 metadata、activation、runtime、alignment 與其他成本，不能宣稱整個系統 RAM 也縮成四分之一。

## 5. BLE、能源與離線復原

BLE 的 advertising／connection 行為不等於資料應用層；GAP 角色跟 GATT client/server 角色不同。穿戴裝置常作 peripheral、手機成 central，但誰在 GATT 裡提供或使用 characteristic 需按設計說明。Notification 和 indication 的確認語義不同；即使 transport 確認也不必然證明應用資料已永久寫入。

~~~mermaid
sequenceDiagram
 participant W as Wearable
 participant P as Phone
 W-->>P: advertisement
 P->>W: connection
 P->>W: subscribe characteristic
 W-->>P: data seq=10
 W-->>P: data seq=11
 Note over W,P: connection interrupted
 W->>W: store bounded pending records
 P->>W: reconnect, application sync
 W-->>P: replay with sequence ids
~~~

**例 W5：** 理想 1s period：radio active 9mA×4ms、MCU processing 3mA×6ms、sleep 0.012mA×990ms（把三區段簡化成互不重疊，且皆為同一 battery rail）。平均電流 65.88µA。120mAh/0.06588mA ≈ 1821h（75.9天）的理想估算，不是實際續航。真實裝置需納入 sensor、regulator、wake-up、retry、電池可用容量、峰值與使用模式；無法把 radio datasheet 中不同工作條件直接相加而不釐清 rail/時段。

**練習：** 加入每秒 2ms 的重傳，若等量減少 sleep，重新估算平均耗電。延長傳送間隔可能省電，但增加等待時間與 queue capacity 需求。改變一個因素、維持其餘假設不變，才有可比較的結果。

## 6. 指標、隱私與驗證

分類器 confusion matrix（以正類動作事件為例）：

| 真實 / 預測 | 預測正類 | 預測負類 |
| --- | --- | --- |
| 實際正類 | TP | FN |
| 實際負類 | FP | TN |

Accuracy=(TP+TN)/total；precision=TP/(TP+FP)；recall=TP/(TP+FN)。分母為零應有約定，不能任意輸出 0 當作完美或失敗。若 TP=8, FP=2, FN=4, TN=86，accuracy=94%、precision=80%、recall≈66.7%。若只報 accuracy，會掩蓋不少事件漏報。

| 工程要求 | 可驗證方法 |
| --- | --- |
| 資料來源與使用許可 | 明示來源／授權；使用公開合成樣本優先 |
| Privacy | 不蒐集非必要個資，限制保留期間，控制對外分享 |
| Device integrity | 驗證更新來源與內容、限制 debug access |
| Robustness | 異常輸入、丟樣、斷線、復原、異常峰值 |
| Model performance | 獨立測試、標籤定義、適當指標與限制 |
| Embedded constraints | 輸出效能＋記憶體＋latency＋能量 |

健康相關訊號有敏感性。個人自學專案不應上傳未經同意的生理或可識別紀錄。測試只能支持明確範圍內的技術結論，不代表可以作出臨床診斷。

## 7. 分段練習：一個專案逐步長大

| Phase | 交付（尚未完成，需自行實作） | 可獨立測試的重點 |
| --- | --- | --- |
| A | C sample simulator, input validation | empty, invalid count, max |
| B | Ring buffer + moving average | wrap, overwrite/reject, reference |
| C | Python features from synthetic IMU | fixed seed, expected results |
| D | TinyML baseline vs lightweight model | train/test split, inference latency |
| E | BLE/mock serialization | disconnect, resume, replays |
| F | Board integration & power report | 真板、時間、電力、限制 |
| G | Portfolio and research report | English README、版控、測試、圖表 |

原始 README 不必一次填滿未完成項目；每次只記錄已驗證功能。第一步先做 [C host lab](examples/host_stats_lab.c) 與 [資料結構](../Data%20Structures%20notes.md)，再做實板實驗。模型路線應和原本的 sensor pipeline 比較，而不是完全替代。

## 8. 公開教材與業界原始資料

- [MIT 6.003 Signals & Systems](https://ocw.mit.edu/courses/6-003-signals-and-systems-fall-2011/)：filter、sampling、frequency；先建立訊號觀。
- [Bluetooth SIG LE Primer](https://www.bluetooth.com/bluetooth-le-primer/)：GAP、advertising、connection、ATT/GATT；實作以適用 Core Specification 與 SDK 為準。
- [Google LiteRT for Microcontrollers](https://developers.google.com/edge/litert/microcontrollers/overview)：MCU inference 與 supported platforms；實際版本與算子／arena 逐一查證。
- [TI MCU low-power design guidance](https://www.ti.com/document-viewer/lit/html/sszta01)：模組 duty-cycle 與 power modes。
- [NISTIR 8259A](https://csrc.nist.gov/pubs/ir/8259/a/final)：裝置安全 baseline；非醫療或產品合規證明。
- [CU ESE program electives](https://www.colorado.edu/ecee/academics/graduate-programs/professional-masters/embedded-systems-engineering-and-internet-things)：Embedded AI / Computer Vision / security 等資源索引，課程實際內容須核對 syllabus。

例題均為自編；[check_practical_models.py](examples/check_practical_models.py) 已重算能量、時間與信號模型的部分數值。沒有真實生理資料、TFLM board deployment、BLE radio 或電池實測。2026-12-24/25。
