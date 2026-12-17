# "In This Town: If Nobody Laughs at Your Joke, You Turn to Stone" - scene build + per-frame state, timed to voice/words.json
# (Adam, 1.35x pitched). Run inside Blender (via town/tools/bl.py): build() once, then state(f) before each frame render.
# First person: the narrator is Leo (red hoodie, brown fringe, blue jeans).
import sys, math, importlib
sys.path.insert(0, r"D:/clawde-factory/town/engine")
importlib.invalidate_caches()
import blocky as B, sets as S
importlib.reload(B); importlib.reload(S)
import bpy
from mathutils import Vector

FPS = 24
END = 89.05
TOTAL = int(round(END * FPS))
MARKER = "Leo_torso"

W = dict(stone=2.90, see=3.57, wait=5.22, fine=6.76, crunch=8.02, feet=8.58, ten=9.72, so=11.50, law=13.64, clown=14.15,
         dads=16.84, family=19.02, park=20.86, statues=22.50, grandpa=24.42, little=27.29, pillow=30.36, then=32.04, party=34.70,
         stood=35.08, ding=36.66, ding2=37.08, froze=37.60, what=38.32, mom=40.22, dino=41.97, silence=43.38, crunch1=43.78,
         ten2=44.90, laughed=45.56, nine=48.10, crunch2=48.85, mom2=50.22, seven=53.14, crunch3=54.20, looked=55.43,
         five=58.52, arms=59.58, beard=60.22, remembered=60.94, never=62.87, ticklish=65.48, jumped=66.98, tickled=67.84,
         chin=68.80, three=70.78, snorted=72.14, giggled=72.88, laughed2=73.50, crack=75.18, gasped=77.44, laughed3=78.46,
         around=80.49, c1=81.94, c2=82.52, c3=83.12, statues2=83.72, now=85.02, feathers=88.40)

SHOTS = [0.0, 1.7, 3.5, 5.6, 8.0, 9.7, 11.5, 13.1, 14.1, 16.8, 18.8, 20.8, 22.2, 24.4, 27.3, 29.5, 31.9, 33.6, 35.0, 36.5,
         37.6, 38.3, 40.2, 41.9, 43.3, 44.9, 47.9, 50.1, 53.1, 55.4, 58.4, 60.6, 63.9, 66.8, 68.3, 70.7, 72.6, 75.1, 77.4,
         78.3, 80.4, 83.4, 85.0, 87.8]
HITS = [(W["crunch"], 0.5), (W["crunch1"], 0.7), (W["crunch2"], 0.8), (W["crunch3"], 0.9), (W["crack"], 1.6),
        (W["c1"], 0.6), (W["c2"], 0.6), (W["c3"], 0.8)]

