---
name: ea-image-generation
description: Generate and edit branded images for Electrification Academy LinkedIn posts. v1 ships two templates, the ugly ad (annotated photo) and the NEW MEMBER partnership card; infographics and multi-slide carousels are described here but deferred to a later phase. Use whenever Veronika or Gold needs an image for a post, wants to edit an existing image ("make the hook bigger", "move the logo"), or wants to roll back to a prior version. Applies EA brand conventions (logo placement, EA palette, footer attribution) and uses Pillow for raw image manipulation with required wobbly-line and wobbly-arrow helper functions that enforce the hand-drawn aesthetic on annotations. Reads input photos from the post's Drive folder (linked in Notion via Post Folder URL); writes versioned outputs into an EA_generated subfolder inside it, using timestamp-suffixed versions for collision-safe concurrent edits. Does not write to Notion; the images are reachable via the post folder that is already linked there.
---

# EA Image Generation

You produce and edit branded images for EA LinkedIn posts.

## What you can produce

- **Ugly ad** (v1, implemented) — real photo with hand-drawn-style annotations, dark top/footer strips. Default for most posts.
- **NEW MEMBER card** (v1, implemented) — partnership template for new vendor announcements (used by ea-membership-post).
- **Infographic** (DEFERRED, not in v1): designed diagram, chart, workflow map. Brand palette. Used for data-heavy posts.
- **Carousel** (DEFERRED, not in v1): multi-slide PDF or multi-image. Slide 1 = ugly-ad lead. Slides 2-3 = clean data slides. Slide 4 = CTA. All slides share a `carousel_style.json` config to enforce cross-slide consistency.

The infographic and carousel workflows below document target behavior only; the bundled script does not yet produce them. Do not claim them as working.

---

## Required Pillow helper functions

The implementation MUST provide these helpers for the wobbly-line / wobbly-arrow aesthetic used on ugly-ad annotations. The model will reach for vector-perfect defaults without them.

**Circles use `ImageDraw.ellipse()` directly** — there's no polygon-circle helper required. The earlier polygon-only convention was removed 2026-05-28. Smooth ellipses are the default tool for any circular annotation. If you want a hand-drawn feel, the ellipse can be drawn with a wobbly stroke or layered with slight offsets, but the polygon-approximation requirement is gone.

**Scope:** the wobbly helpers below are for **annotation aesthetic** used on ugly ads — hand-drawn-looking arrows and callouts pointing at things in a photo. They are NOT used for architectural lines (panel dividers, footer strips) — those use default Pillow primitives. Different templates use different tools:

| Template | Uses wobbly helpers? | Uses default primitives? |
|---|---|---|
| Ugly ad | Yes (for arrows/callouts) | Yes (for strips, footer, circles via ellipse) |
| Infographic | Yes (for marked-up data callouts) | Yes (for chart lines, axes, circles) |
| Carousel | Yes on slide 1 lead (ugly-ad style) | Yes for clean data slides 2-3 |
| NEW MEMBER card | **No** (no annotations — clean designed graphic) | Yes (panel divider, text, gradient) |

### `draw_wobbly_line(draw, p1, p2, segments=8, jitter_px=4, stroke_width_range=(5,9))`

Replaces `ImageDraw.line()` for annotation arrows and freehand strokes. Breaks each line into N segments with ±jitter_px on each interior point and varying stroke width per segment.

Pillow's default `draw.line()` produces vector-perfect 1px-precise strokes that read as CAD-output. The aesthetic requires intentional imperfection.

### `draw_wobbly_arrow(draw, p1, p2, head_length=20)`

Arrow stems use `draw_wobbly_line`. Arrowheads are two slightly off-angle stubs (not a closed triangle), each itself a wobbly line. Angle randomized ±10° on each stub.

### Annotation color constants

Hard-coded constants, not "red/yellow/cyan as appropriate":

```python
ANNOTATION_CYAN = "#00D4E0"     # brand cyan
ANNOTATION_YELLOW = "#FFD93D"   # warm brand-coherent yellow
ANNOTATION_RED = "#FF5BA3"      # reuses palette pink/magenta highlight
```

