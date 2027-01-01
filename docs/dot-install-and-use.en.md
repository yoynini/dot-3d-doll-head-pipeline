# Install and use the skill

[繁體中文](dot-install-and-use.zh-TW.md) · [Repository README](../README.md)

The directory contains an Agent Skill, not a plugin installer or a 2D-to-3D executable. Install it only after reviewing its instructions and scripts. It requires no API key or Python dependency for the offline controller. Actual production requires an agent with permission to use a reference-image provider, compatible Blender GUI and MCP, and native bpy. This repository does not install or configure Blender MCP automatically.

## 1. Install once (Codex, Antigravity, OpenCode)

For macOS/Linux, the shared personal location is `$HOME/.agents/skills`. The repository folder name must remain `dot-3d-doll-head-pipeline`. Pin a reviewed release and never overwrite an existing skill silently.

```bash
SKILL_DIR="$HOME/.agents/skills/dot-3d-doll-head-pipeline"
if [ -e "$SKILL_DIR" ] || [ -L "$SKILL_DIR" ]; then
  printf 'Already exists; review that installation before updating: %s\n' "$SKILL_DIR"
else
  mkdir -p "$(dirname "$SKILL_DIR")"
  git clone --depth 1 --branch v1.0.1 \
    https://github.com/yoynini/dot-3d-doll-head-pipeline.git "$SKILL_DIR"
fi
```

On Windows PowerShell:

```powershell
$SkillDir = Join-Path $HOME ".agents/skills/dot-3d-doll-head-pipeline"
if (Test-Path $SkillDir) {
    Write-Output "Already installed; review before updating: $SkillDir"
} else {
    New-Item -ItemType Directory -Force (Split-Path $SkillDir) | Out-Null
    git clone --depth 1 --branch v1.0.1 https://github.com/yoynini/dot-3d-doll-head-pipeline.git $SkillDir
}
```

For a specific project instead, clone from the project root into `.agents/skills/dot-3d-doll-head-pipeline` using exactly the same guard and branch. You can also download the [release ZIP](https://github.com/yoynini/dot-3d-doll-head-pipeline/releases), extract the whole folder, rename it to the skill ID (remove the version suffix), and place it in either location. Keep `SKILL.md`, `scripts/`, `references/`, `docs/` and `examples/` together. Do not copy only the entry file. For shared machines, use an approved path or your existing shared skills directory instead.

### Explicitly invoke an installed skill

| Agent | Shared/workspace discovery | Example invocation |
|---|---|---|
| Codex CLI/IDE | `~/.agents/skills` or `.agents/skills` | `$dot-3d-doll-head-pipeline` (or choose it in `/skills`) |
| Google Antigravity | same shared/workspace locations; personal alternative `~/.gemini/config/skills` | `/dot-3d-doll-head-pipeline` |
| OpenCode | same shared/workspace compatibility locations | `@dot-3d-doll-head-pipeline` |
| Any other agent | confirm its skill loader, or give it the absolute path | Read `SKILL.md` and follow the production gates. |

If a skill is not listed, check the installation path, use the tool's supported reload/new session, and verify you can open the exact entry file. A remote agent does not automatically have access to your local files or Blender. For Traditional Chinese, instruct the agent to read `SKILL.zh-TW.md` in addition to the canonical English entry file.

Official references: [Codex/ChatGPT skills](https://learn.chatgpt.com/docs/build-skills), [Antigravity skills](https://antigravity.google/docs/skills/), [OpenCode skills](https://opencode.ai/docs/skills/). These commands are documented discovery/invocation methods, not proof that all three external agents executed Blender in this project.

## 2. Check the installation without an image provider

In the installed skill folder, run:

```bash
cd "$HOME/.agents/skills/dot-3d-doll-head-pipeline"
python3 scripts/dot-headflow.py --help
PYTHONDONTWRITEBYTECODE=1 python3 scripts/dot-test-headflow.py
python3 examples/dot-first-run.py --run ./runs/offline-example-en --language en
```

Windows: use `python` instead of `python3` if that is your installed command, and run from the corresponding skill folder. The demo writes a tiny synthetic color swatch, not a character, and generates 21 prompt records. It intentionally leaves R0 unapproved and emits a FAIL template awaiting actual evidence. It never invokes a provider, launches Blender, uploads files, or consumes cloud GPU.
- Expected `prompts: 21`, `next: "R0"`, `passed: []`.
- Inspect `runs/offline-example-en/dot-headflow-prompts.json` and `dot-r0-template.json`.
- Use a new directory on another run; existing runs are protected from overwrite.
- To try the Chinese prompt output, use a different run path with `--language zh-TW`.

## 3. Real production example: one approved stylized head

Provide an approved color image, an output folder, your target artistic style and available tools. Paste one of the invocations above followed by:

> Use the installed 3D Doll Head Pipeline skill. My input is an approved stylized character design at [absolute path]. Create an editable Blender doll head (not a photoreal person). Use the approved reference image as the design anchor; generate only missing color/clay views with my approved image generator. Confirm actual Blender MCP GUI access and use native bpy for repeatable geometry checks. Work R0–G6, preserving originals, and advance only after the current evidence passes. Save reports and models in my designated locations. Stop if a task needs new permissions, payment or unavailable tools. Do not upload or publish my original image.

Initialize a real run (replace the file path with your actual approved image):

```bash
python3 scripts/dot-headflow.py init \
  --run ./runs/my-doll \
  --anchor "/absolute/path/to/approved-character.png" \
  --character "My Doll" --provider codex --language en
python3 scripts/dot-headflow.py next --run ./runs/my-doll
python3 scripts/dot-headflow.py template --stage R0 > ./runs/my-doll/dot-r0-qa.json
```

Inspect the color anchor. Record the actual source index (where it came from, authorization, SHA and tool/cost preflight), then populate the R0 template with real artifact paths, notes, and verified check results. Do not set PASS unless all checks actually passed.

```bash
python3 scripts/dot-headflow.py record --run ./runs/my-doll --stage R0 --qa ./runs/my-doll/dot-r0-qa.json
python3 scripts/dot-headflow.py next --run ./runs/my-doll
```

Successful R0 advances to R1. Generate color/clay images from the plan, archive accepted files and repeat the same template/record/next pattern. The agent must perform actual modeling and visual checks. See [image prompts](../references/dot-image-prompts.en.md), [modeling gates](../references/dot-blender-gates.en.md) and [evidence schema](../references/dot-evidence-contract.en.md). For a failure, record FAIL with a concrete reason, repair and rerun the current gate; stop after three logged failures. If existing evidence changes, create a reviewed new run rather than modifying old logs.

## 4. Updates, security and troubleshooting

- Keep one installed copy of the skill. Avoid duplicates at global plus project scope; explicit invocations should point to the intended version.
- Updates are intentional: inspect new release notes/diffs, re-run the local test suite, preserve old run logs, install the reviewed tag in a fresh directory or use a documented safe update. Do not use an unreviewed `curl | sh` installer.
- Missing MCP, incompatible Blender or provider authorization: stop or use a separately approved alternate route, record what actually ran. A background bpy script does not prove MCP interaction.
- A geometry report by itself is not validation of a completed character. No production model/media is included and the demo never marks any gate PASS.
