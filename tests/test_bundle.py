from __future__ import annotations

import json
import zipfile

import pytest

from god_framework.bundle import BundleError, export_bundle, import_bundle
from god_framework.models import AgentDefinition, EcosystemConfig
from god_framework.registry import CapabilityRegistry


def make_ecosystem() -> EcosystemConfig:
    return EcosystemConfig(
        ecosystem_id="personal-ecosystem",
        owner_id="owner-one",
        workspace_id="workspace-one",
        setup_mode="express",
        assistant_name="GOD",
        capability_ids=["web-search"],
        agents=[
            AgentDefinition(
                id="research-agent",
                name="Research",
                purpose="Research user requests",
                responsibilities=["Search and summarize"],
                capability_ids=["web-search"],
            )
        ],
    )


def test_export_import_round_trip(tmp_path, capability_factory):
    ecosystem = make_ecosystem()
    registry = CapabilityRegistry([capability_factory("web-search")])
    archive = export_bundle(ecosystem, registry, tmp_path / "ecosystem.god.zip")

    restored = import_bundle(archive)

    assert restored.ecosystem == ecosystem
    assert restored.registry.get("web-search").name == "Web Search"
    assert restored.bundle_version == "1.0.0"


def test_export_rejects_missing_capability_reference(tmp_path):
    with pytest.raises(BundleError, match="invalid ecosystem"):
        export_bundle(make_ecosystem(), CapabilityRegistry(), tmp_path / "invalid.zip")


def test_import_rejects_tampered_payload(tmp_path, capability_factory):
    archive = export_bundle(
        make_ecosystem(),
        CapabilityRegistry([capability_factory("web-search")]),
        tmp_path / "original.zip",
    )
    tampered = tmp_path / "tampered.zip"
    with zipfile.ZipFile(archive) as source, zipfile.ZipFile(tampered, "w") as target:
        for item in source.infolist():
            content = source.read(item.filename)
            if item.filename == "ecosystem.json":
                content += b" "
            target.writestr(item.filename, content)

    with pytest.raises(BundleError, match="Size check|Integrity check"):
        import_bundle(tampered)


def test_import_rejects_unexpected_archive_entries(tmp_path, capability_factory):
    archive = export_bundle(
        make_ecosystem(),
        CapabilityRegistry([capability_factory("web-search")]),
        tmp_path / "original.zip",
    )
    unsafe = tmp_path / "unsafe.zip"
    with zipfile.ZipFile(archive) as source, zipfile.ZipFile(unsafe, "w") as target:
        for item in source.infolist():
            target.writestr(item.filename, source.read(item.filename))
        target.writestr("../outside.txt", "not allowed")

    with pytest.raises(BundleError, match="exactly"):
        import_bundle(unsafe)


def test_import_rejects_duplicate_json_keys(tmp_path, capability_factory):
    archive = export_bundle(
        make_ecosystem(),
        CapabilityRegistry([capability_factory("web-search")]),
        tmp_path / "original.zip",
    )
    duplicate = tmp_path / "duplicate.zip"
    with zipfile.ZipFile(archive) as source, zipfile.ZipFile(duplicate, "w") as target:
        for item in source.infolist():
            content = source.read(item.filename)
            if item.filename == "manifest.json":
                manifest = json.loads(content)
                content = json.dumps(manifest).replace(
                    '"format":', '"format": "unexpected", "format":'
                ).encode()
            target.writestr(item.filename, content)

    with pytest.raises(BundleError, match="Duplicate JSON key"):
        import_bundle(duplicate)
