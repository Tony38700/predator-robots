class Trace:
    def __init__(self):
        self.events = []
        self.steps = []
        self._t = 0
        self._order = 0

    def begin_step(self, t):
        self._t = t
        self._order = 0

    def event(self, robot, kind, src, dst):
        self.events.append((self._t, self._order, robot, kind, src[0], src[1], dst[0], dst[1]))
        self._order += 1

    def end_step(self, evals, evals_eq7, noise_deadlock, swarm_noise, team_eq6_zero):
        self.steps.append((self._t, evals, evals_eq7, noise_deadlock, int(swarm_noise), int(team_eq6_zero)))
