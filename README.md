# DataFlow

![DataFlow — project workflow](assets/overview.svg)

Turn messy customer spreadsheets into clean, auditable CSV exports and a reconciliation report.

## Example

```sh
python dataflow.py samples/customers.csv --output example-run
```

The included fictional dataset contains six rows: three valid records totaling 415.49, one duplicate, one invalid email and one invalid amount.

| Output | Contents |
| --- | --- |
| clean.csv | Normalized and validated records |
| rejected.csv | Rejected records with original row numbers and reasons |
| report.json | Accepted/rejected totals and monetary reconciliation |

## Run

Python 3.11+, standard library only. Use a new output directory for each run; existing reports are not overwritten.

```sh
python -m unittest discover -v
```

## Validation rules

Unique customer ID, nonempty name, email syntax, nonnegative decimal amount with at most two decimal places, consistent CSV headers. Spreadsheet formula prefixes are escaped on export.

All processing is local. The current implementation holds records in memory and does not verify that email addresses exist. This is a portfolio demonstration, not a client deployment.
