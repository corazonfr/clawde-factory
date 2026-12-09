# "In This Town: Every Time You Hum, Plants Grow" - scene build + per-frame state, timed to voice/words.json
# (Adam, 1.35x pitched). Run inside Blender (via town/tools/bl.py): build() once, then state(f) before each frame render.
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
MARKER = "Ivy_torso"

# word cues (s), from voice/words.json
W = dict(grow=1.50, except_=3.98, breakfast=4.96, hummed1=5.72, hmm1=7.38, shot=10.14, mom=11.22, school=12.44, hummed2=12.92,
         ferns=14.74, burst=15.12, lopez=16.66, home=18.64, hummed3=19.26, grew1=21.48, cat=22.92, sunday=24.90, bell=27.38,
         rose=28.72, leaned=29.74, hmm4=31.50, grew2=32.64, grew3=33.30, bus=34.68, flattened=35.26, gasped=36.66,
         who=37.37, breath=39.46, me=40.06, sorry=41.74, promise=42.94, slowly=45.38, blue=48.62, night=49.62,
         smiled=51.30, hummed5=52.26, pop=52.80, sighed=55.08, oh=55.66)

SHOTS = [0.0, 1.8, 3.75, 5.3, 7.2, 9.0, 10.9, 12.4, 14.6, 16.2, 18.2, 20.4, 22.6, 24.5, 26.7, 29.0, 30.7, 32.3, 34.8,
         37.2, 38.85, 40.5, 42.2, 43.8, 45.3, 47.4, 49.4, 51.1, 52.7, 54.8]

def sm(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)

def pop(t, tw, d=0.25):
    u = (t - tw) / d
    return math.sin(math.pi * u) if 0 <= u <= 1 else 0.0

def boing(u):
    """0 -> 1 with a springy overshoot"""
    if u <= 0: return 0.0
    if u >= 1: return 1.0
    return 1 - math.exp(-6 * u) * math.cos(10 * u)

def grow(t, ta, dur, s0, s1):
    return s0 + (s1 - s0) * boing((t - ta) / dur)

def lin(h):
    return B.srgb(h)

# ---------------- build ----------------
CH = {}
PROPS = {}
NAMES = {"ivy": "Ivy", "mom": "Mom", "lopez": "Lopez", "bell": "Bell", "judge": "Judge", "baby": "Baby", "hum": "Hummer"}
NFOLK = 14
KIDS = {"Ivy"} | {f"Folk{i}" for i in range(NFOLK) if i % 3 == 0}
PARK = 600.0
KIT = 800.0
SCHOOL = 300.0
BED = 1000.0
STREET_TREES = [(-15.0 + 10 * i, 19.5) for i in range(6)]   # growable trees in front of the far houses
DESKS = [(SCHOOL - 1.0 + k * 1.6, 0.4 - r * 1.5) for r in range(2) for k in range(3)]
SHOW_POTS = [(596.2, 6.0), (596.9, 6.1), (597.6, 5.95), (605.8, 6.0), (606.5, 6.1), (607.2, 5.95)]
NNOTE = 4

