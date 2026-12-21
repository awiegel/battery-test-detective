"""Module for numba optimized functions compiled ahead-of-time (AOT)."""

import math
import platform

import numpy as np
from numba import njit  # type: ignore
from numba.pycc import CC  # type: ignore

file_name: str = "numba_optimized"
cc = CC(file_name)

cc.verbose = True

if platform.system() == "Windows":
    cc.output_file = f"{file_name}.pyd"
else:
    cc.output_file = f"{file_name}.so"


@njit(
    signature_or_function="float64(Array(float64, 1, 'C', False, aligned=True), int64, int64, int64)",
    fastmath=True,
)
@cc.export(
    exported_name=f"{file_name}_ptp_1d",
    sig="float64(Array(float64, 1, 'C', False, aligned=True), int64, int64, int64)",
)
def numba_optimized_ptp_1d(
    array: np.ndarray, phase_start: int, phase_end: int, skip_value: int
) -> float:
    """Returns the numpy ptp of the array between the start and end index.

    :param np.ndarray array: The numpy array.
    :param int phase_start: The start index of the phase.
    :param int phase_end: The end index of the phase.
    :param int skip_value: The values to skip.
    :return float: The numpy ptp of the array.
    """
    return np.ptp(array[phase_start + skip_value : phase_end + 1])


@njit(
    signature_or_function="float64(Array(float64, 1, 'C', False, aligned=True), Array(float64, 1, 'C', False, aligned=True), int64, int64, int64)",
    fastmath=True,
)
@cc.export(
    exported_name=f"{file_name}_ptp_2d",
    sig="float64(Array(float64, 1, 'C', False, aligned=True), Array(float64, 1, 'C', False, aligned=True), int64, int64, int64)",
)
def numba_optimized_ptp_2d(
    array_1: np.ndarray,
    array_2: np.ndarray,
    phase_start: int,
    phase_end: int,
    skip_value: int,
) -> float:
    """Returns the numpy ptp of the multiplied arrays between the start and end index.

    :param np.ndarray array_1: The first numpy array to be multiplied.
    :param np.ndarray array_2: The second numpy array to be multiplied.
    :param int phase_start: The start index of the phase.
    :param int phase_end: The end index of the phase.
    :param int skip_value: The values to skip.
    :return float: The numpy ptp of the multiplied arrays.
    """
    return np.ptp(
        array_1[phase_start + skip_value : phase_end + 1]
        * array_2[phase_start + skip_value : phase_end + 1]
    )


@cc.export(
    exported_name=f"{file_name}_get_skip_value",
    sig="int64(Array(float64, 1, 'C', False, aligned=True), int64, int64, float64)",
)
def numba_optimized_get_skip_value(
    time: np.ndarray, phase_start: int, index: int, skip_factor: float
) -> int:
    """Returns the skip value based on the number of values and the skip factor.

    :param np.ndarray time: The time values.
    :param int phase_start: The start index of the phase.
    :param int index: The current index.
    :param float skip_factor: The percentage of values to skip.
    :return int: The values to skip.
    """
    skip_value: int = 0
    if index - phase_start > 1:
        time_diff: float = time[index] - time[phase_start]
        skip_time: float = time_diff * skip_factor
        skip_index: int = int(np.searchsorted(time, time[phase_start] + skip_time))
        skip_value = skip_index - phase_start - 1
    return skip_value


@cc.export(
    exported_name=f"{file_name}_average",
    sig="float64(Array(float64, 1, 'C', False, aligned=True), Array(float64, 1, 'C', False, aligned=True))",
)
def numba_optimized_average(array: np.ndarray, time_array: np.ndarray) -> float:
    """Returns the weighted average of the array between the start and end index.

    :param np.ndarray array: The array to calculate the average.
    :param np.ndarray time_array: The time array to calculate the weights.
    :return float: The weighted average of the array.
    """
    time_diff = np.diff(time_array)
    half_diff_sum = time_diff[:-1] + time_diff[1:]

    weights = np.empty(len(time_array), dtype=np.float64)
    weights[0] = time_diff[0] / 2
    weights[-1] = time_diff[-1] / 2
    weights[1:-1] = half_diff_sum / 2

    return (
        np.average(array, weights=weights)
        if np.sum(weights) > 0.0
        else np.average(array)
    )


