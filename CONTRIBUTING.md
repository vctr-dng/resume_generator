# Contributing

Install development dependencies:

```bash
uv sync --group dev
```

## Pre-commit hooks

[Pre-commit hooks](./.pre-commit-config.yaml) are used.

Install the pre-commit hooks:

```bash
pre-commit install
```

## Updating the resume template

After updating the `configurable_resume` submodule, resync the vendored
template assets before building a release:

```bash
git submodule update --init
./scripts/sync-vendor.sh
```

## Updating the resume schema

After updating the resume schema, regenerate the schema file:

```bash
uv run scripts/generate-resume-schema.py
```
