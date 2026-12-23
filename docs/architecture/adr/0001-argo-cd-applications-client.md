# ADR 0001: Argo CD Applications REST client scope

- Status: accepted for the initial alpha
- Date: 2026-12-22

## Context

Argo is a family of projects. The repository name alone must not imply that Workflows, Events,
Rollouts, ApplicationSets, or all Argo CD APIs are supported. Orbit has no provider-neutral
deployment capability contract for this package to implement today.

## Decision

The first public surface is an independent async Python client for Argo CD Application list, get,
and explicit sync operations over the REST API. It has no Orbit Core dependency. Sync is a caller
initiated state change; reads never trigger it. The client does not retry requests. It returns
upstream JSON mappings and exposes only sanitized errors.

## Consequences

- The supported boundary is small and reviewable, with an explicit RBAC story.
- Users can manage an Argo CD API server without implying that Orbit schedules or owns deployments.
- A later provider-neutral Orbit deployment contract can be evaluated without moving Argo-specific
  types into Core.
- Additional Argo products or mutating actions require an ADR, implementation, and compatibility
  evidence before the README claims support.
