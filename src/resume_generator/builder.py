import tempfile
from pathlib import Path

from resume_generator.constants import (
    DEFAULT_LANGUAGE,
    LONG_ENTRY_KEYS,
    REPLACE_KEY,
    RESUME_TEMPLATE,
    SECTION_TITLES,
    SHORT_ENTRY_KEYS,
)
from resume_generator.formatting import (
    ensure_pandoc_available,
    escape_latex,
    format_description,
    format_duration,
    format_skills,
    process_value,
)
from resume_generator.tex import add_to, create_section
from resume_generator.utils import validate_json


def add_long_entry(
    tex: str, section: str, entry: dict, language: str = DEFAULT_LANGUAGE
) -> str:
    keys = LONG_ENTRY_KEYS[section]
    args = []
    for key in keys:
        match key:
            case "duration":
                args.append(format_duration(entry[key], language))
            case "description":
                args.append(format_description(entry[key]))
            case _:
                args.append(escape_latex(entry[key]))
    tex = add_to(tex, f"{section}entry", *args)

    return tex


def add_short_entry(
    tex: str, section: str, entry: dict, language: str = DEFAULT_LANGUAGE
) -> str:
    keys = SHORT_ENTRY_KEYS[section]
    args = []
    for key in keys:
        match key:
            case "description":
                args.append(format_description(entry[key]))
            case "skills":
                args.append(format_skills(entry[key]))
            case _:
                args.append(escape_latex(entry[key]))
    tex = add_to(tex, f"{section}entry", *args)
    return tex


def build_user_info(user: dict) -> str:
    tex = ""
    for key, value in user.items():
        match key:
            case "name":
                tex = add_to(tex, "setfullname", value["first"], value["last"])
            case "summary":
                pass  # TODO
            case _:
                tex = add_to(tex, key, process_value(value))
    return tex


def build_section(
    name: str, entries: list[dict], language: str = DEFAULT_LANGUAGE
) -> str:
    add_entry = add_long_entry if name in LONG_ENTRY_KEYS else add_short_entry
    tex = ""
    for entry in entries:
        tex = add_entry(tex, name, entry, language)
    return create_section(name, SECTION_TITLES[language][name], tex)


def build_resume(data: dict) -> dict[str, str]:
    valid, errors = validate_json(data)
    if not valid:
        messages = "\n".join(error.message for error in errors)
        raise ValueError(f"Resume data failed schema validation:\n{messages}")

    ensure_pandoc_available()

    language = data.get("language", DEFAULT_LANGUAGE)

    files = {"user-info.tex": build_user_info(data["user"])}

    sections_tex = ""
    for section, entries in data.items():
        if section not in LONG_ENTRY_KEYS and section not in SHORT_ENTRY_KEYS:
            continue
        if not entries:
            continue
        files[f"{section}.tex"] = build_section(section, entries, language)
        sections_tex = add_to(sections_tex, "input", section)

    files["main.tex"] = RESUME_TEMPLATE.replace(REPLACE_KEY, sections_tex)

    return files


def write_resume(data: dict, output_dir: Path | None = None) -> Path:
    if output_dir is None:
        resume_dir = Path(tempfile.mkdtemp(prefix="resume-"))
    else:
        resume_dir = output_dir
        resume_dir.mkdir(parents=True, exist_ok=True)

    for name, content in build_resume(data).items():
        (resume_dir / name).write_text(content)

    return resume_dir