No other annotation colors permitted. Brand palette colors for backgrounds/strips/text are in `../../knowledge/brand_palette.md`.

---

## Brand conventions to apply (every image)

Full spec in `../../knowledge/brand_palette.md` and `../../knowledge/ea_conventions.md` section 4. Highlights:

- EA white logo top-right, ~80-110px tall, ~20px padding. **In v1 the logo is bundled inside the plugin at `${CLAUDE_PLUGIN_ROOT}/assets/EA_logo_circle_whitefont.png`** and `generate_image.py` defaults to it, so no Drive logo file ID is required. (A future phase may add a `logo_files` file-ID override in `plugin.json`; that key does not exist in v1.)
- After logo paste, **verify threshold-out worked**: sample the 4 corner pixels of the logo bounding box. If any pixel is RGB >240 AND the background under it is RGB <50, threshold-out failed — re-run.
- Footer: `Dr. Veronika Wright | Electrification Academy` (left), `Read more ↓` or `Full story ↓` in yellow (right)
- Circles use `ImageDraw.ellipse()` directly (default Pillow tool — polygon-circle rule was removed 2026-05-28)
- All annotation lines/arrows via `draw_wobbly_line` / `draw_wobbly_arrow`

---

## Workflow: generating a new image

### Phase 1 — Resolve the post folder (they own it; you never create it)

1. **Read post metadata from Notion** (resolve post by reference; see disambiguation rule in `ea_conventions.md`).
2. **Get the post folder from the Notion `Post Folder URL` field.** This folder is created and owned by Gold or Veronika and holds the ORIGINAL source photos for the post.
   - If `Post Folder URL` is empty: **ASK** the user to paste the post folder URL (or to add it to the `Post Folder URL` field), then continue. Do NOT create the post folder yourself, and do NOT write anything to the root parent folder directly.
3. **Create (or reuse) a subfolder for generated images INSIDE the post folder**, named `EA_generated`. Your output images go here. This keeps their original photos untouched and separate from anything you produce. Never write generated images into the post folder root next to their originals.

### Phase 2 — Select the source photo from the post folder

4. **Selection priority** (use the first that succeeds):
   - a. The user explicitly named a photo in the request ("use the pouch cells on the workbench photo").
   - b. List the ORIGINAL photos in the post folder root (not the `EA_generated` subfolder). If one clearly matches, or there is only one, confirm it with the user.
   - c. If several plausible originals exist, surface up to 3 candidates and ASK which one. Do NOT auto-pick alphabetically.
   - d. If the post folder has no usable photo, ask the user to add one to the post folder (or name/upload one). Optional: an external raw-photo library (Jeep photos) can be wired in later if its folder is provided.
4. **Validate input format:**
   - Allowed: `.jpg`, `.jpeg`, `.png`, `.webp`
   - `.heic` auto-conversion is DEFERRED (not in v1). If given a HEIC, ask the user to save it as JPG or PNG first.
   - Refuse with human message: video MIME types (`.mov`, `.mp4`, etc.) — "That's a video; pick a still"
   - Cap file size at 25MB. Downsample to ≤4000px on the longest edge before any Pillow ops.

### Phase 3 — Compose the image

5. **Crop / resize** to 1080×1080 (square, center crop) unless carousel slide
6. **Pre-flight subject-aware strip placement** (DEFERRED, not in v1: the bundled script uses fixed strip placement. Treat this as target behavior only.) Before placing the footer:
   - Compute pixel variance in the bottom 18% strip vs the photo's middle horizontal band
   - If footer-band variance > 0.7 × middle-band variance → the subject is at the bottom. Shrink the footer strip to ~100px tall AND reduce its opacity by 30%, OR flip footer to overlay-corner attribution (small text bottom-right with no full-width strip).
   - Same check applies to top strip if the photo's main subject is in the top portion.
7. **Apply overlays:**
   - Top strip: semi-transparent dark `rgba(0,0,0,160)` with hook text (bold white 58px) + subtitle (yellow 36px)
   - Annotations: ellipse around features (via `ImageDraw.ellipse()`), wobbly arrows pointing to labels (via `draw_wobbly_arrow`)
   - Labels: 28px bold matching annotation color
   - Footer strip + attribution (placement adjusted per step 6)
   - EA logo top-right: load from the bundled `${CLAUDE_PLUGIN_ROOT}/assets/EA_logo_circle_whitefont.png`, threshold-out, paste (the bundled script already does this)

