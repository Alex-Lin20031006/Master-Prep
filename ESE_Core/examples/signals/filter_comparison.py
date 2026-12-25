import csv
import math
import random
import statistics

def rolling_mean(values, width):
    if width < 1:
        raise ValueError("width")
    return [sum(values[max(0, i-width+1):i+1]) /
            min(i+1, width) for i in range(len(values))]

def rolling_median(values, width):
    if width < 1:
        raise ValueError("width")
    return [statistics.median(values[max(0, i-width+1):i+1])
            for i in range(len(values))]

def one_pole(values, alpha):
    if not 0 < alpha <= 1:
        raise ValueError("alpha")
    if not values:
        return []
    y = values[0]
    result = [y]
    for x in values[1:]:
        y = alpha*x + (1-alpha)*y
        result.append(y)
    return result

def rmse(xs, ys):
    if len(xs) != len(ys) or not xs:
        raise ValueError("paired nonempty data required")
    return math.sqrt(sum((a-b)**2 for a,b in zip(xs,ys))/len(xs))

def first_crossing(values, start, threshold):
    return next((i-start for i in range(start, len(values))
                 if values[i] >= threshold), None)

if __name__ == "__main__":
    assert rolling_mean([8,12,15,9,11], 3)[2:] == [35/3,12,35/3]
    assert one_pole([0,1,1], 0.25) == [0,0.25,0.4375]
    assert rolling_median([1,99,1],3)[-1] == 1
    fs, step, n = 100, 200, 500
    rng = random.Random(2026)
    truth = [0.0 if i < step else 1.0 for i in range(n)]
    noisy = [x+rng.gauss(0,0.12) for x in truth]
    estimates = {
        "raw": noisy,
        "mean_11": rolling_mean(noisy,11),
        "median_11": rolling_median(noisy,11),
        "iir": one_pole(noisy,0.15)
    }
    steady = list(range(50,step-20))+list(range(step+50,n))
    for name, values in estimates.items():
        noise_error = rmse([values[i] for i in steady],
                           [truth[i] for i in steady])
        delay = first_crossing(values,step,0.5)
        delay_ms = None if delay is None else 1000*delay/fs
        print(name, "steady RMSE", round(noise_error,5),
              "first 0.5 crossing (ms)", delay_ms)
    with open("filter_comparison.csv","w",newline="") as f:
        w=csv.writer(f)
        w.writerow(["time_s","truth",*estimates])
        for i in range(n):
            w.writerow([i/fs,truth[i],*(v[i] for v in estimates.values())])
