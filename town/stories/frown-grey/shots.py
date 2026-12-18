# "In This Town: Every Time You Frown, the Colour Drains Away" - scene build + per-frame state, timed to voice/words.json
# (Adam, 1.35x pitched). Run inside Blender (via town/tools/bl.py): build() once, then state(f) before each frame render.
# First person: the narrator is Leo (red hoodie, brown fringe, blue jeans). Grey = every material swapped for a grey twin
# (its own luminance): the world drains in a ring around the frowner, characters drain by body level (shoes ... hair).
import sys, math, importlib
sys.path.insert(0, r"D:/clawde-factory/town/engine")
importlib.invalidate_caches()
import blocky as B, sets as S
importlib.reload(B); importlib.reload(S)
import bpy
from mathutils import Vector

FPS = 24
END = 92.6
TOTAL = int(round(END * FPS))
MARKER = "Leo_torso"

W = dict(frown=1.18, drains=1.84, frown2=3.14, grey=4.98, grass=5.48, houses=6.22, sky=7.00, sun=8.70, forever=11.01,
         so=11.49, dentist=13.38, drilling=15.60, report=16.28, fs=18.26, pickett=19.27, frowned=19.92, now=21.45,
         car=22.36, cat=23.66, mia=24.94, grumpiest=26.14, baby=28.00, pink=31.00, then=31.66, rained=33.48,
         cancelled=34.66, lip=35.86, eyebrows=36.64, down=37.18, uhoh=37.70, swoosh1=38.44, cake=39.26, swoosh2=40.16,
         pop1=41.22, pop2=41.53, pop3=41.76, grey2=42.28, backyard=43.02, shoes=44.40, dress=45.22, sun2=45.94,
         face=48.20, nothing1=48.76, joke=49.80, nothing2=50.35, mom=50.66, dad=51.30, dog=52.54, arms=53.54,
         hair=54.60, ten=55.26, looked=57.06, cant=58.00, whispered=58.94, five=60.64, read=61.68, afrown=63.73,
         down2=66.08, what=66.76, up=67.58, grabbed=68.20, ran=68.98, hung=70.14, knees=71.82, upside=72.43,
         smile=74.44, swoosh3=75.06, pink2=75.62, swoosh4=77.10, hair2=77.94, dress2=78.52, balloons=79.14,
         sky2=79.92, giggling=81.30, real=83.10, sundown=84.16, colourful=85.60, nowend=86.58, flip=89.60,
         pickett2=90.96, purple=91.44)

SHOTS = [0.0, 1.6, 3.0, 5.2, 6.1, 6.85, 7.5, 9.6, 11.4, 12.6, 13.2, 15.0, 16.2, 17.7, 18.8, 21.4, 23.1, 24.2, 25.5,
         27.4, 29.6, 31.6, 33.3, 34.1, 35.2, 37.6, 38.4, 40.1, 42.5, 43.8, 45.5, 47.4, 48.9, 50.5, 52.1, 53.3, 55.2,
         56.8, 60.5, 61.4, 63.6, 65.9, 66.6, 68.0, 69.9, 71.4, 73.4, 75.0, 77.0, 80.7, 82.8, 84.0, 86.5, 89.2, 90.4]
HITS = [(W["pop1"], 0.4), (W["pop2"], 0.4), (W["pop3"], 0.5)]

