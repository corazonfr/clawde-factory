# "In This Town: Forget to Say Thank You and Your Hair Grows" - scene build + per-frame state, timed to voice/words.json
# (Adam, 1.35x). Run inside Blender (via town/tools/bl.py): build() once, then state(f) before each frame render.
import sys, math, importlib
sys.path.insert(0, r"D:/clawde-factory/town/engine")
importlib.invalidate_caches()
import blocky as B, sets as S
importlib.reload(B); importlib.reload(S)
import bpy
from mathutils import Vector

FPS = 30
END = 59.5
TOTAL = int(END * FPS)
MARKER = "Max_torso"

# word cues (s), from voice/words.json
W = dict(grows=2.14, lot=2.82, so=3.48, except_=5.02, max0=5.30, breakfast=6.24, poured=6.84, drank=8.44, whoosh1=8.90,
         shoulders=10.40, school=11.20, pencil=12.42, nothank=12.90, whoosh2=13.57, floor=15.52, kids=15.94, tripping=16.32,
         home=17.58, cone=19.20, nothing=20.12, whoosh3=20.67, rolled=22.00, carpet=23.70, cars=24.32, dog=24.98,
         saturday=26.52, parade=27.52, drums=28.12, balloons=28.40, float=29.52, everywhere=30.86, tangled=31.88,
         stuck=32.94, crashed=33.66, mountain=34.64, stopped=35.82, stared=36.90, red=38.78, breath=39.88, mom=41.16,
         lee=42.50, icecream=44.16, snip1=45.32, snip2=45.64, snip3=46.21, shrank=47.20, shorter1=47.86, shorter2=48.38,
         tidy=49.54, cheered=50.68, sister=51.42, comb=52.66, nice=53.52, said=54.88, grabbed=55.82, ran=56.52,
         mirror=57.22, whoosh4=57.97)

HAIR = "#6b3d1f"      # Max's hair (and the carpet)
PIPHAIR = "#d9a441"
SKIN_MAX = "#f2c8a2"  # unique, so his head can blush on its own
BLUSH = "#ec8a80"

def sm(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)

def pop(t, tw, d=0.25):
    u = (t - tw) / d
    return math.sin(math.pi * u) if 0 <= u <= 1 else 0.0

def grow(t, t0, a, b, d=0.3):
    """ease a -> b starting at t0, with a little springy overshoot"""
    if t < t0: return a
    return a + (b - a) * sm((t - t0) / d) + 0.1 * (b - a) * pop(t, t0 + d * 0.6, 0.35)

# ---------------- hair over time ----------------
def max_mane(t):
    if t < W["whoosh1"]: return 0.0
    if t < W["whoosh2"]: return grow(t, W["whoosh1"] + 0.05, 0.0, 0.85)
    if t < 46.9: return grow(t, W["whoosh2"] + 0.05, 0.85, 1.92)
    if t < W["whoosh4"]:
        v = 1.92
        for t0, b in ((46.95, 1.35), (W["shorter1"], 0.85), (W["shorter2"], 0.4), (48.9, 0.0)):
            if t >= t0: v = v + (b - v) * sm((t - t0) / 0.25)
        return v
    return grow(t, W["whoosh4"] + 0.03, 0.0, 2.0, 0.25)

def max_trail(t):
    if t < W["whoosh2"] + 0.05: return 0.0
    if t < W["whoosh3"] + 0.1: return 1.6 * sm((t - W["whoosh2"] - 0.05) / 0.4)
    if t < W["saturday"] - 0.4: return 1.6 + 22.4 * sm((t - W["whoosh3"] - 0.1) / 3.1)
    if t < W["whoosh4"]:
        v = 24.5
        for t0, b in ((W["snip1"], 15.0), (W["snip2"], 7.0), (W["snip3"], 0.0)):
            if t >= t0: v = v + (b - v) * sm((t - t0) / 0.2)
        return v
    return 5.5 * sm((t - W["whoosh4"] - 0.05) / 0.45)

def mound_scale(t):
    if t < W["saturday"] - 0.4 or t >= W["snip3"] + 0.25: return 0.0
    v = 1.0
    for t0, b in ((W["snip1"], 0.62), (W["snip2"], 0.3), (W["snip3"], 0.0)):
        if t >= t0: v = v + (b - v) * sm((t - t0) / 0.2)
    return v

def blush(t):
    return 1.0 if 37.9 <= t < W["snip1"] + 0.3 else 0.0

# ---------------- parade paths ----------------
MAXP = Vector((22.0, 8.9, 0.02))      # where Max stands on parade day (road edge)
MOUND = Vector((31.5, 12.0, 0.02))
TRAIL_END = Vector((46.0, 10.0, 0.0))

def float_x(t):
    return 46.0 - 1.25 * (min(t, W["crashed"] + 0.29) - 26.1)

def drummer_x(t):
    return 40.5 - 1.1 * (min(t, W["tangled"]) - 26.1)

# ---------------- build ----------------
CH = {}
PROPS = {}
NAMES = {"max": "Max", "pip": "Pip", "mom": "Mom", "lee": "Lee", "ice": "IceMan", "ivy": "Ivy", "drum": "Drummer"}
NFOLK = 14
KIDS = {"Max", "Pip", "Ivy"} | {f"Folk{i}" for i in range(NFOLK) if i % 3 == 0}
SKIN_OF = {}

