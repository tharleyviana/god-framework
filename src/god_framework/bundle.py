"""Versioned ZIP bundles for portable ecosystem backup and transfer."""

from __future__ import annotations

import hashlib
import json
import os
import tempfile
import zipfile
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from pydantic import ValidationError

from god_framework.models import EcosystemConfig
from god_framework.registry import CapabilityRegistry, RegistryError

BUNDLE_FORMAT = "god-ecosystem-bundle"
BUNDLE_VERSION = "1.0.0"
MANIFEST = "manifest.json"
CONFIG = "ecosystem.json"
CAPABILITIES = "capabilities.json"
ALLOWED_FILES = {MANIFEST, CONFIG, CAPABILITIES}
MAX_FILE_BYTES = 2 * 1024 * 1024
MAX_ARCHIVE_BYTES = 5 * 1024 * 1024


class BundleError(ValueError):
    """Raised when an ecosystem bundle is invalid or unsafe."""


@dataclass(frozen=True)
class ImportedBundle:
    """Validated ecosystem configuration and its capability registry."""

    ecosystem: EcosystemConfig
    registry: CapabilityRegistry
    bundle_version: str


def _json_bytes(value: Any) -> bytes:
    return (json.dumps(value, indent=2, sort_keys=True, ensure_ascii=False) + "\n").encode("utf-8")


def _reject_duplicate_keys(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise BundleError(f"Duplicate JSON key: {key}")
        result[key] = value
    return result


def _decode_json(content: bytes, filename: str) -> Any:
    try:
        return json.loads(content.decode("utf-8"), object_pairs_hook=_reject_duplicate_keys)
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise BundleError(f"Invalid UTF-8 JSON in {filename}.") from exc


def export_bundle(
    ecosystem: EcosystemConfig,
    registry: CapabilityRegistry,
    destination: str | Path,
) -> Path:
    """Write a validated ecosystem bundle atomically to destination."""
    try:
        registry.validate_ecosystem(ecosystem)
    except RegistryError as exc:
        raise BundleError(f"Cannot export an invalid ecosystem: {exc}") from exc

    payloads = {
        CONFIG: _json_bytes(ecosystem.model_dump(mode="json")),
        CAPABILITIES: _json_bytes(registry.to_dict()),
    }
    manifest = {
        "format": BUNDLE_FORMAT,
        "bundle_version": BUNDLE_VERSION,
        "schema_version": ecosystem.schema_version,
        "files": {
            name: {"sha256": hashlib.sha256(data).hexdigest(), "size": len(data)}
            for name, data in sorted(payloads.items())
        },
    }
    payloads[MANIFEST] = _json_bytes(manifest)
    if any(len(data) > MAX_FILE_BYTES for data in payloads.values()):
        raise BundleError("Bundle component exceeds the 2 MiB size limit.")

    target = Path(destination)
    target.parent.mkdir(parents=True, exist_ok=True)
    temporary_name: str | None = None
    try:
        with tempfile.NamedTemporaryFile(
            prefix=f".{target.name}.", suffix=".tmp", dir=target.parent, delete=False
        ) as temporary:
            temporary_name = temporary.name
        with zipfile.ZipFile(temporary_name, "w", compression=zipfile.ZIP_DEFLATED) as archive:
            for name, data in sorted(payloads.items()):
                archive.writestr(name, data)
        if Path(temporary_name).stat().st_size > MAX_ARCHIVE_BYTES:
            raise BundleError("Compressed bundle exceeds the 5 MiB size limit.")
        os.replace(temporary_name, target)
        temporary_name = None
    finally:
        if temporary_name is not None:
            Path(temporary_name).unlink(missing_ok=True)
    return target


def import_bundle(source: str | Path) -> ImportedBundle:
    """Read and validate a bundle without extracting archive paths to disk."""
    try:
        with zipfile.ZipFile(source, "r") as archive:
            entries = archive.infolist()
            names = [entry.filename for entry in entries]
            if len(names) != len(set(names)) or set(names) != ALLOWED_FILES:
                raise BundleError("Bundle must contain exactly the three required files.")
            if any(entry.is_dir() or entry.file_size > MAX_FILE_BYTES for entry in entries):
                raise BundleError("Bundle contains a directory or an oversized component.")
            if sum(entry.file_size for entry in entries) > MAX_ARCHIVE_BYTES:
                raise BundleError("Uncompressed bundle exceeds the 5 MiB size limit.")
            contents = {name: archive.read(name) for name in names}
    except (OSError, zipfile.BadZipFile, RuntimeError) as exc:
        raise BundleError("Unable to read the ZIP bundle.") from exc

    manifest = _decode_json(contents[MANIFEST], MANIFEST)
    if not isinstance(manifest, dict) or manifest.get("format") != BUNDLE_FORMAT:
        raise BundleError("Unrecognized or invalid bundle manifest.")
    version = manifest.get("bundle_version")
    if not isinstance(version, str) or version.split(".")[0] != BUNDLE_VERSION.split(".")[0]:
        raise BundleError(f"Unsupported bundle version: {version!r}.")
    metadata = manifest.get("files")
    if not isinstance(metadata, dict) or set(metadata) != {CONFIG, CAPABILITIES}:
        raise BundleError("Manifest file list is invalid.")

    for name in (CONFIG, CAPABILITIES):
        item = metadata[name]
        if not isinstance(item, dict):
            raise BundleError(f"Invalid metadata for {name}.")
        data = contents[name]
        if item.get("size") != len(data):
            raise BundleError(f"Size check failed for {name}.")
        if item.get("sha256") != hashlib.sha256(data).hexdigest():
            raise BundleError(f"Integrity check failed for {name}.")

    config_data = _decode_json(contents[CONFIG], CONFIG)
    capability_data = _decode_json(contents[CAPABILITIES], CAPABILITIES)
    if not isinstance(capability_data, dict):
        raise BundleError("Capabilities file must contain a JSON object.")
    try:
        ecosystem = EcosystemConfig.model_validate(config_data)
        registry = CapabilityRegistry.from_dict(capability_data)
        registry.validate_ecosystem(ecosystem)
    except (ValidationError, RegistryError, TypeError) as exc:
        raise BundleError(f"Bundle validation failed: {exc}") from exc
    if manifest.get("schema_version") != ecosystem.schema_version:
        raise BundleError("Manifest and ecosystem schema versions do not match.")
    return ImportedBundle(ecosystem, registry, version)
