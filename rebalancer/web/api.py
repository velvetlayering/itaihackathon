"""HTTP API and static files. Start with: python -m rebalancer serve

Handlers are plain `def` functions, so FastAPI runs the solvers in worker
threads and the server stays responsive. Everything is kept in memory: this is
a local demo for one operator, not a multi-user service.
"""

from __future__ import annotations

from collections import OrderedDict
from dataclasses import dataclass, field
from pathlib import Path
from threading import Lock
from typing import Any, Literal
from uuid import uuid4

from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from rebalancer.benchmarks.runner import compare_fleets, run_benchmark, with_fleet
from rebalancer.benchmarks.scenario_io import load_all
from rebalancer.city.miami import load_miami
from rebalancer.core.models import Plan, Scenario
from rebalancer.optimization.solver import solve
from rebalancer.planning.problem import problem_from_scenario
from rebalancer.planning.validator import validate_plan
from rebalancer.simulation.day import run_day
from rebalancer.simulation.engine import Simulation
from rebalancer.web import serialize

Algorithm = Literal["greedy", "sa", "tabu"]
MAX_SESSIONS = 20

app = FastAPI(title="Scooter rebalancing")


class PlanRequest(BaseModel):
    scenario_id: str
    algorithm: Algorithm = "sa"
    vans: int = Field(default=3, ge=2, le=5)
    seed: int = Field(default=1, ge=0, le=1_000_000)
    random_accidents: bool = False
    scripted_events: bool = False


class AdvanceRequest(BaseModel):
    minutes: float = Field(gt=0, le=60)


class RoadRequest(BaseModel):
    action: Literal["close", "open"]
    reason: Literal["accident", "road repairs"] = "accident"


class BenchmarkRequest(BaseModel):
    scenario_id: str
    runs: int = Field(default=3, ge=1, le=5)


class FleetRequest(BaseModel):
    scenario_id: str
    algorithm: Algorithm = "sa"


class DayRequest(BaseModel):
    scooters: int = Field(default=180, ge=150, le=200)
    vans: int = Field(default=3, ge=2, le=5)
    algorithm: Algorithm = "sa"
    seed: int = Field(default=1, ge=0, le=1_000_000)
    random_accidents: bool = True


@dataclass
class Session:
    request: PlanRequest
    scenario: Scenario
    plan: Plan
    simulation: Simulation
    lock: Lock = field(default_factory=Lock)


_scenarios = load_all()
_day_scenarios: dict[str, Scenario] = {}
_sessions: OrderedDict[str, Session] = OrderedDict()
_sessions_lock = Lock()


def _scenario(scenario_id: str) -> Scenario:
    scenario = _scenarios.get(scenario_id) or _day_scenarios.get(scenario_id)
    if scenario is None:
        raise HTTPException(404, f"Unknown scenario '{scenario_id}'")
    return scenario


def _session(session_id: str) -> Session:
    with _sessions_lock:
        session = _sessions.get(session_id)
    if session is None:
        raise HTTPException(404, "This simulation no longer exists. Build the plan again.")
    return session


def _new_simulation(request: PlanRequest, scenario: Scenario, plan: Plan) -> Simulation:
    return Simulation(
        scenario,
        plan,
        request.algorithm,
        request.seed,
        random_accidents=request.random_accidents,
        scripted_events=request.scripted_events,
        auto_reoptimise=False,  # the page shows the detour first, then stage 2
    )


@app.get("/api/city")
def get_city(scenario_id: str | None = None) -> dict[str, Any]:
    city = _scenario(scenario_id).city if scenario_id else load_miami()
    return serialize.city_json(city)


@app.get("/api/scenarios")
def get_scenarios() -> list[dict[str, Any]]:
    everything = [*_scenarios.values(), *_day_scenarios.values()]
    return [serialize.scenario_json(scenario) for scenario in everything]


@app.post("/api/simulations")
def create_simulation(request: PlanRequest) -> dict[str, Any]:
    scenario = with_fleet(_scenario(request.scenario_id), request.vans)
    problem = problem_from_scenario(scenario)
    plan = solve(problem, request.algorithm, request.seed)
    errors = validate_plan(problem, plan)
    if errors:
        raise HTTPException(500, f"The plan failed validation: {errors[0]}")
    session = Session(request, scenario, plan, _new_simulation(request, scenario, plan))
    session_id = uuid4().hex
    with _sessions_lock:
        _sessions[session_id] = session
        while len(_sessions) > MAX_SESSIONS:
            _sessions.popitem(last=False)
    data = serialize.simulation_json(session_id, session.simulation)
    data["runtime_s"] = plan.runtime_s
    return data


@app.post("/api/simulations/{session_id}/advance")
def advance(session_id: str, request: AdvanceRequest) -> dict[str, Any]:
    session = _session(session_id)
    with session.lock:
        session.simulation.advance(request.minutes)
        return serialize.simulation_json(session_id, session.simulation)


@app.post("/api/simulations/{session_id}/roads/{road_id}")
def change_road(session_id: str, road_id: str, request: RoadRequest) -> dict[str, Any]:
    session = _session(session_id)
    if road_id not in session.scenario.city.roads:
        raise HTTPException(404, f"Unknown road '{road_id}'")
    with session.lock:
        if request.action == "close":
            session.simulation.close_road(road_id, request.reason)
        else:
            session.simulation.open_road(road_id)
        return serialize.simulation_json(session_id, session.simulation)


@app.post("/api/simulations/{session_id}/reoptimise")
def reoptimise(session_id: str) -> dict[str, Any]:
    session = _session(session_id)
    with session.lock:
        session.simulation.reoptimise()
        return serialize.simulation_json(session_id, session.simulation)


@app.post("/api/simulations/{session_id}/reset")
def reset(session_id: str) -> dict[str, Any]:
    """Go back to the first plan. This also clears closures and accidents."""
    session = _session(session_id)
    with session.lock:
        session.simulation = _new_simulation(session.request, session.scenario, session.plan)
        return serialize.simulation_json(session_id, session.simulation)


@app.post("/api/benchmark")
def benchmark(request: BenchmarkRequest) -> dict[str, Any]:
    scenario = _scenario(request.scenario_id)
    results = run_benchmark(scenario, tuple(range(1, request.runs + 1)))
    return {
        "scenario": serialize.scenario_json(scenario),
        "results": [serialize.algorithm_result_json(result) for result in results],
    }


@app.post("/api/fleet")
def fleet(request: FleetRequest) -> dict[str, Any]:
    scenario = _scenario(request.scenario_id)
    results = compare_fleets(scenario, request.algorithm)
    return {
        "scenario": serialize.scenario_json(scenario),
        "results": [serialize.fleet_result_json(result) for result in results],
    }


@app.post("/api/day")
def day(request: DayRequest) -> dict[str, Any]:
    reports = run_day(
        load_miami(),
        request.scooters,
        request.vans,
        request.algorithm,
        request.seed,
        request.random_accidents,
    )
    # The live view can now open each slot of this day.
    _day_scenarios.clear()
    _day_scenarios.update({report.scenario.id: report.scenario for report in reports})
    return {"reports": [serialize.day_report_json(report) for report in reports]}


app.mount(
    "/", StaticFiles(directory=Path(__file__).parent / "static", html=True), name="static"
)
