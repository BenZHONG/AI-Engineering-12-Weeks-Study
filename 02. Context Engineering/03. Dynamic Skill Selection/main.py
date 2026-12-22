from pathlib import Path

from skill_loader import load_relevant_skills

BASE_DIR = Path(__file__).resolve().parent

CORE_DEVELOPER_PROMPT = """
You are an enterprise IT support assistant.

Follow approved procedures.
Respect employee privacy and permissions.
Never bypass ticket creation confirmation.
""".strip()


def main() -> None:
    # Demonstration permissions.
    # In production, obtain these from authenticated
    # server-side employee context.
    permissions = frozenset({"knowledge:read", "tickets:create"})

    user_message = "My laptop cannot connect to Wi-Fi."

    skills = load_relevant_skills(
        message=user_message,
        permissions=permissions,
        skills_root=BASE_DIR / "skills",
    )

    print(f"Employee request: {user_message}")
    print("\nSelected skills:")

    for skill, _ in skills:
        print(f"- {skill.name}")

    developer_prompt = "\n\n".join(
        [
            CORE_DEVELOPER_PROMPT,
            *(instructions for _, instructions in skills),
        ]
    )

    # We display the assembled instructions for learning.
    # Do not log full sensitive contexts in production.
    print("\nAssembled developer instructions:")
    print(developer_prompt)


if __name__ == "__main__":
    main()
