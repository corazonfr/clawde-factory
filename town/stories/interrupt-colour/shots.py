# "In This Town: Interrupt Someone and You Change Colour" - scene build + per-frame state, timed to voice/words.json
# (Adam, 1.35x). Run inside Blender (via town/tools/bl.py): build() once, then state(f) before each frame render.
import sys, math, colorsys, importlib
sys.path.insert(0, r"D:/clawde-factory/town/engine")
importlib.invalidate_caches()
import blocky as B, sets as S
importlib.reload(B); importlib.reload(S)
import bpy
from mathutils import Vector

FPS = 30
END = 58.6
TOTAL = int(round(END * FPS))
MARKER = "Nina_torso"

# word cues (s), from voice/words.json
W = dict(change=1.64, waits=2.82, except_=3.60, nina0=3.74, breakfast=5.00, story=6.08, boy=7.08, cereal=8.02, bloop1=8.64,
         blue=10.06, school=10.78, park=11.22, finish=13.22, four1=13.59, b2=14.82, b3=15.08, b4=15.30, orange=15.62,
         green=16.11, purple=16.40, home=17.46, mailman=18.22, baker=18.72, duck=19.82, b5=20.24, b6=20.52, b7=20.72,
         glowing=22.50, nightlight=23.48, cars=24.34, stare=24.88, saturday=25.70, fireworks=26.80, mayor=27.72,
         ten=28.84, nine=29.48, starting=30.38, button=32.02, flashed=32.76, bright=34.46, daytime=35.94, ruined=37.72,
         groaned=38.92, theo=39.86, tapped=40.08, maybe=41.08, listen=41.78, closed=42.76, talk=43.94, count=45.20,
         three=46.04, two=46.24, one=46.66, faded1=47.76, faded2=48.36, again=49.84, boom=50.58, sky=52.26, cheered=52.94,
         grinned=53.66, did=54.28, whole=55.14, know=55.78, b8=56.53, pink=57.16)

BLUE, ORANGE, GREEN, PURPLE, PINK = "#2f7bff", "#ff8a1f", "#3ccf4e", "#9b4dff", "#ff5fb4"
NINA_BLOOPS = [W["bloop1"], W["b2"], W["b3"], W["b4"], W["b5"], W["b6"], W["b7"], W["flashed"] - 0.1, W["b8"]]

def sm(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)

def pop(t, tw, d=0.25):
    u = (t - tw) / d
    return math.sin(math.pi * u) if 0 <= u <= 1 else 0.0

def lin(h):
    return B.srgb(h)

# ---------------- Nina's colour over time: (linear rgb, tint amount, glow) ----------------
def nina_colour(t):
    if t < W["bloop1"]: return lin(BLUE), 0.0, 0.0
    if t < W["b2"]: return lin(BLUE), 1.0, 0.0
    if t < W["b3"]: return lin(ORANGE), 1.0, 0.0
    if t < W["b4"]: return lin(GREEN), 1.0, 0.0
    if t < W["b5"]: return lin(PURPLE), 1.0, 0.0
    if t < W["glowing"]:
        g = 0.25 if t < W["b6"] else 0.5 if t < W["b7"] else 0.75
        return lin(PURPLE), 1.0, g
    if t < W["flashed"] - 0.1:
        return lin(PURPLE), 1.0, 0.75 + 0.65 * sm((t - W["glowing"]) / 0.4)
    if t < W["closed"] - 0.1:  # every colour at once
        rgb = colorsys.hsv_to_rgb((t * 2.2) % 1.0, 0.75, 1.0)
        g = 1.4 + 2.6 * sm((t - W["bright"] + 0.5) / 0.5) * (1 - sm((t - 40.0) / 1.0))
        return tuple(x ** 2.2 for x in rgb), 1.0, g
    if t < W["b8"]:
        u = sm((t - 47.4) / 2.4)
        return lin(PURPLE), 1.0 - u, 1.2 * (1 - u)
    return lin(PINK), 1.0, 0.25

def daylight(t):
    """0 = night, 1 = day. Day up to the park; the dusk walk home; night at the park, except while Nina lights it up"""
    if t < 25.3: return 1.0
    return sm((t - 34.1) / 0.6) * (1 - sm((t - 40.0) / 1.0))

def is_dusk(t):
    return 17.1 <= t < 25.3

# ---------------- fireworks ----------------
NFW = 7
BURSTS = [(36.95, (603.0, 24.0, 13.0), "#ffd84a", 0.35)]  # the sad one, lost in the daylight
_cols = ["#ff5fb4", "#4ad0ff", "#ffd84a", "#7dff6a", "#ff7a3a", "#c38bff"]
_spots = [(600, 24, 15), (594, 23, 12), (606, 24, 13), (597, 25, 18), (603, 22, 17.5), (591, 24, 15), (609, 24, 16),
          (600, -9, 13), (594, -10, 16), (606, -9, 15)]
