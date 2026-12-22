from pathlib import Path

from skill_loader import (
    load_relevant_skills,
    select_skills,
)


def test_select_wifi_skill():
    skills = select_skills(
        message="My Wi-Fi is not working.",
        permissions=frozenset({"knowledge:read"}),
    )

    assert [skill.name for skill in skills] == ["wifi-troubleshooting"]


def test_select_ticket_skill():
    skills = select_skills(
        message="Please create a support ticket.",
        permissions=frozenset({"tickets:create"}),
    )

    assert [skill.name for skill in skills] == ["ticket-creation"]


def test_exclude_unauthorised_skill():
    skills = select_skills(
        message="Please create a support ticket.",
        permissions=frozenset({"knowledge:read"}),
    )

    assert skills == []


def test_no_relevant_skill():
    skills = select_skills(
        message="Hello, good morning.",
        permissions=frozenset({"knowledge:read", "tickets:create"}),
    )

    assert skills == []


def test_load_only_selected_skill(tmp_path: Path):
    skill_dir = tmp_path / "wifi-troubleshooting"
    skill_dir.mkdir()

    (skill_dir / "SKILL.md").write_text(
        "# Wi-Fi instructions",
        encoding="utf-8",
    )

    loaded = load_relevant_skills(
        message="My Wi-Fi is disconnected.",
        permissions=frozenset({"knowledge:read"}),
        skills_root=tmp_path,
    )

    assert len(loaded) == 1

    skill, instructions = loaded[0]

    assert skill.name == "wifi-troubleshooting"
    assert instructions == "# Wi-Fi instructions"
