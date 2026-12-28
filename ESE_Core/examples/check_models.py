"""Independent arithmetic checks for original ESE teaching examples.
No RTOS, network, RTL, analog, or hardware simulation is claimed.
Run from any working directory: python3 path/to/check_models.py
"""
from math import ceil, isclose, sqrt
from fractions import Fraction as F

def response_times(tasks):
    """Return response times (or None for a miss), in descending priority.

    Model: one preemptive CPU, independent tasks, 0 < D <= T,
    no jitter, blocking, or overhead. All times are integer ticks.
    """
    answers = []
    for i, (c, t, d) in enumerate(tasks):
        r = c
        for _ in range(10000):
            nr = c + sum(ceil(F(r, tj)) * cj for cj, tj, _ in tasks[:i])
            if nr > d:
                answers.append(None)
                break
            if nr == r:
                answers.append(r)
                break
            r = nr
        else:
            raise AssertionError('no convergence')
    return answers

def require(condition, description):
    """Check conditions even when Python is invoked with -O."""
    if not condition:
        raise AssertionError(description)


def check():
    require(100 + 8 + 3 + 2 + 1 == 114, "100 + 8 + 3 + 2 + 1 == 114")
    require(((0xFFFF & ~(7 << 4)) | (5 << 4)) == 0xFFDF, "((0xFFFF & ~(7 << 4)) | (5 << 4)) == 0xFFDF")
    require(32 - (8 + 3*2 + 6 + 4) == 8, "32 - (8 + 3*2 + 6 + 4) == 8")
    require(isclose(40*10/115200*1000, 3.4722222222222223), "isclose(40*10/115200*1000, 3.4722222222222223)")
    require(48_000_000 // ((47+1)*(999+1)) == 1000, "48_000_000 // ((47+1)*(999+1)) == 1000")
    require(sum((F(1,4), F(1,5), F(2,10))) == F(65,100), "sum((F(1,4), F(1,5), F(2,10))) == F(65,100)")
    require(response_times([(1,4,4),(1,5,5),(2,10,10)]) == [1,2,4], "response_times([(1,4,4),(1,5,5),(2,10,10)]) == [1,2,4]")
    require(response_times([(1,2,2),(2,4,4)]) == [1,4], "response_times([(1,2,2),(2,4,4)]) == [1,4]")
    require(response_times([(1,5,5),(2,10,10)]) == [1,3], "response_times([(1,5,5),(2,10,10)]) == [1,3]")
    require(response_times([(3,4,4),(3,5,5)]) == [3,None], "response_times([(3,4,4),(3,5,5)]) == [3,None]")
    require(int.from_bytes(bytes([0xE6,0x09]),'little',signed=True)==2534, "int.from_bytes(bytes([0xE6,0x09]),'little',signed=True)==2534")
    require(int.from_bytes(bytes([0x0C,0xFE]),'little',signed=True)==-500, "int.from_bytes(bytes([0x0C,0xFE]),'little',signed=True)==-500")
    require(120*86400 == 10_368_000, "120*86400 == 10_368_000")
    avg = 5*.010 + 8*.005 + 15*.004 + .010*.981
    require(isclose(avg,.15981), "isclose(avg,.15981)")
    require(isclose(700/avg/24,182.50839538535343), "isclose(700/avg/24,182.50839538535343)")
    require(isclose(20e-6/.0009,.022222222222222223), "isclose(20e-6/.0009,.022222222222222223)")
    require(isclose(100*(.3+.02),32), "isclose(100*(.3+.02),32)")
    require(isclose(10*.3+100*.02,5), "isclose(10*.3+100*.02,5)")
    require(isclose(.02*.002/.1,400e-6), "isclose(.02*.002/.1,400e-6)")
    require(isclose((5-3.3)*.1*60,10.2), "isclose((5-3.3)*.1*60,10.2)")
    require(isclose((1600-100)/30,50), "isclose((1600-100)/30,50)")
    require(isclose(3.3/4096*1000,.8056640625), "isclose(3.3/4096*1000,.8056640625)")
    require(isclose((256/1024)/.05*60,300), "isclose((256/1024)/.05*60,300)")
    require(isclose(.01/(1*.1+.01*.01),.0999000999000999), "isclose(.01/(1*.1+.01*.01),.0999000999000999)")
    require(sqrt(.2**2+.3**2) > .3, "sqrt(.2**2+.3**2) > .3")
    require(8*4095 == 32760 and (8*4095).bit_length()==15, "8*4095 == 32760 and (8*4095).bit_length()==15")
    require(384*(-64) == -24576, "384*(-64) == -24576")
    # Exhaustive saturating-adder reference comparison to carry-based identity.
    for a in range(256):
        for b in range(256):
            wide = a+b
            carry_impl = 255 if wide & 256 else wide & 255
            require(carry_impl == min(a+b,255), f'saturating add failed for {a}, {b}')
    print('PASS: ESE arithmetic, RTA pass/fail cases, 65536 adder inputs')

if __name__ == '__main__':
    check()
