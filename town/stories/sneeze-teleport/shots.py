# "In This Town: Every Time You Sneeze, You Teleport" - scene build + per-frame state, timed to voice/words.json
# (Adam, 1.35x pitched). Run inside Blender (via town/tools/bl.py): build() once, then state(f) before each frame render.
# First person: the narrator is Leo (red hoodie, brown fringe, blue jeans).
import sys, math, importlib
sys.path.insert(0, r"D:/clawde-factory/town/engine")
importlib.invalidate_caches()
import blocky as B, sets as S
importlib.reload(B); importlib.reload(S)
import bpy
from mathutils import Vector, Euler

FPS = 24
END = 82.26
TOTAL = int(round(END * FPS))
MARKER = "Leo_torso"

W = dict(sneeze=1.02, achoo=2.46, poof=2.82, land=4.10, pointing=5.16, nextdoor=7.30, nexttown=8.40, pepper=9.94, law=11.68,
         fig=12.56, sneezed=12.70, roof=14.46, mailman=15.86, clip=16.84, msneeze=17.64, pond=18.82, twice=19.33, spring=20.26,
         bloom=21.48, hide=22.72, me=24.42, allergic=25.18, little=26.60, bsneeze=26.96, dogbed=28.48, forgiven=30.10, always=32.73,
         birthday=34.58, balloon=35.40, oak=37.12, climbed=38.84, up=39.96, crack=42.14, screamed=42.72, dad=43.44, ladder=44.14,
         short=44.42, truck=45.20, crack2=47.40, couldnt=48.92, slipping=51.32, onehand=51.95, three_f=53.18, remembered=54.44,
         pickles=57.83, looked1=59.54, looked2=60.50, grabbed=61.62, pointed=62.64, watered=64.34, tickled=65.50, three=66.30,
         two=66.76, snap=67.27, achoo2=68.86, poof2=69.53, air=70.88, caught=72.22, fell=73.04, leaves=74.64, stared=75.08,
         purpose=77.34, cheered=78.70, now=79.34, cats=81.50)

SHOTS = [0.0, 2.0, 3.6, 6.6, 8.2, 8.95, 10.9, 12.2, 13.85, 15.7, 17.5, 18.3, 19.95, 22.6, 24.2, 25.3, 26.2, 27.75, 29.3, 31.0,
         33.6, 36.1, 37.9, 39.9, 41.4, 43.3, 44.95, 47.2, 48.7, 50.7, 52.7, 54.0, 56.8, 59.4, 60.4, 61.4, 62.4, 64.1, 66.2, 66.65,
         67.2, 68.6, 69.5, 72.0, 74.95, 76.2, 78.2, 79.2, 81.0]
HITS = [(W["crack"], 0.8), (W["crack2"], 1.0), (W["snap"], 1.6), (74.45, 1.4)]

