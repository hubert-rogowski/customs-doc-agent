from pathlib import Path
import json

SKIP_FIELDS = {"exchange_rate", "shipping_marks"}

def read_json(path):
    with open(path,encoding="utf-8") as json_data:
        return json.load(json_data)

correct={}
total_invoices = 0

for ground_truth_path in sorted(Path("output").glob("*.json")):
    extracted_file=f"./results/{ground_truth_path.stem}.json"

    ground_truth_data=read_json(ground_truth_path)
    extracted_data=read_json(extracted_file)

    for key in ground_truth_data:
        if key in SKIP_FIELDS:
            continue
        if key not in correct: 
            correct[key] = 0
        if ground_truth_data[key]==extracted_data.get(key): 
            correct[key] += 1

    total_invoices += 1
    print(ground_truth_data["items"][0])
    print(extracted_data["items"][0])
    break
for key in correct:
    print(f"{key}:{correct[key]/total_invoices*100:.1f}%")

print(f"Total: {sum(correct.values()) / (len(correct) * total_invoices) * 100:.1f}%")