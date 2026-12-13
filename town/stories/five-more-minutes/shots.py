# "In This Town: Say Five More Minutes and Everybody Freezes" - scene build + per-frame state, timed to voice/words.json
# (Adam, 1.35x pitched). Run inside Blender (via town/tools/bl.py): build() once, then state(f) before each frame render.
# Frozen people and things are posed with clk(t), a clock that stops at each freeze; only the speaker uses the real t.
import sys, math, importlib
sys.path.insert(0, r"D:/clawde-factory/town/engine")
importlib.invalidate_caches()
import blocky as B, sets as S
importlib.reload(B); importlib.reload(S)
import bpy
from mathutils import Vector

FPS = 30
END = 57.6
TOTAL = int(round(END * FPS))
MARKER = "Theo_torso"

# (freeze, unfreeze) times in s, from voice/words.json
FZ = [(1.74, 2.56), (7.05, 10.9), (13.42, 17.85), (21.46, 27.05), (31.26, 45.64), (56.3, 99)]
SHOTS = [0.0, 1.72, 2.56, 3.38, 4.1, 5.15, 6.1, 7.0, 7.6, 8.68, 9.72, 10.9, 12.36, 13.36, 14.45, 15.6, 16.68, 17.86, 19.1, 20.34,
         21.4, 22.24, 23.1, 23.82, 24.84, 25.96, 27.06, 28.6, 30.42, 31.2, 31.96, 32.6, 33.54, 34.62, 35.44, 36.95, 38.12, 39.0,
         40.34, 41.54, 43.5, 45.6, 46.3, 47.3, 48.34, 49.95, 51.88, 53.98, 55.22, 56.28]
HITS = [(45.64, 1.2)]

