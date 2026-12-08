import json
from pathlib import Path

import streamlit as st
from groq import APIError
from pydantic import ValidationError

from llm import classify_complaint
from router import route_complaint
from validators import validate_complaint

st.set_page_config(
    page_title="AI Customer Support Router",
    page_icon="🎧",
    layout="centered",
)


def load_evaluation_results():
    file_path = (
        Path(__file__).resolve().parent
        / "data"
        / "evaluation_results.json"
    )

    try:
        with open(file_path, "r", encoding="utf-8") as file:
            return json.load(file)
    except (OSError, json.JSONDecodeError):
        return None


st.title("🎧 AI Customer Support Router")
st.caption("Intelligent complaint classification and Department Routing")

support_tab, performance_tab = st.tabs(
    ["Support Router", "Model Performance"]
)

with support_tab:
    complaint = st.text_area(
        "Enter customer complaint",
        placeholder="Describe your issue here.....",
        height=150,
    )
    analyze = st.button("Analyze Complaint", type="primary")

    if analyze:
        complaint = complaint.strip()
        validation_error = validate_complaint(complaint)

        if validation_error:
            st.warning(validation_error.strip())
        else:
            try:
                with st.spinner("Analyzing complaint..."):
                    result = classify_complaint(complaint)
                    department = route_complaint(result["category"])

                    if result["requires_escalation"]:
                        st.warning("Human review recommended.")
                        st.write(result["escalation_reason"])

                st.success("Complaint classified successfully.")
                st.subheader("Classification Results")
                col1, col2 = st.columns(2)
                col1.metric("Category", result["category"])
                col2.metric("Priority", result["priority"])
                st.subheader("Assigned Department")
                st.info(department)
                st.subheader("Customer Acknowledgement")
                st.write(result["acknowledgement"])
            except json.JSONDecodeError:
                st.error("LLM returned invalid JSON.")
            except ValidationError:
                st.error("LLM response failed validation.")
            except APIError:
                st.error("Failed to communicate with Groq API.")
            except ValueError as error:
                st.error(str(error))

with performance_tab:
    st.subheader("Model Evaluation Report")

    results = load_evaluation_results()

    if results is None:
        st.warning(
            "Evaluation results are unavailable. "
            "Run python evaluation.py first."
        )
    else:
        col1, col2 = st.columns(2)
        col1.metric(
            "Total Complaints",
            results["total_complaints"],
        )
        col2.metric(
            "Failed Requests",
            results["failed_requests"],
        )

        st.divider()

        col3, col4 = st.columns(2)
        col3.metric(
            "Category Accuracy",
            f'{results["category_accuracy"]:.2f}%',
        )
        col4.metric(
            "Priority Accuracy",
            f'{results["priority_accuracy"]:.2f}%',
        )

        col5, col6 = st.columns(2)
        col5.metric(
            "Escalation Accuracy",
            f'{results["escalation_accuracy"]:.2f}%',
        )
        col6.metric(
            "Routing Accuracy",
            f'{results["routing_accuracy"]:.2f}%',
        )

        st.divider()
        st.subheader("Evaluation Performance")

        metrics = {
            "Category": results["category_accuracy"],
            "Priority": results["priority_accuracy"],
            "Escalation": results["escalation_accuracy"],
            "Routing": results["routing_accuracy"],
        }

        for name, score in metrics.items():
            st.write(f"{name}: {score:.2f}%")
            if 0 <= score <= 100:
                st.progress(score / 100)
            else:
                st.warning(
                    f"{name} accuracy is outside the valid 0-100% range."
                )

        st.caption(f'Last evaluated: {results["evaluated_at"]}')
        st.caption(
            "Results are based on a labelled evaluation "
            "dataset, not live customer traffic."
        )
