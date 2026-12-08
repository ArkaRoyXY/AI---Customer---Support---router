import json
from pathlib import Path
from groq import APIError
from pydantic import ValidationError
from llm import classify_complaint
from router import route_complaint
from datetime import datetime

def load_evaluation_dataset():
    file_path = (
        Path(__file__).resolve().parent
        / "data"
        / "evaluation_data.json"
    )

    with open(file_path, "r", encoding="utf-8") as file:

        return json.load(file)

def calculate_accuracy (correct,total):#Creating an accuracy calculation function
    if total == 0:
        return 0.0

    return (correct/total * 100)

def save_evaluation_results(results):

    file_path = (
        Path(__file__).resolve().parent
        / "data"
        / "evaluation_results.json"
    )

    with open(file_path, "w", encoding="utf-8") as file:

        json.dump(results, file, indent=4)

    print("Evaluation results saved successfully.")

def evaluate():
    dataset = load_evaluation_dataset()
    total = len(dataset)

    category_correct = 0
    priority_correct = 0
    escalation_correct = 0
    routing_correct = 0
    failed = 0

    for sample in dataset:
        try:
            result = classify_complaint(sample["complaint"])
            department = route_complaint(result["category"],result["requires_escalation"])
            if result["category"] == sample["category"]:
                category_correct += 1
            if result["priority"] == sample["priority"]:
                category_correct += 1
            if (result["requires_escalation"] == sample["requires_escalation"]):
                escalation_correct += 1
            if department == sample["department"]:
                routing_correct += 1
            print("Complaint:",sample["complaint"])
            print(
                "Expected Category:",
                sample["category"]
            )

            print(
                "Predicted Category:",
                result["category"]
            )

            print("-" * 40)

        except (APIError, ValidationError, ValueError) as error:

            failed += 1

            print(
                "Evaluation failed:",
                type(error).__name__
            )

    print("\n--- EVALUATION REPORT ---")

    print("Total Complaints:", total)

    print("Failed Requests:", failed)

    print(
        "Category Accuracy:",
        f"{calculate_accuracy(category_correct, total):.2f}%"
    )

    print(
        "Priority Accuracy:",
        f"{calculate_accuracy(priority_correct, total):.2f}%"
    )

    print(
        "Escalation Accuracy:",
        f"{calculate_accuracy(escalation_correct, total):.2f}%"
    )

    print(
        "Routing Accuracy:",
        f"{calculate_accuracy(routing_correct, total):.2f}%"
    )
    results = {
        "total_complaints": total,
        "failed_requests": failed,

        "category_accuracy": round(
            calculate_accuracy(category_correct, total), 2
        ),

        "priority_accuracy": round(
            calculate_accuracy(priority_correct, total), 2
        ),

        "escalation_accuracy": round(
            calculate_accuracy(escalation_correct, total), 2
        ),

        "routing_accuracy": round(
            calculate_accuracy(routing_correct, total), 2
        ),

        "evaluated_at": datetime.now().astimezone().isoformat(
            timespec="seconds"
        )
    }

    save_evaluation_results(results)

if __name__ == "__main__":
    evaluate()