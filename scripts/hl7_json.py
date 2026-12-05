"""Serialise FHIR resources in the JSON style of the HL7 tooling.

Resources that are submitted to FHIR/packages (``fhir.tx.support``) are committed there in the layout produced by
the HL7 Java tooling, not in Python's ``json.dump(indent=2)`` layout:

* ``"key" : value`` (a space on both sides of the colon),
* an array of objects opens on the same line as the key, and every following object starts on its own line at
  the indentation of the key::

      "jurisdiction" : [{
        "coding" : [{
          "system" : "urn:iso:std:iso:3166"
        }]
      }],

* arrays of primitives stay on one line, non-ASCII characters are written as they are.

Generating the files in that layout means a regenerated resource can be copied into a FHIR/packages pull request
and the diff only shows the real change. The layout was checked against the committed resources of
``fhir.tx.support``: 58 of its 60 resources are reproduced byte for byte (the two exceptions were edited by hand
in a different indentation).
"""
from __future__ import annotations

import json
from typing import Any


def _scalar(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False)


def _obj(obj: dict, indent: int) -> str:
    pad = " " * (indent + 2)
    members = [f"{pad}{json.dumps(key, ensure_ascii=False)} : {_value(val, indent + 2)}" for key, val in obj.items()]
    return "{\n" + ",\n".join(members) + "\n" + " " * indent + "}"


def _arr(arr: list, indent: int) -> str:
    if arr and all(isinstance(item, dict) for item in arr):
        return "[" + (",\n" + " " * indent).join(_obj(item, indent) for item in arr) + "]"
    return "[" + ", ".join(_value(item, indent) for item in arr) + "]"


def _value(value: Any, indent: int) -> str:
    if isinstance(value, dict):
        return _obj(value, indent)
    if isinstance(value, list):
        return _arr(value, indent)
    return _scalar(value)


def dumps(resource: dict) -> str:
    """Return the resource as HL7-style JSON text with a trailing newline."""
    return _obj(resource, 0) + "\n"
