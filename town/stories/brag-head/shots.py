# "In This Town: Every Time You Brag, Your Head Gets Bigger" - scene build + per-frame state, timed to voice/words.json
# (Adam, 1.35x pitched). Run inside Blender (via town/tools/bl.py): build() once, then state(f) before each frame render.
import sys, math, importlib
sys.path.insert(0, r"D:/clawde-factory/town/engine")
importlib.invalidate_caches()
import blocky as B, sets as S
importlib.reload(B); importlib.reload(S)
import bpy
import numpy as np
from mathutils import Vector, Euler

FPS = 30
END = 58.2
# word cues (s), from voice/words.json
W = dict(brag=0.88, bigger=1.54, pop1=8.2, cap=9.8, pop2=14.03, pop3=21.13, stuck=22.06, out=24.44, blocked=28.1, said=30.32, pop4=31.89, tipped=32.26, sandwiches=34.68, splat=36.24, red=38.68, sorry=39.3, hiss=41.63, cooking=45.0, awesome=46.3, normal=49.0, night=49.87, thanks=53.7, pop5=56.98)
SHOTS = [0.0, 1.05, 1.79, 3.33, 4.49, 6.82, 8.15, 9.75, 11.21, 13.0, 13.98, 15.67, 17.24, 18.51, 21.08, 23.32, 24.85, 26.45, 28.51, 29.97, 31.84, 32.61, 33.41, 34.91, 37.13, 37.95, 39.53, 41.58, 42.95, 45.4, 46.93, 49.82, 51.57, 52.73, 56.25, 56.93]
TOTAL = int(round(END * FPS))
MARKER = "Max_torso"

def sm(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)

def boing(u):
    if u <= 0: return 0.0
    if u >= 1: return 1.0
    return 1 - math.exp(-6 * u) * math.cos(10 * u)

def grow(t, ta, dur, s0, s1):
    return s0 + (s1 - s0) * boing((t - ta) / dur)

def ramp(t, a, b, s0, s1):
    return s0 + (s1 - s0) * sm((t - a) / (b - a))

def keys(t, ks):
    """piecewise-linear keyframes [(t, v)]"""
    if t <= ks[0][0]: return ks[0][1]
    for (a, x), (b, y) in zip(ks, ks[1:]):
        if t <= b: return x + (y - x) * (t - a) / (b - a)
    return ks[-1][1]

lin = B.srgb

# ---------------- build ----------------
CH, PROPS = {}, {}
NAMES = {"max": "Max", "mom": "Mom", "lopez": "Lopez", "lily": "Lily", "brag": "Brag"}
NFOLK = 12
KIDS = {"Max", "Lily"} | {f"Folk{i}" for i in range(NFOLK) if i % 3 == 0}
SCHOOL, PARK, KIT, BED = 300.0, 600.0, 800.0, 1000.0
NBLOB, NHISS = 18, 10
SAND = [(PARK - 1.2, 8.5), (PARK - 0.4, 8.2), (PARK + 0.4, 8.5), (PARK - 0.9, 7.8), (PARK + 0.2, 7.8)]
CAKE = (PARK - 1.2, 5.0)

def sharpen_face(ex, skin, n=1024):
    """the painted faces are 256 px: redraw them at 1024 px with crisp edges, for heads the size of houses"""
    img = B.face_image(ex, skin)
    w = img.size[0]
    if w >= n: return
    a = np.empty(w * w * 4, dtype=np.float32); img.pixels.foreach_get(a); a = a.reshape(w, w, 4)
    k = n // w
    c = (np.arange(n) + 0.5) / k - 0.5
    i0 = np.clip(np.floor(c).astype(int), 0, w - 1); i1 = np.clip(i0 + 1, 0, w - 1)
    fr = np.clip(c - i0, 0, 1).astype(np.float32)
    u = a[i0] * (1 - fr)[:, None, None] + a[i1] * fr[:, None, None]
    u = u[:, i0] * (1 - fr)[None, :, None] + u[:, i1] * fr[None, :, None]
    ker = np.array([1, 4, 6, 4, 1], dtype=np.float32) / 16   # smooth the stair-steps, then re-threshold
    for _ in range(6):
        for ax in (0, 1):
            u = sum(np.roll(u, s, axis=ax) * kk for s, kk in zip(range(-2, 3), ker))
    al = np.clip((u[..., 3] - 0.5) * 5 + 0.5, 0, 1)
    rgb = u[..., :3] / np.maximum(u[..., 3:4], 1e-3)
    out = np.dstack([np.clip(rgb, 0, 1), al]).astype(np.float32)
    img.scale(n, n); img.pixels.foreach_set(out.ravel()); img.update(); img.pack()