for _i in range(16):
    _t = W["boom"] - 0.08 + _i * 0.52
    BURSTS.append((_t, _spots[_i % len(_spots)], _cols[_i % 6], 1.0))

def fw_state(t):
    used = [False] * NFW
    flash = 0.0
    for i, (ts, p, colr, amp) in enumerate(BURSTS):
        if not (ts <= t < ts + 1.9):
            continue
        k = i % NFW
        u = t - ts
        r = 4.2 * (1 - (1 - min(1.0, u / 0.7)) ** 3) + 0.4
        s = 10.0 * amp * (1 - sm((u - 0.45) / 1.4))
        o = PROPS[f"FW{k}"]
        o.location = (p[0], p[1], p[2] - 0.9 * u * u)
        o.scale = (r, r, r)
        m = bpy.data.materials[f"fw_FW{k}"].node_tree.nodes["Principled BSDF"]
        m.inputs["Emission Color"].default_value = (*lin(colr), 1)
        m.inputs["Base Color"].default_value = (*lin(colr), 1)
        m.inputs["Emission Strength"].default_value = s
        used[k] = True
        flash += amp * (1 - sm(u / 0.9))
    for k in range(NFW):
        if not used[k]:
            PROPS[f"FW{k}"].location = (0, -500, -60)
    L = PROPS["FwLight"]
    L.data.energy = 9000 * flash
    return flash

# ---------------- build ----------------
CH = {}
PROPS = {}
NAMES = {"nina": "Nina", "theo": "Theo", "dad": "Dad", "park": "Park", "mail": "Mailman", "baker": "Baker", "mayor": "Mayor",
         "ice": "IceMan", "jay": "Jay"}
NFOLK = 14
KIDS = {"Nina", "Theo", "Jay"} | {f"Folk{i}" for i in range(NFOLK) if i % 3 == 0}
TINT = {}
SKIN_NINA = "#e9b994"
SKIN_JAY = "#d9a37c"
PARK = 600.0
STAGE = Vector((600.0, 13.0, 0.0))

def tintable(who):
    """give every part of `who` its own copy of its material, remembering the original colour"""
    cache = {}
    for o in bpy.data.objects[who].children_recursive:
        if o.type != "MESH" or o.name.endswith("_face") or not o.data.materials:
            continue
        m0 = o.data.materials[0]
        if m0 is None or m0.name == "Outline":
            continue
        if m0.name not in cache:
            m = m0.copy(); m.name = f"{who}T_{m0.name}"
            b = m.node_tree.nodes["Principled BSDF"]
            m["orig"] = list(b.inputs["Base Color"].default_value)[:3]
            cache[m0.name] = m
        o.data.materials[0] = cache[m0.name]

