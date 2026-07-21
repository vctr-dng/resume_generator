from jsonschema.protocols import Validator
from jsonschema.validators import validator_for
from jsonschema.exceptions import ValidationError

from resume_generator.constants import RESUME_SCHEMA


def create_validator(schema: dict) -> Validator:
    if "$schema" not in schema:
        raise ValueError("Schema is missing $schema property")
    validator_class = validator_for(schema)
    return validator_class(schema=schema)


def validate_json(
    json_data: dict, schema: dict = RESUME_SCHEMA
) -> tuple[bool, list[ValidationError]]:
    validator = create_validator(schema)
    errors: list[ValidationError] = []

    for error in validator.iter_errors(json_data):
        errors.append(error)

    return len(errors) == 0, errors
