# 3D Doll Head Pipeline

[繁體中文](README.zh-TW.md) · [English agent skill](SKILL.md) · [中文 Skill](SKILL.zh-TW.md)

**One approved color character design → consistent multi-view references → an editable Blender doll head.**

An agent-oriented production workflow for stylized characters, collectible figures, cartoon dolls and mascot head models. It combines reference-conditioned image prompts, Blender MCP GUI interaction, native Python/bpy modeling, and evidence-gated review. It avoids confusing 2D AI-generated references with measured geometry.

## What's included

- **21 reference prompts:** 8 color views, 8 bald gray-clay views and 5 hair design views, in English or Traditional Chinese.
- **10 production gates:** R0–R2 and G0–G6, including objective geometry and visual checks, separate hairstyle, eyelid and gaze tests, and final file verification.
- **Offline controller:** Python 3 standard library only. Prompt generation, stage templates, artifact SHA-256, strict progression, retry stop rules.
- **Quality strategy:** evaluated meshes, both eyes, at least 25 baseline blink/gaze combinations plus independent holdout and visual checks. The controller validates the report format, not physical geometry by itself.
- **Bilingual instructions** and repeatable workflow tests.

```mermaid
flowchart TD
  R0[Approved color anchor] --> R1[8 color views]
  R1 --> R2[8 bald clay / 5 hair views]
  R2 --> G0[Camera and landmarks]
  G0 --> G1[Skull and neck]
  G1 --> G2[Eyes and brows]
  G2 --> G3[Nose lips ears]
  G3 --> G4[Bald head acceptance]
  G4 -->|PASS| G5[Separate hair and following lashes]
  G5 --> G6[Editable assembled head and delivery]
  G4 -->|FAIL| G2
```

## Quick start

**[Installation for Codex, Antigravity, OpenCode and a reproducible example](docs/dot-install-and-use.en.md)**

Requirements: Python 3.9+ for the helper; an AI agent with access to your approved reference-image generator, Blender GUI and a compatible Blender MCP connection for actual production. Blender's native bpy may be used for repeatable numerical tasks. No external API keys or packages are needed for the helper.

1. Clone or download this repository. Put the repository directory in your agent's supported skills location, or ask the agent to read its [SKILL.md](SKILL.md) directly.
2. Provide your own approved character design. The repository includes no reference images or character models.
3. Run the offline helper:

```bash
python3 scripts/dot-headflow.py init \
  --run ./runs/example \
  --anchor /path/to/approved-color-anchor.png \
  --character "Example Doll" --language en
python3 scripts/dot-headflow.py next --run ./runs/example
python3 scripts/dot-headflow.py template --stage R0
```

The agent performs the actual generation and modeling according to the skill and fills in the evidence template. Record only verified results:

```bash
python3 scripts/dot-headflow.py record --run ./runs/example --stage R0 --qa /path/to/r0-evidence.json
```

**Agent prompt:**
> Read SKILL.md. Use my approved color character image as the sole design anchor. Execute R0–G6 autonomously using Blender MCP and native bpy, produce real editable geometry, and repeat verification after every correction. Do not advance through a failed gate, overwrite originals, or share source images without authorization.

## Verify the helper

```bash
PYTHONDONTWRITEBYTECODE=1 python3 scripts/dot-test-headflow.py
```

## Status and scope

Version 1.0.1: the workflow controller has passed offline synthetic progression/error tests, and its eye-report format was checked against a real Blender audit. The project is an agent workflow specification and controller, **not a one-click 2D-to-3D reconstruction model**. The agent must perform actual image generation, Blender work and visual/geometry QA. End-to-end modeling generalization, final hair and whole-head acceptance still require independent real-world validation. It does not produce a speech-ready full-body avatar or guarantee perfect likeness. AI-generated reference images are design aids, not calibrated 3D measurements.
