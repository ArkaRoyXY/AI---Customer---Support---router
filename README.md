# AI Customer Support Router

## Project overview

A small Generative AI application that classifies customer complaints with Groq, validates the structured response, and recommends a support department. It provides terminal and Streamlit interfaces, plus an experimental script for comparing model responses against a labeled dataset.

## Business problem

Customer complaints arrive in different forms and need to be triaged consistently. Manually identifying the type and urgency of each complaint can take time and lead to inconsistent routing.

## Proposed solution

The application sends a complaint to a language model with a classification prompt. It parses the JSON response, validates its fields with Pydantic, and maps the category and escalation decision to a recommended department.

**The application recommends departments only. It does not submit tickets, contact support teams, issue refunds, or process refund requests.**

## Key features

- Classifies complaints into Billing, Technical, Refund, Account, or General.
- Assigns High, Medium, or Low priority.
- Produces a short acknowledgement.
- Predicts whether a complaint should be escalated and provides an escalation reason.
- Requests JSON output and validates it against a Pydantic schema.
- Routes recognized categories to a department and supports Human Support escalation.
- Rejects empty complaints and complaints longer than 2,000 characters.
- Offers terminal and Streamlit interfaces.
- Includes a labeled JSON dataset and an experimental evaluation script.
- Handles common API, JSON parsing, and validation errors.

## Technology stack

- Python 3.11+
- Groq Python SDK and Groq API
- `openai/gpt-oss-120b` model
- Pydantic
- python-dotenv
- Streamlit
- Pytest

## Project architecture

```mermaid
flowchart TD
    User[Customer complaint] --> CLI[main.py - terminal interface]
    User --> UI[app.py - Streamlit interface]
    Data[data/evaluation_data.json] --> Eval[evaluation.py]
    CLI --> Validator[validators.py]
    UI --> Validator
    Validator -->|valid input| LLM[llm.py]
    Eval --> LLM
    LLM --> Prompt[prompts.py - system prompt]
    LLM --> Groq[Groq API]
    Groq --> LLM
    LLM --> Schema[schemas.py - Pydantic validation]
    LLM --> Result[Validated classification]
    Result --> Router[router.py - department and escalation routing]
    Result --> Eval
    Eval --> Router
    Router --> Eval
    Router --> CLI
    Router --> UI
    Eval --> Metrics[Evaluation report]
```

## Folder structure

```text
AI Customer Support Router/
├── app.py
├── evaluation.py
├── llm.py
├── main.py
├── prompts.py
├── router.py
├── schemas.py
├── validators.py
├── requirements.txt
├── .env.example
├── .gitignore
├── README.md
├── data/
│   └── evaluation_data.json
└── tests/
    ├── test_router.py
    └── test_schemas.py
```

The local `.env`, virtual environments, and generated cache files are not part of the project structure tracked by Git.

## Python module responsibilities

- **`main.py`** — Reads terminal input, coordinates validation, classification, routing, and output, and handles application exceptions.
- **`app.py`** — Provides the Streamlit interface and reuses the backend validator, classifier, and router.
- **`llm.py`** — Loads environment variables, initializes the Groq client, requests a JSON response, parses it, and validates it with `ComplaintResponse`.
- **`prompts.py`** — Stores the system prompt used to classify complaints.
- **`schemas.py`** — Defines the Pydantic response schema, allowed category and priority values, and nonblank acknowledgement validation.
- **`router.py`** — Maps complaint categories to support departments and uses Human Support for unknown categories.
- **`validators.py`** — Checks for empty complaints and the 2,000-character limit, shared by both interfaces.
- **`evaluation.py`** — Loads the labeled evaluation dataset, calls the classifier for each sample, and prints comparison metrics.
- **`data/evaluation_data.json`** — Contains example complaints and expected category, priority, escalation, and department labels.

## Application workflow

1. The user enters a complaint in the terminal or Streamlit interface.
2. The interface trims surrounding whitespace and calls `validate_complaint()`.
3. If the complaint is valid, `classify_complaint()` sends it to Groq with the system prompt and requests JSON.
4. The response is parsed and checked against the Pydantic schema.
5. `route_complaint()` maps the category and escalation decision to a recommended department.
6. The interface displays the classification, priority, acknowledgement, and escalation details; Streamlit also displays the department recommendation.

