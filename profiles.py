"""Athlete profiles: ONE parameter (evader_speed) is fitted so the simulated evasion
rate matches a documented one. It is a fitting knob, not a measured running speed."""
from engine import chase

def rate(speed, n=1000):
    rs = [chase(s, evader_speed=speed) for s in range(10001, 10001 + n)]
    return sum(r['evaded'] for r in rs) / n, sum(r['time'] for r in rs) / n

def fit(target):
    grid = [3.6 + 0.05 * i for i in range(33)]          # 3.60 .. 5.20 m/s
    return round(min(grid, key=lambda v: abs(rate(v, 600)[0] - target)), 2)

# name: (documented evasion rate, documented avg evasion time in s, source note)
TARGETS = {
    'Dimitry Domakov (Antwerp 2023)': (0.75, '>18', 'WCT event recap'),
    'Amy Baldwin (ranked chases)': (14 / 44, '15.1', 'WCT athlete profile snapshot'),
}
