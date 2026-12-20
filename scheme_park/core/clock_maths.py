"""
clock_maths.py
computation of clock behaviours: tripod start, neighbour_pairs, draw_tempos, step, gaps, pulls
no graphical rendering
"""

import numpy as np 
from hexwalker.interleg.topology import N_LEGS, N_PAIRS
from hexwalker.interleg import topology
from hexwalker.legs.leg import FULL_CYCLE
from dataclasses import dataclass

#group A (L1, R2, L3) at 0, group B (L2, R1, R3) at 1/2 a lap
NEIGHBOUR_PAIRS = np.array(topology.NEIGHBOUR_PAIRS) #(7, 2) Such that [:,0] indexing would work
A = np.zeros((N_LEGS, N_LEGS)) # inner pair = shape, outer pair is fn call parantheses 
A[NEIGHBOUR_PAIRS[:, 0], NEIGHBOUR_PAIRS[:, 1]] = 1
A[NEIGHBOUR_PAIRS[:, 1], NEIGHBOUR_PAIRS[:, 0]] = 1
TRIPOD_START = np.array([0.0, np.pi, 0.0, np.pi, 0.0, np.pi])
#The canonical tripod start, legs 0-5 = L1, L2, L3, R1, R2, R3

@dataclass(frozen=True)
class ClockParameters:
    """knobs for one run of six clocks, chosen before the start of a run, changes with every iter"""
    omega: float = 0.168 #base_tempo, rad per tick
    tempo_spread: float = 0.0 #how far each clock's speed is off, as a fraction of omega
    clock_noise: float = 0.0 #size of the shove drawn from a gaussian at each tick
    seed: int = 0 #makes random draws repeatable for saving

def draw_tempos(omega: float, spread: float, rng: np.random.Generator) -> np.ndarray:
    """(6,): each clock's own tempo, grows with omega, tempos, noise is drawn from a gaussian once at the start""" 
    return omega * (1 + rng.normal(0, spread, N_LEGS))
    
def step(phases: np.ndarray, tempos: np.ndarray, clock_noise: float, rng: np.random.Generator) -> np.ndarray:
    """(6,) -> (6,): in one tick: each phase grows by its own tempo plus a wiener process""" 
    noisy_phase_draw = clock_noise * rng.normal(0, 1, N_LEGS) #(6, ), fresh draw each call
    return (phases + tempos + noisy_phase_draw) % FULL_CYCLE

def how_far_ahead(angle: np.ndarray, reference: np.ndarray | float) -> np.ndarray:
    """the gap from reference to angle on the clock face, taking the shorter way round"""
    return(angle - reference + np.pi) % FULL_CYCLE - np.pi

def pair_gaps(phases: np.ndarray) -> np.ndarray:
    """(6,) -> (7,): for each neighbour pair, how far the to clock is ahead of the from-clock, uses wrapping
    so that the spring can denote the stretch or shrink (tautness)
    """
    from_phases = phases[NEIGHBOUR_PAIRS[:, 0]]
    to_phases = phases[NEIGHBOUR_PAIRS[:, 1]]
    return how_far_ahead(to_phases, from_phases)

def how_far_from_rest(gaps: np.ndarray) -> np.ndarray:
    """(7,) -> (7,): how far each gap is from half a lap, tripod - resting gap = 0 """
    return how_far_ahead(gaps, np.pi)

def slipped_springs(previous: np.ndarray, current: np.ndarray) -> np.ndarray:
    """(7,), (7,) -> (7,) True or False: which springs passed through the slip point (middle of the sine wave) since last frame"""
    flipped = np.sign(previous) != np.sign(current)
    both_far = (np.abs(previous) > np.pi / 2) & (np.abs(current) > np.pi / 2)
    return flipped & both_far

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