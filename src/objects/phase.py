"""Module containing the phase object."""

from dataclasses import dataclass, field
from typing import List, Optional, Tuple

from numpy import ndarray

from src.numba_optimized import (  # pylint: disable=E0611 # numba functions are compiled ahead of time and not found by pylint.
    numba_optimized_average,
    numba_optimized_ptp_1d,
    numba_optimized_round,
)
from src.objects.data import Data
from src.objects.signal_quality import Quality
from src.objects.time import Time


@dataclass
class PhaseEntry:
    """Class representing an entry of the phase object."""

    start: float
    end: float
    mean: float
    delta: float

    def __init__(  # pylint: disable=R0913
        self,
        time: ndarray,
        data: ndarray,
        index_start: int,
        index_end: int,
        decimal_places: int = 3,
    ):
        self.start = numba_optimized_round(data[index_start], decimal_places)
        self.end = numba_optimized_round(data[index_end], decimal_places)
        self.mean = numba_optimized_round(
            numba_optimized_average(
                data[index_start : index_end + 1],
                time[index_start : index_end + 1],
            ),
            decimal_places,
        )
        self.delta = numba_optimized_round(
            numba_optimized_ptp_1d(
                data,
                index_start,
                index_end,
                0,
            ),
            decimal_places,
        )


@dataclass
class Phase:  # pylint: disable=R0902 # number of attributes is required here.
    """Class representing the phase object."""

    name: str
    index_start: int
    index_end: int
    time: Time
    current: PhaseEntry
    voltage: PhaseEntry
    quality: Optional[Quality] = None
    optional: List[Tuple[str, PhaseEntry]] = field(default_factory=list)

    def __init__(  # pylint: disable=R0913 # number of arguments is required here.
        self,
        phase_name: str,
        index_start: int,
        index_end: int,
        data: Data,
        decimal_places: int = 3,
    ):
        """Initializes the phase object.

        :param str phase_name: The name of the phase.
        :param int index_start: The start index of the phase.
        :param int index_end: The end index of the phase.
        :param Data data: The data containing time, current and voltage values.
        :param int decimal_places: The decimal places for rounding, defaults to 3.
        """
        self.name = phase_name
        self.index_start = index_start
        self.index_end = index_end

        self.time = Time(data.time, index_start, index_end, decimal_places)

        self.current = PhaseEntry(
            data.time, data.current, self.index_start, self.index_end, decimal_places
        )
        self.voltage = PhaseEntry(
            data.time, data.voltage, self.index_start, self.index_end, decimal_places
        )
        self.optional = [
            (
                optional.display_name,
                PhaseEntry(
                    data.time,
                    optional.data,
                    self.index_start,
                    self.index_end,
                    decimal_places,
                ),
            )
            for optional in data.optional
        ]
