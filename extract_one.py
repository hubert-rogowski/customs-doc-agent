from schema import InvoiceExtraction
import pdfplumber
from dotenv import load_dotenv
import openai
from pathlib import Path


load_dotenv()


system_prompt = (
    "You extract data from a commercial invoice. Extract only what is written on it. "
    "Return all dates as ISO YYYY-MM-DD; the 4-digit number is always the year. "
    "Dates written with dots (dd.mm.yyyy) are always day-first."
)


Path("results").mkdir(exist_ok=True)
client = openai.OpenAI()

for pdf_path in sorted(Path("output").glob("*.pdf")):
    with pdfplumber.open(pdf_path) as file:
        content=file.pages[0].extract_text()
        completion = client.chat.completions.parse(
        model="gpt-6-luna",
        messages=[
            {"role": "system", "content": system_prompt},   
            {"role": "user", "content": content},       
        ],
        response_format=InvoiceExtraction
        )
        print(pdf_path.name, "done")

    invoice = completion.choices[0].message.parsed
    for item in invoice.items:
        if not item.packaging.shipping_marks:
            item.packaging.shipping_marks = "."

    result = invoice.model_dump_json(indent=2)

    with open(f"./results/{pdf_path.stem}.json", "w", encoding="utf-8") as result_file:
        result_file.write(result)