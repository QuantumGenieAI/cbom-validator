"""Offline CycloneDX JSON validation with a minimal cryptographic inventory profile."""
import argparse
import json
import sys
from pathlib import Path

from cyclonedx.schema import SchemaVersion
from cyclonedx.validation.json import JsonStrictValidator

VERSIONS = {"1.6": SchemaVersion.V1_6, "1.7": SchemaVersion.V1_7}


def unique_keys(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate JSON key")
        result[key] = value
    return result


def reject_constant(_):
    raise ValueError("Invalid JSON number")


def components(items, path):
    for i, item in enumerate(items):
        here = f"{path}/{i}"
        yield here, item
        yield from components(item.get("components", []), here + "/components")


def validate(text):
    try:
        doc = json.loads(text, object_pairs_hook=unique_keys, parse_constant=reject_constant)
    except ValueError:
        return ["Invalid JSON or duplicate keys"]
    version = doc.get("specVersion") if isinstance(doc, dict) else None
    if not isinstance(version, str) or version not in VERSIONS:
        return ["Expected a CycloneDX JSON document with specVersion 1.6 or 1.7"]
    error = JsonStrictValidator(VERSIONS[version]).validate_str(text)
    if error is not None:
        cause = error.data
        location = getattr(cause, "json_path", "$")
        rule = getattr(cause, "validator", "schema")
        return [f"{location} fails CycloneDX {version} validation ({rule})"]
    issues = []
    seen = set()
    count = 0
    for path, item in components(doc.get("components", []), "/components"):
        ref = item.get("bom-ref")
        if ref and ref in seen:
            issues.append(path + "/bom-ref duplicates a component reference")
        if ref:
            seen.add(ref)
        if item["type"] == "cryptographic-asset":
            count += 1
            if not item.get("cryptoProperties", {}).get("assetType"):
                issues.append(path + "/cryptoProperties/assetType is required by the CBOM profile")
    if not count:
        issues.append("No cryptographic-asset found under components")
    return issues


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    parser.add_argument("--json", action="store_true", help="Emit machine-readable diagnostics")
    args = parser.parse_args()
    try:
        errors = validate(args.file.read_text(encoding="utf-8-sig"))
        status = int(bool(errors))
    except (OSError, UnicodeError, RecursionError):
        errors = ["Cannot read input as UTF-8 or nesting is too deep"]
        status = 2
    if args.json:
        print(json.dumps({"valid": not errors, "errors": errors}))
    else:
        print("\n".join(errors) if errors else "Valid CycloneDX CBOM")
    return status


if __name__ == "__main__":
    sys.exit(main())
