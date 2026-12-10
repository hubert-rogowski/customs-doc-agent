# Test cases

Copies of results/invoice_001.json, each with ONE deliberate error.

| File | Expected finding |
|---|---|
| 01_ok.json | [] |
| 02_missing_importer_city.json | importer.city |
| 03_missing_package_count.json | items[2].packaging.number_of_packages |
| 04_code_9_digits.json | items[1].commodity_code ... length is not 10 |
| 05_code_with_letters.json | items[2].commodity_code ... not decimal |
| 06_bad_incoterm.json | delivery_terms 'FRE' is not a valid Incoterm |
| 07_gross_less_than_net.json | total_gross_mass 100.0 less than net 111.56 |
| 08_total_mismatch.json | total 12500.00 does not match items 12484.15 |
| 09_future_date.json | invoice_date 2027-03-01 ... days ahead |
| 10_old_date.json | invoice_date 2023-05-06 ... days old |
| 11_wrong_date_format.json | invoice_date '06.05.2026' not in YYYY-MM-DD |
| 12_missing_commodity_code.json | items[1].commodity_code missing  (expect a CRASH in check_commodity_codes until fixed) |
| 13_missing_item_amount.json | items[2].item_amount missing  (expect a CRASH in check_amounts until fixed) |
