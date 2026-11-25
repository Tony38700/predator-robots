from .geometry import DIRS, DIAGONALS

ORTHOGONAL = ((0, -1), (1, 0), (0, 1), (-1, 0))


class World:
    def __init__(self, width, height, prey, predators, diag_rule="either"):
        self.width = width
        self.height = height
        self.diag_rule = diag_rule
        self.prey = tuple(prey)
        self.preds = [tuple(p) for p in predators]
        self.occupied = set(self.preds)
        self.occupied.add(self.prey)
        if len(self.occupied) != len(self.preds) + 1:
            raise ValueError("robots must start on distinct cells")

    def in_bounds(self, pos):
        return 0 <= pos[0] < self.width and 0 <= pos[1] < self.height

    def on_edge(self, pos):
        return (pos[0] in (0, self.width - 1)) or (pos[1] in (0, self.height - 1))

    def legal(self, pos, d):
        if d == (0, 0):
            return False
        tx, ty = pos[0] + d[0], pos[1] + d[1]
        if not (0 <= tx < self.width and 0 <= ty < self.height):
            return False
        occ = self.occupied
        if (tx, ty) in occ:
            return False
        if d in DIAGONALS:
            a = (pos[0] + d[0], pos[1]) in occ
            b = (pos[0], pos[1] + d[1]) in occ
            if self.diag_rule == "either":
                return not (a or b)
            return not (a and b)
        return True

    def legal_moves(self, pos):
        return [d for d in DIRS if self.legal(pos, d)]

    def move_prey(self, new_pos):
        self.occupied.discard(self.prey)
        self.prey = tuple(new_pos)
        self.occupied.add(self.prey)

    def move_predator(self, i, new_pos):
        self.occupied.discard(self.preds[i])
        self.preds[i] = tuple(new_pos)
        self.occupied.add(self.preds[i])

    def orthogonal_neighbours(self, pos):
        out = []
        for dx, dy in ORTHOGONAL:
            n = (pos[0] + dx, pos[1] + dy)
            if self.in_bounds(n):
                out.append(n)
        return out

    def captured(self):
        pred_set = set(self.preds)
        return all(n in pred_set for n in self.orthogonal_neighbours(self.prey))
