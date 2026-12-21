"""Module containing the objective object."""

from dataclasses import dataclass


@dataclass
class Objective:
    """Class representing the objective object."""

    value: float
    unit: str
    name: str = ""
