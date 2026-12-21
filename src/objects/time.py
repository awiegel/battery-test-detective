"""Module containing the time object."""

from dataclasses import dataclass

import pandas as pd
from numpy import ndarray

from src.kernels import (
    kernel_round,
)

timestamp: pd.Timestamp = pd.Timestamp("1970-01-01 00:00:00")


def save_timestamp(new_timestamp: pd.Timestamp) -> None:
    """Saves the global timestamp.

    :param pd.Timestamp new_timestamp: The new timestamp to be saved.
    """
    global timestamp  # noqa: PLW0603
    timestamp = new_timestamp


@dataclass
class Time:
    """Class representing the time object."""

    start: float
    end: float
    duration: float

    def __init__(
        self, time: ndarray, index_start: int, index_end: int, decimal_places: int = 3
    ) -> None:
        self.start = kernel_round(time[index_start], decimal_places)
        self.end = kernel_round(time[index_end], decimal_places)
        self.duration = kernel_round(
            time[index_end] - time[index_start], decimal_places
        )

    def start_as_timestamp(self) -> pd.Timestamp:
        """Represents the start time as a timestamp.

        :return pd.Timestamp: Start time as a timestamp.
        """
        return (timestamp + pd.Timedelta(seconds=self.start)).round("ms")

    def end_as_timestamp(self) -> pd.Timestamp:
        """Represents the end time as a timestamp.

        :return pd.Timestamp: End time as a timestamp.
        """
        return (timestamp + pd.Timedelta(seconds=self.end)).round("ms")
