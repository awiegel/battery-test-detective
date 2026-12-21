"""Module for reading and processing data."""

import datetime
import json
import logging
import os
from pathlib import Path
from typing import Callable, Dict, List, Optional

import numpy as np
import pandas as pd
import scipy.io as sio  # type: ignore
from scipy.signal import medfilt  # type: ignore

from src.objects.data import Data, OptionalData
from src.objects.time import save_timestamp


class Reader:
    """Class for reading and processing data."""

    @staticmethod
    def read_data(path: str, optional: bool = False, smoothing: int = 0) -> Data:
        """Reads a CSV file and process the data.

        :param str path: The path to the data file.
        :param bool optional: If optional columns should be read, defaults to False.
        :param int smoothing: If data should be smoothed, defaults to 0.
        :return Data: An object containing all relevant data.
        """
        if not os.path.exists(path):
            logging.error("Path to file '%s' does not exist.", path)

        reader: Optional[Callable[[str, bool], Data]] = None
        file_extension = Path(path).suffix
        if file_extension == ".csv":
            reader = CsvReader().read_csv
        elif file_extension == ".mat":
            reader = MatReader().read_mat
        else:
            logging.error("Extension '%s' is not supported.", file_extension)

        assert reader is not None
        data = reader(path, optional)

        logging.info(
            "Read data from '%s' with %d entries and %s length.",
            path,
            data.length,
            str(datetime.timedelta(seconds=data.time[-1] - data.time[0])),
        )

        if smoothing > 0:
            if smoothing % 2 == 0:
                smoothing -= 1
            data.current = medfilt(data.current, kernel_size=smoothing)
            data.voltage = medfilt(data.voltage, kernel_size=smoothing)

        return data


