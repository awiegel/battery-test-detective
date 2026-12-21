import numpy as np
from _typeshed import Incomplete

file_name: str
cc: Incomplete

def numba_optimized_ptp_1d(
    array: np.ndarray, phase_start: int, phase_end: int, skip_value: int
) -> float: ...
def numba_optimized_ptp_2d(
    array_1: np.ndarray,
    array_2: np.ndarray,
    phase_start: int,
    phase_end: int,
    skip_value: int,
) -> float: ...
def numba_optimized_get_skip_value(
    time: np.ndarray, phase_start: int, index: int, skip_factor: float
) -> int: ...
def numba_optimized_average(array: np.ndarray, time_array: np.ndarray) -> float: ...
def numba_optimized_round(value: float, decimal_places: int) -> float: ...
def numba_optimized_std(
    array: np.ndarray, time_array: np.ndarray, phase_start: int, phase_end: int
) -> float: ...
def numba_optimized_std_2d(
    array_1: np.ndarray,
    array_2: np.ndarray,
    time_array: np.ndarray,
    phase_start: int,
    phase_end: int,
) -> float: ...
def numba_optimized_snr_db_amplitude(signal: float, noise: float) -> float: ...
def numba_optimized_snr_db_power(signal: float, noise: float) -> float: ...
def numba_optimized_is_cc_phase(
    array: np.ndarray,
    threshold: float,
    phase_start: int,
    phase_end: int,
    skip_value: int = ...,
) -> bool: ...
def numba_optimized_is_cv_phase(
    array: np.ndarray,
    threshold: float,
    phase_start: int,
    phase_end: int,
    skip_value: int = ...,
) -> bool: ...
def numba_optimized_is_cp_phase(
    array_1: np.ndarray,
    array_2: np.ndarray,
    threshold: float,
    phase_start: int,
    phase_end: int,
    skip_value: int = ...,
) -> bool: ...
def numba_optimized_guess_phase(
    array_1: np.ndarray,
    threshold_1: float,
    array_2: np.ndarray,
    threshold_2: float,
    phase_start: int,
    phase_end: int,
    skip_value: int = ...,
) -> str: ...
