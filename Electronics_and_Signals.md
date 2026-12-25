# Electronics & Signals｜給韌體工程師的電學、訊號與數學先修

> [!NOTE]
> 適合不熟類比電路、訊號與控制的人。先從電壓、電流和資料取樣開始，再讀 [感測與馬達](ESE_Core/06_Embedding_Sensors_and_Motors.md)、[低功耗](ESE_Core/05_Low_Power_Embedded_Design.md)。以下數值均為原創假設題，並非任何實際穿戴式裝置的測量結果。

## 1. 先看整條訊號鏈

~~~mermaid
flowchart LR
 P["Physical quantity<br/>溫度／加速度／光"] --> S["Transducer<br/>感測器"]
 S --> A["Analog front end<br/>放大、濾波"]
 A --> D["ADC<br/>取樣、量化"]
 D --> M["MCU<br/>校正、數位濾波"]
 M --> E["Event / BLE<br/>記錄、傳輸"]
 classDef phys fill:#DBEAFE,stroke:#2563EB,color:#10223D;
 classDef ana fill:#FFF0D8,stroke:#C17C12,color:#4B3311;
 classDef digi fill:#DCFCE7,stroke:#15803D,color:#123528;
 class P,S phys;
 class A,D ana;
 class M,E digi;
~~~

物理量不是 ADC code；ADC code 也不是最終判斷。第一件事是找出每一個區塊的輸入、輸出、單位、頻率範圍與誤差。

## 2. DC 電路：Ohm's law、KCL、KVL

| 量 | 單位 | 直覺 |
| --- | --- | --- |
| Voltage 電壓 | V | 每單位電荷可取得的能量差 |
| Current 電流 | A | 每秒流過的電荷 |
| Resistance 電阻 | Ω | 限制電流的特性 |
| Power 功率 | W | 每秒轉換能量 |
| Energy 能量 | J | 功率對時間的累計 |

歐姆性電阻滿足 V=IR；電流守恆（KCL）要求節點流入與流出平衡；集中參數模型中，閉合迴路的電壓差加總為零（KVL）。不能在所有頻率、任何非線性元件上套用固定 R。

**例 E1：** 3.3 V 電源接 2.2 kΩ 與 3.3 kΩ 串聯分壓，輸出取下方 3.3 kΩ 兩端。總 R=5.5 kΩ、I=0.6 mA、Vout=1.98 V。若接上低輸入阻抗模組，負載電流會改變分壓，這個理想結果不一定成立。

~~~mermaid
flowchart TB
 V["3.3 V source"]
 R1["R1 = 2.2 kΩ"]
 X["Vout = 1.98 V（無額外負載）"]
 R2["R2 = 3.3 kΩ"]
 G["GND"]
 V --> R1 --> X --> R2 --> G
 X -.-> L["ADC input<br/>必須查 input impedance"]
~~~

**練習：** 上例總功率？答：3.3 V × 0.0006 A = 1.98 mW。不要將 mA 直接當 A。

### Pull-up / pull-down 與電平

輸入接腳若沒有明確電位，可能浮動（floating）。Pull-up 將未驅動的線偏向電源，pull-down 則偏向地。輸出方式常見 push-pull 與 open-drain；後者通常只能拉低，靠電阻與線路電容回到高電平。真正設計前查 device datasheet 的電平門檻、絕對最大額定、可承受電流與輸入是否 5V tolerant。

**例 E2：** 理想 3.3 V、4.7 kΩ pull-up，將線拉低時約消耗 0.70 mA（忽略低電平壓降）。減小 R 有助於加快上升時間但增大低電平電流；設計 I²C 拉電阻還需依 NXP 規格和實際 bus capacitance 驗證。

## 3. 電容與 RC：為什麼訊號不是瞬間跳變？

電容電流 i=C·dv/dt。簡化 RC 充電（理想階躍 Vs、初值 0）：

$$v_C(t)=V_s(1-e^{-t/(RC)}),\quad \tau=RC.$$

| 時間 | 充電至最終值的比例 |
| --- | ---: |
| 0 | 0% |
| 1τ | 約 63.2% |
| 3τ | 約 95.0% |
| 5τ | 約 99.3% |

**例 E3：** R=10 kΩ、C=1 µF，τ=0.01 s=10 ms，3.3 V 階躍在 10 ms 時電容約 2.086 V。假設是串聯 R 與接地 C 的一階低通，截止頻率 fc=1/(2πRC)≈15.9 Hz。截止頻率不是「超過就完全消失」；幅度隨頻率下降。這也是 ADC sampling capacitor、按鍵去彈跳和電源 transient 的入門概念。

## 4. ADC：從電壓到整數

