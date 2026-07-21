#!/usr/bin/env bash
# Compile a .tex file to PDF with lualatex.
# Usage: scripts/compile-tex.sh <path/to/file.tex> [output-dir]
set -euo pipefail

LATEX="${LATEX:-lualatex}"

if [ $# -lt 1 ]; then
	echo "usage: $0 <path/to/file.tex> [output-dir]" >&2
	exit 2
fi

TEX="$1"
BUILD_DIR="${2:-build}"

if [ ! -f "$TEX" ]; then
	echo "error: no such file: $TEX" >&2
	exit 1
fi

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

mkdir -p "$BUILD_DIR"

# Two passes so cross-references and page totals settle.
for _ in 1 2; do
	TEXINPUTS="$ROOT/latex//:$ROOT/configurable_resume//:.:" \
		"$LATEX" -interaction=nonstopmode -halt-on-error \
		-output-directory="$BUILD_DIR" "$TEX"
done

echo "built $BUILD_DIR/$(basename "${TEX%.tex}").pdf"
