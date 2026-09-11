# Astra Indoor Reconstruction

A research prototype that reconstructs a real room into an editable Blender scene from a
handful of reference photos, using AI-generated Blender Python code (via Astra) that's
reviewed and refined against rendered output.

![360-degree pan demo](rooms/room_001/runs/run_001/orbit/orbit.gif)

A bedroom reconstructed from two reference photos, viewed from a fixed interior point
looking freely in any direction (`room_001` / `run_001`) — demonstrating that the
reconstruction can be rendered from novel angles, not just the ones the source photos covered.

### Built from two photos

![Reference photos vs. reconstructed views](rooms/room_001/runs/run_001/evaluation/photo_comparison.png)

The two reference photos (left) and the reconstructed Blender scene rendered from
matching camera angles (right). See [rooms/room_001/room.yaml](rooms/room_001/room.yaml)
for photo provenance/rights.

### Detection labels, visualized across the same pan

![360-degree pan with detection boxes drawn on](rooms/room_001/runs/run_001/orbit/orbit_labeled.gif)

Each frame of the pan above, with the projected 2D bounding boxes for every tagged object
(`bed`, `dresser`, `lamp`, `nightstand`, `mirror`, `picture`, `rug`, `vase`, `window`, `door`)
drawn on. Produced by `orbit_render.py` (per-frame label JSON) + `draw_orbit_labels.py`
(draws the boxes) — see [AGENTS.md](AGENTS.md).

## What's here

- A bedroom (`room_001`) reconstructed from two reference photos
- Furniture and architecture as separate, editable objects
- Five camera renders plus a 360° orbit demo
- Blender (`.blend`) and interchange (`.glb`) model formats
- 2D object-detection labels (class + instance ID + bounding box) projected per camera

This is not photogrammetry or measured survey data — dimensions and layout are AI
estimates from the photos, refined through iteration. Unseen surfaces are inferred, and
materials are procedural approximations. Object-detection *training* (as opposed to label
generation) is not yet implemented.

## Layout

```text
rooms/<room_id>/
  room.yaml
  photos/{input,validation,test}/
  runs/<run_id>/
    manifest.json, prompt.md         # what was generated, with what, and how
    build_scene.py                   # the Blender scene generator
    label_views.py, orbit_render.py  # labeling + demo-GIF infrastructure
    models/, renders/, labels/, evaluation/, logs/
docs/roadmap.md                      # research plan
AGENTS.md                            # conventions for any agent (Codex, Claude Code) working here
```

See [AGENTS.md](AGENTS.md) for the actual conventions this repo follows, and
[rooms/room_001/README.md](rooms/room_001/README.md) for details on the current room.

## Roadmap

See [docs/roadmap.md](docs/roadmap.md).

## License

Code in this repository is MIT licensed (see [LICENSE](LICENSE)). Reference photos and
the 3D models/renders/labels derived from them are excluded from that grant -- see
[LICENSE](LICENSE)'s scope note and each room's `room.yaml` for their actual rights status.
