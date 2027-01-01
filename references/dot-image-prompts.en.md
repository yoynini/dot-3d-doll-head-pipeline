# From one approved design to color, bald clay and hair references

Lock one approved color reference as the identity and design anchor. If the source is angled, create and review a frontal anchor first. For all later views condition directly on the approved anchor; using the previous generated view alone can accumulate identity drift. Use only authorized images and a generator that accepts reference images. A matching seed does not guarantee identity. Keep alternatives separate.

The helper generates 21 standalone prompts, each with a view, output ID and reference IDs. Attach the real images corresponding to those IDs, not just their filenames.

## Shared prompt
Show the same stylized 3D doll. Keep head proportions, cheeks, eyelids, eye white, iris, pupil, brows, nose, closed lip line, ears, chin and neck consistent. Neutral expression; centered complete head and neck; one character per image. Same scale, 2048×2048 or the highest common supported size, orthographic or 85 mm long-lens look, neutral gray background and soft neutral lighting. No identity drift, pose or expression change, crop, collage, text, watermark, accessories, heavy highlights or strong perspective distortion.

### Color turnarounds (8)
Preserve the approved colors, hairline, hair length, eye and brow design and silhouette; do not add makeup or change hairstyle.
- Front: level eyes, straight head, complete crown, chin, ears and neck.
- Face-left 45°: nose points screen-left; show complete near side and ear.
- Face-right 45°: nose points screen-right.
- Face-left 90°: strict profile; nose points screen-left, near eye and ear only in principle.
- Face-right 90°: other strict profile, nose points screen-right.
- Back 180°: full rear skull, ears, neck and hairstyle; no facial features.
- Low: approximately 15–20° looking up from front, clearly showing chin and nose base.
- High: approximately 15–20° looking down from front, clearly showing crown and forehead.

Use screen direction for naming and record camera/character side explicitly to avoid left/right ambiguity.

### Bald clay (same 8 views)
Use the approved color anchor and passing color view for the requested angle when multiple reference inputs are supported. Convert to uniform mid-gray clay, remove scalp hair and accessories to expose the whole cranium, ears and forehead. Keep facial geometry, lid thickness, iris/pupil relief, brows, nose, closed lips and ears. No color texture, makeup, painted eyeliner or strong specular effects. Removing hair must not change the character. If the generated angle drifts, reject that view and retry rather than changing the primary anchor.

### Hair clay design (5 views)
Use the approved color anchor, bald front and matched color view. Render the attached hairstyle in sculpted neutral gray, preserving hairline, part, volume, outer silhouette, temples, strand/group flow and tip height. Show the same head with hair, not a floating hair cap. Front, face-left 45°, both profiles, rear. If hair views disagree, retain the approved hairstyle and supplement only the missing view. Build actual hair only after the bald head passes G4.

## Reference acceptance
Record source IDs/hashes, provider/model when actually used, date, resolution, crop/occlusions, intended angle and uncertainty, category and priority. Compare each view at matching scale; inspect eye, nose, mouth, ear and hair consistency. Front is the design/shape anchor; other views are auxiliary unless verified otherwise. Label contradictions rather than averaging incompatible designs. Generated views are not calibrated images, true 3D scans or proof of measured depth. Video turntables can drift; prefer static key views and real turntable renders from the same Blender model for actual model QA. Individual 360° clips of each feature are usually unnecessary; add a close-up only for a concrete unresolved feature.
