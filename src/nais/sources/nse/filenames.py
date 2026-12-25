"""Validate known public final Bhavcopy names, not a discovery URL contract.

Reference: NSE UDiFF guidance v1.0, sections 2.4.1.7–2.4.1.9,
and public CM/FO report catalogue examples.
"""
import re
from datetime import date

_FINAL = re.compile(r"BhavCopy_NSE_(CM|FO)_0_0_0_([0-9]{8})_F_0000\.csv\.zip")


def validate_final_filename(name: str, *, segment: str, exchange_date: date) -> None:
    """Reject unsupported names or mismatched requested identity.

    This deliberately supports only the observed final public ZIP names.
    It does not infer download URLs, holidays, or CSV field semantics.
    """
    match = _FINAL.fullmatch(name)
    if match is None:
        raise ValueError("unsupported final Bhavcopy filename")
    actual_segment, digits = match.groups()
    actual_date = date(int(digits[:4]), int(digits[4:6]), int(digits[6:]))
    if actual_segment != segment or actual_date != exchange_date:
        raise ValueError("Bhavcopy filename identity mismatch")
