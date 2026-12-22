from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Skill:
    name: str
    description: str
    keywords: tuple[str, ...]
    required_permission: str


SKILL_REGISTRY = (
    Skill(
        name="wifi-troubleshooting",
        description="Troubleshoot company Wi-Fi problems.",
        keywords=("wi-fi", "wifi", "wireless"),
        required_permission="knowledge:read",
    ),
    Skill(
        name="ticket-creation",
        description="Prepare IT support tickets.",
        keywords=(
            "create a ticket",
            "create a support ticket",
            "raise a ticket",
            "open a ticket",
        ),
        required_permission="tickets:create",
    ),
)


def select_skills(
    message: str,
    permissions: frozenset[str],
) -> list[Skill]:
    message = message.casefold()

    selected = []

    for skill in SKILL_REGISTRY:
        # Permission filtering comes first.
        if skill.required_permission not in permissions:
            continue

        if any(keyword in message for keyword in skill.keywords):
            selected.append(skill)

    return selected


def load_relevant_skills(
    message: str,
    permissions: frozenset[str],
    skills_root: Path,
) -> list[tuple[Skill, str]]:
    root = skills_root.resolve()
    loaded = []

    for skill in select_skills(message, permissions):
        path = (root / skill.name / "SKILL.md").resolve()

        # Reject paths outside the approved skills directory.
        if not path.is_relative_to(root):
            raise ValueError("Invalid skill path.")

        instructions = path.read_text(encoding="utf-8")
        loaded.append((skill, instructions))

    return loaded
