# "In This Town: Every Complaint Brings a Rain Cloud" - scene build + per-frame state, timed to voice/words.json
# (Adam, 1.35x). Run inside Blender (via town/tools/bl.py): build() once, then state(f) before each frame render.
import sys, math, importlib
sys.path.insert(0, r"D:/clawde-factory/town/engine")
importlib.invalidate_caches()
import blocky as B, sets as S
importlib.reload(B); importlib.reload(S)
import bpy
from mathutils import Vector

FPS = 30
END = 57.0
TOTAL = int(END * FPS)
MARKER = "Rosie_torso"

# word cues (s), from voice/words.json
W = dict(complain=1.0, cloud0=1.96, so=3.36, except_=5.13, monday=5.87, floppy=7.74, puff=8.28, drip=9.66, tuesday=10.48,
         hard=12.52, bigger=13.19, raining=14.26, mush=15.56, wednesday=16.66, shoes=18.14, bus=18.82, weather=19.44,
         kaboom=19.88, thunder=20.65, lightning=21.35, storm=22.36, saturday=24.5, everyone=26.58, rolled=28.18,
         soaked=30.04, kites=31.07, ran=31.9, rosie=32.89, sam=34.04, umbrella=35.52, maybe=36.35, tried=38.1, like=39.22,
         stopped=40.31, thanks=41.34, slowed=42.3, honestly=43.68, shrank1=45.98, shrank2=46.97, popped=47.62, sun=48.27,
         cheered=49.11, lay=49.84, perfect=52.14, smiled=53.4, yeah=54.22, sunny=54.94, puff2=55.81)

BOLTS = [19.9, 21.36, 28.7, 30.45, 33.1, 36.6, 39.0]

def sm(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)

def pop(t, tw, d=0.25):
    u = (t - tw) / d
    return math.sin(math.pi * u) if 0 <= u <= 1 else 0.0

def h01(i, k):
    """deterministic pseudo-random 0..1"""
    x = math.sin(i * 12.9898 + k * 78.233) * 43758.5453
    return x - math.floor(x)

# ---------------- Rosie's cloud over time: (scale, darkness 0..1, rain 0..1) ----------------
def cloud_state(t):
    if t < W["puff"]: return 0.0, 0.0, 0.0
    if t < W["bigger"]:
        return 0.45 * sm((t - W["puff"]) / 0.22) * (1 + 0.15 * pop(t, W["puff"], 0.3)), 0.0, 0.12 if t > W["drip"] - 0.1 else 0.0
    if t < W["raining"]:
        return 0.45 + 0.35 * sm((t - W["bigger"]) / 0.5), 0.3, 0.2
    if t < W["wednesday"]: return 0.8, 0.45, 0.75
    if t < W["kaboom"] - 0.05: return 0.85, 0.55, 0.5
    if t < 28.1: return 0.85 + 0.55 * sm((t - W["kaboom"] + 0.05) / 0.3), 1.0, 1.0
    if t < W["stopped"]: return 2.6, 1.0, 1.0
    if t < W["slowed"]: return 2.6, 0.7, 0.8
    if t < W["shrank1"]: return 2.6, 0.4, 0.25
    if t < W["popped"] + 0.12:
        s = 2.6
        if t >= W["shrank1"]: s = 2.6 - 1.1 * sm((t - W["shrank1"]) / 0.4)
        if t >= W["shrank2"]: s = 1.5 - 0.9 * sm((t - W["shrank2"]) / 0.4)
        if t >= W["popped"]: s = 0.6 * (1 + 0.6 * pop(t, W["popped"], 0.12)) if t < W["popped"] + 0.1 else 0.0
        return s, 0.2, 0.0
    if t < W["puff2"] - 0.05: return 0.0, 0.0, 0.0
    return 0.4 * sm((t - W["puff2"] + 0.05) / 0.2) * (1 + 0.2 * pop(t, W["puff2"], 0.3)), 0.0, 0.0

def bolt_on(t):
    return any(a <= t < a + 0.2 for a in BOLTS) and W["kaboom"] - 0.1 < t < W["stopped"]

def storm_k(t, outdoors):
    """how stormy the outdoor light is (0 sunny .. 1 dark)"""
    if not outdoors: return 0.0
    _, d, _ = cloud_state(t)
    return d

