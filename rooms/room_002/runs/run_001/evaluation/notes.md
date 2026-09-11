# Photo reconstruction evaluation

Three user-supplied reference photographs inspected directly. Dimensions are estimates, not measured survey data. New room_002/run_001 created; room_001 unchanged.

- Reconstructed two beds, triple arched accent wall, central nightstand, closed burgundy curtain, walnut TV armoire with CRT, desk, AC, and illuminated circular ceiling tray with fan.
- Single Cycles/OIDN preview compared first. Reflected X to match curtain/AC handedness in photographs. Corrected coplanar arch infill artifacts before production render.
- Cotton uses crossed Wave bump; sheets have editable draped mesh. Walnut uses directional grain/color variation; brass and CRT screen have distinct reflectivity. Stone crack pattern is procedural, not the original wallpaper.
- Warm overhead lighting retained across static and animation views; official Blender 4.5.3, CPU, 24 samples with OpenImageDenoise. 960x720 static, 640x480 animation.
- Orbit at (2.4,3.15,1.6), facing -Y at frame zero, inside the open cross-aisle. Walkthrough moves X=1.05..3.75 at Y=3.14 without entering beds or desk/chair footprints.

Limitations: the entrance arch/corridor is simplified to a door on the rear wall; furniture dimensions, room depth, artwork, cloth wrinkles, and small accessories are approximate. Bags and guest belongings are omitted. Appearance is a reconstructed approximation, not photo-equivalent. GLB cannot preserve all Blender procedural shader detail; scene.blend is the appearance source of truth. Detection boxes project complete tagged geometry and do not account for occlusion.