def build():
    B.wipe()
    st = B.col("Set")
    B.ground(st)
    for i, x in enumerate(range(-30, 51, 10)):
        B.house(st, x, 23, 7, 6, 4.2 + (i % 3) * 0.8, ["#f2d27a", "#9fc6e8", "#f4a3a3", "#c7e3a6", "#f4f1ea", "#e8b98a", "#b9a6e0"][i % 7], ["#a8453a", "#4a5a7a", "#6a4a3a"][i % 3], face=-1)
        B.tree(st, x + 5, 19.5, 0.9)
    for i, x in enumerate(range(-25, 46, 10)):
        B.house(st, x, 1, 7, 6, 4.6, ["#e8b98a", "#c7e3a6", "#9fc6e8", "#f2d27a", "#f4a3a3", "#f4f1ea"][i % 6], ["#4a5a7a", "#a8453a"][i % 2], face=1)
    S.classroom(300); S.kitchen(800); S.park(PARK)
    for n in list(bpy.data.objects):
        if n.name.startswith(("Kite", "kite", "Cake", "cake_")):
            n.hide_render = True
    S.stage(STAGE.x, STAGE.y)
    for k, (x, y) in enumerate(((-9, 9), (9, 9), (-9, 1), (9, 1))):
        S.lamp_post(f"PLamp{k}", PARK + x, y)
    B.world_sky(); B.sun(az=200, el=50, strength=3.2); B.render_setup(1080, 1920, 8)
    B.character("Nina", shirt="#f2cf4a", pants="#3f6fb5", skin=SKIN_NINA, hair="#4a2c1c", hair_style="curly", top="tee", accent="#e2453c", kid=True)
    B.character("Theo", shirt="#5dbf8a", pants="#3b3f52", skin="#8a5a3c", hair="#1d1a22", hair_style="cap", top="hoodie", accent="#3f6fb5", kid=True)
    B.character("Dad", shirt="#3f8a8a", pants="#3d3d44", skin="#e0a77f", hair="#4a2c1c", hair_style="fringe", top="sweater", accent="#f2cf4a")
    B.character("Park", shirt="#7a5a9a", pants="#2a2d33", skin="#f3c9a3", hair="#2a201a", hair_style="spiky", top="jacket", accent="#f4f1ea")
    B.character("Mailman", shirt="#3f6fb5", pants="#2f3f6a", skin="#b9805a", hair="#2a201a", hair_style="cap", top="jacket", accent="#f2cf4a")
    B.character("Baker", shirt="#f7f4ee", pants="#5a5f6a", skin="#ffd9b8", hair="#f7f7f5", hair_style="hat", top="tee", accent="#e8b04a")
    B.character("Mayor", shirt="#6a2a5a", pants="#2a2d33", skin="#8a5a3c", hair="#1d1a22", hair_style="hat", top="jacket", accent="#f2cf4a")
    B.character("IceMan", shirt="#f7f4ee", pants="#3b5b9a", skin="#b9805a", hair="#2a201a", hair_style="cap", top="jacket", accent="#f48fb1")
    B.character("Jay", shirt="#e2453c", pants="#2f4f8a", skin=SKIN_JAY, hair="#3a2a20", hair_style="spiky", top="hoodie", accent="#f4f1ea", kid=True)
    folks = [("#c25a3a", "#3b3f52", "#ffd9b8", "#d9a441", "long", "tee"), ("#5d9a5a", "#4a4d55", "#8a5a3c", "#1d1a22", "curly", "tee"),
             ("#3f6fb5", "#6b4a2a", "#e0a77f", "#3a2a20", "cap", "hoodie"), ("#e08ab0", "#3b5b9a", "#f3c9a3", "#c9a441", "bun", "jacket"),
             ("#f08a2c", "#2f4f8a", "#b9805a", "#1d1a22", "spiky", "tee"), ("#8a5a3c", "#3d3d44", "#ffd9b8", "#7a4a2a", "fringe", "sweater"),
             ("#e8c45a", "#5d3a7a", "#8a5a3c", "#2a201a", "long", "dress"), ("#4a9a8a", "#2a2d33", "#f3c9a3", "#5a3b2a", "fringe", "jacket")]
    for i in range(NFOLK):
        sh, pa, sk, ha, hs, tp = folks[i % 8]
        B.character(f"Folk{i}", shirt=sh, pants=pa, skin=sk, hair=ha, hair_style=hs, top=tp, kid=(i % 3 == 0),
                    accent=["#f4f1ea", "#f2cf4a", "#e2453c", "#3f9fd5"][i % 4])
    tintable("Nina"); tintable("Jay")
    L = bpy.data.lights.new("NinaGlow", "POINT"); L.energy = 0; L.shadow_soft_size = 0.4
    if hasattr(L, "use_custom_distance"):
        L.use_custom_distance = True; L.cutoff_distance = 18
    lo = bpy.data.objects.new("NinaGlow", L); B.col("Props").objects.link(lo)
    lo.parent = bpy.data.objects["Nina"]; lo.location = (0, -0.9, 1.3)
    F = bpy.data.lights.new("FwLight", "POINT"); F.energy = 0; F.shadow_soft_size = 3.0; F.color = B.srgb("#ffe6f0")
    if hasattr(F, "use_custom_distance"):
        F.use_custom_distance = True; F.cutoff_distance = 60
    fo = bpy.data.objects.new("FwLight", F); B.col("Props").objects.link(fo); fo.location = (PARK, 8.0, 14.0)
    S.ice_cart("Cart", -17.2, 7.5)
    S.car("Car", "#e2453c"); S.duck("Duck")
    for k in range(NFW):
        S.firework(f"FW{k}", _cols[k % 6])
    S.bowl_prop("Bowl"); S.letter_prop("Letter"); S.bread_prop("Bread")
    reconnect()
    return {"objects": len(bpy.data.objects)}

HELD = {"Bowl": ("Nina", 1), "Letter": ("Mailman", 1), "Bread": ("Baker", 1)}

def reconnect():
    o = bpy.data.objects
    def handles(name):
        return {"root": o[name], "neck": o[f"{name}_neck"], "arms": [o[f"{name}_shoulderL"], o[f"{name}_shoulderR"]],
                "legs": [o[f"{name}_hipL"], o[f"{name}_hipR"]], "face": o[f"{name}_face"], "name": name,
                "skin": o[f"{name}_face"].data.materials[0].name.split("_")[-1]}
    CH.clear()
    for k, n in NAMES.items():
        CH[k] = handles(n)
    for i in range(NFOLK):
        CH[f"f{i}"] = handles(f"Folk{i}")
    PROPS.clear()
    for n in ["Cart", "Car", "Duck", "Bowl", "Letter", "Bread", "NinaGlow", "FwLight", "Sun"] + [f"FW{k}" for k in range(NFW)]:
        PROPS[n] = o[n]
    TINT.clear()
    for who in ("Nina", "Jay"):
        TINT[who] = [(m, tuple(m["orig"])) for m in bpy.data.materials if m.name.startswith(f"{who}T_")]
    for n, (who, side) in HELD.items():
        p = o[n]; p.parent = o[f"{who}_shoulder{'LR'[side]}"]; p.location = (0, -0.02, -0.72)

