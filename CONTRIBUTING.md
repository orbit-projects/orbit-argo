# Contributing to orbit-argo

Contributions are welcome. Before changing behavior, read the [package README](README.md),
[architecture](docs/architecture/overview.md), [operations](docs/operations/README.md), and
[security](docs/security/overview.md) guides. Keep Argo CD-specific behavior inside this package.

## Development

Follow the [development guide](docs/development/README.md). The baseline checks are:

```bash
python -m pip install -e '.[dev]'
pytest
ruff check src tests
ruff format --check src tests
mypy
pip-audit --skip-editable --progress-spinner off
python -m build
```

## Change requirements

- Include a focused regression test for behavior changes and use a fake HTTP transport.
- Document changes to public methods, configuration, HTTP behavior, authentication, errors, and
  lifecycle ownership.
- Keep sync semantics explicit; describe the RBAC permission, pruning behavior, and uncertain
  outcome behavior for every state-changing feature.
- Preserve strict typing and Apache-2.0 source headers when adding source files.
- Do not commit credentials, tokens, cookies, local environment files, raw provider payloads, or
  generated build output.
- Record exact Argo CD/runtime versions for any live compatibility claim.

## Pull requests

Explain the user-visible change, API contract impact, security/operational implications, and
validation performed. List external checks that could not run. Do not claim hosted CI, publication,
signature, provenance, or production readiness without evidence. Contributions are licensed under
Apache-2.0.
