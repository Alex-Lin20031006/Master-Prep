# Applied Mathematics and Digital Signal Processing for Embedded Systems

> **Purpose:** Rebuild the mathematical prerequisites for graduate signal processing, estimation, control and machine learning from concrete sensor examples. The goal is not memorizing equations, but predicting what a program or physical measurement should do. Start with the worked numbers, reproduce them by hand, then run the reference lab. All data in this workbook are synthetic and the models are educational, not validated clinical or device algorithms.

[Repository roadmap](README.md) | [Electronics and signals](Electronics_and_Signals.md) | [Wearable systems](ESE_Core/10_Wearable_Systems_and_Embedded_AI.md) | [Graduate curriculum](ESE_Core/11_Graduate_Curriculum_and_Electives.md)

## 1. A map of the prerequisites

| Problem | Mathematical tool | What can go wrong |
| --- | --- | --- |
| Convert chip coordinates to enclosure coordinates | Vectors and matrices | Axis convention, handedness or units reversed |
| Calibrate a temperature sensor | Regression and residuals | Biased reference, poor excitation, extrapolation |
| Remove unwanted variations | Convolution and frequency response | Delay, transient, aliasing |
| Estimate a periodic component | Fourier transform and windows | Leakage, wrong amplitude scaling, missing data |
| Model temperature settling | Differential equation and discretization | Wrong time constant, unstable numerical step |
| Combine uncertain estimates | Probability and covariance | Treat correlated errors as independent |
| Train a simple classifier | Optimization and validation | Leakage between train and test sets |
| Translate a model to firmware | Bounds and numerical analysis | Overflow, coefficient error, missed deadline |

```mermaid
flowchart LR
    A["Physical quantity"] --> B["Sampled data"]
    B --> C["Calibration and coordinate transform"]
    C --> D["Filter and feature"]
    D --> E["Estimate or decision"]
    E --> F["Application output"]
    G["Units and uncertainty"] -.-> B
    G -.-> C
    H["Latency and numerical bounds"] -.-> D
    H -.-> E
    classDef phys fill:#DCEAFE,stroke:#2563EB,color:#10233D;
    classDef proc fill:#DDF6E8,stroke:#16855D,color:#123528;
    class A,B phys;
    class C,D,E,F proc;
```

A good prerequisite schedule is four to six short sessions: algebra and linear systems; probability and fitting; continuous and discrete models; Fourier and filtering; estimation; a reproducible mini-lab. Spend at least as long checking calculations as reading them.

## 2. Units, functions and calculus

A physical value consists of a number and unit. A sampling period of 5 ms means 0.005 s, not 5 s. If samples arrive every 5 ms, the nominal sampling rate is 1/0.005 = 200 Hz. Frequency in Hz counts cycles per second; angular frequency in rad/s equals 2 pi times the frequency. Discrete angular frequency is measured in rad/sample and equals 2 pi f/fs.

| Quantity | Example | Meaning |
| --- | --- | --- |
| derivative | dT/dt, degrees C/s | How quickly temperature changes |
| integral | integral of power over time | Energy in joules |
| average | sum of samples divided by count | Estimate of level across a specified interval |
| exponent | exp(-t/tau) | Fraction of initial transient remaining |
| logarithm | 20 log10(amplitude ratio) | Decibels for amplitude ratio when power is proportional to amplitude squared |

**Worked example.** A circuit consumes 20 mW for 100 ms and 2 mW for 900 ms. Energy is (0.020 W)(0.1 s)+(0.002 W)(0.9 s)=0.0038 J. Average power over this second is 3.8 mW. Do not average the two instantaneous powers without weighting their durations.

A derivative can be approximated from samples as (x[n]-x[n-1])/Ts. For temperature readings 30.0 and 30.2 degrees C taken 0.1 s apart, the estimated slope is 2 degrees C/s. Smaller Ts can resolve faster changes but also amplifies uncorrelated sample noise when dividing by Ts. An integral can be approximated by the rectangular rule Ts times a sum, or by a trapezoidal sum that averages adjacent endpoints. Integration accumulates offset errors; a constant error of 0.05 units accumulates to 5 unit-seconds after 100 s.

### 2.1 Complex numbers and sinusoids

A complex number a+jb consists of real and imaginary components; j squared equals -1. Its magnitude is sqrt(a squared+b squared), and its angle is atan2(b,a). Euler's relation gives exp(j theta)=cos(theta)+j sin(theta). Multiplying two complex numbers multiplies magnitudes and adds angles.

For example, (3+4j) has magnitude 5 and phase about 53.13 degrees. Multiplication by j rotates it by 90 degrees, producing -4+3j. This is why complex exponentials are such useful language for filters: one number carries amplitude and phase.

A sinusoid A cos(2 pi f t+phi) has peak amplitude A, period 1/f, and phase phi. For a zero-mean sinusoid its RMS is A/sqrt(2); RMS is not peak-to-peak amplitude. A cosine with A=2 V has peak-to-peak 4 V and RMS about 1.414 V. For an arbitrary waveform, RMS is the square root of the mean of squared values, not the mean of absolute values.

## 3. Linear algebra in sensor systems

A vector is an ordered collection of coordinates. An acceleration vector [3,4,0] m/s^2 has magnitude 5 m/s^2. The magnitude is independent of an orthonormal change of axes. Dot products measure projected alignment: a dot b = sum of component products. If a=[3,4,0], b=[1,0,0], their dot product is 3, the component along the unit x-axis. The angle between nonzero vectors is arccos((a dot b)/(|a||b|)). Clamp tiny roundoff excursions outside [-1,1] before evaluating arccos.

### 3.1 Matrices and coordinate frames

A matrix maps input coordinates to output coordinates or encodes simultaneous equations. If A has m rows and n columns, multiplying A by a column vector of length n produces length m. Matrix multiplication is generally not commutative.

Consider a purely mathematical two-dimensional active rotation of a vector by +90 degrees, using right-handed axes and column vectors:

```text
R = [ 0 -1 ]    v = [3]    Rv = [-4]
    [ 1  0 ]        [4]         [ 3]
```

Its inverse equals its transpose, because it is orthogonal. A passive change of coordinate basis uses the appropriate inverse instead. A sensor mounted differently from a reference frame needs a documented convention rather than an arbitrary sign swap.

```mermaid
flowchart LR
    S["Sensor coordinates: x, y, z"] --> B["Subtract measured bias"]
    B --> G["Correct scale and cross-axis terms"]
    G --> R["Apply documented frame transform"]
    R --> O["Reference coordinates"]
    O --> T["Check known reference orientations"]
    classDef check fill:#FFF1CE,stroke:#AD7300,color:#423100;
    class T check;
```

A calibration model can be written as c=M(r-b), where r is raw measurement, b is bias, M represents scale and cross-axis correction, and c is calibrated measurement. The order matters: subtract a bias expressed in the raw coordinate system before applying the corresponding matrix. Do not fit a complicated matrix from data that cannot distinguish all its coefficients.

### 3.2 Solving linear equations and conditioning

Given equations 2x+y=5 and x-y=1, add them to obtain 3x=6, so x=2 and y=1. In matrix form Ax=b. Gaussian elimination applies equivalent row operations. For larger numerical systems, use a tested factorization, not a handwritten matrix inversion. A unique solution requires appropriate rank. Two almost identical calibration equations can produce a very sensitive answer even if a unique solution exists.

For A=diag(1,0.001), a change of 0.001 in the second component of b changes the second component of x by 1. Its 2-norm condition number is 1000. This is why a calibration fixture should excite different axes or input ranges. A solver reporting success is not proof that the estimated coefficients are reliable.