def show(name, on):
    for c in PROPS[name].children_recursive:
        c.hide_render = not on

def recolour(who, rgb, k, g):
    for m, orig in TINT[who]:
        b = m.node_tree.nodes["Principled BSDF"]
        L = 0.2126 * orig[0] + 0.7152 * orig[1] + 0.0722 * orig[2]
        f = 0.5 + 0.85 * min(1.0, L * 1.4)
        tgt = [min(1.0, c * f) for c in rgb]
        b.inputs["Base Color"].default_value = (*[o_ * (1 - k) + t_ * k for o_, t_ in zip(orig, tgt)], 1)
        b.inputs["Emission Color"].default_value = (*rgb, 1)
        b.inputs["Emission Strength"].default_value = 1.6 * g * k

# ---------------- world: day, dusk, night ----------------
DAY = dict(hor="#cfe8ff", top="#4a90e2", s=1.35, sun=3.2, sunc="#fff4e2", exp=-0.35)
DUSK = dict(hor="#f6a96b", top="#4a4f8a", s=0.85, sun=1.3, sunc="#ffb27a", exp=-0.2)
NIGHT = dict(hor="#28305e", top="#070a1e", s=0.55, sun=0.25, sunc="#9fb4ff", exp=0.05)

def set_world(a, b, k):
    nt = bpy.context.scene.world.node_tree
    ramp = next(n for n in nt.nodes if n.type == "VALTORGB")
    bg = next(n for n in nt.nodes if n.type == "BACKGROUND")
    mix = lambda x, y: tuple(p * (1 - k) + q * k for p, q in zip(lin(x), lin(y)))
    ramp.color_ramp.elements[0].color = (*mix(a["hor"], b["hor"]), 1)
    ramp.color_ramp.elements[1].color = (*mix(a["top"], b["top"]), 1)
    bg.inputs["Strength"].default_value = a["s"] * (1 - k) + b["s"] * k
    s = PROPS["Sun"]; s.data.energy = a["sun"] * (1 - k) + b["sun"] * k; s.data.color = mix(a["sunc"], b["sunc"])
    bpy.context.scene.view_settings.exposure = a["exp"] * (1 - k) + b["exp"] * k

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
    B.set_expr(ch, e)

def talk(ch, t, amt=1.0, seed=0):
    a = math.sin(t * 7 + seed) * 12 * amt
    B.pose(ch, arms=(8 + a, -4 - a * 0.6), head=(math.sin(t * 5.3 + seed) * 4 * amt, math.sin(t * 2.1 + seed) * 6 * amt), arms_out=(8, 8))

def shout(ch, t, seed=0):
    """bouncy, hand-up interrupting"""
    a = math.sin(t * 11 + seed)
    B.pose(ch, arms=(10 * a, 0), arms_out=(8, 160 + 12 * a), head=(-10 + 5 * a, 6 * math.sin(t * 4 + seed)))
    ch["arms"][1].rotation_euler = (math.radians(-10), math.radians(-165 - 10 * a), 0)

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

def after_you(ch, t, seed=0):
    """an 'after you' sweep of the right arm"""
    a = 0.5 + 0.5 * math.sin(t * 3 + seed)
    B.pose(ch, arms=(20, 30 + 20 * a), arms_out=(4, 40 + 30 * a), head=(8, 0))

def hold(prop, ch, arm_fwd, extra=0.0, out=6):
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

def arms_set(ch, fwd, out=0.0):
    for o in ch["arms"]:
        o.rotation_euler = (math.radians(-fwd), math.radians(out * (1 if o.name.endswith("L") else -1)), 0)

def head_pt(ch, dz=0.0):
    r = ch["root"]
    return r.location + Vector((0, 0, (1.72 + dz) * r.scale.z))

def bloop_scale(ch, t, times):
    s = 1.0
    for tb in times:
        s += 0.14 * pop(t, tb, 0.28)
    r = ch["root"]; r.scale = tuple(v * s for v in r.scale)

# ---------------- camera ----------------
def cam(pos, look, lens, t, t0, push=0.04):
    k = 1 - push * sm((t - t0) / 3.0)
    p, l = Vector(pos), Vector(look)
    B.camera(tuple(l + (p - l) * k), tuple(l), lens)

