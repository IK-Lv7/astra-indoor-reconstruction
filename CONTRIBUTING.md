# Contributing

Issues and PRs are welcome — new rooms, pipeline fixes, better labeling/eval tooling,
or just questions.

## Before you start

Read [AGENTS.md](AGENTS.md). It's the actual source of truth for how this repo is
structured (directory layout, `build_scene.py` conventions, detection tagging,
`room.yaml`/`manifest.json` schemas) and is written for both humans and coding agents
(Codex, Claude Code, etc.) working on this project.

## Reporting a bug

Open an issue with the **Bug report** template. Include the room/run affected and, if
it's a rendering/Blender issue, your Blender version and render engine.

## Proposing a room

Open an issue with the **New room proposal** template first if you'd like feedback before
doing the work, or just open a PR directly. Either way: **photos need a confirmed license
before they're committed.** This repo has had a real incident of photos being sourced
without checking rights — don't repeat it. If you're not sure a photo's license allows
redistribution, ask before opening the PR.

## Opening a PR

- New room, new generation attempt, or any pipeline change that produces different
  output: put it in a new `run_NNN`, never overwrite an existing run's outputs (see
  AGENTS.md).
- Fill in `manifest.json` and `prompt.md` with what actually happened — model used,
  literal prompt text, any manual intervention — not placeholders.
- If you're changing shared infrastructure (`label_views.py`, `orbit_render.py`,
  `walkthrough_render.py`, or the conventions in `AGENTS.md` itself), explain why in the
  PR description; these are meant to stay identical across runs/rooms unless there's a
  real reason to diverge.
- Run what you're changing locally (Blender build, labels, demo GIFs) and check the
  output before opening the PR — screenshots/GIFs in the PR description help a lot.

## Scope note

Code in this repo is MIT licensed (see [LICENSE](LICENSE)). Reference photos and the
3D models/renders/labels derived from them are excluded from that grant — see
`LICENSE`'s scope note and each room's `room.yaml`.
