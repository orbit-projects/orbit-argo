# orbit-argo security

## Trust boundary

The client sends an API token to the configured Argo CD API server and returns Application JSON to
the caller. Application data can contain repository URLs, destinations, parameters, resource names,
and other deployment details. Treat returned objects as sensitive according to the Argo CD project
policy.

## Credential handling

Use a least-privilege token, retain TLS verification, and load the token from a protected runtime
source. `ArgoCDConfig` hides the token in its representation. The library does not log headers,
request/response bodies, or exception details from HTTPX. Applications should not log whole
Application objects by default.

## State-changing operations

Sync is an explicit deployment operation. Keep sync permissions out of read-only identities. Keep
pruning disabled unless resource deletion is an approved part of the workflow. Restrict the target
Application and project with Argo CD RBAC and review the desired Git revision before sync.

## Network and denial of service

Use HTTPS and egress rules that allow only the intended API server. Timeouts, no redirects, bounded
response sizes, explicit list filters, and no automatic retries limit resource use and credential
forwarding. The client does not validate the safety of repository URLs or Kubernetes destinations
stored in an Application; those remain Argo CD and operator responsibilities.

Report suspected vulnerabilities using the private process in [SECURITY.md](../../SECURITY.md).
