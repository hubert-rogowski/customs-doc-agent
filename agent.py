import openai
import pdfplumber

from pathlib import Path
from pydantic import BaseModel
from schema import InvoiceExtraction
from dotenv import load_dotenv
from checks import run_all_checks
load_dotenv()


SYSTEM_PROMPT = (
    "You extract data from a commercial invoice. Extract only what is written on it. "
    "Return all dates as ISO YYYY-MM-DD; the 4-digit number is always the year. "
    "Dates written with dots (dd.mm.yyyy) are always day-first. "
    "Extract the invoice, then call run_checks with it. If run_checks returns errors, "
    "fix only what the document supports and call it again. "
    "If an error cannot be fixed from the document, call flag_for_review. "
 #   "Never change a value just to pass a check. "
 #   "Only change it if the document shows the corrected value; otherwise flag."
)
MAX_TURNS = 5

class FlagForReview(BaseModel):
    reason: str


def process_invoice(pdf_path:str) -> dict:

    client = openai.OpenAI()
    tools = [
        openai.pydantic_function_tool(InvoiceExtraction, name="run_checks",
            description="Submit the extracted invoice. Returns validation errors, or OK."),
        openai.pydantic_function_tool(FlagForReview, name="flag_for_review",
            description="Use when the invoice cannot be fixed. Give the reason."),
    ]

    with pdfplumber.open(Path(pdf_path)) as file:
        content=file.pages[0].extract_text()

    output={"status":"max_turns", 
            "invoice": None, 
            "errors":[], 
            "reason":None, 
            "turns":0}

    messages=[{"role": "system", "content": SYSTEM_PROMPT},
              {"role": "user", "content": content}]
    for turn in range(MAX_TURNS):
        output["turns"] = turn+1

        response = client.chat.completions.create(
            model = "gpt-6-luna",
            reasoning_effort = "none",
            tools = tools,
            messages = messages,
        )
        message = response.choices[0].message
        messages.append(message)

        if not message.tool_calls:
            break   #Model doesn't need to call any tool
        
        for tool_call in message.tool_calls:
            if tool_call.function.name == "run_checks":
            
                invoice_str = InvoiceExtraction.model_validate_json(tool_call.function.arguments)
                invoice_dict = invoice_str.model_dump(mode="json")
    
                output["errors"] = run_all_checks(invoice_dict,content)
    
                messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": "OK" if not output["errors"] else "\n".join(output["errors"]),
                })
    
                output["invoice"] = invoice_dict
    
            elif tool_call.function.name == "flag_for_review":
                output["reason"]=FlagForReview.model_validate_json(tool_call.function.arguments).reason
    
                output["status"] = "flagged"
                messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": "Noted",
                })
        
    
    if output["status"] == "flagged":
        pass
    elif output["errors"] == []:
        if output["invoice"] is None:
            output["status"]="no_submission"
        else:
            output["errors"]=run_all_checks(output["invoice"],content)
            if output["errors"] == []:
                output["status"]="ok"
    else:
        output["status"]="unresolved"

    return output

if __name__ == "__main__":
    pass