def build():
    B.wipe()
    st = B.col("Set")
    B.ground(st)
    for i, x in enumerate(range(-30, 51, 10)):
        B.house(st, x, 23, 7, 6, 4.2 + (i % 3) * 0.8, ["#f2d27a", "#9fc6e8", "#f4a3a3", "#c7e3a6", "#f4f1ea", "#e8b98a", "#b9a6e0"][i % 7], ["#a8453a", "#4a5a7a", "#6a4a3a"][i % 3], face=-1)
        B.tree(st, x + 5, 19.5, 0.9)
    for i, x in enumerate(range(-25, 46, 10)):
        B.house(st, x, 1, 7, 6, 4.6, ["#e8b98a", "#c7e3a6", "#9fc6e8", "#f2d27a", "#f4a3a3", "#f4f1ea"][i % 6], ["#4a5a7a", "#a8453a"][i % 2], face=1)
    S.classroom(300); S.kitchen(800)
    B.world_sky(); B.sun(az=200, el=50, strength=3.2); B.render_setup(1080, 1920, 8)
    B.character("Max", shirt="#e2453c", pants="#2f4f8a", skin=SKIN_MAX, hair=HAIR, hair_style="fringe", top="hoodie", accent="#f2cf4a", kid=True)
    B.character("Pip", shirt="#5dbf8a", pants="#3b3f52", skin="#ffd9b8", hair=PIPHAIR, hair_style="fringe", top="tee", accent="#f4f1ea", kid=True)
    B.character("Mom", shirt="#e08ab0", pants="#3b3f52", skin=SKIN_MAX, hair="#5a3420", hair_style="bun", top="dress", accent="#f4f1ea")
    B.character("Lee", shirt="#3f8a8a", pants="#3d3d44", skin="#e0a77f", hair="#1d1a22", hair_style="long", top="sweater", accent="#f2cf4a")
    B.character("IceMan", shirt="#f7f4ee", pants="#3b5b9a", skin="#b9805a", hair="#2a201a", hair_style="cap", top="jacket", accent="#f48fb1")
    B.character("Ivy", shirt="#9a6ad5", pants="#3b3f52", skin=SKIN_MAX, hair=HAIR, hair_style="long", top="dress", accent="#f2cf4a", kid=True)
    B.character("Drummer", shirt="#d4302c", pants="#2a2d33", skin="#8a5a3c", hair="#1d1a22", hair_style="hat", top="jacket", accent="#f2cf4a")
    folks = [("#c25a3a", "#3b3f52", "#ffd9b8", "#d9a441", "long", "tee"), ("#5d9a5a", "#4a4d55", "#8a5a3c", "#1d1a22", "curly", "tee"),
             ("#3f6fb5", "#6b4a2a", "#e0a77f", "#3a2a20", "cap", "hoodie"), ("#e08ab0", "#3b5b9a", "#f3c9a3", "#c9a441", "bun", "jacket"),
             ("#f08a2c", "#2f4f8a", "#b9805a", "#1d1a22", "spiky", "tee"), ("#8a5a3c", "#3d3d44", "#ffd9b8", "#7a4a2a", "fringe", "sweater"),
             ("#e8c45a", "#5d3a7a", "#8a5a3c", "#2a201a", "long", "dress"), ("#4a9a8a", "#2a2d33", "#f3c9a3", "#5a3b2a", "fringe", "jacket")]
    for i in range(NFOLK):
        sh, pa, sk, ha, hs, tp = folks[i % 8]
        B.character(f"Folk{i}", shirt=sh, pants=pa, skin=sk, hair=ha, hair_style=hs, top=tp, kid=(i % 3 == 0),
                    accent=["#f4f1ea", "#f2cf4a", "#e2453c", "#3f9fd5"][i % 4])
    o = bpy.data.objects
    ho = o["Max_head"]; ho.material_slots[0].material = B.mat("maxHeadSkin", SKIN_MAX, 0.5)
    S.hair_rig("MaxHair", o["Max_neck"], HAIR); S.hair_rig("PipHair", o["Pip_neck"], PIPHAIR)
    S.hair_trail("MaxTrail", HAIR); S.hair_trail("PipTrail", PIPHAIR)
    S.hair_mound("Mound", HAIR); S.hair_loop("Loop", HAIR)
    S.ice_cart("Cart", -17.2, 7.5)
    S.car("Car", "#3f9fd5"); S.dog("Dog"); S.parade_float("Float")
    for k, colr in enumerate(("#e2453c", "#f2cf4a", "#3f9fd5", "#5dbf8a")):
        S.balloon(f"Bal{k}", colr)
    for nm, colr in (("BalF", "#9a6ad5"), ("BalP", "#9a6ad5")):
        S.balloon(nm, colr)
    d = S.drum("Drum"); d.parent = o["Drummer"]; d.location = (0, -0.4, 0.92)
    for nm, kind in (("Jug", "jug"), ("GlassM", "glass"), ("PencilL", "pencil"), ("PencilM", "pencil"), ("CombI", "comb"), ("CombM", "comb")):
        S.hand_prop(nm, kind)
    S.cone("ConeI"); S.cone("ConeM")
    reconnect()
    return {"objects": len(bpy.data.objects)}