def sm(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
def cl(x): return max(0.0, min(1.0, x))
def rnd(i, k=0): return (math.sin(i * 127.1 + k * 311.7) * 43758.5453) % 1.0

# ---------------- places ----------------
YARD, PARK, BED, KIT = 200.0, 400.0, 500.0, 800.0
TRUNK = Vector((YARD + 3.0, 10.0, 0.0))
PIV = Vector((YARD + 3.45, 10.0, 6.4))        # where the long branch leaves the trunk
BL = 2.3                                        # branch length
PILE = Vector((YARD + 5.4, 10.0, 0.0))          # the leaf pile under the branch end
FENCE_CAT = Vector((YARD - 0.6, 6.0, 1.16))     # Pickles on the fence
LEO_YARD = Vector((YARD + 1.6, 6.7, 0.0))

LEO = dict(shirt="#e2453c", pants="#2f4f8a", skin="#f3c9a3", hair="#3a2a20", hair_style="fringe", top="hoodie", kid=True)
CAST = {
    "leo": ("Leo", LEO, 0.78),
    "baby": ("Baby", LEO, 0.42),
    "mia": ("Mia", dict(shirt="#f2cf4a", pants="#e08ab0", skin="#f3c9a3", hair="#3a2a20", hair_style="bun", top="dress", accent="#e08ab0", kid=True), 0.6),
    "dad": ("Dad", dict(shirt="#3f6fb5", pants="#3d3d44", skin="#f3c9a3", hair="#3a2a20", hair_style="fringe", top="sweater", accent="#f4f1ea"), 1.0),
    "mom": ("Mom", dict(shirt="#7b5ac9", pants="#3b3f52", skin="#f3c9a3", hair="#8a5a3c", hair_style="long", top="dress"), 1.0),
    "fig": ("Fig", dict(shirt="#2a2d33", pants="#2a2d33", skin="#e0a77f", hair="#1d1a22", hair_style="hat", top="jacket", accent="#f4f1ea"), 1.0),
    "bride": ("Bride", dict(shirt="#f7f6f0", pants="#f7f6f0", skin="#b9805a", hair="#2a201a", hair_style="bun", top="dress", accent="#f4d9e6"), 1.0),
    "mail": ("Mailman", dict(shirt="#3f6fb5", pants="#2a3a5a", skin="#8a5a3c", hair="#1d1a22", hair_style="cap", top="jacket", accent="#f2cf4a"), 1.0),
    "ff1": ("Fire1", dict(shirt="#d4302c", pants="#2a2d33", skin="#e0a77f", hair="#f2cf4a", hair_style="hat", top="jacket", accent="#f2cf4a"), 1.0),
    "ff2": ("Fire2", dict(shirt="#d4302c", pants="#2a2d33", skin="#8a5a3c", hair="#f2cf4a", hair_style="hat", top="jacket", accent="#f2cf4a"), 1.0),
}
FOLKS = [("#5d9a5a", "#4a4d55", "#8a5a3c", "#1d1a22", "long", "tee"), ("#3f6fb5", "#6b4a2a", "#e0a77f", "#3a2a20", "cap", "hoodie"),
         ("#e08ab0", "#3b5b9a", "#f3c9a3", "#c9a441", "bun", "jacket"), ("#f08a2c", "#2f4f8a", "#b9805a", "#1d1a22", "spiky", "tee"),
         ("#9a6ad5", "#3d3d44", "#ffd9b8", "#7a4a2a", "fringe", "sweater"), ("#e8c45a", "#5d3a7a", "#8a5a3c", "#2a201a", "long", "dress"),
         ("#4a9a8a", "#2a2d33", "#f3c9a3", "#5a3b2a", "fringe", "jacket"), ("#6a7a8a", "#3b3f52", "#ffd9b8", "#d9d9d9", "bun", "sweater")]
NFOLK = 8
for i in range(NFOLK):
    sh, pa, sk, ha, hs, tp = FOLKS[i]
    CAST[f"f{i}"] = (f"Folk{i}", dict(shirt=sh, pants=pa, skin=sk, hair=ha, hair_style=hs, top=tp, accent=["#f4f1ea", "#f2cf4a", "#e2453c", "#3f9fd5"][i % 4]), 0.78 if i % 3 == 1 else 1.0)
BASE = {n: s for (n, kw, s) in CAST.values()}
NBURST = 8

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
    # street (x ~ 0)
    B.ground(st)
    for i, x in enumerate(range(-40, 71, 10)):
        B.house(st, x, 23, 7, 6, 4.2 + (i % 3) * 0.8, ["#f2d27a", "#9fc6e8", "#f4a3a3", "#c7e3a6", "#e8b98a", "#9fc6e8", "#b9a6e0"][i % 7], ["#a8453a", "#4a5a7a", "#6a4a3a"][i % 3], face=-1)
    for i, x in enumerate(range(-35, 76, 10)):
        B.house(st, x, 1, 7, 6, 4.6, ["#e8b98a", "#c7e3a6", "#9fc6e8", "#f2d27a", "#f4a3a3", "#f4f1ea"][i % 6], ["#4a5a7a", "#a8453a"][i % 2], face=1)
    for x in range(-35, 66, 10):
        B.tree(st, float(x), 19.5, 0.9)
    # fire truck on the road
    tr = B.empty("Truck", (14.0, 12.4, 0), coll=st); red = B.mat("truckRed", "#d4302c", 0.35)
    B.block("TruckBody", (6.4, 2.5, 2.0), (0.6, 0, 1.45), 0.08, red, tr, st)
    B.block("TruckCab", (1.9, 2.5, 2.3), (-3.6, 0, 1.6), 0.1, red, tr, st)
    B.block("TruckWin", (0.06, 2.0, 0.8), (-4.56, 0, 2.2), 0.02, B.mat("window", "#a8d4f0", 0.15, spec=0.8), tr, st)
    B.block("TruckStripe", (8.3, 2.54, 0.18), (-0.4, 0, 0.95), 0.01, B.mat("truckWhite", "#f4f1ea", 0.4), tr, st)
    for k, x in enumerate((-3.4, 0.0, 2.8)):
        for sy in (-1, 1):
            B.block(f"TruckWheel{k}{sy}", (0.9, 0.35, 0.9), (x, sy * 1.2, 0.45), 0.2, B.mat("tyre", "#1d1a1a", 0.7), tr, st, segs=4)
    B.block("TruckLight", (0.5, 0.4, 0.2), (-3.6, 0, 2.85), 0.05, B.mat("siren", "#3f9fd5", 0.2, emit=1.5), tr, st)
    sign("TruckSign", "FIRE DEPT.", (14.6, 12.4 - 1.28, 1.85), size=0.42, board=(3.6, 0.04, 0.7), bg="#d4302c", fg="#f2cf4a", coll=st)
    # the yard with the giant oak
    B.block("yard_grass", (90, 90, 0.2), (YARD, 12, -0.1), 0, B.mat("grass", "#6cbf4f", 0.9), coll=st)
    for i, x in enumerate(range(-24, 25, 8)):
        B.house(st, YARD + x, 27, 6, 5, 4.4 + (i % 3) * 0.7, ["#f2d27a", "#9fc6e8", "#f4a3a3", "#c7e3a6", "#f4f1ea", "#e8b98a", "#b9a6e0"][i % 7], ["#a8453a", "#4a5a7a"][i % 2], face=-1)
    for (x, y, s) in ((-10, 16, 1.1), (-14, 8, 1.0), (12, 17, 1.2), (14, 6, 1.0)):
        B.tree(st, YARD + x, y, s)
    bark, leaf = B.mat("trunk", "#7a5234", 0.8), B.mat("oakLeaf", "#3a8f38", 0.8)
    B.block("OakTrunk", (1.0, 1.0, 9.0), (TRUNK.x, TRUNK.y, 4.5), 0.08, bark, coll=st)
    for k, (dx, dy, dz, r) in enumerate(((0, 0, 10.2, 3.4), (2.2, 0.6, 9.0, 2.4), (-2.3, -0.4, 9.2, 2.5), (0.8, -1.4, 11.4, 2.2), (-0.6, 1.2, 12.0, 2.3), (3.4, 0.2, 8.0, 1.6))):
        B.block(f"OakLeaf{k}", (r * 1.4, r * 1.4, r * 1.15), (TRUNK.x + dx, TRUNK.y + dy, dz), 0.5, leaf, coll=st, segs=4)
    br = B.empty("Branch", PIV, coll=pr)
    B.block("BranchWood", (BL + 0.3, 0.3, 0.3), (BL / 2, 0, 0), 0.06, bark, br, pr)
    for k in range(3):
        B.block(f"BranchLeaf{k}", (0.6, 0.6, 0.5), (0.9 + k * 0.6, 0.1 * (k - 1), 0.32), 0.2, leaf, br, pr, segs=4)
    B.block("BranchCrack", (0.06, 0.32, 0.18), (0.35, 0, 0.08), 0.0, B.mat("crackDark", "#2a1a10", 0.9), br, pr)
    leafc = ["#e8933a", "#d4502c", "#f2cf4a", "#c8643a"]
    for k in range(26):
        a, r = k * 2.4, 0.3 + 1.1 * rnd(k)
        B.block(f"Pile{k}", (0.8, 0.8, 0.55), (PILE.x + r * math.cos(a), PILE.y + r * math.sin(a) * 0.8, 0.25 + 0.3 * (1 - r / 1.4)), 0.3,
                B.mat(f"leaf_{leafc[k % 4]}", leafc[k % 4], 0.85), coll=st, segs=4)
    fm = B.mat("fence", "#f4f1ea", 0.6)
    for k in range(9):
        B.block(f"FencePost{k}", (0.12, 0.12, 1.2), (YARD - 6 + k * 0.8, 6.0, 0.6), 0.02, fm, coll=st)
    for z in (0.5, 1.05):
        B.block(f"FenceRail{z}", (6.8, 0.08, 0.14), (YARD - 2.8, 6.0, z), 0.02, fm, coll=st)
    B.block("FenceTop", (6.8, 0.3, 0.06), (YARD - 2.8, 6.0, 1.13), 0.02, fm, coll=st)
    S.step_ladder("Ladder", 2.6)
    S.balloon("Balloon", "#e2453c")
    for k in range(14):
        B.block(f"Flying{k}", (0.22, 0.22, 0.06), (0, -500, -60), 0.04, B.mat(f"leaf_{leafc[k % 4]}", leafc[k % 4], 0.85), coll=pr)
    # park (wedding, roof, pond, spring)
    S.park(PARK)
    for n in list(o):
        if n.name.startswith("Kite") or n.name.startswith("kite") or n.name.startswith("cake_") or n.name == "Cake":
            n.hide_render = True
    wm = B.mat("archWhite", "#f7f6f0", 0.5)
    for sx in (-1, 1):
        B.block(f"Arch{sx}", (0.25, 0.25, 2.6), (PARK + 2 + sx * 1.2, 12.6, 1.3), 0.05, wm, coll=st)
    B.block("ArchTop", (2.9, 0.3, 0.3), (PARK + 2, 12.6, 2.7), 0.06, wm, coll=st)
    for k in range(10):
        B.block(f"ArchFl{k}", (0.22, 0.22, 0.2), (PARK + 0.8 + k * 0.27, 12.45, 2.85 + 0.06 * math.sin(k)), 0.08, B.mat("rosePink", "#f4a3c4", 0.6), coll=st, segs=4)
    B.block("Pond", (6.2, 4.2, 0.06), (PARK + 2, -6, 0.0), 1.2, B.mat("pond", "#3f8fd5", 0.08, spec=0.9), coll=st, segs=4)
    B.block("PondRim", (6.6, 4.6, 0.04), (PARK + 2, -6, -0.01), 1.3, B.mat("walk", "#c9c4ba", 0.8), coll=st, segs=4)
    for k in range(3):
        S.duck(f"Duck{k}")
    fcol = ["#f4a3c4", "#f2cf4a", "#e2453c", "#9a6ad5", "#f4f1ea"]
    for k in range(70):
        x, y = PARK - 9 + 18 * rnd(k, 1), -2 + 15 * rnd(k, 2)
        fr = B.empty(f"Flower{k}", (x, y, 0), coll=st)
        B.block(f"FlStem{k}", (0.04, 0.04, 0.3), (0, 0, 0.15), 0.01, B.mat("stem", "#3f9a3c", 0.8), fr, st, segs=1)
        B.block(f"FlHead{k}", (0.16, 0.16, 0.1), (0, 0, 0.32), 0.05, B.mat(f"fl_{fcol[k % 5]}", fcol[k % 5], 0.6), fr, st, segs=3)
    # kitchen with the town law sign; bedroom with crib and dog bed
    S.kitchen(KIT)
    sign("LawSign", "TOWN LAW\nNO PEPPER", (KIT - 2.6, 2.06, 1.42), size=0.13, board=(0.86, 0.04, 0.6), bg="#f4f1ea", fg="#c8302c", coll=st)
    sh = B.empty("Pepper", (KIT + 0.6, 2.45, 0.96), coll=st)
    B.block("PepperBody", (0.08, 0.08, 0.16), (0, 0, 0.08), 0.025, B.mat("pepperGlass", "#d9dde2", 0.3), sh, st)
    B.block("PepperCap", (0.085, 0.085, 0.05), (0, 0, 0.18), 0.02, B.mat("metalGrey", "#8d949c", 0.25), sh, st)
    for k, a in enumerate((45, -45)):
        B.block(f"PepperX{k}", (0.32, 0.02, 0.05), (0, -0.07, 0.11), 0.01, B.mat("xRed", "#e2302c", 0.4, emit=0.4), sh, st).rotation_euler[1] = math.radians(a)
    S.bedroom(BED)
    S.crib("Crib", BED + 2.2, 1.7)
    B.block("DogBed", (1.1, 0.85, 0.16), (BED + 0.3, 1.4, 0.08), 0.07, B.mat("dogBed", "#3f6fb5", 0.85), coll=st)
    B.block("DogBedRim", (1.2, 0.95, 0.1), (BED + 0.3, 1.4, 0.16), 0.05, B.mat("dogBedRim", "#2f4f8a", 0.85), coll=st)
    S.dog("Dog")
    S.cat("Pickles", 0, -500, s=1.0); S.cat("Cat2", 0, -500, s=1.0)
    B.world_sky(); B.sun(az=30, el=48, strength=2.9); B.render_setup(1080, 1920, 8)
    for k, (n, kw, s) in CAST.items():
        B.character(n, **kw)
    # props riding on characters
    B.block("NoseClip", (0.1, 0.035, 0.055), (0, -0.255, 0.21), 0.012, B.mat("clipRed", "#e2302c", 0.4), o["Mailman_neck"], pr)
    B.block("MailBag", (0.12, 0.42, 0.36), (0.36, 0, 0.95), 0.05, B.mat("bagBrown", "#8a5a34", 0.7), o["Mailman"], pr)
    B.block("Bowtie", (0.2, 0.04, 0.08), (0, -0.2, 1.38), 0.02, B.mat("bowtie", "#e2453c", 0.4), o["Fig"], pr)
    for n in ("Leo", "Mia", "Dad"):
        S.party_hat(f"Hat{n}", o[f"{n}_neck"])
    pm = B.mat("puff", "#ffffff", 0.9, emit=0.35)
    for b in range(NBURST):
        for k in range(12):
            B.block(f"Pf{b}_{k}", (0.5, 0.5, 0.45), (0, -500, -60), 0.2, pm, coll=pr, segs=4).visible_shadow = False
    reconnect()

def reconnect():
    o = bpy.data.objects
    def handles(name):
        return {"root": o[name], "neck": o[f"{name}_neck"], "arms": [o[f"{name}_shoulderL"], o[f"{name}_shoulderR"]],
                "legs": [o[f"{name}_hipL"], o[f"{name}_hipR"]], "face": o[f"{name}_face"], "name": name,
                "skin": o[f"{name}_face"].data.materials[0].name.split("_")[-1]}
    CH.clear()
    for k, (n, kw, s) in CAST.items(): CH[k] = handles(n)
    PROPS.clear()
    names = ["Sun", "Branch", "Ladder", "Balloon", "Dog", "Pickles", "Cat2", "HatLeo", "HatMia", "HatDad", "BranchCrack"] + [f"Duck{k}" for k in range(3)] \
        + [f"Flower{k}" for k in range(70)] + [f"Flying{k}" for k in range(14)] + [f"Pf{b}_{k}" for b in range(NBURST) for k in range(12)]
    for n in names: PROPS[n] = o[n]

# ---------------- poses ----------------
def pose(ch, arms=(0, 0), legs=(0, 0), head=(0, 0), arms_out=(0, 0)):
    """B.pose with arms_out positive = away from the body"""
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

def hide_all():
    for ch in CH.values():
        ch["root"].location = (0, -500, -50); ch["root"].rotation_euler = (0, 0, 0); ch["seated"] = False; ch["target"] = None
        B.set_expr(ch, "smile"); pose(ch)
    for n, p in PROPS.items():
        if n.startswith("Pf") or n.startswith("Flying"): p.location = (0, -500, -60)
    for n in ("Ladder", "Balloon", "Dog", "Pickles", "Cat2") + tuple(f"Duck{k}" for k in range(3)):
        PROPS[n].location = (0, -500, -60); PROPS[n].rotation_euler = (0, 0, 0); PROPS[n].scale = (1, 1, 1)
    for n in ("HatLeo", "HatMia", "HatDad"):
        for c in [PROPS[n]] + list(PROPS[n].children_recursive): c.hide_render = True
    for k in range(70): PROPS[f"Flower{k}"].scale = (1, 1, 1)

def hats(on=True):
    for n in ("HatLeo", "HatMia", "HatDad"):
        for c in [PROPS[n]] + list(PROPS[n].children_recursive): c.hide_render = not on

def expr(ch, e): B.set_expr(ch, e)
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
def look_up(ch, t, e="worried", nod=-24, seed=0):
    pose(ch, arms=(6, 6), arms_out=(10, 10), head=(nod + math.sin(t * 2 + seed) * 2, 0)); expr(ch, e)
def sneeze(ch, t, ts, base_nod=0):
    """wind-up (head back, 'ah...') then the 'CHOO' jerk at ts"""
    u = t - ts
    if -0.7 < u < 0:
        k = sm((u + 0.7) / 0.6); pose(ch, arms=(10 * k, 10 * k), head=(base_nod - 22 * k, 0)); expr(ch, "worried")
    elif 0 <= u < 0.35:
        pose(ch, arms=(30, 30), arms_out=(10, 10), head=(base_nod + 24, 0)); expr(ch, "shock")
def hold_cat(ch, up=0.0, cat="Pickles"):
    """a cat held against the chest"""
    r = ch["root"]; s = r.scale.z
    p = r.location + r.rotation_euler.to_matrix() @ (Vector((0, -0.34, 0.86 + up)) * s)
    c = PROPS[cat]; c.location = p; c.rotation_euler = (0, 0, r.rotation_euler[2]); c.scale = (0.85,) * 3
    pose(ch, arms=(62, 62), arms_out=(-18, -18))

def hc(ch):
    r = ch["root"]
    return Vector(r.location) + r.rotation_euler.to_matrix() @ Vector((0, 0, r.scale.z * 1.72))

# ---------------- camera ----------------
def shake(t):
    for ts, a in HITS:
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
    h = hc(ch) + Vector((0, 0, lz)); rz = ch["root"].rotation_euler[2] + math.radians(side)
    cam(tuple(h + Vector((math.sin(rz), -math.cos(rz), 0)) * dist + Vector((0, 0, dz))), tuple(h), lens, t, t0, push)
def shot_of(t):
    i = 0
    while i + 1 < len(SHOTS) and t >= SHOTS[i + 1]: i += 1
    return i + 1, SHOTS[i]

# ---------------- pops ----------------
def popin(t, ts, dur=0.32):
    u = (t - ts) / dur
    if u <= 0: return 0.0
    if u >= 2: return 1.0
    return 1 + math.exp(-4.2 * u) * math.cos(u * 7.0) * -1.0
def size(ch, k):
    k = max(0.001, k); ch["root"].scale = tuple(s * k for s in ch["root"].scale)
def burst(b, x, y, z, t, ts, s=1.0, mats=None):
    u = (t - ts + 0.04) / 0.5
    if not 0 < u < 1: return
    for k in range(12):
        a = k * math.pi / 6 + b; r = s * (0.25 + 0.85 * (1 - (1 - u) ** 2)) * (0.85 + 0.3 * rnd(k, b))
        o = PROPS[f"Pf{b}_{k}"]; o.location = (x + r * math.cos(a), y - 0.25 - 0.3 * u, z + r * 1.1 * math.sin(a))
        q = s * 0.95 * (0.7 + 0.5 * rnd(k, b + 3)) * (1 - u) ** 0.7; o.scale = (q, q, q)
def teleport(ch, t, t_out, t_in, a, b, bi=0, face_a=None, face_b=None, s=1.0):
    """ch stands at a until t_out (poof), reappears at b from t_in (pop). Returns True if visible."""
    h = BASE[ch["name"]] * 1.0
    if t_out < 90:  # (t_out >= 90 means appear only)
        if t < t_out:
            place(ch, *a, face=face_a); return True
        burst(bi, a[0], a[1], a[2] + h * 1.0, t, t_out, s)
    if t < t_in: return False
    place(ch, *b, face=face_b); size(ch, popin(t, t_in)); burst((bi + 1) % NBURST, b[0], b[1], b[2] + h * 1.0, t, t_in, s)
    return True

# ---------------- the oak branch and Mia ----------------
def branch_angle(t):
    a = 0.0
    if t >= W["crack"]: a = 8 * sm((t - W["crack"]) / 0.15)
    if t >= W["crack2"]: a = 8 + 10 * sm((t - W["crack2"]) / 0.2)
    if t >= 64.0: a = 18 + 3 * sm((t - 64.0) / 3.0)
    return a
def branch_state(t):
    br = PROPS["Branch"]; br.location = PIV
    if t < W["snap"]:
        br.rotation_euler = (0, math.radians(branch_angle(t)), 0); return
    u = t - W["snap"]
    a = 21 + 70 * sm(u / 0.5); drop = 0.5 * 9.8 * max(0, u - 0.3) ** 2
    br.rotation_euler = (0, math.radians(a), 0); br.location = PIV + Vector((0.3 * min(u, 1), 0, -min(drop, 6.2)))
def branch_end(t, d=2.05):
    a = math.radians(branch_angle(t))
    return PIV + Vector((d * math.cos(a), 0, -d * math.sin(a)))
def mia_hang(t, M, hands=2, slip=0.0):
    """Mia hanging from the branch end by her hands, facing the camera side (-y)"""
    H = branch_end(t)
    hang = 2.02 * BASE["Mia"] + 0.12 + slip
    swing = math.sin(t * 2.3) * 4
    place(M, H.x, H.y - 0.02, H.z - hang, rz=0.0); M["root"].rotation_euler[1] = math.radians(swing * 0.3)
    k = math.sin(t * 11) * 12
    pose(M, arms=(180, 180 if hands == 2 else 10), arms_out=(-8, -8 if hands == 2 else 40), legs=(k, -k), head=(-8, 0))
    expr(M, "worried" if t < W["crack"] + 0.4 else "shock")
def mia_fall_z(t):
    """Mia's root height after the snap: slow-motion fall, Leo catches her, they drop into the leaves"""
    z0 = branch_end(W["snap"] - 0.01).z - (2.02 * BASE["Mia"] + 0.12)
    if t < W["snap"]: return z0
    if t < W["poof2"]: return z0 - 1.4 * sm((t - W["snap"]) / (W["poof2"] - W["snap"]))
    if t < 72.6: return z0 - 1.4 - 0.5 * (t - W["poof2"]) / (72.6 - W["poof2"])
    u = cl((t - 72.6) / (74.45 - 72.6))
    return (z0 - 1.9) + (0.35 - (z0 - 1.9)) * u * u

def flowers(t, t_grow):
    for k in range(70):
        g = sm((t - t_grow - 0.6 * rnd(k, 5)) / 0.7)
        PROPS[f"Flower{k}"].scale = (max(0.01, g),) * 3

def yard_crowd(t, e="worried", up=True, idx=(0, 1, 2, 3, 4)):
    spots = [(YARD - 1.5, 5.0), (YARD + 0.2, 4.4), (YARD + 3.4, 4.2), (YARD + 5.3, 5.0), (YARD + 7.0, 5.6)]
    for j, i in enumerate(idx):
        x, y = spots[j]; ch = CH[f"f{i}"]
        place(ch, x, y, face=(PILE.x, PILE.y, 2.0))
        if e == "cheer": cheer(ch, t, i)
        elif up: look_up(ch, t, e, -14, i)
        else: shocked(ch, 35, 4); expr(ch, e)

# ---------------- frame state ----------------
def state(f):
    _state(f)
    cheat_to_camera()

def _state(f):
    t = f / FPS
    n, t0 = shot_of(t)
    hide_all()
    branch_state(t)
    L, M, D = CH["leo"], CH["mia"], CH["dad"]
    if n == 1:    # street: Leo sneezes and pops across the road
        bal = teleport(L, t, W["sneeze"] + 0.12, W["sneeze"] + 0.4, (-0.6, 8.6, 0.12), (3.6, 16.4, 0.12), 0, face_a=(0, 4, 1), face_b=(0, 4, 1))
        sneeze(L, t, W["sneeze"]) if t < W["sneeze"] + 0.12 else (shocked(L, 30), expr(L, "shock"))
        for i, (x, y) in enumerate(((-4.0, 7.8), (-3.0, 8.2), (5.5, 8.0))):
            ch = CH[f"f{i}"]; place(ch, x, y, 0.12, face=(0, 8.4, 1.4)); idle(ch, t, i)
            if t > W["sneeze"] + 0.2: shocked(ch, 30)
        cam((0.4, 4.6, 1.7), (1.0, 13.0, 1.3), 22, t, t0, 0.05)
    elif n == 2:  # close: "achoo... poof"
        teleport(L, t, W["poof"], 99, (3.6, 16.4, 0.12), (0, 0, 0), 2, face_a=(3.6, 12, 1.2))
        sneeze(L, t, W["achoo"] + 0.1)
        if W["achoo"] + 0.45 <= t < W["poof"]: expr(L, "grin")
        cam((3.75, 14.9, 1.3), (3.6, 16.4, 1.25), 30, t, t0, 0.05)
    elif n == 3:  # pops onto the far lawn, nose pointing the way
        teleport(L, t, 99, W["land"] - 0.15, (0, 0, 0), (-7.2, 18.6, 0.0), 4, face_b=(-4.0, 18.2, 1.0))
        expr(L, "shock")
        if t > W["pointing"] - 0.2:
            pose(L, arms_out=(0, 0), arms=(0, 85), head=(0, 0)); expr(L, "worried")
        cam((-6.5, 15.6, 1.4), (-7.0, 18.6, 1.1), 26, t, t0, 0.06)
    elif n == 4:  # "could be next door"
        teleport(L, t, 7.05, W["nextdoor"], (-7.2, 18.6, 0.0), (2.6, 18.6, 0.0), 0, face_a=(-3, 12, 1), face_b=(0, 12, 1))
        expr(L, "worried" if t < 7.05 else "shock")
        if t >= W["nextdoor"]: shocked(L, 40)
        cam((-2.3, 5.4, 2.4), (-2.3, 19.0, 1.6), 20, t, t0, 0.03)
    elif n == 5:  # "could be the next town" (on a far roof)
        teleport(L, t, 99, W["nexttown"] - 0.1, (0, 0, 0), (30.0, 23.0, 5.95), 2, face_b=(25, 10, 5))
        flail = math.sin(t * 17) * 30
        pose(L, arms_out=(100 + flail, 100 - flail), head=(-4, 0)); expr(L, "shock")
        cam((24.5, 11.5, 2.4), (29.0, 23.0, 5.6), 30, t, t0, 0.04)
    elif n == 6:  # kitchen: nobody keeps pepper (Mom points at the law)
        place(CH["mom"], KIT - 1.4, 1.4, 0, face=(KIT - 2.6, 2.06, 1.4)); talk(CH["mom"], t, 0.6)
        pose(CH["mom"], arms_out=(70, 8), arms=(40, 0), head=(0, 0)); expr(CH["mom"], "neutral")
        cam((KIT - 0.4, -1.9, 1.6), (KIT - 1.4, 1.9, 1.3), 24, t, t0, 0.06)
    elif n == 7:  # the sign and the crossed-out shaker
        cam((KIT - 2.1, 0.6, 1.4), (KIT - 2.45, 2.06, 1.38), 30, t, t0, 0.08)
    elif n == 8:  # Mr. Fig sneezes at his wedding
        F, Br = CH["fig"], CH["bride"]
        teleport(F, t, W["sneezed"] + 0.35, 99, (PARK + 1.4, 11.6, 0), (0, 0, 0), 0, face_a=(PARK + 2.6, 11.6, 1.5))
        sneeze(F, t, W["sneezed"] + 0.25)
        place(Br, PARK + 2.6, 11.6, 0, face=(PARK + 1.4, 11.6, 1.5)); idle(Br, t)
        if t > W["sneezed"] + 0.4: shocked(Br, 45)
        else: pose(Br, arms=(40, 40), arms_out=(-20, -20)); expr(Br, "happy")
        for i, (x, y) in enumerate(((PARK - 0.6, 9.2), (PARK + 4.6, 9.4))):
            ch = CH[f"f{i + 3}"]; place(ch, x, y, face=(PARK + 2, 11.6, 1.5)); idle(ch, t, i)
            if t > W["sneezed"] + 0.45: shocked(ch, 30)
        cam((PARK + 2.0, 7.0, 1.6), (PARK + 2.0, 11.6, 1.45), 26, t, t0, 0.05)
    elif n == 9:  # landed on the roof, in his suit
        F = CH["fig"]
        teleport(F, t, 99, 14.0, (0, 0, 0), (PARK + 0.3, 26.0, 5.35), 2, face_b=(PARK + 1, 17, 4))
        k = math.sin(t * 6) * 10
        pose(F, arms_out=(60 + k, 60 - k), head=(10, 0)); expr(F, "shock" if t < W["roof"] + 0.5 else "worried")
        cam((PARK + 1.6, 19.5, 4.0), (PARK + 0.3, 26.0, 5.9), 28, t, t0, 0.05)
    elif n == 10:  # the mailman's nose clip
        Mm = CH["mail"]; x = PARK - 3.0 + 1.1 * (t - t0)
        place(Mm, x, 1.0, 0, face=(x + 3, 0.6, 1.5)); walk(Mm, t, 0.9, 22); expr(Mm, "neutral")
        if t > W["clip"] - 0.3:
            cam_head(Mm, 1.25, 20, 30, t, t0, 0.0)
        else:
            cam((x + 0.8, -2.6, 1.6), (x, 1.0, 1.3), 26, t, t0, 0.0)
    elif n == 11:  # a sneeze gets past the clip
        Mm = CH["mail"]
        teleport(Mm, t, W["msneeze"] + 0.3, 99, (PARK - 0.9, 1.0, 0), (0, 0, 0), 4, face_a=(PARK + 1, -2, 1.5))
        sneeze(Mm, t, W["msneeze"] + 0.2)
        cam_head(Mm, 1.5, 10, 28, t, t0, 0.0, lz=-0.2)
    elif n == 12:  # into the duck pond. Twice.
        Mm = CH["mail"]
        for k, (dx, dy, r) in enumerate(((-1.6, -6.6, 40), (1.4, -5.2, 160), (2.2, -6.9, 250))):
            d = PROPS[f"Duck{k}"]; d.location = (PARK + 2 + dx + 0.1 * math.sin(t + k), dy, 0.0); d.rotation_euler = (0, 0, math.radians(r + 20 * math.sin(t * 0.7 + k)))
        if t < W["twice"] - 0.1:
            teleport(Mm, t, 99, 18.45, (0, 0, 0), (PARK + 2.2, -5.8, -0.35), 6, face_b=(PARK + 2, -11, 1))
        else:
            teleport(Mm, t, W["twice"] - 0.1, W["twice"] + 0.15, (PARK + 2.2, -5.8, -0.35), (PARK + 1.6, -6.3, -0.35), 0, face_a=(PARK + 2, -11, 1), face_b=(PARK + 2, -11, 1))
        for o in Mm["legs"]: o.rotation_euler = (math.radians(-80), 0, 0)
        Mm["seated"] = True; expr(Mm, "angry" if t < W["twice"] else "shock")
        cam((PARK + 2.0, -11.2, 1.5), (PARK + 2.0, -5.8, 0.6), 28, t, t0, 0.06)
    elif n == 13:  # spring: flowers bloom, the whole town pops around
        flowers(t, W["spring"])
        spots = [((PARK - 4, 3, 0), (PARK + 5, 8, 0), 21.7), ((PARK + 2, 2, 0), (PARK - 6, 9, 0), 22.05), ((PARK + 6, 4, 0), (PARK - 1, 11, 0), 22.3),
                 ((PARK - 1, 6, 0), (PARK + 3, 1, 0), 21.9)]
        for i, (a, b, ts) in enumerate(spots):
            ch = CH[f"f{i}"]
            teleport(ch, t, ts, ts + 0.15, a, b, i * 2, face_a=(PARK, -3, 1), face_b=(PARK, -3, 1))
            sneeze(ch, t, ts - 0.1) if t < ts else shocked(ch, 35)
            if t < ts - 0.8: idle(ch, t, i); expr(ch, "happy")
        cam((PARK, -4.0, 2.2), (PARK, 7.0, 1.1), 22, t, t0, 0.04)
    elif n == 14:  # hide and seek by accident (one in a tree, one behind the arch)
        flowers(t, 0)
        teleport(CH["f4"], t, 99, 22.75, (0, 0, 0), (PARK + 4.0, 15.0, 2.9), 0, face_b=(PARK, 4, 2)); shocked(CH["f4"], 60)
        teleport(CH["f5"], t, 99, 23.25, (0, 0, 0), (PARK - 5.0, 16.0, 2.5), 2, face_b=(PARK, 4, 2)); shocked(CH["f5"], 60)
        ch = CH["f1"]; place(ch, PARK - 0.5, 6.0, 0, face=(PARK + 4, 15, 2)); pose(ch, arms_out=(10, 10), head=(-10, 0)); expr(ch, "worried")
        cam((PARK - 0.5, 1.5, 1.7), (PARK - 0.3, 13.0, 2.6), 22, t, t0, 0.04)
    elif n == 15:  # "But me? I'm allergic to cats."
        place(L, 1.0, 8.2, 0.12, face=(1.0, 5.0, 1.0)); expr(L, "grin" if t < W["allergic"] - 0.1 else "worried")
        talk(L, t, 0.5)
        if t > W["allergic"]: pose(L, arms=(70, 10), arms_out=(-10, 0), head=(-4, 0))
        cam_head(L, 1.3, 0, 30, t, t0, 0.06)
    elif n == 16:  # a cat strolls by; Leo backs away
        c = PROPS["Pickles"]; c.location = (2.6 - 0.9 * (t - t0), 7.6, 0.12); c.rotation_euler = (0, 0, math.radians(-90))
        place(L, 0.4 - 0.25 * sm((t - t0) / 0.6), 8.3, 0.12, face=(2.0, 7.6, 0.2)); shocked(L, 50, 8)
        cam((1.0, 4.9, 1.1), (1.2, 8.0, 0.7), 26, t, t0, 0.04)
    elif n == 17:  # when I was little: a sneeze in the crib
        Bb = CH["baby"]
        teleport(Bb, t, W["bsneeze"] + 0.2, 99, (BED + 2.2, 1.65, 0.3), (0, 0, 0), 0, face_a=(BED + 2.2, -2, 0.6))
        for o in Bb["legs"]: o.rotation_euler = (math.radians(-80), 0, 0)
        Bb["seated"] = True
        sneeze(Bb, t, W["bsneeze"] + 0.1)
        if t < W["bsneeze"] - 0.7: pose(Bb, arms_out=(30, 30)); expr(Bb, "happy")
        for o in Bb["legs"]: o.rotation_euler = (math.radians(-80), 0, 0)
        cam((BED + 2.0, -0.9, 1.25), (BED + 2.2, 1.6, 0.75), 28, t, t0, 0.06)
    elif n == 18:  # ...woke up in the dog's bed
        Bb, dg = CH["baby"], PROPS["Dog"]
        dg.location = (BED - 0.05, 1.45, 0.1); dg.rotation_euler = (0, 0, math.radians(-115 + (25 if t > W["dogbed"] else 0)))
        teleport(Bb, t, 99, 27.9, (0, 0, 0), (BED + 0.5, 1.2, -0.12), 2, face_b=(BED + 0.6, -2, 0.5))
        for o in Bb["legs"]: o.rotation_euler = (math.radians(-80), 0, 0)
        Bb["seated"] = True; expr(Bb, "shock" if t < 28.8 else "worried"); pose(Bb, arms_out=(40, 40))
        for o in Bb["legs"]: o.rotation_euler = (math.radians(-80), 0, 0)
        cam((BED + 0.5, -1.4, 1.0), (BED + 0.3, 1.4, 0.35), 28, t, t0, 0.06)
    elif n == 19:  # the dog still hasn't forgiven me
        dg = PROPS["Dog"]; dg.location = (BED + 0.2, 1.4, 0.1); dg.rotation_euler = (0, 0, math.radians(-30 - 25 * sm((t - t0) / 1.2)))
        place(L, BED + 1.6, 0.8 - 0.3 * (t - t0), 0, face=(BED + 1.6, -2, 1)); walk(L, t, 0.8, 18); expr(L, "worried")
        cam((BED - 0.4, -0.6, 0.55), (BED + 0.4, 1.5, 0.45), 28, t, t0, 0.05)
    elif n == 20:  # so I stayed far away from cats (crossing the road)
        c = PROPS["Pickles"]; c.location = (-2.0, 7.2, 0.12); c.rotation_euler = (0, 0, math.radians(30))
        x = -3.5 + 1.0 * (t - t0)
        place(L, x, 13.5 + 0.4 * math.sin((t - t0) * 0.8), 0.0, face=(x + 3, 13.5, 1)); walk(L, t, 1.0, 26); expr(L, "worried")
        L["neck"].rotation_euler[2] = math.radians(-50)
        if t > W["always"] - 0.2: expr(L, "angry")
        cam((-1.0, 4.8, 2.6), (-1.0, 11.5, 0.8), 22, t, t0, 0.03)
    elif n == 21:  # my tenth birthday; the balloon slips
        hats(True)
        place(L, YARD + 1.2, 6.6, 0, face=(YARD + 1.2, 3, 1)); place(M, YARD + 2.3, 6.4, 0, face=(YARD + 1.2, 6.6, 1))
        place(D, YARD - 0.2, 7.0, 0, face=(YARD + 1.2, 6.6, 1)); cheer(D, t, 1, "happy") if t < W["balloon"] else look_up(D, t, "shock")
        bl = PROPS["Balloon"]; rise = 0.0 if t < W["balloon"] + 0.1 else 2.5 * (t - W["balloon"] - 0.1) ** 1.4
        bl.location = (YARD + 1.2 + 0.4 * rise * 0.3, 6.35, 0.7 + rise)
        if t < W["balloon"] + 0.1:
            pose(L, arms=(0, 60), arms_out=(0, 10)); expr(L, "happy"); idle(M, t); expr(M, "happy")
        else:
            look_up(L, t, "shock", -30); look_up(M, t, "shock", -25)
        cam((YARD + 1.0, 3.4, 1.4), (YARD + 1.1, 6.6, 1.35), 26, t, t0, 0.04)
    elif n == 22:  # ...stuck at the top of the giant oak
        hats(True)
        bl = PROPS["Balloon"]; u = sm((t - t0) / 1.0)
        bl.location = Vector((YARD + 1.6, 6.6, 3.2)).lerp(Vector((PIV.x + BL - 0.1, 10.1, PIV.z - 0.9)), u)
        place(L, YARD + 1.2, 6.6, 0, face=(TRUNK.x, 10, 6)); look_up(L, t, "worried", -30)
        place(M, YARD + 2.3, 6.4, 0, face=(TRUNK.x, 10, 6)); look_up(M, t, "worried", -30)
        cam((YARD + 0.6, -1.2, 1.2), (YARD + 3.0, 10.0, 6.0), 20, t, t0, 0.04)
    elif n == 23:  # Mia climbs the trunk
        hats(True)
        z = 3.6 * sm((t - t0) / 2.4); a = math.sin(t * 9) * 35
        place(M, TRUNK.x, TRUNK.y - 0.58, z, rz=math.pi); pose(M, arms=(150 + a, 150 - a), legs=(30 - a * 0.5, -30 + a * 0.5), head=(-14, 0)); expr(M, "smile")
        place(L, YARD + 1.6, 7.2, 0, face=(TRUNK.x, 10, 3)); look_up(L, t, "worried", -24)
        cam((YARD + 3.6, 4.6, 1.6 + z * 0.6), (TRUNK.x, 9.4, 1.0 + z), 24, t, t0, 0.03)
    elif n == 24:  # up, and up, and up (and out along the branch)
        hats(True)
        if t < 40.9:
            z = 3.6 + 2.0 * sm((t - t0) / 1.0); a = math.sin(t * 9) * 35
            place(M, TRUNK.x, TRUNK.y - 0.58, min(z, PIV.z - 1.1), rz=math.pi); pose(M, arms=(150 + a, 150 - a), legs=(30 - a * 0.5, -30 + a * 0.5), head=(-14, 0))
        else:
            d = 0.4 + 1.4 * sm((t - 40.9) / 0.5); p = branch_end(t, d)
            place(M, p.x, p.y, p.z + 0.12, rz=-math.pi / 2); a = math.sin(t * 10) * 20
            pose(M, arms=(70 + a, 70 - a), legs=(70 - a, 70 + a), head=(-30, 0))
        expr(M, "smile")
        bl = PROPS["Balloon"]; bl.location = (PIV.x + BL - 0.1, 10.1, PIV.z - 0.9)
        cam((YARD + 2.0, 6.5, 0.4), (YARD + 3.6, 10.0, 5.0), 18, t, t0, 0.03)
    elif n == 25:  # crack! Mia ends up hanging
        bl = PROPS["Balloon"]; bl.location = (PIV.x + BL - 0.1, 10.1, PIV.z - 0.9)
        hats(True)
        if t < W["crack"]:
            d = 1.8; p = branch_end(t, d); place(M, p.x, p.y, p.z + 0.12, rz=-math.pi / 2)
            pose(M, arms=(90, 20), arms_out=(0, 30), legs=(70, 70), head=(-30, 0)); expr(M, "happy")
        else:
            mia_hang(t, M)
        cam((PIV.x + 1.2, 6.2, PIV.z - 1.3), (PIV.x + 1.6, 10.0, PIV.z - 0.6), 26, t, t0, 0.04)
    elif n == 26:  # Dad grabs the ladder. Too short.
        hats(True); mia_hang(t, M)
        lad = PROPS["Ladder"]
        if t < W["ladder"] + 0.3:
            x = YARD + 0.5 + 2.0 * sm((t - t0) / 1.0)
            place(D, x, 7.6, 0, face=(x + 3, 8, 1)); walk(D, t, 1.4, 30); expr(D, "worried")
            lad.location = (x + 0.4, 7.3, 0.3); lad.rotation_euler = (0, math.radians(80), 0)
        else:
            lad.location = (PILE.x - 0.4, 9.3, 0); lad.rotation_euler = (0, 0, 0)
            place(D, PILE.x - 0.4, 7.9, 0, face=(PILE.x, 10, 5)); look_up(D, t, "shock" if t > W["short"] else "worried", -24)
        cam((YARD + 3.0, 1.0, 1.8), (YARD + 4.0, 9.0, 3.2), 20, t, t0, 0.03)
    elif n == 27:  # the fire truck was all the way across town
        hats(True); mia_hang(t, M)
        lad = PROPS["Ladder"]; lad.location = (PILE.x - 0.4, 9.3, 0)
        place(D, PILE.x - 1.0, 7.4, 0, face=(PILE.x, 10, 5)); look_up(D, t, "worried", -18); talk(D, t, 0.8); expr(D, "worried")
        D["neck"].rotation_euler[0] = math.radians(-18)
        cam_head(D, 1.4, -15, 30, t, t0, 0.06)
    elif n == 28:  # crack. the branch bends lower
        hats(True); mia_hang(t, M)
        cam((PIV.x + 0.8, 5.6, PIV.z - 2.4), (PIV.x + 1.4, 10.0, PIV.z - 0.8), 24, t, t0, 0.05)
    elif n == 29:  # I couldn't climb that fast. Nobody could.
        hats(True)
        place(L, LEO_YARD.x, LEO_YARD.y, 0, face=(PILE.x, 10, 5)); look_up(L, t, "worried", -16)
        cam_head(L, 1.25, -10, 30, t, t0, 0.06, dz=-0.15)
    elif n == 30:  # Mia slipping: one hand
        hats(True); mia_hang(t, M, hands=2 if t < W["onehand"] else 1)
        h = branch_end(t)
        cam((h.x + 0.1, h.y - 2.4, h.z - 0.8), (h.x, h.y, h.z - 0.75), 28, t, t0, 0.06)
    elif n == 31:  # then just three fingers (tight on the hand)
        hats(True); mia_hang(t, M, hands=1, slip=0.04 * sm((t - W["three_f"]) / 0.3))
        h = branch_end(t)
        cam((h.x + 0.25, h.y - 1.25, h.z - 0.35), (h.x, h.y, h.z - 0.3), 30, t, t0, 0.08)
    elif n == 32:  # then I remembered
        hats(True)
        place(L, LEO_YARD.x, LEO_YARD.y, 0, face=(PILE.x, 10, 5)); look_up(L, t, "worried", -10)
        if t > W["remembered"]: pose(L, arms=(0, 0), head=(-4, 0)); expr(L, "shock")
        if t > 55.4: expr(L, "grin")
        cam_head(L, 1.1, 0, 32, t, t0, 0.08)
    elif n == 33:  # Pickles on the fence
        hats(True)
        c = PROPS["Pickles"]; c.location = FENCE_CAT; c.rotation_euler = (0, 0, math.radians(20)); c.scale = (1, 1, 1)
        place(L, LEO_YARD.x, LEO_YARD.y, 0, face=(FENCE_CAT.x, 6, 1)); idle(L, t); expr(L, "worried")
        cam((YARD + 1.4, 2.0, 1.4), (YARD + 0.4, 6.2, 1.1), 24, t, t0, 0.05)
    elif n == 34:  # Pickles looked at me
        c = PROPS["Pickles"]; c.location = FENCE_CAT; c.rotation_euler = (0, 0, math.radians(35)); c.scale = (1, 1, 1)
        cam((FENCE_CAT.x - 0.25, FENCE_CAT.y - 0.85, FENCE_CAT.z + 0.36), (FENCE_CAT.x, FENCE_CAT.y, FENCE_CAT.z + 0.3), 30, t, t0, 0.1)
    elif n == 35:  # I looked at Pickles
        hats(True)
        place(L, LEO_YARD.x, LEO_YARD.y, 0, face=(FENCE_CAT.x, 6, 1)); pose(L, head=(4, 0)); expr(L, "neutral")
        cam_head(L, 1.15, -25, 30, t, t0, 0.08)
    elif n == 36:  # I grabbed Pickles
        hats(True)
        place(L, YARD + 1.6, 6.7, 0, face=(YARD + 1.6, 3, 1)); hold_cat(L); expr(L, "angry")
        cam((YARD + 1.75, 4.6, 1.25), (YARD + 1.6, 6.7, 1.0), 28, t, t0, 0.06)
    elif n == 37:  # nose pointed straight at Mia (over the shoulder, up to her)
        hats(True); mia_hang(t, M, hands=1)
        place(L, LEO_YARD.x + 1.0, LEO_YARD.y + 0.6, 0, face=(PILE.x, 10, 4.5)); hold_cat(L); L["neck"].rotation_euler[0] = math.radians(-30); expr(L, "angry")
        hp = hc(L)
        cam((hp.x - 0.7, hp.y - 1.3, hp.z + 0.1), (PILE.x, 10.0, 4.2), 24, t, t0, 0.05)
    elif n in (38, 39):  # eyes watered, nose tickled ... "three"
        hats(True)
        place(L, LEO_YARD.x + 1.0, LEO_YARD.y + 0.6, 0, face=(PILE.x, 10, 4.5)); hold_cat(L, up=0.12)
        L["neck"].rotation_euler[0] = math.radians(-18 - (8 if n == 39 else 0) + math.sin(t * 30) * (2 if t > W["tickled"] else 0))
        expr(L, "worried" if t < W["tickled"] else "shock")
        cam_head(L, 0.95 if n == 38 else 0.75, 15, 32, t, t0, 0.08, dz=0.05)
    elif n == 40:  # "two" - Mia
        hats(True); mia_hang(t, M, hands=1)
        h = branch_end(t)
        cam((h.x - 0.3, h.y - 1.8, h.z - 0.9), (h.x, h.y, h.z - 0.8), 30, t, t0, 0.06)
    elif n == 41:  # snap! the branch breaks, Mia falls (slow motion)
        hats(True)
        z = mia_fall_z(t)
        if t < W["snap"]: mia_hang(t, M, hands=1)
        else:
            place(M, PILE.x - 0.2, 10.0, z, rz=0.0); k = math.sin(t * 6) * 25
            pose(M, arms_out=(150 + k, 150 - k), legs=(k, -k), head=(-10, 0)); expr(M, "shock")
        place(L, LEO_YARD.x + 1.0, LEO_YARD.y + 0.6, 0, face=(PILE.x, 10, 4.5)); hold_cat(L, 0.12); expr(L, "shock")
        L["neck"].rotation_euler[0] = math.radians(-26)
        place(D, PILE.x - 1.0, 7.4, 0, face=(PILE.x, 10, 5)); look_up(D, t, "shock", -22)
        cam((YARD + 2.6, -0.8, 1.6), (YARD + 4.0, 10.0, 3.6), 20, t, t0, 0.03)
    elif n == 42:  # ACHOO - poof
        hats(True)
        teleport(L, t, W["achoo2"] + 0.12, 99, (LEO_YARD.x + 1.0, LEO_YARD.y + 0.6, 0), (0, 0, 0), 0, face_a=(PILE.x, 10, 4.5), s=0.45)
        hold_cat(L, 0.12); L["neck"].rotation_euler[0] = math.radians(-34 if t < W["achoo2"] else 10); expr(L, "worried" if t < W["achoo2"] else "shock")
        cam_head(L, 1.0, 10, 30, t, t0, 0.0, dz=0.05) if t < W["achoo2"] + 0.12 else cam((LEO_YARD.x + 1.3, LEO_YARD.y - 0.4, 1.3), (LEO_YARD.x + 1.0, LEO_YARD.y + 0.6, 1.2), 30, t, t0, 0.0)
    elif n == 43:  # poof! in the air, right next to her
        hats(True)
        z = mia_fall_z(t)
        place(M, PILE.x - 0.2, 10.0, z, rz=0.0); k = math.sin(t * 6) * 25
        pose(M, arms_out=(150 + k, 150 - k), legs=(k, -k), head=(-10, 0)); expr(M, "shock")
        teleport(L, t, 99, W["poof2"], (0, 0, 0), (PILE.x + 0.55, 10.05, z - 0.25), 2, face_b=(PILE.x - 0.2, 10, z + 1))
        L["root"].rotation_euler[2] = math.radians(-60)
        if t > W["air"] - 0.3:
            pose(L, arms=(80, 80), arms_out=(30, 30), legs=(20, -10)); expr(L, "angry")
        else:
            pose(L, arms_out=(120, 120), legs=(20, -20)); expr(L, "shock")
        if t > W["poof2"] + 0.4:
            c = PROPS["Pickles"]; c.location = hc(L) + Vector((0.1, 0.05, 0.12)); c.rotation_euler = (0.3, 0, math.radians(-40)); c.scale = (0.8,) * 3
        if t > 71.4: expr(M, "happy")
        cam((PILE.x + 0.2, 6.2, z + 0.2), (PILE.x + 0.15, 10.0, z + 0.85), 26, t, t0, 0.05)
    elif n == 44:  # caught Mia; down together into the leaves
        hats(True)
        z = mia_fall_z(t)
        place(L, PILE.x + 0.3, 10.0, z - 0.2, face=(PILE.x - 0.2, 10, z + 1)); L["root"].rotation_euler[2] = math.radians(-50)
        pose(L, arms=(85, 85), arms_out=(-15, -15), legs=(20, -10)); expr(L, "grin" if t > W["caught"] else "angry")
        place(M, PILE.x - 0.1, 9.8, z + (0.15 if t > W["caught"] else 0.0), rz=0.0); pose(M, arms_out=(60, 60), legs=(30, -30), head=(-6, 0))
        expr(M, "happy" if t > W["caught"] else "shock")
        c = PROPS["Pickles"]; c.location = hc(L) + Vector((0.05, 0.05, 0.14)); c.rotation_euler = (0.2, 0, math.radians(-30)); c.scale = (0.8,) * 3
        for k in range(14):  # leaves fly
            u = (t - 74.45) / 0.9
            if 0 < u < 1:
                a = k * 0.45
                PROPS[f"Flying{k}"].location = (PILE.x + (0.4 + 1.6 * u) * math.cos(a * 2.3), 9.6 + 0.4 * math.sin(a), 0.6 + 2.2 * u * (1 - u) * (1 + rnd(k)))
                PROPS[f"Flying{k}"].rotation_euler = (u * 6 + k, u * 4, k)
        cam((PILE.x - 0.6, 3.6, 2.2), (PILE.x, 10.0, 0.6 + max(0.0, z) * 0.6), 22, t, t0, 0.02)
    elif n == 45:  # everybody stared
        hats(True); yard_crowd(t, "shock", up=False)
        place(D, YARD + 1.6, 5.4, 0, face=(PILE.x, 10, 1)); shocked(D, 45, 4)
        place(CH["mom"], YARD + 3.1, 5.2, 0, face=(PILE.x, 10, 1)); shocked(CH["mom"], 30, 4)
        cam((PILE.x - 0.3, 8.4, 1.0), (YARD + 2.4, 4.8, 1.55), 22, t, t0, 0.05)
    elif n == 46:  # Leo and Mia in the leaves, Pickles on Leo's head
        hats(True)
        place(L, PILE.x + 0.35, 9.9, 0.3, face=(PILE.x + 0.3, 6, 1)); pose(L, arms_out=(40, 40), legs=(60, 60)); L["seated"] = True; expr(L, "grin")
        place(M, PILE.x - 0.4, 9.8, 0.35, face=(PILE.x, 6, 1)); pose(M, arms_out=(80, 20), legs=(60, 60)); M["seated"] = True; expr(M, "happy")
        L["root"].rotation_euler[2] = math.radians(-12); M["root"].rotation_euler[2] = math.radians(15)
        c = PROPS["Pickles"]; c.location = hc(L) + Vector((0, 0.03, 0.14)); c.rotation_euler = (0, 0, math.radians(-10)); c.scale = (0.8,) * 3
        cam((PILE.x, 7.3, 1.15), (PILE.x, 9.9, 0.95), 26, t, t0, 0.06)
    elif n == 47:  # then everybody cheered
        hats(True); yard_crowd(t, "cheer")
        place(D, YARD + 1.6, 5.4, 0, face=(PILE.x, 10, 1)); cheer(D, t, 3)
        place(CH["mom"], YARD + 3.1, 5.2, 0, face=(PILE.x, 10, 1)); cheer(CH["mom"], t, 5, "happy")
        cam((PILE.x - 0.3, 8.4, 1.0), (YARD + 2.4, 4.8, 1.55), 22, t, t0, 0.05)
    elif n == 48:  # the fire department doesn't use ladders anymore
        for i, (k, x) in enumerate((("ff1", 12.2), ("ff2", 15.4))):
            ch = CH[k]; place(ch, x, 9.8, 0.0, face=(x, 4, 1.5)); hold_cat(ch, cat=("Pickles", "Cat2")[i]); expr(ch, "grin")
        cam((13.8, 4.6, 1.8), (13.8, 11.0, 1.6), 24, t, t0, 0.05)
    elif n == 49:  # they use cats
        ch = CH["ff1"]; place(ch, 12.2, 9.8, 0.0, face=(12.2, 4, 1.5)); hold_cat(ch, 0.15); expr(ch, "grin")
        ch["neck"].rotation_euler[0] = math.radians(-5)
        cam_head(ch, 1.6, 8, 28, t, t0, 0.08, lz=-0.35)
