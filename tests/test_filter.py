"""Test module for the filter functions."""

import unittest
from typing import List, Tuple

import numpy as np

from src.filter import Filter
from src.objects.data import Data
from src.objects.phase import Phase
from src.phase_quality_interpreter import PhaseQualityInterpreter


class TestFilter(unittest.TestCase):
    """Test class for the filter functions.

    :param _type_ unittest: TestCase parent class from the unittest module.
    """

    def setUp(self) -> None:
        """Sets up the test class for the filter functions."""

    def test_filter_phases_by_name(self) -> None:
        """Test for the filter function of phases by name."""
        length: int = 1
        data = Data(
            np.empty(length, dtype=np.float64),
            np.empty(length, dtype=np.float64),
            np.empty(length, dtype=np.float64),
            length,
        )

        cc_phase = Phase("CC", 0, 0, data)
        cv_phase = Phase("CV", 0, 0, data)
        cp_phase = Phase("CP", 0, 0, data)
        p_phase = Phase("P", 0, 0, data)
        unknown_phase = Phase("Unknown", 0, 0, data)

        test_list: List[Tuple[str, List[Phase], List[Phase]]] = [
            (
                "CC",
                [cc_phase, cv_phase, cp_phase, p_phase, unknown_phase],
                [cv_phase, cp_phase, p_phase, unknown_phase],
            ),
            (
                "CV",
                [cc_phase, cv_phase, cp_phase, p_phase, unknown_phase],
                [cc_phase, cp_phase, p_phase, unknown_phase],
            ),
            (
                "CP",
                [cc_phase, cv_phase, cp_phase, p_phase, unknown_phase],
                [cc_phase, cv_phase, p_phase, unknown_phase],
            ),
            (
                "P",
                [cc_phase, cv_phase, cp_phase, p_phase, unknown_phase],
                [cc_phase, cv_phase, cp_phase, unknown_phase],
            ),
            (
                "Unknown",
                [cc_phase, cv_phase, cp_phase, p_phase, unknown_phase],
                [cc_phase, cv_phase, cp_phase, p_phase],
            ),
        ]
        for name, phases, expected_phases in test_list:
            print(f"{'-' * 100}\nFilter by name: {name}\n{'-' * 100}")
            with self.subTest(msg=f"Filter by name: {name}"):
                filtered_phases: List[Phase] = Filter().filter_phases_by_name(
                    phases, name
                )
                self.assertEqual(
                    filtered_phases,
                    expected_phases,
                    msg=f"Filtered phases by name {name} are correct.",
                )

    def test_filter_phases_by_time(self) -> None:
        """Test for the filter function of phases by time."""
        length: int = 6
        data = Data(
            np.array([0, 0.999, 2, 3, 4, 4.999], dtype=np.float64),
            np.empty(length, dtype=np.float64),
            np.empty(length, dtype=np.float64),
            length,
        )

        short_phase = Phase("CC", 0, 1, data)
        phase = Phase("CC", 1, 2, data)
        short_phase2 = Phase("CC", 4, 5, data)

        test_list: List[Tuple[int, List[Phase], List[Phase]]] = [
            (
                0,
                [short_phase, phase, short_phase2],
                [short_phase, phase, short_phase2],
            ),
            (
                1,
                [short_phase, phase, short_phase2],
                [phase],
            ),
            (
                2,
                [short_phase, phase, short_phase2],
                [],
            ),
        ]
        for time, phases, expected_phases in test_list:
            print(f"{'-' * 100}\nFilter by seconds: {time}s\n{'-' * 100}")
            with self.subTest(msg=f"Filter by seconds: {time}s"):
                filtered_phases: List[Phase] = Filter().filter_phases_by_time(
                    phases, time
                )
                self.assertEqual(
                    filtered_phases,
                    expected_phases,
                    msg=f"Filtered phases by time {time}s are correct.",
                )

    def test_filter_phases_by_quality(self) -> None:
        """Test for the filter function of phases by quality."""
        length: int = 4
        data = Data(
            np.array([0, 1, 2, 3], dtype=np.float64),
            np.array([2.999, 3, -10, 10], dtype=np.float64),
            np.array([2.999, 3, 1, 10], dtype=np.float64),
            length,
        )

        phase_quality_interpreter = PhaseQualityInterpreter(data, mapping=False)

        phases = [
            Phase("CC", 0, 1, data),
            Phase("CC", 2, 3, data),
            Phase("CV", 0, 1, data),
            Phase("CV", 2, 3, data),
            Phase("CP", 0, 1, data),
            Phase("CP", 2, 3, data),
            Phase("P", 0, 3, data),
            Phase("Unknown", 0, 3, data),
        ]

        phase_quality_interpreter.interpret_phase_quality(phases)

        cc_phase_good = phases[0]
        cv_phase_good = phases[2]
        cp_phase_good = phases[4]
        p_phase = phases[6]

        test_list: List[Tuple[int, List[Phase]]] = [
            (
                30,
                [
                    cc_phase_good,
                    cv_phase_good,
                    cp_phase_good,
                    p_phase,
                ],
            ),
            (
                40,
                [
                    cc_phase_good,
                    cv_phase_good,
                    p_phase,
                ],
            ),
            (
                80,
                [
                    p_phase,
                ],
            ),
        ]
        for quality, expected_phases in test_list:
            print(f"{'-' * 100}\nFilter by quality: {quality}dB\n{'-' * 100}")
            with self.subTest(msg=f"Filter by quality: {quality}dB"):
                filtered_phases: List[Phase] = Filter().filter_phases_by_quality(
                    phases, quality
                )
                self.assertEqual(
                    filtered_phases,
                    expected_phases,
                    msg=f"Filtered phases by quality {quality}dB are correct.",
                )


if __name__ == "__main__":
    unittest.main()