HELD = {"Jug": ("Mom", 1), "GlassM": ("Max", 1), "PencilL": ("Lee", 1), "PencilM": ("Max", 1), "ConeI": ("IceMan", 1),
        "ConeM": ("Max", 1), "CombI": ("Ivy", 1), "CombM": ("Max", 1), "BalF": ("Folk1", 1), "BalP": ("Pip", 1)}

def reconnect():
    o = bpy.data.objects
    def handles(name):
        sk = SKIN_MAX if name in ("Max", "Mom", "Ivy") else o[f"{name}_face"].data.materials[0].name.split("_")[-1]
        return {"root": o[name], "neck": o[f"{name}_neck"], "arms": [o[f"{name}_shoulderL"], o[f"{name}_shoulderR"]],
                "legs": [o[f"{name}_hipL"], o[f"{name}_hipR"]], "face": o[f"{name}_face"], "name": name, "skin": sk}
    CH.clear()
    for k, n in NAMES.items():
        CH[k] = handles(n)
    for i in range(NFOLK):
        CH[f"f{i}"] = handles(f"Folk{i}")
    PROPS.clear()
    for n in ("MaxHair", "MaxHair_sides", "MaxHair_front", "PipHair", "PipHair_sides", "PipHair_front", "MaxTrail", "MaxTrailRoll",
              "PipTrail", "PipTrailRoll", "Mound", "Loop", "Cart", "Car", "Dog", "Float", "Drum", "Bal0", "Bal1", "Bal2", "Bal3",
              "BalF", "BalP", "Jug", "GlassM", "PencilL", "PencilM", "ConeI", "ConeM", "CombI", "CombM"):
        PROPS[n] = o[n]
    PROPS["maxHead"] = bpy.data.materials["maxHeadSkin"].node_tree.nodes["Principled BSDF"]
    # hand props hang off the right shoulder pivot (the hand sits at z -0.66)
    for n, (who, side) in HELD.items():
        p = o[n]; p.parent = o[f"{who}_shoulder{'LR'[side]}"]; p.location = (0, -0.02, -0.72)

def show(name, on):
    for c in PROPS[name].children_recursive:
        c.hide_render = not on

# ---------------- poses ----------------
def place(ch, x, y, z=0.0, face=None, s=1.0):
    r = ch["root"]
    r.location = (x, y, z)
    base = 0.78 if ch["name"] in KIDS else 1.0
    r.scale = (base * s,) * 3
    ch["target"] = face
    if face is not None:
        d = Vector(face) - Vector((x, y, z))
        r.rotation_euler = (0, 0, math.atan2(d.x, -d.y) if d.length > 1e-6 else 0)

def cheat_to_camera(k=0.65):
    cp = bpy.context.scene.camera.location
    for ch in CH.values():
        if ch["root"].location.z < -10 or ch.get("target") is None or ch.get("seated"):
            continue
        r = ch["root"]
        dc = cp - r.location
        ac = math.atan2(dc.x, -dc.y)
        at = r.rotation_euler[2]
        dd = (at - ac + math.pi) % (2 * math.pi) - math.pi
        r.rotation_euler[2] = ac + dd * (1 - k)
        ch["neck"].rotation_euler[2] += dd * (1 - k) * -0.4

def hide_all():
    for ch in CH.values():
        ch["root"].location = (0, -500, -50); ch["root"].rotation_euler = (0, 0, 0); ch["seated"] = False; ch["target"] = None

def expr(ch, e):
    if ch["name"] == "Max" and BL[0] > 0.5:
        ch["face"].data.materials[0] = B.face_mat(e, BLUSH)
    else:
        B.set_expr(ch, e)

def talk(ch, t, amt=1.0, seed=0):
    a = math.sin(t * 7 + seed) * 12 * amt
    B.pose(ch, arms=(8 + a, -4 - a * 0.6), head=(math.sin(t * 5.3 + seed) * 4 * amt, math.sin(t * 2.1 + seed) * 6 * amt), arms_out=(8, 8))

def idle(ch, t, seed=0):
    B.pose(ch, arms=(math.sin(t * 1.6 + seed) * 3, -math.sin(t * 1.6 + seed) * 3), head=(0, math.sin(t * 0.9 + seed) * 4), arms_out=(4, 4))

def walk(ch, t, speed=1.0, seed=0, amp=28):
    p = math.sin(t * 8 * speed + seed)
    B.pose(ch, arms=(-amp * p, amp * p), legs=(amp * p, -amp * p), head=(0, 0))

def cheer(ch, t, seed=0):
    a = math.sin(t * 9 + seed) * 12
    B.pose(ch, arms=(0, 0), arms_out=(150 + a, 150 - a), head=(-8, 0))

def wave(ch, t, seed=0):
    B.pose(ch, arms=(0, 0), arms_out=(130 + 25 * math.sin(t * 10 + seed), 6), head=(0, 0))

def bow(ch, t, seed=0):
    k = 0.5 + 0.5 * math.sin(t * 3 + seed)
    B.pose(ch, arms=(10, 10), arms_out=(4, 4), head=(10 + 22 * k, 0))
    ch["root"].rotation_euler[0] = math.radians(14 * k)

def hold(prop, ch, arm_fwd, extra=0.0, out=6):
    """raise the right arm forward by arm_fwd degrees holding prop upright (+extra tilt)"""
    ch["arms"][1].rotation_euler = (math.radians(-arm_fwd), math.radians(-out), 0)
    show(prop, True)
    PROPS[prop].rotation_euler = (math.radians(arm_fwd + extra), 0, 0)

