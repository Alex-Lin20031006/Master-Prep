from collections import deque

CAP=2
EVENTS=(("push","A"),("push","B"),("pop",None),("reset",None))
# state = (slots tuple, read index, valid count)
initial=((None,None),0,0)

def impl_step(state,event,bug=False):
    slots,rd,count=state
    op,value=event
    if op == "reset":
        return initial, ("reset",None)
    if op == "push":
        if count == CAP:
            return state, ("reject",None)
        wr=(rd+count)%CAP
        slots=list(slots)
        slots[wr]=value
        return (tuple(slots),rd,count+1),("accept",None)
    if count == 0:
        return state,("empty",None)
    data=slots[rd]
    # Deliberate negative control: fail to advance when popping.
    new_rd=rd if bug else (rd+1)%CAP
    return (slots,new_rd,count-1),("data",data)

def spec_step(q,event):
    op,value=event
    if op == "reset":
        return (),("reset",None)
    if op == "push":
        return (q,("reject",None)) if len(q)==CAP else (q+(value,),("accept",None))
    return (q[1:],("data",q[0])) if q else (q,("empty",None))

def search(bug):
    frontier=deque([(initial,(),[])])
    seen={(initial,())}
    transitions=0
    while frontier:
        impl,ref,path=frontier.popleft()
        for ev in EVENTS:
            a,oa=impl_step(impl,ev,bug)
            b,ob=spec_step(ref,ev)
            transitions+=1
            slots,rd,count=a
            active=tuple(slots[(rd+i)%CAP] for i in range(count))
            if oa!=ob or not 0<=count<=CAP or active!=b:
                return len(seen),transitions,path+[ev]
            if (a,b) not in seen:
                seen.add((a,b))
                frontier.append((a,b,path+[ev]))
    return len(seen),transitions,None

if __name__ == "__main__":
    n,c,trace=search(False)
    assert trace is None
    print(f"PASS: {n} reachable state pairs, {c} transitions")
    n,c,trace=search(True)
    assert trace is not None
    print("Counterexample for missing pointer advance:",trace)
