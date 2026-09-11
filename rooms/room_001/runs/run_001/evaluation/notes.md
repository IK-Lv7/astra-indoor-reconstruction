# Full delivery of the approved run_010 appearance

The user explicitly approved the run_010 single-view preview and requested full
creation for rooms/room_001/photos/input. This run loads the approved .blend
read-only and expands output to all five stored cameras and a 36-frame pan.

## Preserved scene and validation

The frozen run_010 scene supplies the same room geometry, furniture, materials,
world, camera intrinsics and lighting. Geometry verification passed for 276
objects, 252 meshes and 15 detection instances. Object names/types, parents,
world matrices, raw vertex/topology hashes, material assignments, camera settings
and light settings match (evaluation/geometry_verification.json).

The regenerated view_02 has identical pixels to the approved run_010/view_02 image:
mean and maximum channel difference are both zero. This is recorded separately in
approved_view_comparison.json. Input photo and source-scene hashes are preserved.

All five static views use Blender 4.5.3 LTS, Cycles, OpenImageDenoise, 24 samples
and 1280×720 output. The render device remains CPU, as in the approved run.
New bedroom/dresser angles were inspected for the approved lighting and reflection
behavior. The full scene remains an estimated reconstruction from two 640×360
photos, not measured ground truth.

## Orbit consistency and infrastructure

The existing orbit infrastructure defaults to EEVEE. That would undo the approved
Cycles reflection/lighting behavior. To honor the latest request to fully generate
with the approved appearance, a generic --keep-scene-engine flag was added to the
copied script. It retains the saved renderer with a capability-gated denoiser.
The default behavior remains unchanged when that option is absent. Camera-path,
bbox projection and JSON-writing logic are unchanged. label_views.py and
 draw_orbit_labels.py are byte-identical to run_010.

The orbit retains LOCATION=(1.00,2.65,1.60) in the clear aisle and START_YAW=-30°
from the established 3.6×3.7 m room plan. The scene geometry has not changed, so the
location remains appropriate. Frame 000 shows the bed/window; additional directions
are visually checked. Both plain and labeled GIFs use the same Cycles frames.

## Known limits

Dimensions, unseen surfaces and furniture details remain estimated. No geometry
redesign was introduced. The bright unmodeled exterior/window appearance, simplified
pillows/duvet and other inherited approximations remain. Cycles/OIDN at 24 samples
can soften fine texture and introduce temporal variation in animation. The GIF
resolution is 640×480, lower than still renders.

Labels project mesh bounding-box corners and are not occlusion-aware. Hidden
objects may be included, near-plane crossings may be imprecise and reflected
objects are not separate detections. They are not manually validated detection
truth or segmentation masks.

The .blend is authoritative for procedural materials and Cycles lighting. GLB
is exported and independently imported for validation, but cannot preserve full
procedural shader appearance or render configuration. Use Blender for the approved
look. Future regeneration belongs in a new run_NNN; existing runs are preserved.

Final verification: five static PNGs, both 36-frame GIFs, 36 orbit labels, 72 plain/annotated frame PNGs and gallery links validated. Orbit frames 000,018,027 and annotated poster inspected. Approved view_02 remains pixel-identical to run_010.
