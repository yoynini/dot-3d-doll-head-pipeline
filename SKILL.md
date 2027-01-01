---
name: dot-3d-doll-head-pipeline
description: Convert an approved color character design into consistent multi-view color and clay references, then guide an AI agent through editable stylized 3D doll head modeling, Blender MCP plus bpy, eye/lid validation, independent hair and delivery. Use for cartoon or doll head turnarounds and head models, not real-person photogrammetry or image-only/video-only requests.
---

# 3D Doll Head Pipeline v1.0.1

[Installation and reproducible use examples](docs/dot-install-and-use.en.md)

[繁體中文技能說明](SKILL.zh-TW.md)

Build an editable stylized character head from a locked approved color design. The head must be actual Blender geometry, with reviewed topology, eyes, eyelids, eyebrows, lashes, nose, lips, ears, separate hair and basic head controls. Use neutral clay/gray for geometry review. Color references define design intent, not measured geometry.

## Run the agent workflow

1. Confirm the current character design, input rights, image-generator suitability, actual Blender and MCP connection/version, available bpy tools, compute cost and destination. Do not reuse geometry or references from an abandoned design.
2. Start a lightweight run:
   `python3 scripts/dot-headflow.py init --run /path/to/run --anchor /path/to/approved-color-anchor.png --character "Example Doll" --provider dot --language en`
   The script creates a state file and 21 individual prompt records. It does not call image providers, download models, or launch Blender. Use existing approved references if they meet the applicable gates rather than regenerate.
3. Follow [image prompts](references/dot-image-prompts.en.md). Supply approved images as real reference inputs to the available authorized generator; a textual filename or seed is not an identity lock.
4. Follow [Blender gates](references/dot-blender-gates.en.md). Inspect and operate actual GUI with Blender MCP, then use bpy/bmesh scripts for numerical and repeatable edits. Record actual effects and tool route. Headless bpy is not MCP.
5. Query the next gate with `python3 scripts/dot-headflow.py next --run RUN`. Generate a template with `template --stage STAGE`; record actual evidence with `record --run RUN --stage STAGE --qa FILE.json`. See [evidence contract](references/dot-evidence-contract.en.md). After a verified PASS, autonomously continue to the next gate. On failure, revise and re-test without advancing. After three recorded substantive failures, stop and document the obstacle. Respect the user's explicit approval gates and authorization boundaries.
6. Finish G6 only after reopening the editable .blend, inspecting head and stand-alone hair, validating blink/gaze/lashes, retaining true rendered multiviews and verifying output delivery. A still render is not a model. Speech-ready mouth, full body, clothing, full rigging and animation/video are out of scope unless separately requested.
7. Retain lightweight code, notes, file hashes and handoff records. Put large models and media in the user-approved storage destination; verify copies before clearing only this run's temporary data. Do not overwrite other agents' files. If using rented cloud compute, stay within authorized limits and verify shutdown and storage release.

## Ten gates
R0 color anchor → R1 color turnarounds → R2 bald clay and hair design views → G0 camera & landmarks → G1 skull/neck → G2 eyes & brows → G3 nose/lips/ears → G4 bald-head QA → G5 separate hair & attached lashes → G6 assembled head & delivery.

**Status:** The offline prompt and gate helper has been tested, and the eye-report schema has been checked against a real Blender audit. Generalized end-to-end modeling and final hair/whole-head acceptance are not yet independently validated. Do not treat synthetic fixtures or generated images as modeling success.
