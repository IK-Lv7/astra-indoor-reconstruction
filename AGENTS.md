# AGENTS.md

Conventions for this repo (astra-indoor-reconstruction), for any coding
agent (Codex, Claude Code, etc.) working here — read automatically,
no special invocation needed.

This project reconstructs real rooms into editable Blender scenes from
a handful of reference photos, then derives renders, 2D detection
labels, and a demo GIF from the result. `rooms/room_001/` currently
holds a live example — when in doubt, check what its most recent run
actually does, not just this doc. But treat every `rooms/<room_id>/runs/<run_id>/`
path below as a literal placeholder to substitute, never as a path to
copy-paste as-is: this repo has already had one incident where a run
meant for a different room was generated straight into
`rooms/room_001/runs/run_001/`, silently overwriting that room's actual
content in the working tree (recovered from git history; see
`rooms/room_001/room.yaml`'s `provenance` note for the full story).
**Before running any build/label/orbit command, confirm the `<room_id>`
and `<run_id>` in the path match the room you were actually asked to
work on** — do not assume `room_001`/`run_001` unless that really is
the target.

## Adding a new room or a new run

**Directory layout.** Every room is `rooms/<room_id>/` with:
```
room.yaml
photos/{input,validation,test}/
runs/run_NNN/
  manifest.json
  prompt.md
  build_scene.py
  label_views.py
  orbit_render.py        # optional but recommended for the room's hero run
  draw_orbit_labels.py   # optional -- draws orbit/labels/*.json boxes onto the orbit frames
  walkthrough_render.py  # optional -- moving-camera demo; see note below on why it exists
  models/                # scene.blend, scene.glb
  renders/                # view_*.png
  labels/                 # view_*.json, labels.json
  evaluation/              # notes.md, any accuracy comparisons
  logs/
```
Never overwrite an existing run's outputs. A regeneration — new prompt,
new photos, code changes — goes into a new `run_NNN`, copied from the
previous run's scripts as a starting point.

**`build_scene.py` must be location-relative, not cwd-relative.** At the
top:
```python
RUN_DIR = os.path.dirname(os.path.abspath(__file__))
MODELS = os.path.join(RUN_DIR, 'models')
RENDERS = os.path.join(RUN_DIR, 'renders')
os.makedirs(MODELS, exist_ok=True)
os.makedirs(RENDERS, exist_ok=True)
```
and it writes `scene.blend`/`scene.glb`/`view_*.png` under those, never
under a hardcoded `outputs/` or the current working directory. This is
what lets the same script be invoked from anywhere.

**Cycles denoiser guard.** Distro-packaged Blender often lacks
OpenImageDenoise, and `use_denoising=True` without it crashes the
render. Always gate it:
```python
has_denoiser = getattr(bpy.app.build_options, 'openimagedenoise', False)
scene.cycles.use_denoising = has_denoiser
scene.cycles.samples = 24 if has_denoiser else 64
```

**Detection tagging.** Any object meant to be a labeled instance (chair,
table, TV, etc.) is grouped under an Empty parent object carrying two
custom properties:
```python
root['detection_class'] = 'chair'   # category name
root['instance_id'] = name          # unique per instance
```
`label_views.py` finds instances via `'detection_class' in obj.keys()`
and walks `obj.children` recursively to collect mesh geometry for the
bounding box — so every mesh belonging to that instance must be
parented (directly or transitively) under the tagged Empty, with the
Empty itself left at the origin/no extra transform unless intentional
(parenting an object doesn't move it in world space only if the parent
is at identity transform at the time of parenting).

**`label_views.py` and `orbit_render.py` are room-agnostic infrastructure
— copy them unchanged into the new run.** They both open the room's own
`models/scene.blend` (or run against the in-memory scene right after
`build_scene.py`) and use `RUN_DIR = os.path.dirname(os.path.abspath(__file__))`
the same way. Do not fork their logic per room.

**`orbit_render.py` DOES need per-room tuning**, since it's specific to
the room's floor plan:
- `LOCATION`: an open, central floor spot, away from stairs/furniture/walls.
  Check the room's actual dimensions in `room.yaml` before picking one —
  don't reuse another room's coordinates.
- `START_YAW`: pick whichever yaw makes frame 0 (the GIF's poster frame
  in most viewers) a good composition, not an accidental close-up of a
  wall or stair understructure. Render once, look at `frame_000.png`
  and a couple of others, adjust, re-render.

**`orbit_render.py` also computes and writes a per-frame detection label**
(same bbox-projection logic as `label_views.py`, duplicated inline since
it runs inside the same Blender process) into `orbit/labels/frame_*.json`
and a combined `orbit/labels.json`. A separate `draw_orbit_labels.py`
(plain python3 + Pillow, run *outside* Blender, since Blender's bundled
Python may not have Pillow) draws those boxes onto the frames into
`orbit/frames_labeled/`, which gets assembled into `orbit_labeled.gif`
the same way as the plain GIF. Copy both scripts unchanged into a new
run, same as `label_views.py`/`orbit_render.py`.

**A fixed-point orbit alone can read as "just a 360-degree camera."**
`walkthrough_render.py` (see `room_001/run_001`) instead moves the camera
along a path through the room's open floor space (a ping-pong dolly down
the clear aisle in that room, with the look-at target sweeping side to
side) while still reusing the same per-frame label-JSON approach as
`orbit_render.py`. This demonstrates novel-*position* rendering, not just
novel-angle-from-one-spot, which is closer to the actual pitch of this
project. Like `orbit_render.py`, its path needs per-room tuning: pick
waypoints inside the room's actual clear floor space (check `room.yaml`'s
dimensions and any documented aisle), and keep the look-ahead distance
long enough that the camera doesn't end up staring point-blank at a
nearby object with a wide-angle lens — a look target too close to a
tall/decorative object (a floor vase, a lamp) produces a distorted,
frame-filling close-up rather than a natural glance toward it.

