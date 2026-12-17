"""
clock_maths.py
computation of clock behaviours: tripod start, draw_tempos, step, gaps, pulls
no graphical rendering
"""
from hexwalker.legs.leg import FULL_CYCLE

#The canonical tripod start, legs 0-5 = L1, L2, L3, R1, R2, R3
#group A (L1, R2, L3) at 0, group B (L2, R1, R3) at 1/2 a lap
CLOCK_TRIPOD_START = (0.0, FULL_CYCLE/2, 0.0, FULL_CYCLE/2, 0.0, FULL_CYCLE/2) 

def draw_tempos(omega, spread, rng):
    eps_errors = rng.normal(0, spread, 6) #draw 6 random errors from a gaussian
    return tuple(omega * (1 + eps_errors)) #where 1 = the original omega 
#1 + error turns each "error" into a factor that the base tempo scales to

def step(phases, tempos):
    #in one tick: each phase grows by its own tempo
    return tuple((p + w) % FULL_CYCLE for p, w in zip(phases, tempos))
#zip walks through both phase and tempo list and gives me positional pairs
    