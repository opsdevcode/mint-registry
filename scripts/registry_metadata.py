#!/usr/bin/env python3
"""Validate mint.registry-metadata/v1 against catalog records. No network."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

SUPPORTED_PROTOCOL_VERSIONS = frozenset({"1"})
SUPPORTED_MINT_PROTOCOLS = frozenset({"v1alpha1"})
SYNTHETIC_PUBLISHER_PREFIX = "publisher:synthetic:"


def github_owner(repository: str) -> str:
    parts = repository.split("/", 1)
    if len(parts) != 2 or not parts[0] or not parts[1]:
        raise ValueError(f"invalid repository {repository!r}")
    return parts[0]


def load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def validate_metadata(
    metadata: dict[str, Any],
    records: dict[str, Any],
    *,
    strict_catalog_backed: bool = True,
) -> list[str]:
    """Return a list of error messages. Empty means ok."""
    errors: list[str] = []
    if metadata.get("schema") != "mint.registry-metadata/v1":
        errors.append("metadata schema must be mint.registry-metadata/v1")
    proto = metadata.get("protocolVersion")
    if proto not in SUPPORTED_PROTOCOL_VERSIONS:
        errors.append(f"unsupported protocolVersion {proto!r}")
    disclaimers = metadata.get("disclaimers") or {}
    if disclaimers.get("conformanceNotSecurity") is not True:
        errors.append("disclaimers.conformanceNotSecurity must be true")
    if disclaimers.get("supportNotEndorsement") is not True:
        errors.append("disclaimers.supportNotEndorsement must be true")
    publishers = metadata.get("publishers")
    if not isinstance(publishers, list) or not publishers:
        errors.append("publishers must be a non-empty array")
        return errors
    pub_by_id: dict[str, dict[str, Any]] = {}
    for pub in publishers:
        pid = str(pub.get("id", ""))
        if not pid.startswith("publisher:"):
            errors.append(f"publisher id must start with publisher: ({pid!r})")
            continue
        if pid in pub_by_id:
            errors.append(f"duplicate publisher id {pid}")
        pub_by_id[pid] = pub
        if pub.get("synthetic") is True and pub.get("kind") != "synthetic":
            errors.append(f"{pid} synthetic publishers must have kind synthetic")
        if pub.get("synthetic") is True and not pid.startswith(SYNTHETIC_PUBLISHER_PREFIX):
            errors.append(f"{pid} synthetic flag requires id under publisher:synthetic:")
    integrations = records.get("integrations") or []
    by_identity = {str(item.get("identity")): item for item in integrations}
    catalog_identities = set(by_identity)
    artifacts = metadata.get("artifacts")
    if not isinstance(artifacts, list):
        errors.append("artifacts must be an array")
        return errors
    seen_meta_ids: set[str] = set()
    for art in artifacts:
        identity = str(art.get("identity", ""))
        if identity in seen_meta_ids:
            errors.append(f"duplicate metadata artifact identity {identity}")
        seen_meta_ids.add(identity)
        pid = str(art.get("publisherId", ""))
        pub = pub_by_id.get(pid)
        if pub is None:
            errors.append(f"{identity} references unknown publisherId {pid}")
            continue
        if pub.get("synthetic") and identity in catalog_identities:
            errors.append(
                f"{identity} catalog-backed artifact cannot use synthetic publisher {pid}"
            )
        support = art.get("support") or {}
        if support.get("notVendorEndorsement") is not True:
            errors.append(f"{identity} support.notVendorEndorsement must be true")
        conf = art.get("conformance") or {}
        if conf.get("notSecurityGuarantee") is not True:
            errors.append(f"{identity} conformance.notSecurityGuarantee must be true")
        listing = art.get("listing") or {}
        if listing.get("marketplace") == "deferred" and listing.get("maintainerOptIn") is True:
            errors.append(
                f"{identity} cannot set maintainerOptIn true while marketplace is deferred"
            )
        target = art.get("targetSystem") or {}
        mint_proto = str(target.get("mintProtocol", ""))
        if mint_proto not in SUPPORTED_MINT_PROTOCOLS:
            errors.append(f"{identity} unsupported mintProtocol {mint_proto!r}")
        record = by_identity.get(identity)
        is_catalog = record is not None
        if is_catalog and strict_catalog_backed:
            field = str(conf.get("digestField", ""))
            bound = str(conf.get("boundDigest", ""))
            if field not in ("artifactDigest", "manifestDigest"):
                errors.append(f"{identity} conformance.digestField invalid")
            else:
                actual = str(record.get(field, ""))
                if bound != actual:
                    errors.append(
                        f"{identity} conformance.boundDigest mismatch for {field}"
                    )
            release = record.get("release") or {}
            repo = str(release.get("repository", ""))
            try:
                owner = github_owner(repo)
            except ValueError:
                errors.append(f"{identity} invalid release.repository {repo!r}")
                owner = ""
            pub_github = str(pub.get("github", ""))
            if pub.get("synthetic") is not True and pub_github and owner and pub_github != owner:
                errors.append(
                    f"{identity} spoofed ownership: publisher.github {pub_github!r} "
                    f"!= repository owner {owner!r}"
                )
            if conf.get("status") == "fixture-only":
                errors.append(f"{identity} catalog artifact cannot use fixture-only conformance")
        if not is_catalog:
            if not identity.startswith("synthetic."):
                errors.append(
                    f"{identity} metadata-only artifact must use synthetic. identity prefix"
                )
            if conf.get("status") not in ("fixture-only", "not-run"):
                errors.append(
                    f"{identity} non-catalog artifact must not claim passed conformance"
                )
            if listing.get("marketplace") not in ("fixture-only", "none", "deferred"):
                errors.append(f"{identity} non-catalog listing.marketplace invalid")
    for item in integrations:
        ident = str(item.get("identity"))
        if ident not in seen_meta_ids:
            errors.append(f"missing metadata artifact for catalog identity {ident}")
    transfers = metadata.get("ownershipTransfers") or []
    for xfer in transfers:
        if xfer.get("synthetic") is not True:
            errors.append("ownershipTransfers entries must set synthetic true")
        from_id = str(xfer.get("fromPublisherId", ""))
        to_id = str(xfer.get("toPublisherId", ""))
        if from_id not in pub_by_id or to_id not in pub_by_id:
            errors.append("ownershipTransfers references unknown publisher")
        if not from_id.startswith(SYNTHETIC_PUBLISHER_PREFIX) or not to_id.startswith(
            SYNTHETIC_PUBLISHER_PREFIX
        ):
            errors.append("ownershipTransfers must use synthetic publisher ids in fixtures")
    return errors