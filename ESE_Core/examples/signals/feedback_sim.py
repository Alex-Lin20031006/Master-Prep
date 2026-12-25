import math

def clip(x, lo=0.0, hi=1.0):
    return max(lo, min(hi,x))

def simulate(dt, antiwindup):
    if not 0 < dt <= 0.1:
        raise ValueError("simulation step out of teaching range")
    tau, kp, ki = 0.8, 0.7, 0.9
    y = integral = 0.0
    rows = []
    for k in range(round(20/dt)):
        t = k*dt
        reference = 1.5 if t < 5.0 else 0.3
        error = reference-y
        candidate = integral + ki*dt*error
        raw = kp*error+candidate
        pushing_high = raw > 1 and error > 0
        pushing_low = raw < 0 and error < 0
        if not antiwindup or not (pushing_high or pushing_low):
            integral=candidate
        command=clip(kp*error+integral)
        rows.append((t,reference,y,command,integral))
        # Forward Euler for a software-only strictly first-order process.
        y += dt*(command-y)/tau
        if not (math.isfinite(y) and 0 <= y <= 1+1e-12):
            raise RuntimeError("plant state outside modeled bounds")
    return rows

def recovery_time(rows, tolerance=0.03):
    # First sampled time after the change when the rest of this finite
    # observed run remains within tolerance. Not an infinite-time proof.
    suffix_ok=True
    first=None
    for t,r,y,u,i in reversed(rows):
        if t < 5:
            break
        suffix_ok = suffix_ok and abs(y-r) <= tolerance
        if suffix_ok:
            first=t-5
    return first

if __name__ == "__main__":
    for dt in (0.02,0.01):
        base=simulate(dt,False)
        guarded=simulate(dt,True)
        print("dt",dt,
              "recovery without guard",recovery_time(base),
              "with guard",recovery_time(guarded))
        assert all(0 <= row[3] <= 1 for row in base+guarded)
        assert max(row[4] for row in guarded) < max(row[4] for row in base)
        a,b=recovery_time(base),recovery_time(guarded)
        assert a is not None and b is not None and b < a
