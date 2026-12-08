# Community registry metadata (`mint.registry-metadata/v1`)

Backward-compatible extension to the v0 catalog. Clients that only read
`records/v0.json` and `index.json` keep working. Optional fields on
`index.json` point at metadata:

| Index field | Value |
| --- | --- |
| `metadataSchema` | `mint.registry-metadata/v1` |
| `metadata` | `records/metadata-v1.json` |
| `metadataProtocolVersion` | `1` |

Schema: `schemas/mint.registry-metadata.v1.json`.

## Distinct fields (do not merge semantics)

| Field | Meaning |
| --- | --- |
| `publishers[]` | Publisher **identity** (`publisher:…`), org/individual/synthetic |
| `artifacts[].maintainers[]` | People who may update the integration repo/PRs |
| `artifacts[].publisherId` | Which publisher listed the artifact |
| `artifacts[].targetSystem` | Target kinds + supported `mintProtocol` |
| `artifacts[].support` | Who supports the plugin (`company`, `scope`); `notVendorEndorsement: true` |
| `artifacts[].sponsor` | Optional funding attribution; distinct from support |
| `artifacts[].conformance` | Result bound to `boundDigest` + `digestField`; not security |
| `artifacts[].listing` | Marketplace/directory gating (`deferred` until opt-in) |

UI and docs must show **support** and **sponsor** separately and must not
imply Mint or opsdevcode endorses third-party plugins.

## Conformance binding

For each catalog-backed integration, `conformance.boundDigest` must equal
`integrations[].artifactDigest` (or `manifestDigest` when `digestField` says
so). Changing the wheel without updating metadata fails CI.

`conformance.notSecurityGuarantee` is required `true`. Passing status means the
profile ran against that digest, not that the code is safe to run with secrets.

## Synthetic fixtures

`publisher:synthetic:*` and `synthetic.community.*` identities exercise
submission and ownership-transfer validation only. They are **not** listed in
`records/v0.json` and must not appear in `index.entries` until a real release
exists and a maintainer opts in.

## Discovery safety

- Registry CI: static JSON validation only.
- No `pip install`, no wheel execution, no secrets in untrusted builds.
- GitHub Release assets remain canonical distribution.

Maintainer steps: [maintainer-lifecycle.md](maintainer-lifecycle.md).