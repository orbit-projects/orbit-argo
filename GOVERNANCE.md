# orbit-argo governance

This repository is an independently installable Orbit project developed in public. Governance
describes project practice; it does not grant hosting permissions, configure branch protection, or
make a local validation result equivalent to hosted CI.

## Participation and conduct

Anyone may open issues, propose a design, review docs, or submit a pull request. Participants follow
[CONTRIBUTING.md](CONTRIBUTING.md) and the [Code of Conduct](CODE_OF_CONDUCT.md). Vulnerability
reports use the private process in [SECURITY.md](SECURITY.md), never a public issue.

## Maintainers and decisions

The interim Orbit maintainers in [MAINTAINERS.md](MAINTAINERS.md) own the public API, dependency
boundary, security posture, review, and release decision. [CODEOWNERS](.github/CODEOWNERS) requests
their review; it does not grant repository access.

Routine changes are decided in reviewed pull requests. Add an ADR under
`docs/architecture/adr/` for changes to public contracts, dependency direction, credentials,
state-changing operations, supported runtimes, or compatibility policy. Explain migration impact
for backward-incompatible changes.

## Releases and accountability

Only authorized maintainers publish packages or change repository settings. Follow
[docs/releases/README.md](docs/releases/README.md). Stable releases require hosted validation,
artifact integrity, dependency/security review, and release evidence; local green checks alone do
not satisfy that bar. The [roadmap](ROADMAP.md) has no dated delivery promises.

Amend this policy through a reviewed pull request. Changes to security, authority, or release
obligations require maintainer review and an ADR where appropriate.
