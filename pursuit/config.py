from dataclasses import dataclass


@dataclass(frozen=True)
class Config:
    width: int = 30
    height: int = 30
    max_steps: int = 1000
    prey_move_prob: float = 0.9

    pop_size: int = 20
    d_min: float = 1.0
    w: float = 1.0
    c1: float = 2.0
    c2: float = 2.0
    t_v: int = 9
    deadlock_still: int = 5
    swarm_still: int = 10
    vicinity_radius: int = 2

    uniformity_mode: str = "switch"

    expanse_norm: str = "l2"
    std_ddof: int = 0
    degenerate_edge: bool = True
    illegal_step: str = "stay"
    init_velocity: str = "zero"
    r_mode: str = "scalar"
    gbest_tie: str = "real"
    noise_radius: int = 1
    pbest_inherit: bool = False

    smart_blocked: str = "min_angle"
    diag_rule: str = "either"
    heading_count: str = "sector"
    heading_tie: str = "random"
    edge_rule: str = "on_edge"
    heading_in_bounds: bool = True
