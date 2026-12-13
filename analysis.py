#!/usr/bin/env python3
"""Fits the profiles and writes every table and chart in outputs/."""
import csv, os
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from engine import chase, DEFAULTS
from profiles import TARGETS, fit, rate

os.chdir(os.path.dirname(os.path.abspath(__file__)))
os.makedirs('outputs', exist_ok=True)
BLUE, ORANGE = '#2a78d6', '#eb6834'
plt.rcParams.update({'axes.spines.top': False, 'axes.spines.right': False, 'font.size': 10, 'savefig.dpi': 160})

def save(name):
    plt.tight_layout(); plt.savefig(f'outputs/{name}.png'); plt.close()

# 1. profile fits. Evasion rate is fitted; evasion time is NOT, so it works as a check
with open('data/wct5uk_matches.csv') as f:
    m = list(csv.DictReader(f))
target = sum(int(r['evasions_a']) + int(r['evasions_b']) for r in m) / (16 * len(m))   # assumes 16 chases a match
v = fit(target); base = rate(v)
rows = [['baseline', v, round(target, 3), round(base[0], 3), '13.2 (WCT USA 2020)', round(base[1], 1)]]
for name, (target, t_doc, _) in TARGETS.items():
    v = fit(target); e, t = rate(v)
    rows.append([name, v, round(target, 3), round(e, 3), t_doc, round(t, 1)])
with open('outputs/profile_fits.csv', 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['profile', 'evader_speed', 'documented_evasion', 'sim_evasion', 'documented_avg_time_s', 'sim_avg_time_s'])
    w.writerows(rows)

# 2. survival curve: share of chases still alive at each second
ts = [i * 0.25 for i in range(81)]
plt.figure(figsize=(7, 4))
for (name, speed, *_), col, ls in zip(rows, [BLUE, ORANGE, '#1baf7a'], ['-', '--', ':']):
    rs = [chase(s, evader_speed=speed) for s in range(1, 2001)]
    plt.plot(ts, [sum(r['evaded'] or r['time'] > t for r in rs) / len(rs) for t in ts],
             color=col, ls=ls, lw=2, label=name)
plt.xlabel('Seconds into the chase'); plt.ylabel('Share of evaders not yet tagged')
plt.ylim(0, 1.02); plt.legend(frameon=False); plt.title('Simulated survival curve'); save('survival_curve')

# 3. sensitivity: evasion rate by the two top speeds
cs, es = [3.0, 3.2, 3.4, 3.6, 3.8], [3.6, 3.8, 4.0, 4.2, 4.4, 4.6]
grid = [[sum(chase(s, chaser_speed=c, evader_speed=e)['evaded'] for s in range(1, 301)) / 300 for e in es] for c in cs]
plt.figure(figsize=(6.5, 4.2))
plt.imshow(grid, cmap='Blues', vmin=0, vmax=1, origin='lower', aspect='auto')
for i in range(len(cs)):
    for j in range(len(es)):
        plt.text(j, i, f'{grid[i][j]:.0%}', ha='center', va='center', color='white' if grid[i][j] > .55 else 'black')
plt.xticks(range(len(es)), es); plt.yticks(range(len(cs)), cs)
plt.xlabel('Evader top speed (m/s)'); plt.ylabel('Chaser top speed (m/s)')
plt.title('Simulated evasion rate'); save('speed_sensitivity')

# 4. real data: team Elo
with open('data/team_ratings.csv') as f:
    top = [r for r in csv.DictReader(f) if r['division'] == 'Open'][:12][::-1]
plt.figure(figsize=(7, 4.6))
bars = plt.barh([r['team'] for r in top], [int(r['elo']) - 900 for r in top], left=900, color=BLUE, height=.7)
plt.bar_label(bars, labels=[r['elo'] for r in top], padding=3)
plt.xlim(900, 1480); plt.xlabel('Elo (new teams start at 900)')
plt.title('Open division top 12, as of 7 Dec 2026'); save('team_elo')
for r in rows: print(r)
assert abs(rows[0][1] - DEFAULTS['evader_speed']) < 1e-9, 'set evader_speed in engine.py to the fitted baseline'
