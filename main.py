import json

from groq import APIError
from pydantic import ValidationError

from llm import classify_complaint
from router import route_complaint
from validators import validate_complaint


def main():
    complaint = input("Enter your complaint: ").strip()
    validation_error = validate_complaint(complaint)

    if validation_error:
        print(validation_error)
        return

    try:
        result = classify_complaint(complaint)
        route_complaint(result["category"])
        print("Category:\t", result["category"])
        print("Priority:\t", result["priority"])
        print("Acknowledgement:\t", result["acknowledgement"])
        print("Escalation Requinired:\t",result["requires_escalation"])

        if result["requires_escalation"]:
            print("Escalation Reason:\t",result["escalation_reason"])
            
    except json.JSONDecodeError:
        print("LLM returned is Invalid Json.\t")
    except ValidationError:
        print("LLM response faild validation.\t")
    except APIError:
        print("Failed to Communicate with Groq API error.\t")
    except ValueError as error:
        print(error)



if __name__ == "__main__":
    main()
