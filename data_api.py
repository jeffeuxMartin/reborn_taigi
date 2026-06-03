from __future__ import annotations

from datetime import datetime
from pathlib import Path

import pandas as pd
from fastapi import FastAPI
from pydantic import BaseModel


OUT_PATH = Path("data/minimal_results.csv")

COLUMNS = [
    "item_id",
    "created_at",
    "opt_empty",
    "opt_incomplete",
    "opt_intent_mismatch",
    "opt_weird",
    "weird_note",
]


app = FastAPI(title="Minimal QC Data API")


class SubmitPayload(BaseModel):
    opt_empty: bool = False
    opt_incomplete: bool = False
    opt_intent_mismatch: bool = False
    opt_weird: bool = False
    weird_note: str = ""


def load_results() -> pd.DataFrame:
    if not OUT_PATH.exists():
        OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
        df = pd.DataFrame(columns=COLUMNS)
        df.to_csv(OUT_PATH, index=False, encoding="utf-8-sig")
        return df

    df = pd.read_csv(OUT_PATH, dtype=str, keep_default_na=False)
    for col in COLUMNS:
        if col not in df.columns:
            df[col] = ""
    return df[COLUMNS]


def save_results(df: pd.DataFrame) -> None:
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    df[COLUMNS].to_csv(OUT_PATH, index=False, encoding="utf-8-sig")


@app.get("/health")
def health():
    return {"ok": True}


@app.get("/results")
def results():
    df = load_results()
    return {
        "count": len(df),
        "rows": df.to_dict(orient="records"),
    }


@app.post("/submit")
def submit(payload: SubmitPayload):
    df = load_results()

    if df.empty:
        item_id = 1
    else:
        numeric_ids = pd.to_numeric(df["item_id"], errors="coerce").dropna()
        item_id = int(numeric_ids.max()) + 1 if len(numeric_ids) else 1

    row = {
        "item_id": item_id,
        "created_at": datetime.now().isoformat(timespec="seconds"),
        "opt_empty": int(payload.opt_empty),
        "opt_incomplete": int(payload.opt_incomplete),
        "opt_intent_mismatch": int(payload.opt_intent_mismatch),
        "opt_weird": int(payload.opt_weird),
        "weird_note": payload.weird_note or "",
    }

    df = pd.concat([df, pd.DataFrame([row])], ignore_index=True)
    save_results(df)

    return {
        "ok": True,
        "item_id": item_id,
    }
