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
    coupling: float = 0.0 #K, how strongly neighbouring clocks pull on each other, rad per tick
    a2: float = 0.0 #weight of the second harmonic
    a3: float = 0.0 #weight of the third harmonic

def draw_tempos(omega: float, spread: float, rng: np.random.Generator) -> np.ndarray:
    """(6,): each clock's own tempo, grows with omega, tempos, noise is drawn from a gaussian once at the start""" 
    return omega * (1 + rng.normal(0, spread, N_LEGS))

def harmonic_parts(gaps: np.ndarray, a2: float, a3: float) -> np.ndarray:
    """(n,) -> (3, n): the three waves inside the pull, one per row"""
    return np.array([np.sin(gaps), a2 * np.sin(2 * gaps), a3 * np.sin(3 * gaps)])

def pull_shape(gaps: np.ndarray, a2: float, a3: float) -> np.ndarray:
    """H(gap), pull for each gap before being scaled by the coupling""" 
    return harmonic_parts(gaps, a2, a3).sum(axis=0)

def clock_pulls(phases: np.ndarray, parameters: ClockParameters) -> np.ndarray:
    """(6,) -> (6,): the summed pull on each clock from its neighbours, rad per tick"""
    gaps = phases[None, :] - phases[:, None] #(6, 6): row i holds every gap seen by clock i
    pulls = A * pull_shape(gaps, parameters.a2, parameters.a3) # A keeps only the neighbours
    return parameters.coupling * pulls.sum(axis=1) # add along each row

def step(phases: np.ndarray, tempos: np.ndarray, clock_noise: float, rng: np.random.Generator) -> np.ndarray:
    """(6,) -> (6,): in one tick: each phase grows by its own tempo plus a wiener process""" 
    noisy_phase_draw = clock_noise * rng.normal(0, 1, N_LEGS) #(6, ), fresh draw each call
    return (phases + tempos + noisy_phase_draw) % FULL_CYCLE

def run_clock(parameters: ClockParameters, start: np.ndarray, n_ticks: int) -> np.ndarray:
    """(6,) -> (n_ticks, 6): the phases of all six clocks at every tick"""
    rng = np.random.default_rng(parameters.seed)
    tempos = draw_tempos(parameters.omega, parameters.tempo_spread, rng)
    history = [start]
    for _ in range(n_ticks - 1):
        newest = history[-1] #newest row
        pulls = clock_pulls(newest, parameters) #how hard is a given clock pulled by its neighbours
        next_phases = step(newest, tempos + pulls, parameters.clock_noise, rng)
        history.append(next_phases)
    return np.array(history) # list -> (n_ticks, 6)

def offsets_from_perfect_clock(parameters: ClockParameters, n_ticks: int) -> np.ndarray:
    """-> (n_ticks, 6): how far each clock is ahead (+) or behind (-) a perfect clock at every tick, in rad"""
    rng = np.random.default_rng(parameters.seed)
    tempos = draw_tempos(parameters.omega, parameters.tempo_spread, rng)
    history = [TRIPOD_START]
    for _ in range(n_ticks - 1):
        history.append(step(history[-1], tempos, parameters.clock_noise, rng))
    travelled = np.unwrap(np.array(history), axis=0) - TRIPOD_START #unwrap: keep counting past a full lap
    perfect = parameters.omega * np.arange(n_ticks) #where a perfect clock would be
    return travelled - perfect[:, None]

def how_far_ahead(angle: np.ndarray, reference: np.ndarray | float) -> np.ndarray:
    """the gap from reference to angle on the clock face, taking the shorter way round"""
    return(angle - reference + np.pi) % FULL_CYCLE - np.pi

def gaps_to_L1(history: np.ndarray) -> np.ndarray:
    """(n_ticks, 6) -> (n_ticks, 6): how far each leg is ahead of L1 (reference) """
    L1 = history[:, :1] #(n_ticks, 1)
    gaps = (history - L1) % FULL_CYCLE #(n_ticks, 6)
    return np.unwrap(gaps, axis=0) 

def km_daido_order_parameter(phases: np.ndarray, n_groups: int) -> float:
    """(6,) -> 0 to 1: coherence in clock, ie the formation of evenly spaced groups 2=tripod"""
    #turn each bead in phase circle n_groups times 
    turned = n_groups * phases #(6,)
    x = np.sin(turned).mean()
    y = np.cos(turned).mean()
    return np.hypot(x,y) #distance from centroid

def daido_mean_field_vector(phases: np.ndarray, n_groups: int) -> float:
    """(6,) -> rad: where a group sits on the circle""" 
    turned = n_groups * phases #(6,)
    x = np.sin(turned).mean() # how far to the right the average bead is
    y = np.cos(turned).mean() # how far up it is
    return np.arctan2(x, y) / n_groups #arctan turns coordinate back into theta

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