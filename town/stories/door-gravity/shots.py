# "In This Town: Every Time You Slam a Door, Gravity Flips" - scene build + per-frame state, timed to voice/words.json
# (Adam, 1.35x pitched). Run inside Blender (via town/tools/bl.py): build() once, then state(f) before each frame render.
import sys, math, importlib
sys.path.insert(0, r"D:/clawde-factory/town/engine")
importlib.invalidate_caches()
import blocky as B, sets as S
importlib.reload(B); importlib.reload(S)
import bpy
from mathutils import Vector, Euler

FPS = 30
END = 57.8
TOTAL = int(round(END * FPS))
MARKER = "Finn_torso"

# word cues (s), from voice/words.json
W = dict(slam0=0.96, flips=1.38, gently=3.98, except_=4.58, monday=5.18, clean=6.08, stomped=6.80, slam1=7.84, fell=8.12, thud=8.98,
         bed=10.10, breakfast=10.72, slam2=12.28, pancakes=12.73, cat=13.52, mom=14.39, finn=15.50, upside=16.28, was=16.86, nope=17.79,
         school=18.40, slam3=19.52, klass=20.10, lopez=21.39, saturday=22.63, hall=24.28, band=25.05, cake=25.81, biggest=26.45,
         first=28.15, mayor=28.94, wait=29.77, grabbed=30.64, slam4=32.18, up=33.40, band2=34.29, balloons=34.74, cake2=35.38,
         hung=36.04, stared=37.94, dangling=38.90, me=40.34, mad=41.22, closed=42.96, click1=45.24, floated=45.62, even=46.60,
         splat=47.15, mayor2=47.79, night=48.70, click2=51.01, perfect=51.51, climbed=52.02, smiled=52.80, home=53.41,
         through=54.42, uhoh=55.36, slam5=55.91)

SHOTS = [0.0, 1.35, 2.2, 3.3, 4.5, 5.2, 6.65, 7.75, 8.95, 9.95, 10.85, 12.15, 12.68, 13.48, 14.35, 15.45, 16.82, 17.68, 18.35,
         19.42, 20.08, 21.3, 22.55, 23.95, 25.02, 25.78, 26.42, 28.1, 28.92, 30.42, 31.88, 33.35, 34.26, 34.8, 35.42, 36.02,
         37.9, 38.9, 40.3, 41.2, 42.92, 44.1, 45.58, 46.58, 47.22, 48.66, 50.9, 51.98, 53.38, 54.4, 55.3, 55.88]
SLAMS = [(W["slam0"], 1), (W["slam1"], 1), (W["slam2"], 0.8), (W["slam3"], 1), (W["slam4"], 2.2), (W["splat"], 1.2), (W["slam5"], 1)]