def sm(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
def cl(x): return max(0.0, min(1.0, x))
def rnd(i, k=0): return (math.sin(i * 127.1 + k * 311.7) * 43758.5453) % 1.0

# ---------------- places ----------------
PARK, BED, CIRC, KIT = 400.0, 500.0, 600.0, 800.0
GX, GY = PARK + 2.0, 8.0          # Grandpa's party chair
STAT = [(PARK - 8.0, 14.0), (PARK - 5.6, 15.2), (PARK - 3.2, 14.2), (PARK - 10.4, 15.4)]   # statue plinths
STONE_HEX = "#a19f98"
LAP = (GX + 0.52, GY - 0.58, -0.08)   # Leo on Grandpa's right knee, angled in so Grandpa stays visible

LEO = dict(shirt="#e2453c", pants="#2f4f8a", skin="#f3c9a3", hair="#3a2a20", hair_style="fringe", top="hoodie", kid=True)
CAST = {
    "leo": ("Leo", LEO, 0.78),
    "leos": ("LeoSmall", LEO, 0.58),
    "gpa": ("Grandpa", dict(shirt="#8a5a9a", pants="#5a5148", skin="#f3c9a3", hair="#eeeeee", hair_style="fringe", top="sweater", accent="#f2cf4a"), 1.0),
    "mia": ("Mia", dict(shirt="#f2cf4a", pants="#e08ab0", skin="#f3c9a3", hair="#3a2a20", hair_style="bun", top="dress", accent="#e08ab0", kid=True), 0.6),
    "dad": ("Dad", dict(shirt="#3f6fb5", pants="#3d3d44", skin="#f3c9a3", hair="#3a2a20", hair_style="fringe", top="sweater", accent="#f4f1ea"), 1.0),
    "mom": ("Mom", dict(shirt="#5d9a8a", pants="#3b3f52", skin="#f3c9a3", hair="#8a5a3c", hair_style="long", top="dress"), 1.0),
    "clown": ("Clown", dict(shirt="#f2cf4a", pants="#3f9fd5", skin="#ffd9b8", hair="#e2453c", hair_style="curly", top="jacket", accent="#e2453c"), 1.0),
    "kid": ("JokeKid", dict(shirt="#5dbf8a", pants="#3d3d44", skin="#b9805a", hair="#1d1a22", hair_style="spiky", top="tee", accent="#f2cf4a", kid=True), 0.78),
}
FOLKS = [("#5d9a5a", "#4a4d55", "#8a5a3c", "#1d1a22", "long", "tee"), ("#3f6fb5", "#6b4a2a", "#e0a77f", "#3a2a20", "cap", "hoodie"),
         ("#e08ab0", "#3b5b9a", "#f3c9a3", "#c9a441", "bun", "jacket"), ("#f08a2c", "#2f4f8a", "#b9805a", "#1d1a22", "spiky", "tee"),
         ("#9a6ad5", "#3d3d44", "#ffd9b8", "#7a4a2a", "fringe", "sweater"), ("#e8c45a", "#5d3a7a", "#8a5a3c", "#2a201a", "long", "dress"),
         ("#4a9a8a", "#2a2d33", "#f3c9a3", "#5a3b2a", "fringe", "jacket"), ("#6a7a8a", "#3b3f52", "#ffd9b8", "#d9d9d9", "bun", "sweater")]
NFOLK = 8
for i in range(NFOLK):
    sh, pa, sk, ha, hs, tp = FOLKS[i]
    CAST[f"f{i}"] = (f"Folk{i}", dict(shirt=sh, pants=pa, skin=sk, hair=ha, hair_style=hs, top=tp, accent=["#f4f1ea", "#f2cf4a", "#e2453c", "#3f9fd5"][i % 4]), 0.78 if i % 3 == 1 else 1.0)
STATS = [("#e2453c", "#2f4f8a", "#e0a77f", "#3a2a20", "cap", "jacket"), ("#3f9fd5", "#3d3d44", "#8a5a3c", "#1d1a22", "spiky", "tee"),
         ("#f2cf4a", "#5d3a7a", "#f3c9a3", "#c9a441", "long", "dress"), ("#9a6ad5", "#4a4d55", "#ffd9b8", "#5a3b2a", "curly", "sweater")]
for i, (sh, pa, sk, ha, hs, tp) in enumerate(STATS):
    CAST[f"s{i}"] = (f"Statue{i}", dict(shirt=sh, pants=pa, skin=sk, hair=ha, hair_style=hs, top=tp, accent="#f4f1ea"), 1.0)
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
CH, PROPS, ORIG, LVL, PARTS = {}, {}, {}, {}, {}
def build():
    B.wipe()
    st = B.col("Set"); pr = B.col("Props"); o = bpy.data.objects
    # street (x ~ 0)
    B.ground(st)
    for i, x in enumerate(range(-40, 41, 10)):
        B.house(st, x, 23, 7, 6, 4.2 + (i % 3) * 0.8, ["#f2d27a", "#9fc6e8", "#f4a3a3", "#c7e3a6", "#e8b98a", "#9fc6e8", "#b9a6e0"][i % 7], ["#a8453a", "#4a5a7a", "#6a4a3a"][i % 3], face=-1)
    for i, x in enumerate(range(-35, 46, 10)):
        B.house(st, x, 1, 7, 6, 4.6, ["#e8b98a", "#c7e3a6", "#9fc6e8", "#f2d27a", "#f4a3a3", "#f4f1ea"][i % 6], ["#4a5a7a", "#a8453a"][i % 2], face=1)
    for x in range(-35, 36, 10):
        B.tree(st, float(x), 19.5, 0.9)
    pm_ = B.mat("metalGrey", "#8d949c", 0.25)
    B.block("LawPole", (0.12, 0.12, 2.6), (3.2, 16.6, 1.3), 0.02, pm_, coll=st)
    sign("LawSign", "TOWN LAW\nNO JOKES", (3.2, 16.5, 2.55), size=0.3, board=(1.9, 0.06, 1.1), bg="#f4f1ea", fg="#c8302c", coll=st)
    # park: party (banner, table, cake, chair) + statues of failed comedians
    S.park(PARK)
    for n in list(o):
        if n.name.lower().startswith("kite") or n.name.startswith("cake_") or n.name == "Cake":
            n.hide_render = True
    wood = B.mat("wood", "#8a5a34", 0.6)
    for sx in (-1, 1):
        B.block(f"BannerPole{sx}", (0.12, 0.12, 3.4), (GX + sx * 2.6, GY + 2.6, 1.7), 0.02, wood, coll=st)
    sign("Banner", "HAPPY 80TH GRANDPA!", (GX, GY + 2.6, 3.0), size=0.34, board=(5.0, 0.05, 0.7), bg="#f2cf4a", fg="#c8302c", coll=st)
    B.block("PartyTable", (3.6, 1.0, 0.07), (GX, GY + 1.3, 0.76), 0.03, B.mat("cloth", "#f4f1ea", 0.8), coll=st)
    for sx in (-1, 1):
        for sy in (-1, 1):
            B.block(f"PTleg{sx}{sy}", (0.07, 0.07, 0.74), (GX + sx * 1.65, GY + 1.3 + sy * 0.4, 0.37), 0.01, wood, coll=st)
    ck = S.big_cake("BigCake"); ck.scale = (0.45,) * 3; ck.location = (GX + 1.1, GY + 1.35, 0.8); ck.parent = None
    B.block("ChairSeat", (0.62, 0.6, 0.08), (GX, GY, 0.46), 0.02, wood, coll=st)
    B.block("ChairBack", (0.62, 0.08, 0.7), (GX, GY + 0.28, 0.84), 0.02, wood, coll=st)
    for sx in (-1, 1):
        for sy in (-1, 1):
            B.block(f"Cleg{sx}{sy}", (0.06, 0.06, 0.44), (GX + sx * 0.26, GY + sy * 0.25, 0.22), 0.01, wood, coll=st)
    stone = B.mat("stone", STONE_HEX, 0.92)
    for k, (x, y) in enumerate(STAT):
        B.block(f"Plinth{k}", (1.0, 1.0, 0.5), (x, y, 0.25), 0.03, stone, coll=st)
    for k in range(5):
        B.block(f"Balloon{k}", (0.32, 0.32, 0.4), (GX - 2.6 + (k % 2) * 0.2, GY + 2.4, 3.6 + 0.35 * k), 0.14,
                B.mat(f"bal{k}", ["#e2453c", "#3f9fd5", "#f2cf4a", "#9a6ad5", "#5dbf8a"][k], 0.3), coll=st, segs=4)
    # circus tent interior
    S.room("circ", CIRC, 11, 9, 5.2, wall="#d4302c", floor="#c9a46a")
    bpy.data.objects["circ_lamp"].data.energy = 900
    for k in range(11):
        B.block(f"CircStripe{k}", (0.5, 0.06, 5.2), (CIRC - 5.0 + k * 1.0, 4.36, 2.6), 0.0, B.mat("trim_#ffffff", "#ffffff", 0.5), coll=st)
    B.block("Ring", (5.0, 3.6, 0.3), (CIRC, 1.4, 0.15), 1.2, B.mat("ringRed", "#e2453c", 0.5), coll=st, segs=4)
    B.block("RingIn", (4.6, 3.2, 0.32), (CIRC, 1.4, 0.16), 1.1, B.mat("sand", "#e8d29a", 0.9), coll=st, segs=4)
    for k in range(3):
        B.block(f"Ball{k}", (0.16, 0.16, 0.16), (0, -500, -60), 0.07, B.mat(f"jball{k}", ["#e2453c", "#3f9fd5", "#f2cf4a"][k], 0.3), coll=pr, segs=4)
    for k in range(2):
        B.block(f"Bench{k}", (8.0, 0.6, 0.4 + 0.4 * k), (CIRC, -1.6 - 0.7 * k, 0.2 + 0.2 * k), 0.03, B.mat("benchBlue", "#3f6fb5", 0.6), coll=st)
    # kitchen with the joke chart; bedroom
    S.kitchen(KIT)
    sign("Chart", "DAD JOKES\n1 PER YEAR\n\nLAUGH\nPRACTICE: DAILY", (KIT - 2.6, 2.06, 1.45), size=0.1, board=(0.9, 0.04, 0.9), bg="#f4f1ea", fg="#3f6fb5", coll=st)
    S.bedroom(BED)
    B.world_sky(); B.sun(az=30, el=48, strength=2.9); B.render_setup(1080, 1920, 8)
    for k, (n, kw, s) in CAST.items():
        B.character(n, **kw)
    # character extras
    wh = B.mat("beard", "#eeeeee", 0.7)
    B.block("Grandpa_beard", (0.4, 0.07, 0.14), (0, -0.215, 0.05), 0.04, wh, o["Grandpa_neck"], B.col("Cast"))
    B.block("Grandpa_tache", (0.2, 0.05, 0.05), (0, -0.225, 0.16), 0.02, wh, o["Grandpa_neck"], B.col("Cast"))
    B.block("Clown_nose", (0.1, 0.06, 0.1), (0, -0.25, 0.25), 0.04, B.mat("clownNose", "#e2302c", 0.3), o["Clown_neck"], B.col("Cast"))
    for n in ("Leo", "Mia", "Dad", "Grandpa", "Mom"):
        S.party_hat(f"Hat{n}", o[f"{n}_neck"])
    g = S.hand_prop("Glass", "glass")
    B.block("Spoon", (0.02, 0.02, 0.22), (0, -0.06, 0.0), 0.005, B.mat("metalGrey", "#8d949c", 0.25), coll=pr).name = "Spoon"
    fm = B.mat("feather", "#ffffff", 0.7)
    for k in range(8):
        fr = B.empty(f"Feather{k}", (0, -500, -60), coll=pr)
        B.block(f"FeatherV{k}", (0.12, 0.02, 0.42), (0, 0, 0.21), 0.05, fm, fr, pr)
        B.block(f"FeatherS{k}", (0.015, 0.015, 0.5), (0, -0.012, 0.22), 0.004, B.mat("quill", "#d9d2c0", 0.5), fr, pr)
    pm = B.mat("stoneChip", STONE_HEX, 0.9)
    for b in range(NBURST):
        for k in range(12):
            B.block(f"Pf{b}_{k}", (0.22, 0.22, 0.14), (0, -500, -60), 0.04, pm, coll=pr, segs=2).visible_shadow = False
    reconnect()

def level_of(part):
    p = part.rstrip("LR0123456789-")
    if p in ("shoe", "sole"): return 1
    if p in ("leg",): return 2
    if p in ("torso", "skirt", "sash", "belt", "collar", "print", "hood", "pocket", "string", "inner", "zip", "lapel", "stripe"): return 3
    if p in ("arm", "forearm", "cuff", "hand"): return 4
    return 5

def reconnect():
    o = bpy.data.objects
    def handles(name):
        return {"root": o[name], "neck": o[f"{name}_neck"], "arms": [o[f"{name}_shoulderL"], o[f"{name}_shoulderR"]],
                "legs": [o[f"{name}_hipL"], o[f"{name}_hipR"]], "face": o[f"{name}_face"], "name": name,
                "skin": o[f"{name}_face"].data.materials[0].name.split("_")[-1]}
    CH.clear(); ORIG.clear(); LVL.clear(); PARTS.clear()
    for k, (n, kw, s) in CAST.items():
        CH[k] = handles(n)
        lst = []
        for ob in o[n].children_recursive:
            if ob.type == "MESH" and ob.name.startswith(n + "_") and ob.name != f"{n}_face" and ob.data.materials:
                ORIG[ob.name] = ob.data.materials[0]; LVL[ob.name] = level_of(ob.name[len(n) + 1:]); lst.append(ob)
        PARTS[n] = lst
    PROPS.clear()
    names = ["Sun", "Glass", "Spoon", "BigCake"] + [f"Ball{k}" for k in range(3)] + [f"Hat{n}" for n in ("Leo", "Mia", "Dad", "Grandpa", "Mom")] \
        + [f"Feather{k}" for k in range(8)] + [f"Pf{b}_{k}" for b in range(NBURST) for k in range(12)]
    for n in names: PROPS[n] = o[n]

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

STONED = set()
def hide_all():
    for ch in CH.values():
        ch["root"].location = (0, -500, -50); ch["root"].rotation_euler = (0, 0, 0); ch["seated"] = False; ch["target"] = None
        ch["stone"] = 0; expr(ch, "smile"); pose(ch)
    for n in list(STONED):
        for ob in PARTS[n]: ob.data.materials[0] = ORIG[ob.name]
    STONED.clear()
    for n, p in PROPS.items():
        if n.startswith("Pf") or n.startswith("Feather") or n.startswith("Ball") or n in ("Glass", "Spoon"):
            p.location = (0, -500, -60); p.rotation_euler = (0, 0, 0)
    hats(False)

def hats(on=True, who=("Leo", "Mia", "Dad", "Grandpa", "Mom")):
    for n in ("Leo", "Mia", "Dad", "Grandpa", "Mom"):
        for c in [PROPS[f"Hat{n}"]] + list(PROPS[f"Hat{n}"].children_recursive): c.hide_render = not (on and n in who)

def expr(ch, e):
    ch["e"] = e; B.set_expr(ch, e)
def apply_stone():
    sm_ = bpy.data.materials["stone"]
    for ch in CH.values():
        lv = ch.get("stone", 0)
        if lv <= 0: continue
        n = ch["name"]; STONED.add(n)
        for ob in PARTS[n]:
            if LVL[ob.name] <= lv: ob.data.materials[0] = sm_
        if lv >= 5:
            ch["face"].data.materials[0] = B.face_mat(ch.get("e", "neutral"), STONE_HEX)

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
    """belly laugh: arms on tummy, head bobbing back"""
    b = math.sin(t * 16 + seed)
    pose(ch, arms=(40, 40), arms_out=(-14, -14), head=(-12 * big + 6 * b * big, math.sin(t * 3 + seed) * 5)); expr(ch, e)
def shocked(ch, amt=40, nod=-6):
    pose(ch, arms_out=(amt, amt), head=(nod, 0)); expr(ch, "shock")
def joke_pose(ch, t, seed=0):
    a = math.sin(t * 6 + seed) * 10
    pose(ch, arms_out=(60 + a, 20), arms=(30, 70 + a), head=(-4, math.sin(t * 2) * 6)); expr(ch, "grin")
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
    ch["target"] = None   # holders are not cheated to camera (the prop is placed from the hand now)
    p = PROPS[prop]; p.location = hand(ch, side) + Vector(off)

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

def burst(b, x, y, z, t, ts, s=1.0):
    """stone chips flying off"""
    u = (t - ts + 0.04) / 0.7
    if not 0 < u < 1: return
    for k in range(12):
        a = k * math.pi / 6 + b; r = s * (0.2 + 1.0 * (1 - (1 - u) ** 2)) * (0.8 + 0.4 * rnd(k, b))
        o = PROPS[f"Pf{b}_{k}"]
        o.location = (x + r * math.cos(a), y - 0.2 - 0.4 * u, z + r * 0.9 * math.sin(a) - 1.6 * u * u)
        q = s * (0.7 + 0.6 * rnd(k, b + 3)) * (1 - u) ** 0.5; o.scale = (q, q, q); o.rotation_euler = (u * 7 + k, u * 5, k)

# ---------------- Grandpa's stone level over time ----------------
def gpa_level(t):
    if t >= W["crack"]: return 0
    lv = 0
    for ts, l in ((W["crunch1"], 1), (W["crunch2"], 2), (W["crunch3"], 3), (W["arms"], 4), (W["beard"] + 0.1, 5)):
        if t >= ts: lv = l
    return lv
def gpa_seated(t): return t >= W["crunch2"] + 0.5 or t < W["stood"]

def party_crowd(t, mode="still", idx=(0, 1, 2, 3, 4, 5)):
    spots = [(GX - 2.1, 4.4), (GX - 0.8, 3.7), (GX + 0.9, 3.8), (GX + 2.2, 4.5), (GX - 3.0, 5.4), (GX + 3.1, 5.6)]
    for j, i in enumerate(idx):
        x, y = spots[j]; ch = CH[f"f{i}"]
        place(ch, x, y, face=(GX, GY, 1.2))
        if mode == "cheer": cheer(ch, t, i)
        elif mode == "laugh": laugh(ch, t, i)
        elif mode == "shock": shocked(ch, 35, 4)
        elif mode == "worried": idle(ch, t, i); expr(ch, "worried")
        elif mode == "happy": idle(ch, t, i); expr(ch, "happy")
        else: idle(ch, t, i); expr(ch, "neutral")

def statues(t, cracked=(False, False, False, False), laughing=False):
    poses = [dict(arms=(90, 0), arms_out=(0, 0), head=(0, 0)), dict(arms=(0, 0), arms_out=(130, 20), head=(-8, 0)),
             dict(arms=(60, 60), arms_out=(-10, -10), head=(4, 0)), dict(arms=(0, 100), arms_out=(10, 0), head=(-4, 10))]
    for i, (x, y) in enumerate(STAT):
        ch = CH[f"s{i}"]; place(ch, x, y, 0.5, face=(x + 2.0, y - 8, 1.5))
        if cracked[i]:
            if laughing: laugh(ch, t, i)
            else: shocked(ch, 50); expr(ch, "grin")
        else:
            pose(ch, **poses[i]); expr(ch, ["grin", "happy", "worried", "grin"][i]); ch["stone"] = 5

def gpa_party(t, G, sitting=None):
    """Grandpa at the party chair with his current stone level"""
    seated = gpa_seated(t) if sitting is None else sitting
    if seated: sit(G, GX, GY - 0.05, rz=0.0)
    else: place(G, GX, GY - 0.45, face=(GX, 2.0, 1.5))
    G["stone"] = gpa_level(t)

# ---------------- frame state ----------------
def state(f):
    _state(f)
    cheat_to_camera()
    apply_stone()

def _state(f):
    t = f / FPS
    n, t0 = shot_of(t)
    hide_all()
    L, G, Mo, D, Mi = CH["leo"], CH["gpa"], CH["mom"], CH["dad"], CH["mia"]
    K = CH["kid"]
    if n == 1:    # street: a kid tells a joke; nobody laughs
        place(K, 0.0, 12.0, 0, face=(0, 8, 1)); joke_pose(K, t)
        for i, (x, y) in enumerate(((-2.4, 9.4), (-0.9, 8.9), (1.2, 9.0), (2.6, 9.6))):
            ch = CH[f"f{i}"]; place(ch, x, y, face=(0, 12, 1.2)); idle(ch, t, i); expr(ch, "neutral")
        cam((0.6, 4.2, 2.2), (0.0, 12.0, 1.1), 22, t, t0, 0.05)
    elif n == 2:  # ...you turn to stone (grey climbs fast)
        place(K, 0.0, 12.0, 0, face=(0, 8, 1)); joke_pose(K, 1.6)
        u = (t - 2.2) / 1.0
        K["stone"] = 0 if u < 0 else min(5, 1 + int(u * 5))
        expr(K, "grin" if u < 0.4 else "shock")
        cam((0.3, 9.6, 1.3), (0.0, 12.0, 0.95), 28, t, t0, 0.06)
    elif n == 3:  # Leo: you tell a joke, then you wait
        place(L, -1.0, 9.0, 0, face=(-1.0, 5.0, 1.0)); talk(L, t, 0.8); expr(L, "grin" if t < W["wait"] - 0.2 else "neutral")
        cam_head(L, 1.3, 8, 30, t, t0, 0.06)
    elif n == 4:  # if somebody laughs, you're fine
        A, Bb = CH["f0"], CH["f4"]
        place(A, 3.0, 11.0, face=(4.4, 11.0, 1.4)); joke_pose(A, t)
        place(Bb, 4.4, 11.0, face=(3.0, 11.0, 1.4))
        if t > 6.3: laugh(Bb, t, 2)
        else: idle(Bb, t); expr(Bb, "neutral")
        cam((3.7, 7.6, 1.6), (3.7, 11.0, 1.35), 26, t, t0, 0.05)
    elif n == 5:  # if nobody laughs... crunch. feet first (low on the shoes)
        A = CH["f3"]; place(A, -3.0, 11.0, face=(-3.0, 8, 1)); joke_pose(A, t)
        A["stone"] = 1 if t >= W["crunch"] else 0
        cam((-2.8, 9.2, 0.3), (-3.0, 11.0, 0.3), 28, t, t0, 0.08)
    elif n == 6:  # ten seconds... the rest of you goes too
        A = CH["f3"]; place(A, -3.0, 11.0, face=(-3.0, 8, 1)); pose(A, arms_out=(30, 30), head=(8, 0)); expr(A, "worried")
        A["stone"] = 1 if t < 10.6 else 2
        if t > 10.9: A["stone"] = 3
        cam((-2.6, 8.2, 1.45), (-3.0, 11.0, 1.2), 26, t, t0, 0.06)
    elif n == 7:  # so nobody here tells jokes (the law sign, people walking past)
        for i, (x0, y, sp) in enumerate(((-4.0, 15.2, 1.0), (6.0, 14.4, -0.9), (-1.0, 13.4, 0.8))):
            ch = CH[f"f{i + 4}"]; x = x0 + sp * (t - t0)
            place(ch, x, y, face=(x + sp * 3, y, 1.3)); walk(ch, t, 0.9, 22); expr(ch, "neutral")
        cam((2.4, 8.0, 2.0), (2.6, 16.5, 2.0), 24, t, t0, 0.05)
    elif n == 8:  # TOWN LAW: NO JOKES
        cam((3.05, 14.2, 2.45), (3.2, 16.5, 2.55), 30, t, t0, 0.1)
    elif n == 9:  # the circus clown just juggles. very quietly.
        C = CH["clown"]; place(C, CIRC, 1.6, 0.3, face=(CIRC, -3, 1.5))
        ph = t * 5.0
        pose(C, arms=(55 + 12 * math.sin(ph), 55 - 12 * math.sin(ph)), arms_out=(12, 12), head=(-14, 0)); expr(C, "neutral")
        cx, cy = CIRC, 1.6 - 0.45
        for k in range(3):
            u = (ph / (2 * math.pi) + k / 3) % 1.0
            PROPS[f"Ball{k}"].location = (cx + 0.32 * math.cos(u * 2 * math.pi), cy, 0.3 + 1.25 + 0.75 * math.sin(u * math.pi))
        for i, x in enumerate((-2.4, -0.8, 1.0, 2.6)):
            ch = CH[f"f{i}"]; place(ch, CIRC + x, -1.6, 0.4, face=(CIRC, 1.6, 1.5)); idle(ch, t, i); expr(ch, "neutral")
        if t < 15.3: cam((CIRC + 0.3, -3.6, 1.9), (CIRC, 1.6, 1.7), 24, t, t0, 0.05)
        else: cam((CIRC + 0.2, -0.1, 1.95), (CIRC, 1.6, 2.0), 28, t, t0, 0.04)
    elif n == 10:  # dads: one joke a year (Dad holds up one finger by the chart)
        place(D, KIT - 1.6, 1.4, face=(KIT - 1.2, -2, 1.5)); pose(D, arms=(0, 100), arms_out=(0, 6), head=(-4, 0)); expr(D, "grin")
        cam((KIT - 1.0, -1.8, 1.65), (KIT - 1.9, 1.8, 1.45), 24, t, t0, 0.05)
    elif n == 11:  # ...the family practises laughing first
        place(D, KIT - 1.6, 1.4, face=(KIT, 0, 1.5)); talk(D, t, 0.6); expr(D, "happy")
        for k, (ch, x, y) in enumerate(((Mo, KIT + 0.1, 0.9), (L, KIT + 1.0, 0.7), (Mi, KIT + 1.8, 0.9))):
            place(ch, x, y, face=(KIT - 1.6, 1.4, 1.4)); laugh(ch, t, k * 2, "grin", 0.8)
        cam((KIT + 0.2, -2.8, 1.6), (KIT + 0.1, 1.0, 1.15), 20, t, t0, 0.05)
    elif n == 12:  # the park? those are statues
        statues(t)
        cam((PARK - 5.2, 4.0, 2.2), (PARK - 6.6, 14.6, 1.6), 22, t, t0, 0.05)
    elif n == 13:  # statues close: people who tried knock-knock jokes
        statues(t)
        x, y = STAT[0]
        if t < 23.4: cam((x + 0.7, y - 2.6, 2.3), (x, y, 2.05), 28, t, t0, 0.06)
        else: cam((STAT[1][0] + 0.6, STAT[1][1] - 2.4, 2.3), (STAT[1][0], STAT[1][1], 2.1), 28, t, t0, 0.06)
    elif n == 14:  # But my grandpa? Grandpa loves jokes. Bad ones.
        place(G, PARK + 6.0, 4.0, face=(PARK + 6.0, 0, 1.5)); joke_pose(G, t)
        cam_head(G, 1.5, -10, 30, t, t0, 0.06, lz=-0.15)
    elif n == 15:  # little Leo in bed, Grandpa whispering
        Ls = CH["leos"]
        sit(Ls, BED - 1.8, 2.15, rz=0.0, seat=0.76); pose(Ls, arms_out=(10, 10)); legs_sit(Ls); expr(Ls, "happy")
        place(G, BED - 0.8, 1.6, face=(BED - 1.8, 2.15, 1.2)); pose(G, arms=(20, 10), head=(14, 0)); expr(G, "grin"); G["target"] = None
        cam((BED - 1.1, -1.9, 1.5), (BED - 1.25, 1.9, 1.15), 24, t, t0, 0.06)
    elif n == 16:  # ...and I'd laugh into my pillow
        Ls = CH["leos"]
        sit(Ls, BED - 1.8, 2.15, rz=0.0, seat=0.76); legs_sit(Ls)
        b = math.sin(t * 16)
        pose(Ls, arms=(110, 110), arms_out=(-20, -20), head=(18 + 5 * b, 0)); legs_sit(Ls); expr(Ls, "grin")
        cam_head(Ls, 1.0, 12, 32, t, t0, 0.06, lz=-0.15)
    elif n == 17:  # Grandpa's 80th: the whole town came
        hats(True); gpa_party(t, G); idle(G, t); legs_sit(G); expr(G, "happy")
        party_crowd(t, "happy")
        place(L, GX + 1.0, GY - 1.2, face=(GX, GY, 1)); idle(L, t); expr(L, "happy")
        cam((GX - 0.5, -2.0, 2.6), (GX, GY + 0.6, 1.6), 22, t, t0, 0.05)
    elif n == 18:  # more guests arriving (side angle)
        hats(True); gpa_party(t, G); idle(G, t); legs_sit(G); expr(G, "happy")
        party_crowd(t, "happy", idx=(0, 1, 2, 3))
        for i, x0 in enumerate((GX + 9.0, GX + 10.2)):
            ch = CH[f"f{i + 4}"]; x = x0 - 1.0 * (t - t0); place(ch, x, 3.0, face=(x - 3, 3.0, 1.3)); walk(ch, t, 1.0, 24); expr(ch, "happy")
        cam((GX + 6.5, -1.0, 1.7), (GX + 1.0, 5.0, 1.3), 24, t, t0, 0.04)
    elif n == 19:  # Grandpa stood up
        hats(True)
        if t < W["stood"] + 0.3:
            sit(G, GX, GY - 0.05, rz=0.0); idle(G, t); legs_sit(G)
        else:
            place(G, GX, GY - 0.45, face=(GX, 2, 1.5)); idle(G, t)
        expr(G, "grin")
        cam((GX + 0.2, GY - 4.0, 1.4), (GX, GY - 0.3, 1.4), 26, t, t0, 0.05)
    elif n == 20:  # tapped his glass. ding, ding
        hats(True); place(G, GX, GY - 0.45, face=(GX, 2, 1.5)); expr(G, "grin")
        tap = 1 if (0 < t - W["ding"] < 0.12 or 0 < t - W["ding2"] < 0.12) else 0
        pose(G, arms=(70, 70 + 10 * tap), arms_out=(-25, -18))
        hold("Glass", G, "L", (0, -0.06, 0.08)); hold("Spoon", G, "R", (0, -0.06, 0.1))
        PROPS["Spoon"].rotation_euler = (0, math.radians(60), 0)
        hp = hand(G, "L")
        cam((hp.x + 0.35, hp.y - 1.0, hp.z + 0.25), (hp.x, hp.y, hp.z + 0.12), 30, t, t0, 0.08)
    elif n == 21:  # everybody froze
        hats(True); party_crowd(t, "shock")
        place(Mo, GX - 0.1, 5.3, face=(GX, GY, 1.5)); shocked(Mo, 20, 0)
        cam((GX + 0.4, GY - 0.1, 1.9), (GX + 0.0, 3.8, 1.2), 18, t, t0, 0.04)
    elif n == 22:  # "What do you call a sleeping dinosaur?"
        hats(True); place(G, GX, GY - 0.45, face=(GX, 2, 1.5)); joke_pose(G, t)
        cam_head(G, 1.6, 15, 30, t, t0, 0.06, lz=-0.2)
    elif n == 23:  # Mom whispered: "Dad, no."
        hats(True); place(Mo, GX + 1.4, GY - 1.0, face=(GX, GY - 0.45, 1.6)); pose(Mo, arms=(30, 0), arms_out=(0, 10), head=(4, 0)); expr(Mo, "worried")
        cam_head(Mo, 1.3, -20, 30, t, t0, 0.06)
    elif n == 24:  # "A dino-snore!"
        hats(True); place(G, GX, GY - 0.45, face=(GX, 2, 1.5)); cheer(G, t, 0, "grin")
        cam((GX + 0.3, GY - 3.2, 1.5), (GX, GY - 0.45, 1.55), 26, t, t0, 0.05)
    elif n == 25:  # silence. crunch. his shoes went grey
        hats(True); place(G, GX, GY - 0.45, face=(GX, 2, 1.5)); pose(G, arms_out=(20, 20)); expr(G, "grin" if t < 44.3 else "worried")
        G["stone"] = gpa_level(t)
        if t < W["crunch1"] - 0.1: cam((GX + 0.5, GY - 3.6, 1.7), (GX, GY - 0.45, 1.3), 24, t, t0, 0.03)
        else: cam((GX + 0.15, GY - 1.9, 0.35), (GX, GY - 0.45, 0.3), 30, t, t0, 0.08)
    elif n == 26:  # ten. I laughed, but it came out scared
        hats(True); place(L, GX + 1.0, GY - 1.6, face=(GX, GY - 0.45, 1.4))
        if t < W["laughed"]: idle(L, t); expr(L, "worried")
        else: laugh(L, t, 0, "worried", 0.5)
        if t > 47.3: pose(L, arms_out=(15, 15), head=(6, 0)); expr(L, "sad")
        cam_head(L, 1.15, -15, 30, t, t0, 0.06)
    elif n == 27:  # nine, eight, crunch: his knees (he sinks back into the chair)
        hats(True); gpa_party(t, G); pose(G, arms_out=(25, 25), head=(6, 0)); expr(G, "worried")
        if G["seated"]: legs_sit(G)
        cam((GX + 0.9, GY - 3.6, 1.2), (GX, GY - 0.2, 0.9), 24, t, t0, 0.05)
    elif n == 28:  # Mom tried to laugh. Too fake.
        hats(True); place(Mo, GX + 1.4, GY - 1.0, face=(GX, GY, 1.0))
        laugh(Mo, t, 1, "grin", 0.3) if t < 51.7 else (pose(Mo, arms=(20, 20), head=(6, 0)), expr(Mo, "sad"))
        cam_head(Mo, 1.2, -18, 30, t, t0, 0.06)
    elif n == 29:  # seven, six, crunch: his belly
        hats(True); gpa_party(t, G); legs_sit(G); pose(G, arms=(20, 20), arms_out=(8, 8), head=(8, 0)); legs_sit(G); expr(G, "worried")
        cam((GX - 0.5, GY - 2.4, 1.25), (GX, GY, 1.0), 26, t, t0, 0.05)
    elif n == 30:  # "It's okay, kiddo. It was a good one."
        hats(True); gpa_party(t, G); legs_sit(G); pose(G, arms=(20, 20), arms_out=(8, 8), head=(0, -12)); legs_sit(G); expr(G, "smile")
        cam_head(G, 1.15, -20, 30, t, t0, 0.06, lz=-0.15)
    elif n == 31:  # five, four: his arms. his beard.
        hats(True); gpa_party(t, G); legs_sit(G); pose(G, arms=(20, 20), arms_out=(8, 8), head=(4, -6)); legs_sit(G); expr(G, "sad")
        if t < W["beard"] - 0.1: cam((GX + 0.6, GY - 2.2, 1.2), (GX, GY, 1.0), 26, t, t0, 0.05)
        else: cam_head(G, 1.0, 0, 32, t, t0, 0.06, lz=-0.15)
    elif n == 32:  # then I remembered the law. somebody has to laugh. it never says who.
        hats(True); place(L, GX + 1.0, GY - 1.6, face=(GX, GY, 1.0)); idle(L, t)
        expr(L, "sad" if t < W["remembered"] + 0.6 else ("shock" if t < W["never"] else "grin"))
        cam_head(L, 1.05, 10, 32, t, t0, 0.08)
    elif n == 33:  # Grandpa is the most ticklish man in town
        hats(True); gpa_party(t, G); legs_sit(G); pose(G, arms=(20, 20), arms_out=(8, 8), head=(4, 0)); legs_sit(G); expr(G, "worried")
        cam_head(G, 1.3, 15, 30, t, t0, 0.04, lz=-0.1)
    elif n == 34:  # I jumped on his lap
        hats(True); gpa_party(t, G); legs_sit(G); pose(G, arms=(20, 20), arms_out=(8, 8), head=(6, 0)); legs_sit(G); expr(G, "shock")
        u = sm((t - W["jumped"]) / 0.45)
        a = Vector((GX + 1.0, GY - 1.6, 0.0)); b = Vector(LAP)
        p = a.lerp(b, u) + Vector((0, 0, 0.5 * math.sin(math.pi * u)))
        place(L, p.x, p.y, p.z, rz=math.radians(20 * (1 - u)))
        if u > 0.9: L["seated"] = True; legs_sit(L); pose(L, arms=(90, 90), arms_out=(-10, -10), head=(-10, 0)); legs_sit(L)
        else: pose(L, arms_out=(60, 60), legs=(30, -20))
        expr(L, "grin")
        cam((GX - 0.4, GY - 3.6, 1.35), (GX + 0.25, GY - 0.3, 1.0), 26, t, t0, 0.04)
    elif n == 35:  # tickled him right under the chin
        hats(True); gpa_party(t, G); legs_sit(G); pose(G, arms=(20, 20), arms_out=(8, 8), head=(-10, 0)); legs_sit(G)
        expr(G, "shock" if t < W["chin"] else "worried")
        place(L, *LAP, rz=math.radians(-40)); L["seated"] = True; legs_sit(L)
        w = math.sin(t * 40) * 8
        pose(L, arms=(150 + w, 150 - w), arms_out=(-14, -14), head=(-25, 0)); legs_sit(L); expr(L, "grin")
        h = hc(G)
        cam((h.x - 0.6, h.y - 1.05, h.z - 0.1), (h.x + 0.1, h.y, h.z - 0.25), 28, t, t0, 0.06)
    elif n == 36:  # three, two... Grandpa snorted
        hats(True); gpa_party(t, G); legs_sit(G)
        if t < W["snorted"]: pose(G, head=(-10, 0)); expr(G, "worried")
        else: pose(G, head=(-14 + 4 * math.sin(t * 30), 0)); expr(G, "grin")
        legs_sit(G)
        place(L, *LAP, rz=math.radians(-40)); L["seated"] = True; legs_sit(L)
        w = math.sin(t * 40) * 8; pose(L, arms=(150 + w, 150 - w), arms_out=(-14, -14), head=(-25, 0)); legs_sit(L)
        cam_head(G, 1.1, -28, 30, t, t0, 0.08, lz=-0.12)
    elif n == 37:  # then he giggled. then he laughed so hard he cried
        hats(True); gpa_party(t, G); legs_sit(G)
        b = math.sin(t * 18) * (6 if t < W["laughed2"] else 12)
        pose(G, head=(-18 + b, 0)); legs_sit(G); expr(G, "grin")
        place(L, *LAP, rz=math.radians(-40)); L["seated"] = True; legs_sit(L)
        w = math.sin(t * 40) * 8; pose(L, arms=(150 + w, 150 - w), arms_out=(-14, -14), head=(-20, 0)); legs_sit(L); expr(L, "grin")
        cam((GX - 0.7, GY - 2.6, 1.45), (GX + 0.2, GY - 0.3, 1.15), 26, t, t0, 0.06)
    elif n == 38:  # CRACK! the stone falls off him like an eggshell
        hats(True); gpa_party(t, G); legs_sit(G)
        if t < W["crack"]:
            pose(G, head=(-18 + math.sin(t * 18) * 12, 0)); expr(G, "grin")
        else:
            cheer(G, t, 0, "grin")
        legs_sit(G)
        place(L, *LAP, rz=math.radians(-40)); L["seated"] = True; legs_sit(L)
        cheer(L, t, 2) if t > W["crack"] + 0.3 else pose(L, arms=(150, 150), arms_out=(-14, -14))
        legs_sit(L); expr(L, "grin")
        for b, z in enumerate((0.4, 1.0, 1.6)):
            burst(b, GX, GY - 0.3, z, t, W["crack"], 1.1)
        cam((GX - 0.5, GY - 4.0, 1.5), (GX + 0.2, GY - 0.3, 1.15), 24, t, t0, 0.04)
    elif n == 39:  # everybody gasped
        hats(True); party_crowd(t, "shock")
        place(Mo, GX - 0.1, 5.3, face=(GX, GY, 1.5)); shocked(Mo, 40, 0)
        place(D, GX + 1.5, 5.4, face=(GX, GY, 1.5)); shocked(D, 40, 0)
        cam((GX + 0.4, GY - 0.1, 1.9), (GX + 0.0, 3.8, 1.2), 18, t, t0, 0.04)
    elif n == 40:  # then everybody laughed. real laughs.
        hats(True); party_crowd(t, "laugh")
        gpa_party(t, G); legs_sit(G); laugh(G, t, 3); legs_sit(G)
        place(Mo, GX + 1.4, GY - 1.0, face=(GX, GY, 1.5)); laugh(Mo, t, 5)
        place(D, GX - 1.4, GY - 1.0, face=(GX, GY, 1.5)); laugh(D, t, 7)
        place(L, *LAP, rz=math.radians(-40)); L["seated"] = True; legs_sit(L); laugh(L, t, 1); legs_sit(L)
        cam((GX + 0.5, -1.6, 2.0), (GX, GY - 0.5, 1.3), 22, t, t0, 0.05)
    elif n == 41:  # all around the park: crack, crack, crack
        cr = (t >= W["c1"], t >= W["c3"], t >= W["c2"], t >= W["c3"] + 0.15)
        statues(t, cr)
        for i, ts in enumerate((W["c1"], W["c3"], W["c2"], W["c3"] + 0.15)):
            x, y = STAT[i]; burst(3 + i, x, y, 1.6, t, ts, 0.9)
        cam((PARK - 5.2, 4.6, 2.2), (PARK - 6.6, 14.6, 1.6), 22, t, t0, 0.05)
    elif n == 42:  # the statues started laughing too
        statues(t, (True,) * 4, laughing=True)
        cam((PARK - 5.0, 9.2, 1.8), (PARK - 6.4, 14.6, 1.7), 24, t, t0, 0.06)
    elif n == 43:  # now nobody is scared of bad jokes (street, everyone with a feather)
        place(K, 0.0, 12.0, 0, face=(0, 8, 1)); joke_pose(K, t)
        for i, (x, y) in enumerate(((-2.4, 10.4), (-1.2, 9.6), (1.2, 9.6), (2.4, 10.4))):
            ch = CH[f"f{i}"]; place(ch, x, y, face=(0, 12, 1.2)); laugh(ch, t, i)
            pose(ch, arms=(40, 70), arms_out=(-14, 10), head=(-10 + 5 * math.sin(t * 16 + i), 0))
            hold(f"Feather{i}", ch, "R", (0, -0.05, -0.05))
        cam((0.6, 4.6, 2.1), (0.0, 11.0, 1.2), 22, t, t0, 0.05)
    elif n == 44:  # we just carry feathers
        place(L, -1.0, 9.0, 0, face=(-1.0, 5.0, 1.0)); pose(L, arms=(0, 100), arms_out=(0, 8), head=(-4, 0)); expr(L, "grin")
        hold("Feather0", L, "R", (0, -0.05, -0.02))
        PROPS["Feather0"].rotation_euler = (0, math.radians(-15 + 10 * math.sin(t * 6)), 0)
        cam_head(L, 1.7, -12, 28, t, t0, 0.06, lz=-0.15)
