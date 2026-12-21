"""Module for evaluation of lithium-ion battery tests."""

import argparse
from typing import List

try:
    from src.arguments import ParseArguments
    from src.filter import Filter
    from src.logger import Logger
    from src.objects.data import Data
    from src.objects.phase import Phase
    from src.objects.test import Test
    from src.outputter import Outputter
    from src.phase_analyzer import PhaseAnalyzer
    from src.phase_quality_interpreter import PhaseQualityInterpreter
    from src.plotter import Plotter
    from src.reader import Reader
    from src.test_context_interpreter import TestContextInterpreter
    from src.test_recognizer import TestRecognizer
    from src.verifier import Verifier
except (ModuleNotFoundError, ImportError):
    # recompile if numba compiled functions are not found or not compatible with the current system
    from src.numba_optimized_generator import numba_compile

    numba_compile()

    from src.arguments import ParseArguments
    from src.filter import Filter
    from src.logger import Logger
    from src.objects.data import Data
    from src.objects.phase import Phase
    from src.objects.test import Test
    from src.outputter import Outputter
    from src.phase_analyzer import PhaseAnalyzer
    from src.phase_quality_interpreter import PhaseQualityInterpreter
    from src.plotter import Plotter
    from src.reader import Reader
    from src.test_context_interpreter import TestContextInterpreter
    from src.test_recognizer import TestRecognizer
    from src.verifier import Verifier


class TestDetective:  # pylint: disable=R0902 # number of attributes is required here.
    """Class for evaluation of lithium-ion battery tests."""

    def __init__(self) -> None:
        """Initializes the TestDetective class."""
        self.args: argparse.Namespace = ParseArguments.parse_arguments()

        Logger(
            self.args.no_log, self.args.log_path
        )  # initialize logger, instance is not needed

        self.plotter = Plotter(
            self.args.plot_path, self.args.plot_dimension, self.args.hide_plot
        )
        self.outputter = Outputter(self.args.timestamp)
        self.tests: List[Test] = []
        self.phases: List[Phase] = []

        self.data: Data = Reader.read_data(
            self.args.path, self.args.optional_data, self.args.smoothing
        )

        if self.args.interpret_phase_quality:
            self.phase_quality_interpreter = PhaseQualityInterpreter(
                self.data, self.args.phase_quality_skip_mapping
            )
        if self.args.interpret_test_context:
            self.test_context_interpreter = TestContextInterpreter(self.data)

        if self.args.filter_dataset is not None and len(self.args.filter_dataset) == 2:
            self._filter_dataset()

    def _filter_dataset(self) -> None:
        """Filters the area of the dataset by the given indices."""
        start_index: int = self.args.filter_dataset[0]
        end_index: int = self.args.filter_dataset[1]
        self.data = Data(
            self.data.time[start_index : end_index + 1],
            self.data.current[start_index : end_index + 1],
            self.data.voltage[start_index : end_index + 1],
            end_index - start_index + 1,
        )

    def _output_phases(self) -> None:
        """Outputs the phases."""
        self.outputter.output_phases(self.phases)

    def _output_tests(self) -> None:
        """Outputs the tests."""
        self.outputter.output_tests(self.tests)

    def _plot_default(self) -> None:
        """Plots the default voltage and current graph."""
        self.plotter.plot_voltage_and_current(self.data)

    def _plot_phases(self) -> None:
        """Plots the found phases."""
        self.plotter.plot_phases(self.phases)

    def _plot_tests(self) -> None:
        """Plots the found tests."""
        self.plotter.plot_tests(self.tests, self.args.no_plot_test_evaluation)

    def _show_plot(self) -> None:
        """Shows the plot."""
        self.plotter.show()

    def battery_test_detective(self) -> None:
        """Main function of this framework.
        Runs all steps:
        - Phase Analysis
        - Verification
        - Evaluation of Phase Quality
        - Filter Phases
        - Test Analysis
        - Evaluation of Test Context
        - Output
        - Plot
        """
        # Step: Phase Analysis
        phase_analyzer = PhaseAnalyzer()
        self.phases = phase_analyzer.analyze(self.data)

        # Step: Verification
        Verifier.verify_phase_indices(self.data.length, self.phases)
        Verifier.verify_pause_phases(self.data, self.phases)

        # (Optional) Step: Evaluate Phases
        if self.args.interpret_phase_quality:
            self.phase_quality_interpreter.interpret_phase_quality(self.phases)

        # (Optional) Step: Filter Phases
        if self.args.filter_name is not None:
            self.phases = Filter.filter_phases_by_name(
                self.phases, self.args.filter_name
            )
        if self.args.filter_short is not None:
            self.phases = Filter.filter_phases_by_time(
                self.phases, self.args.filter_short
            )
        if self.args.filter_quality is not None and self.args.interpret_phase_quality:
            self.phases = Filter.filter_phases_by_quality(
                self.phases, self.args.filter_quality
            )

        # Step: Test Analysis
        test_recognizer = TestRecognizer(self.data)
        self.tests = test_recognizer.recognize(self.phases)

        # Step: (Optional) Evaluate Tests
        if self.args.interpret_test_context:
            self.test_context_interpreter.interpret_test_context(
                self.tests, self.phases
            )

        # Step: Output
        if not self.args.no_output_phases:
            self._output_phases()
        if not self.args.no_output_tests:
            self._output_tests()

        # Step: Plot
        if not self.args.no_plot:
            self._plot_default()
            if not self.args.no_plot_phases:
                self._plot_phases()
            if not self.args.no_plot_tests:
                self._plot_tests()
            self._show_plot()


def main():
    """The main starting point of this framework.
    Functionality:
    - Parses arguments.
    - Reads data.
    - Analyzes phases.
    - Analyzes tests.
    - Plots phases and tests.
    - Outputs phases and tests
    """
    battery_test_detective = TestDetective()
    battery_test_detective.battery_test_detective()


if __name__ == "__main__":
    main()
