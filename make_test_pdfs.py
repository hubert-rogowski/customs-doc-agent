"""Render the broken JSON cases in test_cases/ into invoice PDFs for the agent.

Each PDF shows the error INSIDE the document, so the agent cannot fix it by
re-reading: the right behaviour is flag_for_review, not inventing a value.
Output: agent_tests/<case name>.pdf
"""
from pathlib import Path

from pydantic import ValidationError

from generator import make_invoice_pdf
from schema import InvoiceExtraction

CASES = Path("test_cases")
OUT = Path("agent_tests")

# What the agent should do with each rendered PDF
EXPECTED = {
    "01_ok": "ok",
    "04_code_9_digits": "flagged",
    "05_code_with_letters": "flagged",
    "06_bad_incoterm": "flagged",
    "07_gross_less_than_net": "flagged",
    "08_total_mismatch": "flagged",
    "09_future_date": "flagged",
    "10_old_date": "flagged",
}

# Cannot be rendered as a document (the field is simply absent, or the
# error exists only in the model's output, not on the invoice)
SKIPPED = {
    "02_missing_importer_city": "field absent: schema/generator need it",
    "03_missing_package_count": "field absent: schema/generator need it",
    "11_wrong_date_format": "invoice always prints dd.mm.yyyy; error only exists in model output (use first_attempt)",
    "12_missing_commodity_code": "field absent: schema/generator need it",
    "13_missing_item_amount": "field absent: schema/generator need it",
}

if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for path in sorted(CASES.glob("*.json")):
        name = path.stem
        if name in SKIPPED:
            print(f"skip   {name}: {SKIPPED[name]}")
            continue
        try:
            decl = InvoiceExtraction.model_validate_json(path.read_text(encoding="utf-8"))
        except ValidationError as e:
            print(f"FAILED {name}: {e.error_count()} validation error(s)")
            continue
        make_invoice_pdf(decl, OUT / f"{name}.pdf")
        print(f"ok     {name}.pdf  (expect: {EXPECTED.get(name, '?')})")