**GLB export needs numpy in Blender's Python.** If `export_scene.gltf`
fails with `ModuleNotFoundError: No module named 'numpy'`, it's an
environment issue, not a code bug — install numpy into whichever
Python Blender is actually using (system python3 for apt/distro
Blender, Blender's bundled python for official/snap builds).

**Improve in this order: shape → material → lighting → check other angles.**
Resolution and renderer upgrades (4K, moving to a game engine, etc.) matter
far less to perceived realism than these four, in this order (see
`docs/roadmap.md` for the full rationale):
1. Shape/dimensions — fix wall thickness, furniture proportions, corner
   rounding: anything that reads as "the shape is wrong" against the photos.
2. Materials — match wood grain, fabric weave, metal/glass reflectivity and
   roughness to the photo's surfaces, and add subtle wear/dirt (perfectly
   clean surfaces read as CG). Techniques worth reaching for: directional
   grain + Voronoi knots for wood (only pays off where a room actually has
   bare-wood surfaces — check the reference photos first), crossed
   Wave-texture bump for woven fabric, large-scale low-frequency
   color/roughness variation for wear, and a real transmissive glass pane
   rather than a bare window opening.
3. Lighting — match the reference photo's light direction, color
   temperature, softness, and indirect bounce. This is the single highest-
   leverage step for perceived depth/realism, and matters far more than
   fine surface texture: a materials-only pass with correct shape but flat
   lighting can render barely different from before it, while getting the
   window-vs-interior brightness contrast, contact shadows under furniture,
   and mirror/glass reflections right can transform a render in one pass.
   Also consider rendering the static views with EEVEE instead of Cycles:
   on a Blender build without OpenImageDenoise, Cycles grain alone can make
   an otherwise-correct lighting pass look wrong — ruling that out first
   (by switching engines or adding samples) avoids chasing a lighting
   problem that's actually a noise problem. A lighting/engine pass like
   this can be done as a direct code edit, without a new (paid) Astra
   generation — but if going through Astra again, macro lighting fidelity
   (not micro material texture) is the more effective thing to ask for.