class CsvReader:
    """Class for reading and processing CSV data."""

    def __init__(self) -> None:
        """Initializes the CsvReader class."""
        self.time_column_name: str = ""
        self.current_column_name: str = ""
        self.voltage_column_name: str = ""
        self.skip_rows: List[int] = []
        self.optional_data: List[Dict[str, str]] = []

    def _remove_duplicates(self, data_frame: pd.DataFrame) -> pd.DataFrame:
        """Removes duplicate rows from the DataFrame.

        :param pd.DataFrame data_frame: The input DataFrame.
        :return pd.DataFrame: The DataFrame with duplicate rows removed.
        """
        data_frame = data_frame.drop_duplicates(keep=False)

        # create a mask to identify rows where current and voltage are equal to the neighboring rows
        mask = (
            data_frame[self.current_column_name]
            == data_frame[self.current_column_name].shift(1)
        ) & (
            data_frame[self.voltage_column_name]
            == data_frame[self.voltage_column_name].shift(1)
        )

        # remove rows where the mask is True
        data_frame = data_frame[~mask]

        return data_frame

    def _convert_date_to_seconds(self, date: pd.Series) -> pd.Series:
        """Converts a date series to seconds since the first date.

        :param pd.Series date: The date series to be converted.
        :return pd.Series: The converted date series in seconds.
        """
        if isinstance(date.iloc[0], str):
            # convert str to pd.Timestamp in case it is not already
            date = pd.to_datetime(date, format="ISO8601")
        save_timestamp(date.iloc[0])
        return (date - date.iloc[0]).dt.total_seconds()

    def _load_data_profiles(self, path: str, optional: bool) -> None:
        """Loads all data profiles and check if file matches.

        :param str path: The path to the CSV file.
        :param bool optional: If optional columns should be read.
        """
        header = pd.read_csv(path, nrows=0, header=0).columns.tolist()

        with open("config/data_profiles.json", encoding="utf-8") as file:
            data_profiles = json.load(file)

        for data_profile in data_profiles:
            if all(
                name in header
                for name in [
                    data_profile["time_column_name"],
                    data_profile["current_column_name"],
                    data_profile["voltage_column_name"],
                ]
            ):
                self.time_column_name = data_profile["time_column_name"]
                self.current_column_name = data_profile["current_column_name"]
                self.voltage_column_name = data_profile["voltage_column_name"]
                if "skip_rows" in data_profile:
                    self.skip_rows = data_profile["skip_rows"]

                if optional and "optional" in data_profile:
                    self._process_optional_data(data_profile["optional"], header)
                break
        if (
            self.time_column_name == ""
            and self.current_column_name == ""
            and self.voltage_column_name == ""
        ):
            logging.error("CSV file does not match any data profile.")

    def _process_optional_data(
        self, optional_data: List[Dict[str, str]], header: List[str]
    ) -> None:
        """Process optional data from a data profile.

        :param List[Dict[str, str]] optional_data: The list of optional data each consisting of 'column_name', 'display_name' and 'unit'.
        :param List[str] header: The header of the CSV file.
        """
        for optional_column in optional_data:
            if optional_column["column_name"] in header:
                if "display_name" in optional_column and "unit" in optional_column:
                    self.optional_data.append(
                        {
                            "column_name": optional_column["column_name"],
                            "display_name": optional_column["display_name"],
                            "unit": optional_column["unit"],
                        }
                    )
                else:
                    logging.warning(
                        "Optional '%s' found but keys 'display_name' or 'unit' are missing.",
                        optional_column["column_name"],
                    )
            else:
                logging.warning(
                    "Optional '%s' specified in config but is missing in dataset.",
                    optional_column["column_name"],
                )

    def _load_data_to_numpy(self, data_frame: pd.DataFrame) -> Data:
        """Converts the processed DataFrame into a Data object of numpy arrays.

        :param pd.DataFrame data_frame: The processed DataFrame with the configured columns.
        :return Data: An object containing the time, current, voltage, and optional arrays.
        """
        return Data(
            length=len(data_frame),
            time=data_frame[self.time_column_name].to_numpy(),
            current=data_frame[self.current_column_name].to_numpy(),
            voltage=data_frame[self.voltage_column_name].to_numpy(),
            optional=[
                OptionalData(
                    data=data_frame[optional_data["column_name"]].to_numpy(),
                    display_name=optional_data["display_name"],
                    unit=optional_data["unit"],
                )
                for optional_data in self.optional_data
            ],
        )

    def read_csv(self, path: str, optional: bool = False) -> Data:
        """Reads a CSV file and process the data.

        :param str path: The path to the CSV file.
        :param bool optional: If optional columns should be read, defaults to False.
        :return Data: An object containing all relevant data.
        """
        self._load_data_profiles(path, optional)

        data_frame = pd.read_csv(
            path,
            skiprows=self.skip_rows,
            parse_dates=[self.time_column_name],
            usecols=[
                self.time_column_name,
                self.current_column_name,
                self.voltage_column_name,
            ]
            + [optional_data["column_name"] for optional_data in self.optional_data],
            dtype={
                self.time_column_name: str,
                self.current_column_name: float,
                self.voltage_column_name: float,
                **{
                    optional_data["column_name"]: float
                    for optional_data in self.optional_data
                },
            },
        )

        data_frame = self._remove_duplicates(data_frame)

        data_frame[self.time_column_name] = self._convert_date_to_seconds(
            data_frame[self.time_column_name]
        )

        return self._load_data_to_numpy(data_frame)


class MatReader:
    """Class for reading and processing MAT data."""

    @staticmethod
    def _convert_date_to_seconds(date: np.ndarray) -> np.ndarray:
        """Converts a date numpy array to seconds since the first date.

        :param np.ndarray date: The date numpy array to be converted.
        :return np.ndarray: The converted date numpy array in seconds.
        """
        return date - np.min(date)

    @staticmethod
    def _convert_current_to_correct_scale(current: np.ndarray) -> np.ndarray:
        """Converts a current numpy array to correct scale.

        :param np.ndarray current: The current numpy array to be converted.
        :return np.ndarray: The converted current numpy array in seconds.
        """
        return current / 100

    def read_mat(self, path: str, _optional: bool = False) -> Data:
        """Reads a MAT file and process the data.

        :param str path: The path to the MAT file.
        :param bool _optional: If optional columns should be read, defaults to False. (unused)
        :return Data: An object containing all relevant data.
        """
        mat = sio.loadmat(path)

        time_array = self._convert_date_to_seconds(
            mat["diga"][0][0][0]["Zeit"][0][0][0]
        )
        current_array = self._convert_current_to_correct_scale(
            mat["diga"][0][0][0]["Strom"][0][0][0]
        )
        voltage_array = mat["diga"][0][0][0]["Spannung"][0][0][0]

        return Data(
            length=len(mat["diga"][0][0][0][0][0][0][0]),
            time=time_array,
            current=current_array,
            voltage=voltage_array,
        )
