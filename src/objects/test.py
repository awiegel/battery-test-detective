"""Module containing the test object."""

from dataclasses import dataclass, field
from typing import List, Optional

from src.objects.context import Context
from src.objects.objective import Objective
from src.objects.phase import Phase


@dataclass
class Test:
    """Class representing the test object."""

    name: str
    phases: List[List[Phase]]
    objective: List[List[Optional[Objective]]]
    evaluation: List[Optional[Context]] = field(default_factory=list)