# ---------------- build ----------------
CH = {}
PROPS = {}
def build():
    B.wipe()
    st = B.col("Set")
    B.ground(st)
    for i, x in enumerate(range(-30, 31, 10)):
        B.house(st, x, 23, 7, 6, 4.2 + (i % 3) * 0.8, ["#f2d27a", "#9fc6e8", "#f4a3a3", "#c7e3a6", "#f4f1ea", "#e8b98a", "#b9a6e0"][i % 7], ["#a8453a", "#4a5a7a", "#6a4a3a"][i % 3], face=-1)
        B.tree(st, x + 5, 19.5, 0.9)
    for i, x in enumerate(range(-25, 26, 10)):
        B.house(st, x, 1, 7, 6, 4.6, ["#e8b98a", "#c7e3a6", "#9fc6e8", "#f2d27a", "#f4a3a3", "#f4f1ea"][i % 6], ["#4a5a7a", "#a8453a"][i % 2], face=1)
    S.classroom(300); S.kitchen(800); S.park(700)
    B.world_sky(); B.sun(az=200, el=50, strength=3.2); B.render_setup(1080, 1920, 8)
    CH["rosie"] = B.character("Rosie", shirt="#3f9fd5", pants="#5d3a7a", skin="#f3c9a3", hair="#c2552a", hair_style="long", top="jacket", accent="#f2cf4a", kid=True)
    CH["sam"] = B.character("Sam", shirt="#5dbf8a", pants="#3b3f52", skin="#8a5a3c", hair="#1d1a22", hair_style="cap", top="tee", accent="#e2453c", kid=True)
    CH["mom"] = B.character("Mom", shirt="#e08ab0", pants="#3b3f52", skin="#f3c9a3", hair="#8a3a1c", hair_style="bun", top="dress", accent="#f4f1ea")
    CH["teacher"] = B.character("Teacher", shirt="#3f8a8a", pants="#3d3d44", skin="#e0a77f", hair="#7a7a7a", hair_style="hat", top="sweater", accent="#f2cf4a")
    folks = [("#c25a3a", "#3b3f52", "#ffd9b8", "#d9a441", "long", "tee"), ("#5d9a5a", "#4a4d55", "#8a5a3c", "#1d1a22", "curly", "tee"),
             ("#3f6fb5", "#6b4a2a", "#e0a77f", "#3a2a20", "cap", "hoodie"), ("#e08ab0", "#3b5b9a", "#f3c9a3", "#c9a441", "bun", "jacket"),
             ("#f08a2c", "#2f4f8a", "#b9805a", "#1d1a22", "spiky", "tee"), ("#8a5a3c", "#3d3d44", "#ffd9b8", "#7a4a2a", "fringe", "sweater"),
             ("#e8c45a", "#5d3a7a", "#8a5a3c", "#2a201a", "long", "dress"), ("#4a9a8a", "#2a2d33", "#f3c9a3", "#5a3b2a", "fringe", "jacket")]
    for i in range(16):
        sh, pa, sk, ha, hs, tp = folks[i % 8]
        CH[f"f{i}"] = B.character(f"Folk{i}", shirt=sh, pants=pa, skin=sk, hair=ha, hair_style=hs, top=tp, kid=(i % 3 == 0),
                                  accent=["#f4f1ea", "#f2cf4a", "#e2453c", "#3f9fd5"][i % 4])
    S.raincloud("Cloud", 160); S.umbrella("Umbrella"); S.homework("Homework", 300.6, 0.3, 0.735)
    fk = S.fork_pancake("Fork"); fk.parent = bpy.data.objects["Rosie_shoulderR"]
    fk.location = (0, -0.05, -0.74); fk.rotation_euler = (math.radians(90), 0, 0)
    reconnect()
    return {"objects": len(bpy.data.objects)}

KIDS = {"Rosie", "Sam"} | {f"Folk{i}" for i in range(16) if i % 3 == 0}

