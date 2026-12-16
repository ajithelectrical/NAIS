# NSE UDiFF Capture-to-Ledger Pipeline

`ingest_udiff_report` is the first orchestration slice for a single official NSE UDiFF ZIP report.

1. Download and atomically retain original bytes.
2. Initialize the SQLite artifact ledger.
3. Record provenance with status `captured`.
4. Inspect the ZIP/CSV structural envelope.
5. Mark the ledger record `valid` or `quarantined`.

Invalid files remain in the raw directory and are not deleted. The pipeline does not map fields into canonical market bars or infer schema semantics. The current tests use synthetic byte fixtures to exercise the pipeline boundary; they are not NSE-provided sample reports.