### 3.3 Eigenvalues and modes

If Av=lambda v for nonzero v, then v is an eigenvector and lambda is its eigenvalue. Under repeatedly applying A, that direction is scaled by lambda at each step. For A=diag(0.8,0.3), x[0]=[1,1] gives x[3]=[0.512,0.027]. The first mode decays more slowly. For a finite-dimensional discrete linear system, asymptotic stability requires all eigenvalues of the state transition matrix strictly inside the unit circle. A mode with magnitude exactly one is not asymptotically decaying; defective modes can be more complicated than a simple power.

Covariance matrices are symmetric positive semidefinite; their eigenvectors identify orthogonal directions of variance and nonnegative eigenvalues quantify variance along them. PCA uses these directions as features, not as automatically meaningful physical labels. A principal component can capture motion artifact rather than the signal of interest.

### 3.4 Least squares from geometry to calibration

Suppose a reference value y is approximated by b+a x. For measurements (0,1), (1,3), (2,6), there is no exact line through all three points. Minimize the sum of squared residuals (measured minus predicted):

$$
J(b,a)=\sum_i(y_i-b-a x_i)^2.
$$

The slope is sum((x-xbar)(y-ybar))/sum((x-xbar)^2) and the intercept is ybar-a xbar. Here xbar=1 and ybar=10/3, slope=2.5, intercept=5/6. Predictions are 0.8333, 3.3333, 5.8333; residuals are 1/6, -1/3, 1/6. Their sum and their dot product with the x column are both zero. This is the orthogonality condition.

For many coefficients, minimize ||A theta-y|| squared. Full column rank gives the normal equations A transpose A theta=A transpose y. The normal equations square the 2-norm condition number; QR or SVD is usually a safer numerical route. Regularization (for example ridge adding lambda||theta|| squared) trades variance against bias. It does not replace collecting informative data.

| Evidence to record | Reason |
| --- | --- |
| Reference instrument and units | An accurate fit to an inaccurate reference is still inaccurate |
| Calibration input range | Extrapolation has no demonstrated accuracy |
| Residual plot | Reveals nonlinearity and heteroscedasticity |
| Held-out sessions | Prevents confusing fit quality with generalization |
| Parameter and prediction uncertainty | A point estimate alone hides error |

**Try it:** calculate a fit for x=[0,1,2], y=[2,4,6]. The result is y=2+2x with zero residuals. If all input x values are equal, slope is not identifiable; reject that data instead of dividing by zero.

## 4. Probability, random variables and uncertainty

A random variable models an uncertain quantity. Probability quantifies a model of that uncertainty, not a guarantee that a single sample falls near its mean. Expectation E[X] is an average over the model; variance E[(X-E[X])^2] measures squared spread. A sample mean estimates the population mean. Under independent, identically distributed samples of finite variance sigma squared, the mean of N samples has variance sigma squared/N. Autocorrelated samples need a different estimate; a 100-sample window does not necessarily yield a tenfold reduction in standard deviation.

**Worked example.** For a small sample [1,2,3], mean=2, sum of squared deviations=2. Population-description variance (divide by 3) is 2/3. The conventional unbiased estimator of population variance from independent samples (divide by 2) is 1. State which definition is used and why. Standard deviation has the original units; variance has squared units.

For X,Y, covariance equals E[(X-E[X])(Y-E[Y])]. If X and Y are independent and have finite second moments, covariance is zero. The converse is not generally true. The variance of a weighted sum is

$$
\operatorname{Var}(aX+bY)=a^2\sigma_X^2+b^2\sigma_Y^2+2ab\operatorname{Cov}(X,Y).
$$

If two independent temperature sensors each have variance 4 and equal bias-free mean, their average has variance 2. If both share perfectly correlated errors of variance 4, the same average still has variance 4. Sensor redundancy is not equivalent to independent information.

### 4.1 Bayes and rare events

Conditional probability P(A|B)=P(A and B)/P(B) for P(B)>0. Bayes' rule reverses conditioning: P(A|B)=P(B|A)P(A)/P(B). Consider a toy equipment diagnostic where damaged cables occur in 1% of units. A test flags 90% of damaged cables and 5% of intact cables. For 10,000 hypothetical units, 90 damaged units flag, and 495 intact units flag. Among flags, the fraction actually damaged is 90/585=15.38%. A sensitive test is not necessarily a reliable confirmation for rare conditions.

```mermaid
flowchart TD
    P["10,000 hypothetical units"] --> A["100 damaged"]
    P --> B["9,900 intact"]
    A --> C["90 flagged"]
    A --> D["10 not flagged"]
    B --> E["495 flagged"]
    B --> F["9,405 not flagged"]
    C --> G["585 flags: 90 true positives"]
    E --> G
    classDef flag fill:#FCE3E0,stroke:#C24138,color:#4B1814;
    class C,E,G flag;
```

The example is a general diagnostic probability exercise, not clinical performance data.

### 4.2 Gaussian noise is a model, not a universal truth

A normal distribution is parameterized by mean mu and variance sigma squared. Many independent small additive disturbances can sometimes justify such a model. Clipping, drift, intermittent contact, dropped samples and quantization are not automatically Gaussian. Use histograms, residual plots, time traces and an explicit model of missingness. For independent zero-mean additive noise, repeated averaging can reduce variance; it cannot remove a systematic calibration bias.

For a sample estimate, distinguish noise standard deviation, standard error of the mean, confidence intervals for population parameters, and prediction intervals for future readings. With independent normal samples and known population standard deviation 2, a sample of 25 has standard error 0.4. An approximate 95% confidence interval for the mean is sample mean plus or minus 1.96*0.4=0.784. If the standard deviation is estimated, a Student t interval is appropriate under the usual independent normal assumptions. Neither interval is a hardware accuracy specification.

## 5. From differential equations to firmware models

A differential equation describes change rather than only the final value. Model a benign first-order thermal response with normalized input u and output y:

$$
\tau\frac{dy}{dt}+y=u.
$$

For constant u=1, initial y=0 and tau=2 s, y(t)=1-exp(-t/2). At 2 s it reaches approximately 0.6321; at 6 s about 0.9502. The initial slope is 0.5 per second. Check the equation and units by plugging in the solution.

```mermaid
flowchart LR
    U["Normalized input u"] --> A["Difference u minus y"]
    Y["Current state y"] --> A
    A --> B["Divide by time constant"]
    B --> C["Integrate over time"]
    C --> Y
    Y --> O["Observed response"]
```

### 5.1 Laplace transform intuition

The unilateral Laplace transform for suitable functions maps a function of time to a function of complex s, via integration against exp(-st) from zero to infinity. A derivative transforms to sY(s)-y(0) for the ordinary right-sided initial-value convention. With zero initial conditions, the thermal equation becomes (tau s+1)Y(s)=U(s), so the transfer function H(s)=1/(tau s+1). Its pole at -1/tau is a mode decay rate. A unit step U(s)=1/s yields Y(s)=1/(s(tau s+1)). Partial fraction decomposition gives 1/s-1/(s+1/tau), giving the step response above.

Do not silently discard initial conditions: a transfer function describes the zero-state input/output relation, but physical systems can start with stored energy. For a minimal rational causal continuous LTI system, poles strictly in the left half-plane imply asymptotically stable modes and BIBO stability. Hidden states in nonminimal realizations may not appear in the transfer function.

### 5.2 Discretization and stability

A real firmware loop updates at discrete times. With zero-order hold (u is constant during sample intervals), the exact scalar recurrence is y[n+1]=a y[n]+(1-a)u[n], a=exp(-Ts/tau). For Ts=0.1, tau=2, a=0.9512294. The first update from zero to a unit input is 0.0487706.

