# Chase tag lab: World Chase Tag analytics and best-run simulator

A chase is 20 seconds: one chaser, one evader, a 12 m x 12 m obstacle arena (the Quad). Survive untagged and your team scores. A match is 16 chases.

This project simulates thousands of chases, picks out the best escapes, replays them, and sets them next to published World Chase Tag results. It is unofficial, and **every simulated run is model output, not real footage or tracking data**.

## Run it

**No install:** open `simulator.html` in a browser. Pick a profile, adjust speeds, press **Find best runs**, then click any run to replay it.

**Python 3.9+:**

```bash
pip install -r requirements.txt
python run_sim.py                               # top 5 baseline escapes
python run_sim.py --profile domakov --gif       # fitted profile + animated GIF
python run_sim.py --match "Parkour59" "UGEN"    # Elo win expectation
python analysis.py                              # rebuild charts and fits (about 6 min)
python build_page.py                            # rebuild simulator.html
```

## What "best run" means

Only escapes count. They are ranked by number of near misses (separate times the chaser got within 1.0 m), then by how small the closest gap was. It rewards drama, not distance kept.

## Model

- 2D, 0.05 s steps, five circular obstacles in a generic layout (not the official Quad).
- The evader picks among 16 headings every 0.15 s, preferring distance from the chaser, a blocked sight line and open space.
- The chaser pursues with a slight lead. Obstacles slow the chaser (50% speed) more than the evader (85%), a stand-in for route knowledge.
- A tag needs the gap under 0.65 m; an obstacle in between can block it.
- Every chase is seeded, so a chase number always replays the same way (Python and the browser agree).

## Calibration and checks

Only `evader_speed` is fitted, to an evasion rate. Average chase time is **not** fitted, so it works as a check. The speeds are fitting knobs, not measured running speeds.

| Profile | Evasion rate: published / model | Avg time: published / model |
|---|---|---|
| Baseline | 26.6% (34 of 128, WCT5 UK) / 26.1% | 13.2 s (USA 2020, different event) / 10.2 s |
| Dimitry Domakov, Antwerp 2023 | 75% / 73.9% | over 18 s / 16.6 s |
| Amy Baldwin, ranked chases | 31.8% / 33.0% | 15.1 s / 11.4 s |

The WCT5 UK rate assumes all eight listed matches ran the standard 16 chases; the event page doesn't say.

**Read the misses.** The model tags too early. Its survival curve has almost no tags before 5 s and a large cluster around 5.5 to 7 s, because both athletes start at opposite corners and behave the same way each opening. Real chases can end in under 5 s. Trust the replays as illustrations and the comparisons between settings as directional. Don't use the model to predict a real chase.

## Outputs

| File | What it shows |
|---|---|
| `outputs/survival_curve.png` | Share of evaders still free at each second (simulated) |
| `outputs/speed_sensitivity.png` | Evasion rate across chaser and evader speeds (simulated) |
| `outputs/team_elo.png` | Open division top 12 (published ratings) |
| `outputs/profile_fits.csv` | Fitted speeds and checks |
| `outputs/best_run_baseline.gif` | Top baseline escape |

## Data

Hand-entered from public pages, retrieved 13 Dec 2026. Each row carries its source.

- `data/team_ratings.csv`: WCT Elo, both divisions, updated 7 Dec 2026
- `data/wct5uk_matches.csv`: WCT5 UK knockout scores
- `data/documented_marks.csv`: published athlete marks
- `data/world_champions.csv`: listed champions (a partial history)

Sources: [rulebook](https://www.worldchasetag.com/the-rulebook), [leaderboard](https://www.worldchasetag.com/leaderboard), [athletes](https://www.worldchasetag.com/chasers), [WCT5 UK](https://www.worldchasetag.com/events/wct5uk), [Antwerp recap](https://www.worldchasetag.com/news/antwerpen-chase-off), [WCT7 recap](https://www.worldchasetag.com/news/wct7-worlds-recap-morocco-and-france-on-top-of-the-world), [USA 2020 cards](https://wct.webflow.io/tradingcards), [Wikipedia](https://en.wikipedia.org/wiki/World_Chase_Tag).

The match predictor uses the published Elo expectation, `1 / (1 + 10^((opponent - you) / 400))`. I have not backtested it.

## Next steps

1. Log real chases from WCT videos (time, outcome, obstacle of tag) and fit the tag-time distribution.
2. Randomize start behavior to fix the early-tag cluster.
3. Backtest Elo on past match results.

World Chase Tag and the Quad are trademarks of World Chase Tag. This project is not affiliated with them.
