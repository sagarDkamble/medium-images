"""Train the IPL win predictor and save it as a file.

Settings come from environment variables, so the same
image can train any version on Kubernetes.
"""
import json
import os
import time
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import (
    brier_score_loss, log_loss, roc_auc_score)

VERSION = os.getenv("MODEL_VERSION", "v1")
RATE = float(os.getenv("LEARNING_RATE", "0.05"))
ROUNDS = int(os.getenv("MAX_ITER", "300"))
OUT = Path(os.getenv("OUTPUT_DIR", "model"))
DATA = Path(os.getenv("DATA_DIR", "data"))
STATE = ["runs_left", "balls_left", "wickets_left"]
RENAMED = {
    "Delhi Daredevils": "Delhi Capitals",
    "Kings XI Punjab": "Punjab Kings",
    "Royal Challengers Bangalore":
        "Royal Challengers Bengaluru",
    "Rising Pune Supergiants": "Rising Pune Supergiant",
}


def build_states():
    """Ball-by-ball chase states, as in the IPL series."""
    matches = pd.read_csv(DATA / "matches.csv")
    balls = pd.read_csv(DATA / "deliveries.csv")
    matches["year"] = pd.to_datetime(
        matches["date"]).dt.year
    matches["winner"] = matches["winner"].replace(RENAMED)
    balls["batting_team"] = (
        balls["batting_team"].replace(RENAMED))
    games = matches[
        matches["result"].isin(["runs", "wickets"])
        & matches["method"].isna()
        & (matches["target_overs"] == 20)]
    hurt = balls["dismissal_kind"] == "retired hurt"
    balls.loc[hurt, "is_wicket"] = 0
    illegal = balls["extras_type"].isin(
        ["wides", "noballs"])
    balls["legal"] = (~illegal).astype(int)

    s = balls[balls["match_id"].isin(games["id"])
              & (balls["inning"] == 2)].copy()
    s = s.sort_values(["match_id", "over", "ball"],
                      kind="stable")
    g = s.groupby("match_id")
    s["runs"] = g["total_runs"].cumsum()
    s["balls_done"] = g["legal"].cumsum()
    s["wickets"] = g["is_wicket"].cumsum()
    info = games.set_index("id")
    s["target"] = s["match_id"].map(info["target_runs"])
    s["year"] = s["match_id"].map(info["year"])
    winner = s["match_id"].map(info["winner"])
    s["won"] = (s["batting_team"] == winner).astype(int)
    s["runs_left"] = s["target"] - s["runs"]
    s["balls_left"] = 120 - s["balls_done"]
    s["wickets_left"] = 10 - s["wickets"]
    live = (s["runs_left"] > 0) & (s["balls_left"] > 0)
    live &= s["wickets_left"] > 0
    return s[live]


def make_model():
    return HistGradientBoostingClassifier(
        learning_rate=RATE, max_iter=ROUNDS,
        max_leaf_nodes=15, min_samples_leaf=200,
        monotonic_cst=[-1, 1, 1], random_state=42)


def main():
    start = time.time()
    df = build_states()
    print(f"Training {VERSION}: {len(df):,} chase states")

    # Check on the 2024 season, which the model never saw
    seen, test = df["year"] <= 2023, df["year"] == 2024
    check = make_model().fit(df.loc[seen, STATE],
                             df.loc[seen, "won"])
    y = df.loc[test, "won"]
    p = check.predict_proba(df.loc[test, STATE])[:, 1]
    metrics = {"test_log_loss": round(log_loss(y, p), 4),
               "test_brier": round(brier_score_loss(y, p), 4),
               "test_auc": round(roc_auc_score(y, p), 4)}
    print(json.dumps(metrics))

    # Final model on every season, saved as a file
    model = make_model().fit(df[STATE], df["won"])
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f"ipl_win_model_{VERSION}.joblib"
    joblib.dump({"model": model, "features": STATE,
                 "version": VERSION}, path)
    print(f"Saved {path} in {time.time() - start:.0f}s")

    if os.getenv("MLFLOW_TRACKING_URI"):
        import mlflow
        mlflow.set_experiment("ipl-win-predictor")
        with mlflow.start_run(run_name=f"train-{VERSION}"):
            mlflow.log_params({"version": VERSION,
                               "learning_rate": RATE,
                               "max_iter": ROUNDS})
            mlflow.log_metrics(metrics)
            mlflow.log_artifact(str(path))
        print("Logged the run to MLflow")


if __name__ == "__main__":
    main()