def reconnect():
    o = bpy.data.objects
    def handles(name):
        return {"root": o[name], "neck": o[f"{name}_neck"], "arms": [o[f"{name}_shoulderL"], o[f"{name}_shoulderR"]],
                "legs": [o[f"{name}_hipL"], o[f"{name}_hipR"]], "face": o[f"{name}_face"], "name": name,
                "skin": o[f"{name}_face"].data.materials[0].name.split("_")[-1]}
    CH.clear()
    for k, n in (("rosie", "Rosie"), ("sam", "Sam"), ("mom", "Mom"), ("teacher", "Teacher")):
        CH[k] = handles(n)
    for i in range(16):
        CH[f"f{i}"] = handles(f"Folk{i}")
    PROPS.clear()
    for n in ("Cloud", "Cloud_bolt", "Umbrella", "Homework", "Homework_sheet", "Homework_mush", "Fork", "Cake", "cake_mush",
              "cake_top", "cake_icing2", "cake_cherry", "Kite0", "Kite1", "Kite2"):
        PROPS[n] = o[n]
    PROPS["drops"] = [o[f"Cloud_drop{i}"] for i in range(160)]
    PROPS["lines"] = [o[f"Homework_line{k}"] for k in range(5)]
    PROPS["fork_parts"] = [x for x in o if x.name.startswith("Fork_")]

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

def talk(ch, t, amt=1.0, seed=0):
    a = math.sin(t * 7 + seed) * 12 * amt
    B.pose(ch, arms=(8 + a, -4 - a * 0.6), head=(math.sin(t * 5.3 + seed) * 4 * amt, math.sin(t * 2.1 + seed) * 6 * amt), arms_out=(8, 8))

def idle(ch, t, seed=0):
    B.pose(ch, arms=(math.sin(t * 1.6 + seed) * 3, -math.sin(t * 1.6 + seed) * 3), head=(0, math.sin(t * 0.9 + seed) * 4), arms_out=(4, 4))

def walk(ch, t, speed=1.0, seed=0):
    p = math.sin(t * 8 * speed + seed)
    B.pose(ch, arms=(-28 * p, 28 * p), legs=(28 * p, -28 * p), head=(0, 0))

def grumble(ch, t, seed=0):
    """arms crossed, head shaking a little"""
    B.pose(ch, arms=(72, 72), arms_out=(-38, -38), head=(-4, math.sin(t * 6 + seed) * 7))

def cheer(ch, t, seed=0):
    a = math.sin(t * 9 + seed) * 12
    B.pose(ch, arms=(0, 0), arms_out=(150 + a, 150 - a), head=(-8, 0))

def wave(ch, t, seed=0):
    B.pose(ch, arms=(0, 0), arms_out=(130 + 25 * math.sin(t * 10 + seed), 6), head=(0, 0))

def sit_ground(ch, x, y, face, expr="smile"):
    s = 0.78 if ch["name"] in KIDS else 1.0
    place(ch, x, y, -0.6 * s, face=face)
    for o in ch["legs"]: o.rotation_euler = (math.radians(-85), 0, 0)
    for o in ch["arms"]: o.rotation_euler = (math.radians(-20), 0, 0)
    ch["seated"] = True
    B.set_expr(ch, expr)

def head_top(ch):
    r = ch["root"]
    return r.location + Vector((0, 0, 2.08 * r.scale.z))

# ---------------- cloud, rain, light ----------------
def put_cloud(pos, scale, dark):
    c = PROPS["Cloud"]
    if scale <= 0.01:
        c.location = (0, -500, -60); return
    c.location = pos; c.scale = (scale,) * 3
    col = Vector((0.96, 0.965, 0.98)).lerp(Vector((0.26, 0.28, 0.33)), dark)
    m = bpy.data.materials["cloudMat"].node_tree.nodes["Principled BSDF"]
    m.inputs["Base Color"].default_value = (*B.srgb(tuple(col)), 1)

def put_rain(pos, scale, density, t, ground=0.0, shelter=None):
    drops = PROPS["drops"]
    n = int(len(drops) * density)
    top = pos[2] - 0.25 * scale
    fall = max(0.2, top - ground)
    rad = 0.55 * scale
    for i, d in enumerate(drops):
        if i >= n:
            d.location = (0, -500, -60); continue
        a, r = h01(i, 1) * 2 * math.pi, math.sqrt(h01(i, 2)) * rad
        x, y = pos[0] + r * math.cos(a), pos[1] + r * math.sin(a) * 0.7
        z = top - ((t * 6.5 / fall + h01(i, 3)) % 1.0) * fall
        if shelter is not None and (Vector((x, y)) - Vector(shelter[:2])).length < 0.72 and z < shelter[2]:
            d.location = (0, -500, -60); continue
        d.location = (x, y, z); d.scale = (1, 1, 1 + 0.4 * scale)

