import json
from importlib.resources import files
from pathlib import Path

DATA_DIR = Path(__file__).parent / "data"

RESUME_SCHEMA = json.loads(
    files("resume_generator.data").joinpath("resume-schema.json").read_text()
)

RESUME_TEMPLATE = files("resume_generator.data").joinpath("template.tex").read_text()

REPLACE_KEY = "%INSERT-SECTIONS%"

DEFAULT_SECTIONS_ORDER = ["experience", "projects", "education", "skills"]

LONG_ENTRY_KEYS: dict[str, list[str]] = {
    "experience": ["company", "location", "role", "duration", "description"],
    "education": ["university", "location", "degree", "duration", "description"],
}

SHORT_ENTRY_KEYS: dict[str, list[str]] = {
    "projects": ["project", "description"],
    "skills": ["category", "skills"],
}

DEFAULT_LANGUAGE = "en"

MONTH_ABBR: dict[str, list[str]] = {
    "en": [
        "",
        "Jan",
        "Feb",
        "Mar",
        "Apr",
        "May",
        "Jun",
        "Jul",
        "Aug",
        "Sep",
        "Oct",
        "Nov",
        "Dec",
    ],
    "fr": [
        "",
        "janv.",
        "févr.",
        "mars",
        "avr.",
        "mai",
        "juin",
        "juil.",
        "août",
        "sept.",
        "oct.",
        "nov.",
        "déc.",
    ],
}

CURRENT_LABEL: dict[str, str] = {"en": "Current", "fr": "Présent"}

SECTION_TITLES: dict[str, dict[str, str]] = {
    "en": {
        "experience": "Experience",
        "education": "Education",
        "projects": "Projects",
        "skills": "Skills",
    },
    "fr": {
        "experience": "Expérience",
        "education": "Formation",
        "projects": "Projets",
        "skills": "Compétences",
    },
}
