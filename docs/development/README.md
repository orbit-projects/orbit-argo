# orbit-argo development

## Requirements and setup

The package supports Python 3.11–3.14 and uses HTTPX for async HTTP. It does not require an Argo CD
server for ordinary unit tests.

```bash
python -m pip install -e '.[dev]'
```

## Local checks

Run the checks from the repository root:

```bash
pytest
ruff check src tests
ruff format --check src tests
mypy
python -m pip install --upgrade 'setuptools>=84.1.0'
pip-audit --skip-editable --progress-spinner off
python -m build
```

Tests should use HTTPX's mock transport or an injected client. Never make routine tests depend on
live credentials, public endpoints, cluster access, or a specific hosted Argo CD instance.

## Design and change rules

- Keep Argo-specific routes and response details in this package. Do not add Argo SDK types to an
  Orbit capability or Core.
- Add regression coverage for route paths, query/body shape, lifecycle ownership, cancellation,
  malformed and oversized responses, auth failures, and the no-retry behavior.
- Every state-changing operation must be explicit in the method name, documented with its RBAC
  action and uncertainty behavior, and covered by focused fake-transport tests.
- Do not return request bodies, token values, provider response text, or raw transport exceptions
  in public errors.
- Document supported Argo CD versions only after testing the corresponding upstream API shape.
- Update the README, architecture, operations, security, and release notes when public behavior or
  configuration changes.

## Live compatibility checks

Before supporting a new Argo CD release family, use a disposable server and scoped service account
to check token authentication, RBAC-denied behavior, Application visibility, sync-request response,
TLS, reverse-proxy behavior, and shutdown. Record the server version and relevant settings. Mocked
tests do not prove live compatibility or deployment readiness.

## Release readiness

Orbit Argo is an unpublished `0.1.0` alpha package. CI builds source and wheel artifacts but does
not install those artifacts or publish them. A passing fake-transport suite does not establish
compatibility with an Argo CD release or deployment configuration.

Before a release:

- Align the package version and dated changelog entry. Review Python 3.11–3.14 support, HTTPX
  dependency bounds, Apache-2.0 metadata, and files included in both distributions.
- Require the hosted Python 3.11–3.14 matrix on the release commit, including fake-transport tests,
  dependency audit, lint/format checks, strict typing, and wheel/source builds.
- Install the built wheel and source distribution in clean environments. Inspect module contents,
  typing metadata, license, and dependencies, then verify the public async client can be imported
  and used with an injected HTTPX client without taking ownership of that client.
- Review bearer-token redaction, TLS verification and redirect policy, timeout and response-size
  bounds, sanitized errors, and the explicit no-retry behavior. A sync POST can have an uncertain
  outcome after a lost response; do not claim idempotent or exactly-once operation semantics.
- Before claiming support for an Argo CD version family, run the documented disposable-server
  checks with a narrowly scoped service account and record the exact server version and settings.
  Keep these live checks opt-in; never use production credentials or applications.
- Protect any future publishing workflow, verify package ownership and release permissions, and use
  provenance and short-lived credentials where supported.

Until artifact installation and publishing controls are verified, do not publish from a local
checkout or imply that mocked CI proves compatibility with a live Argo CD installation.
