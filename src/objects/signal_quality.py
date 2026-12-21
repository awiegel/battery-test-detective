"""Module containing the enum class representing the quality level of a phase and the mapping of SNR dB to signal quality."""

from dataclasses import dataclass
from enum import Enum
from typing import Optional


@dataclass
class Quality:
    """Class representing the quality object."""

    raw: float
    level: Optional[str] = None


class SignalQuality(Enum):
    """Enum class representing the quality level of a phase."""

    EXCELLENT = "Excellent"
    GOOD = "Good"
    FAIR = "Fair"
    POOR = "Poor"
    NO = "No"
    ERROR = "Error"


SNR_DB_TO_QUALITY_MAP = {
    (40, float("inf")): SignalQuality.EXCELLENT,
    (25, 40): SignalQuality.GOOD,
    (15, 25): SignalQuality.FAIR,
    (10, 15): SignalQuality.POOR,
    (5, 10): SignalQuality.NO,
    (float("-inf"), 5): SignalQuality.ERROR,
}
