class Rules:
    def __init__(self, prep):
        self.prep = prep

    def preparing(self, t):
        return t < self.prep

    def rewards(self, names, preparing, sight):
        score = 0 if preparing else (1 if sight else -1)
        return {a: score if a[0] == "s" else -score for a in names}

    def interact(self, state, u):
        state.held = [-1] * 4
        for i in range(4):
            if not state.near[i]:
                continue
            j = min(state.near[i])[1]
            team = 1 if i < 2 else -1
            if u[i, 4] > 0.5 and state.lock[j] == 0 and j not in state.held:
                state.lock[j] = team
            elif u[i, 4] < -0.5 and state.lock[j] == team:
                state.lock[j] = 0
            if u[i, 3] > 0.5 and not state.lock[j] and j not in state.held:
                state.held[i] = j
