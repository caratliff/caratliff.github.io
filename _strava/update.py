"""Refresh strava/data.json with new activities from the Strava API.

Run by .github/workflows/strava.yml. Needs three environment variables:
STRAVA_CLIENT_ID, STRAVA_CLIENT_SECRET and STRAVA_REFRESH_TOKEN.

What it does, incrementally (existing data is never rewritten):
  1. Pulls every activity since the newest one already in data.json.
  2. Labels each new run with its workout type, using the k-means centers
     in model.json from the ml-run-workout-classification project.
  3. Updates yearly best efforts (mile, 5K, 10K, half, marathon) from new runs.
  4. Matches new races on the race calendar page to the run that day closest
     to the race distance.
  5. Validates the result and writes it only if it passes.

    python _strava/update.py            # update in place
    python _strava/update.py --dry-run  # fetch and validate, write nothing
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "strava" / "data.json"
HISTORY = ROOT / "_strava" / "runs_history.csv"
MODEL = ROOT / "_strava" / "model.json"
CALENDAR = ROOT / "_pages" / "race-calendar.md"

API = "https://www.strava.com/api/v3"
M_PER_MI = 1609.344
FT_PER_M = 3.28084

GROUPS = {
    "Run": "Run", "TrailRun": "Run", "VirtualRun": "Run",
    "Ride": "Ride", "VirtualRide": "Ride", "EBikeRide": "Ride", "MountainBikeRide": "Ride", "GravelRide": "Ride",
    "Walk": "Walk", "Hike": "Walk",
    "Swim": "Swim",
    "WeightTraining": "Strength", "Workout": "Strength",
    "Yoga": "Yoga",
}
RUN_SPORTS = {"Run", "TrailRun"}
BEST = {"1 mile": "Mile", "5k": "5K", "10k": "10K", "Half-Marathon": "Half", "Marathon": "Marathon"}


# --------------------------------------------------------------------------- API
def token() -> str:
    body = urllib.parse.urlencode({
        "client_id": os.environ["STRAVA_CLIENT_ID"],
        "client_secret": os.environ["STRAVA_CLIENT_SECRET"],
        "refresh_token": os.environ["STRAVA_REFRESH_TOKEN"],
        "grant_type": "refresh_token",
    }).encode()
    with urllib.request.urlopen("https://www.strava.com/oauth/token", body, timeout=30) as r:
        out = json.load(r)
    if out.get("refresh_token") and out["refresh_token"] != os.environ["STRAVA_REFRESH_TOKEN"]:
        print("::warning::Strava issued a new refresh token; update the STRAVA_REFRESH_TOKEN secret.")
    return out["access_token"]


def get(path: str, tok: str, **params):
    url = f"{API}{path}?{urllib.parse.urlencode(params)}" if params else f"{API}{path}"
    req = urllib.request.Request(url, headers={"Authorization": f"Bearer {tok}"})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code == 429 and attempt < 2:  # rate limited: wait for the 15-minute window
                time.sleep(60 * (attempt + 1))
                continue
            raise


def fetch_new(tok: str, after: int) -> list[dict]:
    acts, page = [], 1
    while True:
        batch = get("/athlete/activities", tok, after=after, per_page=200, page=page)
        if not batch:
            return sorted(acts, key=lambda a: a["start_date"])
        acts += batch
        page += 1


# ------------------------------------------------------------- workout labeling
def run_features(h: pd.DataFrame) -> pd.DataFrame:
    """Same features as ml-run-workout-classification/src/features.py."""
    r = h[(h.dist >= 1500) & (h.moving >= 300)].copy()
    r["start"] = pd.to_datetime(r.start)
    r["dist_km"] = r.dist / 1000
    r["pace_min_km"] = (r.moving / 60) / r.dist_km
    r["speed_ratio"] = (r.max_speed / r.avg_speed).replace([np.inf], np.nan).clip(1, 4)
    r["effort_per_min"] = r.effort / (r.moving / 60)
    r = r[r.pace_min_km.between(3, 9)].sort_values("start").reset_index(drop=True)
    pace_med = r.set_index("start").pace_min_km.rolling("90D", min_periods=5).median().values
    r["rel_pace"] = (r.pace_min_km / pace_med).fillna(1.0)
    eff_med = r.set_index("start").effort_per_min.rolling("180D", min_periods=5).median().values
    r["rel_effort"] = np.log((r.effort_per_min + 0.05) / (eff_med + 0.05))
    r["log_dist_km"] = np.log(r.dist_km)
    return r


def label(r: pd.DataFrame, model: dict) -> pd.Series:
    F = model["features"]
    X = r[F].copy()
    for c in F:
        X[c] = X[c].fillna(X[c].median())
    Z = (X.to_numpy() - np.array(model["mean"])) / np.array(model["std"])
    names = list(model["centers"])
    C = np.array([model["centers"][n] for n in names])
    d = ((Z[:, None, :] - C[None]) ** 2).sum(-1)
    return pd.Series(np.array(names)[d.argmin(1)], index=r.id)


# ------------------------------------------------------------------- races
MONTHS = {m: i for i, m in enumerate(
    ["January", "February", "March", "April", "May", "June", "July",
     "August", "September", "October", "November", "December"], 1)}


def calendar_races() -> list[tuple[str, str]]:
    """Running-only races (no swim or bike emoji) from the race calendar page."""
    out, year = [], None
    for line in CALENDAR.read_text().splitlines():
        if m := re.match(r"##\s*(\d{4})", line):
            year = int(m.group(1))
        elif year and (m := re.match(r"-\s*([A-Z][a-z]+)\s+(\d+)[^:]*:\s*(.+)", line)):
            mon, day, rest = m.groups()
            if mon not in MONTHS or "🏊" in rest or "🚴" in rest:
                continue
            name = re.sub(r"[^\w\s.&'’,()-]", "", rest).strip()
            out.append((f"{year}-{MONTHS[mon]:02d}-{int(day):02d}", name))
    return out


def nominal_miles(name: str) -> float | None:
    n = name.lower()
    if "half" in n or "13.1" in n:
        return 13.11
    if "marathon" in n:
        return 26.22
    if m := re.search(r"(\d+(?:\.\d+)?)\s*k\b", n):
        return float(m.group(1)) / 1.609344
    if m := re.search(r"(\d+(?:\.\d+)?)\s*mile", n):
        return float(m.group(1))
    if "mile" in n:
        return 1.0
    return None


# ------------------------------------------------------------------- main
def validate(d: dict, before: dict) -> None:
    acts = d["activities"]
    ids = [a[-1] for a in acts]
    assert len(ids) == len(set(ids)), "duplicate activity ids"
    assert len(acts) >= len(before["activities"]), "activity count dropped"
    assert all(len(a) == len(d["fields"]) for a in acts), "row width mismatch"
    assert [a[0] for a in acts] == sorted(a[0] for a in acts), "activities out of order"
    assert all(a[3] >= 0 and a[4] >= 0 for a in acts), "negative distance or time"
    for b in d["best_efforts"]:
        assert b["s"] > 0 and b["t"] in BEST.values()


def from_mcp(a: dict) -> dict:
    """Normalize an activity from the Strava connector's list_activities output."""
    s = a.get("summary", {})
    return {"id": int(a["id"]), "sport_type": a["sport_type"], "start_date_local": a["start_local"],
            "distance": s.get("distance", 0), "moving_time": s.get("moving_time", 0),
            "total_elevation_gain": s.get("elevation_gain", 0), "average_speed": s.get("avg_speed"),
            "max_speed": s.get("max_speed"), "pr_count": s.get("pr_count", 0), "kudos_count": s.get("kudos_count", 0),
            "place": a.get("location_summary") or "", "effort": s.get("relative_effort")}


