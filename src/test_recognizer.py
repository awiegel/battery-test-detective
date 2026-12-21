"""Module for recognizing tests."""

import logging
import re
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple, Union

import numpy as np
from dataclasses_json import dataclass_json

from src.objects.data import Data
from src.objects.objective import Objective
from src.objects.phase import Phase
from src.objects.test import Test
from src.test_evaluator import TestEvaluator


@dataclass_json
@dataclass
class TestConfig:
    """Class representing an entry of the test configuration."""

    name: str
    pattern: str
    precondition: str = ""
    objective: Union[str, List[str]] = ""
    variables: Optional[Dict[str, Union[int, List[int]]]] = None

    @classmethod
    def load_from_json(cls, json_data: str) -> List["TestConfig"]:
        """Loads the test configuration from json.

        :param str json_data: The json data as string.
        :return List[TestConfig]: The loaded test configuration.
        """
        return cls.schema().loads(  # type: ignore # pylint: disable=E1101 # false positive, schema() is added dynamically by dataclass_json decorator.
            json_data, many=True
        )


@dataclass
class AllowedSubstrings:
    """Class representing allowed substrings for the pattern in the test configuration."""

    phases: List[str]
    symbols: List[str]
    conditions_phase: List[str]
    conditions_global: List[str]
    optional_data: List[str]

    def get_combined_list(self) -> List[str]:
        """Combine all lists of allowed substrings into one.

        :return List[str]: The combined list of all allowed substrings.
        """
        return (
            self.phases
            + self.symbols
            + self.conditions_phase
            + self.conditions_global
            + self.optional_data
        )

    def is_substring_allowed(self, substring: str) -> bool:
        """Check if the substring is allowed.

        :param str substring: The substring to be checked.
        :return bool: If the substring is allowed.
        """
        return not any(substring in item for item in self.get_combined_list())


@dataclass
class FinalTest:
    """Class representing a final test."""

    phase_name: str
    condition: Optional[str]


@dataclass
class SubTest:
    """Class representing a sub test."""

    sub_test: Union[List["SubTest"], FinalTest]
    modifier: str


@dataclass
class TestIndex:
    """Class representing a test index."""

    modifier: str
    index: int = 0
    optional: bool = False
    repeats: int = 0


