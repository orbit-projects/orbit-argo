# orbit-argo operations

This client communicates with the Argo CD API server. It does not own the API server, repositories,
clusters, destination credentials, or Kubernetes workloads.

## Identity and permissions

Create a dedicated Argo CD account or project role for the application. Grant `applications, get`
for list and inspection. Grant `applications, sync` only to workloads that intentionally call
`sync_application`. Restrict the role to named projects and applications where the target RBAC
configuration allows it. Do not use the built-in administrator token in an application.

Argo CD uses bearer tokens for API requests. An SSO user's password is not a substitute for an API
token; create a supported account/project token or use the documented identity-provider flow
outside this library. See the [Argo CD API docs](https://argo-cd.readthedocs.io/en/stable/developer-guide/api-docs/)
and your server's `/swagger-ui` for the deployed version.

## Connection setup

Use the public HTTPS origin (and any configured prefix) of the API server. `verify_tls=True` is the
default. Set it to `False` only for controlled local testing with a known self-signed endpoint; do
not disable TLS verification in production.

The token should come from a secret manager or the deployment's secret mechanism. Do not put it in
source control, command-line arguments, URLs, exception messages, or logs. Rotate it according to
the account policy and update the application configuration atomically.

| Setting | Default | Bound or meaning |
| --- | --- | --- |
| `base_url` | required | Absolute HTTP(S) API origin; may include a reverse-proxy prefix |
| `token` | required | Non-empty bearer token; hidden from `repr()` |
| `timeout` | 10 seconds | 0.05–120 seconds per request |
| `verify_tls` | `True` | TLS certificate verification for the owned HTTP client |
| `max_response_bytes` | 2 MiB | 1 KiB–16 MiB, enforced while streaming |

When injecting an HTTPX client, the caller retains ownership of its TLS transport settings. The
per-request timeout and configured token are still applied by `ArgoCDClient`.

## Timeouts, responses, and retries

The default request timeout is 10 seconds and can be set from 0.05 to 120 seconds. Response bodies
default to a 2 MiB maximum and may be configured from 1 KiB to 16 MiB. Large Application lists
should be narrowed by project or fetched through a separate supported pagination contract if the
upstream server exposes one.

The client does not retry automatically. Retrying GET after an explicitly handled transient failure
is a caller decision. Do not blindly retry `sync_application`: a timeout or dropped connection can
occur after the server has accepted the operation. Read the Application operation and sync status
before deciding whether another sync is needed.

## Error interpretation

- 401 and 403 become `ArgoCDAuthenticationError`; the server can use 403 to hide Application
  existence or signal insufficient RBAC.
- 404 becomes `ArgoCDNotFoundError`; when a project filter is supplied this can indicate that the
  Application is absent from that project.
- Other HTTP failures, timeouts, invalid JSON, and response-size breaches become `ArgoCDError`.
- Errors intentionally omit provider response content and credentials. Record the safe exception
  class, operation, and an application-owned correlation identifier in logs.

## Sync operations

`sync_application` asks Argo CD to start a sync; successful acceptance does not mean resources are
healthy or the sync has finished. `prune` is false by default. Enabling prune can delete resources
removed from desired state. Validate the intended project, target revision, sync windows, hooks,
resource allowlists, and rollback process in the Argo CD deployment before enabling this operation.

The client does not model waves, hooks, selective resources, force, retries, or wait-for-health
behavior. Those options must not be inferred from this small method.

## Deployment validation

Validate DNS, TLS roots, reverse proxy path handling, Argo CD server version, token expiry, RBAC, and
shutdown behavior in a disposable environment representative of the deployment. Keep Argo CD
audit logs and Orbit application logs under their respective access and retention controls.
