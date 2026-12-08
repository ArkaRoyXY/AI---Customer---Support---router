from pydantic import ValidationError
from schemas import ComplaintResponse
import pytest

def test_valid_response():
    result = ComplaintResponse (category="Billing",priority="High",acknowledgement="Thank You",requires_escalation=False, escalation_reason = "")

    assert result.category == "Billing"
    assert result.priority == "High"

def test_invalid_category():
    with pytest.raises(ValidationError):
        ComplaintResponse(category="Unknown",priority="High",acknowledgement="Thank You",requires_escalation=False, escalation_reason = "")

def test_invalid_priority():
    with pytest.raises(ValidationError):
        ComplaintResponse(category="Billing",priority="Urgent",acknowledgement="Thank You",requires_escalation=False, escalation_reason = "")

def test_empty_acknowledgement():
    with pytest.raises(ValidationError):
        ComplaintResponse(category="Billing",priority="High",acknowledgement=" ",requires_escalation=False, escalation_reason = "")
    