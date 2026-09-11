# Astra Indoor Reconstruction

A research prototype that reconstructs a real room into an editable Blender scene from a
handful of reference photos, using AI-generated Blender Python code (via Astra) that's
reviewed and refined against rendered output.

![Walkthrough demo](rooms/room_001/runs/run_001/walkthrough/walkthrough.gif)

A bedroom reconstructed from two reference photos, walked through from a moving camera
(`room_001` / `run_001`) — demonstrating that the reconstruction can be rendered from any
position and direction in the room, not just the angles the source photos covered. A
fixed-point 360° pan is also available: [orbit.gif](rooms/room_001/runs/run_001/orbit/orbit.gif).

### Built from two photos

![Reference photos vs. reconstructed views](rooms/room_001/runs/run_001/evaluation/photo_comparison.png)

The two reference photos (left) and the reconstructed Blender scene rendered from
matching camera angles (right). See [rooms/room_001/room.yaml](rooms/room_001/room.yaml)
for photo provenance/rights.

### Detection labels, visualized across the same walkthrough

![Walkthrough with detection boxes drawn on](rooms/room_001/runs/run_001/walkthrough/walkthrough_labeled.gif)

Each frame of the walkthrough above, with the projected 2D bounding boxes for every tagged
object (`bed`, `dresser`, `lamp`, `nightstand`, `mirror`, `picture`, `rug`, `vase`, `window`,
`door`) drawn on. Produced by `walkthrough_render.py` (per-frame label JSON) +
`draw_walkthrough_labels.py` (draws the boxes) — see [AGENTS.md](AGENTS.md). The fixed-point
orbit has the same labeled treatment: [orbit_labeled.gif](rooms/room_001/runs/run_001/orbit/orbit_labeled.gif).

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

## Additional room

[room_002: twin-bed hotel room](rooms/room_002/README.md) — reconstructed from three input photos, with editable models, five views, detection labels, an orbit and a moving-camera demo.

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

## Contributing

Issues and PRs are welcome — new rooms, pipeline fixes, better labeling/eval tooling.
See [CONTRIBUTING.md](CONTRIBUTING.md) before opening one.

## License

Code in this repository is MIT licensed (see [LICENSE](LICENSE)). Reference photos and
the 3D models/renders/labels derived from them are excluded from that grant -- see
[LICENSE](LICENSE)'s scope note and each room's `room.yaml` for their actual rights status.
