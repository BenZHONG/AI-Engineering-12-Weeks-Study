from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest
from schemas import TicketClassification
from structured_client import (
    IncompleteResponseError,
    ModelRefusalError,
    OutputValidationError,
    StructuredLLMClient,
)

VALID_JSON = """
{
    "category": "network",
    "summary": "Wi-Fi unavailable",
    "affected_users": 1,
    "needs_clarification": false
}
"""


def make_client(response):
    mock_client = MagicMock()
    mock_client.responses.create.return_value = response

    return StructuredLLMClient(client=mock_client)


def completed_response(content):
    return SimpleNamespace(
        id="resp_test_001",
        status="completed",
        output=[
            SimpleNamespace(
                type="message",
                content=[content],
            )
        ],
    )


def generate(client):
    return client.generate(
        message="My Wi-Fi is not working.",
        instructions="Classify the IT issue.",
        output_model=TicketClassification,
    )


def test_successful_response():
    response = completed_response(
        SimpleNamespace(
            type="output_text",
            text=VALID_JSON,
        )
    )

    client = make_client(response)

    result = generate(client)

    assert result.category == "network"


def test_model_refusal():
    response = completed_response(
        SimpleNamespace(
            type="refusal",
            refusal="Unable to process this request.",
        )
    )

    client = make_client(response)

    with pytest.raises(ModelRefusalError):
        generate(client)


def test_incomplete_response():
    response = SimpleNamespace(
        status="incomplete",
        incomplete_details=SimpleNamespace(reason="max_output_tokens"),
    )

    client = make_client(response)

    with pytest.raises(IncompleteResponseError):
        generate(client)


def test_invalid_json():
    response = completed_response(
        SimpleNamespace(
            type="output_text",
            text="{invalid json",
        )
    )

    client = make_client(response)

    with pytest.raises(OutputValidationError):
        generate(client)


def test_empty_message():
    client = StructuredLLMClient(client=MagicMock())

    with pytest.raises(ValueError):
        client.generate(
            message="   ",
            instructions="Classify the issue.",
            output_model=TicketClassification,
        )
