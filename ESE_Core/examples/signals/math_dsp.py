"""Original synthetic examples for Applied Mathematics and DSP.
Run without -O. Standard library only; no hardware or acquired data.
"""
import cmath
import math
import random

def close(a, b, tol=1e-9):
    assert abs(a-b) <= tol, (a, b)

def convolution(x, h):
    if not x or not h:
        return []
    y = [0.0] * (len(x)+len(h)-1)
    for i, a in enumerate(x):
        for j, b in enumerate(h):
            y[i+j] += a*b
    return y

def dft(x):
    n = len(x)
    return [sum(v*cmath.exp(-2j*math.pi*k*i/n)
                for i, v in enumerate(x)) for k in range(n)]

def idft(X):
    n = len(X)
    return [sum(v*cmath.exp(2j*math.pi*k*i/n)
                for k, v in enumerate(X))/n for i in range(n)]

def fit_line(x, y):
    if len(x) != len(y) or len(x) < 2:
        raise ValueError("paired samples required")
    xm, ym = sum(x)/len(x), sum(y)/len(y)
    denominator = sum((v-xm)**2 for v in x)
    if denominator == 0:
        raise ValueError("no variation in calibration input")
    slope = sum((a-xm)*(b-ym) for a,b in zip(x,y))/denominator
    return ym-slope*xm, slope

def temperature_estimate(z, m, p, q, r):
    if min(p,q) < 0 or r <= 0:
        raise ValueError("invalid variances")
    prior_p = p + q
    k = prior_p / (prior_p+r)
    updated = m+k*(z-m)
    # Scalar Joseph covariance form; algebraically equal to (1-k)*prior_p.
    return updated, (1-k)**2*prior_p+k*k*r, k

def main():
    if not __debug__:
        raise RuntimeError("Run without -O")
    # Least squares: raw units -> reference temperature
    b,a = fit_line([0.,1.,2.], [1.,3.,6.])
    close(b, 5/6)
    close(a, 2.5)
    residuals = [y-(b+a*x) for x,y in zip([0,1,2],[1,3,6])]
    close(sum(residuals), 0)
    close(sum(x*r for x,r in enumerate(residuals)), 0)
    try:
        fit_line([1,1],[2,3])
    except ValueError:
        pass
    else:
        raise AssertionError("singular calibration accepted")
    assert convolution([1,2,3], [1,2]) == [1,4,7,6]
    assert convolution([], [1]) == []
    # Bin-centered sinusoid: 8 Hz at 64 Hz, N=64.
    n = 64
    signal = [2*math.cos(2*math.pi*8*i/n) for i in range(n)]
    X = dft(signal)
    close(abs(X[8]), 64)
    close(abs(X[56]), 64)
    close(sum(abs(v)**2 for v in signal),
          sum(abs(v)**2 for v in X)/n)
    for a,b in zip(signal, idft(X)):
        close(a,b)
    # 44 Hz sampled at 64 Hz aliases to 20 Hz for a zero-phase cosine.
    for i in range(n):
        close(math.cos(2*math.pi*44*i/64),
              math.cos(2*math.pi*20*i/64))
    # First-order low-pass: stable pole 0.8, first three values.
    y = 0
    for expected in [0.2,0.36,0.488]:
        y = 0.8*y+0.2
        close(y, expected)
    # Scalar temperature estimate with independent measurement noise.
    m,p,k = temperature_estimate(34,30,4,1,5)
    close(k,0.5)
    close(m,32)
    close(p,2.5)
    rng = random.Random(2026)
    estimates=[]; observations=[]
    m,p=30,4
    for _ in range(200):
        z=32+rng.gauss(0,2)
        m,p,k=temperature_estimate(z,m,p,0.05,4)
        assert 0 <= k <= 1 and p >= 0
        estimates.append(m); observations.append(z)
    mse=lambda values: sum((v-32)**2 for v in values)/len(values)
    assert mse(estimates)<mse(observations)
    # Thermal model exact sampled step and Euler approximation.
    tau,dt=2.,0.1
    exact=1-math.exp(-dt/tau)
    close(exact,0.048770575499286)
    assert abs(dt/tau-exact)<0.002
    assert abs(1-dt/tau)<1
    print("PASS: calibration, convolution, DFT/IDFT, Parseval, alias, IIR, temperature estimate, thermal step")
    print(f"Synthetic temperature MSE: observations={mse(observations):.4f}, estimates={mse(estimates):.4f}")

if __name__ == "__main__":
    main()
