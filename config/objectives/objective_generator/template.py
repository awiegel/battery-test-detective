"""Template for generating objective modules."""

OBJECTIVE_MODULE = '''"""Module for calculating {name}."""

from typing import List

from src.objects.data import Data
from src.objects.phase import Phase
from src.objects.objective import Objective


class {class_name}:
    """Class for calculating {name}."""

    def __init__(self, data: Data) -> None:
        """Initializes the {name} class."""
        self.unit: str = "{unit}"
        self.data: Data = data

    def calculate(self, phases: List[Phase]) -> Objective:
        """Calculates the {name}.

        :param List[Phase] phases: The found phases of the test.
        :return Objective: The calculated {name} in {unit}.
        """
        {name} = 0  # TODO: replace with calculation
        return Objective({name}, self.unit, name="{class_name}")
'''
