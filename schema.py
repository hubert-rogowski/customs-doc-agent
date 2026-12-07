from pathlib import Path
from pydantic import BaseModel
from datetime import date

class Party(BaseModel):
    name:str
    eori:str | None=None
    street:str
    postcode:str
    city:str
    country:str

class Packaging(BaseModel):
    package_type: str
    number_of_packages: int
    shipping_marks: str
class GoodsItem(BaseModel):
    commodity_code:str
    description:str
    item_net_mass:float
    item_number: int
    item_amount: float
    packaging: Packaging
    country_of_origin:str

class InvoiceExtraction(BaseModel):
    invoice_number:str
    invoice_date:date
    country_of_dispatch:str
    country_of_destination:str
    exporter: Party
    importer: Party
    total_amount_invoiced:float
    total_gross_mass:float
    total_net_mass:float
    currency:str
    delivery_terms:str
    items:list[GoodsItem]

class CustomsDeclaration(InvoiceExtraction):
    exchange_rate: float

declaration=CustomsDeclaration(
    invoice_number="INV-2026-0001",
    invoice_date=date(2026, 12, 31),
    country_of_dispatch="CN",
    country_of_destination="DE",
    exporter=Party(
            name="Shenzhen Brightway Electronics Co., Ltd.",
            eori=None,
            street="88 Keji Rd",
            postcode="518057",
            city="Shenzhen",
            country="CN"
    ),
    importer=Party(
            name="Nordwerk Handels GmbH",
            eori="DE123456789012345",
            street="Industriestr. 5",
            postcode="70565",
            city="Stuttgart",
            country="DE"
    ),
    total_amount_invoiced=123.12,
    total_gross_mass=1250.73,
    total_net_mass=1150.73,
    currency="USD",
    delivery_terms="FCA",
    exchange_rate=1.0850,
    items=[GoodsItem(commodity_code="8471300000",
                     description="Item_1",
                     item_net_mass=650.73,
                     item_number=1,
                     item_amount=23.12,
                     packaging=Packaging(
                            package_type="PK",
                            number_of_packages=2,
                            shipping_marks="."
                     ),
                     country_of_origin="CN"
                     ),
           GoodsItem(commodity_code="8473302000",
                     description="Item_2",
                     item_net_mass=500.00,
                     item_number=2,
                     item_amount=100.00,
                     packaging=Packaging(
                            package_type="PK",
                            number_of_packages=2,
                            shipping_marks="."
                     ),
                     country_of_origin="CN"
                     )]
)

if __name__ == "__main__":
    Path("sample_invoice.json").write_text(
        declaration.model_dump_json(indent=2), encoding="utf-8"
    )