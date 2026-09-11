---
name: new-room-run
description: Use when adding a new room or a new generation run to this Astra indoor-reconstruction project — creating rooms/<room_id>/, adding a runs/run_NNN/ under an existing room, or regenerating a room's Blender scene from reference photos.
---

# New room / new run

The actual conventions (directory layout, `build_scene.py` requirements,
detection tagging, `room.yaml`/`manifest.json` schemas, photo licensing
rule, what's still evolving) live in `AGENTS.md` at the repo root, not
here — that file is also read by Codex and other agents working on this
project, so it's the single source of truth. Read it before creating or
modifying anything under `rooms/`.

This file exists only so Claude Code surfaces the right context
automatically when the conversation is about adding a room/run; keep it
as a thin pointer rather than duplicating `AGENTS.md`'s content here.
