import logging
from typing import TypeVar

from openai import (
    APIConnectionError,
    APIStatusError,
    APITimeoutError,
    BadRequestError,
    OpenAI,
    RateLimitError,
)
from pydantic import BaseModel, ValidationError

logger = logging.getLogger(__name__)

T = TypeVar("T", bound=BaseModel)


class StructuredOutputError(RuntimeError):
    pass


class ModelRefusalError(StructuredOutputError):
    pass


class IncompleteResponseError(StructuredOutputError):
    pass


class SchemaConfigurationError(StructuredOutputError):
    pass


class OutputValidationError(StructuredOutputError):
    pass


class StructuredLLMClient:
    def __init__(
        self,
        model: str = "gpt-6.3-astra",
        client: OpenAI | None = None,
    ) -> None:

        self.model = model

        self.client = client or OpenAI(
            timeout=30.0,
            max_retries=2,
        )

    def generate(
        self,
        *,
        message: str,
        instructions: str,
        output_model: type[T],
    ) -> T:

        message = message.strip()

        if not message:
            raise ValueError("Message cannot be empty.")

        if len(message) > 4000:
            raise ValueError("Message is too long.")

        try:
            response = self.client.responses.create(
                model=self.model,
                instructions=instructions,
                input=message,
                text={
                    "format": {
                        "type": "json_schema",
                        "name": output_model.__name__,
                        "schema": (output_model.model_json_schema()),
                        "strict": True,
                    }
                },
                max_output_tokens=2000,
                store=False,
            )

        except BadRequestError as exc:
            logger.error(
                "Invalid OpenAI request: request_id=%s",
                exc.request_id,
            )

            raise SchemaConfigurationError(
                "Invalid request or unsupported schema."
            ) from exc

        except RateLimitError as exc:
            raise StructuredOutputError("OpenAI rate or quota limit reached.") from exc

        except APITimeoutError as exc:
            raise StructuredOutputError("OpenAI request timed out.") from exc

        except APIConnectionError as exc:
            raise StructuredOutputError("Unable to connect to OpenAI.") from exc

        except APIStatusError as exc:
            logger.error(
                "OpenAI API error: status=%s request_id=%s",
                exc.status_code,
                exc.request_id,
            )

            raise StructuredOutputError("OpenAI API request failed.") from exc

        if response.status == "incomplete":
            details = response.incomplete_details

            reason = details.reason if details is not None else "unknown"

            raise IncompleteResponseError(f"Incomplete response: {reason}")

        if response.status != "completed":
            raise StructuredOutputError(f"Unexpected status: {response.status}")

        # Find final structured text.
        text_parts: list[str] = []

        for item in response.output:
            if item.type != "message":
                continue

            phase = getattr(item, "phase", None)

            if phase not in (None, "final_answer"):
                continue

            for content in item.content:
                if content.type == "refusal":
                    raise ModelRefusalError("The model refused the request.")

                if content.type == "output_text":
                    text_parts.append(content.text)

        raw_output = "".join(text_parts)

        if not raw_output.strip():
            raise OutputValidationError("The response contains no structured text.")

        try:
            result = output_model.model_validate_json(raw_output)

        except ValidationError as exc:
            logger.warning(
                "Output validation failed: response_id=%s",
                response.id,
            )

            raise OutputValidationError(
                "Generated data failed local validation."
            ) from exc

        logger.info(
            "Structured output completed: response_id=%s model=%s schema=%s",
            response.id,
            self.model,
            output_model.__name__,
        )

        return result

    def close(self) -> None:
        self.client.close()
