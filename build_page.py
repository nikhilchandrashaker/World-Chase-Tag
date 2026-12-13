"""Writes simulator.html from the template, using the same constants as engine.py."""
import csv, json, os
import engine
from run_sim import best_runs

os.chdir(os.path.dirname(os.path.abspath(__file__)))
profiles = [[('Baseline (WCT5 UK evasion rate)' if r['profile'] == 'baseline' else r['profile'] + ', fitted'), float(r['evader_speed'])]
            for r in csv.DictReader(open('outputs/profile_fits.csv'))]
teams = [[r['team'], int(r['elo'])] for r in csv.DictReader(open('data/team_ratings.csv')) if r['division'] == 'Open']
data = dict(P0=engine.DEFAULTS, OBS=engine.OBSTACLES, DIRS=engine.DIRS, profiles=profiles, teams=teams,
            EDRAG=engine.EVADER_DRAG, CDRAG=engine.CHASER_DRAG)
seed = best_runs(engine.DEFAULTS['evader_speed'], top=1)[0]['seed']
html = open('simulator_template.html').read().replace('__DATA__', json.dumps(data)).replace('__SEED__', str(seed))
open('simulator.html', 'w').write(html)
