# QuantumGenie CBOM Validator

Check a CycloneDX JSON inventory locally before sharing it or adding it to CI.
The CLI uses the schemas bundled with the [CycloneDX Python library](https://github.com/CycloneDX/cyclonedx-python-lib).
Once dependencies are installed, validation runs offline.

## Quick start

Tested with Python 3.14. From the repository root run

    python3 -m venv .venv
    .venv/bin/python -m pip install -r requirements.txt
    .venv/bin/python cbom.py examples/algorithm.json --json
    .venv/bin/python -m unittest

Expected output from the example

    {"valid": true, "errors": []}

## What is checked

1. Parse UTF-8 JSON and reject duplicate object keys.
2. Apply strict CycloneDX 1.6 or 1.7 schema validation. Stop at the first schema error.
3. Apply a QuantumGenie profile to the top-level components array and its nested components. Require at least one cryptographic asset, require its cryptoProperties.assetType and reject repeated nonempty component references.

The profile excludes metadata and external inventories. It cannot confirm cryptographic strength, operational use or evidence completeness. Diagnostics may include field paths. Use synthetic inventories for bug reports.

Exit codes are 0 for a pass, 1 for a validation failure and 2 for invocation, input access or nesting errors.

## Development

0.1.0 is a preview. Run the tests and example before tagging a release.
Use only public specifications and synthetic fixtures. Keep customer files and credentials outside this repository.

Explore [QuantumGenie](https://quantumgenie.ai/) and [CipherScan](https://quantumgenie.ai/#cipherscan).

## License

[MIT](LICENSE) © 2026 QuantumGenie.
