import sys, importlib, time
sys.path.insert(0, r"D:/clawde-factory/town/engine")
import blocky as B
importlib.reload(B)
B.wipe()
t0 = time.time()
set_c = B.col("Set")
B.ground(set_c)
for i, x in enumerate(range(-30, 31, 10)):
    B.house(set_c, x, 23, 7, 6, 4.2 + (i % 3) * 0.8, ["#f2d27a", "#9fc6e8", "#f4a3a3", "#c7e3a6", "#f4f1ea", "#e8b98a", "#b9a6e0"][i % 7], ["#a8453a", "#4a5a7a", "#6a4a3a"][i % 3], face=-1)
    B.tree(set_c, x + 5, 19.5, 0.9)
for i, x in enumerate(range(-25, 26, 10)):
    B.house(set_c, x, 1, 7, 6, 4.6, ["#e8b98a", "#c7e3a6", "#9fc6e8", "#f2d27a", "#f4a3a3", "#f4f1ea"][i % 6], ["#4a5a7a", "#a8453a"][i % 2], face=1)
B.world_sky()
B.sun(az=150, el=48, strength=3.2)
B.render_setup(1080, 1920, 8)
cast = B.col("Cast")
a = B.character("Max", shirt="#e2453c", pants="#2f4f8a", skin="#f3c9a3", hair="#3a2a20", hair_style="cap", kid=True)
a["root"].location = (-0.8, 8.9, 0.02)
B.set_expr(a, "grin"); B.pose(a, arms=(20, -10), legs=(-15, 15), arms_out=(10, 70))
b = B.character("Ava", shirt="#f2cf4a", pants="#5d3a7a", skin="#b9805a", hair="#2a201a", hair_style="long", kid=True)
b["root"].location = (0.7, 9.3, 0.02); b["root"].rotation_euler[2] = -0.3
B.set_expr(b, "shock"); B.pose(b, arms=(0, 0), arms_out=(25, 25))
c = B.character("Mr Dale", shirt="#3f8a8a", pants="#3d3d44", skin="#e0a77f", hair="#7a7a7a", hair_style="hat")
c["root"].location = (2.2, 10.2, 0.02); c["root"].rotation_euler[2] = -0.5
B.set_expr(c, "worried"); B.pose(c, arms=(-5, 40))
B.camera((0.2, 6.0, 1.1), (0.3, 9.4, 1.15), lens=34)
import bpy
print([i.identifier for i in bpy.context.scene.view_settings.bl_rna.properties['look'].enum_items])
bpy.context.scene.render.filepath = r"D:/clawde-factory/town/out/look_01.jpg"
bpy.ops.render.render(write_still=True)
print("rendered in", round(time.time() - t0, 1), "s")