量化（quantization）把連續電壓映射到有限整數 code。理想 n-bit 單極性 ADC、0 到 Vref、均勻區間的 LSB 寬度 Vref/2^n。實際 ADC 的 full-scale/code transition、offset/gain、INL/DNL、reference 以及 sample time 依器件手冊。

**例 E4：** 12-bit、Vref=3.3 V，LSB≈0.806 mV；code=2048，以此理想模型換算約 1.65 V。最大 code=4095；不等於所有 ADC 轉換公式都用 4095 或 4096。應在報告說明自己的 endpoint／量化模型。

| Resolution / 解析度 | Accuracy / 準確度 | Precision / 精密度 |
| --- | --- | --- |
| 能區分多少步 | 平均量測是否接近真值 | 重複量測是否集中 |
| 增加 bits 可能提高解析度 | 仍受校正、reference、offset 影響 | 仍受雜訊與漂移影響 |

校正示例：兩點線性模型 y = a·code + b，已知 1000→10 units、3000→30 units，則 a=0.01、b=0。輸入 2500 約為 25 units；這是兩點校正假設，不代表實際量測沒有非線性。

## 5. Sampling、aliasing 與頻率域

50 Hz 取樣代表每 20 ms 量一次。帶限訊號的 Nyquist 條件是取樣頻率大於訊號最高頻率的兩倍；真實世界通常有高頻噪音，需在 ADC 前使用適合的 analog anti-alias filter，並保留過渡帶。

**例 E5：** 100 Hz 取樣，某個 70 Hz 正弦成分可能在數位資料中呈現 30 Hz alias（|70-100|）。前者和後者的相位可能不同，但取樣後，若沒有額外資訊，很難辨識原始頻率。事後數位平滑不能保證還原曾經混疊的真實訊號。

~~~mermaid
flowchart LR
 A["高頻原始成分<br/>70 Hz"] --> B["100 Hz ADC"]
 B --> C["折返到低頻<br/>30 Hz alias"]
 Z["正確的類比低通<br/>先抑制高頻"] -.-> B
 classDef warning fill:#FEE2E2,stroke:#B91C1C,color:#611A1A;
 class C warning;
~~~

注意：取樣頻率、感測器內部 output data rate、軟體讀取週期不一定相同；例如每 10 ms 讀一次不代表感測器正好每 10 ms 產生新的樣本。用 timestamp/DRDY 驗證資料新鮮度。

## 6. 數位濾波與 moving average

簡單均值能抑制部分短期變動：

$$y[k]=\frac{1}{N}\sum_{j=0}^{N-1} x[k-j].$$

**例 E6：** samples = 8, 12, 15, 9, 11，N=3。完整視窗平均依序：(8+12+15)/3=11.67，(12+15+9)/3=12.00，(15+9+11)/3=11.67。視窗未滿時可選擇不輸出、按實際筆數算，或指定填補策略；必須說明。

| Width | 好處 | 代價 |
| --- | --- | --- |
| N=1 | 無平滑等待 | 保留雜訊 |
| N=3 | 簡單平滑 | 緩慢變化有延遲 |
| N=10 | 平滑程度較強 | 快速事件可能被壓低 |

固定 sample spacing、完整對稱 FIR 的名義群延遲為 (N−1)/2 個 samples（頻率零點附近相位不適合直接解讀）；N=11、100 Hz 取樣約 50 ms。這是濾波延遲，不是整台產品的顯示時間。IIR 可用 y[k]=αx[k]+(1−α)y[k−1] 順序更新，需指定 α、初值、固定取樣周期與數值精度。

實作路徑：先以陣列重算每個 window sum → 累積 running sum → ring buffer 只移除舊值、加入新值。使用有號／無號型別前分析數值上下界。

## 7. Fixed point｜小數可否用整數表示？

假設使用 signed 16-bit、scale 2^8 的固定小數格式（此處直接寫 scale 與 range，不使用容易混淆的 Q 格式命名）。
- stored 256 表示 1.0；
- stored 384 表示 1.5；
- representable range 約 -128 至 +127.99609375。

相乘 384 × 128 = 49152（較寬乘積），除 scale 256 後為 192，代表 0.75。若直接保存在 16-bit signed 容器會超出範圍。先用足夠寬的中間型別，明確選 rounding 與 saturation；signed overflow 不能當作正常 wrap-around。

## 8. Feedback 與 PI 控制｜理論先行，不碰危險設備

以下只討論一般溫度或轉速教學模型，不是具體致動設備接線或實機參數。

~~~mermaid
flowchart LR
 R["Reference r"] --> S["Error e = r - y"] --> C["Controller"] --> P["Plant / process"]
 P --> Y["Measured y"]
 Y --> S
 D["Disturbance"] --> P
