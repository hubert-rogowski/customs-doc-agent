import json
from pathlib import Path
from agent import process_invoice
from make_test_pdfs import EXPECTED

Path("agent_results").mkdir(exist_ok=True)

#path=Path("agent_tests/04_code_9_digits.pdf")
#result = process_invoice(path)
#print(path.name, result["status"], result["turns"])
#if result["status"] == "ok":
#    with open(f"agent_results/{path.stem}.json", "w", encoding="utf-8") as f:
#        json.dump(result["invoice"], f, indent=2, ensure_ascii=False)


for path in sorted(Path("agent_tests").glob("*.pdf")):
    result = process_invoice(path)
    if EXPECTED[path.stem] == result["status"]:
        print(path.name, EXPECTED.get(path.stem), result["status"], result["turns"], "✔")
    else:
        print(path.name, EXPECTED.get(path.stem), result["status"], result["turns"], "✘")

    if result["status"] == "ok":
        with open(f"agent_results/{path.stem}.json", "w", encoding="utf-8") as f:
            json.dump(result["invoice"], f, indent=2, ensure_ascii=False)

#path=Path("agent_tests/04_code_9_digits.pdf")
#for turn in range(20):
#    result = process_invoice(path)
#    print(f"RUN: {turn} NAME--------------------------------------------------")
#    if EXPECTED[path.stem] == result["status"]:
#        print(path.name, EXPECTED.get(path.stem), result["status"], result["turns"], "✔")
#    else:
#        print(path.name, EXPECTED.get(path.stem), result["status"], result["turns"], "✘")
#
#    if result["status"] == "ok":
#        with open(f"agent_results/{path.stem}.json", "w", encoding="utf-8") as f:
#            json.dump(result["invoice"], f, indent=2, ensure_ascii=False)
#
#    print("REASON------------------------------------------------------------")
#    print(result["reason"])
#    print("------------------------------------------------------------------")