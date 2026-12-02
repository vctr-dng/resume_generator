# Resume Generator

Generate a polished LaTeX (and PDF) resume from a single JSON file, using
[configurable_resume](https://github.com/vctr-dng/configurable_resume) as the
underlying template.

Describe your resume once as structured data, then let the tool handle
LaTeX rendering and PDF compilation.

## Requirements

- [uv](https://docs.astral.sh/uv/)
- A LaTeX distribution providing `lualatex`
  (e.g. [TeX Live](https://www.tug.org/texlive/))
- [pandoc](https://pandoc.org/)

## Installation

```bash
git clone https://github.com/vctr-dng/resume_generator.git --recurse-submodules
cd resume_generator
uv sync
```

## Usage

Create a JSON file describing your resume, following the
[resume schema](./src/resume_generator/data/resume-schema.json).
The schema defines five top-level sections: `user`, `experience`,`education`,
`projects`, and `skills`.

The `experience`, `projects`, `education`, and `skills` sections are rendered in
the order their keys appear in your JSON or JSONC file. Reorder those keys to
change the layout. Sections with empty arrays are skipped.

Generate the resume:

```bash
uv run resume-generator path/to/resume.json
```

This writes the LaTeX source to a temporary directory and
compiles it to PDF with `lualatex`.

### Options

To view the available options, run:

```bash
uv run resume-generator --help
```

## Contributing

See [CONTRIBUTING.md](./CONTRIBUTING.md) for details.

## License

See [configurable_resume's license](./configurable_resume/LICENSE) for
template terms.
See [resume-generator's license](./LICENSE) for the tool's terms.
