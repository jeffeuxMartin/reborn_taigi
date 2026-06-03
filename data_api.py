from __future__ import annotations

from datetime import datetime
from pathlib import Path

import pandas as pd
from fastapi import FastAPI
from pydantic import BaseModel


SOURCE_PATH = Path("data/data_source.csv")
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
    item_id: int

    opt_empty: bool = False
    opt_incomplete: bool = False
    opt_intent_mismatch: bool = False
    opt_weird: bool = False
    weird_note: str = ""


def load_source() -> pd.DataFrame:
    if not SOURCE_PATH.exists():
        raise FileNotFoundError(f"Source file not found: {SOURCE_PATH}")
    return pd.read_csv(SOURCE_PATH, dtype=str, keep_default_na=False)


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

    item_id = payload.item_id
    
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


@app.get("/next")
def next_item():
    source = load_source()
    results = load_results()

    done_ids = set(
        pd.to_numeric(
            results["item_id"],
            errors="coerce",
        )
        .dropna()
        .astype(int)
    )

    for item_id in source["item_id"]:
        item_id = int(item_id)

        if item_id not in done_ids:
            return {
                "item_id": item_id
            }

    return {
        "item_id": None
    }