def build():
    B.wipe()
    st = B.col("Set"); pr = B.col("Props")
    B.ground(st)
    for i, x in enumerate(range(-40, 51, 10)):
        B.house(st, x, 23, 7, 6, 4.2 + (i % 3) * 0.8, ["#f2d27a", "#9fc6e8", "#f4a3a3", "#c7e3a6", "#f4f1ea", "#e8b98a", "#b9a6e0"][i % 7], ["#a8453a", "#4a5a7a", "#6a4a3a"][i % 3], face=-1)
    for i, x in enumerate(range(-35, 46, 10)):
        B.house(st, x, 1, 7, 6, 4.6, ["#e8b98a", "#c7e3a6", "#9fc6e8", "#f2d27a", "#f4a3a3", "#f4f1ea"][i % 6], ["#4a5a7a", "#a8453a"][i % 2], face=1)
    for x in range(-35, 46, 10):
        B.tree(st, float(x), 19.5, 0.9)
    S.classroom(SCHOOL); S.kitchen(KIT); S.park(PARK); S.bedroom(BED)
    for n in list(bpy.data.objects):
        if n.name.startswith(("Kite", "kite", "bed_can", "bed_shoe")):
            n.hide_render = True
    # the classroom's fourth wall, for shots that look back at the class
    B.block("class_front", (9, 0.2, 3.3), (SCHOOL, -4.3, 1.65), 0, B.mat("wall_#f4e7c8", "#f4e7c8", 0.8), coll=st)
    for k, (dx, cc) in enumerate(((-2.4, "#e2453c"), (-0.8, "#f2cf4a"), (0.8, "#3f9fd5"), (2.4, "#5dbf8a"))):
        B.block(f"class_art{k}", (1.0, 0.04, 0.8), (SCHOOL + dx, -4.17, 2.1), 0.02, B.mat(f"art{k}", cc, 0.7), coll=st)
    for k in range(9):  # chalk strokes on the board (no words)
        B.block(f"class_chalk{k}", (0.3 + 0.2 * (k % 3), 0.02, 0.05), (SCHOOL - 1.5 + 1.4 * (k % 3), 3.29, 2.2 - 0.4 * (k // 3)), 0.0, B.mat("chalkWhite", "#f4f4ee", 0.9), coll=st)
    # more park: trees behind the camera side, a sandwich blanket
    for (x, y, s) in ((-8, -14, 1.2), (-3, -17, 1.0), (2.5, -15, 1.1), (7, -13, 1.2), (12, -16, 1.0), (-13, -12, 1.0)):
        B.tree(st, PARK + x, float(y), s)
    B.block("sand_blanket", (2.6, 1.8, 0.02), (PARK - 0.4, 8.2, 0.02), 0.01, B.mat("blanket1", "#3f9fd5", 0.85), coll=st)
    for j in range(3):
        B.block(f"sand_stripe{j}", (2.6, 0.16, 0.025), (PARK - 0.4, 7.65 + j * 0.55, 0.025), 0, B.mat("trim_#ffffff", "#ffffff", 0.5), coll=st)
    B.world_sky(); B.sun(az=200, el=50, strength=3.2); B.render_setup(1080, 1920, 8)
    B.character("Max", shirt="#e2453c", pants="#2f4f8a", skin="#f3c9a3", hair="#5a3620", hair_style="fringe", top="tee", accent="#f2cf4a", kid=True)
    B.character("Mom", shirt="#4a9a8a", pants="#3d3d44", skin="#f3c9a3", hair="#5a3620", hair_style="long", top="sweater", accent="#f4f1ea")
    B.character("Lopez", shirt="#5a7ab5", pants="#2a2d33", skin="#e0a77f", hair="#2a201a", hair_style="curly", top="jacket", accent="#f2cf4a")
    B.character("Lily", shirt="#9a6ad5", pants="#3f6fb5", skin="#8a5a3c", hair="#1d1a22", hair_style="bun", top="dress", accent="#f2cf4a", kid=True)
    B.character("Brag", shirt="#f08a2c", pants="#3b5b9a", skin="#b9805a", hair="#2a201a", hair_style="spiky", top="jacket", accent="#f4f1ea")
    folks = [("#c25a3a", "#3b3f52", "#ffd9b8", "#d9a441", "long", "tee"), ("#5d9a5a", "#4a4d55", "#8a5a3c", "#1d1a22", "curly", "tee"),
             ("#3f6fb5", "#6b4a2a", "#e0a77f", "#3a2a20", "cap", "hoodie"), ("#e08ab0", "#3b5b9a", "#f3c9a3", "#c9a441", "bun", "jacket"),
             ("#f08a2c", "#2f4f8a", "#b9805a", "#1d1a22", "spiky", "tee"), ("#8a5a3c", "#3d3d44", "#ffd9b8", "#7a4a2a", "fringe", "sweater"),
             ("#e8c45a", "#5d3a7a", "#8a5a3c", "#2a201a", "long", "dress"), ("#4a9a8a", "#2a2d33", "#f3c9a3", "#5a3b2a", "fringe", "jacket")]
    for i in range(NFOLK):
        sh, pa, sk, ha, hs, tp = folks[i % 8]
        B.character(f"Folk{i}", shirt=sh, pants=pa, skin=sk, hair=ha, hair_style=hs, top=tp, kid=(i % 3 == 0),
                    accent=["#f4f1ea", "#f2cf4a", "#e2453c", "#3f9fd5"][i % 4])
    for e in B.EXPRS:
        for sk in ("#f3c9a3", "#b9805a"):
            sharpen_face(e, sk)
    nk = bpy.data.objects["Max_neck"]
    S.cap_prop("MaxCap"); bpy.data.objects["MaxCap"].parent = nk
    for sx in (-1, 1):   # red cheeks, and birthday-cake icing on the face
        B.block(f"MaxCheek{sx}", (0.085, 0.012, 0.05), (sx * 0.155, -0.212, 0.155), 0.005, B.mat("cheek", "#f2705f", 0.7), nk, pr)
    for k, (x, z, w, h) in enumerate(((0.13, 0.44, 0.13, 0.08), (-0.15, 0.06, 0.08, 0.07), (-0.07, 0.47, 0.1, 0.06), (0.02, 0.035, 0.06, 0.05))):
        B.block(f"MaxIcing{k}", (w, 0.035, h), (x, -0.215 if z < 0.3 else -0.25, z), 0.015, B.mat("icing", "#f4a3c4", 0.4), nk, pr, segs=4)
    for k, (x, y) in enumerate(SAND):
        S.sandwich(f"Sand{k}", x, y, 0.03)
    S.small_kite("LilyKite")
    B.block("KiteString", (0.012, 0.012, 1.0), (0, -500, -60), 0, B.mat("trim_#ffffff", "#ffffff", 0.5), coll=pr)
    S.bowl_prop("MomBowl"); bpy.data.objects["MomBowl"].parent = bpy.data.objects["Mom_shoulderL"]
    bpy.data.objects["MomBowl"].location = (0, 0, -0.7)
    for k in range(NBLOB):
        B.block(f"Blob{k}", (0.16, 0.16, 0.14), (0, -500, -60), 0.06, B.mat("icing", "#f4a3c4", 0.4) if k % 3 else B.mat("sponge", "#f4d9a6", 0.6), coll=pr)
    for k in range(NHISS):
        B.block(f"Hiss{k}", (0.5, 0.5, 0.45), (0, -500, -60), 0.2, B.mat("puff", "#ffffff", 0.9, emit=0.35), coll=pr, segs=4).visible_shadow = False
    B.block("SunBall", (2.8, 2.8, 2.8), (0, -500, -60), 1.2, B.mat("sunBall", "#ffe066", 0.5, emit=3.0), coll=pr, segs=5).visible_shadow = False
    S.cat("Cat", 0, -500, 0.0, 1.0)
    for k in (3, 4):   # five pancakes
        B.block(f"kit_pancake{k}", (0.24, 0.24, 0.03), (KIT + 0.3, 0.85, 0.83 + k * 0.032), 0.012, B.mat("pancake", "#d9a35a", 0.6), coll=st)
    bpy.data.objects["kit_butter"].location.z += 0.064
    B.block("BedCover", (1.75, 1.9, 0.36), (BED - 1.8, 1.05, 0.93), 0.09, B.mat("blanket", "#e2453c", 0.85), coll=st)
    reconnect()

def reconnect():
    o = bpy.data.objects
    def handles(name):
        return {"root": o[name], "neck": o[f"{name}_neck"], "arms": [o[f"{name}_shoulderL"], o[f"{name}_shoulderR"]],
                "legs": [o[f"{name}_hipL"], o[f"{name}_hipR"]], "face": o[f"{name}_face"], "name": name,
                "skin": o[f"{name}_face"].data.materials[0].name.split("_")[-1]}
    CH.clear()
    for k, n in NAMES.items(): CH[k] = handles(n)
    for i in range(NFOLK): CH[f"f{i}"] = handles(f"Folk{i}")
    PROPS.clear()
    for n in ["MaxCap", "LilyKite", "KiteString", "MomBowl", "SunBall", "Cat", "Sun", "Cake", "cake_mush"] + [f"Sand{k}" for k in range(len(SAND))] \
            + [f"Blob{k}" for k in range(NBLOB)] + [f"Hiss{k}" for k in range(NHISS)] + [f"MaxIcing{k}" for k in range(4)] + ["MaxCheek-1", "MaxCheek1"]:
        PROPS[n] = o[n]

# ---------------- world ----------------
DAY = dict(hor="#cfe8ff", top="#4a90e2", s=1.35, sun=3.2, sunc="#fff4e2", exp=-0.35)
SHADE = dict(hor="#6f86b0", top="#2c4a86", s=1.05, sun=0.8, sunc="#b9ccff", exp=0.0)
NIGHT = dict(hor="#28305e", top="#070a1e", s=0.55, sun=0.25, sunc="#9fb4ff", exp=0.05)

def set_world(a, b=None, k=0.0):
    b = b or a
    mix = lambda x, y: x + (y - x) * k
    mc = lambda x, y: tuple(mix(p, q) for p, q in zip(lin(x), lin(y)))
    nt = bpy.context.scene.world.node_tree
    rp = next(n for n in nt.nodes if n.type == "VALTORGB")
    bg = next(n for n in nt.nodes if n.type == "BACKGROUND")
    rp.color_ramp.elements[0].color = (*mc(a["hor"], b["hor"]), 1)
    rp.color_ramp.elements[1].color = (*mc(a["top"], b["top"]), 1)
    bg.inputs["Strength"].default_value = mix(a["s"], b["s"])
    s = PROPS["Sun"]; s.data.energy = mix(a["sun"], b["sun"]); s.data.color = mc(a["sunc"], b["sunc"])
    bpy.context.scene.view_settings.exposure = mix(a["exp"], b["exp"])
    g = bpy.data.materials["glassSky"].node_tree.nodes["Principled BSDF"]
    night = a is NIGHT
    for k_ in ("Base Color", "Emission Color"):
        g.inputs[k_].default_value = (*lin("#1a2350" if night else "#9fd2f5"), 1)
    bl = bpy.data.objects["bed_lamp"].data
    bl.energy = 170 if night else 600; bl.color = lin("#ffc98a" if night else "#fff2dc")

# ---------------- poses ----------------
def pose(ch, arms=(0, 0), legs=(0, 0), head=(0, 0), arms_out=(0, 0)):
    """B.pose with arms_out positive = away from the body (the engine's own sign folds them inward)"""
    B.pose(ch, arms, legs, head, (-arms_out[0], -arms_out[1]))

def place(ch, x, y, z=0.0, face=None):
    r = ch["root"]; r.location = (x, y, z)
    r.scale = ((0.78 if ch["name"] in KIDS else 1.0),) * 3
    ch["target"] = face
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

def hide_all():
    for ch in CH.values():
        ch["root"].location = (0, -500, -50); ch["root"].rotation_euler = (0, 0, 0); ch["seated"] = False; ch["target"] = None
        ch["neck"].scale = (1, 1, 1)

def expr(ch, e): B.set_expr(ch, e)
def head(ch, s): ch["neck"].scale = (s, s, s)
def hc(ch):
    """centre of the (possibly giant) head, for upright characters"""
    s = ch["root"].scale.z
    return ch["root"].location + Vector((0, 0, s * (1.47 + 0.25 * ch["neck"].scale.z)))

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
def shocked(ch, amt=40, nod=-6):
    pose(ch, arms_out=(amt, amt), head=(nod, 0)); expr(ch, "shock")
def shiver(ch, t, seed=0):
    j = math.sin(t * 46 + seed) * 2.2
    pose(ch, arms=(62, 62), arms_out=(-32, -32), head=(-12, j)); ch["root"].location.x += j * 0.006; expr(ch, "worried")
def proud(ch, t, e="grin"):
    """chest out, arms wide in a ta-da"""
    a = math.sin(t * 6)
    pose(ch, arms=(10, 10), arms_out=(58 + 8 * a, 58 + 8 * a), head=(-5, 5 * a)); expr(ch, e)

def stand_giant(ch, t, hs, wob=1.0):
    head(ch, hs)
    ch["neck"].rotation_euler = (0, math.radians(1.6 * wob * math.sin(t * 2.4)), 0)

# ---------------- the roll ----------------
def roll(ch, x, y, th, hs, t):
    """rest the giant head on the ground at (x, y), turned th radians about x (face first); the little body follows"""
    s = 0.78
    r = 0.13; hz, hy = 0.265, 0.235                      # half sizes of head + hair, with its rounding
    c_, s_ = abs(math.cos(th)), abs(math.sin(th))
    sup = s * hs * (r + (hz - r) * c_ + (hy - r) * s_)
    body = (s * (1.47 + 0.25 * hs)) * math.cos(th) + s * 0.4 * s_
    C = Vector((x, y, max(sup, body)))
    R = Euler((th, 0, 0)).to_matrix()
    ch["root"].scale = (s, s, s)
    ch["root"].rotation_euler = (th, 0, 0)
    ch["root"].location = C - R @ Vector((0, 0, s * (1.47 + 0.25 * hs)))
    ch["target"] = None
    k = math.sin(t * 22)
    pose(ch, arms=(40 * k, -40 * k), arms_out=(80, 80), legs=(35 * k, -35 * k))
    head(ch, hs); expr(ch, "shock")

# ---------------- camera ----------------
def cam(pos, look, lens, t, t0, push=0.04):
    k = 1 - push * sm((t - t0) / 3.0)
    p, l = Vector(pos), Vector(look)
    B.camera(tuple(l + (p - l) * k), tuple(l), lens)

def cam_head(ch, dist, side, lens, t, t0, push=0.05, dz=0.0, lz=0.0, c=None):
    """look at a head from `side` degrees off the direction the character faces"""
    h = (c or hc(ch)) + Vector((0, 0, lz))
    d = Vector(ch["toward"]) - h; d.z = 0; d.normalize()
    a = math.radians(side)
    d = Vector((d.x * math.cos(a) - d.y * math.sin(a), d.x * math.sin(a) + d.y * math.cos(a), 0))
    cam(tuple(h + d * dist + Vector((0, 0, dz))), tuple(h), lens, t, t0, push)

def shot_of(t):
    i = 0
    while i + 1 < len(SHOTS) and t >= SHOTS[i + 1]: i += 1
    return i + 1, SHOTS[i]

# ---------------- picnic staging ----------------
LEFT = [(-4.9, 4.2), (-5.3, 2.4), (-5.9, 6.6), (-6.6, 3.6), (-5.6, 8.4), (-4.2, 1.2)]
RIGHT = [(3.4, 4.4), (4.3, 2.8), (5.0, 5.2), (3.4, 1.6), (4.4, 7.4), (5.8, 6.4)]
def folk(t, how, left=True, right=True, look=(PARK, 10.0, 4.0)):
    pts = (LEFT if left else [None] * 6) + (RIGHT if right else [None] * 6)
    for i, p in enumerate(pts):
        if p is None: continue
        ch = CH[f"f{i}"]; place(ch, PARK + p[0], p[1], 0, face=look)
        a = math.sin(t * 9 + i)
        if how == "look": idle(ch, t, i); ch["neck"].rotation_euler[0] = math.radians(-18); expr(ch, "shock" if i % 2 else "worried")
        elif how == "shock": pose(ch, arms_out=(55 + 12 * a, 55 - 12 * a), head=(-12, 0)); expr(ch, "shock")
        elif how == "stare": idle(ch, t, i); expr(ch, ["worried", "shock", "sad"][i % 3])
        elif how == "cheer": cheer(ch, t, i, "happy" if i % 2 else "grin")

MAXP = (PARK + 0.3, 12.0)
AFTER = (PARK - 0.3, 8.8)

def cake_and_food(t):
    splat = W["splat"]
    ck = PROPS["Cake"]; ck.location = (CAKE[0], CAKE[1], 0.03)
    q = sm((t - splat + 0.05) / 0.08)
    ck.scale = (2.9 * (1 + 0.2 * q), 2.9 * (1 + 0.2 * q), 2.9 * (1 - 0.88 * q))
    PROPS["cake_mush"].hide_render = q < 0.5
    for k in range(len(SAND)):
        fl = sm((t - W["sandwiches"] - 0.02 * k) / 0.1)
        PROPS[f"Sand{k}"].scale = (1.5 + 0.5 * fl, 1.5 + 0.5 * fl, 1.5 * (1 - 0.82 * fl))
    for k in range(NBLOB):
        o = PROPS[f"Blob{k}"]; u = t - splat
        if 0 <= u < 1.6:
            a = k * 2.399; v = 2.4 + 1.6 * ((k * 7) % 5) / 5; vz = 3.2 + 1.8 * ((k * 3) % 4) / 4
            o.location = (CAKE[0] + 0.5 * math.cos(a) + v * math.cos(a) * u, CAKE[1] - 0.2 + (v * math.sin(a) - 1.2) * u, max(0.08, 0.3 + vz * u - 4.9 * u * u))
            o.rotation_euler = (u * 7 + k, u * 5, 0); o.scale = (1.8, 1.8, 1.8)
        else: o.location = (0, -500, -60)

def hiss(c, t, t0, r):
    """white puffs of air leaving both sides of the head"""
    for k in range(NHISS):
        o = PROPS[f"Hiss{k}"]; u = (t - t0 - 0.1 * (k // 2)) / 0.9
        if 0 < u < 1:
            sx = 1 if k % 2 else -1
            o.location = (c.x + sx * r * (1.0 + 0.9 * u), c.y - 0.2 * r, c.z + r * (0.15 + 0.5 * u) + 0.1 * r * math.sin(k * 2))
            q = r * 0.55 * math.sin(math.pi * min(1, u * 1.1 + 0.05)) ** 0.7 if u < 0.85 else 0.001
            o.scale = (q, q, q)
        else: o.location = (0, -500, -60)

# ---------------- per-frame ----------------
def state(f):
    _state(f)
    cheat_to_camera()

def _state(f):
    t = f / FPS
    n, t0 = shot_of(t)
    hide_all()
    for c in CH.values():
        expr(c, "smile"); pose(c); c["root"].rotation_euler = (0, 0, 0)
    for k, o in PROPS.items():
        if k in ("KiteString", "LilyKite", "SunBall", "Cat") or k.startswith("Hiss"): o.location = (0, -500, -60)
    for k in range(4): PROPS[f"MaxIcing{k}"].hide_render = True
    for k in (-1, 1): PROPS[f"MaxCheek{k}"].hide_render = True
    PROPS["MomBowl"].scale = (0.001,) * 3
    cap = PROPS["MaxCap"]; cap.location = (0, 0, 0.55); cap.rotation_euler = (0, 0, 0); cap.scale = (0.001,) * 3
    set_world(DAY)
    cake_and_food(t)
    Mx, Mo, Lo, Li, Bg = (CH[k] for k in ("max", "mom", "lopez", "lily", "brag"))
    _shot(t, n, t0, Mx, Mo, Lo, Li, Bg, cap)

def _shot(t, n, t0, Mx, Mo, Lo, Li, Bg, cap):
    w = W
    if n in (1, 2):  # the rule: a neighbour brags, his head balloons
        place(Bg, 3.0, 9.6, 0.02, face=(3.0, 4.0, 1.0)); proud(Bg, t)
        hs = grow(t, w["brag"], 0.5, 1.0, 2.2)
        if t > w["bigger"] - 0.45: hs = grow(t, w["bigger"] - 0.45, 0.6, 2.2, 4.0)
        if n == 1:
            cam((3.3, 5.0, 1.6), (3.0, 9.6, 1.7), 27, t, t0, 0.06)
        else:
            if t > w["bigger"] - 0.3: shocked(Bg, 45)
            for k, (i, x, y) in enumerate(((1, 1.1, 11.6), (3, 4.9, 11.8))):
                place(CH[f"f{i}"], x, y, 0.02, face=(3, 9.6, 2)); shocked(CH[f"f{i}"], 30)
            cam((2.2, 4.9, 1.0), (3.0, 9.6, 2.15), 24, t, t0, 0.05)
        head(Bg, hs)
    elif n == 3:  # everybody is very, very humble
        for i, x in enumerate((-13.0, -11.9, -10.8)):
            ch = CH[f"f{i + 5}"]
            place(ch, x, 7.8 + 0.15 * (i % 2), 0.1, face=(x, 4.0, 1.0))
            s_ = sm((t - t0 - 0.25 * i) / 0.4)
            pose(ch, arms=(25 * s_, 25 * s_), arms_out=(34 * s_, 34 * s_), head=(14 * s_, 8 * math.sin(t * 3 + i))); expr(ch, "happy" if i == 1 else "smile")
        cam((-11.9, 4.4, 1.6), (-11.9, 7.8, 1.25), 24, t, t0, 0.05)
    elif n == 4:  # except Max
        place(Mx, -20.0, 7.8, 0.1, face=(-20, 5, 1)); proud(Mx, t); cap.scale = (1, 1, 1)
        cam((-19.8, 5.2, 1.1), (-20.0, 7.8, 1.1), 30, t, t0, 0.08)
    elif n in (5, 6, 7, 8):  # breakfast
        K = KIT
        place(Mx, K + 0.3, 1.45, 0, face=(K + 0.3, 0.0, 1)); Mx["toward"] = (K + 0.3, -2, 1)
        place(Mo, K + 1.6, 1.3, 0, face=(K + 0.3, 0.2, 1)); idle(Mo, t, 2)
        hs = grow(t, w["pop1"], 0.6, 1.0, 2.2); cap.scale = (1, 1, 1)
        if n == 5:
            pose(Mx, arms=(60 + 14 * math.sin(t * 14), 20), head=(12 + 5 * math.sin(t * 14), 0)); expr(Mx, "happy")
            cam((K + 0.1, -2.2, 1.65), (K + 0.55, 1.2, 1.1), 26, t, t0)
        elif n == 6:
            proud(Mx, t); cam_head(Mx, 1.7, 12, 28, t, t0, 0.07, 0.05, -0.08)
        else:
            if t > w["pop1"] + 0.15: shocked(Mx, 50)
            else: proud(Mx, t)
            head(Mx, hs)
            fly = max(0.0, t - w["cap"] + 0.1) if n == 8 else 0.0
            cap.scale = ((1.6 / hs) if hs > 1.6 else 1.0,) * 3      # the cap stays small and perches on top
            cap.location = (-0.3 * fly, -0.15 * fly, 0.56 + (2.6 * fly - 2.6 * fly * fly) / 2.2)
            cap.rotation_euler = (fly * 8, fly * 5, fly * 6)
            shocked(Mo, 55, -10)
            if n == 7: cam((K + 0.05, -1.75, 1.45), (K + 0.4, 1.3, 1.45), 26, t, t0, 0.05)
            else: cam((K - 1.0, -2.1, 1.0), (K + 0.5, 1.2, 1.6), 22, t, t0, 0.04)
    elif n in (9, 10, 11, 12):  # school
        X = SCHOOL
        place(Mx, X + 0.6, -0.3, 0, face=(X + 0.3, 2.9, 1)); Mx["toward"] = (X + 0.4, 3, 1)
        hs = grow(t, w["pop2"], 0.6, 2.2, 3.8)
        for i, (x, y) in enumerate(((X - 1.0, -0.3), (X + 2.2, -0.3), (X - 1.0, -1.8), (X + 0.6, -1.8))):
            ch = CH[f"f{[0, 3, 6, 9][i]}"]; place(ch, x, y, 0, face=(X, 2.9, 1)); idle(ch, t, i); expr(ch, "neutral" if n < 11 else "worried")
        if n == 9:
            pose(Mx, arms_out=(6, 165 + 6 * math.sin(t * 12))); expr(Mx, "grin")
            cam((X - 0.7, 2.75, 1.8), (X + 0.65, -0.4, 1.25), 24, t, t0, 0.05)
        elif n == 10:
            if t > w["pop2"] + 0.15: shocked(Mx, 45)
            else: proud(Mx, t)
            cam_head(Mx, 2.9, -10, 26, t, t0, 0.04, 0.0, 0.0, c=Vector((X + 0.6, -0.3, 1.75)))
        elif n == 11:
            proud(Mx, t, "worried")
            cam((X + 1.5, 2.9, 1.0), (X + 0.6, -0.1, 1.45), 22, t, t0, 0.05)
        else:
            Mx["seated"] = True; Mx["root"].rotation_euler = (0, 0, math.pi); idle(Mx, t)
            place(Lo, X + 1.9, 2.6, 0, face=(X, -2, 1)); talk(Lo, t)
            for i, j in enumerate((6, 9)):
                c = CH[f"f{j}"]; c["seated"] = True; c["root"].rotation_euler = (0, math.radians([0, 15][i] * math.sin(t * 5)), math.pi)
            cam((X + 0.3, -3.95, 2.0), (X + 0.6, 2.0, 1.55), 24, t, t0, 0.04)
        head(Mx, hs)
    elif n in (13, 14):  # racing the cat
        cat = PROPS["Cat"]; cat.scale = (2.4,) * 3
        if n == 13:
            x = -6.0 + 4.6 * (t - t0)
            place(Mx, x, 10.4, 0.02, face=(x + 2, 10.4, 1)); walk(Mx, t, 2.2, 45); expr(Mx, "grin"); head(Mx, 3.4)
            Mx["neck"].rotation_euler[1] = math.radians(5 * math.sin(t * 17))
            cat.location = (x - 1.5 - 0.5 * (t - t0), 9.7, 0.02 + 0.16 * abs(math.sin(t * 12))); cat.rotation_euler = (0.12 * math.sin(t * 12), 0, math.radians(75))
            cam((x + 0.5, 4.4, 1.5), (x - 0.35, 10.2, 1.25), 26, t, t0, 0.0)
        else:
            place(Mx, 6.0, 10.4, 0.02, face=(6.2, 6.0, 1)); cheer(Mx, t); head(Mx, 3.4)
            cat.location = (4.75, 9.6, 0.02); cat.rotation_euler = (0, 0, math.radians(15))
            cam((6.2, 5.2, 1.2), (5.7, 10.2, 1.35), 26, t, t0, 0.08)
    elif n in (15, 16):  # stuck between two houses
        hs = grow(t, w["pop3"], 0.7, 3.4, 8.0) if n == 15 else 8.0
        tug = math.sin(t * 9)
        free = sm((t - w["out"] + 0.05) / 0.25) if n == 16 else 0.0
        place(Mx, 0.0, 2.9 + (0.05 * tug if n == 16 else 0) + 2.2 * free, 0.0, face=(0, 12, 1)); Mx["seated"] = True
        if n == 15:
            shocked(Mx, 70)
            if t > w["stuck"]: expr(Mx, "worried")
            cam((-0.9, 11.6, 1.5), (0.0, 3.0, 2.35), 24, t, t0, 0.05)
        else:
            pose(Mx, arms=(85, 85), arms_out=(-6, 10)); expr(Mx, "worried" if free < 0.5 else "shock")
            Mx["neck"].rotation_euler = (0, math.radians(2 * tug), 0)
            for k, j in enumerate((1, 2, 4, 5, 7)):
                c = CH[f"f{j}"]; place(c, 0.55 + 0.62 * k, 4.6 + 0.85 * k + 0.5 * free, 0.02, face=(0.0, 3.2, 1)); c["seated"] = True
                pose(c, arms=(82, 82), legs=(18, -14)); expr(c, "angry" if free < 0.4 else "shock")
                c["root"].rotation_euler[0] = math.radians(13 + 4 * tug + 45 * free)
            cam((-2.6, 11.4, 1.9), (0.7, 4.0, 2.0), 22, t, t0, 0.05)
        head(Mx, hs)
    elif 17 <= n <= 24:  # Saturday: the big town picnic, and the roll
        x, y = MAXP
        place(Mx, x, y, 0, face=(x, 0, 1)); Mx["toward"] = (x, 0, 1); Mx["seated"] = True
        k = sm((t - w["blocked"]) / 0.6)
        hs = 11.0 + 3.0 * sm((t - SHOTS[17]) / (w["blocked"] + 0.5 - SHOTS[17]))
        if n == 17:
            folk(t, "look"); proud(Mx, t); stand_giant(Mx, t, 11.0)
            place(Mo, PARK + 2.5, 5.8, 0, face=(x, 12, 3)); idle(Mo, t); expr(Mo, "worried")
            cam((PARK + 0.4, -7.0, 3.4), (PARK + 0.2, 8.0, 2.6), 22, t, t0, 0.05)
        elif n == 18:
            set_world(DAY, SHADE, k); proud(Mx, t); stand_giant(Mx, t, hs, 0.4)
            PROPS["SunBall"].location = (PARK - 1.2, 30.0, 14.6 - 2.8 * sm((t - t0) / (w["blocked"] + 0.4 - t0)))
            folk(t, "look", left=False)
            cam((PARK + 1.2, 0.0, 0.7), (PARK + 0.1, 11.0, 4.3), 19, t, t0, 0.02)
        elif n == 19:
            set_world(SHADE)
            for i, (j, dx, dy) in enumerate(((1, -0.95, 0.1), (3, 0.0, -0.35), (5, 0.95, 0.15))):
                c = CH[f"f{j}"]; place(c, PARK + 3.5 + dx, 4.0 + dy, 0, face=(PARK + 3.5, 0, 1)); shiver(c, t, i * 2)
            cam((PARK + 3.5, 0.4, 1.35), (PARK + 3.5, 4.0, 1.25), 24, t, t0, 0.05)
        elif n == 20:
            set_world(SHADE, DAY, 0.35); proud(Mx, t, "happy" if t < w["said"] else "grin"); stand_giant(Mx, t, 14.0)
            cam_head(Mx, 10.0, 14, 25, t, t0, 0.08, -2.2, -0.5)
        elif n == 21:
            hs = grow(t, w["pop4"], 0.5, 14.0, 15.5); th = 0.85 * sm((t - w["tipped"] + 0.15) / 0.75) ** 1.4
            if t < w["tipped"] - 0.15: proud(Mx, t, "shock"); stand_giant(Mx, t, hs, 3)
            else: roll(Mx, x, y - 1.6 * th, th, hs, t)
            folk(t, "shock", right=False)
            cam((PARK + 10.0, 2.5, 1.6), (PARK + 0.2, 10.4, 2.9), 23, t, t0, 0.02)
        else:
            yy = keys(t, [(SHOTS[21], 11.4), (SHOTS[22], 9.6), (w["sandwiches"], 8.3), (SHOTS[23], 7.7), (w["splat"], 4.9), (END, 4.2)])
            roll(Mx, keys(yy, [(4.0, PARK - 1.2), (12.0, PARK + 0.3)]), yy,
                 keys(t, [(SHOTS[21], 0.5), (SHOTS[22], 2.3), (SHOTS[23], 5.0), (w["splat"], 7.1), (END, 7.1)]), 15.5, t)
            if n == 22:
                folk(t, "shock", look=(PARK, 10, 3))
                cam((PARK - 0.3, -6.5, 1.3), (PARK - 0.2, 8.0, 2.7), 22, t, t0, 0.05)
            elif n == 23:
                folk(t, "shock", right=False)
                cam((PARK + 7.0, -1.5, 1.2), (PARK + 0.2, 7.8, 2.5), 22, t, t0, 0.03)
            else:
                cam((PARK + 1.0, -5.8, 1.0), (PARK - 0.8, 5.0, 2.3), 24, t, t0, 0.05)
    elif 25 <= n <= 31:  # owning it, and the kind words
        x, y = AFTER
        place(Mx, x, y, 0, face=(x, 0, 1)); Mx["toward"] = (x, 0, 1); Mx["seated"] = True
        hs = 15.0
        if t > w["hiss"]: hs = ramp(t, w["hiss"], w["hiss"] + 0.9, 15.0, 11.0)
        if t > w["cooking"]: hs = ramp(t, w["cooking"], w["cooking"] + 0.6, 11.0, 7.5)
        if t > w["awesome"]: hs = ramp(t, w["awesome"], w["awesome"] + 0.6, 7.5, 5.0)
        if n == 31: hs = keys(t, [(t0, 5.0), (w["normal"] - 0.1, 1.0), (END, 1.0)])
        for k in range(4): PROPS[f"MaxIcing{k}"].hide_render = n >= 31
        red = t > w["red"] - 0.05 and n < 31
        for k in (-1, 1): PROPS[f"MaxCheek{k}"].hide_render = not red
        pose(Mx, arms_out=(8, 8)); expr(Mx, "sad"); stand_giant(Mx, t, hs, 0.6)
        if n == 25:
            for i, (j, dx, dy) in enumerate(((1, -1.5, 0.2), (3, -0.65, -0.3), (2, 0.25, 0.15), (6, 1.05, -0.25), (5, 1.8, 0.2))):
                c = CH[f"f{j}"]; place(c, PARK - 1.1 + dx, 2.0 + dy, 0, face=(PARK - 1.1, 9, 2)); idle(c, t, i)
                if i in (1, 3): c["arms"][1].rotation_euler = (math.radians(-75), 0, 0)
                expr(c, ["shock", "angry", "worried", "sad", "shock"][i])
            place(Mx, x, y + 60, 0, face=(x, 0, 1))
            cam((PARK - 1.0, 7.0, 1.7), (PARK - 1.1, 2.6, 0.95), 24, t, t0, 0.05)
        elif n == 26:
            expr(Mx, "worried" if t < w["sorry"] - 0.2 else "sad")
            cam_head(Mx, 9.4, -8, 25, t, t0, 0.07, -0.6, -0.2)
        elif n == 27:
            folk(t, "stare")
            cam((PARK + 0.6, -6.8, 2.6), (PARK - 0.2, 8.0, 2.6), 22, t, t0, 0.05)
        elif n == 28:
            expr(Mx, "shock"); hiss(hc(Mx), t, w["hiss"], 0.18 * hs)
            Mx["neck"].scale = (hs * (1 + 0.02 * math.sin(t * 40)), hs, hs * (1 - 0.02 * math.sin(t * 40)))
            cam((PARK + 1.2, -2.2, 1.8), (x, y, 2.9), 23, t, t0, 0.02)
        elif n == 29:
            place(Mo, PARK + 2.35, 6.6, 0, face=(PARK, 7.5, 2)); pose(Mo, arms=(70, 20), head=(-8, 0)); PROPS["MomBowl"].scale = (1.5,) * 3
            expr(Mo, "happy" if t > w["cooking"] - 0.1 else "smile"); expr(Mx, "smile")
            hiss(hc(Mx), t, w["cooking"], 0.18 * hs)
            cam((PARK + 1.6, -0.6, 1.7), (PARK + 0.9, 7.6, 1.95), 24, t, t0, 0.05)
        elif n == 30:
            place(Li, PARK - 3.1, 6.6, 0, face=(PARK - 2.6, 3, 1)); pose(Li, arms_out=(0, 160), head=(-8, 0)); expr(Li, "happy"); Li["seated"] = True
            kt = PROPS["LilyKite"]; kt.location = (PARK - 2.75 + 0.15 * math.sin(t * 2.2), 7.4, 3.0 + 0.1 * math.sin(t * 3)); kt.rotation_euler = (0, math.radians(10 * math.sin(t * 2.2)), 0)
            hand = Vector((PARK - 3.1 - 0.52, 6.6, 1.64)); e = Vector(kt.location) - hand
            st = PROPS["KiteString"]; st.location = hand + e / 2; st.scale = (1, 1, e.length); st.rotation_euler = e.to_track_quat("Z", "Y").to_euler()
            expr(Mx, "grin"); hiss(hc(Mx), t, w["awesome"], 0.18 * hs)
            cam((PARK - 2.3, 1.6, 1.2), (PARK - 2.35, 7.0, 1.9), 25, t, t0, 0.05)
        else:
            if t > w["normal"] - 0.1: cheer(Mx, t, 0, "happy"); head(Mx, hs)
            else: expr(Mx, "smile"); hiss(hc(Mx), t, t0 + ((t - t0) // 0.75) * 0.75, 0.18 * hs)
            for i, (j, dx, dy) in enumerate(((1, -1.5, 1.2), (2, 1.5, 1.3), (5, -0.75, 2.4), (7, 0.8, 2.5))):
                c = CH[f"f{j}"]; place(c, x + dx * (1 + 0.5 * (hs - 1) / 4), y + dy, 0, face=(x, 0, 1)); cheer(c, t, i, "happy")
            d = 2.6 + 4.6 * (hs - 1) / 4
            cam((x + 0.2, y - d, 1.35), (x, y, 1.1 + 0.16 * (hs - 1)), 25, t, t0, 0.0)
    else:  # that night
        set_world(NIGHT)
        bx = BED - 1.8
        place(Mx, bx, 2.15, 0.3, face=(bx, -1, 1)); Mx["seated"] = True; Mx["toward"] = (bx + 0.3, -1, 1)
        for o in Mx["legs"]: o.rotation_euler = (math.radians(-86), 0, 0)
        for a, sx in zip(Mx["arms"], (1, -1)): a.rotation_euler = (math.radians(-38), math.radians(8 * sx), 0)
        place(Mo, bx + 1.65, 1.5, 0, face=(bx, 1.9, 1)); Mo["toward"] = (bx + 0.9, -1.5, 1)
        head(Mx, grow(t, w["pop5"], 0.7, 1.0, 3.7))
        if n == 32:
            pose(Mo, arms=(45 + 8 * math.sin(t * 5), 60 + 8 * math.sin(t * 5)), head=(14, 0)); expr(Mo, "smile")
            cam((bx + 0.9, -2.0, 1.9), (bx + 0.7, 1.7, 1.15), 23, t, t0, 0.05)
        elif n == 33:
            talk(Mo, t, 0.6); expr(Mo, "happy"); cam_head(Mo, 1.9, 8, 28, t, t0, 0.06, 0.05, -0.12)
        elif n == 34:
            expr(Mx, "happy" if t < w["thanks"] else "grin")
            Mx["neck"].rotation_euler = (math.radians(-5), 0, math.radians(7 * math.sin(t * 3.4)))
            cam_head(Mx, 1.75, -6, 28, t, t0, 0.12, 0.05, -0.1)
        elif n == 35:
            pose(Mo, arms_out=(14, 14)); expr(Mo, "shock"); cam_head(Mo, 1.6, 14, 28, t, t0, 0.08, 0.0, -0.1)
        else:
            expr(Mx, "grin" if t < w["pop5"] + 0.12 else "shock"); shocked(Mo, 60, -10)
            cam((bx + 0.45, -1.5, 1.45), (bx + 0.25, 2.0, 1.7), 22, t, t0, 0.1)
