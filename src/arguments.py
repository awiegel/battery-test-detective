"""Module for parsing arguments."""

import argparse


class ParseArguments:
    """Class for parsing arguments."""

    @staticmethod
    def parse_arguments() -> argparse.Namespace:
        """Parses the arguments.

        :return argparse.Namespace: The parsed arguments.
        """
        parser = argparse.ArgumentParser(
            description="Detect Phases and Tests of Battery Data"
        )

        parser.add_argument("--path", help="Path to Battery Dataset", required=True)

        parser.add_argument(
            "--optional_data",
            action="store_true",
            help="Also read optional data if specified in data_profiles.json",
            required=False,
        )

        parser.add_argument(
            "--smoothing",
            type=int,
            default=0,
            help="Size to smooth the data with, 0 for no smoothing",
            required=False,
        )

        parser.add_argument(
            "--timestamp",
            action="store_true",
            help="Display time as a timestamp instead of seconds",
            required=False,
        )

        parser.add_argument(
            "--no_log",
            action="store_false",
            help="Do not log information, only warnings and errors",
            required=False,
        )
        parser.add_argument(
            "--log_path",
            type=str,
            default="artifacts/log.log",
            help="Path to the log file",
            required=False,
        )

        parser.add_argument(
            "--no_output_phases",
            action="store_true",
            help="Do not output the phases",
            required=False,
        )
        parser.add_argument(
            "--no_output_tests",
            action="store_true",
            help="Do not output the tests",
            required=False,
        )

        parser.add_argument(
            "--no_plot",
            action="store_true",
            help="Do not plot at all",
            required=False,
        )
        parser.add_argument(
            "--no_plot_phases",
            action="store_true",
            help="Do not plot the phases",
            required=False,
        )
        parser.add_argument(
            "--no_plot_tests",
            action="store_true",
            help="Do not plot the tests",
            required=False,
        )
        parser.add_argument(
            "--no_plot_test_evaluation",
            action="store_true",
            help="Do not plot the evaluation of tests",
            required=False,
        )
        parser.add_argument(
            "--plot_path",
            type=str,
            default="artifacts/plot.png",
            help="Path to the plot file",
            required=False,
        )
        parser.add_argument(
            "--plot_dimension",
            type=lambda s: tuple(map(float, s.split(","))),
            default=(19.20, 10.80),
            help="Plot dimensions as a tuple of two values (width, height) without parentheses",
            required=False,
        )
        parser.add_argument(
            "--hide_plot",
            action="store_true",
            help="Do not show the plot",
            required=False,
        )

        parser.add_argument(
            "--filter_name",
            type=str,
            choices=["P", "CC", "CV", "CP", "Unknown"],
            help="Filter the phases by name",
            required=False,
        )
        parser.add_argument(
            "--filter_short",
            type=int,
            help="Filter the phases by time",
            required=False,
        )
        parser.add_argument(
            "--filter_quality",
            type=int,
            help="Filter the phases by quality",
            required=False,
        )
        parser.add_argument(
            "--filter_dataset",
            type=lambda s: tuple(map(int, s.split(","))),
            help="Filter the dataset by indices (start, end) without parentheses",
            required=False,
        )

        parser.add_argument(
            "--interpret_phase_quality",
            action="store_true",
            help="Interpret the quality of phases",
            required=False,
        )
        parser.add_argument(
            "--phase_quality_skip_mapping",
            action="store_false",
            help="Skip the mapping of the phase quality to different levels",
            required=False,
        )
        parser.add_argument(
            "--interpret_test_context",
            action="store_true",
            help="Interpret the context of tests",
            required=False,
        )

        return parser.parse_args()
