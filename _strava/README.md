# Strava dashboard pipeline

`.github/workflows/strava.yml` runs `update.py` every morning (and on demand from the
Actions tab). It pulls new activities from the Strava API, labels new runs with the
workout-type model in `model.json`, updates yearly best efforts, matches new races from
the race calendar page, validates the result, and commits `strava/data.json` only if
something changed. The push republishes the site on GitHub Pages.

- `model.json`: centers of the k-means model from
  [ml-run-workout-classification](https://github.com/caratliff/ml-run-workout-classification).
- `runs_history.csv`: per-run stats the model needs for its rolling 90- and 180-day baselines.

## One-time setup

1. Create an API application at <https://www.strava.com/settings/api>
   (Authorization Callback Domain: `localhost`).
2. In a browser, open (replace `CLIENT_ID`):
   `https://www.strava.com/oauth/authorize?client_id=CLIENT_ID&response_type=code&redirect_uri=http://localhost&approval_prompt=force&scope=activity:read_all`
   Approve, then copy the `code=` value from the address bar of the page it redirects to.
3. Exchange the code for a refresh token:
   ```
   curl -X POST https://www.strava.com/oauth/token \
     -d client_id=CLIENT_ID -d client_secret=CLIENT_SECRET \
     -d code=CODE -d grant_type=authorization_code
   ```
4. Add three repository secrets (Settings → Secrets and variables → Actions):
   `STRAVA_CLIENT_ID`, `STRAVA_CLIENT_SECRET`, `STRAVA_REFRESH_TOKEN`.
5. Actions tab → "Refresh Strava dashboard" → Run workflow.
