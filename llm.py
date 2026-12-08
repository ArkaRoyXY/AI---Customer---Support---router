import json

from dotenv import load_dotenv
from groq import Groq

from prompts import SYSTEM_PROMPT
from schemas import ComplaintResponse

load_dotenv()

client = Groq()


def classify_complaint(complaint):
    response = client.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": complaint},
        ],
        temperature=0,
        response_format={"type": "json_object"},
    )

    result = response.choices[0].message.content

    if not result:
        raise ValueError("Empty LLM response")

    parsed_result = json.loads(result)
    validated_result = ComplaintResponse(**parsed_result)
    return validated_result.model_dump()