@cc.export(exported_name=f"{file_name}_round", sig="float64(float64, int64)")
def numba_optimized_round(value: float, decimal_places: int) -> float:
    """Returns the rounded value.

    :param float value: The value to round.
    :param int decimal_places: The decimal places to round.
    :return float: The rounded value.
    """
    return round(value, decimal_places)


@cc.export(
    exported_name=f"{file_name}_std",
    sig="float64(Array(float64, 1, 'C', False, aligned=True), Array(float64, 1, 'C', False, aligned=True), int64, int64)",
)
def numba_optimized_std(
    array: np.ndarray, time_array: np.ndarray, phase_start: int, phase_end: int
) -> float:
    """Returns the standard deviation.

    :param np.ndarray array: The numpy array.
    :param np.ndarray time_array: The time array to calculate the weights.
    :param int phase_start: The start index of the phase.
    :param int phase_end: The end index of the phase.
    :return float: The numpy standard deviation of the array.
    """
    time_diff = np.diff(time_array[phase_start : phase_end + 1])
    half_diff_sum = time_diff[:-1] + time_diff[1:]

    weights = np.empty(len(time_array[phase_start : phase_end + 1]), dtype=np.float64)
    weights[0] = time_diff[0] / 2
    weights[-1] = time_diff[-1] / 2
    weights[1:-1] = half_diff_sum / 2

    return (
        np.sqrt(
            np.average(
                (
                    array[phase_start : phase_end + 1]
                    - np.average(array[phase_start : phase_end + 1], weights=weights)
                )
                ** 2,
                weights=weights,
            )
        )
        if np.sum(weights) > 0.0
        else np.std(array[phase_start : phase_end + 1])
    )


@cc.export(
    exported_name=f"{file_name}_std_2d",
    sig="float64(Array(float64, 1, 'C', False, aligned=True), Array(float64, 1, 'C', False, aligned=True), Array(float64, 1, 'C', False, aligned=True), int64, int64)",
)
def numba_optimized_std_2d(
    array_1: np.ndarray,
    array_2: np.ndarray,
    time_array: np.ndarray,
    phase_start: int,
    phase_end: int,
) -> float:
    """Returns the standard deviation.

    :param np.ndarray array_1: The first numpy array to be multiplied.
    :param np.ndarray array_2: The second numpy array to be multiplied.
    :param np.ndarray time_array: The time array to calculate the weights.
    :param int phase_start: The start index of the phase.
    :param int phase_end: The end index of the phase.
    :return float: The numpy standard deviation of the array.
    """
    time_diff = np.diff(time_array[phase_start : phase_end + 1])
    half_diff_sum = time_diff[:-1] + time_diff[1:]

    weights = np.empty(len(time_array[phase_start : phase_end + 1]), dtype=np.float64)
    weights[0] = time_diff[0] / 2
    weights[-1] = time_diff[-1] / 2
    weights[1:-1] = half_diff_sum / 2

    return (
        np.sqrt(
            np.average(
                (
                    (
                        array_1[phase_start : phase_end + 1]
                        * array_2[phase_start : phase_end + 1]
                    )
                    - np.average(
                        array_1[phase_start : phase_end + 1]
                        * array_2[phase_start : phase_end + 1],
                        weights=weights,
                    )
                )
                ** 2,
                weights=weights,
            )
        )
        if np.sum(weights) > 0.0
        else np.std(
            array_1[phase_start : phase_end + 1] * array_2[phase_start : phase_end + 1]
        )
    )


@cc.export(
    exported_name=f"{file_name}_snr_db_amplitude", sig="float64(float64, float64)"
)
def numba_optimized_snr_db_amplitude(signal: float, noise: float) -> float:
    """Calculates the Signal-to-Noise Ratio (SNR) in dB for amplitudes.

    :param float signal: The signal of the amplitude.
    :param float noise: The noise of the amplitude.
    :return float: The Signal-to-Noise Ratio (SNR) in dB.
    """
    return 10 * math.log10((signal / noise) ** 2) if noise != 0 else 0


@cc.export(exported_name=f"{file_name}_snr_db_power", sig="float64(float64, float64)")
def numba_optimized_snr_db_power(signal: float, noise: float) -> float:
    """Calculates the Signal-to-Noise Ratio (SNR) in dB for power.

    :param float signal: The signal of the power.
    :param float noise: The noise of the power.
    :return float: The Signal-to-Noise Ratio (SNR) in dB.
    """
    return 10 * math.log10(signal / noise) if noise != 0 else 0