class RegexParser:
    """Class for parsing the regex from the test configurations."""

    def __init__(self, allowed_substrings: AllowedSubstrings, data: Data) -> None:
        """Initializes the TestRecognizer class.

        :param AllowedSubstrings allowed_substrings: The allowed substrings.
        :param Data data: The data.
        """
        self.allowed_substrings: AllowedSubstrings = allowed_substrings
        self.data: Data = data
        self.voltage_global_max: float = 0.0
        self.voltage_global_min: float = 0.0
        self.current_global_max: float = 0.0
        self.current_global_min: float = 0.0

    def build_regex_and_convert_to_groups(  # pylint: disable=W9015 # parameter is documented.
        self,
        regex: str,
        phase: Phase,
        variables: Optional[Dict[str, Union[int, List[int]]]] = None,
    ) -> List[SubTest]:
        """Builds the regex and converts it to internal groups.

        :param str regex: The regex-string or pattern-string.
        :param Phase phase: Phase object required for condition evaluation.
        :param Optional[Dict[str, Union[int, List[int]]]] variables: Optional variables defined in the user configuration and used inside the conditions, defaults to None
        :return List[SubTest]: The list of internal groups converted from the regex-string.
        """
        regex = self._convert_to_python_syntax(regex)
        regex = self._wrap_string(regex)

        groups: List[Tuple[str, str]] = self._split_string_into_groups(regex)

        phases: List[SubTest] = self.recursively_process_groups(
            groups, phase, variables
        )
        return phases

    def _convert_to_python_syntax(self, pattern: str) -> str:
        """Converts the pattern to python syntax.

        :param str pattern: The pattern-string.
        :return str: The converted pattern-string in python syntax.
        """
        pattern = pattern.replace("&&", "and")
        pattern = pattern.replace("||", "or")
        pattern = pattern.replace("!", "not")
        return pattern

    @staticmethod
    def _wrap_string(string: str) -> str:
        """Wraps the string with parentheses.

        :param str string: The string to be wrapped.
        :return str: The wrapped string.
        """
        pattern: str = r"(\((?:\w+{[^}]+}|\w+)\)|\w+{[^}]+}|\w+)"
        wrapped_string: str = re.sub(
            pattern,
            lambda match: match.group(0)
            if match.group(0).startswith("(")
            else f"({match.group(0)})",
            string,
        )
        return wrapped_string

    def _split_string_into_groups(self, string: str) -> List[Tuple[str, str]]:
        """Splits the string into groups.

        :param str string: The regex-string to be split.
        :return List[Tuple[str, str]]: The list of groups.
        """
        groups: List[Tuple[str, str]] = []
        current_group: str = ""
        stack: List[str] = []
        index: int = 0
        while index < len(string):
            char: str = string[index]
            if char == "(":
                stack.append(char)
                current_group += char
            elif char == ")":
                stack.pop()
                current_group += char
                if not stack:
                    if index < len(string) - 1 and string[index + 1] != " ":
                        current_group += string[index + 1]
                        index += 1
                    groups.append(self._add_modifier(current_group))
                    current_group = ""
                    index += 1
            else:
                current_group += char
            index += 1

        return groups

    def _add_modifier(self, string: str) -> Tuple[str, str]:
        """Adds the modifier to the group.

        :param str string: The group-string.
        :return Tuple[str, str]: The group with modifier.
        """
        group_with_modifier: Tuple[str, str] = ("", "")
        if string[-1] != ")":
            group_with_modifier = (string[1:-2], string[-1])  # with modifier
        else:
            group_with_modifier = self.__process_group_with_parentheses(string)
        return group_with_modifier

    def __process_group_with_parentheses(self, string: str) -> Tuple[str, str]:
        """Processes groups with parentheses.

        :param str string: The group-string.
        :return Tuple[str, str]: The group with modifier.
        """
        start_index: int = string.find("|")
        if (
            start_index == -1
            or (
                sum(1 for char in string[:start_index] if char == "(")
                - sum(1 for char in string[:start_index] if char == ")")
            )
            != 1
        ):
            return (string[1:-1], "")

        return self.__extract_alternatives(string)

    def __extract_alternatives(self, string: str) -> Tuple[str, str]:
        """Extracts the alternatives from the group.

        :param str string: The group-string.
        :return Tuple[str, str]: The group with alternative modifier.
        """
        alternatives: List[str] = []
        count: int = 0
        alternative: str = ""

        for char in string:
            if char == "(":
                count += 1
                if count > 1:
                    alternative += char
            elif char == ")":
                count -= 1
                if count > 0:
                    alternative += char
            elif char == "|" and count == 1:
                alternatives.append("(" + alternative.strip() + ")")
                alternative = ""
            else:
                alternative += char

            if count == 0:
                alternatives.append("(" + alternative.strip() + ")")
                alternative = ""

        return (" ".join(alternatives), "!")

    def recursively_process_groups(  # pylint: disable=W9015 # parameter is documented.
        self,
        groups: List[Tuple[str, str]],
        phase: Phase,
        variables: Optional[Dict[str, Union[int, List[int]]]] = None,
    ) -> List[SubTest]:
        """Recursively processes the groups.

        :param List[Tuple[str, str]] groups: The list of groups.
        :param Phase phase: Phase object required for condition evaluation.
        :param Optional[Dict[str, Union[int, List[int]]]] variables: Optional variables defined in the user configuration and used inside the conditions, defaults to None.
        :return List[SubTest]: The list of internal groups converted from the regex-string.
        """
        result: List[SubTest] = []
        for group in groups:
            if re.search(r"\(|\)", group[0]):
                new_group_tuple: List[Tuple[str, str]] = self._split_string_into_groups(
                    group[0]
                )
                new_subgroup: List[SubTest] = self.recursively_process_groups(
                    new_group_tuple, phase, variables
                )
                new_group = SubTest(new_subgroup, modifier=group[1])
            else:
                pattern: str = r"(\w+)(?:{([^}]+?)})?"
                match: Optional[re.Match[str]] = re.match(pattern, group[0])
                if match is not None:
                    phase_name: str = match.group(1)
                    condition: str = match.group(2)
                    if condition:
                        condition = self._convert_string_to_condition(
                            condition, variables
                        )
                        self._check_if_condition_is_valid(condition, phase)
                    new_group = SubTest(
                        sub_test=FinalTest(phase_name, condition), modifier=group[1]
                    )
                else:
                    logging.warning("Problems with pattern %s", group[0])
            result.append(new_group)

        return result

    def _convert_string_to_condition(
        self,
        condition: str,
        variables: Optional[Dict[str, Union[int, List[int]]]] = None,
    ) -> str:
        """Maps the variables inside the conditions into the internal variables.

        :param str condition: The condition-string.
        :param Optional[Dict[str, Union[int, List[int]]]] variables: Optional variables defined in the user configuration and used inside the conditions, defaults to None
        :return str: The converted condition-string.
        """
        for allowed_condition_phase in self.allowed_substrings.conditions_phase:
            condition = condition.replace(
                allowed_condition_phase, f"phase.{allowed_condition_phase}"
            )

        for allowed_condition_global in self.allowed_substrings.conditions_global:
            condition = condition.replace(
                allowed_condition_global, f"self.{allowed_condition_global}"
            )

        for allowed_condition_optional in self.allowed_substrings.optional_data:
            optional_name, optional_suffix = allowed_condition_optional.split(".")
            for index, optional_data in enumerate(self.data.optional):
                if optional_name == optional_data.display_name.lower():
                    condition = condition.replace(
                        allowed_condition_optional,
                        f"phase.optional[{index}][1].{optional_suffix}",
                    )
                    break

        if variables is not None:
            for variable, value in variables.items():
                if not self.allowed_substrings.is_substring_allowed(variable):
                    invalid_substrings_str: str = "\n- ".join(
                        self.allowed_substrings.get_combined_list()
                    )
                    logging.error(
                        "Invalid substring '%s' in condition '%s'\nBlacklist:\n- %s",
                        variable,
                        condition,
                        invalid_substrings_str,
                    )
                if isinstance(value, list):
                    for i, item in enumerate(value):
                        condition = condition.replace(f"{variable}[{i}]", str(item))
                    if variable in condition:
                        logging.error(
                            "Error while replacing variable '%s' inside condition '%s'",
                            variable,
                            condition,
                        )
                else:
                    condition = condition.replace(variable, str(value))
        return condition

    def _check_if_condition_is_valid(
        self, condition: str, phase: Phase
    ) -> (
        None
    ):  # pylint: disable=W0613 # argument phase is required here for evaluating the condition.
        """Checks if the condition is valid.

        :param str condition: The condition-string.
        :param Phase phase: Phase object required for condition evaluation.
        """
        try:
            eval(  # pylint: disable=W0123 # eval was checked before to avoid harmful code.
                condition
            )
        except SyntaxError as exception:
            logging.error(
                "SyntaxError '%s' at position %d in condition (%s)",
                exception.text[int(exception.offset)],  # type: ignore
                exception.offset,
                condition,
            )
        except AttributeError as exception:
            logging.error(
                "AttributeError '%s' in condition (%s)\nUse correct name of variable or choose from allowed Substrings: %s",
                exception.name,
                condition,
                self.allowed_substrings.get_combined_list(),
            )
        except NameError as exception:
            logging.error(
                "NameError '%s' in condition (%s)\nUse correct name of variable or choose from allowed Substrings: %s",
                exception.name,
                condition,
                self.allowed_substrings.get_combined_list(),
            )


