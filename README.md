# customs-doc-agent

Extracts customs-relevant data from commercial invoices (PDF) with an LLM
and validates it against a schema based on the EU Customs Data Model
(EUCDM, H1 import data set).

## Status
🚧 Work in progress. Planned:
- [x] Pydantic schema (17 H1 elements: header + goods items)
- [x] Synthetic invoice generator (JSON → PDF)
- [x] LLM extraction → validated JSON: **900 / 900 fields correct on 20 invoices**
- [x] 6 business checks (required fields, 10-digit commodity code,
      Incoterm code list, gross ≥ net mass, item sum = total,
      invoice date plausibility): `checks.py`, tested on 13 cases in `test_cases/`

## How it works
1. `generate_batch.py` creates 20 synthetic invoices: `output/invoice_NNN.pdf`
   plus a twin `invoice_NNN.json` with the true values (ground truth).
2. `extract_one.py` reads each PDF's text with `pdfplumber` and sends it to the
   OpenAI API with a structured-output schema (`InvoiceExtraction`, Pydantic).
   The answer comes back as a validated object and is saved to `results/`.
3. `compare_results.py` compares each result field by field with its ground-truth twin.
   Exchange rate (not on the invoice) and shipping marks (declarant convention)
   are excluded by design.

## Findings so far
- **Silent date error.** The invoice shows `06.05.2026`. Without an explicit
  output format in the prompt, the model returned `0605-06-05` (year 605).
  It is a valid `date`, so schema validation passed. Fixed with one prompt line
  ("return ISO YYYY-MM-DD; the 4-digit number is the year"). A plausibility
  check (date not in the future, not older than ~2 years) now catches this class of error.
  Lesson: the model infers, the code verifies.
- **A "smart" rule that made it worse.** Telling the model to use the exporter's
  country date convention backfired: for Chinese exporters it read `06.05.2026`
  month-first (2 of 20 invoices wrong, 898 / 900). Replaced with a rule based on
  the document itself ("dates with dots are day-first") → 900 / 900.
  Prompt changes are re-measured on the full set, not on one sample.
- **Some values come from conventions, not documents.** Shipping marks are rarely
  printed on invoices; declarants enter `.` because the field is mandatory.
  The LLM correctly returns an empty value; the code will fill in `.`.
- **Exchange rate is not on the invoice.** `InvoiceExtraction` holds only what the
  document shows; `CustomsDeclaration` adds the rate from the customs monthly
  rate table.

## Business checks
The schema guarantees types; `checks.py` verifies that the values make sense.
Each check takes the whole invoice and returns a list of findings (empty = OK).
A finding reads `<path>: '<value>' <problem>`. Checks only flag, they never fix.

| Check | Flags |
|---|---|
| Required fields | any header, party, item or packaging field that is missing or empty |
| Commodity code | not exactly 10 digits |
| Incoterm | not in the Incoterm code list (`data/codelists/`) |
| Masses | total gross mass lower than total net mass |
| Amounts | sum of item amounts differs from the invoice total by more than 0.01 |
| Invoice date | not `YYYY-MM-DD`, in the future, or older than 730 days (~2 years) |

**Results**
- 13 test cases in `test_cases/` (copies of one invoice, each with a deliberate error): every error produces its expected finding.
- 20 real extraction results in `results/`: **0 of 20 flagged**, consistent with the 900 / 900 field accuracy.

Run: `python checks.py`

## Data disclaimer
All test data in this repository is **synthetic, generated with Claude**.
Any match with real companies, persons or EORI numbers is coincidental.
