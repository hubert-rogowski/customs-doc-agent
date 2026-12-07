from pathlib import Path
from fpdf import FPDF
from schema import CustomsDeclaration


def line(pdf, text, h=6):
    # One line of text that wraps if too long, then moves to the next line
    pdf.multi_cell(0, h, text, new_x="LMARGIN", new_y="NEXT")


def make_invoice_pdf(decl: CustomsDeclaration, out_path: Path) -> None:
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 14)
    line(pdf, "COMMERCIAL INVOICE", 10)

    for label, party in (("Seller / Exporter", decl.exporter),
                         ("Buyer / Importer", decl.importer)):
        pdf.ln(4)
        pdf.set_font("Helvetica", "B", 10)
        line(pdf, label)
        pdf.set_font("Helvetica", size=10)
        line(pdf, party.name)
        line(pdf, party.street)
        line(pdf, f"{party.postcode} {party.city}, {party.country}")
        if party.eori:
            line(pdf, f"EORI: {party.eori}")

    pdf.ln(4)
    line(pdf, f"Invoice no.: {decl.invoice_number}")
    line(pdf, f"Invoice date: {decl.invoice_date.strftime('%d.%m.%Y')}")
    line(pdf, f"Delivery terms: {decl.delivery_terms}")
    line(pdf, f"Currency: {decl.currency}")
    line(pdf, f"Shipped from {decl.country_of_dispatch} to {decl.country_of_destination}")
    # No exchange rate: it comes from the customs rate table, not the invoice

    pdf.ln(4)
    pdf.set_font("Helvetica", "B", 10)
    line(pdf, "Pos | Description | HS code | Origin | Net kg | Packages | Amount")
    pdf.set_font("Helvetica", size=10)
    for it in decl.items:
        p = it.packaging
        # "." is the declarant's placeholder, real invoices just show no marks
        marks = "" if p.shipping_marks == "." else f", marks {p.shipping_marks}"
        line(pdf, f"{it.item_number} | {it.description} | {it.commodity_code} | "
                  f"{it.country_of_origin} | {it.item_net_mass:.2f} | "
                  f"{p.number_of_packages} x {p.package_type}{marks} | {it.item_amount:.2f}")

    pdf.ln(4)
    line(pdf, f"Total amount: {decl.total_amount_invoiced:.2f} {decl.currency}")
    line(pdf, f"Total gross mass: {decl.total_gross_mass:.2f} kg")
    line(pdf, f"Total net mass: {decl.total_net_mass:.2f} kg")
    pdf.output(str(out_path))


if __name__ == "__main__":
    data = Path("sample_invoice.json").read_text(encoding="utf-8")
    decl = CustomsDeclaration.model_validate_json(data)
    make_invoice_pdf(decl, Path("invoice_test.pdf"))
    print("Saved invoice_test.pdf")