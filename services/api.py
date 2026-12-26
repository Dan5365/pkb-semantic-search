import psycopg
import logging
from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field, field_validator
from typing import Literal

from services.search import connect, model, search
from services import notes, sky

app = FastAPI(title="PKB Semantic Search", version="0.2.0")
logger = logging.getLogger(__name__)


class CompareRequest(BaseModel):
    query: str = Field(min_length=1, max_length=500)
    k: int = Field(default=10, ge=1, le=50, strict=True)

    @field_validator("query")
    @classmethod
    def trim_query(cls, value):
        if not value.strip():
            raise ValueError("Query must not be blank")
        return value.strip()


class SearchRequest(CompareRequest):
    strategy: Literal["sparse", "dense", "hybrid"]


class NoteRequest(BaseModel):
    title: str = Field(min_length=1, max_length=300)
    body: str = Field(min_length=1, max_length=50000)
    revision: int | None = Field(default=None, ge=1, strict=True)

    @field_validator("title", "body")
    @classmethod
    def nonblank(cls, value):
        if not value.strip():
            raise ValueError("Note fields must not be blank")
        return value.strip()


@app.exception_handler(RequestValidationError)
async def invalid_request(request, exc):
    return JSONResponse(status_code=400, content={"error": "invalid_request", "message": str(exc)})


def execute(query, strategies, k):
    try:
        return search(query, strategies, k)
    except ValueError as error:
        raise HTTPException(400, str(error)) from error
    except (psycopg.Error, RuntimeError, KeyError) as error:
        logger.warning("Search unavailable", exc_info=True)
        raise HTTPException(503, "service_unavailable") from error


def note_operation(operation, *args):
    try:
        return operation(*args)
    except notes.NoteMissing as error:
        raise HTTPException(404, "note_not_found") from error
    except notes.RevisionConflict as error:
        raise HTTPException(409, "revision_conflict") from error
    except ValueError as error:
        raise HTTPException(400, str(error)) from error
    except Exception as error:
        logger.warning("Note operation unavailable", exc_info=True)
        raise HTTPException(503, "service_unavailable") from error


@app.get("/notes")
def all_notes():
    return note_operation(notes.list_notes)


@app.post("/notes", status_code=201)
def create_note(request: NoteRequest):
    return note_operation(notes.write_note, request.title, request.body)


@app.get("/notes/{note_id}")
def read_note(note_id: str):
    return note_operation(notes.get_note, note_id)


@app.put("/notes/{note_id}")
def update_note(note_id: str, request: NoteRequest):
    return note_operation(notes.write_note, request.title, request.body, note_id, request.revision)


@app.delete("/notes/{note_id}", status_code=204)
def remove_note(note_id: str):
    note_operation(notes.delete_note, note_id)
    return Response(status_code=204)


@app.get("/health")
def health():
    try:
        with connect() as db:
            if not db.execute("SELECT version FROM pkb_corpus").fetchone():
                raise RuntimeError("Corpus not indexed")
    except (psycopg.Error, RuntimeError, KeyError):
        return JSONResponse(status_code=503, content={"status":"unavailable", "database":"unavailable"})
    try:
        model()
    except Exception:
        return {"status":"degraded", "database":"ok", "embedding_service":"unavailable", "index":"ready"}
    return {"status":"ok", "database":"ok", "embedding_service":"ok", "index":"ready"}


@app.post("/search")
def single(request: SearchRequest):
    return execute(request.query, [request.strategy], request.k)[request.strategy]


@app.post("/search/compare")
def compare(request: CompareRequest):
    strategies = execute(request.query, ["sparse", "dense", "hybrid"], request.k)
    return {"corpus_version": strategies["sparse"]["corpus_version"], "strategies": strategies}


@app.get("/map")
def note_map():
    return note_operation(sky.note_map)


frontend = Path(__file__).resolve().parents[1] / "frontend" / "dist"
if frontend.is_dir():
    app.mount("/", StaticFiles(directory=frontend, html=True), name="frontend")
