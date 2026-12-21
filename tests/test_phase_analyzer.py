"""Test module for analyzing phases."""

import unittest
from typing import List

import numpy as np

from src.objects.data import Data
from src.objects.phase import Phase
from src.phase_analyzer import PhaseAnalyzer


class TestTestRecognizer(unittest.TestCase):
    """Test class for analyzing phases.

    :param _type_ unittest: TestCase parent class from the unittest module.
    """

    def setUp(self) -> None:
        """Sets up the test class for analyzing phases."""
        self.length: int = 8
        self.data = Data(
            np.array([0, 10, 20, 30, 40, 50, 60, 70], dtype=np.float64),
            np.array([0, 0, 1, 1, 2, 1, 2, 1], dtype=np.float64),
            np.array([1, 1, 1, 2, 2, 2, 1, 2], dtype=np.float64),
            self.length,
        )

    def test_analyze_phases(self) -> None:
        """Test for analyzing phases."""
        phases: List[Phase] = PhaseAnalyzer().analyze(self.data)
        self.assertEqual(
            phases,
            [
                Phase("P", 0, 1, self.data),
                Phase("CC", 2, 3, self.data),
                Phase("CV", 4, 5, self.data),
                Phase("CP", 6, 7, self.data),
            ],
            msg="Phases correctly identified.",
        )


if __name__ == "__main__":
    unittest.main()
