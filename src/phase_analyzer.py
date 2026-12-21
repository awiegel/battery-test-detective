"""Module for analyzing phases."""

import logging
from dataclasses import dataclass
from typing import List

from scipy.signal import medfilt  # type: ignore

from src.numba_optimized import (  # pylint: disable=E0611 # numba functions are compiled ahead of time and not found by pylint.
    numba_optimized_get_skip_value,
    numba_optimized_guess_phase,
    numba_optimized_is_cc_phase,
    numba_optimized_is_cp_phase,
    numba_optimized_is_cv_phase,
)
from src.objects.data import Data
from src.objects.phase import Phase


@dataclass
class TempPhase:
    """Class for temporary phases."""

    name: str
    previous: str
    start: int
    end: int
    error: bool = False
    skip_index: int = 0


class PhaseAnalyzer:
    """Class for analyzing phases."""

    min_phase_time: float = 3.0  # minimum time for a phase (in seconds)
    cc_threshold: float = 0.03  # threshold for Constant Current (in A)
    cv_threshold: float = 0.003  # threshold for Constant Voltage (in V)
    cp_threshold: float = 0.06  # threshold for Constant Power (in P)
    unknown_phase_skip_factor: float = (
        0.1  # Factor to skip beginning of unknown phases (transition phase)
    )

    @staticmethod
    def create_phase(phase: TempPhase, phases: List[Phase], data: Data) -> None:
        """Creates a new phase and appends it to the list of phases.

        :param TempPhase phase: The current temporary phase containing name (previous), start and end index.
        :param List[Phase] phases: The list of all found phases.
        :param Data data: The data.
        """

        phases.append(
            Phase(
                phase_name=phase.previous,
                index_start=phase.start,
                index_end=phase.end,
                data=data,
            )
        )

    def check_for_new_phase(self, phase: TempPhase, index: int, data: Data) -> bool:
        """Checks if a new phase has started.

        :param TempPhase phase: The current temporary phase.
        :param int index: The current index.
        :param Data data: The data.
        :return bool: True if new phase has started.
        """
        skip_value: int = numba_optimized_get_skip_value(
            data.time, phase.start, index, self.unknown_phase_skip_factor
        )

        # check for Constant Current (CC) Phase
        cc_phase_detected: bool = numba_optimized_is_cc_phase(
            data.current, self.cc_threshold, phase.start, index, skip_value
        )
        # check for Constant Voltage (CV) Phase
        cv_phase_detected: bool = numba_optimized_is_cv_phase(
            data.voltage, self.cv_threshold, phase.start, index, skip_value
        )
        # check for Constant Power (CP) Phase
        cp_phase_detected: bool = numba_optimized_is_cp_phase(
            data.current,
            data.voltage,
            self.cp_threshold,
            phase.start,
            index,
            skip_value,
        )

        new_phase_started: bool = True
        if sum([cc_phase_detected, cv_phase_detected, cp_phase_detected]) > 1:
            new_phase_started = False
            phase.error = False
        elif cc_phase_detected:
            phase.name = "CC"
            phase.skip_index = skip_value
        elif cv_phase_detected:
            phase.name = "CV"
            phase.skip_index = skip_value
        elif cp_phase_detected:
            phase.name = "CP"
            phase.skip_index = skip_value
        else:
            new_phase_started = False
            phase.error = True
        return new_phase_started

    def check_for_cc_phase_end(self, phase: TempPhase, index: int, data: Data) -> None:
        """Checks for the end of a CC phase.

        :param TempPhase phase: The current temporary phase.
        :param int index: The current index.
        :param Data data: The data.
        """
        if not numba_optimized_is_cc_phase(
            data.current, self.cc_threshold, phase.start, index, phase.skip_index
        ):
            phase.name = "Unknown"

    def check_for_cv_phase_end(self, phase: TempPhase, index: int, data: Data) -> None:
        """Checks for the end of a CV phase.

        :param TempPhase phase: The current temporary phase.
        :param int index: The current index.
        :param Data data: The data.
        """
        if not numba_optimized_is_cv_phase(
            data.voltage, self.cv_threshold, phase.start, index, phase.skip_index
        ):
            phase.name = "Unknown"

    def check_for_cp_phase_end(self, phase: TempPhase, index: int, data: Data) -> None:
        """Checks for the end of a CP phase.

        :param TempPhase phase: The current temporary phase.
        :param int index: The current index.
        :param Data data: The data.
        """
        if not numba_optimized_is_cp_phase(
            data.current,
            data.voltage,
            self.cp_threshold,
            phase.start,
            index,
            phase.skip_index,
        ):
            phase.name = "Unknown"

    def guess_phase(self, phase: TempPhase, index: int, data: Data) -> None:
        """Guesses the previous unknown phase.

        :param TempPhase phase: The current temporary phase.
        :param int index: The current index.
        :param Data data: The data.
        """
        skip_value = numba_optimized_get_skip_value(
            data.time,
            phase.start,
            index - 1,
            self.unknown_phase_skip_factor,
        )

        phase_length: int = index - phase.start
        kernel_size = phase_length if phase_length % 2 != 0 else phase_length + 1
        current_smooth = medfilt(
            data.current[phase.start : index], kernel_size=kernel_size
        )
        voltage_smooth = medfilt(
            data.voltage[phase.start : index], kernel_size=kernel_size
        )

        try:
            phase.previous = numba_optimized_guess_phase(
                current_smooth,
                self.cc_threshold,
                voltage_smooth,
                self.cv_threshold,
                0,
                phase_length,
                skip_value,
            )
            logging.warning(
                "Error phase (index %d - %d) was smoothed and guessed as '%s' phase",
                phase.start,
                index - 1,
                phase.previous,
            )
        except ValueError:
            pass

    def analyze(self, data: Data) -> List[Phase]:  # pylint: disable=R0912
        """Analyzes the data for specific phases.

        :param Data data: The data.
        :return List[Phase]: The found phases.
        """
        phases: List[Phase] = []

        phase: TempPhase = TempPhase(
            name="P", previous="", start=0, end=0
        )  # starts with pause phase

        for index in range(data.length):
            # Pause (P) Phase - continued
            if phase.name == "P":
                if data.current[index] != 0.0:
                    phase.name = "Unknown"
            else:
                # Pause (P) Phase - new
                if data.current[index] == 0.0:
                    phase.name = "P"

                    # guess previous unknown phase
                    if phase.previous == "Unknown":
                        if phase.error:
                            phase.previous = "Error"
                            phase.error = False
                        else:
                            skip_value = numba_optimized_get_skip_value(
                                data.time,
                                phase.start,
                                index - 1,
                                self.unknown_phase_skip_factor,
                            )
                            phase.previous = numba_optimized_guess_phase(
                                data.current,
                                self.cc_threshold,
                                data.voltage,
                                self.cv_threshold,
                                phase.start,
                                index,
                                skip_value,
                            )

                # Unknown Phase
                elif phase.name == "Unknown":
                    if data.time[index] - data.time[phase.start] < self.min_phase_time:
                        continue
                    if not self.check_for_new_phase(phase, index, data):
                        continue
                # Constant Current (CC) Phase
                elif phase.name == "CC":
                    self.check_for_cc_phase_end(phase, index, data)
                # Constant Voltage (CV) Phase
                elif phase.name == "CV":
                    self.check_for_cv_phase_end(phase, index, data)
                # Constant Power (CP) Phase
                elif phase.name == "CP":
                    self.check_for_cp_phase_end(phase, index, data)

            if (
                phase.previous
                and (phase.name != phase.previous)
                and (phase.previous != "Unknown")
            ):
                if phase.previous == "Error":
                    phase.previous = "Unknown"
                    self.guess_phase(phase, index, data)
                phase.end = index - 1
                self.create_phase(phase, phases, data)
                phase.start = index

            phase.previous = phase.name
            phase.error = False

        # Add the last phase if it extends until the end of the dataset
        phase.end = data.length - 1
        if phase.end >= phase.start:
            if phase.previous == "Unknown":
                self.guess_phase(phase, phase.end, data)
            self.create_phase(phase, phases, data)

        return phases