@cc.export(
    exported_name=f"{file_name}_is_cc_phase",
    sig="boolean(Array(float64, 1, 'C', False, aligned=True), float64, int64, int64, int64)",
)
def numba_optimized_is_cc_phase(
    array: np.ndarray,
    threshold: float,
    phase_start: int,
    phase_end: int,
    skip_value: int = 0,
) -> bool:
    """Checks if the phase is a CC phase.

    :param np.ndarray array: The current array.
    :param float threshold: The threshold for a CC phase.
    :param int phase_start: The start index of the phase.
    :param int phase_end: The end index of the phase.
    :param int skip_value: The number of values to skip, defaults to 0
    :return bool: If phase is a CC phase.
    """
    return (
        numba_optimized_ptp_1d(array, phase_start, phase_end, skip_value) <= threshold
    )


@cc.export(
    exported_name=f"{file_name}_is_cv_phase",
    sig="boolean(Array(float64, 1, 'C', False, aligned=True), float64, int64, int64, int64)",
)
def numba_optimized_is_cv_phase(
    array: np.ndarray,
    threshold: float,
    phase_start: int,
    phase_end: int,
    skip_value: int = 0,
) -> bool:
    """Checks if the phase is a CV phase.

    :param np.ndarray array: The voltage array.
    :param float threshold: The threshold for a CV phase.
    :param int phase_start: The start index of the phase.
    :param int phase_end: The end index of the phase.
    :param int skip_value: The number of values to skip, defaults to 0
    :return bool: If phase is a CV phase.
    """
    return (
        numba_optimized_ptp_1d(array, phase_start, phase_end, skip_value) <= threshold
    )


@cc.export(
    exported_name=f"{file_name}_is_cp_phase",
    sig="boolean(Array(float64, 1, 'C', False, aligned=True), Array(float64, 1, 'C', False, aligned=True), float64, int64, int64, int64)",
)
def numba_optimized_is_cp_phase(  # pylint: disable=R0913 # number of arguments is okay here.
    array_1: np.ndarray,
    array_2: np.ndarray,
    threshold: float,
    phase_start: int,
    phase_end: int,
    skip_value: int = 0,
) -> bool:
    """Checks if the phase is a CP phase.

    :param np.ndarray array_1: The current array.
    :param np.ndarray array_2: The voltage array.
    :param float threshold: The threshold for a CP phase.
    :param int phase_start: The start index of the phase.
    :param int phase_end: The end index of the phase.
    :param int skip_value: The number of values to skip, defaults to 0
    :return bool: If phase is a CP phase.
    """
    return (
        numba_optimized_ptp_2d(array_1, array_2, phase_start, phase_end, skip_value)
        <= threshold
    )


@cc.export(
    exported_name=f"{file_name}_guess_phase",
    sig="string(Array(float64, 1, 'C', False, aligned=True), float64, Array(float64, 1, 'C', False, aligned=True),float64, int64, int64, int64)",
)
def numba_optimized_guess_phase(  # pylint: disable=R0913 # number of arguments is okay here.
    array_1: np.ndarray,
    threshold_1: float,
    array_2: np.ndarray,
    threshold_2: float,
    phase_start: int,
    phase_end: int,
    skip_value: int = 0,
) -> str:
    """Checks if the phase is a CP phase.

    :param np.ndarray array_1: The current array.
    :param float threshold_1: The threshold for a CC phase.
    :param np.ndarray array_2: The voltage array.
    :param float threshold_2: The threshold for a CV phase.
    :param int phase_start: The start index of the phase.
    :param int phase_end: The end index of the phase.
    :param int skip_value: The number of values to skip, defaults to 0
    :return bool: If phase is a CP phase.
    """
    return (
        "CC"
        if numba_optimized_ptp_1d(array_1, phase_start, phase_end - 1, skip_value)
        / threshold_1
        <= numba_optimized_ptp_1d(array_2, phase_start, phase_end - 1, skip_value)
        / threshold_2
        else "CV"
    )


def numba_compile():
    """Main entry point for the compilation."""
    cc.compile()


if __name__ == "__main__":
    numba_compile()
