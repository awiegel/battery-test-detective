"""Test module for the phase quality interpretation."""

import unittest

import numpy as np

from src.objects.data import Data
from src.objects.phase import Phase
from src.phase_quality_interpreter import PhaseQualityInterpreter


class TestPhaseQualityInterpreter(unittest.TestCase):
    """Test class for the phase quality interpretation.

    :param _type_ unittest: TestCase parent class from the unittest module.
    """

    def setUp(self) -> None:
        """Sets up the test class for the phase quality interpretation."""
        self.length: int = 4
        self.data = Data(
            np.array([0, 1, 2, 3], dtype=np.float64),
            np.array([0.999, 1.001, 2, 3], dtype=np.float64),
            np.array([0.999, 1.001, 2, 3], dtype=np.float64),
            self.length,
        )
        self.phase_quality_interpreter = PhaseQualityInterpreter(
            self.data, mapping=False
        )

    def test_interpret_phase_quality_p(self) -> None:
        """Test for interpreting phase quality of P phases."""
        phases = [Phase("P", 0, 3, self.data)]
        self.phase_quality_interpreter.interpret_phase_quality(phases)
        if phases[0].quality is not None:
            self.assertEqual(
                phases[0].quality.raw,
                float("inf"),
                msg="Phase quality is as expected.",
            )
        else:
            self.fail("Phase quality is None.")

    def test_interpret_phase_quality_unknown(self) -> None:
        """Test for interpreting phase quality of Unknown phases."""
        phases = [Phase("Unknown", 0, 3, self.data)]
        self.phase_quality_interpreter.interpret_phase_quality(phases)
        if phases[0].quality is not None:
            self.assertEqual(
                phases[0].quality.raw,
                float("-inf"),
                msg="Phase quality is as expected.",
            )
        else:
            self.fail("Phase quality is None.")

    def test_interpret_phase_quality_cc(self) -> None:
        """Test for interpreting phase quality of CC phases."""
        phases = [Phase("CC", 0, 1, self.data), Phase("CC", 2, 3, self.data)]
        self.phase_quality_interpreter.interpret_phase_quality(phases)
        if phases[0].quality is not None:
            self.assertEqual(
                phases[0].quality.raw,
                60.0,
                msg="Phase quality is as expected.",
            )
        else:
            self.fail("Phase quality is None.")
        if phases[1].quality is not None:
            self.assertEqual(
                phases[1].quality.raw,
                13.98,
                msg="Phase quality is as expected.",
            )
        else:
            self.fail("Phase quality is None.")

    def test_interpret_phase_quality_cv(self) -> None:
        """Test for interpreting phase quality of CV phases."""
        phases = [Phase("CV", 0, 1, self.data), Phase("CV", 2, 3, self.data)]
        self.phase_quality_interpreter.interpret_phase_quality(phases)
        if phases[0].quality is not None:
            self.assertEqual(
                phases[0].quality.raw,
                60.0,
                msg="Phase quality is as expected.",
            )
        else:
            self.fail("Phase quality is None.")
        if phases[1].quality is not None:
            self.assertEqual(
                phases[1].quality.raw,
                13.98,
                msg="Phase quality is as expected.",
            )
        else:
            self.fail("Phase quality is None.")

    def test_interpret_phase_quality_cp(self) -> None:
        """Test for interpreting phase quality of CP phases."""
        phases = [Phase("CP", 0, 1, self.data), Phase("CP", 2, 3, self.data)]
        self.phase_quality_interpreter.interpret_phase_quality(phases)
        if phases[0].quality is not None:
            self.assertEqual(
                phases[0].quality.raw,
                26.99,
                msg="Phase quality is as expected.",
            )
        else:
            self.fail("Phase quality is None.")
        if phases[1].quality is not None:
            self.assertEqual(
                phases[1].quality.raw,
                3.98,
                msg="Phase quality is as expected.",
            )
        else:
            self.fail("Phase quality is None.")


if __name__ == "__main__":
    unittest.main()
