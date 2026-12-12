"""Build a self-contained Blender project using Python 3.11 and bpy."""

from pathlib import Path
import sys, os
import bpy as b

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
os.chdir(ROOT)
b.ops.wm.read_factory_settings(use_empty=True)
import stage
import garden_hall as hall
from lake import water

stage.settings()
stage.palette()
stage.light()
stage.camera()
hall.main()
hall.walk()
water()
if not os.getenv("BARE"):
    import terrain

    terrain.landscape()
print(
    "Built",
    len(b.data.objects),
    "objects",
    sum(len(d.polygons) for d in b.data.meshes),
    "unique polygons",
    flush=True,
)
stage.scene.frame_set(1)
# Camera preview when the .blend is opened interactively.
for screen in b.data.screens:
    for area in screen.areas:
        if area.type == "VIEW_3D":
            v = area.spaces.active
            v.region_3d.view_perspective = "CAMERA"
            v.region_3d.view_camera_zoom = 9
            v.overlay.show_overlays = False
            v.shading.color_type = "MATERIAL"
            v.shading.light = "STUDIO"
            v.clip_end = 750
stage.scene["source"] = "1744 album • view 08 • pictorial reconstruction, not a survey"
stage.scene["notes"] = (
    "Camera from V2. Cycles + OpenImageDenoise. Use 4.3 with OIDN. External sound mixed after rendering."
)
stage.scene["repository"] = (
    "https://github.com/zhanglunet/gpt-6-3-playground/tree/main/video/006-shangxia/v3"
)
b.context.preferences.filepaths.save_version = 0
b.ops.file.pack_all()
b.ops.wm.save_as_mainfile(
    filepath=str(ROOT / os.environ.get("FILE", "lake.blend")), compress=True
)
