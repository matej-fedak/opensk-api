# Versioning

OpenSK is in pre-1.0 development. The authoritative project version is [`PROJECT_VERSION` in `version.py`](../version.py), also returned by `GET /` and OpenAPI. Change it there, not independently in routes or smoke tests.

The `/v1` route prefix and response `metadata.version: "v1"` identify the API namespace, not a stable project release. Pre-1.0 changes can still alter behavior; document intentional contract changes in the [changelog](../CHANGELOG.md) and retain explicit dataset limitations.

## Legacy release labels

Earlier `v1.x` changelog labels were internal development milestones. The local annotated Git tag **`v1.0.0`**, created on 2026-06-03, dereferences to `e64ea38`; `main.py` at that commit reports **`1.0.0-rc.6`**. On 2026-12-02 `git ls-remote --tags origin` returned no tags and GitHub's exact ref and release lookup did not expose it. That does not establish that historical copies do not exist; keep the local historical label immutable.

Do not delete, move or overwrite the tag. Prefer keeping matching app SemVer and `v<SemVer>` while choosing an unused version (e.g. `1.0.1` with an explicit note about why `1.0.0` is skipped; `1.1.0` if justified by product policy). A true `1.0.0` with an explicitly distinct tag namespace is possible only if the maintainer accepts and documents the tooling/discovery trade-off. Another `0.x` or an unused RC can precede stability; neither is a stable version. Verify local and remote refs/releases again before choosing; none is selected here. The `/v1` namespace is unchanged.

## Release policy

- Use semantic project versions; `0.x` remains pre-stable.
- Keep the API namespace independent from the project version.
- Create tags/releases only intentionally, after testing and deployment verification of the exact final versioned commit.
- Verify source reuse, privacy, coverage, response shapes and operational checks before describing a release as stable.
- Record historical facts as dated records; link current guidance rather than duplicating changing version numbers across policy pages.

See [candidate stable scope](1-0-scope.md), [release readiness](release-readiness.md) and the [historical readiness audit](1-0-readiness-audit.md).
