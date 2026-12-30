"""Strict JSON decoding and packaged input schema validation."""

import json
from functools import lru_cache
from importlib.resources import files
from pathlib import Path

from jsonschema import Draft202012Validator

KINDS = ("buckets", "quality", "review", "cadence")
MAX_BYTES = 8 * 1024 * 1024


class InputError(ValueError):
    """An input cannot be evaluated safely."""


def _pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise InputError("duplicate JSON object key")
        result[key] = value
    return result


def _constant(_):
    raise InputError("JSON must not contain NaN or Infinity")


def load(path):
    try:
        with Path(path).open("rb") as stream:
            data = stream.read(MAX_BYTES + 1)
        if len(data) > MAX_BYTES:
            raise InputError("input exceeds 8 MiB")
        return json.loads(data.decode("utf-8-sig"), object_pairs_hook=_pairs,
                          parse_constant=_constant)
    except json.JSONDecodeError as exc:
        raise InputError(f"invalid JSON at line {exc.lineno}, column {exc.colno}") from exc
    except (UnicodeError, RecursionError) as exc:
        raise InputError("input must be UTF-8 JSON with bounded nesting") from exc
    except OSError as exc:
        raise InputError(f"could not read input ({exc.strerror or type(exc).__name__})") from exc
    except ValueError as exc:
        if isinstance(exc, InputError):
            raise
        raise InputError("JSON number exceeds decoder limits") from exc


@lru_cache(maxsize=len(KINDS))
def validator(kind):
    if kind not in KINDS:
        raise InputError("unknown input kind")
    schema = json.loads(files("cfp.schemas").joinpath(f"{kind}.schema.json").read_text("utf-8"))
    Draft202012Validator.check_schema(schema)
    return Draft202012Validator(schema, format_checker=Draft202012Validator.FORMAT_CHECKER)


def validate(kind, data):
    error = next(validator(kind).iter_errors(data), None)
    if error is not None:
        # Do not echo the supplied value in diagnostics.
        location = "/".join(str(x).replace("~", "~0").replace("/", "~1")
                            for x in error.absolute_path)
        if error.validator == "required":
            detail = "missing required field(s): " + ", ".join(
                field for field in error.validator_value if field not in error.instance
            )
        else:
            detail = f"violates schema rule {error.validator!r}"
        raise InputError(f"/{location}: {detail}")
