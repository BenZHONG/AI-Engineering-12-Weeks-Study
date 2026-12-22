from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
from string import Template
from typing import Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    ValidationError,
    field_validator,
)


class PromptError(RuntimeError):
    pass


class PromptLoadError(PromptError):
    pass


class PromptNotFoundError(PromptError):
    pass


class PromptRenderError(PromptError):
    pass


@dataclass(frozen=True)
class RenderedPrompt:
    name: str
    version: str
    content: str
    template_sha256: str


class PromptTemplate(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        strict=True,
    )

    name: str = Field(pattern=r"^[a-z][a-z0-9_]*$")
    version: str = Field(pattern=r"^\d+\.\d+\.\d+$")
    body: str

    @field_validator("body")
    @classmethod
    def validate_body(cls, value: str) -> str:
        value = value.strip()

        if not value:
            raise ValueError("Prompt body cannot be empty.")

        if not Template(value).is_valid():
            raise ValueError("Invalid template syntax.")

        return value

    @property
    def variables(self) -> frozenset[str]:
        return frozenset(Template(self.body).get_identifiers())

    def render(
        self,
        values: Mapping[str, str],
    ) -> RenderedPrompt:
        provided = set(values)
        missing = self.variables - provided
        unexpected = provided - self.variables

        if missing or unexpected:
            raise PromptRenderError(
                f"Missing variables: {sorted(missing)}; "
                f"unexpected variables: {sorted(unexpected)}"
            )

        if not all(isinstance(value, str) for value in values.values()):
            raise PromptRenderError("Template values must be strings.")

        content = Template(self.body).substitute(values)

        return RenderedPrompt(
            name=self.name,
            version=self.version,
            content=content,
            template_sha256=sha256(self.body.encode("utf-8")).hexdigest(),
        )


class PromptRegistry:
    def __init__(
        self,
        templates: Iterable[PromptTemplate],
    ) -> None:
        self._templates: dict[tuple[str, str], PromptTemplate] = {}

        for template in templates:
            key = (template.name, template.version)

            if key in self._templates:
                raise PromptLoadError(f"Duplicate prompt: {key}")

            self._templates[key] = template

    def get(
        self,
        name: str,
        version: str,
    ) -> PromptTemplate:
        key = (name, version)

        try:
            return self._templates[key]
        except KeyError:
            raise PromptNotFoundError(f"Prompt not found: {name} {version}") from None


class PromptSettings(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        strict=True,
    )

    language: Literal["English", "Chinese"] = "English"
    max_steps: int = Field(default=5, ge=1, le=10)

    def template_values(self) -> dict[str, str]:
        return {
            "language": self.language,
            "max_steps": str(self.max_steps),
        }


PROMPT_NAME = "it_support"
SUPPORTED_VERSIONS = ("1.0.0", "1.1.0")
REQUIRED_VARIABLES = frozenset({"language", "max_steps"})


def load_prompt_registry(
    prompts_dir: Path,
) -> PromptRegistry:
    templates = []

    for version in SUPPORTED_VERSIONS:
        filename = f"{PROMPT_NAME}_v{version}.txt"

        try:
            body = (prompts_dir / filename).read_text(encoding="utf-8")

            template = PromptTemplate(
                name=PROMPT_NAME,
                version=version,
                body=body,
            )
        except (OSError, UnicodeError, ValidationError) as exc:
            raise PromptLoadError(f"Cannot load prompt: {filename}") from exc

        if template.variables != REQUIRED_VARIABLES:
            raise PromptLoadError(f"Unexpected template variables: {filename}")

        templates.append(template)

    return PromptRegistry(templates)


def build_it_support_prompt(
    registry: PromptRegistry,
    version: str,
    settings: PromptSettings,
) -> RenderedPrompt:
    template = registry.get(PROMPT_NAME, version)

    return template.render(settings.template_values())
