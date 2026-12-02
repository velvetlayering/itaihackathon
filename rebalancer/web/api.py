"""API for solving and replaying cases in the benchmark v2 visualizer."""

from __future__ import annotations

from dataclasses import asdict
from pathlib import Path
from typing import Any, Literal

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from rebalancer.benchmarks import official
from rebalancer.benchmarks.runner import compare_fleets, run_plan
from rebalancer.benchmarks.scenario_io import parse_scenario
from rebalancer.core.models import Scenario

app = FastAPI(title="Scooter Rebalancer · Benchmark v2")


class CaseRequest(BaseModel):
    case: dict[str, Any]


class SolveRequest(CaseRequest):
    algorithm: Literal["greedy", "sa", "tabu"] = "sa"
    seed: int = Field(default=1, ge=0)


class EvaluateRequest(CaseRequest):
    solution: dict[str, Any]


def _scenario(case: dict[str, Any]) -> Scenario:
    try:
        return parse_scenario(case)
    except (ValueError, KeyError, TypeError, AttributeError) as error:
        raise HTTPException(422, f"Invalid benchmark v2 case: {error}") from error


@app.get("/api/cases")
def cases() -> list[dict[str, Any]]:
    return list(official.case_index().values())


@app.get("/api/cases/{case_id}")
def case(case_id: str) -> FileResponse:
    try:
        path = official.case_path(case_id)
    except KeyError:
        raise HTTPException(404, "Unknown benchmark v2 case") from None
    return FileResponse(path, media_type="application/json")


@app.post("/api/solve")
def solve_case(request: SolveRequest) -> dict[str, Any]:
    scenario = _scenario(request.case)
    return asdict(run_plan(scenario, request.algorithm, request.seed))


@app.post("/api/evaluate")
def evaluate_solution(request: EvaluateRequest) -> dict[str, Any]:
    # PB-11: The planner adapter rejects co-located stations before official replay.
    scenario = _scenario(request.case)
    try:
        return official.evaluate(scenario, request.solution)
    except (ValueError, KeyError, TypeError) as error:
        raise HTTPException(422, f"Invalid solution: {error}") from error


@app.post("/api/fleet")
def fleet(request: SolveRequest) -> list[dict[str, Any]]:
    scenario = _scenario(request.case)
    return [
        {"vans": result.van_count, "used": result.used_vans, **asdict(result.run.totals)}
        for result in compare_fleets(scenario, request.algorithm, (request.seed,))
    ]


app.mount("/", StaticFiles(directory=Path(__file__).parent / "static", html=True), name="visualizer")
