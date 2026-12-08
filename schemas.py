from typing import Literal

from pydantic import BaseModel, Field, field_validator


class ComplaintResponse(BaseModel):
    category: Literal["Billing", "Technical", "Refund", "Account", "General"]
    priority: Literal["High", "Medium", "Low"]
    acknowledgement: str = Field(min_length=1)
    requires_escalation: bool
    escalation_reason: str

    @field_validator("acknowledgement")
    @classmethod
    def acknowledgement_must_not_be_blank(cls, value: str) -> str:
        # min_length counts whitespace, so reject whitespace-only text explicitly.
        if not value.strip():
            raise ValueError("Acknowledgement cannot be blank")
        return value
