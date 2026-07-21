import calendar

from urllib.parse import urlparse

import pypandoc


def ensure_pandoc_available() -> None:
    try:
        pypandoc.get_pandoc_version()
    except OSError as error:
        raise RuntimeError(
            "pandoc is required but was not found on PATH\nInstall it from https://pandoc.org/installing.html"
        ) from error


def is_url(value: str) -> bool:
    try:
        result = urlparse(value)
        return all([result.scheme, result.netloc])
    except ValueError:
        return False


def process_value(value: str) -> str:
    if is_url(value):
        parse = urlparse(value)
        url_path = parse.path
        if url_path:
            return url_path.split("/")[-1]
        return parse.netloc
    return value


def list_to_md(items: list[str]) -> str:
    return "\n\n".join([f"- {item}" for item in items])


def md_to_tex(md: str) -> str:
    return pypandoc.convert_text(md, "latex", format="md")


def format_description(description: list[str]) -> str:
    md_description = list_to_md(description)
    return md_to_tex(md_description)


def format_duration(duration: dict) -> str:
    start = duration["start_date"]
    end = duration["end_date"]
    start_month = calendar.month_abbr[start["month"]]
    end_month = calendar.month_abbr[end["month"]]

    return f"{start_month} {start['year']} -- {end_month} {end['year']}"


def format_skills(skills: list[str]) -> str:
    return ", ".join([f"{skill}" for skill in skills])
