"""Recalculate the exported workbook with LibreOffice and compare with Python."""
import json
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.skipif(shutil.which("soffice") is None, reason="LibreOffice not installed")
def test_excel_matches_python(tmp_path):
    from openpyxl import load_workbook
    src = ROOT / "excel/PowerGrid_Valuation_Model.xlsx"
    if not src.exists():
        pytest.skip("run run_valuation.py first")
    subprocess.run(["soffice", "--headless", "--calc", "--convert-to", "xlsx", "--outdir", str(tmp_path), str(src)],
                   check=True, capture_output=True, timeout=180)
    wb = load_workbook(tmp_path / src.name, data_only=True)
    res = json.load(open(ROOT / "reports/results.json"))
    assert wb["WACC"]["B13"].value == pytest.approx(res["wacc"]["wacc"], abs=1e-5)
    assert wb["DCF_FCFF"]["B19"].value == pytest.approx(res["fcff"]["value_per_share"], abs=0.01)
    assert wb["DCF_FCFE"]["B18"].value == pytest.approx(res["fcfe"]["value_per_share"], abs=0.01)