def put_bolt(pos, scale, t, ground=0.0):
    b = PROPS["Cloud_bolt"]
    if not bolt_on(t):
        b.location = (0, -500, -60); return False
    top = pos[2] - 0.3 * scale
    h = max(0.3, top - ground)
    b.location = (pos[0] + 0.15 * scale, pos[1] - 0.05, top); b.scale = (h * 0.7, 1, h)
    return True

def light(k, flash=False, indoor=False):
    sun = bpy.data.objects["Sun"].data
    sun.energy = 3.2 * (1 - 0.72 * k) + (6.0 if flash else 0.0)
    w = bpy.context.scene.world.node_tree
    bg = [n for n in w.nodes if n.type == "BACKGROUND"][0]
    ramp = [n for n in w.nodes if n.type == "VALTORGB"][0]
    bg.inputs["Strength"].default_value = 1.35 * (1 - 0.55 * k) + (1.2 if flash else 0.0)
    hor, top = Vector(B.srgb("#cfe8ff")), Vector(B.srgb("#4a90e2"))
    gh, gt = Vector(B.srgb("#9aa3ad")), Vector(B.srgb("#4b5560"))
    ramp.color_ramp.elements[0].color = (*hor.lerp(gh, k), 1)
    ramp.color_ramp.elements[1].color = (*top.lerp(gt, k), 1)

# ---------------- camera ----------------
def cam(pos, look, lens, t, t0, push=0.04):
    k = 1 - push * sm((t - t0) / 3.0)
    p, l = Vector(pos), Vector(look)
    B.camera(tuple(l + (p - l) * k), tuple(l), lens)

# ---------------- shots ----------------
SHOTS = [0.0, 1.9, 3.3, 4.95, 5.85, 7.7, 10.45, 12.45, 14.2, 15.5, 16.6, 18.5, 19.8, 21.3, 22.8, 24.45, 26.5, 28.1, 30.0,
         31.0, 32.85, 34.0, 36.3, 38.05, 40.25, 41.3, 42.25, 43.6, 45.85, 48.2, 49.8, 52.1, 53.35, 55.75]

def shot_of(t):
    i = 0
    while i + 1 < len(SHOTS) and t >= SHOTS[i + 1]: i += 1
    return i + 1, SHOTS[i]

def state(f):
    _state(f)
    cheat_to_camera()

def park_folks(t, expr="smile", running=0.0):
    """townsfolk on the picnic blankets; running (0..1) sends them off screen"""
    spots = [(-4.6, 2.8), (-3.4, 3.4), (-2.4, 6.3), (0.4, 6.0), (1.9, 3.6), (3.0, 3.0), (4.6, 6.4), (5.6, 5.8), (-5.9, 7.6), (-5.0, 7.2)]
    for i, (x, y) in enumerate(spots):
        ch = CH[f"f{i}"]
        if running <= 0:
            sit_ground(ch, 700 + x, y, (700 + x * 0.3, y - 4, 1), expr)
            ch["neck"].rotation_euler[2] = math.radians(10 * math.sin(t * 1.3 + i))
        else:
            dx = (1 if x > 0 else -1) * 7 * running
            place(ch, 700 + x + dx, y + 2.0 * running, 0, face=(700 + x + dx * 2, y, 1)); walk(ch, t, 2.0, i)
            B.set_expr(ch, "shock")
            for o in ch["arms"]: o.rotation_euler = (0, math.radians(150 if o.name.endswith("L") else -150), 0)

def kites(t):
    for k in range(3):
        kr = PROPS[f"Kite{k}"]
        x, z = ((-3.5, 7.5), (1.5, 9.0), (5.5, 7.0))[k]
        if t < W["kites"]:
            kr.location = (700 + x + 0.2 * math.sin(t * 1.5 + k), 9.0, z + 0.25 * math.sin(t * 1.1 + k * 2))
            kr.rotation_euler = (0, math.radians(8 * math.sin(t * 2 + k)), 0)
        else:
            u = sm((t - W["kites"] - k * 0.12) / 0.7)
            kr.location = (700 + x + 1.0 * u, 9.5, z + (0.15 - z) * u)
            kr.rotation_euler = (math.radians(-80 * u), math.radians(200 * u), 0)

def cake(t):
    wet = t >= W["soaked"] + 0.15
    for n in ("cake_top", "cake_icing2", "cake_cherry"):
        PROPS[n].hide_render = wet
    PROPS["cake_mush"].hide_render = not wet

