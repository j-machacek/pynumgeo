<!--
=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
                                               pynumgeo
                             Python API for the finite element code numgeo
                                    Copyright (C) 2026 Jan Machacek
=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~

Author: Jan Machacek

pynumgeo writes, checks and runs numgeo input files and reads numgeo results. It follows the
development of numgeo: new developments in the numgeo source code are taken over into the API, and a
CI pipeline tests every change.

License: BSD-3-Clause, see LICENSE.

History
26.10.2026, J. Machacek - Initial version
12.12.2026, J. Machacek - Document the solver and IPS timing fields
25.12.2026, J. Machacek - Results of wells
30.12.2026, J. Machacek - ng.run deletes the results of wells of an earlier run
=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
-->

# Results

## Assembly and solver times

```python
import pynumgeo as ng

report = ng.open_results("work", "pile").time_statistics()
for phase in report.phases:
    if phase.label in ("element assembling", "solver", "contact: IPS") or phase.calls is not None:
        print(phase.label, phase.seconds, phase.calls)
for matrix in report.compact_matrices:
    print(matrix.step, matrix.entries, matrix.assembly_entries)
```

The report comes from the status file or, with status output disabled, the message file.
The compact matrix counts are available at the end of each compact step. The phase totals
and direct solver call counts cover the entire run. A running job can have matrix counts
while `total_seconds` is still `None`. Check `invalid_intervals` before comparing runs.

Parent phases include their subphases. Rows marked `thread_seconds` sum the work of
individual threads. The IPS contact row also gives `evaluations` and `seconds_per_evaluation`
when numgeo reports them. The elapsed time of an explicit increment is in `StaRow.wall_time`.
Files from older builds with a CPU time column use `StaRow.cpu_time`.

## Wells

numgeo writes the results of each `*Well` to `<job>-well-<NAME>.res`. `Results.well(name)` returns one
`WellStep` per step with the arrays of the converged increments:

```python
for s in ng.open_results("job", "model").well("W1"):
    print(s.step_name, s.level[-1], s.discharge[-1], s.volume[-1])   # end of the step
    limited = [state == "L" for state in s.status]                    # water level at the limit
```

The discharge is positive for extraction. `node_flow` has one column per node of the screen (`nodes`).
`ng.run` deletes these files of an earlier run of the same job before it starts numgeo.

## Reference

::: pynumgeo.results