def sit_ground(ch, x, y, face, e="smile"):
    s = 0.78 if ch["name"] in KIDS else 1.0
    place(ch, x, y, -0.6 * s, face=face)
    for o in ch["legs"]: o.rotation_euler = (math.radians(-85), 0, 0)
    for o in ch["arms"]: o.rotation_euler = (math.radians(-20), 0, 0)
    ch["seated"] = True
    expr(ch, e)

def head_pt(ch, dz=0.0):
    r = ch["root"]
    return r.location + Vector((0, 0, (1.72 + dz) * r.scale.z))

# ---------------- camera ----------------
def cam(pos, look, lens, t, t0, push=0.04):
    k = 1 - push * sm((t - t0) / 3.0)
    p, l = Vector(pos), Vector(look)
    B.camera(tuple(l + (p - l) * k), tuple(l), lens)

def cam_on(ch, dist, side, dz, lens, t, t0, push=0.05, lz=0.0):
    """a close-up on ch's face: camera dist m from the head, rotated `side` degrees off the line to `toward`"""
    h = head_pt(ch, lz)
    d = Vector(ch["toward"]) - h; d.z = 0; d.normalize()
    a = math.radians(side)
    d = Vector((d.x * math.cos(a) - d.y * math.sin(a), d.x * math.sin(a) + d.y * math.cos(a), 0))
    cam(tuple(h + d * dist + Vector((0, 0, dz))), tuple(h), lens, t, t0, push)

# ---------------- shots ----------------
SHOTS = [0.0, 2.0, 3.45, 4.95, 6.6, 8.4, 10.1, 11.7, 13.5, 15.4, 17.2, 19.5, 21.6, 24.2, 26.1, 28.0, 29.8, 31.3, 33.3, 34.9,
         36.4, 37.9, 39.35, 40.8, 42.3, 43.6, 45.3, 47.0, 49.0, 51.3, 53.2, 55.5, 57.6]

def shot_of(t):
    i = 0
    while i + 1 < len(SHOTS) and t >= SHOTS[i + 1]: i += 1
    return i + 1, SHOTS[i]

TR = {}      # trails to lay after the characters have been cheated round: name -> (char, length, angle or None, z, width)
BL = [0.0]

def state(f):
    _state(f)
    cheat_to_camera()
    lay_trails()

def set_mane(prefix, L):
    PROPS[prefix].scale = (1, 1, max(0.001, L))
    PROPS[f"{prefix}_sides"].scale = (1, 1, max(0.001, min(L, 0.42)))
    PROPS[f"{prefix}_front"].scale = (1, 1, max(0.001, min(1.3, (L - 0.4) * 1.05)))

def lay_trails():
    for nm in ("MaxTrail", "PipTrail"):
        root, roll = PROPS[nm], PROPS[nm + "Roll"]
        if nm not in TR or TR[nm][1] < 0.05:
            root.location = (0, -500, -60); roll.location = (0, -500, -60); continue
        ch, L, ang, z, w = TR[nm]
        r = ch["root"]
        th = r.rotation_euler[2] if ang is None else ang
        d = Vector((-math.sin(th), math.cos(th), 0))
        start = Vector((r.location.x, r.location.y, z)) + d * (0.22 * r.scale.z)
        root.location = start; root.rotation_euler = (0, 0, th); root.scale = (w, L, 1)
        roll.location = start + d * L; roll.rotation_euler = (0, 0, th); roll.scale = (w, 1, 1)

def trail_angle(a, b):
    d = Vector(b) - Vector(a)
    return math.atan2(-d.x, d.y)

def parade_crowd(t, mode="watch"):
    """townsfolk along both sidewalks; mode watch | stare | cheer"""
    near = [(25.0, 7.3), (26.4, 7.5), (28.0, 7.2), (30.2, 7.5), (31.6, 7.2), (33.4, 7.4)]
    far = [(24.0, 16.6), (26.0, 16.8), (28.2, 16.5), (30.4, 16.8), (33.0, 16.6), (35.5, 16.7), (38.0, 16.5), (40.4, 16.8)]
    for i, (x, y) in enumerate(near + far):
        ch = CH[f"f{i}"]
        tgt = (MAXP.x, MAXP.y, 1) if mode != "watch" else (float_x(t), 12.5, 1)
        place(ch, x, y, 0.1, face=tgt)
        if mode == "cheer": cheer(ch, t, i); expr(ch, "happy")
        elif mode == "stare": idle(ch, t, i); expr(ch, "shock")
        else:
            (wave if i % 2 else cheer)(ch, t, i); expr(ch, "happy" if i % 2 else "grin")
    for k, (n, x, y) in enumerate((("mom", 26.9, 7.4), ("lee", 29.0, 7.3), ("ice", 32.5, 7.5))):
        ch = CH[n]; place(ch, x, y, 0.1, face=(MAXP.x, MAXP.y, 1) if mode != "watch" else (float_x(t), 12.5, 1))
        if mode == "cheer": cheer(ch, t, k + 3); expr(ch, "happy")
        elif mode == "stare": idle(ch, t, k); expr(ch, "shock")
        else: wave(ch, t, k); expr(ch, "happy")

