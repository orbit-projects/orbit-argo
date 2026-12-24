# Orbit Argo

`orbit-argo` is an async Python client for Argo CD's Applications REST API. The alpha release can
list and inspect Applications and can explicitly request an Application sync. It does not install
Argo CD, build manifests, or run an Argo controller.

The package has not been published to PyPI. From the Orbit workspace root, install the local
checkout in editable mode:

```bash
python -m pip install -e ./orbit-argo
```

## Connect and inspect

Create an Argo CD API token for a dedicated account with only the required `applications, get`
permission. Keep the token in your runtime secret store.

```python
from orbit_argo import ArgoCDClient, ArgoCDConfig

config = ArgoCDConfig(
    base_url="https://argocd.example.internal",
    token=load_secret("argocd-api-token"),
    timeout=10,
)

async with ArgoCDClient(config) as argo:
    applications = await argo.list_applications(project="storefront")
    for application in applications:
        print(application["metadata"]["name"], application["status"]["sync"]["status"])
```

`get_application(name, project=...)` returns one Application document. Argo CD may return 403 when
an Application is outside the requested project; that response can also hide whether the object
exists. Responses are returned as JSON mappings so the upstream schema remains visible to callers.

## Request a sync

Sync changes cluster state. It is a separate, explicit call and is never triggered by listing or
reading an Application.

```python
operation = await argo.sync_application("storefront", project="storefront", prune=False)
```

The method requests a sync and returns Argo CD's operation response; it does not wait for health or
sync completion. Pruning defaults to `False`. Only enable it deliberately and grant the service
account the corresponding least-privilege Argo CD RBAC action.

## Contract and limits

- The client covers Argo CD Applications through `/api/v1`: list, get, and explicit sync request.
- Authentication uses an existing bearer token. The library does not collect passwords or perform
  browser/OIDC login flows.
- Requests have finite timeouts and response-size limits. Redirects are disabled; errors omit
  provider response bodies, tokens, and request data.
- There are no automatic retries. In particular, the client never retries a sync request whose
  outcome may be uncertain after a transport failure.
- `ArgoCDClient` owns and closes its HTTPX client when it creates one. An injected client remains
  caller-owned. Use `async with` or call `aclose()`.
- This package has no Orbit Core dependency and does not claim to implement an Orbit deployment
  capability. A Core integration requires a separately reviewed provider-neutral contract.
- Argo Workflows, Argo Events, Argo Rollouts, ApplicationSets, and Kubernetes API operations are
  outside the current scope.

## Documentation

Read the [architecture and API boundary](docs/architecture/overview.md), [operations and RBAC
guide](docs/operations/README.md), [security guidance](docs/security/overview.md), and [development
guide](docs/development/README.md). The [docs index](docs/README.md) links the full project policies.

## Development

```bash
python -m pip install -e '.[dev]'
pytest
ruff check src tests
ruff format --check src tests
mypy
python -m build
```

This project is alpha. The local test suite uses fake HTTP transports and does not establish
compatibility with a live Argo CD server. See the [roadmap](ROADMAP.md) for release gates.
The package supports Python 3.11 through 3.14.

Licensed under Apache-2.0.
