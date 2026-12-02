"""Load benchmark v2 cases from the manifest or a JSON file."""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Any

from rebalancer.benchmarks import official
from rebalancer.benchmarks.adapters import v2
from rebalancer.core.models import Scenario


def parse_scenario(raw: dict[str, Any]) -> Scenario:
    official.validate_case(raw)
    return v2.parse(raw)


def load_scenario(path: str | Path) -> Scenario:
    return parse_scenario(json.loads(Path(path).read_text(encoding="utf-8")))


@lru_cache(maxsize=32)
def load_case(case_id: str) -> Scenario:
    # PB-21: Callers share a mutable scenario, including the original case dictionary.
    return load_scenario(official.case_path(case_id))
