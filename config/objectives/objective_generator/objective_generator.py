"""Module for generating objective modules."""

import argparse
import os

import template  # type: ignore # pylint: disable=E0401 # pylint is checked from other directory this module is executed from.


def generate_objective_module(name: str, unit: str) -> None:
    """Generates an objective module.

    :param str name: The name of the objective.
    :param str unit: The unit of the objective.
    """
    content = template.OBJECTIVE_MODULE.format(
        name=name, class_name=name.capitalize(), unit=unit
    )

    current_file_path = os.path.abspath(__file__)
    parent_directory = os.path.dirname(os.path.dirname(current_file_path))
    file_path = f"{parent_directory}/{name}.py"
    with open(file=file_path, mode="w+", encoding="utf-8") as file:
        file.write(content)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Generator for objective modules")
    parser.add_argument("--name", help="Name of the objective", required=True)
    parser.add_argument("--unit", help="Unit of the objective", required=True)
    args = parser.parse_args()

    generate_objective_module(args.name, args.unit)