def parade_things(t):
    fx = float_x(t)
    jolt = pop(t, W["crashed"] + 0.25, 0.3)
    fl = PROPS["Float"]; fl.location = (fx + 0.15 * jolt, 13.0, 0.02); fl.rotation_euler = (0, math.radians(-3 * jolt), 0)
    ms = mound_scale(t)
    m = PROPS["Mound"]
    if ms > 0.01:
        sq = 1 + 0.08 * pop(t, W["crashed"] + 0.25, 0.35)
        m.location = MOUND; m.scale = (ms * sq, ms * sq, ms / sq)
    else:
        m.location = (0, -500, -60)
    # balloons: tied to the float's corners, then snagged in the hairy mountain
    for k in range(4):
        b = PROPS[f"Bal{k}"]
        on_float = Vector((fx + (-2.0 if k % 2 else 2.0), 13.0 + (-1.0 if k < 2 else 1.0), 1.05 + 0.1 * math.sin(t * 2 + k)))
        stuck = MOUND + Vector(((-1.2, 0.4, 1.3, -0.3)[k], (-0.8, -1.2, -0.3, 0.9)[k], 1.4 * max(ms, 0.25) + 0.15 * math.sin(t * 2.5 + k)))
        u = sm((t - W["stuck"] - k * 0.06) / 0.4)
        if ms < 0.05 and t > W["snip3"]:  # free again: they float up and away
            stuck = stuck + Vector((0.4 * k, 0, 2.5 * sm((t - W["snip3"]) / 3.0) + 0.6 * k))
        b.location = on_float.lerp(stuck, u)
        b.rotation_euler = (0.15 * math.sin(t * 1.7 + k), 0.15 * math.cos(t * 1.3 + k), 0)
    # the drummer and his drum
    D = CH["drum"]
    dx = drummer_x(t)
    place(D, dx, 11.0, 0.02, face=(dx - 3, 11.0, 1))
    lp = PROPS["Loop"]
    if t >= W["tangled"] - 0.05 and t < W["snip2"]:
        lp.location = (dx, 11.0, 0.85 - 0.25 * sm((t - W["tangled"]) / 0.25)); lp.rotation_euler = (0.1, -0.1, math.radians(15))
        B.pose(D, arms=(0, 0), arms_out=(70, 70), head=(-6, 10 * math.sin(t * 7))); expr(D, "shock")
    else:
        lp.location = (0, -500, -60)
        if t < W["tangled"]:
            a = math.sin(t * 16) * 18
            B.pose(D, arms=(55 + a, 55 - a), legs=(14 * math.sin(t * 8), -14 * math.sin(t * 8)), head=(0, 0)); expr(D, "grin")
        else:
            idle(D, t); expr(D, "happy" if t > W["cheered"] - 0.3 else "worried")

