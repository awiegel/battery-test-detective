"""Module for verifying phases and tests."""

import logging
from typing import List, Optional

import numpy as np

from src.objects.data import Data
from src.objects.phase import Phase


class Verifier:
    """Class for verifying phases and tests."""

    @staticmethod
    def verify_phase_indices(data_length: int, phases: List[Phase]) -> None:
        """Verify that the indices of phases are correct and plausible.

        :param int data_length: The length of the data.
        :param List[Phase] phases: The found phases.
        """
        index: int = 0
        last_phase: Optional[Phase] = None
        for phase in phases:
            if phase.index_start != index:
                logging.warning(
                    "Verification of phases failed.\nCurrent Phase: %s\nLast Phase: %s",
                    phase.__dict__,
                    last_phase.__dict__,
                )
            index = phase.index_end + 1
            last_phase = phase
        if index != data_length:
            logging.warning(
                "Verification of phases failed. \nCurrent Phase: %s\nLast Phase: %s",
                phases[-1],
                phases[-2],
            )

    @staticmethod
    def verify_pause_phases(data: Data, phases: List[Phase]) -> None:
        """Verify that the pause phases are correct (current is 0).

        :param Data data: The data.
        :param List[Phase] phases: The found phases.
        """
        for phase in phases:
            start: int = phase.index_start
            end: int = phase.index_end
            current: np.ndarray = data.current[start : end + 1]
            indices: np.ndarray = (
                np.where(current != 0.0)[0]
                if phase.name == "P"
                else np.where(current == 0.0)[0]
            )
            if len(indices) > 0:
                logging.warning("Verification of %s failed.", phase)
                for index in indices:
                    logging.warning(
                        "Index %d | Index in Data %d | Current %f",
                        index,
                        start + index,
                        current[index],
                    )
