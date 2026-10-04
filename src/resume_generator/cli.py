import argparse
import json
import os
import sys
from pathlib import Path

from resume_generator.builder import write_resume
from resume_generator.compile import compile_pdf
from resume_generator.jsonc import strip_jsonc


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="resume-generator",
        description="Generate a LaTeX resume (and PDF) from a JSON or JSONC file.",
    )
    parser.add_argument(
        "json_file", type=Path, help="path to a resume JSON or JSONC file"
    )
    parser.add_argument(
        "-o",
        "--output-dir",
        type=Path,
        default=None,
        help="directory to write the LaTeX source to (default: a temporary directory)",
    )
    parser.add_argument(
        "--no-pdf",
        action="store_true",
        help="only generate LaTeX source, skip PDF compilation",
    )
    parser.add_argument(
        "--latex",
        default=os.environ.get("LATEX", "lualatex"),
        help="LaTeX engine to invoke (default: $LATEX or lualatex)",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_arg_parser().parse_args(argv)

    if not args.json_file.exists():
        print(f"error: no such file: {args.json_file}", file=sys.stderr)
        return 1

    text = args.json_file.read_text()
    if args.json_file.suffix.lower() == ".jsonc":
        text = strip_jsonc(text)

    try:
        data = json.loads(text)
    except json.JSONDecodeError as error:
        print(f"error: {args.json_file} is not valid JSON: {error}", file=sys.stderr)
        return 1

    try:
        resume_dir = write_resume(data, args.output_dir)
    except (ValueError, RuntimeError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1

    print(f"LaTeX source written to {resume_dir}")

    if args.no_pdf:
        return 0

    try:
        pdf_path = compile_pdf(
            resume_dir / "main.tex", resume_dir / "build", latex_cmd=args.latex
        )
    except RuntimeError as error:
        print(f"error: {error}", file=sys.stderr)
        return 1

    print(f"PDF written to {pdf_path}")
    return 0