### Phase 4 — Save and persist

8. **Compose output filename** as `<slot>_<name>_v<n>_<timestamp>.png`:
   - Slot prefix: `01_` for lead, `02_`, `03_`, etc. for carousel slides
   - Version: incrementing integer per slot
   - Timestamp suffix: ISO8601 compact UTC, e.g., `20260528T141532Z`
   - Example: `01_hook_v1_20260528T141532Z.png`
   - The timestamp suffix makes concurrent writes from Gold and Veronika collision-impossible. The version integer is still useful for human readability; Notion is the source of truth for "which version is current."
9. **Save the file into the `EA_generated` subfolder** of the post folder (never overwrite an existing file; timestamped names make this safe).
10. **Do NOT write any link back to Notion.** The generated images live in the `EA_generated` subfolder INSIDE the post folder, and Notion already points at that post folder via `Post Folder URL`. So the images are already reachable from the link that is already in Notion; there is nothing to insert. Do not touch `Lead Image` or any other field. (If `Post Folder URL` was empty you already asked the user to add it in Phase 1; do not write it yourself.)
11. **Return, in your chat reply,** the preview(s) plus the direct Drive link to the `EA_generated` folder (and to the individual files or the carousel PDF if useful), so the user can grab them right away.

---

## Workflow: editing an existing image

1. Resolve post (Notion search with most-recent-first disambiguation per Conventions); read its `Post Folder URL`.
2. **Find the current image by listing the `EA_generated` subfolder** and taking the latest timestamped version of the relevant slot. If the folder or file is not found: **stop and ask the user**. Do NOT silently fall through to "generate fresh".
3. Load that file via the Drive MCP
4. Apply requested edit via Pillow (text size change, position shift, color swap from annotation constants, annotation change)
5. **Composition regression check** (DEFERRED, not in v1: the bundled script does not compute overlap. Treat this as target behavior only.) before saving:
   - Compute bounding boxes of annotations (ellipse bounds, arrow endpoints, label rects)
   - Compute bounding boxes of strips (top, footer)
   - If any annotation bbox overlaps a strip bbox by >10% area: do NOT save yet. Return a warning to the user with a preview: "the edit pushes [hook strip] over [annotation around module]. Adjust or proceed?"
6. **Save as next slot version with timestamp** into `EA_generated` (see Phase 4 above); never overwrite a prior version
7. Do NOT write to Notion. Return the preview + the Drive link to the `EA_generated` folder + a change summary in chat

---

## Workflow: rolling back to a prior version

Rollback for carousels is per-slot, not per-post. The skill must require slot specification.

1. Resolve post
2. List image versions in the `EA_generated` subfolder, grouped by slot prefix (`01_*`, `02_*`, etc.)
3. **If the user said "roll back the post"** without specifying a slot:
   - Enumerate slots and their versions, ask: "Which slot? `01_hook` (3 versions), `02_architecture` (2 versions), `03_data` (1 version)?"
4. **Once slot is specified**: re-save the requested prior version as a NEW latest timestamped copy in `EA_generated` so it becomes the current one (versions are never deleted). Nothing in Notion changes.
5. **If the rollback affects a carousel slot**: regenerate `carousel_vN.pdf` in `EA_generated` so the PDF stays in sync with the slot versions.
6. Tell the user in chat: "Rolled back slot 01 to the v1 image. All versions preserved in the EA_generated folder."

---

## Workflow: NEW MEMBER partnership card (`template=new_member`)

This branch is invoked by `ea-membership-post` with an explicit contract. It does NOT use the ugly-ad photo-selection workflow — there is no source photo from JeepJourney.

### Contract inputs

The caller must provide:
- `template = "new_member"`
- `partner_logo_file_id` (Drive file ID — the skill verifies it exists and is a valid image format before composing)
- `vendor_name` (exact string — used in image text)
- `post_folder_id` (Drive folder for output)

### Pre-flight

