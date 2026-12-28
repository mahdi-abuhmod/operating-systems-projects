# CPU Scheduling and Deadlock Recovery

A two-person coursework project that simulates processes sharing a CPU and limited resources. It handles CPU and I/O bursts, priority queues, aging, resource requests and releases, and deadlock detection and recovery.

The simulator prints a Gantt chart, waiting and turnaround times, and a deadlock report.

## Run

Use Python 3. There are no external dependencies.

```sh
python3 scheduler.py input.txt
python3 scheduler.py examples/case-4.txt
```

## Example results

All seven provided inputs were rerun and matched the earlier review results.

| Input | Total time | Average waiting | Average turnaround | Deadlock time | Terminated |
| --- | ---: | ---: | ---: | ---: | --- |
| input.txt | 65 | 13.750 | 41.250 | — | — |
| case-1 | 54 | 9.750 | 27.750 | — | — |
| case-2 | 24 | 6.333 | 15.333 | — | — |
| case-3 | 44 | 11.200 | 23.200 | — | — |
| case-4 | 16 | 6.667 | 14.000 | 11 | P0 |
| case-5 | 11 | 3.000 | 10.000 | 8 | P0 |
| case-6 | 32 | 15.400 | 24.000 | 27 | P0 |

Times are simulation units. Waiting includes ready-queue time and time blocked on resources. The averages include terminated processes.

The high and medium queues use time slices of three and four ticks, respectively. The low queue does not have the same time-slice rotation. This is the reviewed source version; the exact submitted version has not been confirmed.

## Coursework report

[Original test cases and results (PDF)](docs/test-cases-report.pdf) documents the six example inputs and their simulation results.
