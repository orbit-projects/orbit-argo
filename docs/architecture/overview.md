# orbit-argo architecture

## Responsibility

`orbit-argo` is a small async Python client for the Argo CD Applications REST API. It keeps the
Argo CD dependency outside Orbit Core and outside provider-neutral Orbit capabilities. A future
Core integration must depend on a separately reviewed deployment contract; this client is not that
contract.

```text
application
    │ explicit client call
    ▼
orbit-argo ─── HTTPS + bearer token ─── Argo CD API server
```

The Argo CD API server exposes REST and gRPC services used by its UI, CLI, and automation clients.
This package uses REST under `/api/v1`; it does not connect directly to Kubernetes or run an Argo
controller. Argo CD's component responsibilities are described in its [architecture
guide](https://argo-cd.readthedocs.io/en/stable/operator-manual/architecture/).

## Supported API operations

| Method | Argo CD route | Local method | Effect |
| --- | --- | --- | --- |
| `GET` | `/api/v1/applications` | `list_applications()` | Read visible Applications |
| `GET` | `/api/v1/applications/{name}` | `get_application()` | Read one Application |
| `POST` | `/api/v1/applications/{name}/sync` | `sync_application()` | Explicitly request a sync operation |

The official [API documentation](https://argo-cd.readthedocs.io/en/stable/developer-guide/api-docs/)
is served by the target Argo CD installation's Swagger UI. Route availability and response fields
can vary by installed Argo CD version. The package returns mappings rather than freezing the full
upstream Application schema into Orbit dataclasses.

The optional `project` query on reads scopes results and can prevent an application-existence leak:
Argo CD may respond with 403 when the Application is outside the requested project. The sync call
passes the project in its request body when supplied.

## State changes and delivery behavior

List and get operations are read-only. Sync is a distinct method with an explicit name and call;
there is no implicit sync in construction, reads, startup, retries, or context-manager shutdown.
Pruning defaults to disabled. The response describes the operation request; this client does not
poll until the operation is complete or claim that the destination is healthy.

The client never automatically retries. A lost response after a sync POST leaves the operation's
outcome uncertain, so callers must inspect Argo CD state before deciding whether to issue another
request. The library does not provide idempotency keys or exactly-once behavior.

## Authentication and transport

`ArgoCDConfig` requires an absolute HTTP(S) URL and a non-empty token. The token is sent as a
bearer token and is excluded from the configuration representation. Password login and browser
SSO are not implemented; use an Argo CD token supported by the target deployment. TLS certificate
verification is enabled by default and should stay enabled outside controlled local tests.

`ArgoCDClient` owns an HTTPX async client if it creates one. Injected HTTPX clients remain owned by
the caller. Requests use a finite timeout, disable redirects, and reject response bodies above the
configured size limit. Errors expose the operation and status class without forwarding provider
body text, which may contain sensitive details.

## Package layout

- `src/orbit_argo/config.py`: immutable connection settings and bounds.
- `src/orbit_argo/client.py`: Application list/get/sync methods, response-size checks, and lifecycle.
- `src/orbit_argo/errors.py`: sanitized authentication, not-found, and base errors.
- `tests/`: deterministic HTTP transport tests; no Argo CD credentials are required.

## Explicit exclusions

The package does not cover Argo Workflows, Argo Events, Argo Rollouts, ApplicationSets, repositories,
clusters, RBAC management, Kubernetes resource APIs, manifests, Helm, or Git operations. Those need
separate contracts and compatibility evidence rather than being implied by the `argo` name.
