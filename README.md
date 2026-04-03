# Lifecycle Measurement

Measure the lifecycle of a serverless function through its states: **Null -> Null to Warm CPU -> Warm CPU -> Active**.

## Overview

This tool captures two types of data during lifecycle transitions:
- **Resource usage** (CPU, RAM) sampled at regular intervals (changable in `variables.py`)
- **Timestamps** marking the start/end of each state and transition

## Workflow (`main.py`)

1. **Resource collection** starts in a background process, periodically recording CPU and RAM usage.
2. **Phase 1 — Null to Warm CPU (cold start):**
   - Collects baseline resource usage during the Null state (no function running).
   - Sends a simple request to trigger a cold start, transitioning the function from Null to Warm CPU.
   - Records timestamps for each step.
   - Waits for all pods to terminate before the next repetition.
   - Repeats for the configured number of repetitions.
3. **User prompt** — Pauses for the user to change the testbed configuration.
4. **Phase 2 — Warm CPU to Active (inference request):**
   - Collects resource usage during the Warm CPU state.
   - Sends an inference request (with a random image) to transition the function to Active.
   - Records timestamps for each step.
   - Repeats for the configured number of repetitions.
5. **Resource collection** stops and all data is saved.

### Output files

| File | Content |
|---|---|
| `{datetime}_lifecycle_resource.csv` | Time-series of CPU and RAM samples |
| `{datetime}_timedata.csv` | Start/end timestamps per state per repetition |

## Notes

- **Two-phase design:** The code is separated into two phases because the custom testbed only allows either always-coldstart or always-warm functions. A configuration change is required between phases to measure the full lifecycle. In default Knative, the entire lifecycle can be measured in a single phase without this interruption. The folder /untested_repo can provide you guide about how to convert this two-phase code to the normal one-phase code that can measure the entire lifecycle.
For guidance on converting this two-phase flow into a one-phase lifecycle measurement, see [`/untested_repo`](/untested_repo).

- **Adding intermediate states:** Additional states, such as **Warm Model** (between Warm CPU and Active), can be introduced by sending a model-triggered request to the function before the inference request. This requires the function to expose a model-triggered endpoint.

## Analysis (`analyze.py`)

`analyze.py` combines the two output files to compute per-state resource statistics:

1. Loads the resource CSV (time-series samples) and the timestamps CSV (state boundaries per repetition).
2. For each repetition and each state, slices the resource data to the state's time window and computes time-weighted averages of CPU and RAM.
3. Optionally subtracts the Null state baseline from all other states to isolate the function's resource footprint.
4. Aggregates across repetitions and reports mean and standard deviation for CPU (%), RAM (%), RAM (MB), and duration per state.
5. Prints the results and saves them to a text file.
