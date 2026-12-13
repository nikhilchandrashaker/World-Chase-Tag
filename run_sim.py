#!/usr/bin/env python3
"""Find and replay the best simulated escapes.
  python run_sim.py                               top 5 baseline runs
  python run_sim.py --profile domakov --gif       fitted profile, save best run as GIF
  python run_sim.py --match "Parkour59" "UGEN"    Elo win expectation"""
import argparse, csv, os
from engine import chase, highlight, DEFAULTS, OBSTACLES

HERE = os.path.dirname(os.path.abspath(__file__))

def fitted(key):
    if key == 'baseline': return DEFAULTS['evader_speed']
    with open(os.path.join(HERE, 'outputs', 'profile_fits.csv')) as f:
        for row in csv.DictReader(f):
            if key.lower() in row['profile'].lower(): return float(row['evader_speed'])
    raise SystemExit('unknown profile: use baseline, domakov or baldwin')

def best_runs(speed, n=2000, top=5):
    P = {**DEFAULTS, 'evader_speed': speed}
    wins = [r for r in (chase(s, evader_speed=speed) for s in range(1, n + 1)) if r['evaded']]
    return sorted(wins, key=lambda r: (-highlight(r, P), r['seed']))[:top]

def save_gif(seed, speed, path):
    import matplotlib; matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.animation import FuncAnimation, PillowWriter
    fr = chase(seed, record=True, evader_speed=speed)['frames'][::2]
    fig, ax = plt.subplots(figsize=(5, 5.3), facecolor='#0d1030')
    ax.set_facecolor('#10143a')
    ax.set(xlim=(0, 12), ylim=(0, 12), aspect='equal', xticks=[], yticks=[])
    for (x, y, r), col in zip(OBSTACLES, ['#8ce64b', '#ff4fa3', '#ffd23f', '#9b7bff', '#2ee6a6']):
        ax.add_patch(plt.Circle((x, y), r, fc=col + '48', ec=col, lw=2))
    for s in ax.spines.values(): s.set(color='#ffd23f', linewidth=3)
    c, = ax.plot([], [], 's', ms=13, color='#ff5d3b', label='Chaser')
    e, = ax.plot([], [], 'o', ms=13, color='#22d3ee', label='Evader')
    ax.legend(loc='upper center', bbox_to_anchor=(0.5, -0.01), ncol=2, frameon=False, labelcolor='white')
    def draw(i):
        c.set_data([fr[i][0]], [fr[i][1]]); e.set_data([fr[i][2]], [fr[i][3]])
        ax.set_title(f'Seed {seed}   {i * 0.1:4.1f} s', color='white'); return c, e
    FuncAnimation(fig, draw, frames=len(fr)).save(path, writer=PillowWriter(fps=10))
    plt.close(fig)

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--profile', default='baseline')
    ap.add_argument('--runs', type=int, default=2000)
    ap.add_argument('--top', type=int, default=5)
    ap.add_argument('--gif', action='store_true')
    ap.add_argument('--match', nargs=2, metavar=('TEAM_A', 'TEAM_B'))
    a = ap.parse_args()
    if a.match:
        with open(os.path.join(HERE, 'data', 'team_ratings.csv')) as f:
            elo = {r['team'].lower(): (r['team'], int(r['elo']), r['division']) for r in csv.DictReader(f)}
        try: A, B = (elo[t.lower()] for t in a.match)
        except KeyError as k: raise SystemExit(f'unknown team {k}; see data/team_ratings.csv')
        if A[2] != B[2]: raise SystemExit('teams are in different divisions')
        p = 1 / (1 + 10 ** ((B[1] - A[1]) / 400))
        print(f'{A[0]} ({A[1]}) {p:.0%}  vs  {1 - p:.0%} {B[0]} ({B[1]})')
        return
    speed = fitted(a.profile)
    runs = best_runs(speed, a.runs, a.top)
    print(f'Best {len(runs)} escapes of {a.runs} simulated chases ({a.profile}, evader_speed={speed})')
    for i, r in enumerate(runs, 1):
        print(f"{i}. seed {r['seed']:5d}  near misses {r['near']}  closest gap {r['closest']:.2f} m")
    if a.gif and runs:
        out = os.path.join(HERE, 'outputs', f'best_run_{a.profile}.gif')
        save_gif(runs[0]['seed'], speed, out); print('saved', out)

if __name__ == '__main__':
    main()
