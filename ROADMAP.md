# orbit-argo roadmap

This package is alpha. The current scope is the [README](README.md), [architecture guide](docs/architecture/overview.md),
and source tree. The package name does not imply support for every Argo project or API.

## Priorities

1. Make the Application list/get/sync contract safe, bounded, typed, and documented.
2. Establish fake-transport tests and hosted quality checks before a first package release.
3. Record live compatibility evidence for selected Argo CD releases, token types, and RBAC scopes.
4. Evaluate ApplicationSet or richer sync support only through reviewed ADRs and explicit need.
5. Define any Orbit Core deployment integration only after a provider-neutral capability contract is
   accepted in the owning Orbit project.
6. Meet artifact integrity, dependency security, and provenance requirements before stable status.

Roadmap items are priorities, not dated commitments. Proposed features become supported only after
implementation, tests, documentation, compatibility review, and maintainer approval.
