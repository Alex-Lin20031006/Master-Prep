from collections import deque

def model(arrivals, services, capacity):
    if capacity <= 0 or len(arrivals) != len(services):
        raise ValueError("invalid configuration")
    q = deque()
    offered = admitted = departed = dropped = 0
    history = []
    for t,(a,s) in enumerate(zip(arrivals,services)):
        if a < 0 or s < 0:
            raise ValueError("nonnegative rates required")
        for _ in range(min(s,len(q))):
            q.popleft()
            departed += 1
        for _ in range(a):
            offered += 1
            if len(q) < capacity:
                q.append(offered)
                admitted += 1
            else:
                dropped += 1
        assert 0 <= len(q) <= capacity
        assert offered == admitted + dropped
        assert admitted == departed + len(q)
        history.append((t,len(q),offered,departed,dropped))
    return history

if __name__ == "__main__":
    outage = model([10]*6+[10]*6, [0]*6+[30]*6,100)
    assert outage[5][1] == 60 and outage[5][4] == 0
    assert outage[-1][1] == 10 and outage[-1][4] == 0
    overload = model([120]*5,[100]*5,100)
    assert overload[-1][4] == 100
    tight = model([5,5,5],[0,0,10],8)
    assert tight[-1][1] == 5 and tight[-1][4] == 2
    print("PASS: capacity, outage, recovery and drop conservation")
    print("Outage/recovery trace:", outage)
