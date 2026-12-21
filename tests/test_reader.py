"""Test module for reading data files."""

import unittest

import numpy as np

from src.reader import CsvReader


class TestCsvReader(unittest.TestCase):
    """Test class for reading CSV data.

    :param _type_ unittest: TestCase parent class from the unittest module.
    """

    def test_read_synthetic_fixture(self) -> None:
        """Test that the synthetic fixture is read with time starting at zero and signed current."""
        data = CsvReader().read_csv("tests/fixtures/synthetic_cycle.csv")

        self.assertGreater(data.length, 0)
        self.assertEqual(data.time[0], 0)
        self.assertTrue(np.all(np.diff(data.time) >= 0))
        self.assertGreater(data.current.max(), 0)
        self.assertLess(data.current.min(), 0)
