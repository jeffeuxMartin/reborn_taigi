from __future__ import annotations

from datetime import datetime

import pandas as pd
from fastapi import FastAPI
from pydantic import BaseModel

from gsheets_backend import (
    load_source,
    load_results,
    append_result,
)

app = FastAPI(title="TaigiAnnot GSheet API")


class SubmitPayload(BaseModel):
    item_id: int
    opt_empty: bool = False
    opt_incomplete: bool = False
    opt_intent_mismatch: bool = False
    opt_weird: bool = False
    weird_note: str = ""


@app.get("/health")
def health():
    return {"ok": True}


@app.get("/next")
def next_item():
    source = load_source()
    results = load_results()

    done_ids = set(
        pd.to_numeric(
            results.get("item_id", pd.Series(dtype=int)),
            errors="coerce",
        )
        .dropna()
        .astype(int)
    )

    for item_id in source["item_id"]:
        item_id = int(item_id)

        if item_id not in done_ids:
            return {"item_id": item_id}

    return {"item_id": None}


@app.post("/submit")
def submit(payload: SubmitPayload):

    row = [
        payload.item_id,
        datetime.now().isoformat(timespec="seconds"),
        int(payload.opt_empty),
        int(payload.opt_incomplete),
        int(payload.opt_intent_mismatch),
        int(payload.opt_weird),
        payload.weird_note or "",
    ]

    append_result(row)

    return {
        "ok": True,
        "item_id": payload.item_id,
    }
