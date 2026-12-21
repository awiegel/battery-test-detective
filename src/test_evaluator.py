"""Module for evaluating tests."""

import importlib
import logging
import sys
from typing import List, Optional, Union

from src.objects.data import Data
from src.objects.objective import Objective
from src.objects.phase import Phase


class TestEvaluator:
    """Class for evaluating tests."""

    def __init__(self, data: Data) -> None:
        """Initializes the TestEvaluator class.

        :param Data data: The data.
        """
        self.data: Data = data

    def _import_objective(self, objective: str) -> Optional[type]:
        """Imports the objective module and class.

        :param str objective: The objective.
        :return Optional[type]: The imported objective class.
        """
        if not objective:
            return None

        config_path: str = "config"
        if config_path not in sys.path:
            sys.path.append(config_path)
        module_name: str = f"objectives.{objective.lower()}"

        try:
            module = importlib.import_module(module_name)
        except ModuleNotFoundError:
            logging.warning("Module '%s' not found", module_name)
            return None
        try:
            objective_class = getattr(module, objective)
        except AttributeError:
            logging.warning("Class '%s' not found", objective)
            return None

        return objective_class

    def calculate_objectives(  # pylint: disable=W9015 # parameter is in documentation.
        self, objective: Union[str, List[str]], test_phases: List[List[Phase]]
    ) -> List[List[Optional[Objective]]]:
        """Calculates the objective value.

        :param Union[str, List[str]] objective: The objective.
        :param List[List[Phase]] test_phases: List of all test phases.
        :return List[List[Optional[Objective]]]: The objectives of all tests.
        """

        if isinstance(objective, str):
            objective = [objective]

        objectives: List[List[Optional[Objective]]] = [
            [None] * len(test_phases) for _ in range(len(objective))
        ]

        for obj_index, obj in enumerate(objective):
            objective_class_prototype: Optional[type] = self._import_objective(obj)

            if objective_class_prototype is not None:
                try:
                    objective_class = objective_class_prototype(self.data)
                except TypeError:
                    logging.warning(
                        "Method __init__ in class '%s' called with wrong arguments",
                        objective,
                    )
                    return objectives

                try:
                    for index, test_phase in enumerate(test_phases):
                        objectives[obj_index][index] = objective_class.calculate(
                            test_phase
                        )
                except AttributeError:
                    logging.warning("Method calculate in class '%s' not found", obj)
                except TypeError:
                    logging.warning(
                        "Method calculate in class '%s' called with wrong arguments",
                        obj,
                    )
        return objectives
