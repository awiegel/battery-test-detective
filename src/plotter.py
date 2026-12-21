"""Module for plotting phases and tests."""

import logging
from itertools import cycle
from pathlib import Path
from typing import List

import matplotlib as mpl
import matplotlib.pyplot as plt  # type: ignore
from matplotlib.collections import PolyCollection

from src.objects.battery_test import Test
from src.objects.data import Data
from src.objects.phase import Phase

# set the global font size for all text elements
mpl.rcParams["font.size"] = 12


class Plotter:
    """Class for plotting phases and tests."""

    def __init__(
        self, plot_path: str, plot_dimension: tuple[float, float], hide_plot: bool
    ) -> None:
        """Initializes the Plotter class.

        :param str plot_path: The path to the plot.
        :param tuple[float,float] plot_dimension: The dimension of the plot.
        :param bool hide_plot: Whether to show the plot or not.
        """
        self.fig: plt.Figure
        self.axis: plt.Axes
        self.fig, self.axis = plt.subplots()
        plt.subplots_adjust(left=0, right=1, top=1, bottom=0)

        self.plot_path: str = plot_path
        self.plot_dimensions: tuple[float, float] = plot_dimension
        self.hide_plot: bool = hide_plot

    def plot_voltage_and_current(self, data: Data) -> None:
        """Plots the voltage and current curves.

        :param Data data: The data containing time, current and voltage values.
        """
        color = "tab:red"
        self.axis.set_xlabel("time (s)")
        self.axis.set_ylabel("Voltage in V", color=color)
        self.axis.plot(data.time, data.voltage, color=color)
        self.axis.tick_params(axis="y", labelcolor=color)
        self.axis.set_xlim(data.time[0], data.time[-1])

        ax2 = self.axis.twinx()  # instantiate a second axes that shares the same x-axis

        color = "tab:blue"
        ax2.set_xlim(data.time[0], data.time[-1])
        ax2.set_ylabel("Current in A", color=color)
        ax2.plot(data.time, data.current, color=color)  # type: ignore
        ax2.tick_params(axis="y", labelcolor=color)

        optional_label_offset = (
            1.04  # offset for optional data label, adjust this value as needed
        )
        skip_index: int = 0
        # plot optional data on the same ax2 (right axis)
        for index, optional_data in enumerate(data.optional):
            # create a separate axis (ax3) for optional data
            ax3 = self.axis.twinx()
            ax3.set_xlim(data.time[0], data.time[-1])
            # skip indices 0 (current - blue) and 3 (voltage - red)
            if index + skip_index in (0, 3):
                skip_index += 1
            color = plt.cm.tab10(  # type: ignore
                index + skip_index
            )
            ax3.set_ylabel(
                f"{optional_data.display_name} in {optional_data.unit}",
                color=color,
            )
            ax3.plot(data.time, optional_data.data, color=color)  # type: ignore
            ax3.tick_params(axis="y", labelcolor=color)
            ax3.yaxis.set_label_coords(optional_label_offset, 0.5)
            # adjust the position of the optional y-axis
            optional_label_offset += 0.014

    def show(self) -> None:
        """Shows the plot."""
        self.fig.tight_layout()  # otherwise the right y-label is slightly clipped
        self.fig.set_size_inches(self.plot_dimensions)
        try:
            self.fig.savefig(
                self.plot_path,
                format=Path(self.plot_path).suffix.lstrip("."),
                bbox_inches="tight",
            )
        except ValueError as exception:
            logging.warning(exception)

        if not self.hide_plot:
            plt.get_current_fig_manager().window.state(  # type: ignore
                "zoomed"
            )  # full screen by default
            plt.show()

    def plot_phases(self, phases: List[Phase]) -> None:
        """Plots the phases.

        :param List[Phase] phases: The found phases.
        """

        color_map = {
            "P": "forestgreen",
            "CC": "royalblue",
            "CV": "lightcoral",
            "CP": "darkorchid",
            "Unknown": "black",
        }

        # one collection instead of one patch per phase, which is much faster to draw
        spans: List[List[tuple[float, float]]] = []
        span_colors: List[str] = []
        for index, phase in enumerate(phases):
            if phase.name != "Unknown":
                start_time = phase.time.start
                end_time = phase.time.end
            else:
                start_time = (
                    phases[index - 1].time.end if index > 0 else phase.time.start
                )
                end_time = (
                    phases[index + 1].time.start
                    if index < len(phases) - 1
                    else phase.time.end
                )

            color = color_map.get(phase.name, None)
            if color is None:
                continue

            spans.append(
                [(start_time, 0), (end_time, 0), (end_time, 1), (start_time, 1)]
            )
            span_colors.append(color)

        if spans:
            # x in data coordinates, y in axes coordinates (full height)
            self.axis.add_collection(
                PolyCollection(
                    spans,
                    facecolors=span_colors,
                    edgecolors=span_colors,
                    alpha=0.3,
                    transform=self.axis.get_xaxis_transform(),
                ),
                autolim=False,
            )

        labels = ["P", "CC", "CV", "CP", "Transition", "Unknown"]
        colors = [
            "forestgreen",
            "royalblue",
            "lightcoral",
            "darkorchid",
            "white",
            "black",
        ]
        handles = [
            plt.Rectangle((0, 0), 1, 1, facecolor=color, edgecolor="black", alpha=0.3)
            for color in colors
        ]

        self.axis.legend(
            handles=handles,
            labels=labels,
            loc="upper right",
            fancybox=True,
            ncol=6,
            bbox_to_anchor=(1.005, 1.1),
            title="Base Phases",
        )

    def plot_tests(
        self, tests: List[Test], skip_test_evaluation_plot: bool = False
    ) -> None:
        """Plots the tests.

        :param List[Test] tests: The found tests.
        :param bool skip_test_evaluation_plot: Whether to skip the test evaluation plot, defaults to False.
        """
        hatches: List[str] = ["x", "o", "/", "\\", ".", "*", "X", "O", "-"]
        hatch_generator = cycle(hatches)

        labels: List[str] = []
        test_hatches: List[str] = []

        for test in tests:
            if len(test.phases) == 0:
                continue

            labels.append(test.name)
            current_hatch = next(hatch_generator)  # Get the next hatch from the cycle
            test_hatches.append(current_hatch * 2)

            verts = []
            for test_phase in test.phases:
                verts.append(
                    [
                        (test_phase[0].time.start, 0),
                        (test_phase[-1].time.end, 0),
                        (test_phase[-1].time.end, 1),
                        (test_phase[0].time.start, 1),
                    ]
                )
            self.axis.add_collection(
                PolyCollection(
                    verts,
                    facecolors=mpl.rcParams["patch.facecolor"],
                    edgecolors="black",
                    alpha=0.1,
                    hatch=current_hatch,
                    transform=self.axis.get_xaxis_transform(),
                ),
                autolim=False,
            )

            for index, test_phase in enumerate(test.phases):
                if not skip_test_evaluation_plot:
                    y_shift: float = 0
                    for objectives in test.objective:
                        objective = objectives[index]
                        if objective is not None:
                            self.axis.text(
                                x=(test_phase[0].time.start + test_phase[-1].time.end)
                                / 2,
                                y=self.axis.get_ylim()[0] + y_shift,
                                s=f"{objective.value:.3f} {objective.unit}",
                                ha="center",
                                va="bottom",
                                color="black",
                                fontsize=12,
                            )
                        y_shift += 0.025

        handles = [
            plt.Rectangle(
                (0, 0),
                1,
                1,
                facecolor="white",
                edgecolor="black",
                hatch=hatch,
                alpha=0.3,
            )
            for hatch in test_hatches
        ]

        if len(handles) > 0:
            plt.legend(
                handles=handles,
                labels=labels,
                loc="upper left",
                fancybox=True,
                ncol=len(tests),
                bbox_to_anchor=(-0.005, 1.1),
                title="Tests",
            )
