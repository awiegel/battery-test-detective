"""Test module for the recognition of tests."""

import unittest
from typing import List, Tuple

import numpy as np

from src.objects.data import Data
from src.objects.phase import Phase
from src.recognizer import SubTest, TestRecognizer


class TestTestRecognizer(unittest.TestCase):
    """Test class for the recognition of tests.

    :param _type_ unittest: TestCase parent class from the unittest module.
    """

    def setUp(self) -> None:
        """Sets up the test class for the recognition of tests."""
        length: int = 1
        data = Data(
            np.empty(length, dtype=np.float64),
            np.empty(length, dtype=np.float64),
            np.empty(length, dtype=np.float64),
            length,
        )
        self.test_recognizer = TestRecognizer(data)

    def test_recognize_tests(self) -> None:
        """Test for the recognition of tests."""
        cc_phase = Phase("CC", 0, 0, self.test_recognizer.data)
        cv_phase = Phase("CV", 0, 0, self.test_recognizer.data)
        cp_phase = Phase("CP", 0, 0, self.test_recognizer.data)
        p_phase = Phase("P", 0, 0, self.test_recognizer.data)

        phase_pairs: List[Tuple[str, List[Phase], List[List[Phase]]]] = [
            (
                "CC (CV (CP (P)))",
                [
                    cc_phase,
                    cv_phase,
                    cp_phase,
                    p_phase,
                    cc_phase,
                    cv_phase,
                    cp_phase,
                    cc_phase,
                    cv_phase,
                    cc_phase,
                    cv_phase,
                    cp_phase,
                    p_phase,
                ],
                [
                    [cc_phase, cv_phase, cp_phase, p_phase],
                    [cc_phase, cv_phase, cp_phase, p_phase],
                ],
            ),
            (
                "CC",
                [
                    cc_phase,
                    cc_phase,
                    cv_phase,
                    cc_phase,
                ],
                [
                    [cc_phase],
                    [cc_phase],
                    [cc_phase],
                ],
            ),
            (
                "CC CC CC CV",
                [cc_phase, cc_phase, cc_phase, cc_phase, cv_phase, cp_phase],
                [
                    [cc_phase, cc_phase, cc_phase, cv_phase],
                ],
            ),
            (
                "CC CV",
                [cc_phase, cv_phase, cc_phase, cv_phase],
                [[cc_phase, cv_phase], [cc_phase, cv_phase]],
            ),
            (
                "(CC)? CV",
                [cc_phase, cv_phase, cp_phase, cv_phase],
                [[cc_phase, cv_phase], [cv_phase]],
            ),
            (
                "CC (CV)?",
                [cc_phase, cp_phase, cc_phase, cv_phase],
                [[cc_phase], [cc_phase, cv_phase]],
            ),
            (
                "CC (CV CP)?",
                [cc_phase, cv_phase, cp_phase, cc_phase, cv_phase, cc_phase],
                [[cc_phase, cv_phase, cp_phase], [cc_phase], [cc_phase]],
            ),
            (
                "CC (CV CP)?",
                [
                    cc_phase,
                    cp_phase,
                    cc_phase,
                    cv_phase,
                    cp_phase,
                    p_phase,
                    cc_phase,
                    cv_phase,
                    p_phase,
                    cc_phase,
                    cv_phase,
                ],
                [[cc_phase], [cc_phase, cv_phase, cp_phase], [cc_phase], [cc_phase]],
            ),
            (
                "CC (CV (CP)?)?",
                [cc_phase, cv_phase, cp_phase, cc_phase, cv_phase, cc_phase, cp_phase],
                [[cc_phase, cv_phase, cp_phase], [cc_phase, cv_phase], [cc_phase]],
            ),
            (
                "CC ((CV)? CP)?",
                [cc_phase, cv_phase, cp_phase, cc_phase, cv_phase, cc_phase, cp_phase],
                [[cc_phase, cv_phase, cp_phase], [cc_phase], [cc_phase, cp_phase]],
            ),
            (
                "P (CC (CV (CP)?)?)?",
                [p_phase, cc_phase, cv_phase, p_phase, cc_phase, cv_phase, cp_phase],
                [
                    [p_phase, cc_phase, cv_phase],
                    [p_phase, cc_phase, cv_phase, cp_phase],
                ],
            ),
            (
                "P (CC (CV (CP)?))?",
                [p_phase, cc_phase, cv_phase, p_phase, cc_phase, cv_phase, cp_phase],
                [
                    [p_phase, cc_phase, cv_phase],
                    [p_phase, cc_phase, cv_phase, cp_phase],
                ],
            ),
            (
                "CP (CC CV)* P",
                [
                    cp_phase,
                    cc_phase,
                    cv_phase,
                    cc_phase,
                    cv_phase,
                    p_phase,
                    cp_phase,
                    cc_phase,
                    p_phase,
                ],
                [
                    [
                        cp_phase,
                        cc_phase,
                        cv_phase,
                        cc_phase,
                        cv_phase,
                        p_phase,
                    ],
                    [cp_phase, p_phase],
                ],
            ),
            (
                "CP (CC CV)+ P",
                [
                    cp_phase,
                    cc_phase,
                    cv_phase,
                    cc_phase,
                    cv_phase,
                    p_phase,
                    cp_phase,
                    p_phase,
                ],
                [[cp_phase, cc_phase, cv_phase, cc_phase, cv_phase, p_phase]],
            ),
            (
                "(CC | CV | CP)",
                [
                    cc_phase,
                    cv_phase,
                    cp_phase,
                ],
                [
                    [cc_phase],
                    [cv_phase],
                    [cp_phase],
                ],
            ),
            (
                "CP (CC CV)* P",
                [
                    cp_phase,
                    cc_phase,
                    cv_phase,
                    cc_phase,
                    cv_phase,
                    p_phase,
                    cp_phase,
                    p_phase,
                ],
                [
                    [cp_phase, cc_phase, cv_phase, cc_phase, cv_phase, p_phase],
                    [cp_phase, p_phase],
                ],
            ),
            (
                "CP P (CC CV)*",
                [
                    cp_phase,
                    p_phase,
                    cc_phase,
                    cv_phase,
                    cc_phase,
                    cv_phase,
                    cp_phase,
                    p_phase,
                    cp_phase,
                    p_phase,
                    cc_phase,
                ],
                [
                    [cp_phase, p_phase, cc_phase, cv_phase, cc_phase, cv_phase],
                    [cp_phase, p_phase],
                    [cp_phase, p_phase],
                ],
            ),
            (
                "(CC CV CV | CV CP | CP CC)",
                [
                    cc_phase,
                    cv_phase,
                    cv_phase,
                    cv_phase,
                    cp_phase,
                    cp_phase,
                    cc_phase,
                    cc_phase,
                    cp_phase,
                    p_phase,
                ],
                [
                    [cc_phase, cv_phase, cv_phase],
                    [cv_phase, cp_phase],
                    [cp_phase, cc_phase],
                ],
            ),
            (
                "(CC | CV | (CP | P (CC)? CV))",
                [
                    cc_phase,
                    cc_phase,
                    cv_phase,
                    cp_phase,
                    p_phase,
                    cc_phase,
                    p_phase,
                    cc_phase,
                    cv_phase,
                    p_phase,
                    cv_phase,
                ],
                [
                    [cc_phase],
                    [cc_phase],
                    [cv_phase],
                    [cp_phase],
                    [cc_phase],
                    [p_phase, cc_phase, cv_phase],
                    [p_phase, cv_phase],
                ],
            ),
            (
                "((CC (CV)? | CV) P)+",
                [
                    cc_phase,
                    p_phase,
                    cv_phase,
                    p_phase,
                    cv_phase,
                    cc_phase,
                    cv_phase,
                    p_phase,
                    cc_phase,
                    cv_phase,
                    p_phase,
                ],
                [
                    [cc_phase, p_phase, cv_phase, p_phase],
                    [cc_phase, cv_phase, p_phase, cc_phase, cv_phase, p_phase],
                ],
            ),
        ]
        for pattern, phases, expected_phases in phase_pairs:
            print(f"{'-' * 100}\nPattern: {pattern}\n{'-' * 100}")
            with self.subTest(msg=f"Pattern: {pattern}"):
                group_phases: List[SubTest] = (
                    self.test_recognizer.regex_parser.build_regex_and_convert_to_groups(
                        pattern, cc_phase
                    )
                )

                found_phases: List[List[Phase]] = self.test_recognizer.find_test_phases(
                    phases, group_phases
                )
                self.assertEqual(
                    found_phases,
                    expected_phases,
                    msg=f"\nFound Phases:    {[[phase.name for phase in inner_list] for inner_list in found_phases]}\n \
                          \nExpected Phases: {[[phase.name for phase in inner_list] for inner_list in expected_phases]}",
                )


if __name__ == "__main__":
    unittest.main()
