"""Module for logging data created during program runtime."""

import logging
import os
import sys


class Logger:
    """Class for logging data created during program runtime."""

    def __init__(
        self, log_info: bool = True, log_path: str = "artifacts/log.log"
    ) -> None:
        """Initializes the logger class.

        :param bool log_info: If info messages should be logged, defaults to True.
        :param str log_path: Path to the log file, defaults to 'artifacts/log.log'.
        """
        # Check if the directory exists, if not, create it
        log_directory = os.path.dirname(log_path)
        if not os.path.exists(log_directory):
            os.makedirs(log_directory)

        # create the logger
        self.logger = logging.getLogger()

        if log_info:
            self.logger.setLevel(logging.INFO)
        else:
            self.logger.setLevel(logging.WARNING)

        # create a formatter for the log messages
        formatter = logging.Formatter("%(asctime)s - %(levelname)s - %(message)s")

        # create a handler for the console output
        console_handler = logging.StreamHandler()
        console_handler.setFormatter(formatter)

        # create a handler for the file output
        file_handler = logging.FileHandler(
            filename=log_path, mode="w", encoding="utf-8"
        )
        file_handler.setFormatter(formatter)

        # add handlers to the logger
        self.logger.addHandler(console_handler)
        self.logger.addHandler(file_handler)
        self.logger.addHandler(self.ExitOnError())

    class ExitOnError(logging.Handler):
        """Handler that exits on error."""

        def emit(self, record: logging.LogRecord) -> None:
            """Exits on logged error.

            :param logging.LogRecord record: The record of the log.
            """
            if record.levelno >= logging.ERROR:
                sys.exit("Program exited with error.")
