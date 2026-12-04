"""Build GOD Starter Pack ZIP using only the Python standard library."""
import hashlib, json, zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"dist"/"god-starter-pack-0.1.0.zip"
FILES=["THIRD_PARTY_NOTICES.md","LICENSE","docs/starter-pack/INSTALL.md",
".github/agents/communication-assistant.agent.md",".github/agents/workday-assistant.agent.md",".github/agents/workflow-optimizer.agent.md",
".github/skills/blind-spots/SKILL.md",".github/skills/email-intelligence/SKILL.md",".github/skills/workflow-improvement/SKILL.md",
"library/catalogue.json","library/agents/communication-assistant.json","library/agents/workday-assistant.json","library/agents/workflow-optimizer.json",
"library/skills/writing-quality.json","library/skills/task-orchestration.json"]
def main():
    OUT.parent.mkdir(parents=True,exist_ok=True); manifest={"name":"GOD Starter Pack","version":"0.1.0","files":[]}
    with zipfile.ZipFile(OUT,"w",zipfile.ZIP_DEFLATED) as z:
        for name in FILES:
            p=ROOT/name
            if not p.is_file(): raise FileNotFoundError(name)
            data=p.read_bytes(); z.write(p,name)
            manifest["files"].append({"path":name,"sha256":hashlib.sha256(data).hexdigest()})
        z.writestr("starter-pack-manifest.json",json.dumps(manifest,indent=2)+"\n")
    print(f"Created {OUT} ({OUT.stat().st_size} bytes)")
if __name__=="__main__": main()