4. Re-check from novel angles (`orbit_render.py`, extra cameras) once 1-3
   are done, to catch anything that only looks wrong outside the reference
   photos' viewpoints.
Don't skip ahead to lighting polish while the shape is still off, and don't
treat a resolution bump as a substitute for any of the above.

**Compare a single view before regenerating everything.** When iterating
on realism (lighting, materials, or otherwise), render *one* view matching
a reference photo's composition first — with Cycles + denoising for the
comparison, since EEVEE's look can differ enough to make the comparison
misleading — and evaluate it against that photo before regenerating all
camera views, labels, and the orbit GIF. Redoing everything on every
iteration wastes render time and (if going through Astra again) money.

**`room.yaml` schema** (see `rooms/room_001/room.yaml` for a filled-in
example — but check its `room_id:` field before assuming which room
it actually documents):
```yaml
room_id: room_NNN
name: "..."
description: >
  ...
photos:
  source: "..."          # where the photos came from
  count: N
  input_dir: photos/input
  validation_dir: photos/validation
  test_dir: photos/test
dimensions:
  status: estimated | measured
  notes: >
    ...
known_gaps:               # optional — what the photos didn't establish
  - ...
detection_classes:        # optional — populate once build_scene.py tags objects
  - ...
runs:
  - runs/run_NNN
```

**`manifest.json` schema** (see `rooms/room_001/runs/run_001/manifest.json`
for a filled-in example):
records `run_id`, `room_id`, `created_at`, `tool`, `model`, `inputs`
(photos + prompt reference), `code` (entrypoint, run command, Blender
version), `outputs` (models/renders/labels/orbit_demo paths), and
`human_intervention`/`duration`/`revisions` for reproducibility —
fill these in as you go, don't leave them as `"unknown"` if you
actually know them from the session.

**`prompt.md`** records the literal prompt text and model used, verbatim,
not a paraphrase — this is the actual reproducibility record.

**Don't copy this whole file into a run.** If a run's `evaluation/notes.md`
needs to reference which conventions it followed, name the specific
decision (e.g. "handedness mirrored to match the photos, see build_scene.py's
reflect step" or "orbit LOCATION picked per the open-floor-space rule") —
not paste `AGENTS.md` in full. A full copy goes stale the moment this file
changes and adds nothing `git log AGENTS.md` doesn't already give you.

**Delete scaffold-only runs, don't leave them.** If a `run_NNN` never got
a working `build_scene.py` (setup started then abandoned/failed before
generation), delete that run directory rather than leaving empty
infrastructure behind — it's not a real reproducibility record if
nothing was ever actually built.

**Once a result is approved, it's fine to delete every superseded run and
renumber the survivor to `run_001`.** The run-per-iteration convention above
is for *reaching* a good result, not for permanently archiving every
intermediate step — a long chain of run_004 → run_011 material/lighting
trials is dead weight once run_011 is approved and the earlier ones add
nothing anyone will look at again. When the user approves a result: delete
every other run under that room, rename the survivor to `run_001`, fix its
internal path/id references (leave historical prose describing what
changed untouched — it's still an accurate record, just under a new
number), and update `room.yaml`'s `runs:` list, `provenance` note, and
both READMEs to match. Do this same rename to `run_001` even if the
survivor started life as `run_011`.

## Still evolving (use judgment, don't treat as fixed)

- Whether every room needs an orbit-demo GIF, or just the "hero" one
  featured in the README.
- How many detection classes / how granular a given room's furniture
  mix warrants (a judgment call each time, made per room).
- Whether `evaluation/` holds free-form notes or a more structured
  accuracy comparison against ground truth (relevant once a room is
  sourced from a dataset with known-precise geometry, e.g. ARKitScenes/
  Structured3D/Hypersim) — no fixed schema yet.

When a decision here stabilizes across a couple more rooms, promote it
into the fixed-rules section above and update this doc.