Forward Euler approximates a with 1-Ts/tau=0.95; first update 0.05. Both are close for small steps. For this scalar system Euler stability requires |1-Ts/tau|<1, equivalently 0<Ts<2tau. With Ts=5 s, tau=2 s, Euler pole=-1.5 so the numerical sequence grows with alternating sign despite the physical system being stable. The exact sampled model remains stable. A numerical integration scheme is part of the system model, not an implementation detail to ignore.

| Method | Pros | Cons |
| --- | --- | --- |
| Forward Euler | Simple, explicit | Limited stability, first-order error |
| Backward Euler | Often robust for stiff stable systems | Requires solving an implicit update |
| Trapezoidal / Tustin | Useful frequency-domain mapping | Frequency warping; not exact zero-order hold |
| Exact zero-order hold | Exact sampled LTI state under constant intersample input | More mathematical work; assumptions matter |

### 5.3 State-space representation

For a discrete linear model, x[n+1]=A x[n]+B u[n], y[n]=C x[n]+D u[n]. State x contains enough information to advance the model given its input; measurement y is what is observed. A scalar temperature model can choose A=a, B=1-a, C=1, D=0 when reading the current state before the next update.

For higher-order generic process models, distinguish controllability (can inputs excite every state direction over a finite horizon?) from observability (can the measured outputs over time determine the state?). In an n-state LTI model, the controllability matrix [B AB ... A^(n-1)B] and observability matrix formed by stacking C, CA, ..., CA^(n-1) are rank tests. Numerical rank requires tolerances. These are not guarantees of good practical observability under noisy measurements.

A real experiment should record initial state, sample timestamps, model parameters and predicted versus observed curves. If timestamps jitter, the fixed-step model is approximate; use timestamp differences or validate tolerance.

## 6. Linear time-invariant systems and discrete convolution

Linearity means adding/scaling inputs adds/scales outputs. Time invariance means shifting input in time shifts output identically. A causal LTI system is fully characterized by its impulse response h. For finite sequences x and h with zero outside their support,

$$
y[n]=(x*h)[n]=\sum_k x[k]h[n-k].
$$

Imagine placing a shifted and scaled copy of h at every nonzero input sample, then adding all overlaps. This is convolution, not elementwise multiplication.

**Worked example:** x=[1,2,3], h=[1,2]. Full linear convolution has length 3+2-1=4. Contributions:

| shift | n=0 | n=1 | n=2 | n=3 |
| --- | ---: | ---: | ---: | ---: |
| 1 times h | 1 | 2 | 0 | 0 |
| 2 times shifted h | 0 | 2 | 4 | 0 |
| 3 times shifted h | 0 | 0 | 3 | 6 |
| sum | 1 | 4 | 7 | 6 |

```mermaid
flowchart LR
    X["Latest sample x[n]"] --> D1["One-sample delay"]
    D1 --> D2["One-sample delay"]
    X --> W0["Multiply by b0"]
    D1 --> W1["Multiply by b1"]
    D2 --> W2["Multiply by b2"]
    W0 --> S["Add"]
    W1 --> S
    W2 --> S
    S --> Y["FIR output y[n]"]
```

The delay elements can use a bounded ring buffer. Decide whether startup outputs are computed from zero padding, delayed until the window is full or normalized by the available sample count. These are different contracts. The last option makes startup time-varying. On a long stream, report the reset and missing-sample policy.

### 6.1 Z-transform and discrete poles

The bilateral z-transform is X(z)=sum over all integer n of x[n] z^(-n) in its region of convergence (ROC). A one-sample delay corresponds to multiplication by z^(-1). For the recurrence y[n]=a y[n-1]+(1-a)x[n] with zero initial state, H(z)=(1-a)/(1-a z^(-1)), pole at z=a. A causal version with |a|<1 has unit circle in its ROC and is BIBO stable. Frequency response evaluates H at z=exp(j omega) when the unit circle lies in the ROC.

A three-tap average h=[1/3,1/3,1/3] has H(z)=(1+z^(-1)+z^(-2))/3. At omega=0 response is 1 (DC passes). At omega=2 pi/3 the three complex terms cancel. At omega=pi response is 1/3 in magnitude. A moving average is convenient, but not a general sharp low-pass design.

### 6.2 FIR versus IIR

For an FIR filter y[n]=sum of b[k]x[n-k], finite bounded coefficients give BIBO stability and the state holds past inputs. A symmetric real FIR of length M has linear phase between phase jumps and group delay (M-1)/2 samples wherever response is nonzero. A 21-tap symmetric FIR at 100 Hz therefore adds 10 samples or 100 ms of delay. Application windows and transport add further latency.

For a simple IIR y[n]=0.8y[n-1]+0.2x[n], the input step from zero produces 0.2, 0.36, 0.488, 0.5904, and approaches 1. The infinite impulse response decays geometrically; only one history value is required. The frequency response magnitude at pi is 0.2/1.8=1/9. Its phase is nonlinear. In higher orders, use stable second-order sections with carefully managed scaling rather than assuming direct high-order coefficient quantization is harmless.

| Design aspect | FIR | IIR |
| --- | --- | --- |
| History | Input history | Input and/or output history |
| Stability | Finite taps, bounded coefficients | Depends on pole locations |
| Linear phase | Symmetry makes it practical | Not generally linear |
| CPU/memory | May require more taps | Often fewer operations for comparable amplitude specification |
| Fixed-point concern | Accumulator bounds and gain | Also feedback quantization, limit cycles, pole movement |

For bounded |x|<=Xmax, FIR output magnitude is at most Xmax sum |h[k]|. With h=[-0.25,1.5,-0.25], Xmax=1000, bound=2000, not 1000 even though DC gain is one. Test positive/negative extremes and intermediate states rather than only constant input.

## 7. Frequency domain, sampling and the DFT

A Fourier representation decomposes a signal into sinusoidal or complex exponential components. Distinguish:

| Representation | Signal class / interpretation |
| --- | --- |
| Fourier series | Periodic signal; discrete harmonics |
| Continuous Fourier transform | Continuous-time signal; continuous frequency |
| DTFT | Discrete-time sequence; periodic continuous angular-frequency response |
| DFT | N discrete samples; N frequency bins (equivalent periodic representation) |
| FFT | Efficient family of algorithms calculating the DFT |

Nyquist sampling for a strictly bandlimited baseband signal requires a sampling rate above twice its highest frequency for ideal reconstruction; practical systems require transition bands and analog anti-alias filtering. Digital filtering after sampling cannot undo an alias that has become indistinguishable from a desired component.

**Worked example.** For fs=64 Hz, the zero-phase 44 Hz cosine samples equal the zero-phase 20 Hz cosine samples because 44=64-20. Both produce cos(2 pi*20 n/64). Increasing the length of the DFT at the same sampling rate will not separate them. The alias is a sampling problem, not a spectral estimator problem.

### 7.1 DFT by hand and frequency mapping

$$
X[k]=\sum_{n=0}^{N-1}x[n]\exp(-j2\pi kn/N),
\quad x[n]=\frac{1}{N}\sum_{k=0}^{N-1}X[k]\exp(j2\pi kn/N).
$$

With x=[1,0,-1,0], N=4, X=[0,2,0,2]. Both k=1 and k=3 represent the positive and negative frequencies of a real-valued cosine. In the standard unshifted DFT convention, k corresponds to k fs/N for k up to N/2; indices above N/2 correspond to (k-N) fs/N.

For 64 points at 64 Hz, bin spacing is 1 Hz. A bin-centered cosine of amplitude 2 at 8 Hz has |X[8]|=64 and |X[56]|=64. A one-sided amplitude spectrum scales those positive bins by 2/N; DC and even-N Nyquist bins are not doubled. This normalization depends on the chosen DFT definition and window.

