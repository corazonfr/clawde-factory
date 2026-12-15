# Render a frame range of a story inside the open Blender. Called through town/tools/bl.py with a small header that
# sets STORY (path of the story's shots.py), FA, FB (frame range, inclusive), OUT (frames dir) and optionally PCT (resolution %). Skips frames already on
# disk, so it is restartable. Builds the scene first if the story's characters are missing.
import sys, os, time, importlib.util, bpy
spec = importlib.util.spec_from_file_location("story", STORY)
story = importlib.util.module_from_spec(spec)
spec.loader.exec_module(story)
if REBUILD or getattr(story, "MARKER", "Leo_torso") not in bpy.data.objects:
    story.build()
elif hasattr(story, "reconnect"):
    story.reconnect()  # the story re-finds its own cast and props
else:
    # reconnect the character handles to the existing objects (the build already ran in this Blender session)
    story.CH.clear()
    import blocky as B
    def handles(name):
        o = bpy.data.objects
        return {"root": o[name], "neck": o[f"{name}_neck"], "arms": [o[f"{name}_shoulderL"], o[f"{name}_shoulderR"]],
                "legs": [o[f"{name}_hipL"], o[f"{name}_hipR"]], "face": o[f"{name}_face"], "name": name,
                "skin": o[f"{name}_face"].data.materials[0].name.split("_")[-1]}
    for k, n in (("leo", "Leo"), ("ava", "Ava"), ("mom", "Mom"), ("teacher", "Teacher")):
        story.CH[k] = handles(n)
    for i in range(16):
        story.CH[f"f{i}"] = handles(f"Folk{i}")
    story.CH["brush"] = bpy.data.objects["Brush"]
os.makedirs(OUT, exist_ok=True)
sc = bpy.context.scene
sc.render.resolution_percentage = globals().get("PCT", 100)  # 67 -> 720x1280 drafts/finals, upscaled in assemble.sh
done, t0 = 0, time.time()
for f in range(FA, FB + 1):
    p = os.path.join(OUT, "f_%04d.jpg" % f)
    if os.path.exists(p) and os.path.getsize(p) > 20000:
        continue
    story.state(f)
    sc.render.filepath = p
    bpy.ops.render.render(write_still=True)
    done += 1
print(f"rendered {done} frames {FA}-{FB} in {time.time() - t0:.0f}s")
