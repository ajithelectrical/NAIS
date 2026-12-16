# NSE Raw Artifact Capture

## Contract

`download_report(url, destination)` accepts HTTPS URLs only from NSE-owned hosts, enforces a response-size ceiling and timeout, retries transient retrieval failures, and writes the original response atomically. The SHA-256 digest, byte count, source URL, UTC retrieval timestamp and local path are returned as an `ArtifactProvenance` record.

Existing identical artifacts are reused. Existing different artifacts are never overwritten. Failed or empty responses do not create completed files.

## Current limitation

The module is transport-tested with deterministic fake responses. Direct retrieval of NSE archive files from this execution environment failed, so a live NSE smoke test and real report parser validation have not been claimed. Run the smoke test from the target Windows/Python 3.12 environment after checking NSE terms and connectivity.

## Safety

- Raw exchange artifacts remain local and are excluded from Git by the root `.gitignore`.
- Do not commit downloaded market data to this public repository.
- The downloader does not interpret ZIP/CSV schemas.
- A successful HTTP capture is not proof that a report is a valid Bhavcopy; archive integrity and schema validation are separate pipeline stages.
