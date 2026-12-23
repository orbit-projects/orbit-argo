# orbit-argo releases

The project is alpha. A release is made only by an authorized maintainer after reviewed changes and
the following evidence is available:

1. Unit tests, Ruff lint and formatting, strict mypy, and wheel/source builds pass on supported
Python versions in hosted CI.
2. The version, changelog, README, and API compatibility notes agree.
3. Dependency, credential-handling, RBAC, and state-changing behavior receive review.
4. Any live Argo CD check is recorded with the tested server version, token type, and RBAC scope.
5. Built artifacts and their provenance/integrity evidence are available from the release workflow.

No hosted workflow, package publication, artifact signature, or provenance is implied by local
checks. Stable status requires documented compatibility and release evidence, not only a version
number change.
