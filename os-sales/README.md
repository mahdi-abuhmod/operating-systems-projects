# Parallel Sales Processing

This project compares three ways to process sales records in CSV files: a single thread, multiple processes and multiple threads. Each version filters records by region, country, item type or sales channel and calculates the total number of orders, revenue and profit.

## Run

Use JDK 21 and run these commands from this folder:

```sh
javac *.java
java SalesNaiveApp sample
java MultiprocessingSales sample
java MultithreadingSales sample
```

Choose option `c` and enter `Clothes`. Enter 2 or 4 workers for the parallel versions.

## Sample results

The included CSV files contain six synthetic records, not the original performance dataset.

| Filter | Orders | Revenue | Profit |
| --- | ---: | ---: | ---: |
| west | 3 | 150.50 | 24.75 |
| B (country) | 3 | 135.00 | 36.50 |
| Clothes | 3 | 185.50 | 46.75 |
| online | 3 | 145.50 | 25.25 |

All three implementations agreed on these totals in the earlier project review. I rechecked the Clothes query using the sequential and two-thread versions. The multiprocessing version requires compiled classes and was not rerun in this review environment.

The parser expects simple unquoted CSV fields. The process version creates a temporary manifest with local paths and the filter value; do not share it. The small sample is for checking correctness, not measuring speedup.

## Coursework report

[Original assignment report (PDF)](docs/assignment-report.pdf) contains the project methodology, performance measurements, Amdahl's law analysis and source code appendices.
