"""Module for interpreting quality of phases."""

from typing import List

from src.numba_optimized import (  # pylint: disable=E0611 # numba functions are compiled ahead of time and not found by pylint.
    numba_optimized_snr_db_amplitude,
    numba_optimized_snr_db_power,
    numba_optimized_std,
    numba_optimized_std_2d,
)
from src.objects.data import Data
from src.objects.phase import Phase
from src.objects.signal_quality import SNR_DB_TO_QUALITY_MAP, Quality, SignalQuality


class PhaseQualityInterpreter:
    """Class for interpreting quality of phases."""

    def __init__(self, data: Data, mapping: bool) -> None:
        """Initializes the PhaseQualityInterpreter class.

        :param Data data: The data containing time, current, voltage and optional values.
        :paran mapping bool: If the mapping of db to different levels should be used.
        """
        self.data: Data = data
        self.mapping: bool = mapping

    def interpret_phase_quality(self, phases: List[Phase]) -> None:
        """Interprets the quality of all phases. Calculates the Signal-to-Noise Ratio (SNR) for each phase in dB and maps it to a signal quality value.

        :param List[Phase] phases: The found phases.
        """
        for phase in phases:
            if phase.name == "CC":
                self._interpret_cc_phase(phase)
            elif phase.name == "CV":
                self._interpret_cv_phase(phase)
            elif phase.name == "CP":
                self._interpret_cp_phase(phase)
            elif phase.name == "P":
                self._interpret_p_phase(phase)
            else:
                self._interpret_unknown_phase(phase)

    def _interpret_cc_phase(self, phase: Phase) -> None:
        """Interprets the quality of a CC phase. Calculates the Signal-to-Noise Ratio (SNR) for each phase in dB and maps it to a signal quality value.

        :param Phase phase: The found CC phase.
        """
        signal = phase.current.mean
        noise: float = numba_optimized_std(
            self.data.current, self.data.time, phase.index_start, phase.index_end
        )

        snr: float = numba_optimized_snr_db_amplitude(signal, noise)
        self._store_snr_in_phase(snr, phase)

    def _interpret_cv_phase(self, phase: Phase) -> None:
        """Interprets the quality of a CV phase. Calculates the Signal-to-Noise Ratio (SNR) for each phase in dB and maps it to a signal quality value.


        :param Phase phase: The found CV phase.
        """
        signal: float = phase.voltage.mean
        noise: float = numba_optimized_std(
            self.data.voltage, self.data.time, phase.index_start, phase.index_end
        )

        snr: float = numba_optimized_snr_db_amplitude(signal, noise)
        self._store_snr_in_phase(snr, phase)

    def _interpret_cp_phase(self, phase: Phase) -> None:
        """Interprets the quality of a CP phase. Calculates the Signal-to-Noise Ratio (SNR) for each phase in dB and maps it to a signal quality value.

        :param Phase phase: The found CP phase.
        """
        signal: float = phase.current.mean * phase.voltage.mean
        noise: float = numba_optimized_std_2d(
            self.data.current,
            self.data.voltage,
            self.data.time,
            phase.index_start,
            phase.index_end,
        )

        snr: float = numba_optimized_snr_db_power(signal, noise)
        self._store_snr_in_phase(snr, phase)

    def _interpret_p_phase(self, phase: Phase) -> None:
        """Interprets the quality of a P phase. Calculates the Signal-to-Noise Ratio (SNR) for each phase in dB and maps it to a signal quality value.

        :param Phase phase: The found P phase.
        """
        self._store_snr_in_phase(float("inf"), phase)

    def _interpret_unknown_phase(self, phase: Phase) -> None:
        """Interprets the quality of an unknown phase. Calculates the Signal-to-Noise Ratio (SNR) for each phase in dB and maps it to a signal quality value.

        :param Phase phase: The found unknown phase.
        """
        self._store_snr_in_phase(float("-inf"), phase)

    @staticmethod
    def _map_db_to_signal_quality(snr_db: float) -> str:
        """Maps the Signal-to-Noise Ratio (SNR) for each phase in dB and maps it to a signal quality value.

        :param float snr_db: The Signal-to-Noise Ratio (SNR) in dB.
        :return str: The mapped signal quality value.
        """
        return next(
            (
                quality_level.value
                for snr_range, quality_level in SNR_DB_TO_QUALITY_MAP.items()
                if snr_range[0] < snr_db <= snr_range[1]
            ),
            SignalQuality.ERROR.value,
        )

    def _store_snr_in_phase(self, snr: float, phase: Phase) -> None:
        """Stores the Signal-to-Noise Ratio (SNR) in the specified phase.

        :param float snr: The Signal-to-Noise Ratio (SNR) in dB.
        :param Phase phase: The phase to store the SNR in.
        """
        phase.quality = Quality(
            raw=round(snr, 2),
            level=self._map_db_to_signal_quality(snr) if self.mapping else None,
        )