def cam_on(ch, dist, side, dz, lens, t, t0, push=0.05, lz=0.0):
    h = head_pt(ch, lz)
    d = Vector(ch["toward"]) - h; d.z = 0; d.normalize()
    a = math.radians(side)
    d = Vector((d.x * math.cos(a) - d.y * math.sin(a), d.x * math.sin(a) + d.y * math.cos(a), 0))
    cam(tuple(h + d * dist + Vector((0, 0, dz))), tuple(h), lens, t, t0, push)

# ---------------- shots ----------------
SHOTS = [0.0, 2.2, 3.4, 4.85, 7.0, 8.55, 10.6, 12.85, 14.7, 17.1, 18.55, 20.1, 22.35, 23.95, 25.3, 27.55, 29.9, 32.5, 34.4,
         36.7, 39.35, 40.9, 42.45, 44.35, 45.95, 47.35, 48.9, 50.45, 52.5, 54.2, 55.6]

def shot_of(t):
    i = 0
    while i + 1 < len(SHOTS) and t >= SHOTS[i + 1]: i += 1
    return i + 1, SHOTS[i]

def state(f):
    _state(f)
    cheat_to_camera()

# ---------------- the park ----------------
NINA_P = Vector((598.3, 8.9, 0.02))
THEO_P = Vector((599.2, 9.1, 0.02))
DAD_P = Vector((597.2, 8.5, 0.02))
MAYOR_P = Vector((600.0, 12.55, 0.8))
SEATS = [(-4.5, 3.0), (-3.5, 3.1), (-1.7, 5.2), (-0.7, 5.3), (1.9, 3.4), (2.9, 3.3), (4.5, 6.2), (5.5, 6.1), (-6.0, 7.4), (-5.0, 7.5),
         (0.6, 7.6), (2.3, 8.0), (-2.6, 1.4), (3.6, 1.6)]

def park_crowd(t, mode):
    """townsfolk on the picnic blankets, facing the stage. mode: watch | shield | groan | count | cheer"""
    for i, (x, y) in enumerate(SEATS):
        ch = CH[f"f{i}"]
        sit_ground(ch, PARK + x, y, (STAGE.x, STAGE.y, 1.5))
        a = math.sin(t * 9 + i)
        if mode == "watch":
            expr(ch, "smile" if i % 2 else "happy"); ch["neck"].rotation_euler = (0, 0, math.radians(6 * math.sin(t + i)))
        elif mode == "shield":
            expr(ch, "shock"); arms_set(ch, 150 + 5 * a, 14); ch["neck"].rotation_euler = (math.radians(14), 0, 0)
        elif mode == "groan":
            expr(ch, "sad" if i % 2 else "worried"); arms_set(ch, 25, 8); ch["neck"].rotation_euler = (math.radians(18), 0, 0)
        elif mode == "count":
            expr(ch, "grin" if i % 2 else "happy"); arms_set(ch, 70 + 25 * a, 10); ch["neck"].rotation_euler = (math.radians(-6), 0, 0)
        else:
            expr(ch, "happy" if i % 2 else "grin"); arms_set(ch, 0, 150 + 15 * a); ch["neck"].rotation_euler = (math.radians(-12), 0, 0)

def park_mayor(t, mode="talk"):
    M = CH["mayor"]
    place(M, MAYOR_P.x, MAYOR_P.y, MAYOR_P.z, face=(MAYOR_P.x, 5.0, 1.5))
    if mode == "talk": talk(M, t, 0.7, 3); expr(M, "happy")
    elif mode == "stunned": B.pose(M, arms=(30, 30), arms_out=(20, 20), head=(-6, 0)); expr(M, "shock")
    elif mode == "sad": B.pose(M, arms=(0, 0), arms_out=(4, 4), head=(16, 0)); expr(M, "sad")
    else: cheer(M, t, 5); expr(M, "grin")

def park_family(t):
    N, T, D = CH["nina"], CH["theo"], CH["dad"]
    place(N, NINA_P.x, NINA_P.y, NINA_P.z, face=(STAGE.x, STAGE.y, 1.5))
    place(T, THEO_P.x, THEO_P.y, THEO_P.z, face=(STAGE.x, STAGE.y, 1.5))
    place(D, DAD_P.x, DAD_P.y, DAD_P.z, face=(STAGE.x, STAGE.y, 1.5))
    idle(T, t, 1); idle(D, t, 2); idle(N, t, 0)
    expr(T, "smile"); expr(D, "smile"); expr(N, "grin")
    return N, T, D