def _state(f):
    t = f / FPS
    n, t0 = shot_of(t)
    hide_all()
    R, Sm, M, T = CH["rosie"], CH["sam"], CH["mom"], CH["teacher"]
    for c in CH.values():
        B.set_expr(c, "smile"); B.pose(c)
    PROPS["Umbrella"].location = (0, -500, -60)
    PROPS["Homework_sheet"].hide_render = False; PROPS["Homework_mush"].hide_render = True
    for o in PROPS["lines"]: o.hide_render = False
    for o in PROPS["fork_parts"]: o.hide_render = True
    cake(t); kites(t)
    cs, cd, cr = cloud_state(t)
    cloud_pos = None; ground = 0.0; shelter = None
    flash = False

    if n == 1:  # town street: neighbours chatting; the rule
        for i, (x, y) in enumerate(((-2.2, 7.6), (-1.0, 7.9), (1.4, 7.5), (2.6, 7.9))):
            place(CH[f"f{i + 1}"], x, y, 0.1, face=(0, 0, 0)); talk(CH[f"f{i + 1}"], t, 0.7, i)
        B.set_expr(CH["f2"], "angry" if t > W["complain"] else "smile")
        cam((0, 1.8, 2.1), (0.2, 7.8, 1.3), 24, t, t0, 0.05)
    elif n == 2:  # one neighbour grumbles: a little cloud puffs over their head, drip drip
        f1, f2 = CH["f2"], CH["f4"]
        place(f1, -0.5, 7.8, 0.1, face=(0, 4, 1.4)); grumble(f1, t); B.set_expr(f1, "angry" if t < 2.6 else "worried")
        place(f2, 0.6, 7.6, 0.1, face=(0, 4, 1.4)); B.set_expr(f2, "shock" if t > 2.1 else "smile"); idle(f2, t)
        s = 0.42 * sm((t - W["cloud0"]) / 0.22) * (1 + 0.15 * pop(t, W["cloud0"], 0.3))
        hp = head_top(f1)
        put_cloud((hp.x, hp.y, hp.z + 0.35), s, 0.1)
        put_rain((hp.x, hp.y, hp.z + 0.35), s, 0.12 if t > 2.4 else 0.0, t, 0.1)
        cam((0.1, 4.6, 1.6), (0.05, 7.7, 1.55), 30, t, t0)
    elif n == 3:  # everybody here is very, very cheerful
        for i, (x, y) in enumerate(((-1.6, 7.8), (-0.4, 7.6), (0.8, 7.9), (1.9, 7.6))):
            ch = CH[f"f{i + 5}"]
            place(ch, x, y, 0.1, face=(0, 4, 1.4)); B.set_expr(ch, "happy" if i % 2 else "grin"); wave(ch, t, i)
        cam((0.1, 3.4, 1.55), (0.1, 7.7, 1.35), 28, t, t0, 0.05)
    elif n == 4:  # except Rosie
        place(R, 0.0, 9.0, 0.02, face=(0, 5, 1)); B.set_expr(R, "angry"); B.pose(R, arms=(-12, -12), arms_out=(30, 30), head=(-4, 6 * math.sin(t * 6)))
        cam((0.05, 6.8, 1.2), (0.0, 9.0, 1.08), 34, t, t0, 0.06)
    elif n == 5:  # Monday: kitchen, mom serves pancakes
        place(R, 800.3, 1.35, 0, face=(800.3, 0.0, 1)); B.set_expr(R, "neutral"); idle(R, t)
        place(M, 799.2, 1.25, 0, face=(800.3, 1.35, 1)); B.set_expr(M, "happy"); talk(M, t, 0.6, 1)
        cam((799.8, -2.0, 1.55), (799.8, 1.2, 1.05), 26, t, t0)
    elif n == 6:  # floppy pancake; puff, tiny cloud; drip drip drip
        place(R, 800.3, 1.35, 0, face=(800.3, 0.0, 1))
        for o in PROPS["fork_parts"]: o.hide_render = False
        B.pose(R, arms=(-4, 72), arms_out=(4, 6), head=(0, 0))
        B.set_expr(R, "angry" if t < W["puff"] else "shock" if t < W["drip"] else "worried")
        if t < W["puff"]: R["neck"].rotation_euler[2] = math.radians(6 * math.sin(t * 9))
        hp = head_top(R); cloud_pos = (hp.x, hp.y, hp.z + 0.3); ground = 0.75
        cam((800.3, -0.35, 1.45), (800.3, 1.35, 1.48), 30, t, t0, 0.06)
    elif n == 7:  # Tuesday: classroom, the math test
        place(R, 300.6, 0.95, 0, face=(300.6, -1, 1)); B.set_expr(R, "neutral"); idle(R, t)
        place(T, 299.0, 1.7, 0, face=(300.6, 0.95, 1)); B.set_expr(T, "smile"); talk(T, t, 0.6, 2)
        for i, (x, y) in enumerate(((302.2, 1.0), (299.0, -0.2))):
            place(CH[f"f{i + 10}"], x, y + 0.55, 0, face=(x, -2, 1)); idle(CH[f"f{i + 10}"], t, i)
        cam((300.0, -2.6, 1.6), (300.2, 1.2, 1.2), 24, t, t0)
        hp = head_top(R); cloud_pos = (hp.x, hp.y, hp.z + 0.3); ground = 0.0
    elif n in (8, 9, 10):  # "way too hard"; the cloud grows; really raining; homework turns to mush
        place(R, 300.6, 0.95, 0, face=(300.6, -1, 1))
        if n == 8:
            grumble(R, t); B.set_expr(R, "angry" if t < W["bigger"] else "shock")
            cam((300.6, -0.6, 1.5), (300.6, 0.95, 1.6), 28, t, t0, 0.06)
        elif n == 9:
            idle(R, t); B.set_expr(R, "sad")
            for i, (x, y) in enumerate(((302.2, 1.0), (299.0, -0.2))):
                place(CH[f"f{i + 10}"], x, y + 0.55, 0, face=(300.6, 0.95, 1)); B.set_expr(CH[f"f{i + 10}"], "shock"); idle(CH[f"f{i + 10}"], t, i)
            cam((300.6, -2.2, 1.7), (300.6, 0.95, 1.6), 26, t, t0, 0.05)
        else:
            idle(R, t); B.set_expr(R, "sad")
            mush = t >= W["mush"] + 0.35
            PROPS["Homework_sheet"].hide_render = mush; PROPS["Homework_mush"].hide_render = not mush
            for o in PROPS["lines"]: o.hide_render = mush
            cam((300.6, -0.75, 1.15), (300.6, 0.6, 0.95), 26, t, t0, 0.06)
        hp = head_top(R); cloud_pos = (hp.x, hp.y, hp.z + 0.32); ground = 0.75 if n == 10 else 0.0
    elif n in (11, 12):  # Wednesday: walking down the street, complaining about everything
        x = -6.0 + 1.1 * (t - 16.6)
        place(R, x, 7.6, 0.1, face=(x + 2, 7.6, 1)); walk(R, t, 0.9)
        B.set_expr(R, "angry")
        if n == 11:
            cam((x + 1.2, 4.2, 1.9), (x + 0.2, 7.6, 1.6), 26, t, t0, 0.03)
        else:
            cam((x + 0.9, 6.2, 1.45), (x, 7.6, 1.55), 30, t, t0, 0.05)
        hp = head_top(R); cloud_pos = (hp.x, hp.y, hp.z + 0.32); ground = 0.1
    elif n in (13, 14, 15):  # KABOOM: thunder, lightning, her very own storm following her down the street
        x = -6.0 + 1.1 * (t - 16.6)
        place(R, x, 7.6, 0.1, face=(x + 2, 7.6, 1))
        if n == 15: walk(R, t, 0.9); B.set_expr(R, "sad")
        else: B.pose(R, arms=(0, 0), arms_out=(45, 45), head=(-10, 0)); B.set_expr(R, "shock"); R["root"].location.x = -6.0 + 1.1 * (19.8 - 16.6)
        hp = head_top(R); cloud_pos = (hp.x, hp.y, hp.z + 0.6); ground = 0.1
        if n == 13: cam((hp.x + 0.6, 5.2, 0.7), (hp.x, 7.6, 2.0), 22, t, t0, 0.04)
        elif n == 14: cam((hp.x - 1.0, 4.6, 1.5), (hp.x, 7.6, 2.1), 22, t, t0, 0.04)
        else: cam((x + 2.2, 4.6, 1.7), (x, 7.6, 1.9), 24, t, t0, 0.02)
        if n != 15: x = -6.0 + 1.1 * (19.8 - 16.6)
        for i, (fx, fy) in enumerate(((x - 3.0, 8.2), (x + 3.5, 8.0))):  # neighbours stare
            if n != 13:
                ch = CH[f"f{i + 1}"]; place(ch, fx, fy, 0.1, face=(x, 7.6, 1)); B.set_expr(ch, "shock"); idle(ch, t, i)
    elif n in (16, 17):  # Saturday: the big town picnic, blankets and cake
        park_folks(t, "happy")
        if n == 16:
            cam((700.0, -7.0, 2.4), (700.0, 6.0, 3.6), 24, t, t0, 0.04)
        else:
            cam((698.65, 3.6, 1.05), (698.8, 5.0, 0.35), 28, t, t0, 0.05)
    elif n in (18, 19, 20):  # Rosie's storm rolls over the park; cake soaked; kites crash; everybody runs
        run = sm((t - W["ran"]) / 1.0) if n == 20 else 0.0
        park_folks(t, "shock" if n >= 19 else "worried", run)
        rx = 696.0 + 3.0 * sm((t - 28.1) / 1.5)
        place(R, rx, 4.4, 0, face=(rx + 1, 2, 1)); walk(R, t, 0.8) if n == 18 else idle(R, t); B.set_expr(R, "sad")
        if n == 19: R["root"].location = (0, -500, -50)  # the cake close-up: keep Rosie out of the lens's way
        cx = 692.0 + 6.8 * sm((t - 28.1) / 1.6)
        cloud_pos = (cx, 5.0, 5.0); ground = 0.0
        if n == 18: cam((700.0, -7.0, 2.4), (700.0, 6.0, 3.6), 24, t, t0, 0.04)
        elif n == 19: cam((698.65, 3.6, 1.05), (698.8, 5.0, 0.35), 28, t, t0, 0.05)
        else: cam((700.0, -6.0, 2.0), (700.0, 6.0, 2.6), 24, t, t0, 0.04)
    elif n >= 21:  # Rosie and Sam at the picnic
        storm = t < W["shrank1"]
        rp = Vector((699.0, 4.4, 0)); sp = Vector((699.75, 4.25, 0))
        place(R, rp.x, rp.y, 0, face=(sp.x, sp.y, 1)); place(Sm, sp.x, sp.y, 0, face=(rp.x, rp.y, 1))
        idle(R, t); idle(Sm, t, 2)
        umb = n >= 22 and t < W["sun"] + 0.3
        if umb:
            u = sm((t - W["umbrella"] + 0.6) / 0.6) if n == 22 else 1.0
            ux = sp.x + (rp.x - sp.x + 0.0) * 0.5 * u
            PROPS["Umbrella"].location = (ux - 0.05, 4.3, 0.95); PROPS["Umbrella"].rotation_euler = (0, math.radians(-8 * (1 - u)), 0)
            B.pose(Sm, arms=(10, 55), arms_out=(4, 28))
            shelter = (ux, 4.3, 1.95)
        hp = head_top(R)
        cloud_pos = (rp.x + 0.3, 4.6, 4.6)
        if t >= W["shrank1"]: cloud_pos = (rp.x + 0.2, 4.4, hp.z + 0.45 + 0.5 * cs)
        ground = 0.0
        # townsfolk come back for the cheer
        if n == 30:
            for i, (x, y) in enumerate(((697.0, 6.0), (698.0, 6.6), (700.8, 6.4), (701.8, 5.8), (696.2, 5.0), (702.6, 5.2))):
                ch = CH[f"f{i}"]; place(ch, x, y, 0, face=(699.4, 3.0, 1)); cheer(ch, t, i); B.set_expr(ch, "happy")
        if n == 21:
            B.set_expr(R, "sad"); B.pose(R, arms=(0, 0), arms_out=(6, 6), head=(-12, 0))
            cam((699.0, 3.0, 1.35), (699.0, 4.4, 1.4), 30, t, t0, 0.06)
        elif n == 22:
            B.set_expr(R, "sad"); B.set_expr(Sm, "smile")
            cam((699.35, 2.2, 1.45), (699.35, 4.3, 1.25), 28, t, t0, 0.04)
        elif n == 23:  # "maybe say something nice?" he whispered
            B.set_expr(Sm, "smile"); talk(Sm, t, 0.25, 1); B.pose(Sm, arms=(10, 55), arms_out=(4, 28), head=(6, -10))
            cam((699.45, 3.1, 1.35), (699.75, 4.25, 1.45), 30, t, t0, 0.05)
        elif n == 24:  # "I like your umbrella."
            B.set_expr(R, "worried" if t < W["like"] else "smile"); talk(R, t, 0.5 if t > W["like"] else 0.0)
            cam((699.2, 3.05, 1.35), (699.0, 4.4, 1.45), 30, t, t0, 0.05)
        elif n == 25:  # the thunder stopped (wide)
            B.set_expr(R, "smile"); B.set_expr(Sm, "happy")
            cam((699.4, -2.6, 2.0), (699.4, 4.4, 2.6), 24, t, t0, 0.04)
        elif n == 26:  # "thanks for sharing it"
            B.set_expr(R, "happy"); talk(R, t, 0.5); B.set_expr(Sm, "grin")
            cam((699.4, 2.4, 1.4), (699.4, 4.3, 1.3), 28, t, t0, 0.05)
        elif n == 27:  # the rain slowed down
            B.set_expr(R, "happy"); B.set_expr(Sm, "smile")
            cam((699.3, 1.6, 1.8), (699.3, 4.4, 2.0), 26, t, t0, 0.04)
        elif n == 28:  # "this is the best town ever"
            B.set_expr(R, "grin"); B.pose(R, arms=(0, 0), arms_out=(70, 70), head=(-6, 0))
            cam((699.1, 3.0, 1.3), (699.0, 4.4, 1.45), 30, t, t0, 0.06)
        elif n == 29:  # the cloud shrank, and shrank, and popped
            B.set_expr(R, "shock" if t < W["popped"] else "happy"); R["neck"].rotation_euler[0] = math.radians(-25)
            B.set_expr(Sm, "shock" if t < W["popped"] else "happy"); Sm["neck"].rotation_euler[0] = math.radians(-25)
            cam((699.4, 2.1, 1.0), (699.3, 4.4, 2.35), 24, t, t0, 0.03)
        elif n == 30:  # the sun came out; everybody cheered
            B.set_expr(R, "happy"); cheer(R, t); B.set_expr(Sm, "happy"); cheer(Sm, t, 1)
            cam((699.4, -3.0, 1.9), (699.4, 4.6, 1.7), 26, t, t0, 0.04)
        elif n in (31, 32, 33, 34):  # Rosie on the blanket, warm and dry; Sam: "perfect day"
            r = R["root"]; r.location = (702.4, 2.6, 0.16); r.rotation_euler = (math.radians(-90), 0, 0); R["target"] = None
            B.pose(R, arms=(0, 0), arms_out=(40, 40))
            sit_ground(Sm, 703.75, 3.6, (702.7, 2.4, 0), "smile")
            cloud_pos = (702.4, 4.4, 1.0)
            B.set_expr(R, "happy" if n == 31 else "smile" if n == 33 or t < W["sunny"] else "neutral")
            if n == 34: B.set_expr(R, "shock")
            if n == 32: talk(Sm, t, 0.4); B.set_expr(Sm, "happy")
            if n == 31: cam((702.4, 3.35, 3.4), (702.4, 3.4, 0.2), 26, t, t0, 0.05)
            elif n == 32: cam((703.25, 2.45, 0.95), (703.75, 3.6, 0.85), 30, t, t0, 0.05)
            elif n == 33: cam((702.4, 3.85, 1.4), (702.4, 3.93, 0.25), 30, t, t0, 0.06)
            else: cam((702.4, 3.6, 2.3), (702.4, 4.05, 0.45), 30, t, t0, 0.1)

    # cloud, rain, bolt, light
    if cloud_pos is not None and cs > 0.01:
        put_cloud(cloud_pos, cs, cd)
        put_rain(cloud_pos, cs, cr, t, ground, shelter)
        flash = put_bolt(cloud_pos, cs, t, ground) if cd > 0.9 else False
        if not flash: PROPS["Cloud_bolt"].location = (0, -500, -60)
    elif n != 2:
        put_cloud((0, 0, 0), 0, 0); put_rain((0, 0, 0), 0, 0, t)
        PROPS["Cloud_bolt"].location = (0, -500, -60)
    if n == 2: PROPS["Cloud_bolt"].location = (0, -500, -60)
    k = 0.0
    if 11 <= n <= 15: k = cd
    elif n in (18, 19, 20): k = sm((t - 28.1) / 1.4) * cd
    elif 21 <= n <= 29 and t < W["sun"]: k = cd * (1 - sm((t - W["popped"]) / 0.6))
    light(k, flash)
