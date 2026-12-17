import pytest

from pydantic import ValidationError

from schemas import TicketClassification


def valid_ticket() -> dict:
    return {
        "category": "network",
        "summary": "Cannot connect to Wi-Fi",
        "affected_users": 1,
        "needs_clarification": False,
    }


def test_valid_ticket():
    ticket = TicketClassification.model_validate(valid_ticket())

    assert ticket.category == "network"
    assert ticket.affected_users == 1


def test_invalid_category():
    data = valid_ticket()
    data["category"] = "invalid-category"

    with pytest.raises(ValidationError):
        TicketClassification.model_validate(data)


def test_negative_affected_users():
    data = valid_ticket()
    data["affected_users"] = -1

    with pytest.raises(ValidationError):
        TicketClassification.model_validate(data)


def test_empty_summary():
    data = valid_ticket()
    data["summary"] = "   "

    with pytest.raises(ValidationError):
        TicketClassification.model_validate(data)


def test_unexpected_property():
    data = valid_ticket()
    data["employee_id"] = "EMP999"

    with pytest.raises(ValidationError):
        TicketClassification.model_validate(data)


def test_nullable_affected_users():
    data = valid_ticket()
    data["affected_users"] = None

    result = TicketClassification.model_validate(data)

    assert result.affected_users is None


def test_required_field_is_missing():
    data = valid_ticket()
    del data["summary"]

    with pytest.raises(ValidationError):
        TicketClassification.model_validate(data)
