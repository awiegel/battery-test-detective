"""Test module for the outputter functions."""

import unittest

from src.outputter import _build_header


class TestBuildHeader(unittest.TestCase):
    """Test class for building the phase table header.

    :param _type_ unittest: TestCase parent class from the unittest module.
    """

    def test_header_without_quality_or_optional(self) -> None:
        """Test that the base header has no quality columns when no quality is given."""
        header = _build_header(False, False, ())

        self.assertEqual(len(header), 14)
        self.assertNotIn("quality", header.get_level_values(0))

    def test_header_with_quality_level_and_optional(self) -> None:
        """Test that quality level and each optional entry add their columns."""
        header = _build_header(True, True, ("Energy",))

        self.assertEqual(len(header), 14 + 2 + 4)
        self.assertIn(("quality", "level"), header)
        self.assertEqual(header[-1], ("Energy", "delta"))
