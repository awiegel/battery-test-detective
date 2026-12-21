"""Test module for the verifier functions."""

import logging
import unittest

import numpy as np

from src.objects.data import Data
from src.objects.phase import Phase
from src.verifier import Verifier


class TestVerifier(unittest.TestCase):
    """Test class for the verifier functions.

    :param _type_ unittest: TestCase parent class from the unittest module.
    """

    def setUp(self) -> None:
        """Sets up the test class for the filter functions."""

    def test_verify_phase_indices(self) -> None:
        """Test for verify phase indices."""
        length: int = 4
        data = Data(
            np.empty(length, dtype=np.float64),
            np.empty(length, dtype=np.float64),
            np.empty(length, dtype=np.float64),
            length,
        )

        phases_correct = [Phase("CC", 0, 1, data), Phase("CC", 2, 3, data)]
        with self.assertNoLogs(level=logging.WARNING):
            Verifier.verify_phase_indices(length, phases_correct)

        phases_false = [Phase("CC", 0, 1, data), Phase("CC", 1, 2, data)]
        with self.assertLogs(level=logging.WARNING):
            Verifier.verify_phase_indices(length, phases_false)

    def test_verify_pause_phases(self) -> None:
        """Test for verify pause phases."""
        length: int = 4
        data = Data(
            np.empty(length, dtype=np.float64),
            np.array([0.0, 0.0, 1.0, 1.0], dtype=np.float64),
            np.empty(length, dtype=np.float64),
            length,
        )

        phases_correct = [Phase("P", 0, 1, data), Phase("CC", 2, 3, data)]
        with self.assertNoLogs(level=logging.WARNING):
            Verifier.verify_pause_phases(data, phases_correct)

        phases_false = [Phase("CC", 0, 1, data), Phase("P", 2, 3, data)]
        with self.assertLogs(level=logging.WARNING):
            Verifier.verify_pause_phases(data, phases_false)


if __name__ == "__main__":
    unittest.main()
