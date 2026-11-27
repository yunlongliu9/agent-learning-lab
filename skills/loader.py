from pathlib import Path


def load_study_skill() -> str:
    text = Path(__file__).with_name("study").joinpath("SKILL.md").read_text(encoding="utf-8")
    return text.split("---", 2)[2].strip()