def build():
    B.wipe()
    st = B.col("Set")
    B.ground(st)
    for i, x in enumerate(range(-30, 51, 10)):
        B.house(st, x, 23, 7, 6, 4.2 + (i % 3) * 0.8, ["#f2d27a", "#9fc6e8", "#f4a3a3", "#c7e3a6", "#f4f1ea", "#e8b98a", "#b9a6e0"][i % 7], ["#a8453a", "#4a5a7a", "#6a4a3a"][i % 3], face=-1)
    for i, x in enumerate(range(-25, 46, 10)):
        B.house(st, x, 1, 7, 6, 4.6, ["#e8b98a", "#c7e3a6", "#9fc6e8", "#f2d27a", "#f4a3a3", "#f4f1ea"][i % 6], ["#4a5a7a", "#a8453a"][i % 2], face=1)
    for k, (x, y) in enumerate(STREET_TREES):
        S.grow_tree(f"STree{k}", x, y, 0.95)
    for x in (-25.0, 35.0, 45.0):
        B.tree(st, x, 19.5, 0.9)
    S.classroom(SCHOOL); S.kitchen(KIT); S.park(PARK); S.bedroom(BED)
    for n in list(bpy.data.objects):
        if n.name.startswith(("Kite", "kite", "Cake", "cake_", "bed_can", "bed_shoe")):
            n.hide_render = True
    S.crib("Crib", BED + 1.3, 1.6)
    B.world_sky(); B.sun(az=200, el=50, strength=3.2); B.render_setup(1080, 1920, 8)
    B.character("Ivy", shirt="#f2cf4a", pants="#3f6fb5", skin="#c98a5f", hair="#4a2c1c", hair_style="bun", top="dress", accent="#e2453c", kid=True)
    B.character("Mom", shirt="#e07a8a", pants="#3d3d44", skin="#c98a5f", hair="#4a2c1c", hair_style="long", top="sweater", accent="#f4f1ea")
    B.character("Lopez", shirt="#5a7ab5", pants="#2a2d33", skin="#e0a77f", hair="#2a201a", hair_style="fringe", top="jacket", accent="#f2cf4a")
    B.character("Bell", shirt="#9a6ad5", pants="#4a4d55", skin="#f3c9a3", hair="#ececec", hair_style="bun", top="sweater", accent="#f4f1ea")
    B.character("Judge", shirt="#2f4f8a", pants="#2a2d33", skin="#8a5a3c", hair="#1d1a22", hair_style="hat", top="jacket", accent="#e2453c")
    B.character("Baby", shirt="#8fc4f0", pants="#8fc4f0", skin="#c98a5f", hair="#4a2c1c", hair_style="bald", top="tee", accent="#f4f1ea", scale=0.62, kid=True)
    B.character("Hummer", shirt="#e8b04a", pants="#3b5b9a", skin="#b9805a", hair="#2a201a", hair_style="cap", top="hoodie", accent="#f4f1ea")
    folks = [("#c25a3a", "#3b3f52", "#ffd9b8", "#d9a441", "long", "tee"), ("#5d9a5a", "#4a4d55", "#8a5a3c", "#1d1a22", "curly", "tee"),
             ("#3f6fb5", "#6b4a2a", "#e0a77f", "#3a2a20", "cap", "hoodie"), ("#e08ab0", "#3b5b9a", "#f3c9a3", "#c9a441", "bun", "jacket"),
             ("#f08a2c", "#2f4f8a", "#b9805a", "#1d1a22", "spiky", "tee"), ("#8a5a3c", "#3d3d44", "#ffd9b8", "#7a4a2a", "fringe", "sweater"),
             ("#e8c45a", "#5d3a7a", "#8a5a3c", "#2a201a", "long", "dress"), ("#4a9a8a", "#2a2d33", "#f3c9a3", "#5a3b2a", "fringe", "jacket")]
    for i in range(NFOLK):
        sh, pa, sk, ha, hs, tp = folks[i % 8]
        B.character(f"Folk{i}", shirt=sh, pants=pa, skin=sk, hair=ha, hair_style=hs, top=tp, kid=(i % 3 == 0),
                    accent=["#f4f1ea", "#f2cf4a", "#e2453c", "#3f9fd5"][i % 4])
    # growables
    S.pot_plant("StreetPlant", 3.95, 7.55, 0.1, pot="#3f6fb5")
    S.pot_plant("KitPlant", KIT - 0.45, 0.5, 0.775)
    for k, (x, y) in enumerate(DESKS):
        S.fern(f"Fern{k}", x, y, 0.73)
    for k, (x, y) in enumerate(((SCHOOL - 1.15, 2.1), (SCHOOL + 1.15, 2.0), (SCHOOL - 3.8, -1.0), (SCHOOL + 3.9, -0.8))):
        S.fern(f"FernX{k}", x, y, 0.0)
    S.show_table("BellTable", PARK, 6.0, 1.6, "#f4f1ea")
    S.show_table("JudgeTable", PARK + 3.4, 6.2, 1.8, "#2f6fdc")
    S.show_table("ShowL", 596.9, 6.0, 2.2, "#f4a3c4")
    S.show_table("ShowR", 606.5, 6.0, 2.2, "#f2cf4a")
    S.rose("Rose", PARK, 6.0, 0.79)
    for k, (x, y) in enumerate(SHOW_POTS):
        S.pot_plant(f"ShowPot{k}", x, y, 0.79, leaf=["#3fa34a", "#5dbf4a", "#2f8a3a"][k % 3],
                    pot=["#c8643a", "#3f6fb5", "#e2453c"][k % 3])
    S.ribbon("Ribbon")
    S.fern("Sprout", BED + 1.3, 1.36, 0.78, leaf="#7ddc4a")
    for k in range(NNOTE):
        S.music_note(f"Note{k}", ["#2a2a5a", "#c2306a", "#2a6a9a", "#7a3aa0"][k % 4])
    S.cat("Cat", 0, -500, 0.0, 1.0)
    reconnect()
    return {"objects": len(bpy.data.objects)}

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
    names = ["StreetPlant", "KitPlant", "BellTable", "JudgeTable", "Rose", "Ribbon", "Sprout", "Cat", "Sun"]
    names += [f"STree{k}" for k in range(len(STREET_TREES))] + [f"Fern{k}" for k in range(len(DESKS))]
    names += [f"FernX{k}" for k in range(4)] + [f"ShowPot{k}" for k in range(len(SHOW_POTS))] + [f"Note{k}" for k in range(NNOTE)]
    for n in names:
        PROPS[n] = o[n]
    PROPS["_base"] = {n: tuple(o[n].location) for n in names}