class TestRecognizer:  # pylint: disable=R0902 # number of attributes is required here.
    """Class for recognizing tests."""

    def __init__(self, data: Data) -> None:
        """Initializes the TestRecognizer class.

        :param Data data: The data.
        """
        self.data: Data = data
        (
            self.voltage_global_max,
            self.voltage_global_min,
        ) = self._calculate_voltage_global_max_min(self.data.voltage)

        (
            self.current_global_max,
            self.current_global_min,
        ) = self._calculate_current_global_max_min(self.data.current)

        self.allowed_substrings = AllowedSubstrings(
            phases=["P", "CC", "CV", "CP"],
            symbols=[
                "and",
                "or",
                "not",
                "(",
                ")",
                "{",
                "}",
                "<",
                ">",
                "<=",
                ">=",
                "==",
                "!=",
                "+",
                "-",
                "*",
                "/",
                "%",
                ".",
                "0",
                "1",
                "2",
                "3",
                "4",
                "5",
                "6",
                "7",
                "8",
                "9",
                " ",
                ".",
                "phase",
                "self",
            ],
            conditions_phase=[
                "index_start",
                "index_end",
                "current.start",
                "current.end",
                "current.mean",
                "current.delta",
                "voltage.start",
                "voltage.end",
                "voltage.mean",
                "voltage.delta",
                "time.start",
                "time.end",
                "time.duration",
            ],
            conditions_global=[
                "voltage_global_min",
                "voltage_global_max",
                "current_global_min",
                "current_global_max",
            ],
            optional_data=[
                f"{optional_data.display_name.lower()}.{suffix}"
                for optional_data in self.data.optional
                for suffix in ["start", "end", "mean", "delta"]
            ],
        )
        self.test_evaluator: TestEvaluator = TestEvaluator(self.data)
        self.regex_parser: RegexParser = RegexParser(self.allowed_substrings, self.data)

        self.test_config_full: List[SubTest] = []
        self.test_index: List[TestIndex] = []
        self.test_found: bool = False
        self.next_phase: bool = False
        self.optional_phases: List[List[Phase]] = []
        self.opt_found: bool = False

    @staticmethod
    def _calculate_voltage_global_max_min(
        voltage: np.ndarray, threshold: float = 0.1
    ) -> Tuple[float, float]:
        """Dynamically calculates the global voltage max and min.

        :param np.ndarray voltage: The voltage data.
        :param float threshold: The threshold percentage value, defaults to 0.1
        :return Tuple[float, float]: The calculated global voltage max and min.
        """
        return np.max(voltage) * (1.0 - threshold), np.min(voltage) * (1.0 + threshold)

    @staticmethod
    def _calculate_current_global_max_min(
        current: np.ndarray, threshold: float = 0.1
    ) -> Tuple[float, float]:
        """Dynamically calculates the global current max and min.

        :param np.ndarray voltage: The current data.
        :param float threshold: The threshold percentage value, defaults to 0.1
        :return Tuple[float, float]: The calculated global current max and min.
        """
        return np.max(current) * (1.0 - threshold), np.min(current) * (1.0 + threshold)

    def __check_if_phase_matches(self, phase: Phase, regex_phase: FinalTest) -> bool:
        if phase.name != regex_phase.phase_name:
            return False

        if regex_phase.condition is None:
            return True

        return eval(  # pylint: disable=W0123 # eval was checked before to avoid harmful code.
            regex_phase.condition
        )

    @staticmethod
    def __is_unknown_phase(phase_name: str) -> bool:
        """Checks if the phase is unknown.

        :param str phase_name: The phase name.
        :return bool: If the phase is unknown.
        """
        return phase_name == "Unknown"

    def check_for_alternatives(
        self, test_config, phase: Phase, depth: int, modifier: str
    ) -> FinalTest:
        """Checks for alternatives in the test configuration.

        :param _type_ test_config: The current test configuration considering the depth and test index.
        :param Phase phase: The current phase object from the base phases.
        :param int depth: The current recursive depth inside the test configuration, defaults to 0.
        :param str modifier: The modifier of the current group.
        :return FinalTest: The found phase inside the test configuration.
        """
        if modifier == "!" and len(self.test_index[depth:]) == 1:
            # special case for handling alternatives on first call
            alternatives = test_config[self.test_index[depth].index].sub_test
            self.test_index.append(TestIndex(modifier=alternatives[0].modifier))
            for index, sub_test in enumerate(alternatives):
                self.test_index[depth + 1] = TestIndex(
                    index=index, modifier=sub_test.modifier
                )
                self.test_index[:] = self.test_index[: depth + 2]
                result = self.find_next_phase(sub_test.sub_test, phase, depth + 2)
                if self.__check_if_phase_matches(phase, result):
                    break
        else:
            # normal procedure
            result = self.find_next_phase(
                test_config[self.test_index[depth].index].sub_test, phase, depth + 1
            )
        return result

    def find_next_phase(  # pylint: disable=R0912,R0915
        self, test_config, phase: Phase, depth: int = 0
    ) -> FinalTest:
        """Finds the next phase in the test configuration.

        :param _type_ test_config: The current test configuration considering the depth and test index.
        :param Phase phase: The current phase object from the base phases.
        :param int depth: The current recursive depth inside the test configuration, defaults to 0.
        :return FinalTest: The found phase inside the test configuration.
        """
        if isinstance(test_config, FinalTest):
            return test_config

        if len(self.test_index) < depth + 1:
            self.test_index.append(TestIndex(modifier=test_config[0].modifier))

        modifier: str = test_config[self.test_index[depth].index].modifier

        result = self.check_for_alternatives(test_config, phase, depth, modifier)

        if self.__check_if_phase_matches(phase, result):
            # check for optional phase
            if modifier in ("?", "*") or (
                modifier == "+" and self.test_index[depth].repeats > 0
            ):
                # check if optional phase was already found
                if not self.opt_found:
                    # extend optional_phases up to the depth if not already extended
                    self.optional_phases.extend(
                        [[] for _ in range(depth + 2 - len(self.optional_phases))]
                    )
                    self.optional_phases[depth + 1].extend([phase])
                    self.opt_found = True

            # move index pointer to next element of deepest depth
            if (
                len(test_config) > self.test_index[depth].index + 1
                and not self.next_phase
            ):
                if modifier not in ("*", "+"):
                    if self.test_index[depth - 1].modifier == "!":
                        depth -= 1
                    self.test_index[depth].index += 1
                    self.test_index[depth].modifier = test_config[
                        self.test_index[depth].index
                    ].modifier
                    self.test_index[depth].repeats = 0
                else:
                    self.test_index[depth].repeats += 1
                self.test_index[:] = self.test_index[: depth + 1]
                self.next_phase = True
                if len(self.optional_phases) > 0:
                    self.optional_phases = self.optional_phases[:depth] + [
                        sum(self.optional_phases[depth:], [])
                    ]

            elif depth == 0:
                if (
                    len(test_config) == self.test_index[depth].index + 1
                    and not self.next_phase
                ):
                    if len(self.optional_phases) > 0:
                        self.optional_phases = self.optional_phases[:depth] + [
                            sum(self.optional_phases[depth:], [])
                        ]
                    if modifier in ("*", "+"):
                        self.test_index[:] = self.test_index[: depth + 1]
                        self.next_phase = True
                        self.test_index[depth].repeats += 1
                    else:
                        self.test_found = True
                elif len(test_config) == self.test_index[depth].index:
                    self.test_found = True

        else:
            if (
                modifier in ("?", "*")
                or (modifier == "+" and self.test_index[depth].repeats > 0)
                or self.test_index[-1].modifier in ("?", "*", "+")
            ):
                if len(test_config) > self.test_index[depth].index + 1:
                    if self.test_index[depth - 1].modifier == "!":
                        depth -= 1
                        test_config = self.test_config_full[
                            self.test_index[depth - 1].index
                        ].sub_test
                        for t_index in self.test_index[1:depth]:
                            test_config = test_config[t_index.index].sub_test
                    self.test_index[depth].index += 1
                    self.test_index[depth].modifier = test_config[
                        self.test_index[depth].index
                    ].modifier
                    self.test_index[depth].repeats = 0
                    self.test_index[:] = self.test_index[: depth + 1]
                    self.optional_phases = self.optional_phases[: depth + 1]
                    result = self.find_next_phase(test_config, phase, depth)
                elif (
                    len(test_config) == self.test_index[depth].index + 1 and depth == 0
                ):
                    self.test_found = True
                    if (
                        self.test_index[-1].modifier in ("?", "*", "+")
                        and len(self.optional_phases) > 0
                    ):
                        self.optional_phases = self.optional_phases[:depth] + [
                            sum(self.optional_phases[depth:], [])
                        ]

        return result

    def find_test_phases(  # pylint: disable=R0912,R0915
        self,
        phases: List[Phase],
        test_config: List[SubTest],
        precondition: Optional[List[SubTest]] = None,
    ) -> List[List[Phase]]:
        """Finds tests and test phases based on the test configuration.

        :param List[Phase] phases: The found base phases.
        :param List[SubTest] test_config: The converted test configuration.
        :param Optional[List[SubTest]] precondition: The converted precondition, defaults to None.
        :return List[List[Phase]]: The found tests and test phases.
        """
        self.test_config_full = test_config
        self.test_index = []
        self.test_found = False
        self.next_phase = False
        self.optional_phases = []
        self.opt_found = False

        # all found tests
        test_phases: List[List[Phase]] = []
        # partly found tests that eventually get pushed to test_phases on match
        temp_phases: List[Phase] = []
        # optional phases that eventually get pushed to temp_phases when optional phase is done
        precondition_fulfilled: bool = precondition is None

        # for checking tests that end with the last dataset entry
        last_phase: Phase = phases[-1]
        last_phase_started: bool = False

        index: int = 0
        while index < len(phases):
            phase = phases[index]

            if self.__is_unknown_phase(phase.name):
                index += 1
                continue

            result = (
                self.find_next_phase(test_config, phase)
                if precondition_fulfilled
                else self.find_next_phase(precondition, phase)
            )

            self.next_phase = False

            if self.__check_if_phase_matches(phase, result):
                if len(self.optional_phases) > 0:
                    if self.optional_phases[0]:
                        temp_phases.extend(self.optional_phases[0])
                        self.optional_phases = []

                if not self.opt_found:
                    temp_phases.append(phase)
            self.opt_found = False

            last_test_found: bool = self.test_found
            if self.test_found:
                if precondition is not None and not precondition_fulfilled:
                    precondition_fulfilled = True
                else:
                    if len(self.optional_phases) > 0:
                        if self.optional_phases[0]:
                            temp_phases.extend(self.optional_phases[0])
                            self.optional_phases = []
                    test_phases.append(temp_phases)
                    if precondition is not None:
                        precondition_fulfilled = False
                temp_phases = []
                self.test_index = []
                self.test_found = False

            if (
                not self.__check_if_phase_matches(phase, result)
                and not last_phase_started
            ):
                number_of_optional_phases: int = sum(
                    len(sublist) for sublist in self.optional_phases
                )
                if number_of_optional_phases > 0:
                    index -= number_of_optional_phases
                else:
                    index -= (
                        len(temp_phases)
                        + number_of_optional_phases
                        + int(last_test_found)
                    ) - 1
                    if precondition is not None and precondition_fulfilled:
                        precondition_fulfilled = False
                        index -= 1
                    temp_phases = []
                    self.test_index = []
                self.test_found = False
                self.optional_phases = []
                continue

            if index == len(phases) - 1:
                if not last_phase_started:
                    phases[index] = Phase(
                        phase_name="Last", index_start=0, index_end=0, data=self.data
                    )
                    index -= 1
                    last_phase_started = True
                else:
                    phases[index] = last_phase

            index += 1

        return test_phases

    def recognize(self, phases: List[Phase]) -> List[Test]:
        """Recognizes the phases for specific tests.

        :param List[Phase] phases: The found phases.
        :return List[Test]: The found tests.
        """
        # load JSON file and deserialize to configs
        with open(file="config/test_configs.json", mode="r", encoding="utf-8") as file:
            json_data = file.read()
            test_configs = TestConfig.load_from_json(json_data)

        test_phases: List[Test] = []
        for test_config in test_configs:
            group_phases: List[
                SubTest
            ] = self.regex_parser.build_regex_and_convert_to_groups(
                test_config.pattern, phases[0], test_config.variables
            )

            precondition: Optional[List[SubTest]] = (
                self.regex_parser.build_regex_and_convert_to_groups(
                    test_config.precondition, phases[0], test_config.variables
                )
                if test_config.precondition != ""
                else None
            )

            # Step: Find Test Phases
            found_test_phases: List[List[Phase]] = self.find_test_phases(
                phases, group_phases, precondition
            )

            # Step: Calculate Objectives
            objectives: List[
                List[Optional[Objective]]
            ] = self.test_evaluator.calculate_objectives(
                test_config.objective, found_test_phases
            )

            test_phases.append(
                Test(
                    name=test_config.name,
                    phases=found_test_phases,
                    objective=objectives,
                )
            )

        return test_phases