~~~

P（比例項）對當前誤差反應；I（積分項）累積過去誤差以減少某些恆定偏差；D 項對變化率反應，可能放大量測雜訊。取樣式 PI 的一種模型：

$$I[k]=I[k-1]+K_i T_s e[k],\quad u[k]=K_pe[k]+I[k].$$

**例 E7：** Kp=0.5、Ki=2/s、Ts=0.1s、I 初值 0，e=1、1、0.5。I 得 0.2、0.4、0.5；u 得 0.7、0.9、0.75。真正致動輸出有上下限，當控制器飽和時，積分項不可任意累積；anti-windup 是改善策略之一。這些數字是無單位示意，不是某裝置調參值。

## 9. 量測、數據與研究習慣

| 概念 | 算什麼 | 實作上注意 |
| --- | --- | --- |
| Mean | 中心值 | outlier 可能拉動結果 |
| Median | 排序後中間值 | 偶數長度取中間兩值平均 |
| Standard deviation | 變異程度 | 母體與樣本估計分母不同 |
| Bias | 均值相對參考的差 | 真值需由合適 reference 得到 |
| RMSE | sqrt(mean((estimate-reference)^2)) | 明示配對、單位、樣本數 |
| Latency | input 到結果時間 | 使用同一時間基準並報分布 |

**研究型練習：** 比較三種濾波方法對合成訊號（固定種子產生噪聲）的平均誤差、step response 與執行時間。控制輸入與樣本數，保存原始 CSV、參數、圖表與重跑步驟。先寫假設與衡量方式，不以「結果看起來更平滑」取代量測。不要用合成生理訊號聲稱醫療診斷精確度。

## 10. 自我檢查與解答

1. 200 Hz 是每多少 ms 一筆？
2. 分壓電路 R1=10kΩ、R2=10kΩ、Vin=3.3V，理想 Vout？
3. 一階 RC，R=100kΩ、C=100nF，τ？
4. 理想 10-bit ADC、Vref=3.3V，LSB 約幾 mV？
5. 100 Hz sample rate，65 Hz frequency 的 alias？
6. N=5 的 moving average 改為 N=11，有什麼速度／品質取捨？
7. 為何軟體讀取 100Hz 不能直接證明訊號的取樣率正確？

<details><summary>答案（先自行計算）</summary>

1. 5 ms。2. 1.65V（無負載）。3. 10ms。4. 3.3/1024 ≈ 3.223mV。5. 35Hz（折返）。6. 較強平滑；資料反應可能較慢，固定間隔對稱 FIR 的群延遲由 2 增至 5 個樣本。7. 可能重讀舊值、丟失樣本、延遲、中斷或 sensor ODR 不同；需 timestamp 和資料就緒訊號。

</details>

## 11. 公開教材與產業原始資料

| 來源 | 建議讀什麼 |
| --- | --- |
| [MIT 6.002 Circuits and Electronics](https://ocw.mit.edu/courses/6-002-circuits-and-electronics-spring-2007/) | resistive network、digital abstraction、energy storage、一／二階電路。 |
| [MIT 6.003 Signals and Systems](https://ocw.mit.edu/courses/6-003-signals-and-systems-fall-2011/) · [Sampling lecture](https://ocw.mit.edu/courses/6-003-signals-and-systems-fall-2011/resources/lecture-21-sampling/) · [Convolution lecture](https://ocw.mit.edu/courses/6-003-signals-and-systems-fall-2011/resources/lecture-8-convolution/) | 從時間域到頻率域、取樣、LTI 與濾波。 |
| [UT Austin Valvano / Yerraballi embedded systems](https://users.ece.utexas.edu/~valvano/Volume1/IntroToEmbSys/) · [ADC 教材](https://users.ece.utexas.edu/~valvano/mspm0/ebook/Ch7_ADC.htm) | 選讀 data acquisition、GPIO、ADC、timer、control。依目標板手冊實作；此處不轉載原書內容／插圖。 |
| [NXP UM10204 Rev 7.0](https://www.nxp.com/docs/en/user-guide/UM10204.pdf) | I²C 的電平、資料、時鐘、轉移條件與 timing。 |
| [TI 低功耗 MCU 應用說明](https://www.ti.com/document-viewer/lit/html/sszta01) | clock/power gating、duty cycle 的工程取捨。 |

[check_practical_models.py](ESE_Core/examples/check_practical_models.py) 包含 RC、ADC、平均值與其他教學模型，可在 Python 3 重算。已執行相關數值檢查，不表示做過真實電路、信號頻譜或馬達量測。查核：2026-12-24/25 UTC。
