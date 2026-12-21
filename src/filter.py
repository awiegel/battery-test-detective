"""Module for filtering phases."""

from typing import List

from src.objects.phase import Phase


class Filter:
    """Class for filtering phases."""

    @staticmethod
    def filter_phases_by_name(
        phases: List[Phase], name: str = "Unknown"
    ) -> List[Phase]:
        """Filters all phases by name.

        :param List[Phase] phases: The found phases.
        :param str name: The name for phases to filter out, defaults to Unknown
        :return List[Phase]: The filtered phases.
        """
        phases = [phase for phase in phases if phase.name != name]
        return phases

    @staticmethod
    def filter_phases_by_time(phases: List[Phase], time_s: int = 5) -> List[Phase]:
        """Filter all phases that are shorter than the given time.

        :param List[Phase] phases: The found phases.
        :param int time_s: The allowed time for phases, defaults to 5
        :return List[Phase]: The filtered phases
        """
        phases = [phase for phase in phases if phase.time.duration >= time_s]
        return phases

    @staticmethod
    def filter_phases_by_quality(phases: List[Phase], quality: int = 40) -> List[Phase]:
        """Filter all phases that quality is worse than the specified value.

        :param List[Phase] phases: The found phases.
        :param int quality: The allowed quality for phases, defaults to 40 (below excellent)
        :return List[Phase]: The filtered phases
        """
        phases = [
            phase
            for phase in phases
            if phase.quality is not None and phase.quality.raw >= quality
        ]
        return phases
