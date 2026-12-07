# customs-doc-agent

Extracts customs-relevant data from commercial invoices (PDF) with an LLM
and validates it against a schema based on the EU Customs Data Model
(EUCDM, H1 import data set).

## Status
🚧 Work in progress. Planned:
- [ ] Pydantic schema (17 H1 elements: header + goods items)
- [ ] Synthetic invoice generator (JSON → PDF)
- [ ] LLM extraction → validated JSON
- [ ] 5 business checks (required fields, 10-digit commodity code,
      Incoterm code list, gross ≥ net mass, item sum = total)

## Data disclaimer
All test data in this repository is **synthetic, generated with Claude**.
Any match with real companies, persons or EORI numbers is coincidental.
