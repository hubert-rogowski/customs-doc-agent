import random
from datetime import date, timedelta  # NEW: timedelta added
from pathlib import Path
from schema import CustomsDeclaration, GoodsItem, Party, Packaging
from generator import make_invoice_pdf

# All data synthetic, generated with Claude; any match with real companies/EORIs is coincidental
EXPORTERS = [
    Party(name="Shenzhen Brightway Electronics Co., Ltd.", street="88 Keji Rd", postcode="518057", city="Shenzhen", country="CN"),
    Party(name="Ningbo Harbor Tools Manufacturing Co.", street="12 Gangwan Ave", postcode="315000", city="Ningbo", country="CN"),
    Party(name="Saigon Textile Works JSC", street="45 Ben Nghe St", postcode="700000", city="Ho Chi Minh City", country="VN"),
    Party(name="Anatolia Machine Parts A.S.", street="Organize Sanayi 3. Cad. 17", postcode="16140", city="Bursa", country="TR"),
    Party(name="Great Lakes Instruments Inc.", street="900 Harbor Dr", postcode="60601", city="Chicago", country="US"),
]
IMPORTERS = [
    Party(name="Nordwerk Handels GmbH", eori="DE123456789012345", street="Industriestr. 5", postcode="70565", city="Stuttgart", country="DE"),
    Party(name="Rheinblick Logistik GmbH", eori="DE987654321098765", street="Hafenweg 22", postcode="50668", city="Köln", country="DE"),
    Party(name="Elbtal Technik AG", eori="DE555000111222333", street="Am Kanal 9", postcode="01067", city="Dresden", country="DE"),
]
PRODUCTS = [
    ("Lithium-ion battery packs 48V 20Ah for e-bikes", "8507600000"),
    ("Portable laptop computers 14 inch", "8471300000"),
    ("Parts for computers, keyboards", "8473302000"),
    ("Cotton T-shirts, knitted, men's", "6109100000"),
    ("Hand tools, spanners, non-adjustable", "8204110000"),
    ("Ball bearings", "8482100000"),
    ("Electric drills, hand-held", "8467210000"),
]
INCOTERMS = ["EXW", "FCA", "FOB", "CIF", "DAP", "DDP"]
PACKAGE_TYPES = ["PX", "CT", "PK", "BX"]


def random_declaration(n: int) -> CustomsDeclaration:
    exporter = random.choice(EXPORTERS)
    importer = random.choice(IMPORTERS)
    currency = random.choice(["USD", "EUR"])
    rate = 1.0 if currency == "EUR" else round(random.uniform(1.05, 1.12), 4)
    invoice_date = date(2026, 1, 1) + timedelta(days=random.randint(0, 364))  # NEW: random day in 2026

    items = []
    for i, (desc, code) in enumerate(random.sample(PRODUCTS, k=random.randint(1, 5)), start=1):
        number = random.randint(1, 10)
        marks = "." if random.random() < 0.7 else f"NW-{n:04d}/1-{number}"
        origin = exporter.country if random.random() < 0.9 else random.choice(["CN", "VN", "TR", "US", "IN"])
        items.append(GoodsItem(
            item_number=i, description=desc, commodity_code=code, country_of_origin=origin,
            item_net_mass=round(random.uniform(5, 900), 2),
            item_amount=round(random.uniform(50, 20000), 2),
            packaging=Packaging(package_type=random.choice(PACKAGE_TYPES),
                                number_of_packages=number, shipping_marks=marks),
        ))

    net = round(sum(it.item_net_mass for it in items), 2)
    return CustomsDeclaration(
        invoice_number=f"INV-2026-{n:05d}", invoice_date=invoice_date,  # NEW: date passed in
        exporter=exporter, importer=importer,
        delivery_terms=random.choice(INCOTERMS), currency=currency, exchange_rate=rate,
        country_of_dispatch=exporter.country, country_of_destination=importer.country,
        total_amount_invoiced=round(sum(it.item_amount for it in items), 2),
        total_net_mass=net, total_gross_mass=round(net * random.uniform(1.03, 1.15), 2),
        items=items,
    )


if __name__ == "__main__":
    random.seed(42)  # same 20 invoices every run
    out = Path("output")
    out.mkdir(exist_ok=True)
    for n in range(1, 21):
        decl = random_declaration(n)
        (out / f"invoice_{n:03d}.json").write_text(decl.model_dump_json(indent=2), encoding="utf-8")
        make_invoice_pdf(decl, out / f"invoice_{n:03d}.pdf")
    print("Saved 20 invoices to output/")