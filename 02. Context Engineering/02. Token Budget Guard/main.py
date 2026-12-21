from init import init_project
from openai import OpenAI
from token_budget import TokenBudget

init_project()

from settings.config import get_settings

settings = get_settings()


def main() -> None:
    model = settings.openai_model

    budget = TokenBudget(
        total_tokens=7000,
        reserved_output_tokens=1000,
    )

    developer_prompt = (
        "You are an enterprise IT support assistant. "
        "Provide clear and concise troubleshooting guidance."
    )

    user_message = "My laptop cannot connect to the company Wi-Fi."

    with OpenAI(
        timeout=30.0,
        max_retries=2,
    ) as client:
        messages = [
            {
                "role": "developer",
                "content": developer_prompt,
            },
            {
                "role": "user",
                "content": user_message,
            },
        ]

        count_result = client.responses.input_tokens.count(
            model=model,
            input=messages,  # type: ignore
        )

        input_tokens = count_result.input_tokens

        # Validate before generating a response.
        budget.validate(input_tokens)

        print(f"Input tokens: {input_tokens}")
        print(f"Input budget: {budget.max_input_tokens}")
        print(f"Reserved output: {budget.reserved_output_tokens}")

        response = client.responses.create(
            model=model,
            input=messages,  # type: ignore
            max_output_tokens=budget.reserved_output_tokens,
            store=False,
        )

        if response.status != "completed":
            raise RuntimeError(f"Incomplete response: {response.status}")

        print(f"\nAnswer: {response.output_text}")

        if response.usage is not None:
            print("\nActual token usage:")
            print(response.usage.model_dump_json(indent=2))


main()