The router can recommend Human Support when escalation is required. Currently, `main.py` and `app.py` call it with the category only, so the interfaces do not pass through the model's escalation flag when choosing the department. See [Current limitations](#current-limitations).

## Installation on Windows

Use Python 3.11 or newer. From PowerShell in the project directory:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If PowerShell prevents environment activation, either adjust the execution policy for your user according to your organization's guidance or run the commands using `.\.venv\Scripts\python.exe` directly.

## Environment variable configuration

Create a local `.env` from the example:

```powershell
Copy-Item .env.example .env
```

Edit `.env` and replace the placeholder with your own Groq API key:

```dotenv
GROQ_API_KEY=your_api_key_here
```

Keep the real key private. `.env` is ignored by Git; `.env.example` contains only a placeholder.

## Run from the terminal

With the environment activated:

```powershell
python main.py
```

Enter a complaint when prompted. The terminal prints the category, priority, and acknowledgement.

## Run the Streamlit interface

```powershell
streamlit run app.py
```

Open the local URL printed by Streamlit. Submit a complaint to see the classification and recommended department.

## Run the Pytest tests

```powershell
python -m pytest
```

The tests cover department routing (including the router's escalation behavior) and Pydantic response validation. They do not make live Groq API calls.

## Run the evaluation

```powershell
python evaluation.py
```

The script reads `data/evaluation_data.json` and sends each complaint to Groq. It requires a working API key and network access, and uses API quota. Its report is intended to compare predicted category, priority, escalation, and routing with the dataset labels.

**Do not rely on the current category or priority accuracy values:** `evaluation.py` increments `category_correct` for matching priorities as well as matching categories, and never increments `priority_correct`. As a result, category accuracy can be inflated and priority accuracy remains zero. The script has not been run as part of this README update; fix the metric counters before using its scores.

## Example complaints and illustrative outputs

The following are examples of possible model responses, not fixed outputs; wording and classification can vary.

**Complaint:** “I was charged twice for this month's subscription.”

```text
Category: Billing
Priority: High
Requires escalation: false
Escalation reason:
Recommended department: Billing Support
Acknowledgement: I'm sorry about the duplicate charge. Your complaint has been categorized as a billing issue.
```

**Complaint:** “The mobile app closes whenever I try to upload a document.”

```text
Category: Technical
Priority: Medium
Requires escalation: false
Escalation reason:
Recommended department: Technical Support
Acknowledgement: I'm sorry you're having trouble uploading your document. Your complaint has been categorized as a technical issue.
```

These illustrative responses do not promise a refund, investigation, or other action. The application only recommends a department; it does not submit a ticket or process a refund.

## Generative AI concepts demonstrated

- Prompt-based classification with a system prompt.
- Constrained structured output requested in JSON format.
- Parsing and schema validation of model-generated data.
- Model-generated escalation decisions and escalation reasons.
- Temperature configuration for more consistent responses.
- Separation of model instructions, validation, routing, and user interface code.
- Treating customer complaints as data rather than instructions in the prompt.
- Comparing predictions with a labeled dataset (evaluation script; see its current metric limitation below).

## Current limitations

- A valid Groq API key and network access are needed for live classification.
- Model output can vary and may misclassify a complaint; schema validation checks format and allowed values, not factual correctness.
- Complaints and results are not saved between runs.
- The application recommends a department but does not submit tickets, contact support teams, or process refunds.
- The terminal and Streamlit interfaces do not pass the model's escalation flag to `route_complaint()`, so an escalation can be displayed without changing the displayed department to Human Support.
- The evaluation script's category and priority counters are currently incorrect; do not treat those accuracy values as valid until fixed.
- Automated tests cover local routing and schema behavior, not live model quality or API availability.

## Future improvements

- Correct the evaluation metric counters and add tests for the evaluation calculations.
- Pass the escalation flag from both interfaces to the department router.
- Add focused tests for input validation and mocked API responses.
- Add clearer diagnostic details for users while keeping sensitive information out of logs.
- Evaluate classification quality with a documented, human-reviewed test set.
- Consider integrating a ticketing system only if the project later needs actual ticket submission.
