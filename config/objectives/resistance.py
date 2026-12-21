"""Module for calculating resistance."""

from typing import List, Optional

import numpy as np

from src.objects.data import Data
from src.objects.objective import Objective
from src.objects.phase import Phase


class Resistance:
    """Class for calculating resistance."""

    def __init__(self, data: Data) -> None:
        """Initializes the resistance class."""
        self.unit: str = "mΩ"
        self.data: Data = data

    def calculate(self, phases: List[Phase]) -> Objective:
        """Calculates the resistance.

        :param List[Phase] phases: The found phases of the test.
        :return Objective: The calculated resistance in Ohm.
        """
        resistances: List[float] = []

        pulse: Optional[Phase] = None
        for phase in phases:
            if phase.name == "CC":
                pulse = phase
                continue
            if pulse is not None:
                if phase.name == "CV":
                    continue
                if phase.name == "P":
                    current: float = abs(pulse.current.mean)
                    voltage: float = (
                        abs(
                            phase.voltage.start
                            - self.data.voltage[phase.index_start + 3]
                        )
                        * 1000
                    )
                    resistance_temp: float = voltage / current
                    resistances.append(resistance_temp)

            pulse = None

        resistance: float = float(np.mean(resistances)) if len(resistances) > 0 else 0.0

        return Objective(resistance, self.unit, name="Resistance")
