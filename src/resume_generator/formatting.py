from urllib.parse import urlparse

import pypandoc

from resume_generator.constants import CURRENT_LABEL, DEFAULT_LANGUAGE, MONTH_ABBR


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


_LATEX_ESCAPES = {
    "\\": r"\textbackslash{}",
    "{": r"\{",
    "}": r"\}",
    "$": r"\$",
    "&": r"\&",
    "#": r"\#",
    "_": r"\_",
    "%": r"\%",
    "~": r"\textasciitilde{}",
    "^": r"\textasciicircum{}",
}


def escape_latex(text: str) -> str:
    return "".join(_LATEX_ESCAPES.get(char, char) for char in text)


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
    return pypandoc.convert_text(md, "latex", format="markdown-smart")


def format_description(description: list[str]) -> str:
    md_description = list_to_md(description)
    return md_to_tex(md_description)


def _format_date(date: dict | str, language: str = DEFAULT_LANGUAGE) -> str:
    if date in ("Present", "Current"):
        return CURRENT_LABEL[language]
    if "month" in date:
        return f"{MONTH_ABBR[language][date['month']]} {date['year']}"
    return str(date["year"])


def format_duration(duration: dict, language: str = DEFAULT_LANGUAGE) -> str:
    start = _format_date(duration["start_date"], language)
    end = _format_date(duration["end_date"], language)

    return f"{start} -- {end}"


def format_skills(skills: list[str]) -> str:
    return ", ".join([escape_latex(skill) for skill in skills])
