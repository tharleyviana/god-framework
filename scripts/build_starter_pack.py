"""Build GOD Starter Pack ZIP using only the Python standard library."""
from __future__ import annotations

import hashlib
import json
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "dist" / "god-starter-pack-0.1.0.zip"
FILES = [
    "THIRD_PARTY_NOTICES.md",
    "LICENSE",
    "docs/starter-pack/INSTALL.md",
    ".github/agents/communication-assistant.agent.md",
    ".github/agents/workday-assistant.agent.md",
    ".github/agents/workflow-optimizer.agent.md",
    ".github/skills/workflow-review/SKILL.md",
    ".github/skills/email-intelligence/SKILL.md",
    ".github/skills/workflow-improvement/SKILL.md",
    "library/catalogue.json",
    "library/agents/communication-assistant.json",
    "library/agents/workday-assistant.json",
    "library/agents/workflow-optimizer.json",
    "library/skills/writing-quality.json",
    "library/skills/task-orchestration.json",
]


def main() -> None:
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    manifest = {"name": "GOD Starter Pack", "version": "0.1.0", "files": []}
    with zipfile.ZipFile(OUTPUT, "w", zipfile.ZIP_DEFLATED) as archive:
        for relative_path in FILES:
            path = ROOT / relative_path
            if not path.is_file():
                raise FileNotFoundError(relative_path)
            data = path.read_bytes()
            archive.write(path, relative_path)
            manifest["files"].append({
                "path": relative_path,
                "sha256": hashlib.sha256(data).hexdigest(),
            })
        archive.writestr(
            "starter-pack-manifest.json",
            json.dumps(manifest, indent=2) + "\n",
        )
    print(f"Created {OUTPUT} ({OUTPUT.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
