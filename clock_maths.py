"""
clock_maths.py
computation of clock behaviours: tripod start, neighbour_pairs, draw_tempos, step, gaps, pulls
no graphical rendering
"""

import numpy as np 
from hexwalker.interleg.topology import LEG_LABELS
from hexwalker.legs.leg import FULL_CYCLE

N_LEGS = len(LEG_LABELS)

#The canonical tripod start, legs 0-5 = L1, L2, L3, R1, R2, R3
#group A (L1, R2, L3) at 0, group B (L2, R1, R3) at 1/2 a lap
TRIPOD_START = np.array([0.0, np.pi, 0.0, np.pi, 0.0, np.pi])
NEIGHBOUR_PAIRS = np.array([[0, 1], [1, 2], [3, 4], [4, 5], #same side 
                          [0, 3], [1, 4], [2, 5]]) #across 

#neighbour matrix
A = np.zeros((N_LEGS, N_LEGS)) # inner pair = shape, outer pair is fn call parantheses 
A[NEIGHBOUR_PAIRS[:, 0], NEIGHBOUR_PAIRS[:, 1]] = 1
A[NEIGHBOUR_PAIRS[:, 1], NEIGHBOUR_PAIRS[:, 0]] = 1

def draw_tempos(omega: float, spread: float, rng: np.random.Generator) -> np.ndarray:
    """(6,): each clock's own tempo, grows with omega, tempos, noise is drawn from a gaussian once at the start""" 
    return omega * (1 + rng.normal(0, spread, N_LEGS))
    
def step(phases: np.ndarray, tempos: np.ndarray, clock_noise: float, rng: np.random.Generator) -> np.ndarray:
    """(6,) -> (6,): in one tick: each phase grows by its own tempo plus a wiener process""" 
    noisy_phase_draw = clock_noise * rng.normal(0, 1, N_LEGS) #(6, ), fresh draw each call
    return (phases + tempos + noisy_phase_draw) % FULL_CYCLE

def pair_gaps(phases: np.ndarray) -> np.ndarray:
    """(6,) -> (7,): for each neighbour pair, how far the to clock is ahead of the from-clock, uses wrapping
    so that the spring can denote the stretch or shrink (tautness)
    """
    from_phases = phases[NEIGHBOUR_PAIRS[:, 0]]
    to_phases = phases[NEIGHBOUR_PAIRS[:, 1]]
    plain_phase_gap = to_phases - from_phases #phij - phi_i
    return (plain_phase_gap + np.pi) % FULL_CYCLE - np.pi

if __name__ == "__main__":
    print (A.sum(axis=1)) #how many neighbours for each leg 
    print(A)
    

"""
[2. 3. 2. 2. 3. 2.]

neighbour matrix 
[[0. 1. 0. 1. 0. 0.]
 [1. 0. 1. 0. 1. 0.]
 [0. 1. 0. 0. 0. 1.]
 [1. 0. 0. 0. 1. 0.]
 [0. 1. 0. 1. 0. 1.]
 [0. 0. 1. 0. 1. 0.]]

"""