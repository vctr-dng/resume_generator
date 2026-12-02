# %%
import calendar
import enum
import json
from collections import OrderedDict
from pathlib import Path
from typing import Any, get_args, get_origin

from genson import SchemaBuilder

# %%


def _is_enum_type(structure: Any) -> bool:
    return isinstance(structure, type) and issubclass(structure, enum.Enum)


def serialize_structure(
    structure: Any,
    enum_values: dict[type[enum.Enum], Any] | None = None,
) -> Any:
    """Copy a type-annotated structure, replacing types with serializable samples."""
    if structure is str:
        return ""
    if structure is int:
        return 0
    if structure is float:
        return 0.0
    if structure is bool:
        return False
    if _is_enum_type(structure):
        if enum_values and structure in enum_values:
            return enum_values[structure]
        return next(iter(structure)).value

    origin = get_origin(structure)
    if origin is list:
        args = get_args(structure)
        return [serialize_structure(args[0], enum_values)] if args else []

    if isinstance(structure, dict):
        return {
            key: serialize_structure(value, enum_values)
            for key, value in structure.items()
        }

    raise TypeError(f"Unsupported structure type: {structure!r}")


def enum_seed_schema(structure: Any) -> dict | None:
    """Build a GenSON seed schema that activates ``enum`` at Enum-typed nodes."""
    if _is_enum_type(structure):
        return {"enum": []}

    origin = get_origin(structure)
    if origin is list:
        args = get_args(structure)
        if not args:
            return None
        item_seed = enum_seed_schema(args[0])
        return {"type": "array", "items": item_seed} if item_seed else None

    if isinstance(structure, dict):
        properties = {
            key: seed
            for key, value in structure.items()
            if (seed := enum_seed_schema(value)) is not None
        }
        if not properties:
            return None
        return {"type": "object", "properties": properties}

    return None


def collect_enum_types(structure: Any) -> list[type[enum.Enum]]:
    """Return Enum types found in a structure, in first-seen order."""
    seen: list[type[enum.Enum]] = []

    def walk(node: Any) -> None:
        if _is_enum_type(node):
            if node not in seen:
                seen.append(node)
            return

        origin = get_origin(node)
        if origin is list:
            args = get_args(node)
            if args:
                walk(args[0])
            return

        if isinstance(node, dict):
            for value in node.values():
                walk(value)

    walk(structure)
    return seen


def generate_schema(structure: Any) -> dict:
    """Infer a JSON Schema from a type structure, seeding Enums the GenSON way."""
    builder = SchemaBuilder(schema_uri="https://json-schema.org/draft/2020-12/schema")

    seed = enum_seed_schema(structure)
    if seed is not None:
        builder.add_schema(seed)

    enum_types = collect_enum_types(structure)
    if not enum_types:
        builder.add_object(serialize_structure(structure))
        return builder.to_schema()

    # Feed every enum member so the seeded node records the full value set.
    for enum_cls in enum_types:
        for member in enum_cls:
            defaults = {cls: next(iter(cls)).value for cls in enum_types}
            defaults[enum_cls] = member.value
            builder.add_object(serialize_structure(structure, defaults))

    return builder.to_schema()


# %%

date_structure = {
    "month": calendar.Month,
    "year": int,
}

duration_structure = {
    "start_date": date_structure,
    "end_date": date_structure,
}

user_structure = {
    "name": {
        "first": str,
        "last": str,
    },
    "email": str,
    "tel": str,
    "location": str,
    "linkedin": str,
    "github": str,
    "website": str,
    "summary": list[str],
}

experience_entry_structure = {
    "company": str,
    "location": str,
    "role": str,
    "duration": duration_structure,
    "description": list[str],
}

education_entry_structure = {
    "university": str,
    "location": str,
    "degree": str,
    "duration": duration_structure,
    "description": list[str],
}

project_entry_structure = {
    "project": str,
    "description": list[str],
}

skill_entry_structure = {
    "category": str,
    "skills": list[str],
}

structures = {
    "user": user_structure,
    "experience": list[experience_entry_structure],
    "education": list[education_entry_structure],
    "projects": list[project_entry_structure],
    "skills": list[skill_entry_structure],
}

# %%

section_schemas: OrderedDict[str, dict] = OrderedDict(
    {key: generate_schema(structure) for key, structure in structures.items()}
)

# genson stamps each section with its own "$schema"; lift one to the root and
# drop the per-section copies so the result is a single, self-consistent schema.
schema_dialect = next(iter(section_schemas.values()))["$schema"]
for section in section_schemas.values():
    section.pop("$schema", None)

# Only "name" is mandatory for the user info
section_schemas["user"]["required"] = ["name"]

# genson can't express unions (object-with-full-date OR object-with-year-only
# OR the literal string "Present" (or legacy "Current")); hand-patch each generated date node with
# an explicit oneOf, mirroring the "user" required-key patch above.
date_oneof = {
    "oneOf": [
        {
            "type": "object",
            "properties": {
                "month": {"enum": list(range(1, 13))},
                "year": {"type": "integer"},
            },
            "required": ["month", "year"],
            "additionalProperties": False,
        },
        {
            "type": "object",
            "properties": {"year": {"type": "integer"}},
            "required": ["year"],
            "additionalProperties": False,
        },
        {"enum": ["Present", "Current"]},
    ]
}

for section_key in ("experience", "education"):
    duration_props = section_schemas[section_key]["items"]["properties"]["duration"][
        "properties"
    ]
    duration_props["start_date"] = date_oneof
    duration_props["end_date"] = date_oneof

# Wrap the sections as "properties" of a root object schema. Without this the
# top-level keys are treated as unknown keywords and validation silently passes.
resume_schema = {
    "$schema": schema_dialect,
    "type": "object",
    "properties": dict(section_schemas),
    "required": list(structures.keys()),
}

# genson never sees this key (no sample data has it), so it's hand-patched in
# too: an optional top-level language selector, defaulting to English when
# absent, that controls how dates are rendered (month names, "Present").
resume_schema["properties"]["language"] = {"enum": ["en", "fr"]}

# print(json.dumps(resume_schema, indent=4))

save_path = (
    Path(__file__).parents[1]
    / "src"
    / "resume_generator"
    / "data"
    / "resume-schema.json"
)

with open(save_path, "w") as f:
    json.dump(resume_schema, f, indent=4)

print(f"Saved schema to {save_path}")
