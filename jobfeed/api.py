"""FastAPI HTTP service exposing the fresher job feed."""
from functools import lru_cache
from pathlib import Path

from fastapi import FastAPI, Query

from jobfeed.feed import load, search

DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "jobs.json"

app = FastAPI(title="Job Feed API", version="0.1.0")


@lru_cache(maxsize=1)
def get_jobs_data():
    """Load and cache raw job listings from data/jobs.json."""
    return load(str(DATA_PATH))


@app.get("/health")
def health():
    """Health check endpoint."""
    return {"status": "ok"}


@app.get("/jobs")
def get_jobs(
    city: str | None = Query(default=None, description="Filter by city (aliases normalized)"),
    q: str | None = Query(default=None, description="Substring match on job title"),
    role_contains: str | None = Query(default=None, description="Substring match on job title"),
    fresher_only: bool = Query(default=True, description="Only include fresher-eligible roles (<= 1 yr)"),
):
    """Search jobs filtered by city, title substring, and fresher eligibility, sorted newest first."""
    role_filter = q if (q is not None and q.strip()) else role_contains
    return search(
        get_jobs_data(),
        city=city,
        role_contains=role_filter,
        fresher_only=fresher_only,
    )