def sm(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
def cl(x): return max(0.0, min(1.0, x))
def rnd(i, k=0): return (math.sin(i * 127.1 + k * 311.7) * 43758.5453) % 1.0

# ---------------- places ----------------
PARK, BED, DENT, CLASS = 400.0, 500.0, 700.0, 900.0
MX, MY = PARK + 2.0, 7.6           # Mia at her party (table behind her)
LAWX, LAWY = PARK - 3.2, 10.2      # the town-law sign in the backyard
PGX, PGY, BAR = PARK + 14.0, 9.0, 2.3   # monkey bars (rung height)
CARX, CARY = -8.0, 11.0           # Mr. Pickett's car on the road
GREY_SKIN = "#a3a3a3"
PURPLE = "#9a5ad5"

LEO = dict(shirt="#e2453c", pants="#2f4f8a", skin="#f3c9a3", hair="#3a2a20", hair_style="fringe", top="hoodie", kid=True)
MIA = dict(shirt="#f08ab8", pants="#f2cf4a", skin="#f3c9a3", hair="#8a5a3c", hair_style="bun", top="dress", accent="#f2cf4a", kid=True)
CAST = {
    "leo": ("Leo", LEO, 0.78),
    "leos": ("LeoSmall", LEO, 0.58),
    "mia": ("Mia", MIA, 0.6),
    "mias": ("MiaBaby", MIA, 0.36),
    "mom": ("Mom", dict(shirt="#5d9a8a", pants="#3b3f52", skin="#f3c9a3", hair="#8a5a3c", hair_style="long", top="dress"), 1.0),
    "dad": ("Dad", dict(shirt="#3f6fb5", pants="#3d3d44", skin="#f3c9a3", hair="#3a2a20", hair_style="fringe", top="sweater", accent="#f4f1ea"), 1.0),
    "pick": ("Pickett", dict(shirt="#c8743a", pants="#4a4d55", skin="#e0a77f", hair="#5a3b2a", hair_style="hat", top="jacket", accent="#f2cf4a"), 1.0),
    "dent": ("Dentist", dict(shirt="#f4f4f4", pants="#5d9a8a", skin="#b9805a", hair="#1d1a22", hair_style="fringe", top="jacket", accent="#5d9a8a"), 1.0),
    "pat": ("Patient", dict(shirt="#9a6ad5", pants="#3d3d44", skin="#ffd9b8", hair="#c9a441", hair_style="curly", top="tee", accent="#f4f1ea"), 1.0),
    "kid": ("Kid", dict(shirt="#5dbf8a", pants="#3d3d44", skin="#b9805a", hair="#1d1a22", hair_style="spiky", top="tee", accent="#f2cf4a", kid=True), 0.78),
}
FOLKS = [("#5d9a5a", "#4a4d55", "#8a5a3c", "#1d1a22", "long", "tee"), ("#3f6fb5", "#6b4a2a", "#e0a77f", "#3a2a20", "cap", "hoodie"),
         ("#e08ab0", "#3b5b9a", "#f3c9a3", "#c9a441", "bun", "jacket"), ("#f08a2c", "#2f4f8a", "#b9805a", "#1d1a22", "spiky", "tee"),
         ("#9a6ad5", "#3d3d44", "#ffd9b8", "#7a4a2a", "fringe", "sweater"), ("#e8c45a", "#5d3a7a", "#8a5a3c", "#2a201a", "long", "dress")]
NFOLK = 6
for i in range(NFOLK):
    sh, pa, sk, ha, hs, tp = FOLKS[i]
    CAST[f"f{i}"] = (f"Folk{i}", dict(shirt=sh, pants=pa, skin=sk, hair=ha, hair_style=hs, top=tp, accent=["#f4f1ea", "#f2cf4a", "#e2453c", "#3f9fd5"][i % 4]), 0.78 if i % 3 == 1 else 1.0)
BASE = {n: s for (n, kw, s) in CAST.values()}
NDROPS = 140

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
SETOBJ = []   # (object, x, y, big) for the world drain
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
    for x in (-12.0, 8.0):
        for k, cc in enumerate(("#e2453c", "#f2cf4a", "#9a6ad5", "#3f9fd5")):
            B.block(f"Flower{x}_{k}", (0.22, 0.22, 0.22), (x + k * 0.5, 17.6, 0.25), 0.08, B.mat(f"flower{k}", cc, 0.4), coll=st, segs=3)
    pm_ = B.mat("metalGrey", "#8d949c", 0.25)
    B.block("LawPole", (0.12, 0.12, 2.6), (3.2, 16.6, 1.3), 0.02, pm_, coll=st)
    sign("LawSign", "TOWN LAW\nNO FROWNING", (3.2, 16.5, 2.55), size=0.27, board=(1.9, 0.06, 1.1), bg="#f4f1ea", fg="#c8302c", coll=st)
    car = S.car("Car", "#e2453c"); car.location = (CARX, CARY, 0); car.rotation_euler[2] = math.radians(90)
    sign("Ticket", "PARKING\nTICKET", (CARX + 0.25, CARY - 0.84, 1.28), size=0.06, board=(0.34, 0.02, 0.24), bg="#f2cf4a", fg="#1d1a22", coll=pr)
    S.cat("Cat", CARX + 2.6, CARY - 1.4, rot=math.radians(-20), s=1.2)
    # the backyard party (park set): banner, table, cake, balloons, law sign
    S.park(PARK)
    for n in list(o):
        if n.name.lower().startswith("kite") or n.name.startswith("cake_") or n.name == "Cake":
            n.hide_render = True
    wood = B.mat("wood", "#8a5a34", 0.6)
    for sx in (-1, 1):
        B.block(f"BannerPole{sx}", (0.12, 0.12, 3.4), (MX + sx * 2.6, MY + 2.6, 1.7), 0.02, wood, coll=st)
    sign("Banner", "HAPPY 6TH BIRTHDAY MIA!", (MX, MY + 2.6, 3.0), size=0.3, board=(5.0, 0.05, 0.7), bg="#f2cf4a", fg="#c8302c", coll=st)
    B.block("PartyTable", (3.6, 1.0, 0.07), (MX, MY + 1.3, 0.76), 0.03, B.mat("cloth", "#f4f1ea", 0.8), coll=st)
    for sx in (-1, 1):
        for sy in (-1, 1):
            B.block(f"PTleg{sx}{sy}", (0.07, 0.07, 0.74), (MX + sx * 1.65, MY + 1.3 + sy * 0.4, 0.37), 0.01, wood, coll=st)
    ck = S.big_cake("BigCake"); ck.scale = (0.4,) * 3; ck.location = (MX + 0.9, MY + 1.35, 0.8)
    for k in range(5):
        B.block(f"Balloon{k}", (0.36, 0.36, 0.44), (MX - 2.0 + k * 0.9, MY + 2.5, 3.65 + 0.3 * (k % 2)), 0.16,
                B.mat(f"bal{k}", ["#e2453c", "#3f9fd5", "#f2cf4a", "#9a6ad5", "#5dbf8a"][k], 0.3), coll=pr, segs=4)
        B.block(f"BalStr{k}", (0.01, 0.01, 0.6), (MX - 2.0 + k * 0.9, MY + 2.5, 3.2), 0.0, B.mat("trim_#ffffff", "#ffffff", 0.5), coll=pr, segs=1)
    sign("Cancel", "CANCELLED", (MX, MY + 2.55, 3.0), size=0.42, board=(3.4, 0.05, 0.62), bg="#c8302c", fg="#ffffff", coll=pr).rotation_euler[1] = math.radians(-8)
    B.block("LawPole2", (0.12, 0.12, 2.4), (LAWX, LAWY + 0.05, 1.2), 0.02, pm_, coll=st)
    sign("LawSign2", "TOWN LAW: NO FROWNING", (LAWX, LAWY, 2.3), size=0.15, board=(2.2, 0.06, 0.45), bg="#f4f1ea", fg="#c8302c", coll=st)
    sign("LawDef", "A frown is a mouth\nthat curves DOWN.", (LAWX, LAWY, 1.75), size=0.14, board=(2.2, 0.06, 0.6), bg="#f4f1ea", fg="#1d1a22", coll=st)
    sign("Clock10", "SUNSET IN\n10 MIN", (0, -500, -60), size=0.2, board=(1.3, 0.05, 0.75), bg="#1d1a22", fg="#f2cf4a", coll=pr)
    sign("Clock5", "SUNSET IN\n5 MIN", (0, -500, -60), size=0.2, board=(1.3, 0.05, 0.75), bg="#1d1a22", fg="#e2453c", coll=pr)
    S.monkey_bars("MBars", PGX, PGY, 4.0, BAR)
    # rooms
    S.dentist_room(DENT)
    sign("DentPoster", "SMILE! :)", (DENT + 1.6, 2.88, 1.9), size=0.22, board=(1.3, 0.04, 0.6), bg="#f2cf4a", fg="#3f6fb5", coll=st)
    S.classroom(CLASS)
    sign("Card", "REPORT CARD\n\nMATH   A  :)\nART   B  :)\nSPELLING   F  :)", (0, -500, -60), size=0.055, board=(0.5, 0.02, 0.62), bg="#f4f1ea", fg="#2f4f8a", coll=pr)
    S.bedroom(BED)
    S.crib("Crib", BED + 1.0, 1.8)
    # sky, sun, sunset disk, rain
    B.world_sky(); B.sun(az=30, el=48, strength=2.9); B.render_setup(1080, 1920, 8)
    B.block("SunDisk", (5.0, 5.0, 5.0), (0, -500, -60), 2.4, B.mat("sunDisk", "#ffb347", 0.5, emit=6.0), coll=pr, segs=5).visible_shadow = False
    S.raincloud("Cloud", NDROPS)
    S.dog("Dog")
    for k, (n, kw, s) in CAST.items():
        B.character(n, **kw)
    B.block("Drill", (0.05, 0.05, 0.3), (0, -500, -60), 0.01, B.mat("drillWhite", "#f4f4f4", 0.3), coll=pr).name = "Drill"
    reconnect()

def level_of(part):
    p = part.rstrip("LR0123456789-")
    if p in ("shoe", "sole"): return 1
    if p in ("leg",): return 2
    if p in ("torso", "skirt", "sash", "belt", "collar", "print", "hood", "pocket", "string", "inner", "zip", "lapel", "stripe"): return 3
    if p in ("arm", "forearm", "cuff", "hand"): return 4
    return 5

def grey_twin(m):
    g = bpy.data.materials.get("g~" + m.name)
    if g: return g
    g = m.copy(); g.name = "g~" + m.name
    if g.use_nodes:
        for nd in g.node_tree.nodes:
            if nd.type == "BSDF_PRINCIPLED":
                for key in ("Base Color", "Emission Color"):
                    i = nd.inputs.get(key)
                    if i and not i.is_linked:
                        r, gg, b, a = i.default_value
                        L = 0.2126 * r + 0.7152 * gg + 0.0722 * b
                        L = L * 0.85 + 0.02
                        i.default_value = (L, L, L, a)
    return g

def tint_mat(hexc):
    return B.mat(f"tint_{hexc}", hexc, 0.5)

def orig_mats(ob):
    """the object's own materials, remembered on the object (each frame may run in a fresh module, after a grey frame)"""
    if "orig_mats" not in ob:
        ob["orig_mats"] = [m.name for m in ob.data.materials]
    return [bpy.data.materials[n] for n in ob["orig_mats"]]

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
                ORIG[ob.name] = orig_mats(ob); LVL[ob.name] = level_of(ob.name[len(n) + 1:]); lst.append(ob)
        PARTS[n] = lst
    PROPS.clear()
    names = ["Sun", "SunDisk", "Cloud", "Dog", "Drill", "Card", "Clock10", "Clock5", "Cancel"] + [f"Cloud_drop{i}" for i in range(NDROPS)]
    for n in names: PROPS[n] = o[n]
    # world-drain list: every mesh / text in the Set and Props collections (not the cast, sun disk or rain)
    bpy.context.view_layer.update()
    SETOBJ.clear()
    for cn in ("Set", "Props"):
        for ob in bpy.data.collections[cn].all_objects:
            if ob.type not in ("MESH", "FONT") or not ob.data.materials or ob.name.startswith(("SunDisk", "Cloud")):
                continue
            ORIG[ob.name] = orig_mats(ob)
            p = ob.matrix_world.translation
            SETOBJ.append((ob, p.x, p.y, max(ob.dimensions.x, ob.dimensions.y) > 25))
    w = bpy.context.scene.world
    ramp = [n for n in w.node_tree.nodes if n.type == "VALTORGB"][0]
    PROPS["_ramp"] = ramp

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

def hang(ch, x, y=PGY, sway=0.0):
    """upside down from the monkey-bar rung by the knees: feet at the bar, head down, facing -y"""
    r = ch["root"]; s = BASE[ch["name"]]
    r.location = (x, y, BAR + 0.02); r.scale = (s,) * 3
    r.rotation_euler = (0, math.pi + math.radians(sway), 0); ch["target"] = None
    pose(ch, arms_out=(168, 168), legs=(-12, -12))

def cheat_to_camera(k=0.65):
    cp = bpy.context.scene.camera.location
    for ch in CH.values():
        if ch["root"].location.z < -10 or ch.get("target") is None or ch.get("seated"): continue
        r = ch["root"]; dc = cp - r.location
        ac = math.atan2(dc.x, -dc.y)
        dd = (r.rotation_euler[2] - ac + math.pi) % (2 * math.pi) - math.pi
        r.rotation_euler[2] = ac + dd * (1 - k)
        ch["neck"].rotation_euler[2] += dd * (1 - k) * -0.4

SWAPPED = set()
def hide_all():
    for ch in CH.values():
        ch["root"].location = (0, -500, -50); ch["root"].rotation_euler = (0, 0, 0); ch["seated"] = False; ch["target"] = None
        ch["grey"] = 0; ch["tint"] = None; ch["facecol"] = False; expr(ch, "smile"); pose(ch)
    for n, mats in ORIG.items():
        ob = bpy.data.objects[n]
        for i, m in enumerate(mats):
            if ob.data.materials[i] != m: ob.data.materials[i] = m
    SWAPPED.clear()
    for n, p in PROPS.items():
        if n in ("Dog", "Drill", "Card", "Clock10", "Clock5", "Cancel", "SunDisk", "Cloud") or n.startswith("Cloud_drop"):
            p.location = (0, -500, -60); p.rotation_euler = (0, 0, 0)
    for k in range(5):
        bpy.data.objects[f"Balloon{k}"].hide_render = False; bpy.data.objects[f"BalStr{k}"].hide_render = False
    global WORLD, SKY
    WORLD = None; SKY = ("day", 0.0)

def expr(ch, e):
    ch["e"] = e; B.set_expr(ch, e)

# ---------------- the drain ----------------
WORLD = None          # (cx, cy, radius, inverse, extra names greyed, names kept)
SKY = ("day", 0.0)    # (mode, greyness 0..1)
SKIES = dict(day=("#4a90e2", "#cfe8ff"), sunset=("#5a4fa0", "#ffa860"), rain=("#6c7686", "#b4bcc6"))
def lum(h):
    r, g, b = B.srgb(h); L = 0.2126 * r + 0.7152 * g + 0.0722 * b; return (L, L, L)

def swap(ob, mats):
    for i, m in enumerate(mats): ob.data.materials[i] = m
    SWAPPED.add(ob.name)

def drain_world(cx, cy, r, inverse=False, extra=(), keep=(), big_r=40.0):
    """grey everything within r of (cx, cy) (inverse: everything outside); ground-sized objects go when r >= big_r"""
    global WORLD
    WORLD = (cx, cy, r, inverse, tuple(extra), tuple(keep), big_r)

def apply_drain():
    if WORLD is not None:
        cx, cy, r, inv, extra, keep, big_r = WORLD
        for ob, x, y, big in SETOBJ:
            if ob.name.startswith(("Dog", "Drill", "Card", "Clock")) or (ob.name.startswith(keep) and keep): continue  # hero props keep their colour
            if ob.name.startswith("Cancel"): x, y = MX, MY + 2.5   # moving prop: its stored spot depends on the last frame
            inside = (r >= big_r) if big else (math.hypot(x - cx, y - cy) < r)
            g = inside != inv
            if not g and extra and ob.name.startswith(extra): g = True
            if g: swap(ob, [grey_twin(m) for m in ORIG[ob.name]])
    for ch in CH.values():
        n = ch["name"]
        if ch.get("tint"):
            tm = tint_mat(ch["tint"])
            for ob in PARTS[n]:
                swap(ob, [m if m.name.startswith("Outline") else tm for m in ORIG[ob.name]])  # tinting the outline shell hid the face
            ch["face"].data.materials[0] = B.face_mat(ch.get("e", "neutral"), ch["tint"]); continue
        lv = ch.get("grey", 0)
        if lv <= 0: continue
        for ob in PARTS[n]:
            if ch.get("facecol") and ob.name == f"{n}_head": continue  # pink cheeks come back first
            if LVL[ob.name] <= lv: swap(ob, [grey_twin(m) for m in ORIG[ob.name]])
        if lv >= 5 and not ch.get("facecol"):
            ch["face"].data.materials[0] = B.face_mat(ch.get("e", "neutral"), GREY_SKIN)
    # sky + sun light
    mode, gk = SKY
    top, hor = SKIES[mode]
    ramp = PROPS["_ramp"]
    for el, hx in ((ramp.color_ramp.elements[0], hor), (ramp.color_ramp.elements[1], top)):
        c = Vector(B.srgb(hx)); gl = Vector(lum(hx)); v = c.lerp(gl, gk)
        el.color = (v.x, v.y, v.z, 1)
    sun = PROPS["Sun"]
    if mode == "sunset":
        sun.rotation_euler = (math.radians(90 - 12), 0, math.radians(200)); sun.data.color = B.srgb("#ffc08a"); sun.data.energy = 2.4
    elif mode == "rain":
        sun.rotation_euler = (math.radians(90 - 48), 0, math.radians(30)); sun.data.color = B.srgb("#dfe6f0"); sun.data.energy = 1.2
    else:
        sun.rotation_euler = (math.radians(90 - 48), 0, math.radians(30)); sun.data.color = B.srgb("#fff4e2"); sun.data.energy = 2.9
    if gk > 0.5: sun.data.color = (1, 1, 1)

def sun_disk(elev, az_off=0.0, dist=55.0, size=1.0):
    """put the setting sun in frame: along the camera's horizontal look direction, elev degrees above the lens"""
    bpy.context.view_layer.update()   # or the camera matrix is one frame old
    c = bpy.context.scene.camera
    d = c.matrix_world.to_3x3() @ Vector((0, 0, -1)); d.z = 0; d.normalize()
    d = Vector((d.x * math.cos(az_off) - d.y * math.sin(az_off), d.x * math.sin(az_off) + d.y * math.cos(az_off), 0))
    p = c.location + d * dist; p.z = c.location.z + dist * math.tan(math.radians(elev))
    o = PROPS["SunDisk"]; o.location = p; o.scale = (size,) * 3

def rain(t, cx, cy, top=5.5, w=7.0, d=5.0):
    PROPS["Cloud"].location = (cx, cy + 1.0, top + 0.6); PROPS["Cloud"].scale = (4.0, 3.0, 2.0)
    for i in range(NDROPS):
        x = cx + (rnd(i, 1) - 0.5) * w; y = cy + (rnd(i, 2) - 0.5) * d
        u = (t * 1.3 + rnd(i, 3)) % 1.0
        PROPS[f"Cloud_drop{i}"].location = (x, y, top - u * top)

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

# ---------------- Mia's grey level over time ----------------
def mia_level(t):
    if t >= W["dress2"]: return 0
    if t >= W["hair2"]: return 3
    lv = 0
    for ts, l in ((W["shoes"], 1), (W["dress"], 3), (W["arms"] + 0.25, 4), (W["hair"], 5)):
        if t >= ts: lv = l
    return lv
def mia(t, Mi):
    Mi["grey"] = mia_level(t); Mi["facecol"] = t >= W["pink2"]

def yard_grey(t):
    """after 'the whole backyard went grey' everything near the party stays grey until the colour floods back"""
    if t >= W["balloons"] - 0.1:
        u = (t - (W["balloons"] - 0.1)) / 1.0
        drain_world(PGX, PGY, 2 + 60 * sm(u), inverse=True)
    elif t >= W["backyard"] - 0.25:
        u = (t - (W["backyard"] - 0.25)) / 0.8
        drain_world(MX, MY, 1 + 45 * sm(u))
    elif t >= W["swoosh2"] + 0.05:
        drain_world(MX + 0.9, MY + 1.35, 0.9, extra=("Balloon", "BalStr"))
    elif t >= W["cake"] - 0.15:
        drain_world(MX + 0.9, MY + 1.35, 0.9)
def yard_sky(t):
    global SKY
    if t >= W["sky2"]: SKY = ("sunset", 1 - sm((t - W["sky2"]) / 0.6))
    elif t >= W["backyard"]: SKY = ("sunset", sm((t - W["backyard"]) / 0.6))
    elif t >= W["rained"] - 0.4: SKY = ("rain", 0.0)
    else: SKY = ("day", 0.0)
def balloons(t):
    for k, ts in ((1, W["pop1"]), (3, W["pop2"]), (0, W["pop3"]), (2, W["pop3"] + 0.12), (4, W["pop3"] + 0.2)):
        if W["pop1"] <= t < W["sky2"] + 99 and t >= ts:
            bpy.data.objects[f"Balloon{k}"].hide_render = True; bpy.data.objects[f"BalStr{k}"].hide_render = True

# ---------------- frame state ----------------
def state(f):
    _state(f)
    cheat_to_camera()
    apply_drain()

def _state(f):
    global SKY
    t = f / FPS
    n, t0 = shot_of(t)
    hide_all()
    L, Mi, Mo, D, P = CH["leo"], CH["mia"], CH["mom"], CH["dad"], CH["pick"]
    K = CH["kid"]
    if 22 <= n <= 52:
        yard_grey(t); yard_sky(t); balloons(t); mia(t, Mi)
    if n == 1:    # In this town, every time you frown... (a kid on the street, colourful)
        place(K, 0.0, 12.0, face=(0, 8, 1)); idle(K, t); expr(K, "happy" if t < W["frown"] - 0.1 else "sad")
        for i, (x, y) in enumerate(((-2.4, 9.6), (2.5, 9.8))):
            ch = CH[f"f{i}"]; place(ch, x, y, face=(0, 12, 1.2)); idle(ch, t, i); expr(ch, "happy")
        cam((0.4, 6.4, 1.6), (0.0, 12.0, 1.0), 26, t, t0, 0.06)
    elif n == 2:  # ...the colour drains away (ring spreads from the kid)
        place(K, 0.0, 12.0, face=(0, 8, 1)); pose(K, head=(8, 0)); expr(K, "sad"); K["grey"] = 5 if t > 1.95 else 0
        for i, (x, y) in enumerate(((-2.4, 9.6), (2.5, 9.8))):
            ch = CH[f"f{i}"]; place(ch, x, y, face=(0, 12, 1.2)); pose(ch, arms_out=(30, 30)); expr(ch, "shock")
            ch["grey"] = 5 if t > 2.3 else 0
        drain_world(0.0, 12.0, max(0.1, 20 * sm((t - 1.9) / 1.1)), big_r=8.0)
        cam((0.0, 4.6, 5.0), (0.0, 12.5, 0.6), 22, t, t0, 0.04)
    elif n == 3:  # You see, you frown, and everything around you goes grey (Leo demonstrates)
        place(L, -1.0, 9.0, face=(-1.0, 5.0, 1.0)); idle(L, t)
        expr(L, "neutral" if t < W["frown2"] + 0.2 else "sad")
        if t > W["frown2"] + 0.35:
            drain_world(-1.0, 9.0, 0.5 + 9 * sm((t - W["frown2"] - 0.35) / 1.4), big_r=99.0)
        cam_head(L, 1.4, 10, 30, t, t0, 0.06, lz=-0.15)
    elif n == 4:  # The grass. (low over the grass, the grey line sweeping past)
        place(L, -1.0, 9.0, face=(-1.0, 5.0, 1.0)); pose(L, head=(8, 0)); expr(L, "sad")
        drain_world(-1.0, 9.0, 3.5 + 8 * sm((t - 5.3) / 0.8), big_r=6.0)
        cam((0.6, 17.6, 0.9), (-4.0, 20.0, 0.35), 24, t, t0, 0.05)
    elif n == 5:  # The houses.
        place(L, -1.0, 9.0, face=(-1.0, 5.0, 1.0)); pose(L, head=(8, 0)); expr(L, "sad")
        drain_world(-1.0, 9.0, 11 + 22 * sm((t - 6.15) / 0.6), big_r=6.0)
        cam((4.0, 9.5, 1.4), (-3.0, 23.0, 3.0), 18, t, t0, 0.03)
    elif n == 6:  # The sky.
        drain_world(-1.0, 9.0, 60, big_r=6.0)
        SKY = ("day", sm((t - W["sky"]) / 0.35))
        cam((0.0, 9.0, 1.4), (0.0, 25.0, 9.0), 18, t, t0, 0.03)
    elif n == 7:  # if you're still grey when the sun goes down...
        SKY = ("sunset", 0.0)
        G = CH["f3"]; place(G, 0.5, 13.0, face=(0.5, 8, 1)); idle(G, t); expr(G, "sad"); G["grey"] = 5
        cam((0.9, 7.0, 1.2), (0.6, 14.0, 1.6), 22, t, t0, 0.04)
        sun_disk(5.0 - 3.0 * sm((t - 7.5) / 2.0), 0.18)
    elif n == 8:  # you stay grey. Forever.
        SKY = ("sunset", 0.0)
        G = CH["f3"]; place(G, 0.5, 13.0, face=(0.5, 8, 1)); pose(G, arms_out=(10, 10), head=(10, 0)); expr(G, "sad"); G["grey"] = 5
        cam_head(G, 1.6, -12, 30, t, t0, 0.08, lz=-0.15)
    elif n == 9:  # So nobody here frowns. Ever. (big smiles walking past the law sign)
        for i, (x0, y, sp) in enumerate(((0.6, 14.6, 0.9), (4.6, 13.8, -0.9), (2.0, 12.6, 0.7))):
            ch = CH[f"f{i}"]; x = x0 + sp * (t - t0)
            place(ch, x, y, face=(x + sp * 3, y, 1.3)); walk(ch, t, 0.9, 22); expr(ch, "grin")
        cam((2.4, 8.0, 2.0), (2.6, 16.5, 2.0), 24, t, t0, 0.05)
    elif n == 10:  # TOWN LAW: NO FROWNING
        cam((3.1, 12.9, 2.45), (3.2, 16.5, 2.55), 30, t, t0, 0.1)
    elif n == 11:  # the dentist tells jokes the whole time
        Dn, Pt = CH["dent"], CH["pat"]
        sit(Pt, DENT, 0.95, rz=0.0, seat=0.6); pose(Pt, head=(-14, 0)); legs_sit(Pt); expr(Pt, "grin")
        place(Dn, DENT + 0.85, 0.7, face=(DENT, 1.0, 1.0)); talk(Dn, t, 1.0); expr(Dn, "grin")
        cam((DENT - 0.6, -2.4, 1.7), (DENT + 0.3, 1.0, 1.2), 24, t, t0, 0.05)
    elif n == 12:  # even during the drilling
        Dn, Pt = CH["dent"], CH["pat"]
        sit(Pt, DENT, 0.95, rz=0.0, seat=0.6); legs_sit(Pt)
        b = math.sin(t * 18) * 6; pose(Pt, head=(-18 + b, 0)); legs_sit(Pt); expr(Pt, "grin" if t < W["drilling"] else "shock")
        place(Dn, DENT + 0.75, 0.6, face=(DENT, 1.0, 1.0)); pose(Dn, arms=(10, 70), arms_out=(4, -10), head=(10, 0)); expr(Dn, "grin")
        hold("Drill", Dn, "R", (0, 0, 0.1)); PROPS["Drill"].rotation_euler = (0, math.radians(-60), 0)
        h = hc(Pt)
        cam((h.x - 0.9, h.y - 1.3, h.z + 0.2), (h.x + 0.3, h.y, h.z - 0.1), 28, t, t0, 0.06)
    elif n == 13:  # report cards only have smiley faces
        c = PROPS["Card"]; c.location = (CLASS - 2.4, 1.85, 1.2); c.rotation_euler = (math.radians(-12), 0, 0)
        cam((CLASS - 2.35, 0.9, 1.35), (CLASS - 2.4, 1.85, 1.18), 30, t, t0, 0.1)
    elif n == 14:  # even the Fs (a kid holds up his card, beaming)
        place(K, CLASS - 0.4, 0.0, face=(CLASS - 0.4, -3, 1.2)); pose(K, arms=(62, 62), arms_out=(-12, -12)); expr(K, "grin")
        bpy.context.view_layer.update()
        h = (hand(K, "L") + hand(K, "R")) / 2
        PROPS["Card"].location = h + Vector((0, -0.08, -0.1)); K["target"] = None
        cam((CLASS - 0.3, -2.4, 1.25), (CLASS - 0.4, 0.0, 1.05), 28, t, t0, 0.06)
    elif n == 15:  # Mr. Pickett frowned at a parking ticket once
        place(P, CARX + 0.3, CARY - 1.8, face=(CARX + 0.25, CARY - 0.84, 1.2)); pose(P, arms=(60, 0), arms_out=(0, 6), head=(6, 0))
        expr(P, "neutral" if t < W["frowned"] else "angry")
        if t > 20.95:
            u = (t - 20.95) / 0.6; drain_world(CARX + 0.3, CARY - 1.8, 0.1 + 3.5 * sm(u), big_r=99.0); P["grey"] = 5 if u > 0.1 else 0
        cam((CARX + 2.4, CARY - 4.4, 1.7), (CARX + 0.0, CARY - 1.2, 1.3), 26, t, t0, 0.05)
    elif n == 16:  # now he's grey, his car is grey
        place(P, CARX + 0.3, CARY - 1.8, face=(CARX + 1.0, 5, 1.2)); pose(P, arms_out=(10, 10), head=(8, 0)); expr(P, "sad"); P["grey"] = 5
        drain_world(CARX + 0.3, CARY - 1.8, 4.0, big_r=99.0)
        cam((CARX + 3.4, CARY - 6.4, 2.0), (CARX + 0.4, CARY - 0.6, 1.1), 24, t, t0, 0.05)
    elif n == 17:  # ...and so is his cat
        drain_world(CARX + 0.3, CARY - 1.8, 4.0, big_r=99.0)
        cam((CARX + 2.3, CARY - 3.2, 0.5), (CARX + 2.6, CARY - 1.4, 0.32), 30, t, t0, 0.1)
    elif n == 18:  # But my little sister Mia?
        place(Mi, 1.0, 9.2, face=(1.0, 5, 1)); sulk(Mi, t, 0, "angry")
        cam_head(Mi, 1.1, 8, 30, t, t0, 0.06, lz=-0.1)
    elif n == 19:  # Mia is the grumpiest kid in town (Leo grinning, Mia sulking)
        place(Mi, 1.0, 9.2, face=(1.0, 5, 1)); sulk(Mi, t, 0, "angry")
        place(L, -0.2, 9.4, face=(1.0, 9.2, 1)); idle(L, t); expr(L, "grin")
        for i, (x0, sp) in enumerate(((-5.0, 1.0), (6.0, -1.0))):
            ch = CH[f"f{i + 3}"]; x = x0 + sp * (t - t0); place(ch, x, 13.4, face=(x + sp, 13.4, 1.3)); walk(ch, t, 0.9, 22); expr(ch, "grin")
        cam((0.6, 4.6, 1.5), (0.4, 10.0, 0.9), 24, t, t0, 0.05)
    elif n == 20:  # when she was a baby, I pulled funny faces for hours
        Ms, Ls = CH["mias"], CH["leos"]
        place(Ms, BED + 1.0, 1.75, 0.6, face=(BED + 0.4, -1, 0.8)); pose(Ms, arms=(70, 70)); expr(Ms, "happy")
        place(Ls, BED + 0.25, 0.85, face=(BED + 1.0, 1.75, 0.8)); funny(Ls, t)
        cam((BED - 0.4, -1.8, 1.4), (BED + 0.7, 1.4, 0.75), 26, t, t0, 0.05)
    elif n == 21:  # ...just to keep her pink
        Ms = CH["mias"]
        place(Ms, BED + 1.0, 1.75, 0.6, face=(BED + 1.0, -1, 0.8)); b = math.sin(t * 15) * 6
        pose(Ms, arms_out=(120 + b, 120 - b), head=(-8 + b, 0)); expr(Ms, "grin")
        cam_head(Ms, 0.85, 6, 32, t, t0, 0.06, lz=-0.08)
    elif n == 22:  # on her sixth birthday...
        place(Mi, MX, MY, face=(MX, 3, 1)); cheer(Mi, t, 0, "grin")
        place(L, MX + 1.1, MY - 0.4, face=(MX, MY, 1)); idle(L, t); expr(L, "happy")
        place(Mo, MX - 1.4, MY + 0.3, face=(MX, MY, 1)); idle(Mo, t, 2); expr(Mo, "happy")
        cam((MX + 0.4, MY - 6.0, 2.0), (MX, MY + 1.0, 1.6), 22, t, t0, 0.05)
    elif n == 23:  # ...it rained.
        rain(t, MX, MY, 5.5, 8, 5)
        place(Mi, MX, MY, face=(MX, 3, 1)); pose(Mi, arms_out=(30, 30), head=(-12, 0)); expr(Mi, "shock")
        place(L, MX + 1.1, MY - 0.4, face=(MX, MY, 1)); pose(L, arms=(150, 150), arms_out=(-30, -30)); expr(L, "worried")
        cam((MX + 0.4, MY - 6.0, 2.2), (MX, MY + 1.0, 2.0), 22, t, t0, 0.05)
    elif n == 24:  # the party got cancelled
        rain(t, MX, MY, 5.5, 8, 5)
        PROPS["Cancel"].location = (MX, MY + 2.5, 3.0 + 1.5 * (1 - sm((t - 34.4) / 0.3)) if t > 34.4 else 9.0)
        place(D, MX + 1.6, MY + 0.2, face=(MX, 3, 1)); pose(D, arms_out=(20, 20)); expr(D, "worried")
        cam((MX + 0.2, MY - 4.4, 2.4), (MX, MY + 2.5, 2.9), 22, t, t0, 0.05)
    elif n == 25:  # bottom lip went out, eyebrows went down
        rain(t, MX, MY, 5.5, 8, 5)
        PROPS["Cancel"].location = (MX, MY + 2.5, 3.0)
        place(Mi, MX, MY, face=(MX, 3, 1)); sulk(Mi, t, 0, "sad" if t < W["eyebrows"] else "angry")
        cam_head(Mi, 1.0, 0, 32, t, t0, 0.08, lz=-0.1)
    elif n == 26:  # Uh oh.
        rain(t, MX, MY, 5.5, 8, 5)
        place(L, MX + 1.1, MY - 0.4, face=(MX, MY, 1)); pose(L, arms_out=(15, 15)); expr(L, "worried")
        cam_head(L, 1.0, -15, 32, t, t0, 0.06)
    elif n == 27:  # swoosh. the cake went grey
        PROPS["Cancel"].location = (MX, MY + 2.5, 3.0)
        place(Mi, MX, MY, face=(MX, 3, 1)); sulk(Mi, t, 0, "angry")
        cam((MX + 1.3, MY - 0.4, 1.35), (MX + 0.9, MY + 1.35, 1.05), 28, t, t0, 0.08)
    elif n == 28:  # swoosh. the balloons. pop, pop, pop. grey.
        PROPS["Cancel"].location = (MX, MY + 2.5, 3.0)
        cam((MX - 0.2, MY - 3.0, 2.2), (MX, MY + 2.5, 3.6), 24, t, t0, 0.04)
    elif n == 29:  # the whole backyard went grey (wide)
        PROPS["Cancel"].location = (MX, MY + 2.5, 3.0)
        place(Mi, MX, MY, face=(MX, 3, 1)); sulk(Mi, t, 0, "angry")
        place(L, MX + 1.1, MY - 0.4, face=(MX, MY, 1)); pose(L, arms_out=(30, 30)); expr(L, "shock")
        cam((MX + 0.5, MY - 9.0, 4.0), (MX, MY + 2.0, 1.2), 20, t, t0, 0.04)
    elif n == 30:  # then Mia's shoes. then her dress.
        PROPS["Cancel"].location = (MX, MY + 2.5, 3.0)
        place(Mi, MX, MY, face=(MX, 3, 1)); sulk(Mi, t, 0, "angry")
        z = 0.15 if t < W["dress"] - 0.15 else 0.55
        cam((MX + 0.3, MY - 1.8, z + 0.25), (MX, MY, z), 28, t, t0, 0.06)
    elif n == 31:  # the sun was already going down
        PROPS["Cancel"].location = (MX, MY + 2.5, 3.0)
        place(Mi, MX, MY, face=(MX, 3, 1)); sulk(Mi, t, 0, "angry")
        cam((MX - 2.5, MY - 3.5, 1.2), (MX + 4.0, MY + 12.0, 3.0), 20, t, t0, 0.03)
        sun_disk(24.0 - 4.0 * sm((t - t0) / 2), -0.12)
    elif n == 32:  # I pulled my funniest face. Nothing.
        place(L, MX + 0.7, MY - 1.0, face=(MX, MY, 1)); funny(L, t)
        if t > W["nothing1"]: pose(L, arms_out=(10, 10), head=(8, 0)); expr(L, "worried")
        place(Mi, MX, MY, face=(MX + 0.7, MY - 1.0, 1)); sulk(Mi, t, 0, "angry")
        cam((MX + 0.9, MY - 3.6, 1.2), (MX + 0.35, MY - 0.4, 0.9), 26, t, t0, 0.05)
    elif n == 33:  # I told her my best joke. Nothing.
        place(L, MX + 0.7, MY - 1.0, face=(MX, MY, 1)); talk(L, t, 1.2); expr(L, "grin" if t < W["nothing2"] else "worried")
        place(Mi, MX, MY, face=(MX + 0.7, MY - 1.0, 1)); sulk(Mi, t, 0, "angry")
        cam_head(Mi, 1.2, -25, 30, t, t0, 0.06, lz=-0.1)
    elif n == 34:  # Mom tried. Dad tried.
        place(Mi, MX, MY, face=(MX, 3, 1)); sulk(Mi, t, 0, "angry")
        place(Mo, MX - 1.2, MY - 0.9, face=(MX, MY, 1)); dance(Mo, t, 1) if t > W["mom"] else idle(Mo, t)
        place(D, MX + 1.2, MY - 0.9, face=(MX, MY, 1)); dance(D, t, 3) if t > W["dad"] else idle(D, t)
        cam((MX + 0.2, MY - 5.0, 1.6), (MX, MY - 0.3, 1.1), 24, t, t0, 0.05)
    elif n == 35:  # even the dog tried
        place(Mi, MX, MY, face=(MX, 3, 1)); sulk(Mi, t, 0, "angry")
        dg = PROPS["Dog"]; hop = abs(math.sin(t * 9)) * 0.35
        dg.location = (MX + 0.5, MY - 0.8, hop); dg.rotation_euler = (math.radians(-20 * math.sin(t * 9)), 0, math.radians(200))
        cam((MX + 1.4, MY - 2.6, 0.8), (MX + 0.3, MY - 0.4, 0.55), 26, t, t0, 0.06)
    elif n == 36:  # her arms went grey. her hair went grey.
        place(Mi, MX, MY, face=(MX, 3, 1)); sulk(Mi, t, 0, "sad")
        cam_head(Mi, 1.5 if t < W["hair"] - 0.1 else 0.95, 5, 30, t, t0, 0.06, lz=-0.25 if t < W["hair"] - 0.1 else -0.1)
    elif n == 37:  # ten minutes until sunset
        c = PROPS["Clock10"]; c.location = (MX + 2.4, MY - 1.2, 1.6); c.rotation_euler = (0, 0, math.radians(-10))
        cam((MX + 1.6, MY - 4.0, 1.5), (MX + 2.6, MY + 4.0, 2.4), 24, t, t0, 0.04)
        sun_disk(19.0, 0.12)
    elif n == 38:  # Mia looked at me. "I can't stop," she whispered. "I'm too sad."
        place(Mi, MX, MY, face=(MX + 0.8, MY - 1.2, 1)); pose(Mi, arms_out=(8, 8), head=(6, 0)); expr(Mi, "sad")
        place(L, MX + 0.8, MY - 1.2, face=(MX, MY, 1)); idle(L, t); expr(L, "sad")
        if t < W["whispered"] - 0.1: cam_head(Mi, 0.95, -20, 32, t, t0, 0.06, lz=-0.1)
        else: cam((MX - 1.1, MY - 2.7, 1.25), (MX + 0.3, MY - 0.5, 0.95), 26, t, t0, 0.05)
    elif n == 39:  # five minutes
        c = PROPS["Clock5"]; c.location = (MX + 2.4, MY - 1.2, 1.6); c.rotation_euler = (0, 0, math.radians(-10))
        cam((MX + 2.2, MY - 4.1, 1.55), (MX + 2.5, MY + 4.0, 2.0), 26, t, t0, 0.08)
        sun_disk(16.5, 0.12)
    elif n == 40:  # then I read the town law sign one more time
        place(L, LAWX + 0.4, LAWY - 1.4, face=(LAWX, LAWY, 1.8)); pose(L, head=(-12, 0)); expr(L, "worried")
        cam((LAWX + 1.8, LAWY - 3.2, 1.4), (LAWX + 0.2, LAWY - 0.4, 1.5), 26, t, t0, 0.05)
    elif n == 41:  # "A frown is a mouth that curves down."
        cam((LAWX + 0.1, LAWY - 3.0, 1.8), (LAWX, LAWY, 1.85), 30, t, t0, 0.1)
    elif n == 42:  # down. (Mia's frown, close)
        place(Mi, MX, MY, face=(MX, 3, 1)); pose(Mi, head=(8, 0)); expr(Mi, "sad")
        cam_head(Mi, 0.7, 0, 34, t, t0, 0.08, lz=-0.08)
    elif n == 43:  # But what if down was up?
        place(L, LAWX + 0.4, LAWY - 1.4, face=(LAWX + 0.4, 5, 1.8)); idle(L, t); expr(L, "shock" if t < W["up"] else "grin")
        cam_head(L, 1.0, 5, 32, t, t0, 0.1)
    elif n == 44:  # I grabbed Mia and ran to the playground (side tracking shot)
        u = (t - t0) / 1.9; x = MX + 1.0 + (PGX - 2.0 - MX - 1.0) * u
        place(L, x, MY - 1.2, face=(x + 3, MY - 1.2, 1.0)); walk(L, t, 1.6, 34); pose(L, arms=(80, 80), legs=(34 * math.sin(t * 12.8), -34 * math.sin(t * 12.8))); expr(L, "grin")
        L["target"] = None
        r = Mi["root"]; r.location = (x + 0.32, MY - 1.45, 0.92); r.scale = (BASE["Mia"],) * 3
        r.rotation_euler = (0, math.radians(-80), 0); expr(Mi, "sad"); Mi["target"] = None
        cam((x + 0.6, MY - 6.0, 1.3), (x + 0.3, MY - 1.2, 0.9), 26, t, t0, 0.0)
    elif n == 45:  # ...and hung her from the monkey bars
        if t < W["hung"]:
            r = Mi["root"]; r.location = (PGX + 0.1, PGY - 0.1, 1.4); r.scale = (BASE["Mia"],) * 3; r.rotation_euler = (0, math.radians(-90), 0)
            expr(Mi, "sad")
        else:
            hang(Mi, PGX, sway=4 * math.sin(t * 3)); expr(Mi, "sad")
        place(L, PGX + 0.8, PGY - 0.9, face=(PGX, PGY, 1.6)); pose(L, arms_out=(120, 120)); expr(L, "grin")
        cam((PGX + 0.6, PGY - 6.5, 1.8), (PGX + 0.2, PGY, 1.5), 22, t, t0, 0.05)
    elif n == 46:  # By her knees. Upside down.
        hang(Mi, PGX, sway=5 * math.sin(t * 3)); expr(Mi, "sad")
        place(L, PGX + 0.9, PGY - 0.9, face=(PGX, PGY, 1.6)); idle(L, t); expr(L, "worried")
        if t < W["upside"] - 0.1: cam((PGX + 0.8, PGY - 1.9, 2.4), (PGX, PGY, 2.15), 28, t, t0, 0.06)
        else: cam((PGX + 1.2, PGY - 3.2, 1.6), (PGX, PGY, 1.7), 26, t, t0, 0.05)
    elif n == 47:  # Her frown... was a smile. (upside-down close-up)
        hang(Mi, PGX, sway=3 * math.sin(t * 3)); expr(Mi, "sad")
        h = hc(Mi)
        cam((h.x + 0.05, h.y - 0.85, h.z + 0.05), (h.x, h.y, h.z + 0.08), 32, t, t0, 0.12)
    elif n == 48:  # Swoosh! Pink came back to her cheeks.
        hang(Mi, PGX, sway=3 * math.sin(t * 3)); expr(Mi, "sad")
        h = hc(Mi)
        cam((h.x - 0.1, h.y - 0.75, h.z + 0.05), (h.x, h.y, h.z + 0.08), 32, t, t0, 0.06)
    elif n == 49:  # her hair, her dress, the balloons, the sky
        hang(Mi, PGX, sway=4 * math.sin(t * 3)); expr(Mi, "sad")
        place(L, PGX + 0.9, PGY - 0.9, face=(PGX, PGY, 1.6)); idle(L, t); expr(L, "grin")
        if t < W["balloons"] - 0.15: cam((PGX + 0.7, PGY - 2.6, 1.7), (PGX, PGY, 1.7), 26, t, t0, 0.05)
        else: cam((PGX + 3.5, PGY - 9.5, 2.6), (PGX - 3.0, PGY + 2.0, 2.6), 18, t, t0, 0.03)
    elif n == 50:  # Mia started giggling. Upside down.
        hang(Mi, PGX, sway=7 * math.sin(t * 9)); expr(Mi, "sad")
        b = math.sin(t * 16); Mi["neck"].rotation_euler[0] += math.radians(6 * b)
        h = hc(Mi)
        cam((h.x + 0.3, h.y - 1.0, h.z + 0.1), (h.x, h.y, h.z + 0.1), 30, t, t0, 0.06)
    elif n == 51:  # then for real (upright, laughing with me)
        place(Mi, PGX - 0.4, PGY - 1.2, face=(PGX + 0.5, PGY - 1.3, 1)); laugh(Mi, t, 0, "grin")
        place(L, PGX + 0.5, PGY - 1.3, face=(PGX - 0.4, PGY - 1.2, 1)); laugh(L, t, 2, "grin", 0.6)
        cam((PGX + 0.1, PGY - 4.4, 1.3), (PGX, PGY - 1.2, 0.85), 26, t, t0, 0.06)
    elif n == 52:  # the sun went down, and she was the most colourful kid in town
        place(Mi, PGX - 0.4, PGY - 1.2, face=(PGX - 0.4, -4, 1)); cheer(Mi, t, 0, "grin")
        place(L, PGX + 0.5, PGY - 1.3, face=(PGX + 0.5, -4, 1)); idle(L, t); expr(L, "happy")
        cam((PGX + 0.3, PGY - 6.0, 0.7), (PGX, PGY - 1.0, 1.3), 22, t, t0, 0.04)
        sun_disk(1.0 - 2.5 * sm((t - t0) / 2.4), -0.25, size=1.2)
    elif n == 53:  # now, whenever anybody in this town has a bad day... (a grumpy man on the street)
        G = CH["f4"]; place(G, 0.6, 12.4, face=(0.6, 8, 1)); sulk(G, t, 0, "angry")
        place(L, -0.6, 11.6, face=(0.6, 12.4, 1)); idle(L, t); expr(L, "grin")
        place(Mi, -1.2, 11.2, face=(0.6, 12.4, 1)); idle(Mi, t, 2); expr(Mi, "grin")
        cam((0.2, 6.2, 1.6), (0.0, 12.0, 1.0), 24, t, t0, 0.05)
    elif n == 54:  # ...we just flip them over (townsfolk hanging from the monkey bars, smiling upside down)
        for i, (k, dx) in enumerate((("f4", -1.2), ("f0", 0.0), ("f2", 1.2))):
            hang(CH[k], PGX + dx, sway=5 * math.sin(t * 3 + i)); expr(CH[k], "sad")
        place(Mi, PGX - 2.4, PGY - 1.0, face=(PGX, PGY, 1)); cheer(Mi, t, 1, "grin")
        cam((PGX + 0.3, PGY - 6.8, 1.3), (PGX, PGY, 1.25), 22, t, t0, 0.05)
    elif n == 55:  # Even Mr. Pickett. He's purple now.
        hang(P, PGX, sway=4 * math.sin(t * 3)); expr(P, "sad")
        if t >= W["purple"] - 0.05: P["tint"] = PURPLE
        else: P["grey"] = 5
        h = hc(P)
        cam((h.x + 0.4, h.y - 1.6, h.z + 0.3), (h.x, h.y, h.z + 0.35), 28, t, t0, 0.08)