def _state(f):
    t = f / FPS
    n, t0 = shot_of(t)
    hide_all()
    BL[0] = blush(t)
    TR.clear()
    for c in CH.values():
        B.set_expr(c, "smile"); B.pose(c)
    expr(CH["max"], "smile")
    PROPS["maxHead"].inputs["Base Color"].default_value = (*B.srgb(BLUSH if BL[0] > 0.5 else SKIN_MAX), 1)
    for nm in HELD: show(nm, False)
    show("Drum", True)
    for nm in ("Mound", "Loop", "Car", "Dog", "Float", "Bal0", "Bal1", "Bal2", "Bal3"):
        PROPS[nm].location = (0, -500, -60)
    Mx, P, M, L, I, V = CH["max"], CH["pip"], CH["mom"], CH["lee"], CH["ice"], CH["ivy"]
    set_mane("MaxHair", max_mane(t)); set_mane("PipHair", 0.0)

    if n in (1, 2):  # the rule: Pip gets a balloon, walks off without a thank you -> whoosh
        f1 = CH["f1"]
        place(f1, -0.8, 7.8, 0.1, face=(0.3, 7.7, 1)); expr(f1, "happy")
        if t < 1.0:
            place(P, 0.3, 7.7, 0.1, face=(-0.8, 7.8, 1)); idle(P, t); expr(P, "grin")
            hold("BalF", f1, 55)
        else:
            B.pose(f1, arms=(0, 0), arms_out=(4, 4)); expr(f1, "smile" if t < W["grows"] else "shock")
            x = 0.3 + 1.0 * (min(t, 2.2) - 1.0)
            place(P, x, 7.7, 0.1, face=(x + 2, 7.7, 1))
            if t < 2.2: walk(P, t, 1.0); expr(P, "grin")
            else: B.pose(P, arms=(0, 0), arms_out=(30, 30), head=(-6, 0)); expr(P, "shock"); P["target"] = (x - 1, 6.0, 1)
            hold("BalP", P, 8)
        pm = grow(t, W["grows"], 0.0, 1.92, 0.3)
        set_mane("PipHair", pm)
        if t > W["grows"] + 0.1: TR["PipTrail"] = (P, 1.3 * sm((t - W["grows"] - 0.1) / 0.35), None, 0.1, 0.8)
        if n == 1: cam((0.0, 4.5, 1.55), (-0.1, 7.8, 1.05), 26, t, t0, 0.05)
        else: cam((1.0, 5.3, 1.1), (1.2, 7.7, 0.85), 28, t, t0, 0.06)
    elif n == 3:  # everybody here is super polite
        for i, (x, y) in enumerate(((-11.6, 7.7), (-10.6, 7.6), (-9.4, 7.8), (-8.3, 7.6))):
            ch = CH[f"f{i + 4}"]
            if i < 2:
                place(ch, x, y, 0.1, face=(x + (1 if i == 0 else -1), y, 1)); bow(ch, t, i); expr(ch, "happy")
            else:
                place(ch, x, y, 0.1, face=(-10, 4, 1.4)); wave(ch, t, i); expr(ch, "grin" if i == 2 else "happy")
        cam((-9.95, 4.3, 1.6), (-9.95, 7.7, 1.2), 22, t, t0, 0.05)
    elif n == 4:  # except Max
        place(Mx, -20.0, 7.8, 0.1, face=(-20, 5, 1))
        B.pose(Mx, arms=(-14, -14), arms_out=(18, 18), head=(-4, 8 * math.sin(t * 2))); expr(Mx, "grin")
        cam((-19.9, 5.9, 1.15), (-20.0, 7.8, 1.1), 32, t, t0, 0.06)
    elif n in (5, 6, 7):  # breakfast: Mom pours juice, Max drinks it, whoosh: hair to his shoulders
        place(Mx, 800.3, 1.35, 0, face=(800.3, 0.0, 1))
        place(M, 799.2, 1.25, 0, face=(800.3, 1.35, 1))
        if n == 5:
            idle(Mx, t); hold("GlassM", Mx, 45); expr(Mx, "neutral")
            pour = sm((t - W["poured"]) / 0.4) * (1 - sm((t - 8.1) / 0.3))
            hold("Jug", M, 60, -70 * pour); expr(M, "happy")
            cam((799.8, -2.0, 1.55), (799.8, 1.2, 1.05), 26, t, t0)
        elif n == 6:
            drink = t < W["whoosh1"] + 0.1
            if drink:
                B.pose(Mx, head=(-14, 0)); hold("GlassM", Mx, 128, -150); expr(Mx, "neutral")
            else:
                B.pose(Mx, arms=(0, 0), arms_out=(35, 35), head=(-4, 0)); hold("GlassM", Mx, 20); expr(Mx, "shock")
            cam_target(Mx, (800.3, -1, 1))
            cam_on(Mx, 1.35, 22, -0.05, 30, t, t0, 0.06, -0.15)
        else:
            B.pose(Mx, arms=(150, 150), arms_out=(30, 30), head=(0, 10 * math.sin(t * 4))); expr(Mx, "grin")
            expr(M, "shock"); B.pose(M, arms=(0, 0), arms_out=(20, 20), head=(-4, 0))
            cam((800.9, -1.5, 1.45), (799.85, 1.3, 1.15), 26, t, t0, 0.05)
    elif n in (8, 9, 10):  # school: Miss Lee lends a pencil; no thank you; whoosh: hair to the floor; kids trip
        place(Mx, 300.6, 0.95, 0, face=(300.6, -1, 1))
        place(L, 299.55, 1.25, 0, face=(300.6, 0.95, 1))
        TR["MaxTrail"] = (Mx, max_trail(t) * 1.65, -math.pi / 2, 0.0, 0.95)
        if n == 8:
            if t < W["nothank"]:
                hold("PencilL", L, 70); expr(L, "smile"); idle(Mx, t); expr(Mx, "neutral")
            else:
                talk(L, t, 0.3); expr(L, "worried"); hold("PencilM", Mx, 35); expr(Mx, "grin")
            for i, (x, y) in enumerate(((302.2, 0.95), (299.0, -0.55))):
                ch = CH[f"f{i * 3}"]; place(ch, x, y, 0, face=(x, -2, 1)); idle(ch, t, i)
            cam((300.0, -2.6, 1.6), (300.2, 1.1, 1.2), 24, t, t0)
        elif n == 9:
            hold("PencilM", Mx, 20); B.pose(Mx, arms=(0, 20), arms_out=(40, 8), head=(-6, 0)); expr(Mx, "shock")
            place(L, 299.55, 1.25, 0, face=(300.6, 0.95, 1)); expr(L, "shock"); idle(L, t)
            cam((301.85, -0.55, 1.35), (300.75, 1.05, 0.85), 28, t, t0, 0.05)
        else:
            expr(Mx, "worried"); idle(Mx, t); expr(L, "worried"); idle(L, t)
            k1 = CH["f0"]  # a kid walking down the aisle trips over the hair
            x = 303.9 - 1.3 * (min(t, W["kids"] + 0.05) - 15.4)
            place(k1, x, 1.35, 0, face=(x - 2, 1.35, 1)); k1["target"] = None
            if t < W["kids"]:
                walk(k1, t, 1.1); expr(k1, "smile")
            else:
                u = sm((t - W["kids"]) / 0.3)
                k1["root"].rotation_euler[0] = math.radians(70 * u); B.pose(k1, arms=(100, 100), arms_out=(20, 20), legs=(-20, 10)); expr(k1, "shock")
            k2 = CH["f3"]
            if t > W["tripping"]:
                sit_ground(k2, 301.9, 1.8, (301.9, -1, 1), "shock")
            else:
                place(k2, 302.6, 2.3, 0, face=(301.0, 1.3, 1)); walk(k2, t, 1.0, 1); expr(k2, "smile")
            cam((301.5, -2.3, 2.6), (301.6, 1.3, 0.35), 24, t, t0, 0.04)
    elif n in (11, 12, 13, 14):  # the ice cream man; no thanks; whoosh: the hair rolls down the whole street
        MP = Vector((-15.0, 7.7, 0.1))
        place(Mx, MP.x, MP.y, MP.z, face=(-16.5, 7.9, 1))
        place(I, -16.1, 7.95, 0.1, face=(MP.x, MP.y, 1))
        end = Vector((8.0, 11.0, 0.0))
        ang = trail_angle(MP, end)
        TR["MaxTrail"] = (Mx, max_trail(t), ang, 0.1 if max_trail(t) < 3 else 0.03, 1.5 if max_trail(t) > 3 else 0.95)
        car_ = PROPS["Car"]; car_.location = (10.4, 11.2, 0.02); car_.rotation_euler = (math.radians(-4 * pop(t, W["cars"], 0.4)), 0, math.radians(90))
        dg = PROPS["Dog"]
        dpos = MP + (end - MP) * (20.0 / (end - MP).length)
        dg.location = (dpos.x, dpos.y, -0.24 + 0.06 * math.sin(t * 6)); dg.rotation_euler = (0, 0, math.radians(200 + 25 * math.sin(t * 2)))
        if n == 11:
            if t < W["cone"] - 0.1:
                hold("ConeI", I, 70); expr(I, "happy"); idle(Mx, t); expr(Mx, "grin")
            else:
                talk(I, t, 0.3); expr(I, "smile"); hold("ConeM", Mx, 55)
            cam((-15.3, 4.6, 1.45), (-15.7, 7.8, 1.15), 26, t, t0)
        elif n == 12:
            lick = 0.5 + 0.5 * math.sin(t * 5)
            B.pose(Mx, head=(-6, 0)); hold("ConeM", Mx, 95 + 15 * lick)
            expr(Mx, "grin" if t < W["whoosh3"] else "shock")
            expr(I, "worried" if t > W["nothing"] + 0.3 else "smile"); idle(I, t)
            cam((-15.9, 5.7, 1.2), (-15.25, 7.7, 0.95), 28, t, t0, 0.05)
        elif n == 13:
            B.pose(Mx, arms=(0, 60), arms_out=(30, 8), head=(0, 25)); hold("ConeM", Mx, 60); expr(Mx, "shock")
            expr(I, "shock")
            cam((-19.0, 4.6, 5.0), (-3.0, 9.8, 0.0), 24, t, t0, 0.03)
        else:
            Mx["root"].location = (0, -500, -50)
            TR["MaxTrail"] = (dict(Mx, root=_Fake(MP, ang)), max_trail(t), ang, 0.03, 1.5)
            for i, (x, y) in enumerate(((11.6, 7.6),)):
                ch = CH[f"f{i + 7}"]; place(ch, x, y, 0.1, face=(6, 10, 1)); expr(ch, "shock"); idle(ch, t, i)
            cam((3.9, 7.3, 1.05), (6.6, 10.8, 0.4), 24, t, t0, 0.05)
    elif 15 <= n <= 20 or n in (27, 29):  # parade day
        parade_things(t)
        mode = "cheer" if n == 29 else "watch" if n <= 18 else "stare"
        parade_crowd(t, mode)
        place(Mx, MAXP.x, MAXP.y, MAXP.z, face=(26, 10.5, 1))
        TR["MaxTrail"] = (Mx, max_trail(t), trail_angle(MAXP, TRAIL_END), 0.03, 1.5)
        expr(Mx, "worried" if 17 <= n <= 20 else "grin" if n == 29 else "smile"); idle(Mx, t)
        if n == 29: cheer(Mx, t, 2)
        if n in (15, 20):
            cam((23.5, 4.5, 3.6), (33.0, 12.5, 1.2), 24, t, t0, 0.04)
        elif n == 16:
            dx = drummer_x(t)
            cam((dx - 1.6, 7.9, 1.55), (dx + 0.6, 11.4, 1.5), 26, t, t0, 0.04)
        elif n == 17:
            B.pose(Mx, arms=(0, 0), arms_out=(25, 25), head=(-4, 0))
            cam((19.6, 5.0, 2.8), (25.5, 9.6, 0.4), 24, t, t0, 0.04)
        elif n == 18:
            cam((31.3, 7.9, 1.7), (33.3, 11.5, 1.25), 26, t, t0, 0.04)
        elif n == 19:
            cam((29.0, 8.3, 2.3), (34.0, 12.5, 1.5), 24, t, t0, 0.03)
        elif n == 27:
            expr(Mx, "shock" if t < W["snip3"] + 0.3 else "happy")
            cam((21.0, 6.3, 2.4), (23.5, 9.6, 0.5), 24, t, t0, 0.03)
        else:
            cam((22.1, 6.0, 1.5), (22.6, 9.3, 1.2), 24, t, t0, 0.04)
    elif n == 21:  # everyone stared at Max (his point of view)
        parade_things(t); parade_crowd(t, "stare")
        place(Mx, MAXP.x, MAXP.y, MAXP.z, face=(26, 10.5, 1))
        TR["MaxTrail"] = (Mx, max_trail(t), trail_angle(MAXP, TRAIL_END), 0.03, 1.5)
        Mx["root"].location = (0, -500, -50)
        TR["MaxTrail"] = (dict(Mx, root=_Fake(MAXP, 0)), max_trail(t), trail_angle(MAXP, TRAIL_END), 0.03, 1.5)
        cam((22.6, 8.4, 1.25), (28.0, 9.0, 1.25), 24, t, t0, 0.05)
    elif 22 <= n <= 26 or n == 28:  # Max owns up: bright red, deep breath, thank you x3; then the hair shrinks
        parade_things(t); parade_crowd(t, "stare" if n <= 23 else "watch")
        place(Mx, MAXP.x, MAXP.y, MAXP.z, face=(27, 9.0, 1)); Mx["toward"] = (27, 7.0, 1)
        TR["MaxTrail"] = (Mx, max_trail(t), trail_angle(MAXP, TRAIL_END), 0.03, 1.5)
        for ch in CH.values():
            if ch["name"].startswith("Folk"): expr(ch, "smile") if n >= 24 else None
        if n == 22:
            expr(Mx, "worried"); B.pose(Mx, arms=(10, 10), arms_out=(-10, -10), head=(14, 0))
            cam_on(Mx, 1.3, 0, -0.1, 32, t, t0, 0.06, -0.15)
        elif n == 23:
            k = sm((t - W["breath"] + 0.3) / 0.6)
            expr(Mx, "neutral"); B.pose(Mx, arms=(0, 0), arms_out=(10 + 25 * k, 10 + 25 * k), head=(-14 * k, 0))
            Mx["root"].scale = (0.78 * (1 + 0.03 * k),) * 3
            cam_on(Mx, 1.25, -15, -0.05, 32, t, t0, 0.06, -0.15)
        elif n == 24:  # thank you, Mom
            talk(Mx, t, 0.6); expr(Mx, "smile")
            place(M, 24.0, 9.6, 0.02, face=(MAXP.x, MAXP.y, 1)); expr(M, "happy"); B.pose(M, arms=(40, 40), arms_out=(-20, -20), head=(0, 0))
            cam((23.2, 6.2, 1.45), (23.0, 9.2, 1.25), 26, t, t0, 0.05)
        elif n == 25:  # thank you, Miss Lee
            place(L, 24.6, 9.5, 0.02, face=(MAXP.x, MAXP.y, 1)); expr(L, "happy"); B.pose(L, arms=(50, 50), arms_out=(-25, -25))
            talk(Mx, t, 0.6, 2)
            cam((24.3, 7.5, 1.6), (24.6, 9.5, 1.55), 30, t, t0, 0.05)
        elif n == 26:  # thank you for the ice cream
            place(I, 24.6, 9.6, 0.02, face=(MAXP.x, MAXP.y, 1)); expr(I, "grin"); B.pose(I, arms=(0, 0), arms_out=(130, 6))
            talk(Mx, t, 0.6, 4)
            cam((24.2, 7.55, 1.6), (24.6, 9.6, 1.55), 30, t, t0, 0.05)
        else:  # shorter and shorter, neat and tidy
            expr(Mx, "shock" if t < 48.3 else "happy"); B.pose(Mx, arms=(150, 150), arms_out=(25, 25), head=(-4, 0))
            cam_on(Mx, 1.5, 30, 0.0, 28, t, t0, 0.04, -0.4)
    elif n >= 30:  # Ivy and the comb; Max runs off without a thank you -> whoosh
        parade_things(t); parade_crowd(t, "watch" if n < 33 else "stare")
        IV = Vector((MAXP.x + 0.85, MAXP.y + 0.25, 0.02))
        place(V, IV.x, IV.y, IV.z, face=(MAXP.x, MAXP.y, 1))
        run = max(0.0, t - W["grabbed"] - 0.1)
        mx = MAXP.x - 2.6 * run
        place(Mx, mx, MAXP.y, MAXP.z, face=(IV.x, IV.y, 1) if run <= 0 else (mx - 3, MAXP.y - 0.4, 1))
        Mx["toward"] = (IV.x, IV.y, 1)
        TR["MaxTrail"] = (Mx, max_trail(t), None, 0.03, 1.2)
        if n == 30:
            hold("CombI", V, 60); expr(V, "happy"); idle(Mx, t); expr(Mx, "grin")
            cam((22.6, 6.4, 1.2), (22.45, 9.0, 0.95), 28, t, t0, 0.05)
        elif n == 31:
            talk(V, t, 0.5); hold("CombI", V, 60); expr(V, "happy")
            cam((23.2, 7.6, 1.1), (23.0, 9.2, 1.05), 30, t, t0, 0.05)
        else:
            if run <= 0:
                hold("CombI", V, 60); expr(Mx, "grin"); idle(Mx, t)
            else:
                walk(Mx, t, 1.6, 0, 40); hold("CombM", Mx, 30); expr(Mx, "grin" if t < W["whoosh4"] else "shock")
                expr(V, "worried" if t < W["whoosh4"] else "shock"); B.pose(V, arms=(20, 20), arms_out=(10, 10))
            if n == 32: cam((mx + 0.5, 5.7, 1.3), (mx - 0.3, 8.9, 0.9), 26, t, t0, 0.03)
            else: cam((mx + 1.0, 6.3, 1.3), (mx - 0.2, 8.9, 0.9), 26, t, t0, 0.03)

class _Fake:
    """stands in for a hidden character's root so its hair trail stays where it was"""
    def __init__(self, p, rz):
        self.location = Vector(p); self.rotation_euler = (0, 0, rz); self.scale = Vector((0.78, 0.78, 0.78))

def cam_target(ch, p):
    ch["toward"] = p
