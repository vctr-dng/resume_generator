#!/usr/bin/env bash
# Copy the LaTeX class files this package needs at runtime from the
# configurable_resume submodule into packaged data, so `resume-generator`
# can compile PDFs after package installation without the submodule present.
# Run this after updating the configurable_resume submodule and before
# building a release.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SRC="$ROOT/configurable_resume"
DEST="$ROOT/src/resume_generator/data/configurable_resume"

if [ ! -f "$SRC/resume.cls" ]; then
	echo "error: $SRC/resume.cls not found -- did you run 'git submodule update --init'?" >&2
	exit 1
fi

mkdir -p "$DEST"
cp "$SRC/resume.cls" "$SRC/resume-default-config.tex" "$SRC/LICENSE" "$DEST/"

echo "synced configurable_resume -> ${DEST#"$ROOT/"}"
