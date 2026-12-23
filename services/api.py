import psycopg
from fastapi import FastAPI, HTTPException
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, field_validator
from typing import Literal

from services.search import connect, model, search

app = FastAPI(title="PKB Search PoC")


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


@app.exception_handler(RequestValidationError)
async def invalid_request(request, exc):
    return JSONResponse(status_code=400, content={"error": "invalid_request", "message": str(exc)})


def execute(query, strategies, k):
    try:
        return search(query, strategies, k)
    except ValueError as error:
        raise HTTPException(400, str(error)) from error
    except (psycopg.Error, RuntimeError, KeyError) as error:
        raise HTTPException(503, "service_unavailable") from error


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
