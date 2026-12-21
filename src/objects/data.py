"""Module containing the data object."""

from dataclasses import dataclass, field
from typing import List

from numpy import ndarray


@dataclass
class OptionalData:
    """Class representing the optional data object."""

    data: ndarray
    display_name: str
    unit: str


@dataclass
class Data:
    """Class representing the data object."""

    time: ndarray
    current: ndarray
    voltage: ndarray
    length: int
    optional: List[OptionalData] = field(default_factory=list)
