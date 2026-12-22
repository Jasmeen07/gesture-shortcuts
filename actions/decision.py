class DecisionFilter:
    """Fires once after a gesture is held, then waits for release and cooldown."""

    def __init__(self, hold=0.5, cooldown=1.0):
        self.hold, self.cooldown = hold, cooldown
        self.current, self.since, self.fired = "none", 0.0, False
        self.last_fire = float("-inf")

    def update(self, label, now):
        if label != self.current:
            self.current, self.since, self.fired = label, now, False
        ready = (label != "none" and not self.fired
                 and now - self.since >= self.hold
                 and now - self.last_fire >= self.cooldown)
        if ready:
            self.fired, self.last_fire = True, now
            return label
        return None