# ---------------- world: day / night ----------------
DAY = dict(hor="#cfe8ff", top="#4a90e2", s=1.35, sun=3.2, sunc="#fff4e2", exp=-0.35)
NIGHT = dict(hor="#28305e", top="#070a1e", s=0.55, sun=0.25, sunc="#9fb4ff", exp=0.05)

def set_world(a):
    nt = bpy.context.scene.world.node_tree
    ramp = next(n for n in nt.nodes if n.type == "VALTORGB")
    bg = next(n for n in nt.nodes if n.type == "BACKGROUND")
    ramp.color_ramp.elements[0].color = (*lin(a["hor"]), 1)
    ramp.color_ramp.elements[1].color = (*lin(a["top"]), 1)
    bg.inputs["Strength"].default_value = a["s"]
    s = PROPS["Sun"]; s.data.energy = a["sun"]; s.data.color = lin(a["sunc"])
    bpy.context.scene.view_settings.exposure = a["exp"]
    g = bpy.data.materials["glassSky"].node_tree.nodes["Principled BSDF"]
    night = a is NIGHT
    g.inputs["Base Color"].default_value = (*lin("#1a2350" if night else "#9fd2f5"), 1)
    g.inputs["Emission Color"].default_value = (*lin("#1a2350" if night else "#9fd2f5"), 1)
    bpy.data.objects["bed_lamp"].data.energy = 160 if night else 600
    bpy.data.objects["bed_lamp"].data.color = lin("#ffc98a" if night else "#fff2dc")

# ---------------- poses ----------------
def place(ch, x, y, z=0.0, face=None, s=1.0):
    r = ch["root"]
    r.location = (x, y, z)
    base = 0.78 if ch["name"] in KIDS else (0.78 * 0.62 if ch["name"] == "Baby" else 1.0)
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

def hum(ch, t, seed=0):
    """swaying, eyes-half-shut, happy humming"""
    a = math.sin(t * 5 + seed)
    B.pose(ch, arms=(6 * a, -6 * a), arms_out=(14 + 6 * a, 14 - 6 * a), head=(-6, 14 * a))
    ch["root"].rotation_euler[1] = math.radians(4 * a)
    expr(ch, "happy")

def idle(ch, t, seed=0):
    B.pose(ch, arms=(math.sin(t * 1.6 + seed) * 3, -math.sin(t * 1.6 + seed) * 3), head=(0, math.sin(t * 0.9 + seed) * 4), arms_out=(4, 4))

def walk(ch, t, speed=1.0, seed=0, amp=28):
    p = math.sin(t * 8 * speed + seed)
    B.pose(ch, arms=(-amp * p, amp * p), legs=(amp * p, -amp * p), head=(0, 0))

def cheer(ch, t, seed=0):
    a = math.sin(t * 9 + seed) * 12
    B.pose(ch, arms=(0, 0), arms_out=(150 + a, 150 - a), head=(-8, 0))

def shocked(ch, amt=40):
    B.pose(ch, arms=(0, 0), arms_out=(amt, amt), head=(-6, 0)); expr(ch, "shock")

def hush(ch):
    """hand clamped over the mouth"""
    B.pose(ch, arms=(0, 0), arms_out=(4, 4), head=(0, 0))
    ch["arms"][1].rotation_euler = (math.radians(-118), math.radians(32), 0)

def arms_set(ch, fwd, out=0.0):
    for o in ch["arms"]:
        o.rotation_euler = (math.radians(-fwd), math.radians(out * (1 if o.name.endswith("L") else -1)), 0)

def head_pt(ch, dz=0.0):
    r = ch["root"]
    return r.location + Vector((0, 0, (1.72 + dz) * r.scale.z))

