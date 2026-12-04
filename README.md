# DataFlow — Customer data quality pipeline

Convert messy customer CSV files into validated records, an actionable rejection report and machine-readable metrics. Designed as a small-business ETL portfolio demonstration.

## Quick start (Python 3.11+)
```sh
python dataflow.py samples/customers.csv --output output
python -m unittest discover -v
```

Outputs: clean.csv, rejected.csv and report.json. Input columns: customer_id, name, email, amount. Duplicate IDs, invalid emails and invalid monetary values are rejected. Decimal arithmetic avoids floating-point rounding errors. Spreadsheet formula prefixes are escaped in exports.

## Design
The pipeline validates each row, records explicit rejection reasons, and emits an audit summary. Input stays local. Sample records are fictional. This is an independent, AI-assisted portfolio project, not a client deployment. It currently processes files in memory; streaming and Excel support are possible extensions.
