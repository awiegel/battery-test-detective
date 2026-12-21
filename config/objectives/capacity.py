"""Module for calculating capacity."""

from typing import List

import numpy as np
from numpy import ndarray

from src.objects.data import Data
from src.objects.objective import Objective
from src.objects.phase import Phase


class Capacity:
    """Class for calculating capacity."""

    def __init__(self, data: Data) -> None:
        """Initializes the Capacity class."""
        self.unit: str = "Ah"
        self.data: Data = data

    def calculate(self, phases: List[Phase]) -> Objective:
        """Calculates the capacity.

        :param List[Phase] phases: The found phases of the test.
        :return Objective: The calculated capacity in Ah.
        """
        current: ndarray = self.data.current[
            phases[1].index_start : phases[-1].index_end + 1
        ]
        time: ndarray = self.data.time[phases[1].index_start : phases[-1].index_end + 1]
        capacity: float = np.abs(
            np.trapezoid(current, time) / 3600
        )  # / 3600 to convert from coulombs (C) to ampere-hours (Ah)
        return Objective(capacity, self.unit, name="Capacity")
