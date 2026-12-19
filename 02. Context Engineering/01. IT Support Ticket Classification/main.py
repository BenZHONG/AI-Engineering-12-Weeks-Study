from init import init_project
from openai import OpenAI
from prompts import (
    TICKET_CLASSIFICATION_PROMPT,
    TICKET_CLASSIFICATION_PROMPT_VERSION,
    TICKET_PRIORITY_PROMPT,
    TICKET_PRIORITY_PROMPT_VERSION,
)

init_project()

from settings.config import get_settings

settings = get_settings()

ALLOWED_CATEGORIES = {
    "NETWORK",
    "HARDWARE",
    "SOFTWARE",
    "ACCOUNT",
    "OTHER",
}

ALLOWED_PRIORITIES = {
    "P1",
    "P2",
    "P3",
    "P4",
    "Request clarification",
}


def get_response(
    client: OpenAI, model: str, message: str, developer_prompt: str
) -> str:
    message = message.strip()

    if not message:
        raise ValueError("Message cannot be empty.")

    response = client.responses.create(
        model=model,
        input=[
            {
                "role": "developer",
                "content": developer_prompt,
            },
            {
                "role": "user",
                "content": message,
            },
        ],
        store=False,
    )

    if response.status != "completed":
        raise RuntimeError("Model response was not completed.")

    return response.output_text.strip()


def get_ticket_category(
    client: OpenAI,
    model: str,
    message: str,
) -> str:

    category = get_response(
        client=client,
        model=model,
        message=message,
        developer_prompt=TICKET_CLASSIFICATION_PROMPT,
    ).strip()

    if category not in ALLOWED_CATEGORIES:
        raise ValueError("Model returned an invalid category.")

    return category


def get_ticket_priority(
    client: OpenAI,
    model: str,
    message: str,
) -> str:

    priority = get_response(
        client=client,
        model=model,
        message=message,
        developer_prompt=TICKET_PRIORITY_PROMPT,
    ).strip()

    if priority not in ALLOWED_PRIORITIES:
        raise ValueError(f"Model returned an invalid priority: {priority}.")

    return priority


def classify_ticket_category() -> None:
    messages = [
        "My laptop cannot connect to Wi-Fi.",
        "My account has been locked.",
        "Microsoft Teams keeps crashing.",
    ]

    print(f"Prompt version: {TICKET_CLASSIFICATION_PROMPT_VERSION}")

    with OpenAI(
        timeout=30.0,
        max_retries=2,
    ) as client:
        for message in messages:
            category = get_ticket_category(
                client=client,
                model=settings.openai_model,
                message=message,
            )

            print(f"\nRequest: {message}")
            print(f"Category: {category}")


def classify_ticket_priority() -> None:
    messages = [
        "All Sydney employees have lost network access.",
        "Several Finance employees cannot access the payroll system.",
        "My Outlook application keeps crashing.",
        "Please install an approved PDF reader.",
        "My laptop has a problem.",
    ]

    print(f"Prompt version: {TICKET_PRIORITY_PROMPT_VERSION}")

    with OpenAI(
        timeout=30.0,
        max_retries=2,
    ) as client:
        for message in messages:
            priority = get_ticket_priority(
                client=client,
                model=settings.openai_model,
                message=message,
            )

            print(f"\nRequest: {message}")
            print(f"Category: {priority}")


def main() -> None:
    # classify_ticket_category()
    classify_ticket_priority()


if __name__ == "__main__":
    main()
