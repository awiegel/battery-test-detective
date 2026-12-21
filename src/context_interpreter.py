"""Module for interpreting context of tests."""

from typing import List

from src.objects.battery_test import Test
from src.objects.data import Data
from src.objects.phase import Phase


class TestContextInterpreter:
    """Class for interpreting context of tests."""

    def __init__(self, data: Data) -> None:
        """Initializes the TestContextInterpreter class.

        :param Data data: The data containing time, current, voltage and optional values.
        """
        self.data: Data = data

    def interpret_test_context(self, tests: List[Test], phases: List[Phase]) -> None:
        """Interprets context of all tests. Adds the context quality value to the phase.

        :param List[Test] tests: The found tests.
        :param List[Phase] phases: The found phases.
        """
        for test in tests:
            if test.name == "Capacity":
                self._interpret_capacity_test_context(test, phases)
            elif test.name == "Pulse":
                self._interpret_pulse_test_context(test, phases)
        raise NotImplementedError("Evaluation of test context is not implemented yet.")

    def _interpret_capacity_test_context(self, test: Test, phases: List[Phase]) -> None:
        """Interprets context of a capacity test. Adds the context quality value to the test.

        :param Test test: The found test.
        :param List[Phase] phases: The found phases.

        :Example:
            test.context = Context(quality=99.9) (set a quality value for the test context)
        """
        raise NotImplementedError(
            "Interpretation of test context for capacity tests is not implemented yet."
        )

    def _interpret_pulse_test_context(self, test: Test, phases: List[Phase]) -> None:
        """Interprets context of a pulse test. Adds the context quality value to the test.

        :param Test test: The found test.
        :param List[Phase] phases: The found phases.

        :Example:
            test.context = Context(quality=99.9) (set a quality value for the test context)
        """
        raise NotImplementedError(
            "Interpretation of test context for pulse tests is not implemented yet."
        )
