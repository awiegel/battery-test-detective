"""Module for outputting phases and tests."""

import functools
import logging
from typing import Any, List, Tuple

import pandas as pd

from src.objects.battery_test import Test
from src.objects.phase import Phase


@functools.lru_cache(maxsize=None)
def _build_header(
    has_quality: bool, has_level: bool, optional_names: Tuple[str, ...]
) -> pd.MultiIndex:
    """Builds the multi-level header for a phase table. Cached, since most tables share a layout.

    :param bool has_quality: If the phase has a quality entry.
    :param bool has_level: If the quality entry has a level.
    :param Tuple[str, ...] optional_names: The names of the optional entries.
    :return pd.MultiIndex: The header for the phase data.
    """
    multilevel_header: List[Tuple[str, str]] = [
        ("name", "name"),
        ("index", "start"),
        ("index", "end"),
        ("time", "start"),
        ("time", "end"),
        ("time", "duration"),
        ("current", "start"),
        ("current", "end"),
        ("current", "mean"),
        ("current", "delta"),
        ("voltage", "start"),
        ("voltage", "end"),
        ("voltage", "mean"),
        ("voltage", "delta"),
    ]
    if has_quality:
        multilevel_header.extend([("quality", "raw")])
        if has_level:
            multilevel_header.extend([("quality", "level")])
    for name in optional_names:
        multilevel_header.extend(
            [
                (name, "start"),
                (name, "end"),
                (name, "mean"),
                (name, "delta"),
            ]
        )
    return pd.MultiIndex.from_tuples(multilevel_header)


class Outputter:
    """Class for outputting phases and tests."""

    def __init__(self, timestamps: bool) -> None:
        """Initializes the Outputter class.

        :param bool timestamps: If time should be outputted as timestamps.
        """
        self.timestamps: bool = timestamps

    def _generate_header(self, phase: Phase) -> pd.MultiIndex:
        """Generates the header for the phase data.

        :param Phase phase: The phase to be outputted.
        :return pd.MultiIndex: The header for the phase data.
        """
        has_quality: bool = phase.quality is not None
        has_level: bool = has_quality and phase.quality.level is not None  # type: ignore[union-attr]
        optional_names: Tuple[str, ...] = tuple(
            optional[0] for optional in phase.optional
        )
        return _build_header(has_quality, has_level, optional_names)

    def _generate_phase_data(self, phase: Phase) -> List[Any]:
        """Generates the phase data as a list.

        :param Phase phase: The phase to be outputted.
        :return List[Any]: The phase data as a list.
        """
        data = [
            phase.name,
            phase.index_start,
            phase.index_end,
            phase.time.start
            if not self.timestamps
            else phase.time.start_as_timestamp(),
            phase.time.end if not self.timestamps else phase.time.end_as_timestamp(),
            phase.time.duration,
            phase.current.start,
            phase.current.end,
            phase.current.mean,
            phase.current.delta,
            phase.voltage.start,
            phase.voltage.end,
            phase.voltage.mean,
            phase.voltage.delta,
        ]

        if phase.quality is not None:
            data.extend([phase.quality.raw])
            if phase.quality.level is not None:
                data.extend([phase.quality.level])
        for optional in phase.optional:
            data.extend(
                [
                    optional[1].start,
                    optional[1].end,
                    optional[1].mean,
                    optional[1].delta,
                ]
            )
        return data

    def _phases_as_table_string(self, phases: List[Phase]) -> str:
        """Converts the phases and the header to a pandas table string.

        :param List[Phase] phases: The found phases.
        :return str: The phases as a pandas table string.
        """
        columns: pd.MultiIndex = self._generate_header(phases[0])
        data: List[List[Any]] = [self._generate_phase_data(phase) for phase in phases]
        data_frame: pd.DataFrame = pd.DataFrame(data, columns=columns)
        return data_frame.to_string(index=True, sparsify=False)

    def output_phases(self, phases: List[Phase]) -> None:
        """Outputs the phases

        :param List[Phase] phases: The found phases.
        """
        if not logging.getLogger().isEnabledFor(logging.INFO):
            return
        logging.info(
            "Phases found %d:\n%s",
            len(phases),
            self._phases_as_table_string(phases),
        )

    def output_tests(self, tests: List[Test]) -> None:
        """Outputs the tests.

        :param List[Test] tests: The found tests.
        """
        if not logging.getLogger().isEnabledFor(logging.INFO):
            return
        for test in tests:
            log_string: str = f"{test.name}-Tests found {len(test.phases)}: {'-' * (102 - len(test.name))}"
            for index, test_phase in enumerate(test.phases):
                log_string += f"\nTest {index + 1}: {'-' * 143}"
                for objectives in test.objective:
                    objective = objectives[index]
                    if objective is not None:
                        log_string += f"\nObjective {objective.name}: {objective.value:.3f} {objective.unit}"
                log_string += f"\n{self._phases_as_table_string(test_phase)}"
            logging.info("%s", log_string)