def sm(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
def cl(x): return max(0.0, min(1.0, x))
lin = B.srgb
def rnd(i, k=0): return (math.sin(i * 127.1 + k * 311.7) * 43758.5453) % 1.0
def clk(t):
    """the clock of everybody except the speaker: stops during a freeze, goes on from there afterwards"""
    for a, b in FZ:
        if a <= t < b: return a
    return t - (45.64 - 31.26) if 45.64 <= t < 49.95 else t
def cold(t):
    for a, b in FZ:
        if a <= t < b: return sm((t - a) / 0.14)
    return 0.0
def flash(t):
    return max([math.exp(-(t - a) * 9) if 0 <= t - a < 1 else 0.0 for a, b in FZ])

# ---------------- build ----------------
CH, PROPS = {}, {}
NFOLK, NBAL, NFW = 14, 6, 7
NAMES = dict(theo="Theo", mom="Mom", teach="Teacher", ice="IceMan", rule="Rule", drummer="Drummer", trump="Trumpeter", singer="Singer")
KIDS = {"Theo", "Rule"} | {f"Folk{i}" for i in range(NFOLK) if i % 3 == 0}
BED, BED2, SCHOOL, PARK = 200.0, 230.0, 300.0, 600.0
CX = 1.2                                   # the ice cream cart on the street
TH = dict(shirt="#f08a2c", pants="#3b5b9a", skin="#8a5a3c", hair="#1d1a22", hair_style="spiky", top="hoodie", accent="#c8641a", kid=True)
_cols = ["#ff5fb4", "#4ad0ff", "#ffd84a", "#7dff6a", "#ff7a3a", "#c38bff"]

def build():
    B.wipe()
    st = B.col("Set"); pr = B.col("Props"); o = bpy.data.objects
    B.ground(st)
    for i, x in enumerate(range(-30, 41, 10)):
        B.house(st, x, 23, 7, 6, 4.2 + (i % 3) * 0.8, ["#9fc6e8", "#f2d27a", "#f4a3a3", "#c7e3a6", "#e8b98a", "#b9a6e0"][i % 6], ["#a8453a", "#4a5a7a", "#6a4a3a"][i % 3], face=-1)
        B.tree(st, x + 5.0, 19.5, 0.9)
        B.house(st, x + 5, 1, 7, 6, 4.6, ["#e8b98a", "#c7e3a6", "#9fc6e8", "#f2d27a"][i % 4], ["#4a5a7a", "#a8453a"][i % 2], face=1)
    S.bedroom(BED); n0 = set(o.keys()); S.bedroom(BED2)
    for k in set(o.keys()) - n0:
        if k.startswith("bed_blanket"): o[k].data.materials[0] = B.mat("blanketMom", "#7a5ab5", 0.85)
        if k.startswith("bed_rug"): o[k].data.materials[0] = B.mat("rugMom", "#e8b04a", 0.9)
    S.classroom(SCHOOL); S.park(PARK); S.stage(PARK, 13.0)
    for n in list(o):
        if n.name.startswith(("Kite", "kite", "Cake", "cake_", "bed_can", "bed_shoe", "class_win", "stg_pod", "stg_seal", "class_apple")): n.hide_render = True
    for i, x in enumerate(range(-24, 25, 8)):     # houses behind the crowd, for the view from the stage
        B.house(st, PARK + x, -16, 6, 5, 4.4 + (i % 3) * 0.7, ["#9fc6e8", "#f2d27a", "#e8b98a", "#c7e3a6"][i % 4], ["#4a5a7a", "#a8453a"][i % 2], face=1)
    for k, (x, y) in enumerate(((-6.5, 9), (6.5, 9), (-6.5, 0.5), (6.5, 0.5))): S.lamp_post(f"PLamp{k}", PARK + x, y)
    for k in range(9):  # sums on the board (shapes only)
        B.block(f"class_chalk{k}", (0.3 + 0.2 * (k % 3), 0.02, 0.05), (SCHOOL - 1.5 + 1.4 * (k % 3), 3.29, 2.2 - 0.4 * (k // 3)), 0.0, B.mat("chalkWhite", "#f4f4ee", 0.9), coll=st)
    clock = B.empty("Clock", (SCHOOL + 3.1, 3.3, 2.3), coll=pr)   # the classroom clock
    B.block("ClockRim", (0.86, 0.06, 0.86), (0, 0, 0), 0.028, B.mat("doorBlue", "#3f6fb5", 0.5), clock, pr); B.block("ClockFace", (0.72, 0.06, 0.72), (0, -0.02, 0), 0.02, B.mat("paper", "#fbfbf6", 0.7), clock, pr)
    for nm, l, w in (("ClockH", 0.2, 0.05), ("ClockM", 0.3, 0.035)):
        p = B.empty(nm, (0, -0.06, 0), clock, pr); B.block(nm + "b", (w, 0.02, l), (0, 0, l / 2), 0.004, B.mat("metalDark", "#2a2a2e", 0.3), p, pr)
    B.world_sky(); B.sun(az=28, el=48, strength=2.8); B.render_setup(1080, 1920, 8)
    B.character("Theo", **TH)
    B.character("Mom", shirt="#3fa8a0", pants="#3d3d54", skin="#8a5a3c", hair="#1d1a22", hair_style="long", top="sweater", accent="#f4f1ea")
    B.character("Teacher", shirt="#7a5a9a", pants="#2a2d33", skin="#f3c9a3", hair="#a8451f", hair_style="bun", top="jacket", accent="#f4f1ea")
    B.character("IceMan", shirt="#f7f4ee", pants="#3b5b9a", skin="#b9805a", hair="#2a201a", hair_style="cap", top="jacket", accent="#f48fb1")
    B.character("Rule", shirt="#e2453c", pants="#2f4f8a", skin="#f3c9a3", hair="#3a2a20", hair_style="fringe", top="tee", kid=True)
    for nm, hs, sk, ac in (("Drummer", "cap", "#e0a77f", "#f2cf4a"), ("Trumpeter", "hat", "#8a5a3c", "#f2cf4a"), ("Singer", "curly", "#f3c9a3", "#f2cf4a")):
        B.character(nm, shirt="#c2263a", pants="#f4f1ea", skin=sk, hair="#2a201a", hair_style=hs, top="jacket", accent=ac)
    folks = [("#c25a3a", "#3b3f52", "#ffd9b8", "#d9a441", "long", "tee"), ("#5d9a5a", "#4a4d55", "#8a5a3c", "#1d1a22", "curly", "tee"),
             ("#3f6fb5", "#6b4a2a", "#e0a77f", "#3a2a20", "cap", "hoodie"), ("#e08ab0", "#3b5b9a", "#f3c9a3", "#c9a441", "bun", "jacket"),
             ("#f2b92c", "#2f4f8a", "#b9805a", "#1d1a22", "spiky", "tee"), ("#8a5a3c", "#3d3d44", "#ffd9b8", "#7a4a2a", "fringe", "sweater"),
             ("#e8c45a", "#5d3a7a", "#8a5a3c", "#2a201a", "long", "dress"), ("#4a9a8a", "#2a2d33", "#f3c9a3", "#5a3b2a", "fringe", "jacket")]
    for i in range(NFOLK):
        sh, pa, sk, ha, hs, tp = folks[i % 8]
        B.character(f"Folk{i}", shirt=sh, pants=pa, skin=sk, hair=ha, hair_style=hs, top=tp, kid=(i % 3 == 0), accent=["#f4f1ea", "#f2cf4a", "#e2453c", "#3f9fd5"][i % 4])
    S.cat("Cat", 0, -500); S.dog("Dog"); S.duck("Duck"); S.duck_wings("Duck"); S.ice_cart("Cart", CX, 17.5)
    S.car("CarA", "#e2453c"); S.car("CarB", "#3f9fd5"); S.tall_cone("Cone"); S.party_hat("PHat", o["Theo_neck"])
    for k in range(NBAL): S.balloon(f"Bal{k}", ["#e2453c", "#f2cf4a", "#3f9fd5", "#5dbf8a", "#9a6ad5", "#f48fb1"][k])
    for k in range(NFW): S.firework(f"FW{k}", _cols[k % 6])
    S.drum("Drum"); o["Drum"].parent = o["Drummer"]; o["Drum"].location = (0, -0.46, 0.98)
    S.trumpet("Trumpet"); o["Trumpet"].parent = o["Trumpeter_neck"]; o["Trumpet"].location = (0, -0.22, 0.12)
    B.block("Apple", (0.17, 0.17, 0.17), (0, -500, -60), 0.07, B.mat("apple", "#d4302c", 0.3), coll=pr, segs=4)
    B.block("AppleStem", (0.02, 0.02, 0.07), (0, 0, 0.11), 0.005, B.mat("wood", "#8a5a34", 0.6), o["Apple"], pr)
    B.block("AppleBite", (0.1, 0.1, 0.11), (0.05, -0.06, 0.02), 0.045, B.mat("appleIn", "#fff3cf", 0.6), o["Apple"], pr, segs=4)
    S.hand_prop("Pencil", "pencil"); o["Pencil"].parent = o["Theo_shoulderR"]; o["Pencil"].location = (0, -0.1, -0.7)
    plane = B.empty("Plane", (0, -500, -60), coll=pr)
    for sx in (-1, 1): B.block(f"Plane{sx}", (0.16, 0.4, 0.012), (sx * 0.075, 0, 0), 0, B.mat("paper", "#fbfbf6", 0.7), plane, pr).rotation_euler[1] = -0.35 * sx
    B.block("PlaneK", (0.015, 0.4, 0.1), (0, 0, -0.06), 0, B.mat("paper", "#fbfbf6", 0.7), plane, pr)
    for k in range(6): B.block(f"Paper{k}", (0.32, 0.42, 0.008), (SCHOOL - 1.0 + (k % 3) * 1.6, 0.36 - (k // 3) * 1.5, 0.736), 0, B.mat("paper", "#fbfbf6", 0.7), coll=pr)
    # duvets: one lump over the body, moved and stretched per shot
    B.block("CoverT", (1.5, 1.6, 0.5), (0, -500, -60), 0.16, B.mat("blanket", "#e2453c", 0.85), coll=pr, segs=4)
    B.block("CoverM", (1.7, 2.0, 0.56), (0, -500, -60), 0.18, B.mat("blanketMom", "#7a5ab5", 0.85), coll=pr, segs=4)
    for k in range(6): B.block(f"Smoke{k}", (0.3, 0.3, 0.26), (0, -500, -60), 0.12, B.mat("dust", "#e6e6e6", 0.95), coll=pr, segs=4)
    F = bpy.data.lights.new("FwLight", "POINT"); F.energy = 0; F.shadow_soft_size = 3.0; F.color = B.srgb("#ffe6f0")
    K = bpy.data.lights.new("KeyN", "AREA"); K.energy = 0; K.size = 2.5; K.color = B.srgb("#ffe2bd")
    for nm, L in (("FwLight", F), ("KeyN", K)):
        if hasattr(L, "use_custom_distance"): L.use_custom_distance = True; L.cutoff_distance = 60 if nm == "FwLight" else 30
        q = bpy.data.objects.new(nm, L); pr.objects.link(q)
    reconnect()

PLACED = ["Cat", "Dog", "Duck", "CarA", "CarB", "Cone", "Apple", "Plane", "CoverT", "CoverM"] + [f"Bal{k}" for k in range(NBAL)] + [f"FW{k}" for k in range(NFW)] + [f"Smoke{k}" for k in range(6)]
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
    for n in PLACED + ["Sun", "FwLight", "KeyN", "PHat", "Pencil", "ClockH", "ClockM", "stg_mic", "stg_micPole", "Duck_wing1", "Duck_wing-1"] + [f"Cone_sc{k}" for k in range(9)]:
        PROPS[n] = o[n]

def show(name, on):
    o = PROPS[name]
    for c in [o] + list(o.children_recursive): c.hide_render = not on

# ---------------- world ----------------
DAY = dict(hor="#cfe8ff", top="#4a90e2", s=1.35, sun=2.8, sunc="#fff4e2", exp=-0.35)
DAYC = dict(hor="#9fcdf2", top="#2f68b8", s=1.4, sun=2.0, sunc="#9fc8ff", exp=-0.08)
NIGHT = dict(hor="#28305e", top="#070a1e", s=0.6, sun=0.25, sunc="#9fb4ff", exp=0.05)
NIGHTC = dict(hor="#2f5a94", top="#0a1c44", s=0.85, sun=0.5, sunc="#8fc0ff", exp=0.0)
def set_world(a, b, k, fl):
    mix = lambda x, y: x + (y - x) * k
    mc = lambda x, y: tuple(mix(p, q) for p, q in zip(lin(x), lin(y)))
    nt = bpy.context.scene.world.node_tree
    rp = next(n for n in nt.nodes if n.type == "VALTORGB"); bg = next(n for n in nt.nodes if n.type == "BACKGROUND")
    rp.color_ramp.elements[0].color = (*mc(a["hor"], b["hor"]), 1); rp.color_ramp.elements[1].color = (*mc(a["top"], b["top"]), 1)
    bg.inputs["Strength"].default_value = mix(a["s"], b["s"])
    s = PROPS["Sun"]; s.data.energy = mix(a["sun"], b["sun"]); s.data.color = mc(a["sunc"], b["sunc"])
    bpy.context.scene.view_settings.exposure = mix(a["exp"], b["exp"]) + 0.75 * fl
    for l in bpy.data.lights:
        if l.name.startswith(("bed_lamp", "class_lamp")): l.color = mc("#fff2dc", "#8fc6ff")
    PROPS["KeyN"].data.color = mc("#ffe2bd", "#a8d4ff")

# ---------------- poses ----------------
def pose(ch, arms=(0, 0), legs=(0, 0), head=(0, 0), arms_out=(0, 0)):
    """(L, R) in degrees; arms_out positive = away from the body"""
    B.pose(ch, arms, legs, head, (-arms_out[0], -arms_out[1]))
def place(ch, x, y, z=0.0, face=None, lock=False):
    r = ch["root"]; r.location = (x, y, z); r.scale = ((0.78 if ch["name"] in KIDS else 1.0),) * 3
    ch["target"] = face; ch["seated"] = lock
    d = Vector(face) - Vector((x, y, z)) if face is not None else None
    r.rotation_euler = (0, 0, math.atan2(d.x, -d.y) if d is not None and d.length > 1e-6 else 0)
def cheat_to_camera(k=0.65):
    cp = bpy.context.scene.camera.location
    for ch in CH.values():
        if ch["root"].location.z < -10 or ch.get("target") is None or ch.get("seated"): continue
        r = ch["root"]; dc = cp - r.location; ac = math.atan2(dc.x, -dc.y)
        dd = (r.rotation_euler[2] - ac + math.pi) % (2 * math.pi) - math.pi
        r.rotation_euler[2] = ac + dd * (1 - k); ch["neck"].rotation_euler[2] += dd * (1 - k) * -0.4
def expr(ch, e): B.set_expr(ch, e)
def say(ch, t, a="grin", b="smile"): expr(ch, a if math.sin(t * 26) > -0.35 else b)
def idle(ch, t, seed=0):
    a = math.sin(t * 1.6 + seed); pose(ch, arms=(a * 3, -a * 3), head=(0, math.sin(t * 0.9 + seed) * 4), arms_out=(5, 5))
def walk(ch, t, speed=1.0, amp=28):
    p = math.sin(t * 8 * speed); pose(ch, arms=(-amp * p, amp * p), legs=(amp * p, -amp * p))
def lie(ch, x, y, z, turn=0):
    r = ch["root"]; r.location = (x, y, z); r.scale = ((0.78 if ch["name"] in KIDS else 1.0),) * 3
    r.rotation_euler = (math.radians(-90), 0, 0); ch["seated"] = True; ch["target"] = None; pose(ch, head=(0, turn))
def in_hand(prop, ch, side, up=0.0):
    """put a loose prop at a hand (side 0 = L, 1 = R), upright"""
    bpy.context.view_layer.update()
    p = ch["arms"][side].matrix_world @ Vector((0, -0.12, -0.7)); PROPS[prop].location = p + Vector((0, 0, up))

# ---------------- camera ----------------
def shake(t):
    for ts, a in HITS:
        u = t - ts
        if 0 <= u < 0.5: q = 0.045 * a * math.exp(-u * 8); return Vector((q * math.sin(u * 95), 0, q * math.cos(u * 80)))
    return Vector((0, 0, 0))
def cam(pos, look, lens, t, t0, push=0.05, orbit=0.0):
    """push in along the line of sight; orbit (degrees per second) circles the subject: the frozen-moment look"""
    u = t - t0; k = 1 - push * sm(u / 3.0); p, l = Vector(pos), Vector(look); s = shake(t)
    d = (p - l) * k; a = math.radians(orbit * u); d = Vector((d.x * math.cos(a) - d.y * math.sin(a), d.x * math.sin(a) + d.y * math.cos(a), d.z))
    B.camera(tuple(l + d + s), tuple(l + s), lens)
def shot_of(t):
    i = 0
    while i + 1 < len(SHOTS) and t >= SHOTS[i + 1]: i += 1
    return i + 1, SHOTS[i]

# ---------------- per-frame ----------------
def state(f):
    _state(f); cheat_to_camera()
    k = PROPS["KeyN"]; c = bpy.context.scene.camera   # a soft key beside the lens for the night scenes
    k.location = c.location + Vector((1.2, 0, 1.6)); k.rotation_euler = c.rotation_euler

def _state(f):
    t = f / FPS; n, t0 = shot_of(t); T = clk(t)
    for ch in CH.values():
        ch["root"].location = (0, -500, -50); ch["root"].rotation_euler = (0, 0, 0); ch["seated"] = False; ch["target"] = None
        expr(ch, "smile"); pose(ch)
    for k in PLACED: PROPS[k].location = (0, -500, -60); PROPS[k].rotation_euler = (0, 0, 0)
    for p in ("PHat", "Pencil"): show(p, False)
    night = 27 <= n <= 45
    set_world(NIGHT if night else DAY, NIGHTC if night else DAYC, cold(t), flash(t))
    PROPS["FwLight"].data.energy = 0; PROPS["KeyN"].data.energy = 130 if night else 0
    if n <= 4: _rule(t, T, n, t0)
    elif n <= 11: _monday(t, T, n, t0)
    elif n <= 17: _school(t, T, n, t0)
    elif n <= 26: _street(t, T, n, t0)
    elif n <= 45: _night(t, T, n, t0)
    else: _birthday(t, T, n, t0)

def dog_leap(x, y, u, rz, s=1.6):
    d = PROPS["Dog"]; d.location = (x, y, 0.1 + 0.75 * math.sin(math.pi * cl(u))); d.rotation_euler = (math.radians(-22 * math.cos(math.pi * cl(u))), 0, rz); d.scale = (s,) * 3

def _rule(t, T, n, t0):
    R, a, b = CH["rule"], CH["f7"], CH["f6"]
    if n <= 2:
        place(R, -9.95, 17.0, 0.1, face=(-9.9, 12, 1)); place(a, -11.15 + 0.35 * T, 18.2, 0.1, face=(-8, 16.5, 1)); walk(a, T, 1.0, 34); expr(a, "grin")
        place(b, -8.5, 18.0, 0.1, face=(-9.4, 13, 1)); w = math.sin(T * 13); pose(b, arms_out=(8, 140 + 20 * w), head=(0, 8)); expr(b, "happy")
        dog_leap(-8.4 - 0.25 * T, 16.3, (T - 1.1) / 1.2, math.radians(-65), 1.2)
        if n == 1:
            pose(R, arms=(10, 10), arms_out=(20, 60 + 12 * math.sin(t * 9)), head=(0, 6 * math.sin(t * 5))); say(R, t)
            cam((-9.8, 12.4, 1.55), (-9.85, 17.2, 1.05), 24, t, t0, 0.08)
        else:
            pose(R, arms_out=(32, 32), head=(0, 22 * math.sin((t - t0) * 7))); expr(R, "shock")
            cam((-9.5, 12.6, 1.5), (-9.85, 17.4, 1.05), 24, t, t0, 0.1, 9)
    elif n == 3:
        for k, (i, x) in enumerate(((1, 18.9), (3, 20.0), (2, 21.1))):
            c = CH[f"f{i}"]; place(c, x, 18.2 - 0.35 * (k == 1), 0.1, face=(20, 12, 1)); u = sm((t - 2.66 - 0.08 * k) / 0.2)
            pose(c, arms=(128 * u, 128 * u), arms_out=(70 * u, 70 * u), head=(0, 12 * math.sin(t * 12 + k))); expr(c, "shock" if k != 1 else "worried")
        cam((20.1, 13.6, 1.5), (20.0, 18.0, 1.15), 24, t, t0, 0.1)
    else:
        c = CH["theo"]; place(c, -20, 17.8, 0.1, face=(-20, 13, 1)); pose(c, arms_out=(150 + 8 * math.sin(t * 9), 6), arms=(0, 0), head=(0, 8 * math.sin(t * 6))); expr(c, "grin")
        cam((-19.8, 15.4, 1.25), (-19.95, 17.8, 1.12), 28, t, t0, 0.14)

def cover(which, x, y, z, sy=1.0, sz=1.0):
    o = PROPS[which]; o.location = (x, y, z); o.scale = (1, sy, sz)
def _monday(t, T, n, t0):
    Th, M, ct = CH["theo"], CH["mom"], PROPS["Cat"]; bx = BED - 1.8
    lie(Th, bx, 1.42, 0.9); expr(Th, "happy")
    cover("CoverT", bx, 1.5 + (0.1 * sm((t - 9.95) / 0.4) if n == 11 else 0), 0.93)
    place(M, BED + 0.75, 1.5, 0, face=(BED - 1.6, 0.2, 1))
    if n <= 5: M["root"].location.x += 0.9 * (1 - sm((t - 4.1) / 0.7)); walk(M, t, 1.0, 26) if t < 4.8 else idle(M, t); expr(M, "smile")
    else: pose(M, arms_out=(58 + 14 * math.sin(T * 14), 58 - 14 * math.sin(T * 14)), head=(5, 0)); expr(M, "shock")
    u = cl((T - 6.45) / 1.15)                      # the cat's jump from the rug to the bed
    ct.scale = (1.5,) * 3; ct.location = (BED + 0.55 - 1.7 * u, 0.15 + 0.3 * u, 0.02 + 0.95 * u + 0.75 * math.sin(math.pi * u)); ct.rotation_euler = (math.radians(-24 * math.cos(math.pi * u)) if u > 0 else 0, 0, math.radians(-62))
    if n == 5: cam((BED - 0.2, -3.2, 2.65), (BED - 0.6, 1.7, 0.85), 22, t, t0, 0.07)
    elif n == 6: cam((BED + 0.45, -0.75, 1.5), (BED + 0.75, 1.5, 1.45), 25, t, t0, 0.14)
    elif n == 7:
        Th["neck"].rotation_euler[2] = math.radians(14 * math.sin((t - 6.1) * 4))
        if 6.14 < t < 6.8: say(Th, t, "neutral", "happy")
        cam((bx + 0.35, 1.2, 2.35), (bx, 2.5, 1.0), 25, t, t0, 0.12)
    elif n == 8: cam((BED - 0.2, -3.4, 2.1), (BED - 0.45, 1.4, 1.05), 22, t, t0, 0.06, 10)
    elif n == 9: ct.location = (0, -500, -60); cam((BED + 0.25, -0.55, 1.45), (BED + 0.75, 1.5, 1.42), 25, t, t0, 0.08, 20)
    elif n == 10:
        c = Vector(ct.location) + Vector((0, 0, 0.3)); M["root"].location = (0, -500, -50)
        cam(tuple(c + Vector((-0.5, -1.75, 0.15))), tuple(c), 26, t, t0, 0.06, 26)
    else:
        Th["neck"].rotation_euler[2] = math.radians(-22 * sm((t - 9.9) / 0.4)); M["root"].location = (0, -500, -50)
        ct.location = (0, -500, -60); cam((bx + 0.4, 1.25, 2.6), (bx, 2.4, 1.0), 25, t, t0, 0.12)

DESK = [(SCHOOL - 1.0 + 1.6 * k, 1.02 - 1.5 * r) for r in range(2) for k in range(3)]
def _school(t, T, n, t0):
    Th, Te = CH["theo"], CH["teach"]; X = SCHOOL; ap = PROPS["Apple"]; tx, ty = DESK[4]
    PROPS["ClockM"].rotation_euler = (0, math.radians(-12 + 3 * (T - 10.9)), 0); PROPS["ClockH"].rotation_euler = (0, math.radians(58), 0)
    ap.location = (X - 2.0, 1.85, 0.95); ap.scale = (1, 1, 1); bpy.data.objects["AppleBite"].hide_render = True
    place(Te, X - 2.55, 2.75, 0, face=(X - 1, -2, 1)); pose(Te, arms_out=(6, 148 + 10 * math.sin(T * 8)), head=(0, 10)); expr(Te, "grin")
    for q, i in enumerate((0, 3, 6, 9, None, 12)):   # the class: each one stops in the middle of something
        if i is None: continue
        c = CH[f"f{i}"]; x, y = DESK[q]; place(c, x, y, 0, face=(x * 0.7 + X * 0.3, -6, 1)); s = math.sin(T * 15 + q * 2)
        if q in (0, 5): pose(c, arms=(48, 60 + 5 * s), arms_out=(-8, -14), head=(20, 4 * s)); expr(c, "worried")
        elif q == 1: pose(c, arms_out=(140 + 6 * s, 140 - 6 * s), head=(-12, 0)); expr(c, "shock")      # a giant yawn
        elif q == 2: pose(c, arms=(120, 20), arms_out=(10, 10), head=(-4, 18)); expr(c, "grin")           # just threw a paper plane
        else: pose(c, arms=(60, 60), arms_out=(-30, -30), head=(8, 12 * s)); expr(c, "angry")
    p = PROPS["Plane"]; u = cl((T - 12.4) / 1.7); p.location = (X + 2.0 - 2.4 * u, -0.1 - 0.3 * u, 1.45 + 0.5 * math.sin(math.pi * u)); p.rotation_euler = (math.radians(8), 0.2, math.radians(-75)); p.scale = (1.4,) * 3
    if n < 13: p.location = (0, -500, -60)
    place(Th, tx, ty, 0, face=(tx, -6, 1)); s = math.sin(t * 22)
    if n == 12:
        show("Pencil", True); pose(Th, arms=(45, 58 + 4 * s), arms_out=(-8, -12), head=(18 if t < 11.8 else 0, 12 * math.sin(t * 9))); expr(Th, "worried")
        cam((X - 0.3, -5.0, 2.15), (X - 0.25, 1.0, 1.3), 23, t, t0, 0.08)
    elif n == 13:
        pose(Th, arms=(30, 0), arms_out=(4, 155 + 8 * s), head=(-4, 0)); say(Th, t, "grin", "shock"); cam((tx + 0.25, -2.75, 1.4), (tx, ty, 1.22), 26, t, t0, 0.12)
    elif n == 14:
        pose(Th, arms_out=(25, 25), head=(0, 26 * math.sin((t - t0) * 6))); expr(Th, "grin"); cam((X + 0.2, -4.9, 1.9), (X - 0.25, 0.8, 1.2), 23, t, t0, 0.05, 9)
    elif n == 15:
        Th["root"].location = (0, -500, -50); cam((X + 0.9, -2.15, 1.75), (X + 1.0, 0.8, 1.25), 25, t, t0, 0.08, 16)
    elif n == 16:
        show("Pencil", True); pose(Th, arms=(40, 58 + 6 * s), arms_out=(-8, -12 + 5 * s), head=(22, 6 * math.sin(t * 8))); expr(Th, "happy" if t > 16.3 else "grin")
        cam((tx - 0.45, -2.7, 1.5), (tx, ty, 1.05), 26, t, t0, 0.12)
    else:
        bx, by = X - 1.45, 2.35; place(Th, bx, by, 0, face=(bx - 0.1, -4, 1)); eat = sm((t - 16.75) / 0.3); bite = t > 17.2
        pose(Th, arms=(6, 112 * eat), arms_out=(8, 40 * eat), head=(6 * abs(math.sin(t * 14)) if bite else 0, -6)); expr(Th, "happy" if bite else "grin")
        for i in (0, 3): CH[f"f{i}"]["root"].location = (0, -500, -50)
        if eat > 0.05: in_hand("Apple", Th, 1); bpy.data.objects["AppleBite"].hide_render = not bite
        p.location = (0, -500, -60); cam((X - 1.75, -1.0, 1.55), (X - 1.95, 2.5, 1.3), 25, t, t0, 0.1)

def _street(t, T, n, t0):
    Th, Ic = CH["theo"], CH["ice"]; a, b = PROPS["CarA"], PROPS["CarB"]; D = PROPS["Duck"]
    place(Ic, CX + 0.1, 18.45, 0.1, face=(CX, 12, 1)); s = math.sin(T * 12)
    pose(Ic, arms_out=(70 + 12 * s, 6) if T > 19.1 else (6, 6), head=(0, 12 * math.sin(T * 8) if T > 19 else 0)); expr(Ic, "worried" if T > 19.1 else "smile")
    a.location = (-8.2 + 2.4 * (T - 18.5), 13.4, 0.02); a.rotation_euler = (0, 0, math.radians(-90)); b.location = (13.2 - 2.4 * (T - 18.5), 10.4, 0.02); b.rotation_euler = (0, 0, math.radians(90))
    for k in range(6):
        w = ((T * 1.3 + k / 6) % 1); o = PROPS[f"Smoke{k}"]; o.location = (a.location.x - 2.2 - 1.3 * w, 13.1 + 0.2 * rnd(k), 0.4 + 0.5 * w); o.scale = (0.4 + 0.9 * w,) * 3
    dog_leap(3.3 - 1.2 * (T - 20.9), 15.9, (T - 20.9) / 1.15, math.radians(-75), 1.6)
    D.location = (-0.75 + 1.3 * (T - 21.0), 15.8, 2.5 + 0.12 * math.sin(T * 9)); D.rotation_euler = (math.radians(-8), 0, math.radians(62)); D.scale = (1.7,) * 3
    fl = math.radians(38 * math.sin(T * 24 + 0.9)); PROPS["Duck_wing1"].rotation_euler = (0, -fl, 0); PROPS["Duck_wing-1"].rotation_euler = (0, fl, 0)
    if n < 21: D.location = (0, -500, -60); PROPS["Dog"].location = (0, -500, -60)
    c6 = CH["f5"]; place(c6, CX + 3.1 - 0.5 * (T - 21), 18.4, 0.1, face=(CX, 16, 1)); walk(c6, T, 1, 32); expr(c6, "grin")
    if n == 18:
        r = cl((t - 17.9) / 1.1); place(Th, CX - 3.0 + 1.9 * r, 16.5, 0.1, face=(CX, 15.5, 1)); walk(Th, t, 1.9, 42); expr(Th, "grin"); cam((CX - 0.9, 10.9, 1.9), (CX - 0.45, 17.4, 1.4), 24, t, t0, 0.07)
    elif n == 19:
        a.location = b.location = (0, -500, -60); cam((CX + 0.2, 14.6, 1.95), (CX + 0.1, 18.3, 1.55), 24, t, t0, 0.1)
    elif n == 20:
        place(Th, CX - 1.1, 16.5, 0.1, face=(CX - 1, 11, 1)); s = math.sin(t * 14); pose(Th, arms_out=(120 + 14 * s, 120 - 14 * s), head=(-5, 0)); say(Th, t, "grin", "shock")
        a.location = (0, -500, -60); cam((CX - 0.85, 14.3, 1.35), (CX - 1.05, 16.5, 1.25), 25, t, t0, 0.12)
    elif n == 21:
        place(Th, CX - 1.1, 16.5, 0.1, face=(CX - 1, 11, 1)); pose(Th, arms_out=(120, 120)); expr(Th, "grin"); b.location = (0, -500, -60)
        cam((CX - 1.3, 8.6, 2.3), (CX - 0.75, 16.4, 1.75), 22, t, t0, 0.08, 7)
    elif n == 22:
        b.location = (0, -500, -60); p = a.location; cam((p.x + 2.2, 8.9, 1.5), (p.x - 0.3, 13.4, 0.95), 23, t, t0, 0.08, 14)
    elif n == 23:
        a.location = b.location = (0, -500, -60); p = PROPS["Dog"].location; cam((p.x + 0.3, 13.6, 1.0), (p.x, 15.9, p.z + 0.6), 27, t, t0, 0.08, 24)
    elif n == 24:
        a.location = b.location = PROPS["Dog"].location = (0, -500, -60); p = D.location; cam((p.x - 0.5, 13.75, 2.35), (p.x, 15.8, p.z + 0.5), 25, t, t0, 0.08, 26)
        place(Th, -0.3, 17.6, 0.1, face=(-0.3, 12, 1)); pose(Th, arms_out=(8, 8), head=(-26, 0)); expr(Th, "shock")
    else:
        a.location = b.location = D.location = (0, -500, -60); co = PROPS["Cone"]; k9 = (t - 24.95) / 0.17; s = math.sin(t * 5)
        place(Th, CX - 0.15 if n == 25 else CX - 1.25, 16.45, 0.1, face=(CX - 0.2 if n == 25 else CX - 1.2, 11, 1))
        if n == 25: cam((CX + 0.35, 13.2, 1.75), (CX - 0.05, 17.0, 1.5), 24, t, t0, 0.1)
        else: cam((CX - 1.0, 13.4, 1.3), (CX - 1.2, 16.4, 1.55), 25, t, t0, 0.1)
        for k in range(9): q = 1.0 if n == 26 else max(0.001, sm(k9 - k)); PROPS[f"Cone_sc{k}"].scale = (q,) * 3
        pose(Th, arms=(0 if n == 26 else 70 + 22 * math.sin(t * 18), 78), arms_out=(130 + 14 * math.sin(t * 13) if n == 26 else 0, 14), head=(-8 if n == 26 else -2, -8)); expr(Th, "grin" if n == 26 or t < 25.5 else "happy")
        cheat_to_camera(); in_hand("Cone", Th, 1, 0.06); Th["seated"] = True
        co.rotation_euler = (0.02 * s, math.radians(3.5) * s, 0)

# ---------------- the fireworks night ----------------
SPOTS = [(-2.5, 24, 14), (4.5, 25, 17), (-5.5, 23, 18.5), (1.2, 24, 19.5), (6.2, 23, 12.5), (-6.5, 25, 12), (0, 24, 15.5)]
BURSTS = [(26.75, 0), (27.4, 1), (28.1, 2), (28.8, 3), (29.5, 4), (30.05, 5), (30.5, 3), (30.75, 0), (30.95, 1), (31.05, 5)]
for _i in range(12): BURSTS.append((31.28 + 0.34 * _i, (6, 4, 2, 0, 3, 1, 5)[_i % 7]))
def fireworks(T):
    fl = 0.0
    for k in range(NFW):
        best = [(ts, i) for i, (ts, p) in enumerate(BURSTS) if i % NFW == k and ts <= T < ts + 1.9]
        if not best: continue
        ts, i = best[-1]; u = T - ts; p = SPOTS[BURSTS[i][1]]; o = PROPS[f"FW{k}"]; r = 4.0 * (1 - (1 - min(1.0, u / 0.7)) ** 3) + 0.4
        o.location = (PARK + p[0], p[1], p[2] - 0.9 * u * u); o.scale = (r, r, r)
        m = bpy.data.materials[f"fw_FW{k}"].node_tree.nodes["Principled BSDF"]
        for q in ("Emission Color", "Base Color"): m.inputs[q].default_value = (*lin(_cols[i % 6]), 1)
        m.inputs["Emission Strength"].default_value = 9.0 * (1 - sm((u - 0.45) / 1.4)); fl += 1 - sm(u / 0.9)
    L = PROPS["FwLight"]; L.location = (PARK, 6, 14); L.data.energy = 5000 * min(2.5, fl)
CROWD = [(-1.5, 4.0), (1.6, 4.2), (-2.5, 4.9), (2.6, 3.4), (-3.5, 3.7), (3.6, 4.7), (-1.6, 5.8), (1.7, 6.0), (-2.8, 6.8), (2.9, 6.6), (-4.0, 5.6), (4.2, 6.3), (-1.9, 7.6), (2.0, 7.8)]
def crowd(T, mood=None, keep=None):
    for i, (x, y) in enumerate(CROWD):
        if keep and not keep(i): continue
        c = CH[f"f{i}"]; place(c, PARK + x, y, 0, face=(PARK + x * 0.5, 14, 2)); s = math.sin(T * 7 + i * 1.9)
        if i % 4 == 0: pose(c, arms_out=(145 + 12 * s, 145 - 12 * s), head=(-12, 0))
        elif i % 4 == 1: pose(c, arms=(8, 70), arms_out=(6, -6), head=(-8, 10 * s))
        elif i % 4 == 2: pose(c, arms=(60 + 8 * s, 60 - 8 * s), arms_out=(-28, -28), head=(-6, 0))
        else: pose(c, arms_out=(8, 150 + 10 * s), head=(-10, 6 * s))
        c["root"].location.z = 0.06 * abs(math.sin(T * 7 + i)); expr(c, mood or ["grin", "happy", "shock", "grin", "smile"][i % 5])
    for k in range(NBAL):
        i = (0, 3, 7, 8, 11, 12)[k]
        if keep and not keep(i): continue
        x, y = CROWD[i]; o = PROPS[f"Bal{k}"]; o.location = (PARK + x + 0.5, y - 0.1, 0.95 + (0.25 if i % 3 else 0)); o.rotation_euler = (0.1 * math.sin(T * 1.7 + k), 0.16 * math.sin(T * 1.3 + k * 2), 0); o.scale = (1.25,) * 3
def band(T, singer=True):
    s = math.sin(T * 15)
    for k, x, y in (("drummer", -1.75, 12.0), ("trump", 1.75, 12.0), ("singer", 0, 12.25)):
        if k == "singer" and not singer: continue
        place(CH[k], PARK + x, y, 0.8 + 0.05 * abs(math.sin(T * 7.5 + x)), face=(PARK + x * 0.6, 0, 1.5))
    pose(CH["drummer"], arms=(58 + 22 * s, 58 - 22 * s), arms_out=(-8, -8), head=(5 * s, 8)); expr(CH["drummer"], "grin")
    pose(CH["trump"], arms=(98, 98), arms_out=(-22, -22), head=(-6 + 4 * s, 0)); expr(CH["trump"], "happy")
    pose(CH["singer"], arms_out=(95 + 10 * s, 130 - 10 * s), head=(-4, 8 * math.sin(T * 5))); expr(CH["singer"], "shock")
def mic(z): PROPS["stg_mic"].location = (PARK, 11.8, z); PROPS["stg_micPole"].location = (PARK, 11.85, 0.8 + (z - 0.8) / 2); PROPS["stg_micPole"].scale = (1, 1, (z - 0.85) / 0.4)
def _night(t, T, n, t0):
    P = PARK; Th, M = CH["theo"], CH["mom"]; fireworks(T); mic(2.22 if n != 36 else 1.88); s = math.sin(t * 14)
    mx, hx, y = P - 0.5, P + 0.62, 1.8
    place(M, mx, y, 0, face=(mx, -9, 1)); pose(M, arms_out=(7, 78 + 8 * math.sin(T * 6)), head=(0, -14))
    if T < 30.4: say(M, T)
    else: expr(M, "grin")
    place(Th, hx, y - 0.05, 0, face=(hx, -9, 1))
    crowd(T, None, (lambda i: abs(CROWD[i][0]) > 1.55) if n in (28, 29, 39, 40, 41, 45) else None); band(T, n != 36)
    if n in (27, 30):
        for c in (M, Th): c["target"] = (c["root"].location.x, 14, 2)
        if n == 27: pose(M, arms_out=(8, 8), head=(-8, 0)); pose(Th, arms_out=(140 + 10 * s, 140 - 10 * s), head=(-8, 0)); expr(Th, "grin")
        else: pose(Th, arms_out=(30, 30), head=(0, 11 * s)); expr(Th, "grin")
        cam((P + 0.3, -4.6, 1.7), (P, 13.0, 6.3), 20, t, t0, 0.05, 0 if n == 27 else 5)
    elif n == 28:
        pose(Th, arms_out=(10, 10), head=(-6, 20)); expr(Th, "worried" if t > 29.2 else "happy"); cam((P + 0.1, -2.6, 1.6), (P + 0.05, 1.8, 1.4), 24, t, t0, 0.1)
    elif n == 29:
        pose(Th, arms_out=(125 + 12 * s, 125 - 12 * s), head=(-4, 0)); say(Th, t, "grin", "shock"); cam((hx + 0.2, -0.75, 1.35), (hx - 0.05, 1.8, 1.25), 25, t, t0, 0.12)
    elif n == 31: cam((P + 0.5, 7.5, 2.1), (P, 12.1, 2.05), 24, t, t0, 0.08, 14)
    elif n == 32:
        o = PROPS["Bal1"].location; cam((o.x - 1.2, 0.2, 1.7), (o.x - 0.15, o.y, 2.25), 24, t, t0, 0.08, 14)
        M["root"].location = Th["root"].location = (0, -500, -50)
    elif n == 33:
        M["root"].location = (0, -500, -50); place(Th, P + 0.1, 2.2, 0, face=(P, -6, 1)); Th["seated"] = True; Th["root"].rotation_euler = (0, 0, math.radians(158)); pose(Th, arms_out=(20, 20), head=(-24, 0))
        cam((P + 0.5, -0.4, 0.75), (P + 0.1, 12.0, 8.4), 20, t, t0, 0.04, 4)
    elif n == 34:
        pose(Th, arms=(62, 68), arms_out=(-40, -40), legs=(0, 14 * abs(math.sin(t * 11))), head=(0, 18 * math.sin(t * 4))); expr(Th, "neutral"); cam((P + 0.4, -2.2, 1.5), (P + 0.1, 1.9, 1.3), 24, t, t0, 0.08)
    elif n == 35:
        x, yy = P + CROWD[3][0], CROWD[3][1]; place(Th, x - 0.95, yy - 0.35, 0, face=(x - 0.7, -4, 1)); w = math.sin(t * 15)
        pose(Th, arms_out=(96 + 14 * w, 8), head=(0, 20)); expr(Th, "worried"); M["root"].location = (0, -500, -50); cam((x - 0.6, -0.1, 1.45), (x - 0.45, yy, 1.2), 24, t, t0, 0.08)
    elif n == 36:
        place(Th, P, 12.2, 0.8, face=(P, 0, 1.5)); pose(Th, arms_out=(60 + 12 * s, 60 - 12 * s), head=(0, 10 * math.sin(t * 6))); say(Th, t); M["root"].location = (0, -500, -50)
        for k in range(14): CH[f"f{k}"]["root"].location = (0, -500, -50)
        cam((P + 0.35, 8.9, 2.15), (P, 12.1, 2.0), 25, t, t0, 0.12)
    elif n == 37:
        Th["root"].location = (0, -500, -50); crowd(T, "neutral"); cam((P + 0.2, 10.6, 2.5), (P, 5.0, 1.1), 23, t, t0, 0.07, 8)
    elif n == 38:
        place(Th, P, 2.4, 0, face=(P, -8, 1)); pose(Th, arms_out=(5, 5), head=(10, 24 * math.sin((t - t0) * 2.6))); expr(Th, "sad"); M["root"].location = (P - 1.9, 1.4, 0)
        cam((P + 0.4, -7.4, 5.6), (P, 5.2, 1.2), 22, t, t0, -0.14)
    elif n == 39:
        pose(Th, arms=(4, 4), head=(12 + 3 * math.sin(t * 2), 5 * math.sin(t * 2.4))); expr(Th, "sad"); cam((hx + 0.15, -0.1, 1.2), (hx, 1.75, 1.2), 28, t, t0, 0.16)
    elif n == 40:
        u = sm((t - 41.7) / 0.5); pose(Th, arms_out=(5, 5 + 34 * u), head=(8, 14 * (1 - u) + 4)); expr(Th, "sad"); cam((P + 0.3, -1.9, 1.15), (P + 0.1, 1.8, 1.05), 25, t, t0, 0.14)
    elif n == 41:
        pose(Th, arms_out=(5, 39), head=(4 + 4 * math.sin(t * 5), 5 * math.sin(t * 3))); expr(Th, "worried" if math.sin(t * 13) > 0 else "sad"); cam((hx + 0.1, 0.0, 1.2), (hx - 0.05, 1.75, 1.2), 26, t, t0, 0.14)
    elif n in (42, 43):
        crowd(T, "grin")
        for c in (M, Th): c["target"] = (c["root"].location.x, 14, 2)
        pose(M, arms_out=(7, 150 + 10 * s), head=(-8, 0)); pose(Th, arms_out=(150 - 10 * s, 39), head=(-8, 0)); expr(Th, "shock" if n == 42 else "grin")
        if n == 42: cam((P - 0.3, -4.6, 1.5), (P, 13.0, 6.4), 20, t, t0, 0.05)
        else: cam((P - 0.4, 0.8, 1.0), (P, 22.0, 13.6), 22, t, t0, 0.05)
    elif n == 44: cam((P - 0.4, 7.6, 1.9), (P, 12.1, 2.05), 24, t, t0, 0.1)
    elif n == 45:
        q = sm((t - 48.6) / 0.3); pose(M, arms_out=(7 + 5 * q + 2 * math.sin(t * 12) * q, 8), head=(7, 20)); expr(M, "happy")
        pose(Th, arms_out=(8, 39 + 2 * math.sin(t * 12) * q), head=(-9, -20)); expr(Th, "happy" if t > 48.9 else "shock"); cam((P + 0.2, -1.9, 1.4), (P + 0.05, 1.8, 1.25), 24, t, t0, 0.12)

def _birthday(t, T, n, t0):
    Th, M = CH["theo"], CH["mom"]; X = BED2; bx = X - 1.8; show("PHat", True)
    lie(M, bx, 0.86, 0.94); expr(M, "happy"); pu = sm((t - 54.2) / 0.6); cover("CoverM", bx, 1.2 + 0.3 * pu, 0.97, 1.0 + 0.06 * pu, 1 + 0.15 * pu)
    w = math.sin(T * 17)
    place(Th, X + 0.05, 1.3, 0.34 * abs(math.sin((T - 51.9) * 6.6)), face=(X - 0.2, -5, 1)); pose(Th, arms_out=(145 + 14 * w, 145 - 14 * w), legs=(14 * w, -14 * w), head=(-4, 0)); say(Th, T, "grin", "happy")
    if n == 46:
        r = sm((t - 50.1) / 1.0); place(Th, X + 2.3 - 2.0 * r, 0.6 + 0.5 * r, 0.05 * abs(math.sin(t * 15)), face=(X - 1.4, -1.5, 1)); walk(Th, t, 1.9, 40); expr(Th, "grin"); cam((X - 0.3, -3.6, 1.85), (X - 0.7, 1.5, 1.0), 22, t, t0, 0.07)
    elif n == 47: cam((X - 0.3, -2.9, 1.6), (X - 0.65, 1.5, 1.1), 22, t, t0, 0.1)
    elif n == 48: M["neck"].rotation_euler[2] = math.radians(10 * math.sin(t * 5)); cam((bx + 0.5, 0.2, 2.55), (bx, 2.2, 1.0), 24, t, t0, 0.1)
    elif n == 49: say(M, t, "neutral", "happy"); cam((bx + 0.25, 1.35, 2.35), (bx, 2.5, 1.05), 26, t, t0, 0.14)
    else:
        Th["root"].location.z = 0.38; pose(Th, arms_out=(150, 128), legs=(22, -26), head=(-4, 0)); expr(Th, "shock")
        cam((X - 0.1, -1.9, 1.35), (X - 0.1, 1.3, 1.4), 24, t, t0, 0.1, 13)
