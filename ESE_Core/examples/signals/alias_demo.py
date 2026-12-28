import cmath
import math

def tone(f, fs, count):
    return [math.cos(2 * math.pi * f * n / fs) for n in range(count)]

def dft_bin(samples, k):
    n = len(samples)
    return sum(x * cmath.exp(-2j * math.pi * k * i / n)
               for i, x in enumerate(samples))

def peak_positive(samples, fs):
    n = len(samples)
    k = max(range(1, n // 2 + 1),
            key=lambda i: abs(dft_bin(samples, i)))
    return k * fs / n

if __name__ == "__main__":
    fs, n = 100, 100
    high = tone(70, fs, n)
    low = tone(30, fs, n)
    error = max(abs(x-y) for x,y in zip(high, low))
    assert error < 1e-10
    peak = peak_positive(high, fs)
    assert peak == 30
    assert peak_positive(tone(65, fs, n), fs) == 35
    print(f"Maximum sample difference: {error:.3g}")
    print(f"Alias peaks: {peak:g} Hz and 35 Hz")
