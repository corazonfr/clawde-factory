# "In This Town: Every Time You Yawn, the Sun Goes Out" - scene build + per-frame state, timed to voice/words.json
# (Adam, true 1.35x pitched, 84.7 s). Run inside Blender (town/tools/bl.py): build() once, then state(f) before each frame.
# First person: the narrator is Leo. The sky sun (S.sun_face) follows the camera's direction and sleeps at night;
# is_night(n, t) decides day/night per shot, COUNT is the hour counter board in the garden.
import sys, math, importlib
sys.path.insert(0, r"D:/clawde-factory/town/engine")
importlib.invalidate_caches()
import blocky as B, sets as S
importlib.reload(B); importlib.reload(S)
import bpy
from mathutils import Vector

FPS = 24
END = 85.8
TOTAL = int(round(END * FPS))
MARKER = "Mia_torso"
CL1, CL2, CL3, CL4, CL5, CLS, CL6, CL7 = 2.42, 4.52, 23.65, 27.6, 29.28, 75.3, 80.2, 84.85   # the sun's clicks
SHOTS = [0.0, 1.25, 2.76, 4.4, 5.38, 6.55, 8.42, 9.96, 10.68, 12.92, 14.0, 15.0, 16.2, 17.1, 18.65, 20.0, 21.08, 22.85, 23.58, 24.9,
         26.8, 27.55, 28.5, 29.5, 30.7, 31.7, 33.1, 34.78, 35.6, 36.15, 37.1, 38.55, 39.76, 40.57, 41.02, 42.5, 44.6, 46.66, 48.15,
         49.48, 50.58, 52.35, 54.24, 55.38, 56.65, 58.1, 58.94, 61.4, 62.8, 64.15, 65.12, 66.35, 67.95, 69.0, 70.4, 71.15, 72.1, 72.8,
         73.45, 74.15, 75.12, 76.85, 77.9, 79.4, 80.5, 81.58, 83.08]
MAIL_T, MAYOR_T, MOM_T, DAD_T, TH = 62.98, 64.42, 65.35, 65.86, (66.5, 66.95, 67.42)
HITS = [(CL1, 0.4), (CL2, 0.3), (CL3, 0.6), (CL4, 0.4), (31.75, 0.5), (32.28, 0.6), (32.76, 0.9), (58.2, 0.7), (MAIL_T, 1.1), (MAYOR_T, 1.3), (MOM_T, 0.8),
        (DAD_T, 0.9), (TH[0], 0.7), (TH[1], 0.8), (TH[2], 0.9), (69.95, 0.9), (CLS, 0.6)]
def is_night(n, t):
    if n <= 2: return t >= CL1
    if n == 3: return False
    if n == 4: return t >= CL2
    if n == 5: return True
    if n <= 22: return n >= 19 and t >= CL3
    if n <= 61: return t < CLS
    if n <= 63: return False
    return (n == 64 and t >= CL6) or n in (65, 66) or t >= CL7
def count(t):
    for ts, c in ((44.7 + 1.1, 1000), (45.45, 900), (45.1, 700), (44.75, 500), (42.5, 300), (32.76, 100), (32.28, 50), (31.75, 10), (30.36, 4), (CL5, 3), (CL4, 2), (CL3, 1)):
        if t >= ts: return c
    return 0

