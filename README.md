# mint-registry

Static community catalog for Mint integrations.

This repository is JSON only. There is no server, database, credential
store, or hosted registry service. Discovery does not install or execute.

Records use `mint.catalog-records/v0`. Community publisher metadata
uses optional `mint.registry-metadata/v1` (`records/metadata-v1.json`).
See [docs/community-metadata.md](docs/community-metadata.md) and
[maintainer lifecycle](docs/maintainer-lifecycle.md). Support labels are
not vendor endorsement; conformance pass is not a security guarantee.

Official GitHub Release
coordinates for `mint-integration-local` and `mint-integration-github`
include artifact digest, manifest digest, tag, and commit SHA.

```bash
git clone https://github.com/opsdevcode/mint-registry.git
# after the language ADR/cache lands:
mint integrations update --project . --registry ./mint-registry
mint integrations search sandbox --project .
```

`update --registry` copies `records/v0.json` into
`.mint/catalog-records.json`. It does not pip, download, or execute.

Canonical catalog snapshots are GitHub Releases of this repository.
Pin a release tag or commit SHA. There is no `latest` alias, no
`/releases/latest` pin, and no integration PyPI.

The public `/integrations` directory is rendered by the language GitHub
Pages site from these snapshots (anonymous HTTP). Fetch contract:
[docs/directory.md](docs/directory.md). This repository stays JSON only;
GitHub Pages on mint-registry stays off.

Apache-2.0.