def sm(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
def cl(x): return max(0.0, min(1.0, x))
lin = B.srgb

# ---------------- build ----------------
CH, PROPS = {}, {}
NAMES = {"finn": "Finn", "mom": "Mom", "lopez": "Lopez", "mayor": "Mayor", "rule": "Rule"}
NFOLK = 12
KIDS = {"Finn"} | {f"Folk{i}" for i in range(NFOLK) if i % 3 == 0}
SCHOOL, HALL, KIT, BED = 300.0, 600.0, 800.0, 1000.0
BDX = BED + 0.35                 # bedroom door centre
SDX = SCHOOL + 3.45              # classroom door centre
NPUFF, NBLOB, NBAL, NMESS = 14, 20, 8, 7
RIGB = (BED - 1.8, 1.6)
CK = (HALL + 3.0, 4.2)           # the cake's plinth
LP = (HALL - 4.3, 3.0)           # the mayor's lamp post
MESS = [(0.2, -0.3), (1.3, 0.6), (2.3, -0.2), (1.9, 1.4), (-0.3, 0.9), (2.8, 1.0), (0.9, -0.9)]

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
    S.classroom(SCHOOL); S.kitchen(KIT); S.bedroom(BED); S.town_hall(HALL)
    for n in list(bpy.data.objects):
        if n.name.startswith(("bed_can", "bed_shoe", "class_win")):
            n.hide_render = True
    S.swing_door("DoorA", 0.0, 19.94, colour="#3f6fb5"); S.swing_door("DoorB", -10.0, 19.94, colour="#5d9a5a")
    S.swing_door("BedDoor", BDX, 3.4, 1.1, 2.25, "#e07b39", flap=True)
    S.swing_door("ClassDoor", SDX, 3.4, 1.1, 2.3, "#3f6fb5")
    S.fridge_door("Fridge", KIT)
    for k in range(9):  # chalk strokes on the board (no words)
        B.block(f"class_chalk{k}", (0.3 + 0.2 * (k % 3), 0.02, 0.05), (SCHOOL - 1.5 + 1.4 * (k % 3), 3.29, 2.2 - 0.4 * (k // 3)), 0.0, B.mat("chalkWhite", "#f4f4ee", 0.9), coll=st)
    for k, x in enumerate((-6.6, 0.0, 6.6)):
        S.sky_cloud(f"SkyCloud{k}", HALL + x, 2.4 + 0.6 * (k % 2), 11.0, 6.4, 8.0)
    S.lamp_post("LampM", LP[0], LP[1], energy=20); S.lamp_post("LampN", HALL + 5.6, 1.0, energy=20)
    B.block("CakePlinth", (1.9, 1.9, 0.35), (CK[0], CK[1], 0.175), 0.04, B.mat("trim_#ffffff", "#ffffff", 0.5), coll=st)
    S.big_cake("BigCake")
    B.world_sky(); B.sun(az=200, el=50, strength=3.2); B.render_setup(1080, 1920, 8)
    B.character("Finn", shirt="#f2b92c", pants="#3b5b9a", skin="#f3c9a3", hair="#a8451f", hair_style="spiky", top="hoodie", kid=True)
    B.character("Mom", shirt="#9a6ad5", pants="#3d3d44", skin="#f3c9a3", hair="#a8451f", hair_style="long", top="sweater", accent="#f4f1ea")
    B.character("Lopez", shirt="#5a7ab5", pants="#2a2d33", skin="#e0a77f", hair="#2a201a", hair_style="bun", top="jacket", accent="#f2cf4a")
    B.character("Mayor", shirt="#2f3f6f", pants="#2a2d33", skin="#b9805a", hair="#1d1a22", hair_style="hat", top="jacket", accent="#f4f1ea")
    B.character("Rule", shirt="#3fa08a", pants="#5d3a7a", skin="#8a5a3c", hair="#1d1a22", hair_style="curly", top="tee", accent="#f2cf4a")
    folks = [("#c25a3a", "#3b3f52", "#ffd9b8", "#d9a441", "long", "tee"), ("#5d9a5a", "#4a4d55", "#8a5a3c", "#1d1a22", "curly", "tee"),
             ("#3f6fb5", "#6b4a2a", "#e0a77f", "#3a2a20", "cap", "hoodie"), ("#e08ab0", "#3b5b9a", "#f3c9a3", "#c9a441", "bun", "jacket"),
             ("#f08a2c", "#2f4f8a", "#b9805a", "#1d1a22", "spiky", "tee"), ("#c25a8a", "#3d3d44", "#ffd9b8", "#7a4a2a", "fringe", "sweater"),
             ("#e8c45a", "#5d3a7a", "#8a5a3c", "#2a201a", "long", "dress"), ("#4a9a8a", "#2a2d33", "#f3c9a3", "#5a3b2a", "fringe", "jacket")]
    for i in range(NFOLK):
        sh, pa, sk, ha, hs, tp = folks[i % 8]
        B.character(f"Folk{i}", shirt=sh, pants=pa, skin=sk, hair=ha, hair_style=hs, top=tp, kid=(i % 3 == 0),
                    accent=["#f4f1ea", "#f2cf4a", "#e2453c", "#3f9fd5"][i % 4])
    o = bpy.data.objects
    B.block("MayorSash", (0.16, 0.36, 0.86), (0, 0, 1.13), 0.02, B.mat("sash", "#f2c040", 0.4), o["Mayor"], pr).rotation_euler[1] = math.radians(38)
    for n, f in (("DrumA", 1), ("DrumB", 4)):
        S.drum(n); o[n].parent = o[f"Folk{f}"]; o[n].location = (0, -0.46, 0.98)
    S.trumpet("Trumpet"); o["Trumpet"].parent = o["Folk2_neck"]; o["Trumpet"].location = (0, -0.24, 0.1)
    # the cake on the mayor: cake round his legs, icing on the hat, shoulders and nose
    sp, ic = B.mat("sponge", "#f4d9a6", 0.6), B.mat("icing", "#f4a3c4", 0.4)
    B.empty("CakeMush", (0, -500, -60), coll=pr)
    for k, (sx, sy, sz, x, y, z, m) in enumerate(((1.9, 1.6, 0.4, 0, 0, 0.2, sp), (1.6, 1.35, 0.3, 0.05, 0, 0.45, ic), (1.2, 0.95, 0.3, -0.05, 0, 0.7, sp), (1.0, 0.75, 0.16, 0.03, 0, 0.88, ic),
                                                  (0.5, 0.5, 0.2, 1.1, -0.5, 0.1, ic), (0.4, 0.4, 0.16, -1.2, -0.3, 0.08, sp), (0.3, 0.3, 0.14, 0.7, -1.0, 0.07, ic))):
        B.block(f"CakeMush{k}", (sx, sy, sz), (x, y, z), 0.12, m, o["CakeMush"], pr, segs=4)
    nk = o["Mayor_neck"]
    B.empty("HatCake", (0, 0, 0), parent=nk, coll=pr)
    for k, (sx, sy, sz, x, y, z, m) in enumerate(((0.74, 0.7, 0.2, 0, 0, 0.68, sp), (0.8, 0.76, 0.1, 0, 0, 0.78, ic), (0.14, 0.14, 0.14, 0.05, -0.05, 0.9, B.mat("apple", "#d4302c", 0.3)),
                                                  (0.13, 0.05, 0.26, 0.17, -0.36, 0.64, ic), (0.1, 0.05, 0.34, -0.2, -0.36, 0.6, ic), (0.1, 0.07, 0.08, 0.0, -0.235, 0.21, ic), (0.1, 0.05, 0.09, 0.16, -0.225, 0.1, ic))):
        B.block(f"HatCake{k}", (sx, sy, sz), (x, y, z), 0.05, m, o["HatCake"], pr, segs=4)
    for k in range(NBLOB):
        B.block(f"Blob{k}", (0.2, 0.2, 0.17), (0, -500, -60), 0.07, ic if k % 3 else sp, coll=pr)
    for k in range(NPUFF):
        B.block(f"Puff{k}", (0.5, 0.5, 0.45), (0, -500, -60), 0.2, B.mat("puff", "#ffffff", 0.9, emit=0.35), coll=pr, segs=4).visible_shadow = False
    for k in range(NBAL):
        S.balloon(f"Bal{k}", ["#e2453c", "#f2cf4a", "#3f9fd5", "#5dbf8a", "#9a6ad5"][k % 5])
    for k in range(NMESS):   # the messy floor: socks, books, a ball
        sz = [(0.34, 0.26, 0.07), (0.16, 0.34, 0.12), (0.28, 0.28, 0.28), (0.4, 0.3, 0.08), (0.14, 0.3, 0.1), (0.3, 0.22, 0.3), (0.26, 0.2, 0.06)][k]
        B.block(f"Mess{k}", sz, (0, -500, -60), min(sz) * (0.45 if k == 2 else 0.25), B.mat(f"mess{k}", ["#3f9fd5", "#f4f1ea", "#e2453c", "#5dbf8a", "#f48fb1", "#f2cf4a", "#9a6ad5"][k], 0.6), coll=pr, segs=4)
    S.cat("Cat", 0, -500, 0.0, 1.0)
    B.block("BedCover", (1.75, 1.9, 0.36), (BED - 1.8, 1.05, 0.93), 0.09, B.mat("blanket", "#e2453c", 0.85), coll=st)
    rig = B.empty("BedRig", (RIGB[0], RIGB[1], 0), coll=st)   # the whole bed falls as one piece
    for n in ("bed_frame", "bed_mattress", "bed_blanket", "bed_pillow", "BedCover"):
        o[n].parent = rig; o[n].location -= Vector((RIGB[0], RIGB[1], 0))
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
    for n in ["Sun", "Cat", "DoorA", "DoorB", "BedDoor", "BedDoor_flap", "ClassDoor", "Fridge", "HallL", "HallR", "BigCake", "CakeMush", "HatCake", "BedRig", "BedCover",
              "DrumA", "DrumB", "Trumpet", "kit_butter", "kit_plate", "kit_juice"] + [f"kit_pancake{k}" for k in range(3)] + [f"Blob{k}" for k in range(NBLOB)] \
            + [f"Puff{k}" for k in range(NPUFF)] + [f"Bal{k}" for k in range(NBAL)] + [f"Mess{k}" for k in range(NMESS)]:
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
        ch["neck"].rotation_euler[2] += dd * (1 - k) * (0.4 if ch.get("flipped") else -0.4)

def hide_all():
    for ch in CH.values():
        ch["root"].location = (0, -500, -50); ch["root"].rotation_euler = (0, 0, 0); ch["seated"] = False; ch["target"] = None
        ch["neck"].scale = (1, 1, 1)

def expr(ch, e): B.set_expr(ch, e)
def head(ch, s): ch["neck"].scale = (s, s, s)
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

def arms_crossed(ch, t=0):
    pose(ch, arms=(62, 68), arms_out=(-44, -44), head=(8, 0)); expr(ch, "angry")
def flail(ch, t, seed=0, amt=1.0, e="shock"):
    k = math.sin(t * 17 + seed) * amt
    pose(ch, arms_out=(95 + 35 * k, 95 - 35 * k), legs=(28 * k, -28 * k), head=(-6, 0)); expr(ch, e)

# ---------------- gravity ----------------
H2 = 0.98                        # half an adult's height
def flip(ch, k, a, H, z0=0.0):
    """k: 0 standing on the floor (z0) .. 1 standing on the ceiling (H); a: 0 upright .. 1 head down"""
    r = ch["root"]; s = r.scale.z; hh = H2 * s
    C = Vector((r.location.x, r.location.y, z0 + hh + (H - hh - z0 - hh) * k))
    rz = r.rotation_euler[2]
    r.rotation_euler = (0, math.pi * a, rz)
    r.location = C - Euler((0, math.pi * a, rz)).to_matrix() @ Vector((0, 0, hh))
    ch["flipped"] = a > 0.5

def fall(ch, t, ta, dur, H, z0=0.0):
    """fall up: accelerate, hit the ceiling, one small bounce"""
    u = (t - ta) / dur
    if u <= 0: return False
    if u < 1: flip(ch, u * u, sm(u * 1.1), H, z0)
    else:
        v = (t - ta - dur)
        flip(ch, 1 - 0.09 * abs(math.sin(v * 9)) * math.exp(-v * 5), 1.0, H, z0)
    return True

def obj_fall(o, base, t, ta, dur, z1, spin=1.0):
    """a loose thing: from its resting place up to z1, upside down"""
    u = (t - ta) / dur
    if u <= 0: o.location = base; o.rotation_euler = (0, 0, 0); return
    k = u * u if u < 1 else 1 - 0.05 * abs(math.sin((t - ta - dur) * 11)) * math.exp(-(t - ta - dur) * 6)
    o.location = (base[0], base[1], base[2] + (z1 - base[2]) * k)
    o.rotation_euler = (0, math.pi * spin * sm(u), 0)

def rigid(o, piv, hh, H, t, ta, dur, k=None, a=None):
    """flip a prop (root at its base, half height hh) up to the ceiling H"""
    if k is None:
        u = max(0.0, (t - ta) / dur); k = u * u if u < 1 else 1 - 0.05 * abs(math.sin((u - 1) * dur * 10)) * math.exp(-(u - 1) * dur * 6); a = sm(u)
    C = Vector((piv[0], piv[1], piv[2] + hh + (H - piv[2] - 2 * hh) * k))
    R = Euler((0, math.pi * a, 0)).to_matrix()
    o.rotation_euler = (0, math.pi * a, 0); o.location = C - R @ Vector((0, 0, hh))
    return R

def hang(ch, anchor, sway, side=0, face=None):
    """dangle UP from a fixed point by one hand (gravity is flipped): side 0 = left hand, 1 = right"""
    r = ch["root"]; s = 0.78 if ch["name"] in KIDS else 1.0
    r.scale = (s, s, s)
    d = Vector(face) - Vector(anchor)
    rz = math.atan2(d.x, -d.y)
    e = Euler((0, math.pi + sway, rz)); sx = 1 if side == 0 else -1
    r.rotation_euler = e
    r.location = Vector(anchor) - e.to_matrix() @ Vector((sx * 0.46 * s, 0, 2.08 * s))
    ch["seated"] = True; ch["flipped"] = True

def hc(ch):
    r = ch["root"]
    return Vector(r.location) + r.rotation_euler.to_matrix() @ Vector((0, 0, r.scale.z * 1.72))

# ---------------- camera ----------------
def shake(t):
    for ts, a in SLAMS:
        u = t - ts
        if 0 <= u < 0.5:
            q = 0.045 * a * math.exp(-u * 8)
            return Vector((q * math.sin(u * 95), 0, q * math.cos(u * 80)))
    return Vector((0, 0, 0))
def cam(pos, look, lens, t, t0, push=0.04):
    k = 1 - push * sm((t - t0) / 3.0)
    p, l = Vector(pos), Vector(look); s = shake(t)
    B.camera(tuple(l + (p - l) * k + s), tuple(l + s), lens)
def cam_head(ch, dist, side, lens, t, t0, push=0.06, dz=0.0, lz=-0.1):
    """look at a head from `side` degrees off the direction the character faces"""
    h = hc(ch) + Vector((0, 0, lz)); rz = ch["root"].rotation_euler[2] + math.radians(side)
    cam(tuple(h + Vector((math.sin(rz), -math.cos(rz), 0)) * dist + Vector((0, 0, dz))), tuple(h), lens, t, t0, push)
def shot_of(t):
    i = 0
    while i + 1 < len(SHOTS) and t >= SHOTS[i + 1]: i += 1
    return i + 1, SHOTS[i]

# ---------------- doors, puffs, crowd ----------------
def door(name, deg): PROPS[name].rotation_euler = (0, 0, -math.radians(deg))
def hall_doors(deg):
    PROPS["HallL"].rotation_euler = (0, 0, -math.radians(deg)); PROPS["HallR"].rotation_euler = (0, 0, math.radians(deg))
def swing(t, ts, a0, dur=0.14, rebound=6):
    """open at a0, shut at ts, with a small shiver"""
    u = (t - ts + dur) / dur
    if u <= 0: return a0
    if u < 1: return a0 * (1 - u * u)
    return rebound * abs(math.sin((t - ts) * 22)) * math.exp(-(t - ts) * 9)
def grip(deg):
    """world position of the right-hand giant door's handle"""
    a = math.radians(deg)
    return Vector((HALL + 2.2 - 2.0 * math.cos(a) + 0.3 * math.sin(a), 7.85 - 2.0 * math.sin(a) - 0.3 * math.cos(a), 1.75))
def puffs(x, y, z0, z1, w, t, ts, s=1.0):
    for k in range(NPUFF):
        u = (t - ts) / 0.55
        if 0 < u < 1:
            sx = 1 if k % 2 else -1; v = (k // 2) / (NPUFF // 2 - 1)
            PROPS[f"Puff{k}"].location = (x + sx * w * (1 + 0.9 * u), y - 0.25 - 0.7 * u * s, z0 + (z1 - z0) * v + 0.12 * s * math.sin(k * 2.7))
            q = s * (0.42 + 0.22 * math.sin(k * 4.1)) * math.sin(math.pi * (0.15 + 0.85 * u))
            PROPS[f"Puff{k}"].scale = (q, q, q)

BAND = [(1, -3.9, 5.0), (2, -2.75, 4.6), (4, -1.6, 5.0)]
CROWD = [(0, -2.6, 0.6), (5, -1.5, 1.2), (3, -0.4, 0.5), (7, 0.6, 1.3), (6, 1.6, 0.6), (8, 2.7, 1.2), (9, 3.6, 0.5), (10, -3.8, 1.4), (11, 4.6, 1.5)]
BALS = [(-5.2, 5.6), (-4.8, 5.9), (5.3, 5.6), (5.7, 5.9), (-2.0, 2.2), (1.2, 2.4), (3.7, 2.2), (-0.9, 3.0)]
CLOUDZ = 11.0
def gone(*names):
    for i in names: CH[f"f{i}"]["root"].location = (0, -500, -50)
def plaza(t, mode):
    """the band, crowd, balloons and cake on the plaza. mode: ground | up (falling) | cloud | down (floating back)"""
    for n in ("DrumA", "DrumB", "Trumpet"): PROPS[n].scale = (1, 1, 1)
    people = [(i, x, y, "band") for i, x, y in BAND] + [(i, x, y, "crowd") for i, x, y in CROWD]
    for j, (i, x, y, kind) in enumerate(people):
        ch = CH[f"f{i}"]; ta = W["up"] + 0.07 * ((j * 5) % 7)
        place(ch, HALL + x, y, 0, face=(HALL + (0 if kind == "crowd" else x), 7.5 if kind == "crowd" else -4, 1.5))
        if kind == "band":
            a = math.sin(t * 16 + i)
            if i == 2: pose(ch, arms=(108, 108), arms_out=(-30, -30), head=(-6 + 3 * a, 0))
            else: pose(ch, arms=(52 + 18 * a, 52 - 18 * a), arms_out=(-14, -14), head=(4 * a, 0))
            expr(ch, "happy")
            if i == 2: place(ch, HALL + x, y, 0, face=(HALL + x + 2.2, y - 3.0, 1)); ch["seated"] = True
        else: idle(ch, t, i); expr(ch, "happy" if i % 2 else "smile")
        if mode == "up":
            flail(ch, t, i) if t > ta else (pose(ch, arms_out=(40, 40)), expr(ch, "shock"))
            fall(ch, t, ta, 1.35, CLOUDZ)
        elif mode == "cloud":
            idle(ch, t, i); flip(ch, 1, 1, CLOUDZ); expr(ch, ["shock", "angry", "worried", "neutral"][i % 4])
        elif mode == "down":
            k = 1 - sm((t - W["click1"] - 0.15 - 0.03 * (j % 5)) / 1.7)
            pose(ch, arms_out=(70 + 10 * math.sin(t * 5 + i), 70 - 10 * math.sin(t * 5 + i)), legs=(10, -10)); expr(ch, "happy" if i % 2 else "smile")
            flip(ch, k, sm((k - 0.25) / 0.5), CLOUDZ)
    for k, (x, y) in enumerate(BALS):
        o = PROPS[f"Bal{k}"]; z = 0.0; sw = 0.08 * math.sin(t * 1.7 + k)
        if mode == "up": z = 9.0 * cl((t - W["up"] - 0.1 * k) / 2.2) ** 1.4
        elif mode == "cloud": z = 9.0
        elif mode == "down": z = 9.0 * (1 - sm((t - W["click1"] - 0.2) / 1.7))
        o.location = (HALL + x + sw, y, z); o.rotation_euler = (0, sw, 0)
    ck = PROPS["BigCake"]; b = (CK[0], CK[1], 0.35)
    if mode == "ground": ck.location = b; ck.rotation_euler = (0, 0, 0)
    elif mode == "up": rigid(ck, b, 0.75, CLOUDZ, t, W["up"] + 0.25, 1.5)
    else: rigid(ck, b, 0.75, CLOUDZ, t, 0, 1, 1, 1)
def clear_balloons():
    for k in (4, 5, 6, 7): PROPS[f"Bal{k}"].location = (0, -500, -60)
MF = (HALL - 1.9, 2.6)           # where the mayor comes down

# ---------------- per-frame ----------------
def state(f):
    _state(f)
    cheat_to_camera()

def _state(f):
    t = f / FPS
    n, t0 = shot_of(t)
    hide_all()
    for c in CH.values():
        c["flipped"] = False; expr(c, "smile"); pose(c); c["root"].rotation_euler = (0, 0, 0)
    for k, o in PROPS.items():
        if k.startswith(("Puff", "Blob", "Bal", "Mess")) or k in ("Cat", "BigCake", "CakeMush"):
            o.location = (0, -500, -60); o.rotation_euler = (0, 0, 0)
    for k in ("DrumA", "DrumB", "Trumpet", "HatCake"): PROPS[k].scale = (0.001,) * 3
    for k in ("DoorA", "DoorB", "BedDoor", "ClassDoor", "Fridge"): door(k, 0)
    hall_doors(0); PROPS["BedDoor_flap"].rotation_euler = (0, 0, 0)
    PROPS["BedRig"].location = (RIGB[0], RIGB[1], 0); PROPS["BedRig"].rotation_euler = (0, 0, 0); PROPS["BedCover"].hide_render = n < 46
    K = KIT
    for k in range(3): PROPS[f"kit_pancake{k}"].location = (K + 0.3, 0.85, 0.83 + k * 0.032); PROPS[f"kit_pancake{k}"].rotation_euler = (0, 0, 0)
    PROPS["kit_butter"].location = (K + 0.3, 0.85, 0.94); PROPS["kit_juice"].location = (K - 0.2, 0.8, 0.86)
    set_world(NIGHT if n >= 46 else DAY)
    _shot(t, n, t0, *(CH[k] for k in ("finn", "mom", "lopez", "mayor", "rule")))

def _shot(t, n, t0, Fi, Mo, Lo, My, Ru):
    w = W
    if n in (1, 2):  # the rule: a neighbour slams the front door and falls into the sky
        door("DoorA", swing(t, w["slam0"], 80)); puffs(0.0, 19.9, 0.2, 2.2, 0.55, t, w["slam0"])
        place(Ru, 0.95, 18.75, 0.02, face=(0.2, 14.0, 1)); ta = w["slam0"] + 0.22
        if t < w["slam0"]: pose(Ru, arms=(20, 20), arms_out=(10, 60 + 50 * sm((t - 0.5) / 0.4)), head=(4, 0)); expr(Ru, "angry")
        elif t < ta: pose(Ru, arms_out=(20, 20)); expr(Ru, "shock")
        else:
            flail(Ru, t); u = t - ta; flip(Ru, 5.2 * u * u + 0.4 * u, 0.5 * sm(u / 0.5) + 0.5 * sm((u - 0.5) / 0.6), 3.9)
        if n == 1: cam((0.75, 14.1, 1.5), (0.5, 19.0, 1.5), 27, t, t0, 0.06)
        else:
            cz = 0.96 + 1.98 * (5.2 * (t - ta) ** 2 + 0.4 * (t - ta))
            cam((1.2, 14.4, 0.7), (0.9, 18.8, min(11, 0.6 + 0.92 * cz)), 26, t, t0, 0.0)
    elif n in (3, 4):  # everybody closes doors very, very gently
        dg = 42 - 38 * sm((t - 2.2) / 2.2); door("DoorB", dg); a = math.radians(dg); c5 = CH["f5"]
        place(c5, -10.55 + 1.45 * math.cos(a), 19.15 - 0.95 * math.sin(a), 0.02 + 0.05 * abs(math.sin(t * 3)), face=(-10.1, 15.0, 1))
        pose(c5, arms=(14, 75), arms_out=(8, 5), legs=(6, -6), head=(10, -14)); expr(c5, "worried" if t > 3.0 else "neutral")
        if n == 3: cam((-9.3, 14.5, 1.55), (-9.7, 19.0, 1.35), 27, t, t0, 0.08)
        else: cam_head(c5, 1.75, 8, 28, t, t0, 0.08, 0.05, -0.15)
    elif n == 5:  # except Finn
        place(Fi, -20.0, 7.8, 0.1, face=(-20, 5, 1)); arms_crossed(Fi)
        cam((-19.8, 5.3, 1.1), (-20.0, 7.8, 1.05), 30, t, t0, 0.1)
    elif n <= 10:  # Monday: the bedroom
        ts = w["slam1"]; ta = w["fell"]
        door("BedDoor", swing(t, ts, 105)); puffs(BDX, 3.35, 0.2, 2.2, 0.5, t, ts)
        for k, (x, y) in enumerate(MESS):
            hz = [0.035, 0.06, 0.14, 0.04, 0.05, 0.15, 0.03][k]
            obj_fall(PROPS[f"Mess{k}"], (BED + x, y, hz), t, ta + 0.03 * k, 0.45, 3.0 - hz)
        if n == 6:
            place(Mo, BED + 1.75, 1.7, 0, face=(BED + 0.7, 0.2, 1)); place(Fi, BED + 0.55, 0.9, 0, face=(BED + 1.2, 0.2, 1))
            talk(Mo, t, 0.8); expr(Mo, "angry")
            arms_crossed(Fi)
            cam((BED + 1.1, -2.9, 1.6), (BED + 1.15, 1.4, 1.05), 25, t, t0)
        elif n == 7:
            y = 3.0 - 2.1 * cl((t - t0) / 1.0)
            place(Fi, BDX + 0.1, y, 0.04 * abs(math.sin(t * 12)), face=(BDX + 0.1, -3, 1)); walk(Fi, t, 1.5, 38); expr(Fi, "angry")
            cam((BED + 0.8, -2.3, 1.2), (BED + 0.5, 1.8, 0.95), 26, t, t0, 0.05)
        else:
            place(Fi, BDX + 0.75, 1.9, 0, face=(BED + 1.0, -3, 1))
            if t < ts: pose(Fi, arms=(10, 10), arms_out=(5, 85), head=(0, 25)); expr(Fi, "angry")
            elif t < ta: pose(Fi, arms_out=(15, 30)); expr(Fi, "angry" if t < ts + 0.12 else "shock")
            else: flail(Fi, t, 0, math.exp(-max(0, t - w["thud"]) * 3))
            fall(Fi, t, ta, w["thud"] - ta, 3.0)
            if n == 8: cam((BED + 1.0, -2.6, 1.45), (BED + 0.85, 1.9, 1.5), 22, t, t0, 0.03)
            elif n == 9:
                pose(Fi, arms_out=(45, 45), legs=(8, -8), head=(-8, 10 * math.sin(t * 5))); expr(Fi, "shock" if t < 9.5 else "worried")
                cam_head(Fi, 1.95, 10, 26, t, t0, 0.08, -0.35, 0.05)
            else:
                rigid(PROPS["BedRig"], (RIGB[0], RIGB[1], 0), 0.46, 3.0, t, w["bed"], 0.38)
                pose(Fi, arms_out=(50, 50), head=(0, 25)); expr(Fi, "shock")
                cam((BED + 0.2, -3.6, 1.3), (BED - 0.55, 1.6, 1.55), 20, t, t0, 0.03)
    elif n <= 18:  # breakfast
        K = KIT; ts = w["slam2"]
        door("Fridge", swing(t, ts, 100)); puffs(K - 2.6, 2.0, 0.3, 2.0, 0.5, t, ts, 0.8)
        place(Fi, K - 1.75, 1.5, 0, face=(K - 1.2, -2, 1)); place(Mo, K + 1.35, 1.35, 0, face=(K + 0.6, -2, 1))
        pose(Mo, arms=(40, 10), head=(6, 0))
        ct = PROPS["Cat"]; ct.scale = (1.5,) * 3; ct.rotation_euler = (0, 0, math.radians(-25)); ct.location = (K - 0.45, 0.95, 0.775)
        p0, c0, m0 = w["pancakes"], w["cat"], w["mom"]
        for k in range(3):
            o = PROPS[f"kit_pancake{k}"]
            obj_fall(o, (K + 0.3, 0.85, 0.83 + k * 0.032), t, p0 + 0.07 * (2 - k), 0.5, 2.985 - 0.032 * (2 - k))
            if t > p0: o.location.x += 0.22 * (k - 1) * sm((t - p0) / 0.5)
        obj_fall(PROPS["kit_butter"], (K + 0.3, 0.85, 0.94), t, p0, 0.45, 2.9); obj_fall(PROPS["kit_juice"], (K - 0.2, 0.8, 0.86), t, p0 + 0.15, 0.5, 2.9)
        if t > c0:
            u = cl((t - c0) / 0.5)
            ct.rotation_euler = (0, math.pi * sm(u), math.radians(-25)); ct.location = (K - 0.45, 0.95, 0.775 + 2.225 * u * u)
        if t > m0: flail(Mo, t, 1, math.exp(-max(0, t - m0 - 0.6) * 4)); fall(Mo, t, m0, 0.5, 3.0)
        if n == 11:
            pose(Fi, arms=(10, 10), arms_out=(5, 70), head=(8, 0)); expr(Fi, "angry")
            cam((K - 0.6, -2.6, 1.55), (K - 1.05, 1.5, 1.05), 24, t, t0, 0.06)
        elif n == 12:
            pose(Fi, arms_out=(5, 90 - 60 * sm((t - ts) / 0.2)), head=(6, 20)); expr(Fi, "angry")
            cam((K - 1.2, -0.9, 1.35), (K - 2.1, 1.7, 1.05), 25, t, t0, 0.04)
        elif n == 13:
            expr(Mo, "shock"); pose(Mo, arms_out=(50, 50), head=(-14, 0))
            cam((K + 0.5, -1.7, 1.3), (K + 0.55, 1.0, 1.55 + 0.35 * sm((t - p0) / 0.5)), 25, t, t0, 0.02)
        elif n == 14:
            expr(Mo, "shock"); pose(Mo, arms_out=(50, 50), head=(-14, 0))
            cam((K - 0.5, -1.6, 1.25), (K - 0.35, 1.0, 1.3 + 0.7 * sm((t - c0) / 0.5)), 25, t, t0, 0.02)
        elif n == 15:
            cam((K + 1.0, -2.5, 1.4), (K + 1.1, 1.35, 1.5), 23, t, t0, 0.03)
        else:
            place(Fi, K - 0.95, 0.1, 0, face=(K - 0.4, -3, 1)); pose(Fi, arms_out=(10, 10))
            flip(Fi, 1, 1, 3.0); expr(Fi, "worried")
            talk(Mo, t, 0.7, 1); expr(Mo, "angry" if n == 16 and t > w["finn"] + 0.3 else "neutral")
            if n == 16: cam_head(Mo, 1.95, -8, 26, t, t0, 0.08, 0.05, 0.02)
            elif n == 17:
                pose(Mo, arms=(70, 10), arms_out=(-10, 8), head=(0, -14)); expr(Mo, "angry"); expr(Fi, "shock")
                cam((K + 0.15, -4.4, 1.4), (K + 0.15, 1.0, 1.75), 22, t, t0, 0.05)
            else:
                pose(Fi, arms_out=(24, 24), head=(0, 16 * math.sin((t - t0) * 13))); expr(Fi, "grin" if t < w["nope"] + 0.35 else "smile")
                cam_head(Fi, 1.5, 6, 28, t, t0, 0.08, 0.03, 0.02)
    elif n <= 22:  # school
        X = SCHOOL; ts = w["slam3"]; ta = w["klass"] + 0.05
        door("ClassDoor", swing(t, ts, 100)); puffs(SDX, 3.35, 0.2, 2.2, 0.5, t, ts)
        place(Fi, SDX - 0.1, 2.3, 0, face=(SDX - 0.8, -3, 1)); place(Lo, X + 0.4, 2.6, 0, face=(X, -3, 1)); talk(Lo, t, 0.8)
        for j, (i, x, y) in enumerate(((0, -1.0, -0.2), (3, 0.6, -0.2), (6, 2.2, -0.2), (9, 0.6, -1.7))):
            c = CH[f"f{i}"]; place(c, X + x, y + 1.25, 0, face=(X + 0.2, -6, 1)); idle(c, t, i); expr(c, "neutral")
            if t > ta: flail(c, t, i, math.exp(-max(0, t - ta - 0.6) * 4)); fall(c, t, ta + 0.04 * j, 0.5, 3.3)
        if t > ta: flail(Fi, t, 9, math.exp(-max(0, t - ta - 0.6) * 4)); fall(Fi, t, ta, 0.5, 3.3); pose(Lo, arms_out=(40, 40)); fall(Lo, t, ta + 0.1, 0.5, 3.3); expr(Lo, "shock")
        if n in (19, 20): gone(3, 6)
        if n == 19:
            place(Fi, SDX - 0.15, 3.0 - 0.9 * cl((t - t0) / 0.9), 0, face=(SDX - 0.5, -3, 1)); walk(Fi, t, 1.8, 40); expr(Fi, "angry")
            cam((X + 2.4, -2.3, 1.45), (X + 2.9, 2.5, 1.15), 24, t, t0, 0.06)
        elif n == 20:
            pose(Fi, arms_out=(5, 95 - 60 * sm((t - ts) / 0.2)), head=(6, 14)); expr(Fi, "angry" if t < ts + 0.25 else "neutral")
            cam((X + 2.8, -0.6, 1.2), (X + 3.2, 2.6, 1.1), 25, t, t0, 0.05)
        elif n == 21:
            cam((X + 0.7, -5.2, 1.5), (X + 0.6, 1.0, 1.75), 22, t, t0, 0.03)
        else:
            gone(0, 3, 6, 9)
            pose(Lo, arms=(8, 8), arms_out=(10, 72 + 10 * math.sin(t * 9)), head=(4 * math.sin(t * 6), 6)); expr(Lo, "happy" if t > 21.9 else "smile")
            cam((X + 0.5, -1.0, 1.5), (X + 0.35, 2.6, 1.72), 23, t, t0, 0.08)
    elif n <= 45:
        _hall(t, n, t0, Fi, My)
    else:
        _night(t, n, t0, Fi)

def _hall(t, n, t0, Fi, My):
    w = W; X = HALL; ts = w["slam4"]; crowd = [i for i, *_ in CROWD]
    if n <= 29:  # the grand opening
        hall_doors(62); plaza(t, "ground")
        place(My, X + 1.4, 3.7, 0, face=(X + 1.1, -3, 1)); idle(My, t); expr(My, "grin")
        if n >= 25: gone(*crowd); clear_balloons()
        if n == 23: cam((X + 0.5, -13.5, 2.2), (X, 6.0, 4.6 - 0.6 * sm((t - t0) / 1.5)), 24, t, t0, 0.12)
        elif n == 24: cam((X - 1.5, -4.5, 1.2), (X + 0.1, 7.0, 4.2), 21, t, t0, 0.08)
        elif n == 25: cam((X - 2.5, 0.8, 1.5), (X - 2.75, 4.8, 1.3), 23, t, t0, 0.06)
        elif n == 26:
            pose(My, arms=(10, 10), arms_out=(60 + 5 * math.sin(t * 6), 10)); cam((X + 2.5, 0.2, 1.5), (X + 2.35, 4.0, 1.25), 22, t, t0, 0.08)
        elif n == 27:
            place(Fi, X + 0.2, 5.4, 0, face=(X + 0.6, 0, 1)); pose(Fi, arms_out=(12, 12), head=(-16, 12 * math.sin(t * 2))); expr(Fi, "grin")
            My["root"].location = (0, -500, -50)
            cam((X + 0.7, 0.9, 0.6), (X + 0.1, 7.2, 2.75), 20, t, t0, 0.06)
        else:
            place(Fi, X + 1.95, 2.35, 0, face=(X + 2.3, -1, 1)); place(My, X + 1.0, 3.2, 0, face=(X + 1.5, 0, 1))
            if n == 28:
                pose(Fi, arms=(78, 78), arms_out=(4, 4), head=(-4, 18)); expr(Fi, "grin")
                cam((X + 2.2, -0.7, 1.35), (X + 2.35, 3.0, 1.15), 25, t, t0, 0.08)
            else:
                pose(My, arms=(88, 5), arms_out=(8, 8), head=(6 + 3 * math.sin(t * 7), 10)); expr(My, "neutral" if t < w["wait"] else "smile")
                arms_crossed(Fi)
                cam((X + 1.55, -0.6, 1.6), (X + 1.45, 3.0, 1.3), 24, t, t0, 0.07)
    elif n in (30, 31):  # the big slam
        plaza(t, "ground"); gone(*crowd); clear_balloons()
        if n == 30:
            place(Fi, X, 6.0, 0, face=(X, 0, 1)); hall_doors(50)
            g = sm((t - w["grabbed"] + 0.1) / 0.3); pose(Fi, arms=(-8 * g, -8 * g), arms_out=(10 + 72 * g, 10 + 72 * g), head=(10, 4 * math.sin(t * 8))); expr(Fi, "angry")
            cam((X + 0.5, 2.6, 0.85), (X + 0.05, 6.4, 1.35), 24, t, t0, 0.1)
        else:
            hall_doors(swing(t, ts, 50, 0.2, 10)); puffs(X, 7.5, 0.3, 5.0, 2.4, t, ts, 2.2)
            place(Fi, X, 6.0 - 1.1 * sm((t - ts + 0.2) / 0.25), 0, face=(X, 0, 1))
            if t < ts + 0.1: pose(Fi, arms=(40, 40), arms_out=(40, 40), head=(10, 0)); expr(Fi, "angry")
            else: pose(Fi, arms_out=(14, 14), head=(-4, 22 * math.sin((t - ts) * 4))); expr(Fi, "angry" if t < ts + 0.45 else "worried")
            cam((X + 0.7, -0.4, 1.2), (X + 0.05, 6.6, 2.3), 23, t, t0, 0.06)
    elif n <= 35:  # everything goes up
        hall_doors(22); plaza(t, "up")
        place(My, X + 1.4, 3.7, 0, face=(X + 1.1, -3, 1)); flail(My, t, 3); fall(My, t, w["up"] + 0.15, 1.5, CLOUDZ)
        if n == 32: cam((X + 0.4, -9.5, 1.5), (X, 4.0, 3.6 + 2.0 * sm((t - t0) / 0.9)), 22, t, t0, 0.02)
        elif n == 33: cam((X - 2.5, -0.6, 3.6), (X - 2.75, 4.8, 4.0 + 4.6 * cl((t - w["up"]) / 1.4) ** 2), 22, t, t0, 0.0)
        elif n == 34:
            cam((X + 0.6, -3.4, 2.6), (X + 0.5, 2.6, 5.6), 22, t, t0, 0.0)
            for k in range(NBAL): PROPS[f"Bal{k}"].location = (X - 1.9 + 0.66 * k + 0.2 * math.sin(t * 2 + k), 1.6 + 0.5 * (k % 3), 1.6 + (k * 7 % 5) * 0.85 + 4.2 * (t - t0))
        else:
            rigid(PROPS["BigCake"], (CK[0], CK[1], 0.35), 0.75, CLOUDZ, t, t0 - 0.35, 1.1)
            My["root"].location = (0, -500, -50)
            cam((CK[0] - 0.9, -3.0, 3.0), (CK[0], 4.2, 3.0 + 5.4 * sm((t - t0) / 0.6)), 22, t, t0, 0.0)
    elif n == 36:  # the mayor, by one hand
        hall_doors(22); plaza(t, "cloud")
        pose(My, legs=(22 * math.sin(t * 7), -22 * math.sin(t * 7)), arms_out=(180, 70 + 20 * math.sin(t * 6))); expr(My, "shock" if (t - t0) < 1.1 else "worried")
        hang(My, (LP[0] - 0.05, LP[1] - 0.28, 3.72), 0.2 * math.sin(t * 3.1), 0, face=(LP[0] + 0.6, -4, 3.7))
        cam((LP[0] + 1.0, -1.5, 3.3), (LP[0] + 0.25, LP[1], 4.35), 23, t, t0, 0.08)
    elif n == 37:  # everybody stares, from the clouds
        hall_doors(22); plaza(t, "cloud")
        for j, (i, x) in enumerate(((7, -2.0), (5, -1.0), (3, 0.0), (8, 1.0), (1, 2.0))):
            c = CH[f"f{i}"]; place(c, X + x, 1.8 + 0.3 * (j % 2), 0, face=(X, -6, 1)); idle(c, t, i); flip(c, 1, 1, CLOUDZ)
            c["neck"].rotation_euler[0] = math.radians(-10); expr(c, ["angry", "shock", "neutral", "angry", "worried"][j])
        cam((X + 0.3, -3.4, 7.4), (X, 2.0, 9.45), 25, t, t0, 0.08)
    elif n <= 42:  # owning it; the soft close
        deg = 22.0
        if n >= 41: deg = 22 - 22 * sm((t - w["closed"]) / (w["click1"] - w["closed"]))
        hall_doors(deg); plaza(t, "cloud"); a = grip(deg)
        hang(Fi, a, (0.2 if n == 38 else 0.07) * math.sin(t * 3.4), 0, face=(a.x - 0.3, 0, 1.75))
        pose(Fi, legs=(14 * math.sin(t * 5), -14 * math.sin(t * 5)), arms_out=(180, 26), head=(0, 5 * math.sin(t * 3)))
        expr(Fi, "worried" if t < w["me"] else "sad")
        if n == 38: cam((a.x + 0.5, 2.4, 2.1), (a.x + 0.15, 7.4, 2.75), 23, t, t0, 0.06)
        elif n == 39: cam_head(Fi, 1.7, 10, 27, t, t0, 0.08, 0.0, 0.02)
        elif n == 40: cam_head(Fi, 1.45, -14, 28, t, t0, 0.14, 0.05, 0.02)
        elif n == 41:
            expr(Fi, "neutral"); cam((X - 1.2, 1.0, 1.4), (X + 0.15, 7.4, 2.5), 21, t, t0, 0.06)
        else:
            expr(Fi, "worried" if t < w["click1"] else "smile"); cam((X - 0.5, 4.6, 2.1), (X + 0.2, 7.6, 2.1), 25, t, t0, 0.1)
    else:  # down again, and the cake
        plaza(t, "down")
        place(Fi, X + 0.5, 6.3, 0, face=(X + 0.4, 0, 1)); pose(Fi, arms_out=(60, 60)); expr(Fi, "happy")
        place(My, MF[0], MF[1], 0, face=(MF[0] + 0.2, -3, 1)); expr(My, "smile"); pose(My, arms_out=(50, 50))
        if n == 43:
            k = 1 - sm((t - w["click1"] - 0.15) / 1.5); flip(Fi, 0.22 * k, sm((k - 0.2) / 0.6), CLOUDZ)
            km = 1 - sm((t - w["click1"] - 0.1) / 1.4); flip(My, 0.5 * km, sm((km - 0.2) / 0.6), CLOUDZ)
            cam((X + 0.3, -9.0, 1.7), (X, 4.0, 5.2 - 1.7 * sm((t - t0) / 1.0)), 22, t, t0, 0.02)
        else:
            gone(*crowd); gone(1, 2, 4)
            for k in (4, 7): PROPS[f"Bal{k}"].location = (0, -500, -60)
            sp = w["splat"]; ck = PROPS["BigCake"]
            for i, sx in (("f5", 1), ("f7", -1)):
                place(CH[i], MF[0] + sx * 1.75, MF[1] + 1.1, 0, face=(MF[0] + sx, 0, 1)); pose(CH[i], arms_out=(35, 35), head=(-8, 0)); expr(CH[i], "shock" if t < 47.9 else "happy")
            if t < sp:
                u = cl((t - w["even"]) / (sp - w["even"]))
                ck.rotation_euler = (0, 0, 0.5 * u); ck.location = (MF[0], MF[1], 2.15 + 8.0 * (1 - u * u))
                pose(My, arms_out=(24, 24), head=(-18 * sm((t - w["even"]) / 0.3), 0)); expr(My, "happy" if t < w["even"] + 0.28 else "shock")
            else:
                ck.location = (0, -500, -60); u = t - sp
                q = 1 + 0.25 * math.exp(-u * 7) * math.cos(u * 25)
                PROPS["CakeMush"].location = (MF[0], MF[1], 0); PROPS["CakeMush"].scale = (q, q, 2 - q); PROPS["HatCake"].scale = (1, 1, 1)
                pose(My, arms_out=(48, 48)); expr(My, "shock" if u < 0.45 else "neutral")
                for k in range(NBLOB):
                    if u < 1.6:
                        a = k * 2.399; v = 1.6 + 1.6 * ((k * 7) % 5) / 5; vz = 2.4 + 1.8 * ((k * 3) % 4) / 4
                        o = PROPS[f"Blob{k}"]; o.location = (MF[0] + (0.5 + v * u) * math.cos(a), MF[1] - 0.2 + (0.5 + v * u) * math.sin(a), max(0.08, 1.4 + vz * u - 4.9 * u * u)); o.rotation_euler = (u * 7 + k, u * 5, 0)
            if n == 44: cam((MF[0] + 0.5, -2.8, 1.0), (MF[0] + 0.05, MF[1], 2.9), 21, t, t0, 0.03)
            else: cam((MF[0] + 0.3, -1.0, 1.55), (MF[0], MF[1], 1.4), 25, t, t0, 0.14)

def _night(t, n, t0, Fi):
    w = W; bx = RIGB[0]
    if n in (46, 47):  # one finger
        deg = 48 - 48 * sm((t - 49.0) / (w["click2"] - 49.0)); door("BedDoor", deg)
        a = math.radians(deg); tip = Vector((BDX - 0.55 + 0.98 * math.cos(a), 3.33 - 0.98 * math.sin(a), 1.0))
        place(Fi, tip.x + 0.42, tip.y - 0.55, 0, face=(tip.x - 0.1, -3, 1)); pose(Fi, arms=(8, 78), arms_out=(8, -4), head=(4, -12))
        expr(Fi, "neutral" if t < w["click2"] else "happy")
        if n == 46: cam((BED + 1.2, -1.2, 1.35), (BED + 0.75, 2.8, 1.05), 24, t, t0, 0.08)
        else: pose(Fi, arms_out=(14, 14), head=(5 * math.sin(t * 5), 0)); cam_head(Fi, 1.65, 8, 28, t, t0, 0.08, 0.05, -0.12)
        return
    # tucked in; the cat; the last slam
    ts = w["slam5"]; ta = ts + 0.22
    place(Fi, bx, 2.15, 0.3, face=(bx, -1, 1)); Fi["seated"] = True
    for o in Fi["legs"]: o.rotation_euler = (math.radians(-86), 0, 0)
    for a, sx in zip(Fi["arms"], (1, -1)): a.rotation_euler = (math.radians(-38), math.radians(8 * sx), 0)
    ct = PROPS["Cat"]
    if n == 48:
        expr(Fi, "happy"); Fi["neck"].rotation_euler = (0, 0, math.radians(5 * math.sin(t * 2.5)))
        cam((bx + 0.7, -1.2, 1.75), (bx + 0.1, 2.0, 1.3), 25, t, t0, 0.1)
    elif n in (49, 50):
        ct.scale = (1.15,) * 3; y = 4.0 - 1.45 * sm((t - 53.15) / 1.7)
        ct.location = (BDX, y, 0.03 * abs(math.sin(t * 9))); hy = y - 0.36   # nose
        PROPS["BedDoor_flap"].rotation_euler = (math.radians(-80 * sm((3.5 - hy) / 0.45)), 0, 0)
        if n == 49: cam((BED + 1.1, 0.0, 0.95), (BDX, 3.2, 0.85), 24, t, t0, 0.1)
        else: cam((BDX + 0.55, 1.15, 0.5), (BDX, 2.9, 0.52), 26, t, t0, 0.08)
    elif n == 51:
        expr(Fi, "shock"); Fi["neck"].rotation_euler = (math.radians(-4), 0, math.radians(14))
        cam_head(Fi, 1.35, 8, 28, t, t0, 0.12, 0.03, -0.12)
    else:
        R = rigid(PROPS["BedRig"], (RIGB[0], RIGB[1], 0), 0.56, 3.0, t, ta, 0.5)
        ct.scale = (1.25,) * 3; u = cl((t - ta) / 0.5)
        ct.location = (BDX + 0.35, 1.9, 3.0 * u * u); ct.rotation_euler = (0, math.pi * sm(u), math.radians(-20))
        fl = -80 * (1 - cl((t - ts + 0.08) / 0.08)) if t < ts else -14 * abs(math.sin((t - ts) * 16)) * math.exp(-(t - ts) * 6)
        PROPS["BedDoor_flap"].rotation_euler = (math.radians(fl), 0, 0); puffs(BDX, 3.2, 0.1, 0.8, 0.3, t, ts, 0.6)
        rg = PROPS["BedRig"]
        Fi["root"].location = Vector(rg.location) + R @ Vector((0, 2.15 - RIGB[1], 0.3)); Fi["root"].rotation_euler = rg.rotation_euler
        expr(Fi, "shock" if t < 57.0 else "worried")
        for a, sx in zip(Fi["arms"], (1, -1)): a.rotation_euler = (math.radians(-60), math.radians(-30 * sx + 12 * math.sin(t * 15) * math.exp(-max(0, t - 56.7) * 3)), 0)
        cam((BED + 0.35, -3.4, 1.4), (BED - 0.75, 2.0, 1.55), 20, t, t0, 0.05)