def _state(f):
    t = f / FPS
    n, t0 = shot_of(t)
    hide_all()
    for c in CH.values():
        B.set_expr(c, "smile"); B.pose(c)
    for nm in HELD: show(nm, False)
    for nm in ("Car", "Duck"):
        PROPS[nm].location = (0, -500, -60)
    # colours, glow, world
    rgb, k, g = nina_colour(t)
    recolour("Nina", rgb, k, g)
    gl = PROPS["NinaGlow"].data
    gl.energy = 260 * g * k; gl.color = rgb if max(rgb) > 0 else (1, 1, 1)
    jk = sm((t - W["change"]) / 0.12)
    recolour("Jay", lin(GREEN), jk, 0.0)
    dl = daylight(t)
    if is_dusk(t): set_world(DUSK, DUSK, 0)
    else: set_world(NIGHT, DAY, dl)
    fw_state(t)
    for k_ in range(4):
        bpy.data.objects[f"PLamp{k_}_light"].data.energy = 120 * (1 - dl)
    N, T, D, P = CH["nina"], CH["theo"], CH["dad"], CH["park"]

    if n == 1:  # the rule: Jay cuts into a grown-up's sentence, bloop, green
        f1, J = CH["f1"], CH["jay"]
        place(f1, -0.8, 7.8, 0.1, face=(0.3, 7.7, 1)); place(J, 0.3, 7.7, 0.1, face=(-0.8, 7.8, 1))
        if t < 0.95:
            talk(f1, t, 0.8); expr(f1, "happy"); idle(J, t); expr(J, "neutral")
        elif t < W["change"]:
            B.pose(f1, arms=(0, 0), arms_out=(6, 6)); expr(f1, "neutral"); shout(J, t); expr(J, "grin")
        else:
            B.pose(J, arms=(0, 0), arms_out=(40, 40), head=(-6, 0)); expr(J, "shock"); expr(f1, "shock")
        bloop_scale(J, t, [W["change"]])
        cam((0.0, 4.5, 1.55), (-0.15, 7.8, 1.05), 26, t, t0, 0.05)
    elif n == 2:  # so everybody here waits their turn: a polite queue at the ice cream cart
        I = CH["ice"]; place(I, -17.2, 8.5, 0.1, face=(-17.2, 4, 1)); wave(I, t); expr(I, "happy")
        for i, x in enumerate((-15.7, -14.8, -13.9, -13.0)):
            ch = CH[f"f{i + 4}"]
            place(ch, x, 7.75, 0.1, face=(x - 1, 7.7, 1))
            if i == 0: after_you(ch, t, i); expr(ch, "happy")
            elif i == 1: bow(ch, t, i); expr(ch, "happy")
            else: idle(ch, t, i); expr(ch, "smile")
        cam((-14.4, 4.3, 1.75), (-15.0, 7.8, 1.15), 24, t, t0, 0.05)
    elif n == 3:  # except Nina
        place(N, -20.0, 7.8, 0.1, face=(-20, 5, 1))
        B.pose(N, arms=(-14, -14), arms_out=(18, 18), head=(-4, 8 * math.sin(t * 2))); expr(N, "grin")
        cam((-19.9, 5.95, 1.2), (-20.0, 7.8, 1.1), 32, t, t0, 0.06)
    elif n in (4, 5, 6):  # breakfast: Dad's story, Nina butts in, bloop: blue
        place(N, 800.3, 1.35, 0, face=(800.3, 0.0, 1)); N["toward"] = (800.3, -1, 1)
        place(D, 799.2, 1.25, 0, face=(800.3, 1.35, 1))
        if n == 4:
            talk(D, t, 1.0); expr(D, "happy"); idle(N, t); hold("Bowl", N, 45); expr(N, "neutral" if t < 6.4 else "grin")
            cam((799.8, -2.0, 1.55), (799.8, 1.2, 1.05), 26, t, t0)
        elif n == 5:
            hold("Bowl", N, 70 + 15 * math.sin(t * 9)); expr(N, "grin")
            N["arms"][0].rotation_euler = (math.radians(-20), math.radians(30 + 10 * math.sin(t * 9)), 0)
            N["neck"].rotation_euler = (math.radians(-8), 0, 0)
            cam_on(N, 1.3, 25, -0.05, 30, t, t0, 0.06, -0.15)
        else:
            if t < W["bloop1"] + 0.1:
                hold("Bowl", N, 70); expr(N, "grin")
            else:
                B.pose(N, arms=(0, 0), arms_out=(35, 35), head=(-4, 0)); hold("Bowl", N, 30); expr(N, "shock")
            B.pose(D, arms=(0, 0), arms_out=(20, 20), head=(-4, 0)); expr(D, "shock")
            cam((800.9, -1.5, 1.45), (799.85, 1.3, 1.1), 26, t, t0, 0.05)
        bloop_scale(N, t, NINA_BLOOPS)
    elif n in (7, 8, 9):  # school: Mr. Park asks; Nina shouts four four four; bloop x3
        place(P, 300.0, 2.7, 0, face=(300.6, -1.5, 1))
        place(N, 301.4, -0.35, 0, face=(300.0, 2.7, 1)); N["toward"] = (300.0, 2.7, 1)
        for i, (x, y) in enumerate(((298.2, -0.35), (303.0, -0.35), (299.8, -1.85))):
            ch = CH[f"f{i * 3}"]; place(ch, x, y, 0, face=(300.0, 2.7, 1)); idle(ch, t, i); expr(ch, "smile")
        if n == 7:
            talk(P, t, 0.9); expr(P, "happy" if t < W["finish"] - 0.3 else "worried"); idle(N, t)
            if t > 12.4: shout(N, t); expr(N, "grin")
            cam((299.55, -0.9, 1.5), (300.0, 2.7, 1.55), 30, t, t0, 0.05)
        elif n == 8:
            shout(N, t); expr(N, "grin"); N["root"].location.z = 0.12 * abs(math.sin(t * 9))
            cam_on(N, 1.3, 10, 0.0, 30, t, t0, 0.06, -0.12)
        else:
            B.pose(N, arms=(0, 0), arms_out=(30, 30), head=(-4, 0)); expr(N, "shock")
            for i in range(3): expr(CH[f"f{i * 3}"], "shock")
            expr(P, "shock"); B.pose(P, arms=(20, 20), arms_out=(10, 10))
            cam((302.5, 1.3, 1.5), (301.4, -0.35, 0.95), 28, t, t0, 0.04)
        bloop_scale(N, t, NINA_BLOOPS)
    elif n in (10, 11, 12, 13, 14):  # the walk home at dusk: mailman, baker, duck; bloop x3; she glows; a car stops
        if n == 10:
            Mm = CH["mail"]
            place(N, 5.0, 7.7, 0.1, face=(6.1, 7.8, 1)); place(Mm, 6.1, 7.8, 0.1, face=(5.0, 7.7, 1))
            hold("Letter", Mm, 60); expr(Mm, "worried" if t > 17.9 else "happy"); talk(N, t, 1.2); expr(N, "grin")
            Mm["neck"].rotation_euler = (0, 0, math.radians(6 * math.sin(t * 3)))
            cam((5.3, 5.2, 1.45), (5.55, 7.75, 1.15), 28, t, t0)
        else:
            Bk = CH["baker"]; dk = PROPS["Duck"]
            place(N, 10.8, 7.7, 0.1, face=(11.9, 7.8, 1)); N["toward"] = (11.9, 7.0, 1)
            place(Bk, 12.1, 7.9, 0.1, face=(10.8, 7.7, 1)); hold("Bread", Bk, 55)
            dk.location = (11.45, 7.15, 0.12); dk.rotation_euler = (0, math.radians(18 * math.sin(t * 2.3)), math.radians(140 + 20 * math.sin(t * 1.7)))
            if n == 11:
                talk(N, t, 1.3, 1); expr(N, "grin"); expr(Bk, "worried")
                cam((11.4, 5.0, 1.3), (11.45, 7.55, 0.85), 26, t, t0)
            elif n == 12:
                B.pose(N, arms=(0, 0), arms_out=(30, 30), head=(-4, 0)); expr(N, "shock"); expr(Bk, "shock")
                cam_on(N, 1.35, -25, 0.0, 30, t, t0, 0.06, -0.15)
            elif n == 13:
                B.pose(N, arms=(0, 0), arms_out=(70, 70), head=(-10, 0)); expr(N, "shock" if t < 23.2 else "grin"); expr(Bk, "shock")
                cam((8.4, 4.3, 2.0), (10.9, 7.8, 0.95), 24, t, t0, 0.04)
            else:
                idle(N, t); expr(N, "grin"); expr(Bk, "shock")
                cx = 19.0 - 9.0 * sm((t - 23.95) / 0.9)
                car_ = PROPS["Car"]; car_.location = (cx, 11.0, 0.02)
                car_.rotation_euler = (0, math.radians(-3 * pop(t, 24.85, 0.4)), math.radians(90))
                cam((8.3, 6.0, 1.35), (12.6, 10.0, 1.0), 24, t, t0, 0.03)
        bloop_scale(N, t, NINA_BLOOPS)
    else:  # Saturday night at the park
        Ni, Th, Da = park_family(t)
        Ni["toward"] = (STAGE.x, STAGE.y, 1.5); Th["toward"] = (599.7, 6.0, 1.0)
        mayor_mode = "talk"
        crowd = "watch"
        if n == 15:
            mayor_mode = "talk"
            cam((603.6, -1.6, 3.3), (600.0, 10.0, 3.2), 22, t, t0, 0.04)
        elif n == 16:
            cam((600.6, 9.3, 2.3), (600.0, 12.5, 2.15), 30, t, t0, 0.05)
        elif n == 17:
            shout(Ni, t); expr(Ni, "grin"); Ni["root"].location.z = 0.15 * abs(math.sin(t * 8))
            mayor_mode = "stunned"
            cam_on(Ni, 1.4, 20, 0.0, 30, t, t0, 0.06, -0.12)
        elif n == 18:
            B.pose(Ni, arms=(0, 0), arms_out=(60, 60), head=(-8, 0)); expr(Ni, "shock"); mayor_mode = "stunned"
            cam_on(Ni, 1.35, -20, 0.0, 30, t, t0, 0.06, -0.15)
        elif n == 19:
            B.pose(Ni, arms=(0, 0), arms_out=(70, 70), head=(-8, 0)); expr(Ni, "shock")
            crowd = "shield"; mayor_mode = "stunned"
            expr(Th, "shock"); expr(Da, "shock"); arms_set(Th, 150, 10); arms_set(Da, 150, 10)
            cam((594.2, 0.4, 2.7), (600.0, 9.5, 2.6), 22, t, t0, 0.04)
        elif n == 20:
            crowd = "groan"; mayor_mode = "sad"
            expr(Ni, "worried"); expr(Th, "worried"); expr(Da, "worried")
            cam((600.6, 11.0, 2.6), (599.5, 4.8, 0.55), 24, t, t0, 0.04)
        elif n in (21, 22):
            expr(Ni, "worried"); B.pose(Ni, arms=(0, 0), arms_out=(6, 6), head=(10, 0))
            mayor_mode = "sad"
            if t > W["tapped"]:
                B.pose(Th, arms=(70, 0), arms_out=(-30, 4), head=(6, 0)); expr(Th, "smile")
            if n == 21:
                cam((599.95, 6.9, 1.35), (598.85, 8.95, 1.1), 28, t, t0, 0.05)
            else:
                talk(Th, t, 0.4); expr(Th, "smile")
                cam_on(Th, 1.3, 15, 0.0, 30, t, t0, 0.06, -0.12)
        elif n == 23:
            expr(Ni, "neutral"); B.pose(Ni, arms=(0, 0), arms_out=(4, 4), head=(4, 0))
            Ni["toward"] = (THEO_P.x, THEO_P.y - 1.0, 1.0)
            cam_on(Ni, 1.3, -10, 0.0, 30, t, t0, 0.06, -0.12)
        elif n == 24:
            crowd = "count"
            cam((600.6, 11.0, 2.6), (599.5, 4.8, 0.55), 24, t, t0, 0.04)
        elif n == 25:
            mayor_mode = "cheer" if t > W["one"] else "talk"
            crowd = "count"
            cam((600.5, 9.6, 2.25), (600.0, 12.5, 2.3), 28, t, t0, 0.05)
        elif n == 26:
            expr(Ni, "neutral" if t < W["faded2"] else "smile")
            cam_on(Ni, 1.6, 25, 0.05, 28, t, t0, 0.05, -0.2)
        elif n == 27:
            expr(Ni, "happy"); expr(Th, "happy"); expr(Da, "happy")
            cam((599.0, 6.6, 1.5), (598.4, 8.9, 1.15), 26, t, t0, 0.05)
        elif n == 28:
            crowd = "cheer"; mayor_mode = "cheer"
            cam((600.0, -2.5, 1.6), (600.0, 14.0, 8.5), 20, t, t0, 0.03)
        elif n == 29:
            crowd = "cheer"; mayor_mode = "cheer"
            cheer(Ni, t, 1); cheer(Th, t, 2); cheer(Da, t, 3); expr(Ni, "happy"); expr(Th, "grin"); expr(Da, "happy")
            cam((597.9, 12.2, 1.2), (598.6, 6.0, 4.2), 22, t, t0, 0.03)
        elif n == 30:
            talk(Th, t, 0.8, 1); expr(Th, "grin")
            cam_on(Th, 1.4, 20, 0.0, 30, t, t0, 0.06, -0.12)
        else:
            Ni["toward"] = (THEO_P.x, THEO_P.y - 1.0, 1.0)
            if t < W["b8"]:
                shout(Ni, t); expr(Ni, "grin")
            else:
                B.pose(Ni, arms=(0, 0), arms_out=(35, 35), head=(-6, 0)); expr(Ni, "shock")
            cam_on(Ni, 1.35, -15, 0.0, 30, t, t0, 0.05, -0.12)
        park_crowd(t, crowd)
        park_mayor(t, mayor_mode)
        bloop_scale(Ni, t, NINA_BLOOPS)
