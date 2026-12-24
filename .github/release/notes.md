# aclarai-editor changelog

## 0.4.3 · Coordinated dependency update

- Pin aclarai-reasoning 0.4.3 for the 0.6.3 client. Editorial behavior is unchanged.

## 0.4.2 · Resumable source analysis

- Pin aclarai-reasoning 0.4.2 for the coordinated 0.6.2 client. Editor behavior is unchanged.

## 0.4.1 · Restored higher-tier documentation

- Pin the reasoning library used by the 0.4.1 host. Preserve source-summary links and exclusions for generated notes. The paragraph planning API is unchanged.

## 0.4.0 · Generated page exclusions

- Exclude `aclarai-generated` alongside the existing Hindsight marker from local proposals. Keep grouping, review and approval separate from chat publication.
- Pin contracts and reasoning 0.4.0.

## 0.2.1 · Reasoning compatibility

- Pin the coordinated reasoning 0.2.1 release with revised observation excerpts. Editorial planning and local-only review behavior are unchanged.

## 0.2.0 · Coordinated beta

- Plan linked paragraph edits from validated evidence and exact local spans, with scoped rationale and uncertainty.
- Consolidated reusable Markdown transformations for legacy callers. File access, review and rollback remain separate responsibilities.
- Review every proposed change. Pattern coverage is intentionally conservative.

The package version is independent of the shared interface level, which remains at 1. Use the matching [coordinated release](https://github.com/robbiemu/aclarai/releases) and its exact dependency set in a fresh environment.