# ---------------- music notes ----------------
def notes(ch, t, on):
    """notes float up and drift from the hummer's head"""
    for k in range(NNOTE):
        o = PROPS[f"Note{k}"]
        if not on:
            o.location = (0, -500, -60); continue
        u = ((t * 0.7 + k / NNOTE) % 1.0)
        h = head_pt(ch, 0.15)
        s = ch["root"].scale.z / 0.78
        o.location = (h.x + (0.25 + 0.15 * math.sin(t * 3 + k * 2)) * s * (1 if k % 2 else -1) * (0.4 + u),
                      h.y - 0.1, h.z + 0.6 * u * s)
        o.rotation_euler = (0, math.radians(15 * math.sin(t * 4 + k)), ch["root"].rotation_euler[2])
        sc = (1.2 * s) * math.sin(math.pi * u) ** 0.5
        o.scale = (sc, sc, sc)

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

def shot_of(t):
    i = 0
    while i + 1 < len(SHOTS) and t >= SHOTS[i + 1]: i += 1
    return i + 1, SHOTS[i]

def state(f):
    _state(f)
    cheat_to_camera()

# ---------------- growth over time (global, so every shot agrees) ----------------
def ramp(t, a, b, s0, s1):
    return s0 + (s1 - s0) * sm((t - a) / (b - a))

SHRINK = (45.5, 47.2)

def street_plant(t):
    s = grow(t, W["grow"], 0.6, 1.0, 4.0)
    return ramp(t, *SHRINK, s, 1.0) if t > SHRINK[0] else s

def kit_plant(t):
    s = ramp(t, W["hummed1"], 8.6, 1.0, 1.6)
    s = grow(t, W["shot"], 0.7, s, 5.2) if t > W["shot"] else s
    return ramp(t, *SHRINK, s, 1.0) if t > SHRINK[0] else s

def desk_fern(t, k):
    s = grow(t, W["ferns"] + 0.12 * k, 0.6, 0.001, 2.0)
    return ramp(t, *SHRINK, s, 0.001) if t > SHRINK[0] else s

def big_fern(t, k):
    s = grow(t, W["burst"] + 0.1 * k, 0.7, 0.001, 3.8)
    return ramp(t, *SHRINK, s, 0.001) if t > SHRINK[0] else s

def tree_s(t, k):
    s = ramp(t, W["hummed3"], 20.5, 0.95, 1.25)
    s = grow(t, W["grew1"] + 0.08 * k, 1.1, s, 4.6) if t > W["grew1"] else s
    return ramp(t, *SHRINK, s, 0.95) if t > SHRINK[0] else s

def rose_state(t):
    """(scale, tilt radians)"""
    if t > 44.0: return 1.0, 0.0
    s = ramp(t, W["hmm4"], 32.4, 1.0, 1.6)
    if t > W["grew2"]: s = grow(t, W["grew2"], 0.5, s, 6.0)
    if t > W["grew3"]: s = grow(t, W["grew3"], 1.1, 6.0, 14.0)
    tilt = ramp(t, 33.8, 34.7, 0.0, 0.3)
    if t > W["flattened"] - 0.1: tilt = 0.3 + (math.radians(75) - 0.3) * sm((t - W["flattened"] + 0.1) / 0.3)
    return s, tilt

def judge_table_z(t):
    if t > 44.0: return 1.0
    return 1.0 - 0.85 * sm((t - W["flattened"] - 0.12) / 0.12)

def show_pot(t):
    s = grow(t, W["grew2"], 0.7, 1.0, 2.4)
    return 1.0 if t > 44.0 else s

def sprout_s(t):
    s = grow(t, W["pop"], 0.35, 0.001, 0.55)
    return s + 0.25 * sm((t - 53.5) / 4.0) if t > 53.5 else s

def hummer_at(t):
    """who is humming right now (for the notes)"""
    if t < 1.8: return "hum"
    if 3.75 <= t < 5.3 or W["hummed1"] - 0.1 <= t < 8.7 or W["hummed2"] - 0.1 <= t < 14.6 or W["hummed3"] - 0.1 <= t < 20.5 \
            or W["hmm4"] - 0.15 <= t < 32.4:
        return "ivy"
    if t >= W["hummed5"] - 0.1: return "baby"
    return None