MCP_BEST = {"FastestMile": "Mile", "Fastest5k": "5K", "Fastest10k": "10K",
            "FastestHalfMarathon": "Half", "FastestMarathon": "Marathon"}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--validate-only", action="store_true", help="check data.json and exit (CI)")
    ap.add_argument("--activities", type=Path, help="JSON saved from the Strava connector's list_activities")
    ap.add_argument("--best-efforts", type=Path, help="JSON saved from get_athlete_best_efforts (by year)")
    args = ap.parse_args()

    before = json.loads(DATA.read_text())
    if args.validate_only:
        validate(before, before)
        print(f"data.json valid: {len(before['activities'])} activities, {len(before['races'])} races")
        return 0
    d = json.loads(json.dumps(before))
    model = json.loads(MODEL.read_text())
    hist = pd.read_csv(HISTORY)
    known = {a[-1] for a in d["activities"]}
    last = max(a[0] for a in d["activities"])
    best = {(b["t"], b["y"]): b for b in d["best_efforts"]}

    if args.activities:  # connector mode: no API keys needed
        raw = json.loads(args.activities.read_text())
        raw = raw.get("activities", raw) if isinstance(raw, dict) else raw
        new = [from_mcp(a) for a in raw]
        tok = None
    else:  # API mode
        after = int(dt.datetime.fromisoformat(last).timestamp()) - 2 * 86400
        tok = token()
        new = fetch_new(tok, after)
    new = sorted([a for a in new if int(a["id"]) not in known], key=lambda a: a["start_date_local"])
    print(f"{len(new)} new activities since {last}")

    rows = []
    for a in new:
        sport = a.get("sport_type") or a["type"]
        if tok and sport in RUN_SPORTS:
            detail = get(f"/activities/{a['id']}", tok)
            a["effort"] = detail.get("suffer_score")
            year = int(a["start_date_local"][:4])
            for e in detail.get("best_efforts") or []:
                t = BEST.get(e["name"])
                if t and ((t, year) not in best or e["elapsed_time"] < best[(t, year)]["s"]):
                    best[(t, year)] = {"t": t, "y": year, "s": e["elapsed_time"]}
        place = a.get("place") or ", ".join(x for x in [a.get("location_city"), a.get("location_state")] if x)
        rows.append([a["start_date_local"][:16], GROUPS.get(sport, "Other"), sport,
                     round(a["distance"] / M_PER_MI, 2), a["moving_time"],
                     round(a["total_elevation_gain"] * FT_PER_M), place, "",
                     a.get("pr_count", 0), a.get("kudos_count", 0), int(a["id"])])
        if sport in RUN_SPORTS:
            hist.loc[len(hist)] = [int(a["id"]), a["start_date_local"][:19], sport, a["distance"], a["moving_time"],
                                   a.get("average_speed"), a.get("max_speed"), a.get("effort")]

    if args.best_efforts:  # connector mode: Strava's own yearly bests are authoritative
        raw = json.loads(args.best_efforts.read_text())
        for e in raw.get("efforts", raw) if isinstance(raw, dict) else raw:
            t = MCP_BEST.get(e.get("best_effort_type"))
            if t and e.get("year") and e.get("value"):
                best[(t, int(e["year"]))] = {"t": t, "y": int(e["year"]), "s": int(e["value"])}

    # Label new runs (features need the full history for the rolling baselines).
    if rows:
        hist = hist.drop_duplicates("id").sort_values("start")
        labels = label(run_features(hist), model)
        for r in rows:
            r[7] = labels.get(r[-1], "") if r[2] in RUN_SPORTS else ""
        d["activities"] = sorted(d["activities"] + rows, key=lambda a: a[0])
    d["best_efforts"] = sorted(best.values(), key=lambda b: (b["t"], b["y"]))

    # Match races added to the calendar after the newest race already logged.
    today = dt.date.today().isoformat()
    last_race = max(r["date"] for r in d["races"])
    runs = [a for a in d["activities"] if a[2] in RUN_SPORTS]
    for date, name in calendar_races():
        if not (last_race < date <= today):
            continue
        same_day = [a for a in runs if a[0][:10] == date]
        target = nominal_miles(name)
        if not same_day:
            continue
        pick = min(same_day, key=lambda a: abs(a[3] - target)) if target else max(same_day, key=lambda a: a[3])
        if target and abs(pick[3] - target) > 0.2 * target:
            continue
        d["races"].append({"date": date, "name": name, "mi": pick[3], "moving": pick[4], "id": str(pick[-1])})
        print(f"race matched: {date} {name}")

    d["generated"] = today
    validate(d, before)
    changed = d["activities"] != before["activities"] or d["races"] != before["races"] \
        or d["best_efforts"] != before["best_efforts"]
    if args.dry_run or not changed:
        print("no changes written" if not changed else "dry run: valid, nothing written")
        return 0
    DATA.write_text(json.dumps(d, separators=(",", ":")))
    hist.to_csv(HISTORY, index=False)
    print(f"wrote {len(d['activities'])} activities, {len(d['races'])} races")
    return 0


if __name__ == "__main__":
    sys.exit(main())
