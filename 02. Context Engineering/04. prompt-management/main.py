import argparse
import logging
import os
from pathlib import Path

from config import IT_SUPPORT_PROMPT_VERSION
from dotenv import load_dotenv
from prompt_manager import (
    PromptSettings,
    RenderedPrompt,
    build_it_support_prompt,
    load_prompt_registry,
)

load_dotenv()


def call_llm(
    prompt: RenderedPrompt,
    user_message: str,
) -> str:
    from openai import OpenAI
    from openai.types.responses import ResponseInputParam

    model = os.getenv("OPENAI_MODEL")

    messages: ResponseInputParam = [
        {
            "role": "developer",
            "content": prompt.content,
        },
        {
            "role": "user",
            "content": user_message,
        },
    ]

    with OpenAI(
        timeout=30.0,
        max_retries=2,
    ) as client:
        count = client.responses.input_tokens.count(
            model=model,
            input=messages,
        )

        if count.input_tokens > 6000:
            raise ValueError("Input token budget exceeded.")

        response = client.responses.create(
            model=model,  # type: ignore
            input=messages,
            max_output_tokens=1000,
            store=False,
        )

        if response.status != "completed":
            raise RuntimeError("The response was incomplete.")

        return response.output_text


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--live", action="store_true")
    args = parser.parse_args()

    logging.basicConfig(level=logging.INFO)

    prompts_dir = Path(__file__).resolve().parent / "prompts"

    registry = load_prompt_registry(prompts_dir)

    version = IT_SUPPORT_PROMPT_VERSION
    # version = os.getenv(
    #     "IT_SUPPORT_PROMPT_VERSION",
    #     "1.1.0",
    # )

    settings = PromptSettings(
        language="English",
        max_steps=5,
    )

    prompt = build_it_support_prompt(
        registry=registry,
        version=version,
        settings=settings,
    )

    logging.info(
        "Prompt loaded: name=%s version=%s sha256=%s",
        prompt.name,
        prompt.version,
        prompt.template_sha256,
    )

    if args.live:
        print(
            call_llm(
                prompt,
                "My laptop cannot connect to company Wi-Fi.",
            )
        )
    else:
        print(prompt.content)


if __name__ == "__main__":
    main()
