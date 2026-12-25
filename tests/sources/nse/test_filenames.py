from datetime import date

import pytest

from nais.sources.nse.filenames import validate_final_filename


@pytest.mark.parametrize("segment", ["CM", "FO"])
def test_final_name(segment):
    validate_final_filename(
        f"BhavCopy_NSE_{segment}_0_0_0_20261217_F_0000.csv.zip",
        segment=segment, exchange_date=date(2026, 12, 17),
    )


@pytest.mark.parametrize("name", [
    "BhavCopy_NSE_CM_0_0_0_20260230_F_0000.csv.zip",
    "BhavCopy_NSE_CM_0_0_0_20261218_F_0000.csv.zip",
    "BhavCopy_NSE_FO_0_0_0_20261217_F_0000.csv.zip",
    "BhavCopy_NSE_CM_0_0_0_20261217_P_0000.csv.zip",
    "BhavCopy_NSE_CM_0_0_0_20261217_F_1200.csv.zip",
    "BhavCopy_NSE_CD_0_0_0_20261217_F_0000.csv.zip",
    "../BhavCopy_NSE_CM_0_0_0_20261217_F_0000.csv.zip",
    "legacy.csv.zip",
])
def test_rejects_unsupported_or_mismatched_name(name):
    with pytest.raises(ValueError):
        validate_final_filename(name, segment="CM", exchange_date=date(2026, 12, 17))
