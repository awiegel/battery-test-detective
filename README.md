# Battery Test Detective

<img align="right" width="25%" height="25%" src="images/symbol.png" />

Development of Fully Automated Evaluation Algorithms for Lithium-Ion Battery Tests

This project was created in 2023 as part of my master's thesis.

---

## Table of Contents

- [Functionality](#functionality)
- [Installation](#installation)
- [Usage](#usage)
- [Performance](#performance)
- [Known Challenges](#known-challenges)
- [Useful Commands](#useful-commands)

---

## Functionality

This framework is designed to automatically evaluate battery test data.
For this, it goes through three primary stages:

0. **Preprocessing**, where the raw data is loaded and preprocessed to remove outliers and smooth the data.
1. **Base-Phase Analysis**, where the preprocessed data is analyzed to identify base phases such as pause, constant current, constant voltage, and constant power.
2. **Test Recognition**, where the identified base phases are matched against predefined patterns to recognize standard tests.
3. **Evaluation of Tests**, where the identified standard tests are evaluated to determine relevant battery parameters.

![Functionality of Battery Test Detective](images/functionality.png)

---

## Installation

To install this framework, clone the repository and install all the required dependencies with [uv](https://docs.astral.sh/uv/): \
`uv sync`

The framework requires Python 3.11 or newer. Dependencies are defined in `pyproject.toml` and locked in `uv.lock`. Use `uv sync --frozen` to install exactly the locked versions. The optional Sphinx documentation tools are in the `docs` group (`uv sync --group docs`).

---

## Usage

The framework is designed to be used as a command-line tool.
The main entry point is `src/battery_test_detective.py`.

To use this framework as a command-line tool, use the following command: \
`python -m src.battery_test_detective --args`

### Arguments

In the following, all available arguments are listed:

- Required:
  - `--path=file`: Path to the data file (`.csv` or `.mat`).
- Optional:
  - `--optional-data`: Also read optional data if specified in data_profiles.json.
  - `--smoothing=size`: Size to smooth the data with, 0 for no smoothing.
  - `--timestamp`: Display time as a timestamp instead of seconds.
  - `--no-log`: Do not log information, only warnings and errors.
  - `--log-path=file`: Path to the log file.
  - `--no-output-phases`: Do not output the phases.
  - `--no-output-tests`: Do not output the tests.
  - `--no-plot`: Do not plot at all.
  - `--no-plot-phases`: Do not plot the phases.
  - `--no-plot-tests`: Do not plot the tests.
  - `--no-plot-test-evaluation`: Do not plot the evaluation of tests.
  - `--plot-path=file`: Path to the plot file.
  - `--plot-dimension=dimensions`: Plot dimensions as a tuple of two values (width, height) without parentheses.
  - `--hide-plot`: Do not show the plot.
  - `--filter-name=phase`: Filter the phases by name ("P", "CC", "CV", "CP", "Unknown").
  - `--filter-short=time`: Filter the phases by time.
  - `--filter-quality=threshold`: Filter the phases by quality (threshold).
  - `--filter-dataset=range`: Filter the dataset by indices (start, end) without parentheses.
  - `--interpret-phase-quality`: Interpret the quality of phases.
  - `--phase-quality-skip-mapping`: Skip the mapping of the phase quality to different levels.
  - `--interpret-test-context`: Interpret the context of tests.

Arguments can be found by using the `--help` argument.

### Configurations

In the `config` folder, all configuration files are stored.
There are two important configuration files: one for reading the different datasets and one for test recognition.

To dynamically read datasets with different formats and headers, the corresponding profile of the dataset has to be added to the `config/data_profiles.json` file.
A profile for a specific dataset consists of the following attributes:

- Required:
  - `time_column_name`: The name of the column containing the time values.
  - `current_column_name`: The name of the column containing the current values.
  - `voltage_column_name`: The name of the column containing the voltage values.
- Optional:
  - `skip_rows`: A list of rows in the dataset to skip.
  - `optional`: A list of optional columns in the dataset. Each entry consists of `column_name` (the name inside the dataset), `display_name` (the name to display in output and plots), and `unit` (the unit of the physical variable).

For example, a profile for a dataset could look like this:

```json
{
  "time_column_name": "Date",
  "current_column_name": "Current (A)",
  "voltage_column_name": "Voltage (V)",
  "skip_rows": [
    1
  ],
  "optional": [
    {
      "column_name": "Energy (Wh)",
      "display_name": "Energy",
      "unit": "Wh"
    },
    {
      "column_name": "Temperature (°C)",
      "display_name": "Temperature",
      "unit": "°C"
    }
  ]
}
```

To recognize the different tests, the corresponding profile of the test has to be added to the `config/test_configs.json` file.
A profile for a specific test consists of the following attributes:

- Required:
  - `name`: The name of the test.
  - `pattern`: The pattern to recognize the test. This will be explained in more detail below.
- Optional:
  - `precondition`: The precondition that has to be fulfilled to recognize the test. Not part of the solution space.
  - `variables`: A list of variables that can be used inside the pattern and precondition. Each entry consists of a name and a value. Arrays are also supported.
  - `objective`: The objective of the test. It needs to exist in the `config/objectives` folder, and the name of the objective has to match. To generate a new objective, move to the `config/objectives/objective_generator` folder and run `python -m objective_generator --name=name --unit=unit`. For example, to generate a new objective to calculate the capacity, use `python -m objective_generator --name=capacity --unit=Ah`. This generates a new Python template in the `config/objectives` folder. The template has to be filled with the corresponding calculation. Multiple objectives can be specified for a test by using a list of objectives.

Test recognition is based on a pattern that works similarly to regular expression.
The precondition is also based on a pattern and works the same way as the test pattern, only that it is not contained in the solution space and only has to be true to check for the actual pattern.

The pattern consists of a list of phases.
Available phases are `P` (pause phase), `CC` (constant current phase), `CV` (constant voltage phase), and `CP` (constant power phase).

Each phase can have an optional condition. The condition is represented by curly braces right after a phase `CC{time.duration < 10}`. The condition can be any valid Python expression. The condition is evaluated with the variables defined in the test profile as well as further available variables:

- `index_start`: The start index of the phase inside the original dataset.
- `index_end`: The end index of the phase inside the original dataset.
- `current.start`: The current value at the start of the phase.
- `current.end`: The current value at the end of the phase.
- `current.mean`: The mean current value of the phase.
- `current.delta`: The maximum difference between the current values of the phase.
- `voltage.start`: The voltage value at the start of the phase.
- `voltage.end`: The voltage value at the end of the phase.
- `voltage.mean`: The mean voltage value of the phase.
- `voltage.delta`: The maximum difference between the voltage values of the phase.
- `time.start`: The time value at the start of the phase.
- `time.end`: The time value at the end of the phase.
- `time.duration`: The duration of the phase.
- `voltage_global_min`: The global minimum voltage value of the dataset. This value is dynamically calculated by taking the minimum of all voltage values in the dataset and adding a small tolerance value of 10%.
- `voltage_global_max`: The global maximum voltage value of the dataset. This value is dynamically calculated by taking the maximum of all voltage values in the dataset and subtracting a small tolerance value of 10%.
- `current_global_min`: The global minimum current value of the dataset. This value is dynamically calculated by taking the minimum of all current values in the dataset and adding a small tolerance value of 10%.
- `current_global_max`: The global maximum current value of the dataset. This value is dynamically calculated by taking the maximum of all current values in the dataset and subtracting a small tolerance value of 10%.

Each phase or group of phases can have a specific modifier:

- `?`: The phase or group of phases is optional (...)`?`.
- `*`: The phase or group of phases can occur multiple times (...)`*`.
- `+`: The phase or group of phases has to occur at least once (...)`+`.
- `|`: The phase or group of phases can be replaced by another phase or group of phases, which indicates alternatives (... `|` ... `|` ...).

For example, the test configuration for a pulse test could look like this:

```json
{
  "name": "Pulse",
  "pattern": "P ((CC{time.duration < max_pulse_length} (CV)? | CV{time.duration < max_pulse_length}) P)+",
  "precondition": "(P)? CC{voltage.start < voltage.end} CV (P)? CC{voltage.start > voltage.end} CV",
  "variables": {
    "max_pulse_length": 60
  },
  "objective": "Resistance"
}
```

The precondition requires precharging with an optional pause phase, followed by a constant current charging phase, rounded off by a constant voltage phase, and an optional pause phase, and ended by a constant current discharging phase, which again is rounded off by a constant voltage phase.

As soon as this precondition is found inside the base phase array determined in the previous step, the pattern can be checked.
The pattern itself represents a pulse test with different pulses and a maximum pulse length of 60 seconds.

---

## Performance

The performance-critical helper functions (for example, peak-to-peak range, standard deviation, signal-to-noise ratio, phase classification, and phase guessing) are located in `src/kernels.py`. They are compiled with [Numba](https://numba.pydata.org/) just-in-time (JIT) using `@njit(cache=True)`:

- **No separate build step:** The functions are compiled on their first call. There is no ahead-of-time (AOT) generator to run.
- **Cache:** The compiled code is cached by Numba next to the source files (in `__pycache__`), so later runs skip the compilation. Changing `src/kernels.py` triggers a recompilation.
- **First run:** The first run on a fresh checkout is therefore slower than the following runs.
- **Floating-point mode:** The functions `kernel_ptp_1d` and `kernel_ptp_2d` use `fastmath=True`, which allows the compiler to reorder floating-point operations. Their results may differ from a strict IEEE evaluation in the last digits.

Numba is a regular dependency defined in `pyproject.toml`, so `uv sync` installs it.

---

## Known Challenges

The framework is complete as it can analyze base phases, recognize tests, and evaluate those tests.
However, there are still some challenges that need to be addressed in the future:

- **Datasets:** The framework is currently only able to read datasets in csv-format and has some limited capabilities for mat-format files. However, there are many different formats available. To make the framework more flexible, it would be necessary to add more readers for different formats and additional dataset profiles. A second challenge arises when the data is split into multiple datasets. This is currently not supported by the framework but would be a useful addition.

- **Other approaches:** There are theoretically many other approaches to analyzing the base phases and recognizing tests. This could contain approaches using artificial intelligence or machine learning. The current approach is purely based on data analysis and pattern recognition. An addition of artificial intelligence could potentially improve parts of the framework.

- **Other battery types:** The framework was developed based on datasets and the behavior of lithium-ion batteries. While the developed framework is designed to be as general as possible and can potentially be used to analyze current-voltage curves from almost any battery test, battery behavior varies significantly between different battery types, especially during charging and discharging. Therefore, the framework would need to be adapted to other battery types to be able to analyze them correctly, and we cannot currently guarantee correct results for those other battery types.

- **Higher-level description of tests:** Currently, a test configuration is a description of a specific test. For example, in a pulse test, a precondition is given together with a pattern of phases that represent the single pulses. It is not possible to define what a single pulse should look like in a higher-level description and then use this description of a pulse inside the lower-level description of the pulse test instead of the pattern of phases. This would generalize the user test configuration even further and make it easier to describe tests for the user.

- **Test context interpretation:** When recognizing a test, the framework currently only checks if the test matches the given pattern. However, it does not check if the test is valid. This challenge is addressed by the precondition, which can be specified for a test to be true before the actual test is recognized. However, a more detailed and extensive interpretation of the test context would be useful to further improve the framework and allow for more assumptions about the test.

- **Further optimizations:** First steps to optimize the performance of certain parts of the framework have already been taken. However, there is still room for further optimizations, either by compiling additional parts of the framework with numba, or by using other approaches to optimize the performance such as parallelization.

---

## Useful Commands

- **Ruff (format):** To check formatting, use the following command: \
  `uv run ruff format --check .` (apply with `uv run ruff format .`)

- **Ruff (lint):** To execute the linter, use the following command: \
  `uv run ruff check .` (apply safe fixes with `uv run ruff check --fix .`)

- **Mypy:** To execute the static type checker mypy, use the following command: \
  `uv run mypy src config tests --check-untyped-defs`

- **Unit tests:** To execute the unit tests for this framework, use the following command: \
  `uv run python -m unittest discover -s tests`

- **Sphinx Documentation:** To rebuild the Sphinx documentation, use the following command: \
  `uv run --group docs sphinx-apidoc -o docs src` \
  `uv run --group docs sphinx-build -b html docs public` \
  `cp -r images public/images`

- **Example run:** The repository contains a small synthetic dataset (`tests/fixtures/synthetic_cycle.csv`) that is used by the CI. To run the framework on it, use the following command: \
  `uv run python -m src.battery_test_detective --path=tests/fixtures/synthetic_cycle.csv --hide-plot`
