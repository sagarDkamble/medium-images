"""Serve the IPL win predictor as a web API."""
import os
import socket

import joblib
import pandas as pd
from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel, Field, model_validator

MODEL_PATH = os.getenv("MODEL_PATH",
                       "model/ipl_win_model.joblib")
API_KEY = os.getenv("API_KEY")
POD = socket.gethostname()

bundle = joblib.load(MODEL_PATH)
MODEL = bundle["model"]
FEATURES = bundle["features"]
VERSION = bundle["version"]


class MatchState(BaseModel):
    """The chase right now. Ranges are checked for us."""
    target: int = Field(ge=1, le=400)
    runs: int = Field(ge=0)
    balls_bowled: int = Field(ge=0, le=119)
    wickets: int = Field(ge=0, le=9)

    @model_validator(mode="after")
    def chase_still_on(self):
        if self.runs >= self.target:
            raise ValueError("runs must be below target")
        return self


app = FastAPI(title="IPL Win Predictor",
              version=VERSION)


@app.get("/health")
def health():
    return {"status": "ok", "model_version": VERSION,
            "pod": POD}


@app.post("/predict")
def predict(state: MatchState,
            x_api_key: str | None = Header(None)):
    if API_KEY and x_api_key != API_KEY:
        raise HTTPException(401, "Missing or wrong API key")
    runs_left = state.target - state.runs
    balls_left = 120 - state.balls_bowled
    row = pd.DataFrame([{
        "runs_left": runs_left,
        "balls_left": balls_left,
        "wickets_left": 10 - state.wickets,
    }])[FEATURES]
    chance = float(MODEL.predict_proba(row)[0, 1])
    return {
        "chasing_team_win_pct": round(100 * chance, 1),
        "required_rate": round(6 * runs_left
                               / balls_left, 2),
        "model_version": VERSION,
        "pod": POD,
    }
