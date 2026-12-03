# Strava dashboard pipeline

**Refresh (daily).** A scheduled Claude task pulls new activities and this year's best
efforts through the Strava connector, saves them as JSON, and runs:

```
python _strava/update.py --activities new.json --best-efforts best.json
```

`update.py` labels new runs with the workout-type model in `model.json`, updates yearly
best efforts, matches new races from the race calendar page, validates the result, and
writes `strava/data.json` only if something changed. The task then commits and pushes,
which republishes the site on GitHub Pages.

**CI.** `.github/workflows/strava.yml` runs on every push that touches the dashboard: it
validates `data.json` (unique ids, ordering, row shape, sane values) and checks that the
model still reproduces the existing workout labels.

- `model.json`: centers of the k-means model from
  [ml-run-workout-classification](https://github.com/caratliff/ml-run-workout-classification).
  A run gets the label of the nearest center (this reproduces all 736 original labels).
- `runs_history.csv`: per-run stats the model needs for its rolling 90- and 180-day baselines.

`update.py` can also call the Strava API directly (no `--activities` flag) if
`STRAVA_CLIENT_ID`, `STRAVA_CLIENT_SECRET` and `STRAVA_REFRESH_TOKEN` are set.
