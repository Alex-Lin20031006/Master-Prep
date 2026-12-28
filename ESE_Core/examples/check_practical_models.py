"""Independent teaching-model calculations; no hardware or timing measurements."""
import math
import statistics

def check(name, actual, expected):
    if not math.isclose(actual, expected, rel_tol=1e-9, abs_tol=1e-9):
        raise ValueError(f"{name}: expected {expected}, got {actual}")
    print(f"PASS {name}: {actual:.6g}")

def rc_step(v, resistance, capacitance, seconds):
    return v * (1 - math.exp(-seconds / (resistance * capacitance)))

def average_current(phases, period_ms):
    if period_ms <= 0 or any(i < 0 or t < 0 for i, t in phases):
        raise ValueError("invalid period or phase")
    if not math.isclose(sum(t for _, t in phases), period_ms):
        raise ValueError("phases must fill the period")
    return sum(i*t for i, t in phases) / period_ms

def moving_average(samples, width):
    if not 1 <= width <= len(samples):
        raise ValueError("invalid width")
    return [statistics.mean(samples[i:i+width])
            for i in range(len(samples) - width + 1)]

def fixed_priority_response(c, blocking, higher, deadline):
    """Independent, preemptive single core; bounded blocking and no jitter."""
    if c <= 0 or blocking < 0 or deadline <= 0 or any(
        execution <= 0 or period <= 0 for execution, period in higher
    ):
        raise ValueError("invalid task parameters")
    r = c + blocking
    while r <= deadline:
        nxt = c + blocking + sum(math.ceil(r/t) * execution
                                 for execution, t in higher)
        if nxt == r:
            return r
        r = nxt
    return None

def main():
    check("RC one time constant [V]", rc_step(3.3, 10000, 1e-6, .01),
          2.08599784413424)
    check("I2C 45 clocks at 400 kHz [us]", 45 / 400000 * 1e6, 112.5)
    check("UART payload [bytes/s]", 115200 / 10, 11520)
    check("ideal ADC code-times-bin-width [V]", 2048 * 3.3 / 4096, 1.65)
    check("ideal ADC bin midpoint [V]", (2048 + 0.5) * 3.3 / 4096, 1.65040283203125)
    check("first full window mean", moving_average([8,12,15,9,11], 3)[0],
          35 / 3)
    check("last window mean", moving_average([8,12,15,9,11], 3)[-1],
          35 / 3)
    check("average current [mA]", average_current([(9,4),(3,6),(.012,990)],1000),
          .06588)
    check("ideal 120mAh lifetime [h]", 120 / .06588, 1821.4936247723135)
    check("fixed priority response [ms]", fixed_priority_response(2,1,[(1,5)],10),4)
    if fixed_priority_response(2,3,[(1,5)],4) is not None:
        raise ValueError("deadline miss should be reported")
    print("PASS deadline miss")
    check("DMA buffer fill [ms]", 32/200*1000, 160)
    check("8 stage cycles [us]", 8/50_000_000*1e6, .16)
    print("All model checks passed. These are calculated, not measured.")
if __name__ == "__main__":
    main()