Parseval for this convention is sum |x[n]| squared = (1/N) sum |X[k]| squared. For x=[1,0,-1,0], time energy=2, spectral sum=8, and 8/4=2. The direct DFT costs O(N^2); typical radix-2 FFT implementations for powers of two cost O(N log N), but actual memory and timing must be measured on the intended target.

### 7.1a FFT convolution: prevent the next block from wrapping into the past

The DFT treats its N-point input as one period. Multiplying two N-point DFTs bin by bin and applying the inverse DFT gives **circular convolution**. For two finite input sequences of lengths L and M (both positive), pad both with zeros to the same transform length P, at least max(L,M). The result at index n is the sum of the ordinary linear-convolution samples whose indices are congruent to n modulo P. This is the wrap-around effect, also called time-domain aliasing in this context; it is not ADC sampling aliasing.

Return to §6: x=[1,2,3] and h=[1,2]. Their linear convolution is [1,4,7,6]. At P=3 both input arrays fit, but the output does not: sample 6 at index 3 wraps into index 0. The inverse DFT of the product gives [7,4,7]. At P=4, it gives [1,4,7,6]. For arbitrary finite inputs, require P >= L+M−1 to avoid this wrap; a larger transform is acceptable, but trim the output to the intended full length L+M−1. A ring buffer storing past samples does not itself imply circular convolution.

**Streaming example — overlap-add (OLA):** a causal FIR h=[1,−1,2], a finite synthetic stream x=[1,2,3,4,5], and a block size B=3 samples. Choose a fixed transform length P >= B+M−1 = 5; pad the last short block too. Compute each block's linear convolution via the transform and place it at its original starting sample index. Add all contributions that occupy the same output index, rather than simply appending the block results.

| Contribution | n=0 | n=1 | n=2 | n=3 | n=4 | n=5 | n=6 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Block A [1,2,3], start 0 | 1 | 1 | 3 | 1 | 6 | — | — |
| Block B [4,5], start 3 | — | — | — | 4 | 1 | 3 | 10 |
| Sum | 1 | 1 | 3 | 5 | 7 | 3 | 10 |

After block A is processed, indices 0–2 are complete; retain its two later contributions for addition to subsequent blocks. After block B, indices 3–4 correspond to new input samples. Indices 5–6 are the filter's **tail** for a finite stream with zeros after its end. Output them only when the chosen contract calls for a finite full convolution. For a continuous live stream, wait for new inputs rather than silently treating unseen or missing sensor samples as zero. The last short block has length 2, so its actual full convolution has 2+3−1=4 values, not five. In a general OLA implementation, retain and add all M−1 pending output positions (including contributions from multiple earlier blocks when B < M−1); do not overwrite an older pending contribution with the next block.

