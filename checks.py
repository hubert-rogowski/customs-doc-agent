import json
import datetime
import xml.etree.ElementTree as ET
from pathlib import Path


#Constants
BASE_DIR = Path(__file__).parent

HEADER_FIELDS = ["invoice_number", "invoice_date", "country_of_dispatch",
              "country_of_destination", "exporter", "importer",
              "total_amount_invoiced", "total_gross_mass", "total_net_mass",
              "currency", "delivery_terms", "items"]
PARTY_FIELDS = ["name", "street", "postcode", "city", "country"]
ITEM_FIELDS = ["commodity_code", "description", "item_net_mass", "item_number",
               "item_amount", "packaging", "country_of_origin"]
PACKAGING_FIELDS = ["package_type", "number_of_packages"]
MAX_INVOICE_AGE_DAYS = 730

PARTY_OBJECTS=["exporter","importer"]

#Loaders
def load_codelist(path) -> set[str]:
    root = ET.parse(path).getroot()
    codes=set()
    for child in root.iter("codes"):
        codes.add(child.text)
    return codes

INCOTERM_CODES = load_codelist(BASE_DIR / "data/codelists/incoterm_codes.xml")

#Checks
def missing(d: dict, fields: list, prefix: str) -> list[str]:
    output=[f"{prefix}.{key}" for key in fields if d.get(key) is None or d.get(key) == "" or d.get(key) == []]
    return output

def check_commodity_codes(invoice: dict) -> list[str]:
    output=[]

    for i, item in enumerate(invoice["items"], start=1):
        code = item.get("commodity_code")
        if not code:
            output.append(f"items[{i}].commodity_code - Code is empty")
        elif not code.isdecimal():
            output.append(f"items[{i}].commodity_code - '{code}' Code is not decimal")
        elif not len(code)==10:
            output.append(f"items[{i}].commodity_code - '{code}' Code length is not 10")

    return output

def check_required_fields(invoice: dict) -> list[str]:
    output=missing(invoice,HEADER_FIELDS,"declaration")

    for party in PARTY_OBJECTS:
        output.extend(missing(invoice[party], PARTY_FIELDS, party))

    for i, item in enumerate(invoice["items"], start=1):
        output.extend(missing(item,ITEM_FIELDS,f"items[{i}]"))
        output.extend(missing(item["packaging"],PACKAGING_FIELDS,f"items[{i}].packaging"))
    return output

def check_incoterm(invoice: dict) -> list[str]:
    code=invoice.get("delivery_terms")
    if code not in INCOTERM_CODES:
        return [f"declaration.delivery_terms: '{code}' is not a valid Incoterm code"]
    return []

def check_masses(invoice: dict) -> list[str]:
    gross=invoice.get("total_gross_mass")
    net=invoice.get("total_net_mass")
    if gross is None or net is None:
        return []
    if not float(gross)>=float(net):
        return [f"declaration.total_gross_mass: {gross} is less than total_net_mass {net}"]
    return []

def check_amounts(invoice) -> list[str]:
    items_sum=sum(item["item_amount"] for item in invoice["items"] if item["item_amount"])
    invoice_total_amount_invoiced=invoice.get("total_amount_invoiced")
    diff=abs(invoice_total_amount_invoiced-items_sum)
    if diff > 0.01:
        return [f"declaration.total_amount_invoiced: '{invoice_total_amount_invoiced:.2f}' does not match sum of items {items_sum:.2f}"]
    return []

def check_invoice_date(invoice) -> list[str]:
    date_str = invoice.get("invoice_date")
    date_format = '%Y-%m-%d'

    if not date_str:
        return [] #check_required_fields does that

    today_date=datetime.date.today()

    try:
        invoice_date = datetime.datetime.strptime(date_str, date_format).date()
    except ValueError:
        return [f"declaration.invoice_date: '{date_str}' is not in YYYY-MM-DD format"]

    age = (today_date - invoice_date).days
    if age < 0:
        return[f"declaration.invoice_date: '{date_str}' {-age} days in future"]
    elif  age > MAX_INVOICE_AGE_DAYS:
        return[f"declaration.invoice_date: '{date_str}' is {age} days old (over 2 years)"]
    
    return []

def check_grounded(invoice, document_text)-> list[str]:
    output=[]
    for i, item in enumerate(invoice["items"], start=1):
        code = item.get("commodity_code")
        if not code: 
            continue
        if code not in document_text:
            output.append(f"items[{i}].commodity_code: '{code}' not found in the document")

    return output

def run_all_checks(invoice, document_text=None):
    output = []
    for check in [check_required_fields, check_commodity_codes, check_incoterm,
                  check_masses, check_amounts, check_invoice_date]:
        output.extend(check(invoice))
    if document_text is not None:
        output.extend(check_grounded(invoice, document_text))
    return output

#Test
if __name__ == "__main__":
    #with open("./results/invoice_001.json",encoding="utf-8") as file:
    #    content=json.load(file)
    #    #print(content)
    #    #print("-----------------------------------------------------------")
    #    #print(check_required_fields(content))
    #    #print(check_commodity_codes(content))
    #    #print(load_incoterm_codes("./data/codelists/incoterm_codes.xml"))
    #    print(run_all_checks(content))
    import glob
    #"./test_cases/*.json"
    point_loop_in="./results/*.json"
    for path in sorted(glob.glob(point_loop_in)):
        with open(path, encoding="utf-8") as f:
            print(path, run_all_checks(json.load(f)))
            #print(run_all_checks(json.load(f)))