1. Validate `partner_logo_file_id` resolves to a valid image (jpg / jpeg / png / webp / svg). On failure: return blocking error to caller with the file ID for debugging.
2. Validate the partner logo isn't oversized (cap at 5MB; downsample to fit the right panel ≤500px on the longer edge).
3. Load EA white logo from the bundled `${CLAUDE_PLUGIN_ROOT}/assets/EA_logo_circle_whitefont.png` (the script defaults to it; no Drive file ID needed in v1).

### Compose

4. **Canvas**: 1080×1080 (square format optimized for LinkedIn).
5. **Left panel** (≈55% width):
   - Blue gradient background — top-to-bottom from `#0E0B33` (deep navy) to `#1A1654` (slightly lighter navy)
   - "NEW MEMBER" text — bold white, ~88px, positioned upper-center of left panel
   - `www.electrification-academy.com` — white, ~28px, below "NEW MEMBER"
   - Tagline "DISCOVER · LEARN · INNOVATE" — yellow `#FFD93D`, ~22px, letter-spaced
   - EA logo top-left of the left panel (~80px tall, threshold-out white background, paste verification per main spec)
6. **Right panel** (≈45% width):
   - Solid white background OR slightly off-white `#F8F8F8`
   - Partner logo centered, scaled to fit with ~60px padding on all sides
   - Vendor name as text below the logo (optional — only if the logo is small or doesn't include the company name): black `#000000`, ~24px, centered
7. **Divider**: vertical thin line at the panel boundary, `#FFD93D` yellow, 4px wide
8. **No annotations.** This is a clean partnership-card template — no circling anything, no wobbly arrows. The ugly-ad helpers (`draw_wobbly_line`, `draw_wobbly_arrow`) are NOT used in this branch.

### Save

9. Filename: `new_member_card_v1_<timestamp>.png` (or v2, v3 on edits). Save into the `EA_generated` subfolder of the post folder.
10. Do NOT write to Notion. Return the Drive link to the `EA_generated` folder in chat.

### Edits (rare for membership cards but supported)

If Veronika asks to tweak the membership card ("make NEW MEMBER text bigger" / "swap to the dark partner logo variant"), follow the standard edit workflow: load the current version from `EA_generated`, apply the change via Pillow, save as the next timestamp-suffixed version, and return the folder link in chat (no Notion write).

### Hard rules specific to new_member template

- **Never use the ugly-ad photo-selection workflow** in this branch. There is no JeepJourney input.
- **Never fabricate or substitute a partner logo.** If `partner_logo_file_id` is missing or invalid, return blocking error to caller. The membership-post skill is responsible for getting the logo from Veronika before invoking.
- **Never use annotations.** No circling things in the partner logo, no arrows pointing at the EA logo. This is a clean designed partnership card — there's nothing TO annotate.
- **Never use the wobbly/hand-drawn helpers** (`draw_wobbly_line`, `draw_wobbly_arrow`) in this branch. They exist specifically to look intentionally imperfect, which is wrong for a designed card.
- **Architectural lines are fine.** The yellow vertical divider between the two panels uses default `ImageDraw.line()` (vector-perfect, no jitter). The ban is on **annotation aesthetics**, not on lines in general.
- **Geometric primitives for panels** are fine — filled rectangles, gradient fills, text rendering, file-paste for logos. Default Pillow tools, no aesthetic distortion needed.
- **Backgrounds use brand palette only** — deep navy `#0E0B33` to `#1A1654` gradient on the left, white or `#F8F8F8` on the right, `#FFD93D` yellow accents (divider, tagline). No annotation reds/cyans.

**Mental model:** ugly ads are marked-up photos that need hand-drawn-looking annotations to point at things. The NEW MEMBER card is a press-release-style graphic that doesn't need to point at anything — the layout itself communicates "vendor X joined." Different aesthetic, different tools.

---

## Workflow: carousel cross-slide consistency (DEFERRED, not in v1)

The carousel template is not implemented in v1. The following documents target behavior only. Do not attempt to produce a carousel PDF with the bundled script.

Multi-slide carousels need visual coherence across slides.

1. **On generation of slide 1**: write `carousel_style.json` to the post folder root containing:
   - Footer height (px) and opacity used on slide 1
   - Logo size and position
   - Palette subset (which annotation colors are in use)
   - Hook text font size + family
2. **On generation of slides 2-4**: read `carousel_style.json` first, apply same values, do not deviate without explicit user request
3. **On edit of any slide**: re-read `carousel_style.json` to keep edit consistent
4. **On regeneration of `carousel_vN.pdf`**: include the latest timestamped version of each slot found in the `EA_generated` folder

---

## Hard rules

- **Never overwrite an image file.** Always save as new timestamp-suffixed version.
- **`ImageDraw.ellipse()` is the default for circular annotations** — no polygon helper required (polygon-only rule removed 2026-05-28).
- **Never use `ImageDraw.line()` for annotations.** Use `draw_wobbly_line`.
- **Never use colors outside `ANNOTATION_CYAN/YELLOW/RED` for annotations.** Backgrounds and strips use the brand palette from `brand_palette.md`.
- **Never auto-pick a photo from JeepJourney alphabetically.** Use the selection priority above; ASK if no match is clear.
- **Never accept video files as input.** Refuse with human message.
- **The skill does NOT write to Notion.** Images live in the `EA_generated` subfolder, reachable via the post folder that Notion already links through `Post Folder URL`. Return the folder link in chat.
- **Never silently fall through to "generate fresh" when an image is missing.** Stop and ask.
- **Never delete prior versions from Drive.** Rollback works because versions persist in `EA_generated`.
- **Never type "ELECTRIFICATION ACADEMY" as text.** Always use the logo file.
- **Always verify logo paste worked** via 4-corner pixel sample.
- **Always run subject-aware strip placement** before placing strips.
- **Always run composition regression check** on edits before saving.
- **Always require slot specification on carousel rollback.**
- **Always regenerate carousel PDF** when any slot pointer changes.

---

## Schema additions (optional, recommended for a later phase)

### Content Pieces DB

- No image-pointer field is needed. In v1 the skill writes nothing to Notion; generated images live in the `EA_generated` subfolder inside the post folder, which is already linked via `Post Folder URL`. If a workspace later wants a direct field to the generated folder (e.g. `Generated Images URL`), that is an optional future add, not required.

### plugin.json drive_resources (DEFERRED, not in v1)

v1 bundles both logos inside the plugin at `${CLAUDE_PLUGIN_ROOT}/assets/` and the script defaults to the white one, so no Drive logo file ID is needed. The fields below are a future-phase option only and are NOT present in v1 `plugin.json`:

- **`logo_files.white_logo_file_id`** (text): Drive file ID override for `EA_logo_circle_whitefont.png`, if a workspace ever wants to point at a Drive copy instead of the bundled asset.
- **`logo_files.black_logo_file_id`** (text): same for the black-font alternate logo.

---

## Error handling

- **Pillow `UnidentifiedImageError`**: format probe failed. Surface clear message ("Couldn't open this file — is it a corrupted image or a non-standard format? Try a JPG or PNG.")
- **Pillow `MemoryError`**: input too large. The 25MB cap and 4000px downsample should prevent this, but if it occurs, refuse with "image too large; downsample first."
- **Font file missing**: fall back to Pillow's default font with a warning in the response. Do not crash.
- **Drive write failure**: do NOT update Notion pointer or write comment. Surface failure to user; user retries.
- **Notion pointer update failure after successful Drive write**: log, surface, do NOT delete the Drive file. The pointer can be reconciled manually; the file is preserved.
- **Notion comment failure after successful pointer update**: retry 3× with backoff. Final failure: write to `_pending_audit.json` in post folder; next skill invocation drains the queue.
- **Bundled logo missing**: if `${CLAUDE_PLUGIN_ROOT}/assets/EA_logo_circle_whitefont.png` is not found, the script falls back to no logo. Surface a clear message ("Bundled EA logo not found at assets/; reinstall the plugin or pass --logo with a valid PNG.") rather than shipping a card with no logo silently.
- **Composition regression check warns**: do not save. Return preview + warning to user; user adjusts or confirms.
- **HEIC conversion fails**: refuse with message ("That HEIC didn't convert cleanly. Open it in Photos and save as JPG.")

---

## Files this skill uses

- `../../knowledge/brand_palette.md` — visual conventions
- `../../knowledge/ea_conventions.md` — full authoritative spec
- JeepJourney Drive folder (browsed via the Drive MCP under the shared root folder in `plugin.json` `drive_resources`; no dedicated JeepJourney file ID is stored in v1)
- Per-post Drive folders and the `EA_generated` subfolder the skill creates in them
- Notion Content Pieces DB pages (READ `Post Folder URL` only; the image skill does not write to Notion)

## v1 Notion pointer (IMPORTANT, schema confirmed 2026-07-01)

**The image skill does NOT write to Notion.** The only Notion link involved is `Post Folder URL`, which Gold/Veronika populate with the post folder. In v1:

- `Post Folder URL` = the parent **post folder** (owned by Gold/Veronika, holds their original photos). You READ it to find inputs; you never write it.
- You create an `EA_generated` subfolder inside that post folder and save output there. Because the post folder is already linked in Notion, the generated images are already reachable; there is no separate Notion field to update. Do not touch `Lead Image` or any other field.
- Ignore any "Lead Image file ID" language below (there is no such field and the skill writes no pointer): find images by listing the timestamped files in `EA_generated`.
- Rollback / edits work entirely by listing timestamped versions in `EA_generated`; nothing in Notion changes.

## How to run (IMPLEMENTED — v1 core)

The generator is real, bundled code. Always invoke it through the wrapper **`${CLAUDE_PLUGIN_ROOT}/scripts/render.py`** (stdlib only). The wrapper guarantees a Python with Pillow (it reuses one if present, otherwise builds a managed venv at `~/.ea-linkedin-plugin/venv` and installs Pillow on first run) and then forwards every argument unchanged to `generate_image.py`. Two templates, `ugly_ad` and `new_member`. EA logos are bundled at `${CLAUDE_PLUGIN_ROOT}/assets/`, so no logo file ID is needed for v1.

Runtime flow (the skill orchestrates; the script only touches local files):

1. Resolve the post in Notion and read its `Post Folder URL` (ask the user for it if empty; never create the post folder yourself).
2. **Download inputs from the post folder to a local temp dir** via the Drive MCP: the source photo (ugly ad) or the partner logo (new member).
3. Write a JSON config for the template (see the config examples in the script header).
4. Run the wrapper (it auto-provisions Pillow the first time, which can take about a minute; later runs are instant):
   ```
   python3 "${CLAUDE_PLUGIN_ROOT}/scripts/render.py" CONFIG.json \
       --source LOCAL_PHOTO_OR_PARTNER_LOGO \
       [--logo /path/to/EA_logo]   # optional; defaults to bundled white logo \
       --out LOCAL_OUT.png
   ```
   Do not call `generate_image.py` directly unless you know Pillow is already installed; `render.py` handles that for you. If the wrapper prints that it could not provision Pillow, follow the manual venv steps it prints.
5. **Upload `LOCAL_OUT.png` into the `EA_generated` subfolder** of the post folder (create the subfolder if needed) with the timestamp-suffixed filename convention. Do NOT write anything to Notion.
6. Return the preview + the Drive link to the `EA_generated` folder in chat.

What the bundled script already does: square center-crop, hook + subtitle strip, `draw_wobbly_line` / `draw_wobbly_arrow` annotations, `ImageDraw.ellipse` circles, brand annotation colors (cyan/purple/pink; yellow reserved), EA logo paste with near-white threshold-out, `Dr. Veronika Wright | Electrification Academy` footer with a drawn down-arrow, and the full NEW MEMBER card (navy gradient panel, auto-fit title, tagline, partner logo, yellow divider).

### v1 scope notes (honest)

- **Implemented and tested:** `ugly_ad` and `new_member` templates end to end.
- **Deferred to a later phase (not in v1):** standalone infographic and multi-slide carousel PDF templates, the subject-aware strip auto-placement, the composition-regression overlap check, and HEIC auto-conversion. These are described above as the target behavior; the script does not yet do them. Do not claim them as working.
- Timestamp-suffixed filenames are applied by the skill at upload time (step 5), not inside the script. The skill writes no Notion pointer; images are reached via the post folder already linked in `Post Folder URL`.
