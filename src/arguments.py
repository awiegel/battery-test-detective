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
            "--optional-data",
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
            "--no-log",
            action="store_false",
            help="Do not log information, only warnings and errors",
            required=False,
        )
        parser.add_argument(
            "--log-path",
            type=str,
            default="artifacts/log.log",
            help="Path to the log file",
            required=False,
        )

        parser.add_argument(
            "--no-output-phases",
            action="store_true",
            help="Do not output the phases",
            required=False,
        )
        parser.add_argument(
            "--no-output-tests",
            action="store_true",
            help="Do not output the tests",
            required=False,
        )

        parser.add_argument(
            "--no-plot",
            action="store_true",
            help="Do not plot at all",
            required=False,
        )
        parser.add_argument(
            "--no-plot-phases",
            action="store_true",
            help="Do not plot the phases",
            required=False,
        )
        parser.add_argument(
            "--no-plot-tests",
            action="store_true",
            help="Do not plot the tests",
            required=False,
        )
        parser.add_argument(
            "--no-plot-test-evaluation",
            action="store_true",
            help="Do not plot the evaluation of tests",
            required=False,
        )
        parser.add_argument(
            "--plot-path",
            type=str,
            default="artifacts/plot.png",
            help="Path to the plot file",
            required=False,
        )
        parser.add_argument(
            "--plot-dimension",
            type=lambda s: tuple(map(float, s.split(","))),
            default=(19.20, 10.80),
            help="Plot dimensions as a tuple of two values (width, height) without parentheses",
            required=False,
        )
        parser.add_argument(
            "--hide-plot",
            action="store_true",
            help="Do not show the plot",
            required=False,
        )

        parser.add_argument(
            "--filter-name",
            type=str,
            choices=["P", "CC", "CV", "CP", "Unknown"],
            help="Filter the phases by name",
            required=False,
        )
        parser.add_argument(
            "--filter-short",
            type=int,
            help="Filter the phases by time",
            required=False,
        )
        parser.add_argument(
            "--filter-quality",
            type=int,
            help="Filter the phases by quality",
            required=False,
        )
        parser.add_argument(
            "--filter-dataset",
            type=lambda s: tuple(map(int, s.split(","))),
            help="Filter the dataset by indices (start, end) without parentheses",
            required=False,
        )

        parser.add_argument(
            "--interpret-phase-quality",
            action="store_true",
            help="Interpret the quality of phases",
            required=False,
        )
        parser.add_argument(
            "--phase-quality-skip-mapping",
            action="store_false",
            help="Skip the mapping of the phase quality to different levels",
            required=False,
        )
        parser.add_argument(
            "--interpret-test-context",
            action="store_true",
            help="Interpret the context of tests",
            required=False,
        )

        return parser.parse_args()
