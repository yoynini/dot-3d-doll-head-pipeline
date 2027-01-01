# Evidence and resumption contract

The Python helper is an offline prompt and state/checkpoint controller, not a generator, Blender driver or automatic geometric judge. An agent must actually generate approved image inputs, execute Blender MCP/bpy and inspect outputs. Never pass synthetic fixtures as production evidence.

```sh
python3 scripts/dot-headflow.py init --run /path/to/run --anchor /path/to/source.png --character "Example Doll" --language en
python3 scripts/dot-headflow.py next --run /path/to/run
python3 scripts/dot-headflow.py template --stage G4 > /path/to/run/g4-qa.json
# Populate status, checks, notes and actual artifact paths following actual inspection.
python3 scripts/dot-headflow.py record --run /path/to/run --stage G4 --qa /path/to/run/g4-qa.json
```

Use stable, versioned, real artifact paths (not deleted temporary files); each role requires the indicated number of distinct nonempty files. Every checkpoint records file size and SHA-256; the next invocation revalidates previously recorded evidence. An altered artifact blocks progress. Start a reviewed new run to roll back and re-record verified earlier artifacts. Do not have multiple agents writing one run simultaneously. A FAIL with a reason increments recorded attempts; stop after three substantive failures rather than relaxing criteria. Use PASS only after actual visual/geometry verification and any required approval.

## Eye audit format
At G4, G5 and G6, the eye audit must correspond to the exact blend being accepted.
- `blend_sha256`: SHA-256 of the blend.
- `audit.tolerances_bu.actual_penetration_lt`: normalized H=1 BU threshold in [-0.0005,0].
- `audit.eyeball_clearance_summary.states_tested` ≥25, `eval_subsurf_level` ≥1.
- `audit.eyeball_clearance_matrix`: neutral, look_left, look_right, look_up, look_down; each has blink_0.00, blink_0.25, blink_0.50, blink_0.75, blink_1.00. Each contains lid_margin_L, lid_margin_R, orbital_all_L, orbital_all_R with nonzero total_verts, finite min_clearance_bu, zero penetration_verts within the declared tolerance.
- Preserve the original detailed report if using an adapter; also provide independent holdout, triangle-intersection and visual checks. The helper checks the reported evidence, not the underlying geometry.
- Archive manifest should identify storage destination, file sizes and server-verified hashes, copy/cleanup results and compute-resource release if used. The helper does not independently verify cloud servers or billing.

The software tests use synthetic fixtures to exercise the control logic; they are not proof of a finished character.