def sm(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
def cl(x): return max(0.0, min(1.0, x))
def rnd(i, k=0): return (math.sin(i * 127.1 + k * 311.7) * 43758.5453) % 1.0

# ---------------- places ----------------
GAR, CLS_X = 400.0, 600.0
GX, GY = GAR, 6.0
LX, LY = 0.0, 16.0                    # town law sign on the street
JX, JY = 20.0, 15.6                   # the jail front
MX, MY = GX + 0.05, GY + 0.6          # Mia's high chair
TX, TY = GX - 2.0, GY + 2.0           # cake table

LEO = dict(shirt="#e2453c", pants="#2f4f8a", skin="#f3c9a3", hair="#3a2a20", hair_style="fringe", top="hoodie", kid=True)
CAST = {
    "leo": ("Leo", LEO, 0.78),
    "mia": ("Mia", dict(shirt="#f2cf4a", pants="#f2cf4a", skin="#f3c9a3", hair="#3a2a20", hair_style="bun", top="sweater", accent="#ffffff", sole="#f4f4f4"), 0.42),
    "dad": ("Dad", dict(shirt="#3f6fb5", pants="#3d3d44", skin="#f3c9a3", hair="#3a2a20", hair_style="fringe", top="jacket", accent="#f4f1ea"), 1.0),
    "mom": ("Mom", dict(shirt="#5dbf8a", pants="#3d3d44", skin="#f3c9a3", hair="#7a4a2a", hair_style="long", top="dress", accent="#f4f1ea"), 1.0),
    "mail": ("Mail", dict(shirt="#6fa8dc", pants="#2f3f6a", skin="#b9805a", hair="#1d1a22", hair_style="cap", top="jacket", accent="#2f4f9a"), 1.0),
    "mayor": ("Mayor", dict(shirt="#5a2f6a", pants="#3a2348", skin="#e0a77f", hair="#1d1a22", hair_style="hat", top="jacket", accent="#f2cf4a"), 1.0),
    "teach": ("Teach", dict(shirt="#c8643a", pants="#4a4d55", skin="#ffd9b8", hair="#b8642a", hair_style="bun", top="sweater", accent="#f4f1ea"), 1.0),
}
FOLKS = [("#5d9a5a", "#4a4d55", "#8a5a3c", "#1d1a22", "long", "tee"), ("#e8c45a", "#6b4a2a", "#e0a77f", "#3a2a20", "spiky", "hoodie"),
         ("#e08ab0", "#3b5b9a", "#f3c9a3", "#c9a441", "bun", "jacket"), ("#f08a2c", "#2f4f8a", "#b9805a", "#1d1a22", "spiky", "tee"),
         ("#9a6ad5", "#3d3d44", "#ffd9b8", "#7a4a2a", "curly", "sweater"), ("#3fb0c0", "#5d3a7a", "#8a5a3c", "#2a201a", "long", "dress")]
for i in range(6):
    sh, pa, sk, ha, hs, tp = FOLKS[i]
    CAST[f"f{i}"] = (f"Folk{i}", dict(shirt=sh, pants=pa, skin=sk, hair=ha, hair_style=hs, top=tp, accent=["#f4f1ea", "#f2cf4a", "#e2453c", "#3f9fd5"][i % 4]), 0.78 if i % 3 == 1 else 1.0)
BASE = {n: s for (n, kw, s) in CAST.values()}
NW = 16
MOVERS = ["Book", "BookL", "Crate", "Paper", "SunBall", "Stars", "Ice", "BCake", "Pin", "Buck0", "Buck1", "Buck2", "NightCap"] + [f"Z{k}" for k in range(8)] + [f"Wat{k}" for k in range(NW)]
GARC = [("mayor", -0.75, 2.5), ("mail", 2.75, 1.9), ("f0", -3.4, 2.6), ("f1", 0.75, 3.0), ("f2", 1.75, 3.0), ("f3", -1.9, 3.5), ("f4", 3.6, 3.0), ("f5", 2.6, 3.9), ("teach", 0.0, 4.0)]
def sign(name, text, loc, size=0.35, board=(3.0, 0.08, 0.8), bg="#f4f1ea", fg="#1d1a22", rot=0.0, coll=None):
    c = coll or B.col("Set")
    root = B.empty(name, loc, coll=c); root.rotation_euler[2] = rot
    B.block(f"{name}_board", board, (0, 0, 0), 0.03, B.mat(f"sign_{bg}", bg, 0.6), root, c)
    cu = bpy.data.curves.new(f"{name}_txt", "FONT")
    cu.body = text; cu.align_x = "CENTER"; cu.align_y = "CENTER"; cu.size = size; cu.extrude = 0.006
    o = bpy.data.objects.new(f"{name}_txt", cu); c.objects.link(o)
    o.parent = root; o.location = (0, -board[1] / 2 - 0.01, 0); o.rotation_euler = (math.radians(90), 0, 0)
    o.data.materials.append(B.mat(f"ink_{fg}", fg, 0.5))
    return root

# ---------------- build ----------------
CH, PROPS = {}, {}
def build():
    B.wipe()
    st = B.col("Set"); pr = B.col("Props"); o = bpy.data.objects
    pole = B.mat("metalGrey", "#8d949c", 0.25); wood = B.mat("wood", "#8a5a34", 0.6)
    # street
    B.ground(st)
    for i, x in enumerate(range(-40, 51, 10)):
        B.house(st, x, 23, 7, 6, 4.2 + (i % 3) * 0.8, ["#f2d27a", "#9fc6e8", "#f4a3a3", "#c7e3a6", "#e8b98a", "#9fc6e8", "#b9a6e0"][i % 7], ["#a8453a", "#4a5a7a", "#6a4a3a"][i % 3], face=-1)
    for x in range(-35, 46, 10): B.tree(st, float(x), 19.5, 0.9)
    for sx in (-1, 1): B.block(f"LawPole{sx}", (0.1, 0.1, 2.7), (LX + sx * 1.0, LY + 0.08, 1.35), 0.02, pole, coll=st)
    sign("LawTop", "TOWN LAW", (LX, LY, 2.72), size=0.34, board=(2.5, 0.07, 0.5), bg="#c8302c", fg="#ffffff", coll=st)
    sign("LawSign", "1 YAWN =\n1 HOUR OF NIGHT", (LX, LY, 2.02), size=0.27, board=(2.5, 0.07, 0.86), bg="#f4f1ea", fg="#1d1a22", coll=st)
    sign("LawTiny", "The sun wakes up\nwhen the town wakes up.", (LX, LY, 0.92), size=0.075, board=(1.1, 0.05, 0.26), bg="#fff6c8", fg="#1d1a22", coll=st)
    for k, x in enumerate((-13.0, -3.2, 6.6, 16.4, 23.6)): S.lamp_post(f"SLamp{k}", x, 15.4, energy=170)
    S.jail(JX, JY)
    sign("JailSign", "TOWN JAIL", (JX, JY - 0.3, 3.35), size=0.46, board=(2.9, 0.06, 0.62), bg="#3c3f48", fg="#ffffff", coll=st)
    sign("JailSign2", "MOST BORING BOOK IN TOWN", (JX, JY + 0.76, 0.52), size=0.075, board=(1.25, 0.04, 0.2), bg="#f2cf4a", fg="#1d1a22", coll=st)
    # garden party
    S.park(GAR); S.garden(GAR, GY)
    for sx in (-1, 1): B.block(f"BanPole{sx}", (0.1, 0.1, 3.3), (GX - 1.75 + sx * 1.45, GY + 4.6, 1.65), 0.02, wood, coll=st)
    sign("Banner", "LEO IS 10!", (GX - 1.75, GY + 4.55, 3.0), size=0.5, board=(2.95, 0.05, 0.72), bg="#f2cf4a", fg="#c8302c", coll=st)
    for k, cc in enumerate(("#e2453c", "#3f9fd5", "#9a6ad5")):
        bl = S.balloon(f"Bal{k}", cc); bl.location = (GX + (-3.3, -0.2, -3.15)[k], GY + 4.5, (2.6, 2.75, 2.2)[k])
    B.block("CntPole", (0.12, 0.12, 2.6), (GX + 1.75, GY + 4.6, 1.3), 0.02, pole, coll=st)
    sign("CntTop", "HOURS OF NIGHT", (GX + 1.75, GY + 4.5, 3.62), size=0.25, board=(2.5, 0.06, 0.4), bg="#2f3f6a", fg="#ffffff", coll=st)
    sign("Cnt", "0", (GX + 1.75, GY + 4.5, 2.92), size=0.92, board=(2.5, 0.06, 0.98), bg="#14162a", fg="#ffd23a", coll=st)
    dm = bpy.data.materials["ink_#ffd23a"].node_tree.nodes["Principled BSDF"]; dm.inputs["Emission Color"].default_value = (*B.srgb("#ffd23a"), 1); dm.inputs["Emission Strength"].default_value = 1.6
    S.show_table("CakeTable", TX, TY, 1.7, "#e2453c"); S.high_chair("HC", MX, MY)
    for k, x in enumerate((-4.1, 4.15)): S.lamp_post(f"GLamp{k}", GX + x, GY + 3.2, energy=170)
    # classroom: eleven cups
    S.classroom(CLS_X)
    for k in range(11):
        c = S.coffee(f"Cup{k}"); c.location = (CLS_X - 3.12 + (k % 6) * 0.28 + 0.14 * (k // 6), 1.78 + 0.27 * (k // 6), 0.86); c.rotation_euler[2] = k * 0.7
    o["class_apple"].hide_render = True
    # moving props
    S.sun_face("SunBall"); S.stars("Stars"); S.book("Book"); S.book("BookL"); S.ice_block("Ice", (0.86, 0.8, 0.98)); S.big_cake("BCake")
    for k in range(3): S.bucket(f"Buck{k}")
    B.block("Crate", (0.7, 0.6, 0.45), (0, -500, -60), 0.03, wood, coll=pr)
    sign("Paper", "TOWN LAW\n~~~~~~\n~~~~", (0, -500, -60), size=0.07, board=(0.36, 0.015, 0.4), bg="#f4f1ea", fg="#1d1a22", coll=pr)
    for k in range(8):
        cu = bpy.data.curves.new(f"Z{k}", "FONT"); cu.body = "Z"; cu.align_x = cu.align_y = "CENTER"; cu.size = 0.5; cu.extrude = 0.03
        z = o.get(f"Z{k}") or bpy.data.objects.new(f"Z{k}", cu); pr.objects.link(z); cu.materials.append(B.mat("zGlow", "#cfe4ff", 0.5, emit=1.2))
    for k in range(NW): B.block(f"Wat{k}", (0.09, 0.09, 0.17), (0, -500, -60), 0.03, B.mat("waterBlue", "#7cc8f4", 0.1), coll=pr)
    nc = B.empty("NightCap", (0, -500, -60), coll=pr); cm = B.mat("capBlue", "#4a7fd0", 0.8)
    B.block("NC0", (0.54, 0.5, 0.12), (0, 0, 0.0), 0.05, B.mat("trim_#ffffff", "#ffffff", 0.5), nc, pr); B.block("NC1", (0.48, 0.44, 0.2), (0, 0, 0.13), 0.07, cm, nc, pr)
    b = B.block("NC2", (0.34, 0.26, 0.2), (0.13, 0, 0.27), 0.07, cm, nc, pr); b.rotation_euler[1] = 0.6; B.block("NC3", (0.15, 0.15, 0.15), (0.31, 0, 0.2), 0.06, B.mat("trim_#ffffff", "#ffffff", 0.5), nc, pr)
    B.world_sky(); B.sun(az=30, el=48, strength=2.9); B.render_setup(1080, 1920, 8)
    K = bpy.data.lights.new("KeyN", "AREA"); K.energy = 0; K.size = 2.5; K.color = B.srgb("#b9ccff"); ko = bpy.data.objects.new("KeyN", K); pr.objects.link(ko)
    for k, (n, kw, s) in CAST.items(): B.character(n, **kw)
    cc = B.col("Cast"); o["Mia_neck"].scale = (1.45,) * 3
    S.clothespin("Pin"); o["Pin"].parent = o["Mail_neck"]
    B.block("MailBag", (0.4, 0.2, 0.36), (0.36, -0.1, 0.86), 0.04, B.mat("bagTan", "#b5814a", 0.8), o["Mail"], cc)
    B.block("MailStrap", (0.07, 0.35, 0.95), (0.06, 0, 1.15), 0.01, B.mat("bagTan", "#b5814a", 0.8), o["Mail"], cc).rotation_euler[1] = -0.55
    for k, (x, z) in enumerate(((0.0, 0.225), (-0.14, 0.17), (0.14, 0.17))):
        B.block(f"MiaCold{k}", (0.07 if k == 0 else 0.09, 0.02, 0.05), (x, -0.22, z), 0.012, B.mat("coldBlue", "#7fb8f0", 0.6), o["Mia_neck"], cc)
    reconnect()

def reconnect():
    o = bpy.data.objects
    CH.clear(); PROPS.clear()
    for k, (n, kw, s) in CAST.items():
        CH[k] = {"root": o[n], "neck": o[f"{n}_neck"], "arms": [o[f"{n}_shoulderL"], o[f"{n}_shoulderR"]],
                 "legs": [o[f"{n}_hipL"], o[f"{n}_hipR"]], "face": o[f"{n}_face"], "name": n, "skin": kw["skin"]}
    for n in MOVERS: PROPS[n] = o[n]

def hide_all():
    o = bpy.data.objects
    for ch in CH.values():
        ch["root"].location = (0, -500, -50); ch["root"].rotation_euler = (0, 0, 0); ch["seated"] = False; ch["target"] = None
        expr(ch, "smile"); pose(ch)
    for p in PROPS.values():
        p.location = (0, -500, -60); p.rotation_euler = (0, 0, 0); p.scale = (1, 1, 1)
    o["JailBars"].rotation_euler = (0, 0, 0); o["MailBag"].hide_render = False
    for k in range(3): o[f"MiaCold{k}"].hide_render = True
    chair(False)
def chair(on):
    for ob in bpy.data.objects:
        if ob.name.startswith("HC_"): ob.hide_render = not on

# ---------------- day, night, frost ----------------
DAY = dict(hor="#cfe8ff", top="#4a90e2", s=1.35, sun=2.9, sunc="#fff4e2", exp=-0.35)
NIGHT = dict(hor="#3a4c96", top="#101a48", s=1.15, sun=1.25, sunc="#a9bcff", exp=0.28)
def bsdf(m): return bpy.data.materials[m].node_tree.nodes["Principled BSDF"]
def mixc(a, b, k): return tuple(p + (q - p) * k for p, q in zip(B.srgb(a), B.srgb(b)))
def set_world(night, frost=0.0, flash=0.0):
    a = NIGHT if night else DAY; o = bpy.data.objects; nt = bpy.context.scene.world.node_tree
    rp = next(n for n in nt.nodes if n.type == "VALTORGB"); bg = next(n for n in nt.nodes if n.type == "BACKGROUND")
    rp.color_ramp.elements[0].color = (*B.srgb(a["hor"]), 1); rp.color_ramp.elements[1].color = (*B.srgb(a["top"]), 1)
    bg.inputs["Strength"].default_value = a["s"]; o["Sun"].data.energy = a["sun"]; o["Sun"].data.color = B.srgb(a["sunc"])
    bpy.context.scene.view_settings.exposure = a["exp"] + flash
    b = bsdf("sunBody"); c = B.srgb("#4a5490" if night else "#ffd23a")
    b.inputs["Base Color"].default_value = (*c, 1); b.inputs["Emission Color"].default_value = (*c, 1); b.inputs["Emission Strength"].default_value = 0.55 if night else 0.75
    o["SunBall_face"].data.materials[0] = B.face_mat("sleep" if night else "grin", "sun")
    for l in o:
        if l.name.endswith("_light") and l.name[1:5] == "Lamp": l.data.energy = 170 if night else 0
    bsdf("lampGlow").inputs["Emission Strength"].default_value = 4.0 if night else 0.2
    w = bsdf("window"); w.inputs["Emission Color"].default_value = (*B.srgb("#ffcf7a"), 1); w.inputs["Emission Strength"].default_value = 1.1 if night else 0.0
    g = bsdf("glassSky"); g.inputs["Emission Color"].default_value = (*B.srgb("#1a2350" if night else "#9fd2f5"), 1)
    bsdf("grass").inputs["Base Color"].default_value = (*mixc("#6cbf4f", "#c2d6de", 0.7 * frost), 1)
    bsdf("leaf").inputs["Base Color"].default_value = (*mixc("#3f9a3c", "#c3dde6", 0.6 * frost), 1)
def frost(n, t): return 0.0 if n < 29 or n > 60 else (sm((t - 35.6) / 2.5) if n < 38 else 1.0)
def flowers(k):
    """k = 0 open, 1 closed and drooping"""
    for ob in bpy.data.objects:
        if ob.name.startswith("gar_fl"): ob.scale = (1 - 0.6 * k, 1 - 0.6 * k, 1 + 0.15 * k); ob.rotation_euler = (0.9 * k, 0, 0)

# ---------------- this story's moves ----------------
def yawn(ch, t, k, seed=0, e0="smile"):
    """k 0 -> 1 -> 0: head back, a big stretch, mouth wide open"""
    k = cl(k); w = math.sin(t * 13 + seed) * 4 * k
    pose(ch, arms=(20 * k, 20 * k), arms_out=(6 + 128 * k + w, 6 + 112 * k - w), head=(-16 * k, 5 * k)); expr(ch, "yawn" if k > 0.25 else e0)
def yk(t, a, b, r=0.3): return min(sm((t - a) / r), sm((b - t) / r))
def fall(ch, x, y, t, tl, d=1, e0="yawn", wob=0.4):
    """tips over sideways (d = +1 / -1) and lands asleep at tl"""
    s = BASE[ch["name"]]; u = cl((t - (tl - 0.36)) / 0.36); k = u * u
    if t > tl: k = 1 - 0.07 * math.exp(-(t - tl) * 9) * abs(math.sin((t - tl) * 18))
    place(ch, x, y, 0.5 * s * k, rz=0); ch["seated"] = True
    ch["root"].rotation_euler = (0, math.radians(86 * k * d + (0 if u > 0 else math.sin(t * 6) * 6 * wob)), 0)
    br = math.sin(t * 2.4 + x) * 2
    pose(ch, arms=(20 * (1 - k) + br, 10 + br), arms_out=(4, 4), head=(6 * (1 - k), 0), legs=(0, 12 * k)); expr(ch, e0 if u <= 0 else "sleep")
def zzz(x, y, z, t, i=0, n=2, s=1.0):
    for k in range(n):
        u = ((t * 0.55 + k / n + i * 0.37) % 1.0); p = PROPS[f"Z{(i * 2 + k) % 8}"]
        p.location = (x + 0.16 * math.sin(u * 6 + i) + 0.2 * u, y, z + 0.75 * u * s); p.scale = ((0.35 + 0.6 * u) * s,) * 3; p.rotation_euler = (math.radians(90), 0.25 * math.sin(u * 5), 0)
def to_face(ch, up, inn):
    """both hands in front of the face: up = degrees above level, inn = degrees toward the middle"""
    for a, s in zip(ch["arms"], (-1, 1)): a.rotation_euler = (math.radians(-90 - up), 0, math.radians(s * inn))
def shiver(ch, t, k=1.0): ch["root"].location.x += 0.012 * k * math.sin(t * 70 + ch["root"].location.y)
def hug_self(ch, t): pose(ch, arms=(78, 78), arms_out=(-40, -40), head=(8, math.sin(t * 3) * 4))
def mia(t, e="smile", k=0.0, arms=(35, 35), head=(0, 0), cold=False):
    chair(True); M = CH["mia"]; sit(M, MX, MY, rz=0, seat=0.75); pose(M, arms=arms, arms_out=(8 + 70 * k, 8 + 70 * k), head=(head[0] - 14 * k, head[1])); legs_sit(M); expr(M, e)
    for j in range(3): bpy.data.objects[f"MiaCold{j}"].hide_render = not cold
    if cold: shiver(M, t, 0.6)
    return M
def pin(on=True, fly=0.0):
    p = PROPS["Pin"]
    if on: p.location = (0, -0.215 - 1.6 * fly, 0.152 + 2.2 * fly - 4 * fly * fly); p.rotation_euler = (0.3 + fly * 12, fly * 5, 0.5); p.scale = (1.35,) * 3
def cake(t, ice=False):
    PROPS["BCake"].location = (TX, TY, 0.79); PROPS["BCake"].scale = (0.46,) * 3
    if ice: PROPS["Ice"].location = (TX, TY, 0.79)
def party(t, mode="idle", e="smile", skip=(), mianow=True):
    """the garden guests behind the family"""
    for i, (k, dx, dy) in enumerate(GARC):
        if k in skip: continue
        ch = CH[k]; place(ch, GX + dx, GY + dy, face=(GX + dx * 0.6, GY - 5, 1))
        if mode == "cheer": cheer(ch, t, i, e)
        elif mode == "yawn": yawn(ch, t, 0.5 + 0.7 * math.sin(t * 2.6 + i * 1.3), i, e)
        elif mode == "shiver": hug_self(ch, t); expr(ch, e); shiver(ch, t)
        elif mode == "dance": dance(ch, t, i)
        elif mode == "jump": ch["root"].location.z = 0.4 * abs(math.sin(t * 8 + i)); cheer(ch, t, i, "shock" if i % 2 else "grin")
        else: idle(ch, t, i); expr(ch, e)
    cake(t)
def family(t, e="smile", leo=True):
    for k, x, y in (("mom", 0.95, 1.0), ("dad", 1.8, 0.6)) + ((("leo", -0.85, 0.3),) if leo else ()):
        place(CH[k], GX + x, GY + y, face=(GX + x * 0.7, GY - 5, 1)); idle(CH[k], t, x); expr(CH[k], e)
def asleep(t, skip=()):
    """the whole town snoring on the lawn"""
    for i, (k, x, y, d) in enumerate((("mail", -3.0, 0.3, 1), ("mayor", 1.2, -0.2, 1), ("mom", 1.0, 1.5, 1), ("dad", -2.4, 1.1, 1), ("f0", -0.9, 2.1, -1), ("f1", -0.2, -0.7, -1), ("f2", 3.3, 1.0, 1), ("f3", 2.0, 2.4, 1), ("f4", -3.2, 2.5, 1), ("f5", 3.6, 2.3, -1), ("teach", 0.2, 3.0, 1))):
        if k not in skip: fall(CH[k], GX + x, GY + y, t, -9, d)
def read_book(ch, t, e="neutral", droop=0.0):
    """Leo holds the open book in front of his chest, title toward the audience"""
    pose(ch, arms=(50 - 10 * droop, 50 - 10 * droop), arms_out=(-14, -14), head=(10 + 16 * droop, 5 * math.sin(t * 1.7))); expr(ch, e); ch["target"] = None
    h = (hand(ch, "L") + hand(ch, "R")) / 2; rz = ch["root"].rotation_euler[2]
    PROPS["BookL"].location = h + Vector((0.1 * math.sin(rz), -0.1 * math.cos(rz), 0.02 - 0.05 * droop)); PROPS["BookL"].rotation_euler = (-0.18, 0, rz); PROPS["BookL"].scale = (0.92,) * 3
def sky(pos, look, night, az=9.0, el=24.0):
    """anchor the sun and the stars to the shot's camera"""
    d = Vector(look) - Vector(pos); a = math.atan2(d.x, d.y); b = a + math.radians(az); e = math.radians(el)
    PROPS["SunBall"].location = Vector(pos) + Vector((math.sin(b) * math.cos(e), math.cos(b) * math.cos(e), math.sin(e))) * 62; PROPS["SunBall"].rotation_euler = (math.radians(-8), 0, -b)
    if night: PROPS["Stars"].location = pos; PROPS["Stars"].rotation_euler = (0, 0, -a)
def expr(ch, e):
    ch["e"] = e; B.set_expr(ch, e)

# ---------------- poses ----------------
def pose(ch, arms=(0, 0), legs=(0, 0), head=(0, 0), arms_out=(0, 0)):
    B.pose(ch, arms, legs, head, (-arms_out[0], -arms_out[1]))

def place(ch, x, y, z=0.0, face=None, rz=None):
    r = ch["root"]; r.location = (x, y, z)
    r.scale = (BASE[ch["name"]],) * 3
    ch["target"] = face
    if rz is not None:
        r.rotation_euler = (0, 0, rz); return
    d = Vector(face) - Vector((x, y, z)) if face is not None else None
    r.rotation_euler = (0, 0, math.atan2(d.x, -d.y) if d is not None and d.length > 1e-6 else 0)

def cheat_to_camera(k=0.65):
    cp = bpy.context.scene.camera.location
    for ch in CH.values():
        if ch["root"].location.z < -10 or ch.get("target") is None or ch.get("seated"): continue
        r = ch["root"]; dc = cp - r.location
        ac = math.atan2(dc.x, -dc.y)
        dd = (r.rotation_euler[2] - ac + math.pi) % (2 * math.pi) - math.pi
        r.rotation_euler[2] = ac + dd * (1 - k)
        ch["neck"].rotation_euler[2] += dd * (1 - k) * -0.4

# ---------------- motion helpers ----------------
def talk(ch, t, amt=1.0, seed=0):
    a = math.sin(t * 7 + seed) * 12 * amt
    pose(ch, arms=(8 + a, -4 - a * 0.6), head=(math.sin(t * 5.3 + seed) * 4 * amt, math.sin(t * 2.1 + seed) * 6 * amt), arms_out=(8, 8))
def idle(ch, t, seed=0):
    a = math.sin(t * 1.6 + seed)
    pose(ch, arms=(a * 3, -a * 3), head=(0, math.sin(t * 0.9 + seed) * 4), arms_out=(4, 4))
def walk(ch, t, speed=1.0, amp=28):
    p = math.sin(t * 8 * speed)
    pose(ch, arms=(-amp * p, amp * p), legs=(amp * p, -amp * p))
def cheer(ch, t, seed=0, e="grin"):
    a = math.sin(t * 9 + seed) * 12
    pose(ch, arms_out=(150 + a, 150 - a), head=(-6, 0)); expr(ch, e)
def laugh(ch, t, seed=0, e="grin", big=1.0):
    b = math.sin(t * 16 + seed)
    pose(ch, arms=(40, 40), arms_out=(-14, -14), head=(-12 * big + 6 * b * big, math.sin(t * 3 + seed) * 5)); expr(ch, e)
def sulk(ch, t, seed=0, e="sad"):
    """arms crossed, head down"""
    pose(ch, arms=(75, 75), arms_out=(-38, -38), head=(10, math.sin(t * 0.8 + seed) * 3)); expr(ch, e)
def funny(ch, t, seed=0):
    w = math.sin(t * 14 + seed) * 18
    pose(ch, arms=(150 + w, 150 - w), arms_out=(-25, -25), head=(math.sin(t * 9) * 10, math.sin(t * 7) * 18)); expr(ch, "shock")
def dance(ch, t, seed=0):
    a = math.sin(t * 10 + seed) * 35
    pose(ch, arms_out=(90 + a, 90 - a), legs=(a * 0.5, -a * 0.5), head=(math.sin(t * 5 + seed) * 10, a * 0.4)); expr(ch, "grin")
def sit(ch, x, y, face=None, rz=None, seat=0.48):
    s = BASE[ch["name"]]
    place(ch, x, y, seat - 0.78 * s + 0.06 * s, face=face, rz=rz); ch["seated"] = True
    for o in ch["legs"]: o.rotation_euler = (math.radians(-85), 0, 0)
def legs_sit(ch):
    for o in ch["legs"]: o.rotation_euler = (math.radians(-85), 0, 0)

def hc(ch):
    r = ch["root"]
    return Vector(r.location) + r.rotation_euler.to_matrix() @ Vector((0, 0, r.scale.z * 1.72))
def hand(ch, side="R"):
    bpy.context.view_layer.update()
    return bpy.data.objects[f"{ch['name']}_hand{side}"].matrix_world.translation.copy()
def hold(prop, ch, side="R", off=(0, 0, 0)):
    ch["target"] = None
    p = PROPS[prop]; p.location = hand(ch, side) + Vector(off)

# ---------------- camera ----------------
def shake(t):
    for ts, a in HITS:
        u = t - ts
        if 0 <= u < 0.4:
            q = 0.04 * a * math.exp(-u * 9)
            return Vector((q * math.sin(u * 95), 0, q * math.cos(u * 80)))
    return Vector((0, 0, 0))
def cam(pos, look, lens, t, t0, push=0.04):
    k = 1 - push * sm((t - t0) / 3.0)
    p, l = Vector(pos), Vector(look); s = shake(t)
    B.camera(tuple(l + (p - l) * k + s), tuple(l + s), lens)
def cam_head(ch, dist, side, lens, t, t0, push=0.06, dz=0.0, lz=-0.1):
    h = hc(ch) + Vector((0, 0, lz)); rz = ch["root"].rotation_euler[2] + math.radians(side)
    cam(tuple(h + Vector((math.sin(rz), -math.cos(rz), 0)) * dist + Vector((0, 0, dz))), tuple(h), lens, t, t0, push)
def shot_of(t):
    i = 0
    while i + 1 < len(SHOTS) and t >= SHOTS[i + 1]: i += 1
    return i + 1, SHOTS[i]


def shout(ch, t, seed=0):
    a = math.sin(t * 8 + seed) * 5
    pose(ch, arms=(112 + a, 112 + a), arms_out=(-4, -4), head=(-12 + a, math.sin(t * 3 + seed) * 6)); expr(ch, "shock" if math.sin(t * 11 + seed * 2) > -0.5 else "grin")
# ---------------- frame state ----------------
_cam0 = cam
def cam(pos, look, lens, t, t0, push=0.04, az=9.0, el=24.0):
    sky(pos, look, _NOW[0], az, el); _cam0(pos, look, lens, t, t0, push)
_NOW = [False]
CLICKS = (CL1, CL2, CL3, CL4, CL5, CLS, CL6, CL7)
_last = [None]
def state(f):
    t = f / FPS; n, t0 = shot_of(t); night = is_night(n, t); _NOW[0] = night
    fr = frost(n, t); key = (night, fr, t)
    set_world(night, fr, 0.0 if not (0 <= t - CLS < 0.35) else 0.5 * (1 - (t - CLS) / 0.35))
    flowers(0 if n < 30 or n > 60 else (sm((t - 36.3) / 0.45) if n == 30 else 1))
    c = str(count(t) if n <= 60 else (0 if n <= 63 else 8)); cu = bpy.data.objects["Cnt_txt"].data
    if cu.body != c: cu.body = c
    _state(f); cheat_to_camera()
    k = bpy.data.objects["KeyN"]; cm = bpy.context.scene.camera; R = cm.matrix_basis.to_3x3() if False else cm.rotation_euler.to_matrix()
    k.location = cm.location + R @ Vector((0.9, 1.3, 0.2)); k.rotation_euler = cm.rotation_euler
    k.data.energy = min(260, max(20, 7.5 * FOC[0] ** 2)) if night else 0
FOC = [4.0]
def street_folk(t, rows, e="smile"):
    for i, (k, x, y) in enumerate(rows): place(CH[k], x, y, 0.02, face=(x * 0.8, 4, 1)); idle(CH[k], t, i); expr(CH[k], e)

def _state(f):
    t = f / FPS; n, t0 = shot_of(t); hide_all(); C = CH; L, M, D, Mo, Ma, My = C["leo"], C["mia"], C["dad"], C["mom"], C["mail"], C["mayor"]
    FOC[0] = 4.5
    if n == 1:    # In this town, every time you yawn...
        A = C["f3"]; place(A, 0.0, 12.0, 0.02, face=(0, 4, 1)); yawn(A, t, sm((t - 0.15) / 0.5)); FOC[0] = 3
        cam((0.2, 8.6, 1.5), (0, 12.0, 1.62), 28, t, t0, 0.14, az=11)
    elif n == 2:  # ...the sun goes out.
        A = C["f3"]; place(A, -0.7, 12.0, 0.02, face=(-0.5, 4, 1)); yawn(A, t, 1 - sm((t - 2.3) / 0.25), 0, "shock")
        cam((0.2, 6.0, 1.3), (0.2, 12.0, 2.5), 25, t, t0, 0.05, az=5, el=25)
    elif n == 3:  # one yawn makes one hour of night
        place(C["f1"], LX + 1.0, LY - 1.3, 0.02, face=(LX, LY, 2)); idle(C["f1"], t); expr(C["f1"], "neutral")
        cam((LX + 0.3, LY - 5.0, 1.7), (LX, LY, 2.0), 27, t, t0, 0.1)
    elif n == 4:  # Click! Pitch dark.
        e = "smile" if t < CL2 else "shock"; street_folk(t, (("f0", -1.3, 12.4), ("f4", 0.0, 12.0), ("f1", 1.15, 11.7)), e)
        if t > CL2 + 0.1:
            for k in ("f0", "f4", "f1"): pose(C[k], arms_out=(45, 45))
        cam((0.3, 6.4, 1.4), (0, 12, 2.0), 25, t, t0, 0.05, az=6)
    elif n == 5:  # And yawns are catching (one, two, three)
        for i, (k, x) in enumerate((("f0", -1.25), ("f4", 0.0), ("f1", 1.2))):
            place(C[k], x, 12.0, 0.02, face=(x * 0.5, 4, 1)); yawn(C[k], t, yk(t, 5.4 + 0.3 * i, 6.6 + 0.2 * i, 0.22), i, "worried")
        cam((0.1, 6.9, 1.6), (0, 12, 1.5), 26, t, t0, 0.06)
    elif n == 6:  # So nobody here yawns. Ever. (hands clamped over mouths)
        for i, (k, x, y) in enumerate((("f2", -1.2, 12.4), ("f5", 0.05, 12.0), ("f1", 1.2, 11.8), ("f3", 2.1, 13.2), ("f0", -2.2, 13.4))):
            place(C[k], x, y, 0.02, face=(x * 0.5, 4, 1)); pose(C[k], head=(2, 5 * math.sin(t * 4 + i * 1.7))); to_face(C[k], 17, 44); expr(C[k], "shock" if i % 2 else "worried")
        cam((0.2, 6.8, 1.7), (0.1, 12, 1.45), 26, t, t0, 0.1)
    elif n in (7, 8):  # The teacher drinks eleven cups of coffee. / Before breakfast.
        T = C["teach"]; x = CLS_X - 2.4; place(T, x, 2.75, rz=0); j = 0.015 * math.sin(t * 75) * (1 if n == 8 else 0.5); T["root"].location.x += j
        pose(T, arms=(85 + 25 * math.sin(t * 9), 60), arms_out=(-8, 6), head=(-6 - 8 * math.sin(t * 9), 0)); expr(T, "shock" if n == 8 else "grin")
        c = bpy.data.objects["Cup10"]; h = hand(T, "L"); c.location = h + Vector((0, -0.16, 0.0)); T["target"] = None
        if n == 7: cam((x + 0.35, -1.7, 1.75), (x, 2.4, 1.35), 27, t, t0, 0.08)
        else: cam_head(T, 1.75, 6, 30, t, t0, 0.12, lz=-0.16)
    elif n == 9:  # The mailman keeps his mouth shut with a clothespin.
        place(Ma, 0.6, 12.2, 0.02, face=(0.4, 4, 1)); pose(Ma, arms_out=(5, 128 + 14 * math.sin(t * 9)), head=(0, 6 * math.sin(t * 3))); expr(Ma, "neutral"); pin()
        cam((1.05 if t < 11.9 else 0.95, 9.0 if t < 11.9 else 10.55, 1.75), (0.6, 12.2, 1.6 if t < 11.9 else 1.66), 28, t, t0 if t < 11.9 else 11.9, 0.1)
    elif n in (10, 11):  # And the most boring book in town? It's in jail.
        PROPS["Book"].location = (JX, JY + 0.95, 1.34)
        if n == 10:
            place(C["f1"], JX - 1.9, JY - 1.4, 0.1, face=(JX, JY, 1.5)); idle(C["f1"], t); expr(C["f1"], "worried")
            cam((JX + 0.4, JY - 6.4, 1.7), (JX, JY, 2.15), 26, t, t0, 0.08)
        else: cam((JX + 0.54, JY - 2.0, 1.5), (JX + 0.03, JY + 0.9, 1.12), 28, t, t0, 0.04)
    elif n == 12:  # But my baby sister, Mia?
        mia(t, "happy", arms=(45 + 30 * math.sin(t * 12), 45 - 30 * math.sin(t * 12)))
        place(L, MX - 0.85, MY - 0.1, face=(MX, GY - 4, 1)); pose(L, arms=(0, 0), arms_out=(70, 5), head=(0, 10)); expr(L, "grin")
        cam((GX - 0.1, GY - 3.2, 1.35), (MX - 0.35, MY, 1.15), 28, t, t0, 0.07)
    elif n == 13:  # Mia is one.
        mia(t, "grin", head=(0, 8 * math.sin(t * 8)), arms=(30, 30)); cam((MX + 0.15, MY - 1.75, 1.3), (MX, MY, 1.18), 30, t, t0, 0.12); FOC[0] = 2
    elif n == 14:  # Babies can't read laws. (she chews it)
        mia(t, "smile" if math.sin(t * 14) > 0 else "neutral", arms=(88, 88), head=(8, 4 * math.sin(t * 9))); M["seated"] = True
        for a in M["arms"]: a.rotation_euler[1] *= -2.2
        PROPS["Paper"].location = (MX, MY - 0.42, 0.98 + 0.015 * math.sin(t * 14)); PROPS["Paper"].rotation_euler = (-0.25, math.pi + 0.12, 0); PROPS["Paper"].scale = (0.75,) * 3
        cam((MX - 0.25, MY - 1.9, 1.35), (MX, MY, 1.15), 29, t, t0, 0.08)
    elif n == 15:  # Then, on my tenth birthday
        party(t, "cheer", "grin"); family(t, "grin"); cheer(L, t, 2); mia(t, "happy"); cam((GX + 0.2, GY - 6.2, 1.7), (GX, GY + 1.5, 1.9), 24, t, t0, 0.07, az=2, el=27)
    elif n == 16:  # at twelve o'clock noon (the sun right overhead)
        place(L, TX + 0.95, TY - 0.8, face=(TX, 0, 1)); pose(L, arms=(0, 165), arms_out=(5, 12), head=(-10, 0)); expr(L, "grin"); cake(t)
        cam((TX + 0.6, TY - 4.6, 0.9), (TX + 0.5, TY, 2.1), 25, t, t0, 0.06, az=3, el=33)
    elif n == 17:  # Mia opened her tiny little mouth
        k = sm((t - 21.5) / 1.2); mia(t, "neutral" if k < 0.4 else "yawn", 0.4 * k); cam((MX + 0.1, MY - 1.9, 1.25), (MX, MY, 1.18), 30, t, t0, 0.2)
    elif n == 18:  # Aaaah.
        mia(t, "yawn", 1.0); cam((MX - 0.05, MY - 1.25, 1.2), (MX, MY - 0.1, 1.2), 30, t, t0, 0.15)
    elif n == 19:  # Click! Night.
        e = "grin" if t < CL3 else "shock"; party(t, "idle", e); family(t, e); mia(t, "yawn" if t < 24.1 else "smile", 0.6 if t < 24.1 else 0)
        cam((GX + 0.2, GY - 6.4, 1.6), (GX, GY + 1.5, 2.1), 24, t, t0, 0.04, az=2, el=27)
    elif n in (20, 21):  # "One hour," said Dad. "No problem." / Then Dad yawned.
        place(D, GX + 1.8, GY + 0.6, face=(GX + 1.5, GY - 5, 1)); party(t, "idle", "worried", skip=("f5",))
        if n == 20: pose(D, arms=(0, 115 if t < 26.1 else 30), arms_out=(6, 8 if t < 26.1 else 45), head=(0, 5 * math.sin(t * 5))); expr(D, "smile" if t < 26.1 else "grin")
        else: yawn(D, t, sm((t - 26.82) / 0.35))
        cam((GX + 2.0, GY - 2.5 + (0.4 if n == 21 else 0), 1.65), (GX + 1.8, GY + 0.6, 1.6), 28, t, t0, 0.08); FOC[0] = 3
    elif n == 22:  # Click! Two hours.
        party(t, "idle", "shock", skip=("f5", "f4")); cam((GX + 1.7, GY - 0.6, 2.2), (GX + 1.75, GY + 4.5, 2.85), 27, t, t0, 0.1, az=-9, el=34)
    elif n == 23:  # Mom yawned. Three.
        place(Mo, GX + 0.95, GY + 1.0, face=(GX + 0.8, GY - 5, 1)); yawn(Mo, t, yk(t, 28.5, 30.2)); party(t, "idle", "worried", skip=("f1", "f2")); mia(t)
        cam((GX + 0.75, GY - 2.4, 1.65), (GX + 0.95, GY + 1.0, 1.62), 28, t, t0, 0.08); FOC[0] = 3.3
    elif n == 24:  # The mailman. Four. (the clothespin shoots off)
        place(Ma, GX + 2.75, GY + 1.9, face=(GX + 2.4, GY - 5, 1)); u = t - 29.95; yawn(Ma, t, sm((t - 29.75) / 0.3), 0, "worried"); pin(u < 0.7, cl(u / 0.5) if u > 0 else 0)
        cam((GX + 2.4, GY - 1.2, 1.7), (GX + 2.75, GY + 1.9, 1.65), 28, t, t0, 0.08); FOC[0] = 3
    elif n == 25:  # Then the whole street.
        for i in range(6): place(C[f"f{i}"], -2.6 + i * 1.15, 12.0 + 0.5 * (i % 2), 0.02, face=(-2 + i, 4, 1)); yawn(C[f"f{i}"], t, sm((t - 30.75 - 0.1 * i) / 0.25), i, "worried")
        cam((-2.9 + 1.4 * (t - t0), 6.6, 1.7), (-1.1 + 1.4 * (t - t0), 12.0, 1.7), 25, t, t0, 0.0)
    elif n == 26:  # Ten! Fifty! A hundred!
        party(t, "yawn", "worried", skip=("f5",)); cam((GX + 1.5, GY - 1.6, 1.9), (GX + 1.75, GY + 4.5, 2.65), 27, t, t0, 0.2, az=-9, el=34)
    elif n in (27, 28):  # "Nobody yawn!" yelled the mayor. And then he yawned.
        PROPS["Crate"].location = (GX - 0.5, GY + 0.9, 0.22); place(My, GX - 0.5, GY + 0.9, 0.45, face=(GX - 0.4, GY - 5, 1)); party(t, "idle", "worried", skip=("mayor", "teach", "f1"))
        if n == 27: shout(My, t); expr(My, "shock" if math.sin(t * 14) > -0.4 else "angry")
        else: yawn(My, t, sm((t - 34.85) / 0.35))
        cam((GX - 0.3, GY - 2.5, 1.7), (GX - 0.5, GY + 0.9, 2.0 if n == 27 else 2.08), 27 if n == 27 else 31, t, t0, 0.08); FOC[0] = 3.3
    elif n == 29:  # It got cold.
        party(t, "shiver", "worried"); family(t, "worried"); [(hug_self(C[k], t), shiver(C[k], t)) for k in ("leo", "mom", "dad")]
        mia(t, "worried"); cam((GX + 0.1, GY - 4.6, 1.5), (GX, GY + 1, 1.5), 25, t, t0, 0.06)
    elif n == 30:  # The flowers closed.
        cam((GX - 2.0, GY + 3.1, 0.95), (GX - 2.15, GY + 5.4, 0.45), 28, t, t0, 0.1); FOC[0] = 2.6
    elif n == 31:  # My birthday cake froze solid.
        cake(t, t > 37.75); place(L, TX + 1.0, TY - 0.2, face=(TX, TY - 2, 1)); u = t - 38.0
        pose(L, arms=(70, 95 + (12 * math.sin(t * 30) if t > 38 else 0)), arms_out=(5, 22), head=(8, 0)); expr(L, "worried" if t < 37.75 else "shock")
        cam((TX + 0.5, TY - 3.3, 1.5), (TX + 0.42, TY, 1.2), 27, t, t0, 0.1); FOC[0] = 3
    elif n == 32:  # So everybody tried to stay awake (holding their eyes open)
        for i, (k, x) in enumerate((("f2", -0.95), ("mail", 0.1), ("f4", 1.15))):
            place(C[k], GX + x, GY + 0.6, face=(GX + x * 0.5, GY - 5, 1)); pose(C[k], head=(math.sin(t * 10 + i) * 2, 0)); to_face(C[k], 27, 19); expr(C[k], "shock"); shiver(C[k], t)
        cam((GX + 0.2, GY - 3.6, 1.7), (GX + 0.1, GY + 0.6, 1.55), 27, t, t0, 0.1)
    elif n == 33:  # They jumped.
        party(t, "jump"); family(t, "grin")
        for i, k in enumerate(("leo", "mom", "dad")): cheer(C[k], t, i); C[k]["root"].location.z = 0.45 * abs(math.sin(t * 8 + i * 1.2))
        cam((GX + 0.3, GY - 5.6, 1.1), (GX, GY + 1, 1.5), 25, t, t0, 0.04)
    elif n == 34:  # They danced.
        party(t, "dance"); family(t)
        for i, k in enumerate(("leo", "mom", "dad")): dance(C[k], t, i)
        cam((GX - 0.5, GY - 4.4, 1.5), (GX + 0.1, GY + 1, 1.4), 25, t, t0, 0.04)
    elif n == 35:  # They poured cold water on their heads.
        for i, (k, x) in enumerate((("dad", -1.2), ("f1", 0.0), ("f5", 1.2))):
            u = cl((t - 41.35 - 0.12 * i) / 0.25); ch = C[k]; place(ch, GX + x, GY + 0.6, face=(GX + x * 0.6, GY - 5, 1)); pose(ch, arms=(172, 172), arms_out=(-12, -12), head=(6 * u, 0)); expr(ch, "neutral" if u < 0.5 else "shock"); ch["target"] = None
            z = BASE[ch["name"]] * 2.35; PROPS[f"Buck{i}"].location = (GX + x, GY + 0.62, z + 0.12); PROPS[f"Buck{i}"].rotation_euler = (math.radians(150) * u, 0, 0)
            if u > 0.4:
                shiver(ch, t)
                for j in range(5):
                    v = (t * 2.6 + j / 5 + i * 0.3) % 1.0; PROPS[f"Wat{i * 5 + j}"].location = (GX + x + 0.2 * math.sin(j * 2.4), GY + 0.22 - 0.1 * v, z * (1 - v * v))
        cam((GX + 0.2, GY - 4.2, 1.6), (GX, GY + 0.6, 1.6), 26, t, t0, 0.06)
    elif n == 36:  # But the more tired they got, the more they yawned.
        party(t, "yawn", "sad"); family(t, "sad")
        for i, k in enumerate(("leo", "mom", "dad")): yawn(C[k], t, 0.5 + 0.7 * math.sin(t * 3.1 + i * 1.9), i, "sad")
        mia(t, "worried", cold=True); cam((GX + 0.4, GY - 5.2, 1.7), (GX + 0.1, GY + 1, 1.6), 25, t, t0, 0.08)
    elif n == 37:  # A thousand hours of night.
        party(t, "yawn", "sad", skip=("f5",)); family(t, "sad"); mia(t, "worried"); cam((GX + 0.5, GY - 3.6, 1.9), (GX + 1.1, GY + 4.5, 2.6), 25, t, t0, -0.15, az=-6, el=31)
    elif n in (38, 39):  # Then Mia grabbed my finger. Her little hand was freezing.
        mia(t, "sad", arms=(20, 88), head=(0, 12), cold=True); M["arms"][1].rotation_euler[1] = math.radians(35)
        place(L, MX - 0.74, MY - 0.22, rz=math.radians(38)); pose(L, arms=(64, 0), arms_out=(-8, 5), head=(10, 14)); expr(L, "smile" if n == 38 and t < 47.1 else "worried")
        if n == 38: cam((MX - 0.25, MY - 2.5, 1.35), (MX - 0.35, MY - 0.1, 1.15), 29, t, t0, 0.1)
        else: cam((MX - 0.35, MY - 1.55, 1.3), (MX - 0.1, MY - 0.15, 1.12), 29, t, t0, 0.1)
        FOC[0] = 2.2
    elif n == 40:  # I ran to the town law.
        x = LX + 4.4 - 3.4 * (t - t0); place(L, x, LY - 1.5, 0.05 * abs(math.sin(t * 15)), face=(x - 4, LY - 1.6, 1)); walk(L, t, 1.9, 45); expr(L, "worried")
        cam((LX + 1.0, LY - 6.2, 1.6), (LX + 1.0, LY, 1.75), 25, t, t0, 0.04)
    elif n == 41:  # And at the very bottom, in tiny letters
        place(L, LX + 1.3, LY - 0.65, 0.1, rz=math.radians(-22)); pose(L, arms_out=(5, 52), head=(16, -20)); expr(L, "neutral" if t < 51.6 else "shock")
        cam((LX + 0.5, LY - 3.4, 1.0), (LX + 0.4, LY, 0.85), 28, t, t0, 0.1); FOC[0] = 2.8
    elif n == 42:  # "The sun wakes up when the town wakes up."
        cam((LX + 0.06, LY - 1.45, 0.8), (LX, LY, 0.66), 30, t, t0, 0.12); FOC[0] = 1.5
    elif n in (43, 44):  # Wait. We can't wake up. / Nobody ever went to sleep!
        place(L, LX + 0.2, LY - 3.2, 0.02, face=(LX + 0.2, 0, 1))
        if n == 43: pose(L, arms=(0, 125), arms_out=(5, -25), head=(4, 8 * math.sin(t * 3))); expr(L, "neutral")
        else: pose(L, arms=(150, 150), arms_out=(8, 8), head=(-6, 0)); expr(L, "shock" if t < 55.95 else "grin")
        cam_head(L, 1.3 if n == 43 else 1.15, 8 if n == 43 else -6, 30, t, t0, 0.14, lz=-0.08); FOC[0] = 1.7
    elif n == 45:  # So I ran to the jail.
        x = JX - 4.6 + 3.1 * (t - t0); place(L, x, JY - 1.6, 0.05 * abs(math.sin(t * 15)), face=(x + 4, JY - 1.7, 1)); walk(L, t, 1.9, 45); expr(L, "angry"); PROPS["Book"].location = (JX, JY + 0.95, 1.34)
        cam((JX - 0.6, JY - 6.6, 1.6), (JX - 0.4, JY, 2.0), 25, t, t0, 0.05)
    elif n == 46:  # And I broke out the book.
        u = cl((t - 58.15) / 0.22); bpy.data.objects["JailBars"].rotation_euler = (0, 0, -math.radians(112) * u)
        place(L, JX + 0.1, JY - 1.0, 0.1, rz=0); pose(L, arms=(165, 165), arms_out=(-6, -6), head=(-8, 0)); expr(L, "grin")
        h = (hand(L, "L") + hand(L, "R")) / 2; PROPS["Book"].location = h + Vector((0, -0.05, 0.3)); PROPS["Book"].rotation_euler = (0, 0.1 * math.sin(t * 12), 0)
        cam((JX + 0.3, JY - 4.6, 1.2), (JX + 0.1, JY - 0.8, 1.6), 27, t, t0, 0.1); FOC[0] = 3.5
    elif n == 47:  # I climbed on a chair, and I read it to the whole town.
        u = sm((t - 59.15) / 0.35); PROPS["Crate"].location = (GX, GY + 2.9, 0.22)
        place(L, GX, GY + 2.9, 0.45 * u + 0.25 * math.sin(math.pi * u), rz=0); read_book(L, t, "grin")
        for i, (k, x, y) in enumerate((("mail", -1.7, 0.2), ("mayor", 1.75, 0.3), ("mom", -0.85, -0.5), ("dad", 1.0, -0.6), ("f1", 0.1, -0.2), ("f0", -2.7, 1.0), ("f4", 2.8, 1.1))):
            place(C[k], GX + x, GY + y, rz=math.radians(180) + 0.25 * x * 0.5); idle(C[k], t, i)
        cam((GX + 0.2, GY - 5.4, 2.7), (GX, GY + 2.4, 1.45), 26, t, t0, 0.1, az=5, el=20)
    elif n in (48, 53, 54):  # "Chapter one. Gravel." / Then the book got heavy. And then... me.
        PROPS["Crate"].location = (GX, GY + 2.9, 0.22)
        if n == 54 and t > 69.5:
            fall(L, GX, GY + 2.9 - 0.75, t, 69.95, 1); L["root"].location.z += 0.45 * (1 - cl((t - 69.6) / 0.35)); PROPS["BookL"].location = (GX - 0.3, GY + 1.75, 0.12); PROPS["BookL"].rotation_euler = (math.radians(-84), 0, 0.3)
        else:
            place(L, GX, GY + 2.9 - (0.75 * sm((t - 69.1) / 0.4) if n == 54 else 0), 0.45, rz=0); dr = 0 if n == 48 else sm((t - 68.2) / 0.8) if n == 53 else 1
            read_book(L, t, "neutral" if n == 48 else ("worried" if t < 68.6 else "yawn" if t < 69.5 else "sleep"), dr); L["root"].rotation_euler[1] = 0.1 * dr * math.sin(t * 3)
        if n == 48: cam((GX + 0.15, GY + 0.75, 1.85), (GX, GY + 2.9, 1.58), 28, t, t0, 0.12); FOC[0] = 2.2
        elif n == 53: cam((GX - 0.2, GY + 0.65, 1.8), (GX, GY + 2.9, 1.56), 28, t, t0, 0.1); FOC[0] = 2.3
        else: cam((GX + 0.4, GY - 1.7, 1.6), (GX + 0.25, GY + 2.2, 1.05), 27, t, t0, 0.06)
    elif n == 49:  # Thud! The mailman.
        fall(Ma, GX - 0.6, GY + 0.6, t, MAIL_T, 1); 
        if t < 62.9: pin(False)
        fall(C["f2"], GX + 1.9, GY + 1.7, t, 99, 1, "sad"); fall(C["f0"], GX - 1.9, GY + 1.9, t, 99, 1, "worried")
        if t > 63.1: zzz(GX + 0.9, GY + 0.5, 0.7, t, 0)
        cam((GX + 0.3, GY - 3.5, 1.5), (GX + 0.2, GY + 0.6, 0.9), 26, t, t0, 0.06)
    elif n == 50:  # Thud! The mayor.
        fall(My, GX + 0.9, GY + 0.4, t, MAYOR_T, -1); fall(Ma, GX - 0.9, GY + 1.7, t, 0, 1); fall(C["f4"], GX + 2.2, GY + 1.9, t, 99, 1, "sad")
        if t > 64.5: zzz(GX - 0.5, GY + 0.3, 0.7, t, 1)
        cam((GX - 0.1, GY - 3.6, 1.4), (GX + 0.1, GY + 0.5, 0.88), 26, t, t0, 0.06)
    elif n == 51:  # Mom. Dad.
        fall(Mo, GX - 1.55, GY + 1.2, t, MOM_T, 1); fall(D, GX + 1.6, GY + 0.1, t, DAD_T, -1)
        if t > 65.5: zzz(GX + 0.1, GY + 1.1, 0.8, t, 2)
        cam((GX + 0.1, GY - 4.3, 1.5), (GX, GY + 0.6, 1.0), 25, t, t0, 0.05)
    elif n == 52:  # Thud, thud, thud!
        for i, (k, x, y, d) in enumerate((("f1", -1.4, -0.1, -1), ("f3", 0.1, 0.7, 1), ("f5", 2.0, 0.1, 1), ("f4", -2.2, 1.9, -1), ("teach", 1.7, 2.0, -1))): fall(C[k], GX + x, GY + y, t, TH[i] if i < 3 else TH[i - 3] + 0.2, d)
        cam((GX + 0.2, GY - 5.0, 1.8), (GX, GY + 0.6, 1.0), 25, t, t0, 0.05)
    elif n == 55:  # Silence.
        asleep(t); fall(L, GX + 0.0, GY + 2.15, t, 0, 1)
        for i, (x, y) in enumerate(((-2.0, 0.3), (1.9, -0.2), (-1.6, 2.1), (2.6, 2.4))): zzz(GX + x, GY + y, 0.8, t, i, 2)
        cam((GX + 0.2, GY - 5.2, 3.9), (GX, GY + 1.4, 0.7), 25, t, t0, 0.06, az=4, el=9)
    elif n in (56, 57):  # Then Mia opened one eye. And she giggled.
        if n == 56: mia(t, "sleep" if t < 71.62 else "wink", head=(8 if t < 71.6 else 0, 6), arms=(25, 25))
        else: mia(t, "grin" if math.sin(t * 22) > -0.3 else "happy", head=(-8 + 6 * math.sin(t * 22), 0), arms=(60, 60))
        cam((MX + 0.12, MY - 1.6, 1.3), (MX, MY, 1.17), 30, t, t0, 0.1); FOC[0] = 2
    elif n in (58, 59):  # Dad woke up. Mom woke up.
        ch, x, ts = (D, 0.2, 73.0) if n == 58 else (Mo, -0.2, 73.62); u = sm((t - ts) / 0.22)
        if u <= 0: fall(ch, GX + x - 1.0, GY + 0.4, t, 0, 1)
        else:
            place(ch, GX + x - 1.0 * (1 - u), GY + 0.4, 0.5 * (1 - u) + 0.3 * math.sin(math.pi * cl((t - ts) / 0.4)), rz=0); ch["seated"] = True; ch["root"].rotation_euler[1] = math.radians(86 * (1 - u)); pose(ch, arms_out=(60, 60)); expr(ch, "shock")
        fall(C["f3"], GX - 1.6, GY + 2.2, t, 0, 1)
        cam((GX + 0.2, GY - 3.4, 1.5), (GX + 0.1, GY + 0.4, 1.2), 26, t, t0, 0.05)
    elif n == 60:  # Everybody woke up!
        for i, (k, x, y) in enumerate((("mail", -1.5, 0.4), ("mayor", 1.4, 0.2), ("f0", -0.6, 1.5), ("f1", 0.05, 0.1), ("f2", 2.4, 1.5), ("f3", 0.8, 2.0), ("f4", -2.4, 1.7))):
            u = sm((t - 74.3 - 0.06 * i) / 0.25)
            if u <= 0: fall(C[k], GX + x - 0.4, GY + y, t, 0, 1)
            else: place(C[k], GX + x, GY + y, 0.35 * abs(math.sin(math.pi * cl((t - 74.3 - 0.06 * i) / 0.45))), face=(GX + x * 0.6, GY - 5, 1)); cheer(C[k], t, i, "shock" if i % 2 else "grin")
        cam((GX + 0.2, GY - 5.0, 1.5), (GX, GY + 0.8, 1.3), 25, t, t0, 0.05)
    elif n == 61:  # And click! The sun came back on.
        e = "shock" if t < CLS else "grin"; party(t, "idle" if t < CLS else "cheer", e); family(t, e); mia(t, "happy")
        if t >= CLS: [cheer(C[k], t, i) for i, k in enumerate(("leo", "mom", "dad"))]
        cam((GX + 0.2, GY - 6.4, 1.6), (GX, GY + 1.5, 2.3), 24, t, t0, 0.05, az=2, el=27)
    elif n == 62:  # I finally got my cake. (it is still in its ice)
        cake(t, True); place(L, TX + 0.95, TY - 0.45, face=(TX, TY - 4, 1)); pose(L, arms=(95, 95), arms_out=(-4, 20), head=(0, 6 * math.sin(t * 5))); expr(L, "grin")
        cam((TX + 0.6, TY - 3.5, 1.5), (TX + 0.42, TY, 1.3), 27, t, t0, 0.1)
    elif n in (63, 64):  # Now every night, the whole town yawns together. On purpose.
        party(t, "idle", "smile"); family(t, "smile"); mia(t); k = sm((t - 78.95) / 0.4)
        for i, ch in enumerate(list(C.values())):
            if ch is not M: yawn(ch, t, k * (0.95 + 0.05 * math.sin(i)), i)
        if k > 0: mia(t, "yawn", k)
        if n == 63: cam((GX + 0.2, GY - 6.0, 1.6), (GX, GY + 1.5, 1.9), 24, t, t0, 0.06, az=2, el=27)
        else: cam((GX - 0.3, GY - 3.6, 1.5), (GX - 0.1, GY + 1.2, 1.9), 24, t, t0, 0.06, az=3, el=29)
    elif n == 65:  # And I read them the gravel book.
        place(L, GX, GY + 1.0, 0.02, rz=0); read_book(L, t, "happy"); nc = PROPS["NightCap"]; nk = L["neck"].matrix_world
        bpy.context.view_layer.update(); nc.location = L["neck"].matrix_world @ Vector((0, 0.01, 0.56)); nc.rotation_euler = (math.radians(8), 0, 0); nc.scale = (0.8,) * 3
        cam((GX + 0.15, GY - 1.3, 1.5), (GX, GY + 1.0, 1.15), 28, t, t0, 0.1); FOC[0] = 2.4
    elif n == 66:  # Nobody has ever heard chapter two.
        asleep(t); mia(t, "sleep", head=(10, 8)); PROPS["Crate"].location = (GX + 0.1, GY + 2.2, 0.22)
        fall(L, GX - 0.15, GY + 2.15, t, 0, 1); L["root"].location.z += 0.42; PROPS["BookL"].location = (GX - 0.25, GY - 1.6, 0.14); PROPS["BookL"].rotation_euler = (math.radians(-62), 0, 0.2)
        for i, (x, y) in enumerate(((-2.0, 0.3), (1.9, -0.2), (-1.6, 2.1), (2.6, 2.4))): zzz(GX + x, GY + y, 0.8, t, i, 2)
        cam((GX + 0.3, GY - 6.0, 2.9), (GX, GY + 1.4, 1.1), 25, t, t0, 0.12, az=4, el=17)
    else:  # Hey. Did you just yawn?
        place(L, 0.1, 12.0, 0.02, face=(0.1, 4, 1)); late = t >= CL7; k = sm((t - 83.55) / 0.25)
        pose(L, arms=(0, 88 * k if not late else 120), arms_out=(5, -4 if not late else -30), head=(2 + 6 * k, 8 * math.sin(t * 2))); expr(L, "neutral" if t < 83.5 else ("smile" if not late else "shock"))
        cam((0.25, 9.6, 1.45), (0.1, 12.0, 1.42), 27, t, t0, 0.12, az=10, el=26); FOC[0] = 2.2