The causal FIR's sample indices have not changed: block processing merely changes when results can be emitted. For B=32 at an exact 100 Hz, the first sample in a full block waits 31 sample intervals (310 ms) for the last sample to arrive, even before compute, scheduling and transport; the last waits zero intervals for accumulation alone. This wait is distinct from the filter's mathematical group delay. A short direct FIR often suits latency-constrained sensor firmware; choose FFT blocks only after comparing real memory, computation and end-to-end latency on the specified target. Relevant theory: [MIT RES.6-008, Lecture 10 on circular convolution](https://ocw.mit.edu/courses/res-6-008-digital-signal-processing-spring-2011/610905d8154ec2bfc090cf78022249a5_MITRES_6_008S11_lec10.pdf). Host reference APIs: [SciPy 1.16 fftconvolve](https://docs.scipy.org/doc/scipy-1.16.0/reference/generated/scipy.signal.fftconvolve.html) and [oaconvolve](https://docs.scipy.org/doc/scipy-1.16.0/reference/generated/scipy.signal.oaconvolve.html), both with mode='full' for finite linear convolution. They use floating-point calculations; compare to a direct reference with an appropriate numerical tolerance, not exact binary equality.

**Independent lab:** use the DFT definition above to calculate the three-point and padded four-point example, then implement block OLA for nonempty sequences and positive B. Compare every finite output sample to the direct sum from §6. Test a unit impulse at the end of a block, negative taps, B=1, B<M−1, a short final block, and a one-tap filter. A broken version that replaces rather than adds the overlap must fail the two-block table. A transform length max(B,M) can fail even when all input arrays fit; verify the full output length first. In a live wearable logger, separately verify reset/gap policy, bounded buffer use and timestamps; this synthetic example tests convolution arithmetic, not real sensor behavior.

### 7.2 Windows, leakage and resolution

A finite observation multiplies the infinite signal by a window. If its frequency is not exactly a DFT bin, the rectangular window produces leakage. Other windows trade wider main lobes against reduced sidelobes. A periodic Hann window w[n]=0.5-0.5 cos(2 pi n/N) has coherent gain 0.5 for N>1; a symmetric Hann uses N-1 in the denominator and has different gain. For isolated bin-centered real tones away from DC/Nyquist, compensate amplitude using N times the coherent gain in the one-sided amplitude formula. Broadband noise power needs power normalization, not the same amplitude factor.

| Choice | What changes | What does not |
| --- | --- | --- |
| Increase N with new samples | Longer observation, narrower bin spacing | Existing aliasing |
| Zero-pad the same samples | More densely sampled displayed spectrum | True resolving power from the original window |
| Hann window | Lower sidelobes, wider main lobe | Hardware sample rate |
| Overlap windows | More frequent feature updates | The original window duration |
| Analog low-pass before ADC | Reduces out-of-band energy folding into baseband | Digital compute load unless sample rate changes |

```mermaid
flowchart LR
    M["Uniformly sampled block"] --> W["Window multiply"]
    W --> FFT["DFT or FFT"]
    FFT --> C["Scale amplitude or PSD"]
    C --> V["Frequency-domain feature"]
    T["Real timestamps and missing samples"] -.-> M
    D["Window duration and latency"] -.-> V
```

Power spectral density (PSD) describes mean-square contribution per unit bandwidth, for example V^2/Hz for voltage samples. Converting voltage mean square into electrical power additionally needs a load model. A raw squared FFT magnitude is not automatically a PSD. Record sampling rate, window energy, one-sided/two-sided convention and normalization. Welch averaging uses multiple windowed periodograms to reduce estimator variance, with a resolution trade-off determined by segment size and overlap dependence.

#### 7.2a Worked example: amplitude, PSD and band power are different

Use the unnormalized forward DFT in §7.1. Let N real samples x[n] have a known uniform sampling rate fs, and multiply each by a window w[n]. Define Z[k] as the M-point DFT of these products with trailing zeros if M>N. Here M≥N; the window still has N values.

- Coherent sum S = sum(w[n]), window energy U = sum(w[n]^2), and frequency-bin spacing Δf = fs/M.
- Two-sided periodogram density P2[k] = |Z[k]|^2/(fs U), assuming fs>0 and U>0.
- For real samples and a real window, the one-sided PSD P1 contains bins 0 through floor(M/2). Double the power in bins with a distinct negative-frequency partner; keep DC (k=0) and the Nyquist bin (k=M/2, **only when M is even**) unchanged. For odd M the last positive bin still has a partner.
- Bin contribution to mean square is P1[k] Δf. Summing across the nonredundant bins yields sum(w[n]^2 x[n]^2)/U, by Parseval. This is the window-weighted mean square, not generally the original record's unweighted mean square. The rectangular window w=1 makes it exactly the unweighted mean square.
- For a sufficiently separated, bin-centered real cosine whose window response from its mirror does not contribute at its peak, estimate peak amplitude by 2|Z[k]|/|S| at an interior bin (undoubled at DC or even-M Nyquist). This requires S≠0 and is not the PSD formula.

In a library, verify normalization, window convention, DFT length and detrending. For example, SciPy's [periodogram](https://docs.scipy.org/doc/scipy/reference/generated/scipy.signal.periodogram.html) defaults to subtracting the constant mean (detrend='constant'); the following hand calculations deliberately use no detrending. See also its [spectral analysis guide](https://docs.scipy.org/doc/scipy/tutorial/signal.html#spectral-analysis) and [MIT 6.341 Lecture 18](https://ocw.mit.edu/courses/6-341-discrete-time-signal-processing-fall-2005/pages/lecture-notes/) for frequency-domain estimation.

**Trace 1: DC, a tone and Nyquist.** At fs=8 Hz use N=M=4 and x=[3.5, 0.5, -0.5, 0.5] V. This is a 1 V DC level, 2 V peak cosine at 2 Hz, plus 0.5 V peak alternating samples at 4 Hz. With a rectangular window, S=U=4, Δf=2 Hz. The DFT is [4,4,2,4] V under this convention.

| k | Frequency | DFT magnitude squared | One-sided PSD (V²/Hz) | Bin mean square (V²) |
| --- | ---: | ---: | ---: | ---: |
| 0 | 0 Hz | 16 | 0.5 | 1.0 |
| 1 | 2 Hz | 16 (and partner 16) | 1.0 | 2.0 |
| 2 | 4 Hz | 4 | 0.125 | 0.25 |

Total is 3.25 V², which agrees with (3.5²+0.5²+(-0.5)²+0.5²)/4. The RMS voltage is sqrt(3.25)≈1.803 V. Doubling the DC and Nyquist bins would incorrectly give 4.5 V². Removing the mean would instead leave 2.25 V²; that is a different signal definition, not a failure of the transform.

**Trace 2: changing the window changes the density.** At fs=8 Hz use eight samples of a 2 V peak cosine at 2 Hz (no DC). The periodic Hann has S=4 and U=3. Thus Δf=1 Hz, and its one-sided PSD at bins 1, 2, 3 is 1/3, 4/3, 1/3 V²/Hz respectively (other bins zero in exact arithmetic). The central bin has |Z[2]|=4; amplitude correction gives 2×4/4=2 V, whereas summing the three PSD bins times Δf gives 2 V². These are not interchangeable. Equivalent noise bandwidth (ENBW) is fs U/|S|² = 1.5 Hz for this window; changing windows changes noise bandwidth. With the rectangular window the same tone puts all 2 V² in one bin. As a check on the weighted mean-square distinction, applying the four-point periodic Hann [0,0.5,1,0.5] to Trace 1 produces 0.25 V² by the window-weighted formula, not 3.25 V².

**Practice:** independently implement the direct DFT and PSD scaling for small real sequences, then compare to a trusted FFT/periodogram with the matching window, no detrending and same M. A unit impulse [1,0,0] at fs=3 Hz with a rectangular window has one-sided PSD [1/9, 2/9] V²/Hz for M=3: the last bin is not Nyquist. Its sum times 1 Hz is 1/3 V². Verify zero input, constant input, even/odd lengths and this impulse; then repeat with M>N and check the integrated mean square stays unchanged. Reject a zero-energy window or nonfinite input rather than publishing an invalid density. Try deliberately doubling DC or failing to double the last odd-length bin: at least one test must catch the violation. For a wearable inertial feature, document the units (e.g. (m/s²)²/Hz), sampling timestamps, gap policy, window and frequency-band inclusion rule, then compare integrated band features with independent golden vectors. A denser zero-padded plot or synthetic pass does not demonstrate real sensor resolution, target timing, or validated physical measurement.

### 7.3 Multirate processing and STFT

Decimation by M keeps every Mth sample after adequate low-pass filtering to protect the new Nyquist band. Reducing 200 Hz to 50 Hz means the new Nyquist frequency is 25 Hz; components above 25 Hz must be sufficiently attenuated before downsampling. Interpolation by L inserts zeros and uses low-pass filtering with appropriate gain; practical polyphase implementations avoid computing needless operations. Rate conversion changes timestamps and buffer sizes.

An STFT computes spectra from successive overlapping windows. At fs=100 Hz, N=200 and hop=50 samples, observation duration is 2 s, bins are 0.5 Hz apart, and the next feature is computed every 0.5 s. It does not provide a fresh independent 2-second observation every 0.5 s. For real-time causal use, the first full frame needs 2 s of data; timestamp the result consistently and budget compute time.

### 7.3a Streaming windows: frame count, timestamps and missing samples

An offline plot can use padding and future samples; a wearable firmware feature must not pretend it already has data that has not arrived. Choose a specific frame contract before comparing offline and live results. Here the contract is a uniform acquisition epoch, window length N, hop H (1 <= H <= N), and **complete, unpadded frames**. A frame is a group of consecutive acquisition slots, not just N numbers that arrived.

- Frame j covers inclusive sample indices j*H through j*H+N-1. With M acquisition slots (starting at zero), the number of scheduled complete frames is zero if M<N; otherwise it is 1+floor((M-N)/H). Guard M<N before subtracting with unsigned integers.
- The last acquisition timestamp is t0+(j*H+N-1)/fs. The midpoint timestamp is t0+(j*H+(N-1)/2)/fs. This midpoint convention labels the physical observation; it is not the time the result becomes available.
- At 100 Hz, N=200 and H=50, the frame covers N/fs=2 s of sampling slots (1.99 s between first and last sample instants), with 75% overlap. Even if computation were instantaneous, the feature labelled by its midpoint cannot be available until 0.995 s later. Queueing, ADC/FIFO delivery and computation add more delay.

**Trace a synthetic stream with 450 scheduled slots and a known missing sample at index 205** (the slot still exists, but no valid measurement was recorded). Mark a frame invalid if any slot is missing; keep the scheduled frame identity and its validity flag.

| Frame j | First–last index | Midpoint (s) | Earliest final sample (s) | Valid? |
| --- | --- | ---: | ---: | --- |
| 0 | 0–199 | 0.995 | 1.99 | yes |
| 1 | 50–249 | 1.495 | 2.49 | no |
| 2 | 100–299 | 1.995 | 2.99 | no |
| 3 | 150–349 | 2.495 | 3.49 | no |
| 4 | 200–399 | 2.995 | 3.99 | no |
| 5 | 250–449 | 3.495 | 4.49 | yes |

Use a ring of N slots and validity flags; advance on each scheduled slot, and emit a frame result/invalid flag at the agreed boundary. A device with an acquisition-sequence gap must account for the missing slots or explicitly restart its epoch; do not collapse indices by deleting missing rows, silently substitute zeros, or carry a frame across an unknown reset. If the producer itself loses track of the acquisition timing, do not infer an exact uniform time grid without evidence. For a real live pipeline, compare acquisition and publication timestamps, measure computation/transport delay, and report coverage (valid frames / scheduled frames) alongside feature accuracy.

**Independent exercise.** For N=4, H=2, M=9 and missing index 3, write the frame start/end pairs and their validity before writing a routine. Expected: (0,3) invalid, (2,5) invalid, (4,7) valid; slot 8 alone cannot finish the next frame. Test M=0, N-1, N, N+H-1, N+H, a gap at the first and last slot, multiple gaps and a reset. Check output against an independently sliced array, not only the same streaming implementation. Explain why overlap increases output rate but does not create independent observations or increase frequency resolution.

**Library convention warning:** [SciPy ShortTimeFFT documentation](https://docs.scipy.org/doc/scipy/reference/generated/scipy.signal.ShortTimeFFT.html) and its [stft method](https://docs.scipy.org/doc/scipy/reference/generated/scipy.signal.ShortTimeFFT.stft.html) describe a centered window and configurable boundary padding, including zero padding. The complete-frame policy above is an explicit teaching/firmware contract, not a claim about SciPy defaults. Match window, hop, timestamp alignment, padding, and treatment of missing samples when building a host reference. This example validates index/validity arithmetic, not a physical sensor or medical feature.

## 8. Estimation: combine a model with noisy observations

Filtering deterministic sequences and estimating unknown physical state are related but different problems. A scalar Kalman estimator is a useful benign example for slowly varying room or skin-surface temperature in a synthetic dataset; it is not a medical measurement validation. Suppose x evolves by a random walk, x[n]=x[n-1]+w[n], and measurement z[n]=x[n]+v[n]. Process noise has variance Q, measurement noise variance R, and the noises are independent zero-mean. The estimate mean is m, and error variance is P.

1. Predict mean m_prior=m_previous, covariance P_prior=P_previous+Q.
2. Innovation e=z-m_prior; its variance S=P_prior+R.
3. Gain K=P_prior/S.
4. Update mean m=m_prior+K e.
5. Update covariance P=(1-K)P_prior in exact scalar arithmetic. The Joseph form (1-K)^2 P_prior+K^2 R is algebraically identical and is useful as a numerically robust form.

```mermaid
flowchart TD
    P["Previous mean and variance"] --> A["Predict mean and variance"]
    A --> I["Innovation and its variance"]
    Z["Temperature sample"] --> I
    I --> K["Compute gain"]
    A --> U["Update estimate"]
    K --> U
    U --> P
    U --> O["Estimate and uncertainty"]
```

**Worked example.** Previous estimate 30 degrees C, P=4 degrees C squared, Q=1, R=5 and new measurement 34. P_prior=5, S=10, K=0.5. Innovation=4 degrees C, updated mean=32 degrees C, updated variance=2.5. If R is much larger than P_prior, K is small; if measurement is precise relative to the prior, K is larger. These weights follow model assumptions, not automatic ground truth. A real sensor may have a drifting bias or correlated errors that violate the model. Monitor residuals and use appropriate quality flags; missing observations should not be silently replaced by zero.

For independent Gaussian noise and linear models, the Kalman filter gives the conditional mean/covariance under the assumed model. In a general linear state-space model, prediction is P_prior=A P A^T+Q; gain K=P_prior C^T(C P_prior C^T+R)^(-1). Implement the solve using matrix factorization rather than forming an inverse. The innovation sequence and covariance should be examined to test consistency. Extended and unscented filters approximate nonlinear models; they are not universally better. Begin with validating a simple scalar model against synthetic sequences and documented measurement conditions.

### Worked example E8a — prediction-only steps during missing observations

An estimator's state is not a fresh sensor measurement. Suppose a synthetic, nonmedical room-temperature sensor produces one scheduled slot per second. At time zero the estimated mean is 20 °C and its error variance is 3 °C². Use the scalar random-walk model above, with independent process increments of variance Q=1 °C² per one-second interval and independent measurement noise of variance R=4 °C². Assume a known, exogenous missing-observation schedule for this exercise (whether a measurement is missing reveals no extra information about the temperature).

When time advances one slot, always predict: the mean stays unchanged and the variance increases by Q. If the scheduled measurement is absent, skip the correction and keep the predicted mean and variance. A missing value is not a value of zero. If a measurement arrives and is valid, perform the innovation/gain/correction steps; the measurement should refer to the current model time. See [Stanford STATS 306B, lecture 11](https://web.stanford.edu/~lmackey/stats306b/doc/stats306b-spring14-lecture11_scribed.pdf) for the conditional Gaussian measurement update and [MathWorks state-space update documentation](https://www.mathworks.com/help/econ/ssm.update.html) for the distinction between prediction and filtering with missing observations.

| Time (s) | Measurement (°C) | Predicted mean | Predicted P (°C²) | Gain K | Final mean (°C) | Final P (°C²) | Result kind |
| --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| 0 | Initial prior | — | — | — | 20 | 3 | Initialized |
| 1 | 24 | 20 | 4 | 1/2 | 22 | 2 | Corrected |
| 2 | Missing | 22 | 3 | — | 22 | 3 | Predicted only |
| 3 | Missing | 22 | 4 | — | 22 | 4 | Predicted only |
| 4 | 26 | 22 | 5 | 5/9 | 24.2222 | 2.2222 | Corrected |

Notice that the estimate at seconds 2 and 3 has the same numerical value but greater uncertainty. At time 4 the innovation is 4, and the gain is 5/(5+4), so the mean moves by 20/9 and the variance becomes 20/9. Returning 22 with no quality indication during the gap would conceal the absence of fresh observations. If you delete the missing slots and predict only once between the accepted measurements, the prior variance at time 4 is 3, not 5, and the gain would be incorrectly reduced to 3/7.

**A gap is elapsed model time, not a number of received messages.** For this particular random walk, if d whole model intervals elapsed with no intervening usable observations, the predicted variance is P+dQ and the predicted mean is unchanged. Consume all elapsed intervals, even when receiving no packets. For example, three intervals from time 1 to time 4 add three units to P=2. Q=0 gives no variance growth in this model. Continuous-time noise models or general state transition matrices require their own interval-dependent prediction, so do not apply P+dQ to every Kalman filter. Timestamp with model time and preserve the most recent actual acquisition timestamp. A duplicate or late measurement must not masquerade as a new current-time observation; define an explicit discard or correctly time-aligned reprocessing policy.

**Numerical and data-quality contract.** For this exercise require finite initial mean and nonnegative finite P, Q, strictly positive finite R, nonnegative representable elapsed time, and finite measurements when present. Carry P in squared units and standard deviation sqrt(P) in the measured units. With exact arithmetic S=P_prior+R>0, K lies in [0,1), and the corrected variance stays nonnegative and never exceeds P_prior. On an actual floating-point target, also check intermediate finiteness, overflow/underflow, division validity, and the covariance update; Joseph form reduces some numerical cancellation but is not a blanket guarantee. A present zero is a valid numerical measurement if the application range permits it; use a separate presence/validity marker. A missing observation due to motion, saturation, or another state-dependent process may itself be informative, which violates the simplified schedule assumption; record the reason and validate the actual estimator and coverage rather than assuming the model is exact.

**Independent exercise.** Keep the same starting state, Q and R. Use measurements 24, missing, 20, missing at times 1–4. Trace predicted mean and variance, gain, final mean/variance and result kind before implementing a host version. Test all-missing data (mean unchanged, variance P0+dQ), Q=0, P0=0, a present zero, two consecutive gaps, late/duplicate timestamps and rejected parameters. Compare a multi-slot prediction with repeated single-slot predictions, and compare small sequences against an independently constructed joint-Gaussian reference. The reference can use Cov(x_i,x_j)=P0+min(i,j)Q; the observed covariance matrix adds R only on its diagonal, and the cross-covariance of the current state with each available observation follows the same formula. Omit missing observations rather than inserting zeros. For small cases, condition the current state on available observations using a matrix solve, then compare mean and variance with the recursive filter. This is a numerical-model check, not sensor validation.

<details><summary>Check your trace</summary>

At time 1, (mean,P)=(22,2). At time 2 it is (22,3), predicted only. At time 3, P_prior=4, K=1/2 and innovation=−2, resulting in (21,2), corrected. At time 4 it is (21,3), predicted only. A missing slot should neither freeze uncertainty when Q>0 nor introduce a measurement of zero. Explain why the actual prediction error in one realization need not equal its model variance.

</details>

For wearable development, report last valid sample age, observation count/coverage, estimator status and model uncertainty alongside the estimate. Never present predicted-only data as if an actual measurement were taken, especially when handling physiological signals. A simulated filter that agrees with a Gaussian oracle is not clinical evidence.

### 8.1 Hypothesis tests and classification metrics

A binary decision uses a threshold, so sensitivity and specificity are conditional probabilities. For true positives TP, false positives FP, true negatives TN and false negatives FN:

- Precision=TP/(TP+FP).
- Recall=TP/(TP+FN).
- Specificity=TN/(TN+FP).
- F1=2*precision*recall/(precision+recall), when defined.
- Accuracy=(TP+TN)/total.

Always specify what happens when a denominator is zero. With TP=90, FP=495, TN=9405, FN=10, accuracy is 94.95%, precision is 15.38%, recall is 90%. An always-negative rule has 99% accuracy in the same population. Accuracy alone is misleading for rare classes. A threshold selected on test data overfits the test set.

## 9. Optimization, numerical accuracy and machine learning foundations

A loss measures disagreement between predicted and reference values. Gradient descent iteratively changes parameters opposite the gradient. For a scalar loss J(w)=(w-3)^2, dJ/dw=2(w-3). Start w=0, learning rate 0.1; update gives 0.6, then 1.08, then 1.464. The minimum is w=3. With learning rate 1, w alternates between 0 and 6; with rate 1.1 the error magnitude grows. Convergence depends on scaling, curvature and learning rate.

Linear regression uses squared loss for numeric targets. Logistic regression maps a linear score s to p=1/(1+exp(-s)) and typically uses binary cross-entropy. Compute log-loss stably to avoid taking log(0); use a tested implementation. Standardize features using training-only statistics. Never estimate normalization parameters or tune hyperparameters on the final test set.

```mermaid
flowchart TD
    R["Record session-level data"] --> S["Split by person or session"]
    S --> TR["Training"]
    S --> VA["Validation"]
    S --> TE["Held-out test"]
    TR --> P["Fit preprocessing and model"]
    P --> VA
    VA --> Q["Select configuration"]
    Q --> F["Freeze model and preprocessing"]
    F --> TE
    TE --> M["Report metrics and limitations"]
```

A wearable model trained and tested on overlapping windows from the same recording may learn the recording rather than a robust feature. Split before extracting overlapping windows, or group by session/person as the experimental question requires. Baseline models, class balance, confidence intervals and a record of preprocessing are more informative than only a high accuracy score.

### 9.1 Numerical representations and error budgets

Floating-point numbers have finite precision. Summing many tiny numbers into a large accumulator can lose increments through rounding; summing using wider precision or compensated summation can improve accuracy. Subtracting nearly equal numbers may lose significant digits. A naive variance formula E[X^2]-E[X]^2 can suffer catastrophic cancellation for large offsets. A stable online alternative is Welford's recurrence: for new x, delta=x-mean, mean+=delta/n, M2+=delta*(x-mean). Sample variance is M2/(n-1) when n>1. Test with both small and large offsets.

For a fixed-point format with F fractional bits, quantizing real x uses an integer representing approximately x*2^F. A multiply has twice as many fractional bits until rescaling. Choose rounding, saturation or wrap policy explicitly. For example, signed 16-bit storage with 15 fractional bits covers [-1, 32767/32768], approximately [-1,0.9999695]. Multiplying -1 by -1 gives +1, which cannot be represented in that storage; saturation to maximum is one deliberate policy. Intermediate arithmetic must be sufficiently wide. Avoid relying on signed overflow or implementation-specific behavior of shifting negative values in portable C.

When deploying a filter, first compare double-precision reference with a quantized implementation on steps, tones, impulses, clipped values and long adversarial bounded sequences. Then measure target execution time, stack, RAM and power separately. A desktop algorithm's correctness does not establish MCU deadlines.

#### 9.1a Merge streaming statistics without averaging variances

A wearable might store a summary for each block of valid acceleration readings, rather than every sample. To combine two **disjoint** blocks of the same measured quantity, unit, and calibration, keep an integer count `n`, arithmetic mean `mean`, and `M2` (sum of squared deviations from that block's mean). M2 is not yet variance. This is an all-observations statistic, not the last-N-sample moving statistic: it never removes old observations.

For nonempty blocks A and B, let `delta = mean_B - mean_A` and `n = n_A + n_B`. In exact arithmetic:

- `mean = mean_A + delta * (n_B / n)`
- `M2 = M2_A + M2_B + delta^2 * (n_A / n) * n_B`
- Descriptive variance = `M2 / n` for n > 0; sample variance estimate = `M2 / (n - 1)` for n > 1 (see Section 4 for the sampling assumptions).

The last term measures spread caused by the difference between the two block means. To see why, write each deviation from the joint mean as its deviation from its own block mean plus the shift of that block mean. The cross terms sum to zero, leaving both within-block sums of squares and the between-block term. The merge is the mean-based form of the pairwise update in [Chan, Golub and LeVeque (1983), equation 1.5b](https://math.pku.edu.cn/teachers/litj/notes/numer_anal/AmerStat_37_242_Chan_Variance.pdf#page=3).

| Block | Valid values (synthetic units) | n | Mean | M2 |
| --- | --- | ---: | ---: | ---: |
| A | 1 | 1 | 1 | 0 |
| B | 2, 3, 4 | 3 | 3 | 2 |
| A+B | 1, 2, 3, 4 | 4 | 2.5 | 5 |

Check by hand: delta=2, mean=1+2(3/4)=2.5, M2=0+2+4(1/4)3=5. The descriptive variance is 1.25; sample variance is 5/3. Simply averaging group variances loses between-block spread, and simply averaging group means produces 2 instead of 2.5. Even two flat blocks can have a nonzero combined variance.

**Boundary contract.** Empty blocks have count zero and no defined mean/variance; make merging one an identity, and return unavailable statistics for an empty result. A singleton has M2=0 but no n-1 sample variance. Reject nonfinite/out-of-range readings without altering the valid-data state, and count rejected/missing samples separately. Never merge overlapping blocks or already-merged copies. Specify the maximum count and numeric range before implementation; prevent count overflow and integer multiplication overflow before conversion, perform ratios in floating point, and check whether intermediate/final values are finite. Floating-point merges are not bitwise associative; compare to a centered two-pass reference with an explicit tolerance rather than assuming exact equality. Use a small ring and recompute from its contents for an initial rolling-variance implementation; cumulative summaries cannot recover expired individual values.

**Practice and observable checks.**
1. Trace the table, then swap A and B. Counts, mean and M2 should be unchanged in exact arithmetic.
2. Implement a three-field accumulator and a merge in Python, then C. Test empty, singleton, unequal blocks, two constant blocks with different means, negative values, and all possible split positions of a short sequence. Compare the merged summary against a centered two-pass reference from the original readings. Add 10^9 to every value in the table: the mean shifts, M2 remains 5. The naive floating-point sum-of-squares subtraction can lose the entire spread.
3. Deliberately omit the between-block term; ensure tests catch it. Explain why the fixed-memory summary is useful for acquisition logs, why it is not a rolling window, and why an observed spread is not automatically a sensor accuracy specification. On an MCU, measure execution time, numeric precision and memory separately before claiming a target budget.

## 10. Reproducible lab: from equations to tests

Run the original standard-library Python lab from the repository root:

```sh
python3 ESE_Core/examples/signals/math_dsp.py
```

[Source: math_dsp.py](ESE_Core/examples/signals/math_dsp.py). It implements small reference models, verifies calibration residual orthogonality, linear convolution, DFT/IDFT reconstruction, Parseval, sampling aliases, first-order IIR, a synthetic scalar temperature estimator, and one thermal discretization step. It rejects Python optimization mode because its educational assertions must execute. The synthetic fixed-seed example previously yielded measurement mean squared error 4.3949 and estimated mean squared error 0.2047 degrees C squared across 200 deliberately stationary noisy observations. This is evidence for one controlled synthetic model only; it does not imply performance in motion artifacts or changing real measurements.

| Step | Produce | Pass criterion |
| --- | --- | --- |
| Calibration | Reference pairs and residual table | Reproduce slope 2.5, intercept 5/6 and residual conditions |
| Convolution | Manual shift-and-add table | Output exactly [1,4,7,6] |
| DFT | Spectrum of controlled tone | Bin amplitude and inverse reconstruction as specified |
| Alias | Two sampled cosine sequences | Equal within floating-point tolerance |
| Temperature filter | Step and noisy constant sequences | Match analytic first values and report MSE |
| Numerical robustness | Invalid calibration and variance tests | Reject invalid input instead of silently returning a value |

After running the lab, write one of the routines independently in C or C++ using a bounded buffer and unit tests. Compare independent outputs, document the coordinate/time units, memory, and target assumptions. A small correct library with a preserved test report is a credible project milestone; copying the teaching implementation is not proof of independent work.

## 11. Practice problems with solutions

Try these before expanding the answers. The problems are original, not copied exam questions.

1. A sampler has Ts=4 ms. Find fs and the normalized angular frequency of 25 Hz.
2. A voltage trace alternates +3 V and -3 V equally. Find mean and RMS.
3. Rotate [2,-1] by +90 degrees in a right-handed active convention.
4. A calibration system has A=diag(1,0.01). Find the 2-norm condition number.
5. Fit a line to (0,4), (1,7), (2,10). What happens if all x values equal 1?
6. For [2,4,6,8], calculate mean and unbiased sample variance.
7. Independent zero-mean sensor errors have variances 1 and 9. For the estimator 0.75X+0.25Y, find error variance.
8. At prevalence 2%, a toy diagnostic has sensitivity 80%, false-positive probability 4%. Find P(damaged|flagged).
9. A thermal first-order model tau=4 s starts at zero for unit input. Find y(4), y(8), and whether Euler with Ts=9 s is stable.
10. Convolve [2,1] and [1,-1,2].
11. Compute the three initial step responses for y[n]=0.5 y[n-1]+0.5 x[n], zero initial state, x[n]=1.
12. At fs=200 Hz, N=400, find bin spacing and observation duration. Which bin is a 12 Hz tone?
13. A 130 Hz zero-phase cosine sampled at 200 Hz aliases to what frequency?
14. A 31-tap symmetric FIR at 250 Hz gives how much group delay?
15. A 30 Hz-bandwidth signal is decimated from 200 Hz to 50 Hz. What issue occurs?
16. Given previous m=20, P=3, Q=1, R=12, z=24, compute the scalar temperature-estimate update.
17. For J(w)=(w-5)^2, starting at 1 with learning rate 0.25, find two updates.
18. A binary classifier has TP=30, FP=10, TN=50, FN=10. Find precision, recall, specificity and accuracy.
19. Why does an overlapping-window train/test split from one recording risk leakage?
20. A FIR uses h=[-0.5,2,-0.5] with |input|<=200. Find a safe output magnitude bound and contrast it with DC gain.

<details>
<summary>Worked answers</summary>

1. fs=250 Hz; omega=2 pi*25/250=0.2 pi rad/sample.
2. Mean zero; RMS sqrt((9+9)/2)=3 V.
3. [1,2]; the norm remains sqrt(5).
4. 1/0.01=100; error along the second direction is amplified by the inverse.
5. y=4+3x; coincident x values make the slope unidentifiable.
6. Mean 5; squared deviations 9+1+1+9=20; sample variance 20/3.
7. 0.75^2*1+0.25^2*9=1.125, assuming independent errors.
8. (0.02*0.8)/(0.02*0.8+0.98*0.04)=0.016/0.0552≈0.2899.
9. 1-e^(-1)≈0.6321; 1-e^(-2)≈0.8647. Euler pole 1-9/4=-1.25, unstable.
10. [2,-1,3,2]; use shifted contributions [2,-2,4,0] and [0,1,-1,2].
11. 0.5, 0.75, 0.875.
12. 0.5 Hz, 2 s; k=24 (and mirrored negative index 376 for a real tone).
13. 70 Hz, since 130=200-70 and cosine is even.
14. (31-1)/(2*250)=0.06 s=60 ms.
15. New Nyquist is 25 Hz. The original 25–30 Hz part must be removed or will alias; if needed, choose a higher output rate.
16. P_prior=4, K=4/16=0.25, m=21, P=3.
17. w1=1-0.25*(-8)=3; w2=3-0.25*(-4)=4.
18. Precision=30/40=0.75, recall=30/40=0.75, specificity=50/60≈0.8333, accuracy=80/100=0.8.
19. Near-identical samples and recording-specific patterns appear on both sides; assess independent sessions/people for the actual generalization goal.
20. Sum of absolute coefficients is 3, so bound=600. DC gain is 1, which describes constant input only.

</details>

## 12. Further study from primary open-course material

The chapter's explanations, exercises and reference lab are independently written. For deeper theory, lectures and problem sets, use the following course materials:

- [MIT 18.06 Linear Algebra syllabus](https://ocw.mit.edu/courses/18-06-linear-algebra-spring-2010/pages/syllabus/) and [projection matrices and least squares](https://ocw.mit.edu/courses/18-06-linear-algebra-spring-2010/resources/lecture-16-projection-matrices-and-least-squares/): algebra, factorization, orthogonality and eigenmodes.
- [MIT 18.03 Differential Equations](https://ocw.mit.edu/courses/18-03-differential-equations-spring-2010/) and [Laplace transform for initial-value problems](https://ocw.mit.edu/courses/18-03sc-differential-equations-fall-2011/pages/unit-iii-fourier-series-and-laplace-transform/laplace-transform-solving-initial-value-problems/): model solutions and transform methods.
- [MIT 6.003 Signals and Systems lecture notes](https://ocw.mit.edu/courses/6-003-signals-and-systems-fall-2011/pages/lecture-notes/): convolution, Fourier representations, sampling and continuous/discrete transforms.
- [MIT 6.341 Discrete-Time Signal Processing lecture notes](https://ocw.mit.edu/courses/6-341-discrete-time-signal-processing-fall-2005/pages/lecture-notes/): graduate treatment of multirate processing, filter structures, DFT/FFT and time-frequency analysis. Study introductory material first.
- [Stanford EE363 Linear Dynamical Systems lecture list](https://ee363.stanford.edu/lectures.html): state-space methods, stability, stochastic models and Kalman estimation.

### Completion checklist

- [ ] Explain sampling rate, rad/sample and frequency bins with units.
- [ ] Solve and check a tiny linear system; distinguish calibration from frame rotation.
- [ ] Derive a two-parameter fit and inspect residuals.
- [ ] Distinguish bias, variance, covariance, standard error and confidence intervals.
- [ ] Derive a first-order step response, compare exact sampling and Euler.
- [ ] Compute a short convolution and DFT manually, then verify reference code.
- [ ] Explain aliasing, window gain, group delay and fixed-point bounds.
- [ ] Compute a scalar temperature estimate and state its assumptions.
- [ ] Demonstrate an independent implementation and describe synthetic versus real-data evidence.
