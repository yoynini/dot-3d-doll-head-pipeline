#!/usr/bin/env python3
"""Create a synthetic offline example, initialize the prompt plan, and leave R0 unapproved.
No image generator, Blender, real character asset or network request is used.
"""
import argparse
import json
from pathlib import Path
import struct
import subprocess
import sys
import zlib

def chunk(kind, payload):
    return struct.pack(">I", len(payload)) + kind + payload + struct.pack(">I", zlib.crc32(kind + payload) & 0xffffffff)

def png_swatch(path):
    # Color swatch only: deliberately NOT a character design or valid modeling reference.
    w, h = 64, 64
    colors = [(242, 199, 169), (92, 74, 109), (128, 159, 171), (227, 226, 224)]
    raw = b"".join(b"\x00" + b"".join(bytes(colors[x // 16]) for x in range(w)) for _ in range(h))
    data = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)) +
            chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b""))
    path.write_bytes(data)

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--run", required=True, help="New, nonexistent example output directory")
    p.add_argument("--language", choices=("en", "zh-TW"), default="en")
    args = p.parse_args()
    run = Path(args.run).expanduser().resolve()
    run.mkdir(parents=True, exist_ok=False)
    anchor = run / "dot-synthetic-swatch-not-a-character.png"
    png_swatch(anchor)
    helper = Path(__file__).resolve().parents[1] / "scripts" / "dot-headflow.py"
    def invoke(*params):
        return json.loads(subprocess.check_output([sys.executable, str(helper), *map(str, params)], text=True))
    init = invoke("init", "--run", run, "--anchor", anchor, "--character", "OFFLINE_DEMO_NOT_A_CHARACTER", "--language", args.language)
    stage = invoke("next", "--run", run)
    template = invoke("template", "--stage", "R0")
    template["notes"] = "Synthetic color swatch only. NOT a real approved character; do not mark PASS."
    (run / "dot-r0-template.json").write_text(json.dumps(template, indent=2, ensure_ascii=False)+"\n", encoding="utf-8")
    prompts = json.loads((run / "dot-headflow-prompts.json").read_text(encoding="utf-8"))
    assert init["prompt_count"] == len(prompts) == 21
    assert stage["next"] == "R0" and stage["passed"] == []
    assert all(not x["geometry_evidence"] for x in prompts)
    print(json.dumps({
        "demo_only": True, "language": args.language, "prompts": len(prompts),
        "next": stage["next"], "passed": stage["passed"],
        "prompt_example": prompts[0], "qa_template": str(run / "dot-r0-template.json"),
        "notice": "No provider calls, real character modeling, stage acceptance or uploads were performed."
    }, indent=2, ensure_ascii=False))

if __name__ == "__main__":
    main()