def apply_growth(t):
    P = PROPS
    def sc(n, s, z=None):
        P[n].scale = (s, s, s if z is None else z)
    sc("StreetPlant", street_plant(t)); sc("KitPlant", kit_plant(t))
    for k in range(len(DESKS)): sc(f"Fern{k}", desk_fern(t, k))
    for k in range(4): sc(f"FernX{k}", big_fern(t, k))
    for k in range(len(STREET_TREES)): sc(f"STree{k}", tree_s(t, k))
    rs, tilt = rose_state(t)
    sc("Rose", rs); P["Rose"].rotation_euler = (0, tilt, 0)
    P["JudgeTable"].scale = (1, 1, judge_table_z(t))
    for k in range(len(SHOW_POTS)): sc(f"ShowPot{k}", show_pot(t))
    sc("Sprout", sprout_s(t))
    P["Sprout"].rotation_euler = (0, 0, 0.3 * math.sin(t * 3))
    # the cat rides the top of the middle tree while it is huge
    ts = tree_s(t, 2)
    cat = P["Cat"]
    if ts > 2.6 and t < SHRINK[0]:
        x, y = STREET_TREES[2]
        cat.location = (x + 0.2, y - 1.0, 3.9 * ts - 0.08); cat.scale = (2.6, 2.6, 2.6)
        cat.rotation_euler = (0, 0, math.radians(10 * math.sin(t * 2)))
    else:
        cat.location = (0, -500, -60)
    # flowers sway a touch while growing
    for k in range(len(STREET_TREES)):
        P[f"STree{k}"].rotation_euler = (0, math.radians(1.5 * math.sin(t * 1.3 + k)), 0)

# ---------------- the flower show ----------------
BELL_P = Vector((600.0, 6.95, 0.0))
JUDGE_P = Vector((604.6, 7.9, 0.0))
IVY_SHOW = Vector((598.7, 4.5, 0.0))
IVY_LEAN = Vector((599.65, 5.2, 0.0))
MOM_SHOW = Vector((597.7, 4.2, 0.0))
CROWD = [(594.3, 4.0), (595.2, 3.4), (596.1, 4.1), (594.8, 5.6), (595.8, 2.4), (605.1, 3.6), (606.0, 4.2), (607.0, 3.5),
         (605.6, 2.5), (606.8, 2.6), (593.6, 3.0), (608.0, 4.4), (597.0, 2.6), (603.2, 2.9)]

def show_cast(t, crowd="watch", ivy="stand"):
    Iv, Bl, Jd, Mo = CH["ivy"], CH["bell"], CH["judge"], CH["mom"]
    place(Bl, BELL_P.x, BELL_P.y, 0, face=(600.0, 4.0, 1.0)); idle(Bl, t, 2); expr(Bl, "happy")
    place(Jd, JUDGE_P.x, JUDGE_P.y, 0, face=(602.0, 4.0, 1.0)); idle(Jd, t, 3); expr(Jd, "neutral")
    place(Mo, MOM_SHOW.x, MOM_SHOW.y, 0, face=(600.0, 6.5, 1.0)); idle(Mo, t, 4); expr(Mo, "smile")
    if ivy == "stand":
        place(Iv, IVY_SHOW.x, IVY_SHOW.y, 0, face=(600.0, 6.5, 1.0)); idle(Iv, t); expr(Iv, "smile")
    else:
        place(Iv, IVY_LEAN.x, IVY_LEAN.y, 0, face=(600.0, 6.0, 1.0))
    Iv["toward"] = (600.0, 6.0, 1.0); Bl["toward"] = (600.0, 4.0, 1.0); Jd["toward"] = (601.5, 4.0, 1.0)
    for i, (x, y) in enumerate(CROWD):
        ch = CH[f"f{i}"]
        place(ch, x, y, 0, face=(600.5, 6.5, 1.2))
        a = math.sin(t * 9 + i)
        if crowd == "watch":
            idle(ch, t, i); expr(ch, "smile" if i % 2 else "happy")
        elif crowd == "shock":
            B.pose(ch, arms=(0, 0), arms_out=(50 + 10 * a, 50 - 10 * a), head=(-8, 0)); expr(ch, "shock")
        elif crowd == "stare":
            idle(ch, t, i); expr(ch, "worried" if i % 2 else "shock")
        else:
            cheer(ch, t, i); expr(ch, "happy" if i % 2 else "grin")
    return Iv, Bl, Jd, Mo

