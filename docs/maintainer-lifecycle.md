# Independent maintainer lifecycle

Community registry entries are **metadata only**. This repository does not
host a marketplace, does not install wheels, and does not execute plugins.
Canonical artifacts stay on **GitHub Releases** in the maintainer's
integration repository.

Display who **supports** each plugin via distinct `support`, `maintainers`,
`sponsor`, and `publisher` fields. Support metadata is not vendor endorsement.
Passing conformance checks bound to a digest is **not** a security guarantee.

Public `/integrations` marketplace-style listing remains **deferred** until
there is a published verified artifact **and** a named maintainer opts in.
Do not assume opt-in happened because a PR exists.

## Prerequisites

1. Publish an integration wheel (or other canonical artifact) as a **GitHub
   Release** in a repository you control. Pin `tag`, `commit`, and SHA-256
   digests in `mint-integration.json` on that release.
2. Run the integration conformance profile locally in **your** CI; keep secrets
   out of mint-registry.
3. Fork or branch `opsdevcode/mint-registry` and work in a focused PR. **No
   merge or registry tag without owner approval.**

## Publish (new integration)

1. Add the integration to `records/v0.json` under `integrations[]` with
   `origin: github`, digests, and `release` coordinates matching the GitHub
   Release asset.
2. Add a matching row to `index.json` `entries[]` with the same digests,
   commit, tag, and `repository`.
3. Add `records/metadata-v1.json` `artifacts[]` entry with:
   - `publisherId` for your publisher (create a `publishers[]` row if new)
   - `maintainers[]` (GitHub handles)
   - `targetSystem.kinds` and `mintProtocol` (supported protocol version only)
   - `support.company`, `support.scope`, optional `sponsor`
   - `conformance.boundDigest` equal to the catalog `artifactDigest` or
     `manifestDigest` per `digestField`, with `notSecurityGuarantee: true`
   - `listing.maintainerOptIn: false` until you explicitly opt in for directory
     prominence; `listing.marketplace: deferred`
4. Open a PR. Registry CI runs `scripts/validate.py` only (static JSON). It
   does **not** pip install or execute your wheel.
5. After approval and Release Please snapshot, pin the new GitHub Release tag
   in `docs/directory.md`.

## Update (new release)

1. Cut a new GitHub Release in the integration repo; refresh digests.
2. Update the matching `integrations[]` and `index.entries[]` rows.
3. Update `metadata-v1.json` `conformance.boundDigest` to the new digest.
4. PR with evidence (conformance log link in `conformance.reportUrl` when
   available). CI rejects digest mismatch between metadata and catalog.

## Transfer ownership

1. Agree out of band with the incoming publisher (GitHub org/user).
2. Add an `ownershipTransfers[]` row (`status: proposed` → `completed` after
   merge) with `fromPublisherId`, `toPublisherId`, and `artifactIdentity`.
3. Update `publisherId`, `maintainers[]`, and `support` on the artifact.
4. Registry CI checks that `publisherId` matches the GitHub owner of
   `release.repository` for catalog-backed identities (spoofed ownership fails).
5. Synthetic publishers (`publisher:synthetic:*`) are for fixtures and drills
   only; they must not back production catalog identities.

## Deprecate

1. Set `deprecated: true` on the metadata artifact (optional field).
2. Remove or slim the catalog entry only after a deprecation window documented
   in the PR; keep historical tags on GitHub Releases.
3. Set `listing.marketplace: none` and leave `maintainerOptIn: false`.

## What registry CI rejects

- Secret-shaped JSON keys or credential files
- Spoofed publisher vs GitHub `release.repository` owner
- `conformance.boundDigest` not equal to the bound catalog digest field
- Unsupported `protocolVersion` or `mintProtocol`
- Privileged integrations or `execute` phases in catalog records
- Installing or executing plugins during validation

## Canonical fetch

See [directory.md](directory.md). Pin a release tag or commit SHA; never
`latest`, never `main` for production directory rendering.