"""Start the demo site: prepare the database, load the sample notes once, serve the API and the interface."""
import os
from pathlib import Path

import uvicorn

from services import sky
from services.search import connect, ingest, initialize, model

DATASET = Path(__file__).resolve().parents[1] / "datasets" / "synthetic_v1"


def needs_notes():
    """Only a new database is filled, so that later starts keep the user's own changes."""
    with connect() as db:
        return db.execute("SELECT version FROM pkb_corpus").fetchone()["version"] == "empty"


def prepare():
    initialize()
    print("Loading the language model", flush=True)
    model()
    if needs_notes():
        print("Loading the sample notes", flush=True)
        print(f"Indexed {ingest(DATASET)} chunks", flush=True)
    print("Laying out the star map", flush=True)
    sky.note_map()


if __name__ == "__main__":
    prepare()
    uvicorn.run("services.api:app", host=os.getenv("PKB_HOST", "0.0.0.0"), port=8002)