# ---------------- per-frame ----------------
def _state(f):
    t = f / FPS
    n, t0 = shot_of(t)
    hide_all()
    for c in CH.values():
        B.set_expr(c, "smile"); B.pose(c)
        c["root"].rotation_euler = (0, 0, 0)
    set_world(NIGHT if n >= 27 else DAY)
    apply_growth(t)
    Iv, Mo, Lo = CH["ivy"], CH["mom"], CH["lopez"]
    hm = hummer_at(t)

    if n == 1:  # the rule: a passer-by hums, the pot plant shoots up
        H = CH["hum"]
        place(H, 3.0, 7.85, 0.1, face=(3.0, 4.0, 1.0)); hum(H, t, 1)
        if t > W["grow"] + 0.15: expr(H, "shock"); B.pose(H, arms=(0, 0), arms_out=(35, 35), head=(-8, 20))
        cam((3.25, 4.6, 1.55), (3.45, 7.7, 1.45), 26, t, t0, 0.05)
    elif n == 2:  # everybody keeps their tunes to themselves
        for i, x in enumerate((-12.6, -11.5, -10.3)):
            ch = CH[f"f{i + 5}"]
            place(ch, x, 7.8 + 0.15 * (i % 2), 0.1, face=(x, 4.0, 1.0))
            if i == 1: hush(ch); expr(ch, "worried")
            else: idle(ch, t, i); expr(ch, "neutral")
        cam((-11.5, 4.5, 1.6), (-11.5, 7.8, 1.25), 26, t, t0, 0.05)
    elif n == 3:  # except Ivy
        place(Iv, -20.0, 7.8, 0.1, face=(-20, 5, 1)); hum(Iv, t)
        cam((-19.85, 5.45, 1.25), (-20.0, 7.8, 1.15), 32, t, t0, 0.06)
    elif n in (4, 5, 6, 7):  # breakfast
        place(Iv, KIT + 0.3, 1.35, 0, face=(KIT + 0.3, 0.0, 1)); Iv["toward"] = (KIT + 0.1, -1, 1)
        place(Mo, KIT + 1.55, 1.0, 0, face=(KIT + 0.3, 1.35, 1)); Mo["toward"] = (KIT + 0.5, -1, 1)
        idle(Mo, t, 2); expr(Mo, "smile")
        if n == 4:
            if t > W["hummed1"] - 0.1: hum(Iv, t)
            else: idle(Iv, t); expr(Iv, "smile")
            cam((KIT + 0.3, -2.3, 1.6), (KIT + 0.2, 1.0, 1.15), 26, t, t0)
        elif n == 5:
            hum(Iv, t)
            cam((KIT - 0.35, -0.55, 1.3), (KIT, 0.95, 1.15), 28, t, t0, 0.05)
        elif n == 6:
            shocked(Iv, 45); Iv["neck"].rotation_euler = (math.radians(-25), 0, 0)
            B.pose(Mo, arms=(0, 0), arms_out=(45, 45), head=(-15, 0)); expr(Mo, "shock")
            cam((KIT - 1.2, -1.6, 0.9), (KIT - 0.4, 0.7, 1.9), 22, t, t0, 0.04)
        else:
            shocked(Iv, 45); shocked(Mo, 60)
            Mo["neck"].rotation_euler = (math.radians(-20), 0, 0)
            cam_on(Mo, 1.4, 20, 0.0, 30, t, t0, 0.06, -0.1)
    elif n in (8, 9, 10):  # school
        place(Lo, SCHOOL, 2.7, 0, face=(SCHOOL + 0.6, -1.5, 1)); Lo["toward"] = (SCHOOL + 0.3, -1.5, 1)
        place(Iv, SCHOOL + 0.6, -0.3, 0, face=(SCHOOL, 2.7, 1)); Iv["toward"] = (SCHOOL, 2.7, 1)
        for i, (x, y) in enumerate(((SCHOOL - 1.0, -0.3), (SCHOOL + 2.2, -0.3), (SCHOOL - 1.0, -1.8), (SCHOOL + 2.2, -1.8))):
            ch = CH[f"f{i * 3}"]; place(ch, x, y, 0, face=(SCHOOL, 2.7, 1)); idle(ch, t, i); expr(ch, "neutral")
        if n == 8:
            if t > W["hummed2"] - 0.1: hum(Iv, t)
            else: idle(Iv, t); expr(Iv, "neutral")
            idle(Lo, t); expr(Lo, "neutral")
            cam_on(Iv, 1.35, 30, 0.02, 30, t, t0, 0.06, -0.12)
        elif n == 9:
            shocked(Iv, 50); shocked(Lo, 50)
            for i in range(4): expr(CH[f"f{i * 3}"], "shock")
            cam((SCHOOL + 0.6, -3.2, 2.2), (SCHOOL + 0.6, 0.8, 1.2), 22, t, t0, 0.04)
        else:
            a = math.sin(t * 2.5)
            B.pose(Lo, arms=(0, 0), arms_out=(60, 60), head=(0, 35 * a)); expr(Lo, "shock")
            Lo["toward"] = (SCHOOL - 0.4, -1.5, 1)
            cam_on(Lo, 1.6, -10, 0.05, 28, t, t0, 0.05, -0.1)
    elif n in (11, 12, 13):  # the walk home
        if n == 11:
            x = 1.0 + 0.9 * (t - t0)
            place(Iv, x, 7.8, 0.1, face=(x + 1, 7.8, 1)); Iv["toward"] = (x + 0.6, 5.0, 1)
            walk(Iv, t, 0.8, 0, 22)
            if hm == "ivy": expr(Iv, "happy"); Iv["neck"].rotation_euler = (math.radians(-6), 0, math.radians(12 * math.sin(t * 5)))
            cam((x + 0.9, 5.4, 1.35), (x, 7.8, 1.1), 28, t, t0, 0.0)
        elif n == 12:
            place(Iv, 3.0, 7.6, 0.1, face=(5.0, 19.5, 4)); shocked(Iv, 40); Iv["neck"].rotation_euler = (math.radians(-25), 0, 0)
            cam((2.0, 5.0, 0.5), (4.5, 19.5, 9.0), 16, t, t0, 0.03)
        else:
            x, y = STREET_TREES[2]
            cz = 3.9 * tree_s(t, 2)
            cam((x - 1.4, y - 5.2, cz + 0.9), (x + 0.2, y - 1.0, cz + 0.25), 30, t, t0, 0.04)
    elif n in range(14, 21):  # Sunday: the flower show
        crowd = "watch"
        if n in (18, 19): crowd = "shock"
        if n == 20: crowd = "stare"
        Iv, Bl, Jd, Mo = show_cast(t, crowd, "lean" if n in (16, 17) else "stand")
        if n == 14:
            cam((600.6, -3.6, 2.8), (600.8, 6.2, 1.6), 22, t, t0, 0.04)
        elif n == 15:
            talk(Bl, t, 0.5); expr(Bl, "happy")
            cam((600.15, 4.35, 1.35), (600.0, 6.6, 1.3), 28, t, t0, 0.05)
        elif n == 16:
            B.pose(Iv, arms=(10, 10), arms_out=(6, 6), head=(18, 0)); Iv["root"].rotation_euler[0] = math.radians(-12)
            expr(Iv, "happy")
            cam((602.0, 3.6, 1.35), (599.8, 5.6, 1.0), 28, t, t0, 0.05)
        elif n == 17:
            if hm == "ivy": hum(Iv, t)
            else: B.pose(Iv, arms=(10, 10), arms_out=(6, 6), head=(12, 0)); expr(Iv, "worried")
            Iv["root"].rotation_euler[0] = math.radians(-10)
            cam_on(Iv, 1.3, 60, 0.02, 30, t, t0, 0.05, -0.12)
        elif n == 18:
            place(Iv, IVY_SHOW.x, IVY_SHOW.y, 0, face=(600.0, 6.5, 3.0)); shocked(Iv, 50)
            Iv["neck"].rotation_euler = (math.radians(-25), 0, 0)
            shocked(Bl, 60); shocked(Mo, 50); expr(Jd, "shock")
            cam((597.2, -1.4, 1.0), (601.2, 6.2, 3.4), 20, t, t0, 0.03)
        elif n == 19:
            shocked(Iv, 50); shocked(Bl, 60); shocked(Mo, 50); shocked(Jd, 70)
            cam((601.0, -2.6, 2.2), (602.6, 6.4, 1.6), 22, t, t0, 0.04)
        else:
            B.pose(Jd, arms=(0, 0), arms_out=(4, 4), head=(0, 0)); expr(Jd, "angry")
            Jd["arms"][1].rotation_euler = (math.radians(-80), math.radians(-35), 0)
            expr(Iv, "worried"); expr(Bl, "sad")
            cam_on(Jd, 1.6, 25, 0.0, 28, t, t0, 0.05, -0.1)
    elif n in (21, 22):  # owning it
        Iv, Bl, Jd, Mo = show_cast(t, "stare", "stand")
        place(Iv, 600.9, 4.7, 0, face=(JUDGE_P.x, JUDGE_P.y, 1.2)); Iv["toward"] = (602.5, 6.8, 1.2)
        expr(Jd, "neutral")
        if n == 21:
            k = sm((t - W["breath"] + 0.3) / 0.5) * (1 - sm((t - W["breath"] - 0.4) / 0.4))
            B.pose(Iv, arms=(0, 0), arms_out=(10 + 25 * k, 10 + 25 * k), head=(-10 * k, 0)); expr(Iv, "neutral")
            if t > W["me"] - 0.1:
                expr(Iv, "sad"); Iv["arms"][1].rotation_euler = (math.radians(-60), math.radians(25), 0)
            cam_on(Iv, 1.35, 15, 0.0, 30, t, t0, 0.05, -0.12)
        else:
            B.pose(Iv, arms=(0, 0), arms_out=(6, 6), head=(14, 0)); expr(Iv, "sad")
            cam_on(Iv, 1.25, -20, -0.05, 32, t, t0, 0.06, -0.14)
    elif n == 23:  # the promise: hand over mouth
        place(Iv, -20.0, 7.8, 0.1, face=(-20, 5, 1)); hush(Iv); expr(Iv, "smile")
        cam((-19.85, 5.95, 1.25), (-20.0, 7.8, 1.2), 32, t, t0, 0.06)
    elif n == 24:  # a whole week: kitchen, mouth shut, the plant still huge
        place(Iv, KIT + 0.3, 1.35, 0, face=(KIT + 0.3, 0.0, 1)); hush(Iv); expr(Iv, "neutral")
        Iv["root"].rotation_euler[2] = 0
        cam((KIT - 0.2, -1.9, 1.5), (KIT - 0.1, 1.0, 1.6), 22, t, t0, 0.04)
    elif n == 25:  # every plant shrinks back
        place(Iv, 4.8, 7.8, 0.1, face=(5.0, 19.5, 3)); idle(Iv, t); expr(Iv, "happy")
        Iv["neck"].rotation_euler = (math.radians(-15), 0, 0)
        cam((2.0, 5.0, 0.5), (4.5, 19.5, 8.0), 16, t, t0, 0.03)
    elif n == 26:  # Mrs. Bell still wins her blue ribbon
        Iv, Bl, Jd, Mo = show_cast(t, "cheer", "stand")
        place(Jd, 601.0, 6.95, 0, face=(BELL_P.x, BELL_P.y, 1.2))
        r = PROPS["Ribbon"]
        if t > W["blue"] - 0.3:
            r.location = tuple(head_pt(Bl, -0.62) + Vector((0, -0.28, 0))); r.rotation_euler = (0, 0, 0)
            B.pose(Bl, arms=(25, 25), arms_out=(30, 30), head=(-6, 0)); expr(Bl, "grin")
        else:
            B.pose(Jd, arms=(0, 70), arms_out=(4, 4)); r.location = tuple(head_pt(Jd, -0.55) + Vector((-0.35, -0.3, 0)))
        expr(Iv, "happy")
        cam((599.8, 3.8, 1.55), (600.3, 6.8, 1.35), 26, t, t0, 0.05)
    else:  # that night: the baby brother
        Bb = CH["baby"]
        place(Bb, BED + 1.3, 1.66, 0.2, face=(BED + 1.3, -1.0, 0.6)); Bb["seated"] = True
        for o in Bb["legs"]: o.rotation_euler = (math.radians(-85), 0, 0)
        arms_set(Bb, 30, 20); expr(Bb, "smile")
        place(Iv, BED + 0.35, 1.05, 0, face=(BED + 1.3, 1.6, 0.6)); Iv["toward"] = (BED + 0.6, -1.0, 1.0)
        Bb["toward"] = (BED + 1.3, -1.0, 1.0)
        if n == 27:
            arms_set(Iv, 60 + 10 * math.sin(t * 3), 5); Iv["neck"].rotation_euler = (math.radians(18), 0, 0); expr(Iv, "smile")
            cam((BED + 0.5, -2.2, 1.65), (BED + 0.9, 1.3, 0.85), 26, t, t0, 0.05)
        elif n == 28:
            expr(Bb, "happy"); idle(Iv, t)
            if hm == "baby":
                Bb["neck"].rotation_euler = (math.radians(-6), 0, math.radians(15 * math.sin(t * 5)))
            cam((BED + 1.25, 0.35, 0.85), (BED + 1.3, 1.62, 0.78), 30, t, t0, 0.06)
        elif n == 29:
            expr(Bb, "grin" if t > W["pop"] else "happy")
            Bb["neck"].rotation_euler = (math.radians(-6), 0, math.radians(15 * math.sin(t * 5)))
            shocked(Iv, 30)
            cam((BED + 1.0, 0.15, 1.15), (BED + 1.3, 1.5, 0.75), 28, t, t0, 0.05)
        else:
            Bb["neck"].rotation_euler = (math.radians(-6), 0, math.radians(15 * math.sin(t * 5))); expr(Bb, "happy")
            B.pose(Iv, arms=(0, 0), arms_out=(8, 8), head=(10 if t < W["oh"] else -4, 0))
            expr(Iv, "sad" if t < W["oh"] else "grin")
            cam_on(Iv, 1.45, 30, 0.05, 28, t, t0, 0.05, -0.15)
    if n != 26:
        PROPS["Ribbon"].location = (0, -500, -60)
    notes(CH[hm], t, True) if hm else notes(Iv, t, False)
