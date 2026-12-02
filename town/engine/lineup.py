import sys, importlib, time
sys.path.insert(0, r"D:/clawde-factory/town/engine")
importlib.invalidate_caches()
import blocky as B
importlib.reload(B)
import bpy
B.wipe()
st = B.col("Set")
B.ground(st)
for i, x in enumerate(range(-20, 21, 10)):
    B.house(st, x, 23, 7, 6, 4.6, ["#f2d27a", "#9fc6e8", "#f4a3a3", "#c7e3a6", "#f4f1ea"][i % 5], ["#a8453a", "#4a5a7a"][i % 2], face=-1)
    B.tree(st, x + 5, 19.5, 0.9)
B.world_sky(); B.sun(az=200, el=50, strength=3.2); B.render_setup(1080, 1920, 8)
specs = [
 dict(name="Leo", shirt="#e2453c", pants="#2f4f8a", skin="#f3c9a3", hair="#3a2a20", hair_style="fringe", top="hoodie", kid=True, expr="grin"),
 dict(name="Ava", shirt="#f2cf4a", pants="#5d3a7a", skin="#b9805a", hair="#2a201a", hair_style="bun", top="jacket", accent="#e08ab0", kid=True, expr="happy"),
 dict(name="Mom", shirt="#7b5ac9", pants="#3b3f52", skin="#f3c9a3", hair="#8a5a3c", hair_style="long", top="dress", expr="smile"),
 dict(name="Teach", shirt="#3f8a8a", pants="#3d3d44", skin="#e0a77f", hair="#7a7a7a", hair_style="hat", top="sweater", accent="#f2cf4a", expr="worried"),
 dict(name="Kid2", shirt="#5d9a5a", pants="#3b3f52", skin="#8a5a3c", hair="#1d1a22", hair_style="curly", top="tee", accent="#f2cf4a", kid=True, expr="shock"),
 dict(name="Kid3", shirt="#3f6fb5", pants="#6b4a2a", skin="#ffd9b8", hair="#d9a441", hair_style="spiky", top="tee", accent="#e2453c", kid=True, expr="angry"),
]
for i, sp in enumerate(specs):
    e = sp.pop("expr")
    ch = B.character(**sp)
    ch["root"].location = (-2.25 + i * 0.9, 9.2 + (i % 2) * 0.5, 0.02)
    B.set_expr(ch, e)
    B.pose(ch, arms=(6, -6), arms_out=(6, 6))
B.camera((0.0, 3.6, 1.25), (0.0, 9.3, 1.0), 30)
bpy.context.scene.render.filepath = r"D:/clawde-factory/town/out/lineup.jpg"
t = time.time(); bpy.ops.render.render(write_still=True); print("render", round(time.time() - t, 1))
