"""Offline availability check; does not install, execute candidates or score."""
import importlib.metadata as md
import json
from pathlib import Path

def check(manifest):
    out = []
    for track in manifest["tracks"]:
        versions = {}
        for name in track["distributions"]:
            try:
                versions[name] = md.version(name)
            except md.PackageNotFoundError:
                versions[name] = None
        out.append({"id": track["id"], "distributions": versions,
                    "missing": [k for k,v in versions.items() if v is None],
                    "status": "NOT_RUN", "candidate_score": None,
                    "data_and_adapter_verified": False})
    return out

if __name__ == "__main__":
    manifest = json.loads(Path(__file__).with_name("manifest.json").read_text())
    print(json.dumps(check(manifest), indent=2))
