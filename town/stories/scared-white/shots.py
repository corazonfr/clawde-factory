# "In This Town, Getting Scared Turns Your Hair White" - first short with the Roblox cast (hero = the user's avatar).
# Run inside Blender (via town/tools/bl.py): build() once, then state(f) before each frame render. 24 fps.
import sys, math, importlib, os
sys.path.insert(0, r"D:/clawde-factory/town/engine")
importlib.invalidate_caches()
import blocky as B, sets as S, roblox_cast as RC
importlib.reload(B); importlib.reload(S); importlib.reload(RC)
import bpy, bmesh
from mathutils import Vector

FPS = 24
END = 55.6
TOTAL = round(END * FPS)
MARKER = "Hero_torso"
CAST_DIR = r"D:/clawde-factory/town/assets/roblox/cast"

# word cues (s), from voice/words.json
W = dict(whiter=2.70, white=3.80, freeze=4.22, statue=5.04, see=6.10, fear=7.16, nobody=8.12, haunted=9.90, boo=12.00,
         arrested=12.94, grandpa=13.62, white2=15.00, ornament=16.68, still=17.90, green=18.18, never=19.08,
         birthday=21.80, everyone=22.22, bully=23.66, kicked=23.96, door=24.56, threw=25.02, cake=26.78, screamed=27.58,
         pigtails=28.38, gray=29.08, mom=29.74, dad=30.76, turning=31.86, fast=32.38, five_s=33.50, stone=35.38,
         five=36.04, four=36.63, remembered=37.92, laughing=39.92, grabbed=40.66, worm=42.14, three=42.76, two=43.16,
         snorted=44.06, grandpa3=43.74, giggled=45.04, cracking=46.40, back=47.82, strand=48.96, dancing=50.08,
         bully2=51.88, laughed=52.56, hard=53.00, turned=53.96, green2=54.22)

SHOTS = [0.0, 3.0, 4.82, 6.0, 7.98, 9.70, 11.60, 13.51, 15.49, 17.35, 20.77, 23.08, 25.02, 27.20, 29.38, 31.39, 33.03,
         36.04, 37.40, 40.41, 42.76, 44.64, 45.60, 47.18, 49.58, 51.62, 53.66]

def sm(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)

def ramp(t, a, b, v0, v1):
    return v0 + (v1 - v0) * sm((t - a) / max(1e-6, b - a))

# ---------------- props ----------------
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

def spider(name="Spider"):
    """a giant hairy cartoon spider, ~0.4 m across; faces local -y. Legs are pivots: SP_legs list"""
    c = B.col("Props")
    root = B.empty(name, (0, -500, -60), coll=c)
    fur = B.mat("spiderFur", "#1c1820", 0.95)
    body = B.empty(f"{name}_bodyPiv", (0, 0, 0.09), parent=root, coll=c)
    B.block(f"{name}_abdomen", (0.2, 0.24, 0.16), (0, 0.1, 0.03), 0.08, fur, body, c, segs=4)
    B.block(f"{name}_head", (0.13, 0.12, 0.1), (0, -0.08, 0.0), 0.05, fur, body, c, segs=4)
    B.block(f"{name}_mark", (0.08, 0.1, 0.02), (0, 0.1, 0.11), 0.01, B.mat("spiderMark", "#d4302c", 0.5), body, c)
    for sx in (-1, 1):
        B.block(f"{name}_eye{sx}", (0.04, 0.02, 0.045), (sx * 0.03, -0.14, 0.02), 0.015, B.mat("eyeWhite", "#ffffff", 0.2), body, c)
        B.block(f"{name}_pupil{sx}", (0.02, 0.01, 0.025), (sx * 0.03, -0.152, 0.015), 0.008, B.mat("eyeInk", "#111111", 0.2), body, c)
    legs = []
    for side in (-1, 1):
        for k in range(4):
            p = B.empty(f"{name}_leg{side}{k}", (side * 0.06, -0.06 + k * 0.05, 0.0), parent=body, coll=c)
            p.rotation_euler[2] = side * math.radians(-50 + k * 33)
            B.block(f"{name}_thigh{side}{k}", (0.17, 0.025, 0.025), (side * 0.085, 0, 0.04), 0.01, fur, p, c).rotation_euler[1] = side * math.radians(-30)
            B.block(f"{name}_shin{side}{k}", (0.025, 0.025, 0.15), (side * 0.17, 0, 0.0), 0.01, fur, p, c)
            legs.append(p)
    root["legs"] = [l.name for l in legs]
    return root

def gnome(name, x, y, rot=0.0, coll=None):
    c = coll or B.col("Set")
    r = B.empty(name, (x, y, 0), coll=c); r.rotation_euler[2] = rot
    B.block(f"{name}_body", (0.18, 0.16, 0.22), (0, 0, 0.11), 0.05, B.mat("gnomeBlue", "#3f6fb5", 0.5), r, c)
    B.block(f"{name}_face", (0.12, 0.1, 0.09), (0, -0.02, 0.27), 0.04, B.mat("gnomeSkin", "#f3c9a3", 0.5), r, c)
    B.block(f"{name}_beard", (0.14, 0.06, 0.12), (0, -0.07, 0.21), 0.04, B.mat("gnomeBeard", "#f4f4f4", 0.6), r, c)
    me = bpy.data.meshes.new(f"{name}_hatM"); bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=16, radius1=0.08, radius2=0.0, depth=0.22); bm.to_mesh(me); bm.free()
    h = bpy.data.objects.new(f"{name}_hat", me); c.objects.link(h); h.parent = r; h.location = (0, 0, 0.42)
    h.data.materials.append(B.mat("gnomeRed", "#d4302c", 0.5))
    return r

def cake(name, loc, coll=None):
    c = coll or B.col("Set")
    r = B.empty(name, loc, coll=c)
    B.block(f"{name}_base", (0.44, 0.44, 0.18), (0, 0, 0.09), 0.05, B.mat("sponge", "#f4d9a6", 0.6), r, c)
    B.block(f"{name}_icing", (0.46, 0.46, 0.05), (0, 0, 0.19), 0.04, B.mat("icing", "#f4a3c4", 0.4), r, c)
    B.block(f"{name}_top", (0.28, 0.28, 0.12), (0, 0, 0.27), 0.04, B.mat("sponge", "#f4d9a6", 0.6), r, c)
    B.block(f"{name}_icing2", (0.3, 0.3, 0.04), (0, 0, 0.34), 0.03, B.mat("icing", "#f4a3c4", 0.4), r, c)
    for k in range(5):
        a = k / 5 * 2 * math.pi
        x, y = 0.09 * math.cos(a), 0.09 * math.sin(a)
        B.block(f"{name}_candle{k}", (0.02, 0.02, 0.09), (x, y, 0.4), 0.005, B.mat(f"candle{k % 3}", ["#3f9fd5", "#f2cf4a", "#5dbf8a"][k % 3], 0.4), r, c)
        B.block(f"{name}_flame{k}", (0.018, 0.018, 0.03), (x, y, 0.46), 0.008, B.mat("flame", "#ffb52e", 0.3, emit=6), r, c)
    return r

def party_room(x0):
    """the birthday kitchen: room with a real doorway in the right wall (+x) and a door that swings in"""
    c = S.room("party", x0, 8, 7, 3.0, wall="#f7dfe9", floor="#d8c6a8")
    bpy.data.objects["party_lamp"].data.energy = 420
    wall = bpy.data.materials.get("wall_#f7dfe9")
    bpy.data.objects.remove(bpy.data.objects["party_side1"], do_unlink=True)
    xw = x0 + 4.0
    B.block("party_sideA", (0.2, 3.3, 3.0), (xw, -1.85, 1.5), 0, wall, coll=c)
    B.block("party_sideB", (0.2, 2.6, 3.0), (xw, 2.2, 1.5), 0, wall, coll=c)
    B.block("party_lintel", (0.2, 1.1, 0.9), (xw, 0.35, 2.55), 0, wall, coll=c)
    B.block("party_outside", (0.2, 3.0, 3.0), (xw + 2.5, 0.35, 1.5), 0, B.mat("outsideSky", "#bfe3ff", 0.5, emit=0.8), coll=c)
    B.block("party_porch", (2.6, 3.0, 0.1), (xw + 1.3, 0.35, -0.05), 0, B.mat("porch", "#9a7556", 0.7), coll=c)
    hinge = B.empty("party_hinge", (xw - 0.06, -0.2, 0), coll=c)
    B.block("party_door", (0.06, 1.1, 2.1), (0, 0.55, 1.05), 0.02, B.mat("doorBlue", "#3f6fb5", 0.5), hinge, c)
    B.block("party_knob", (0.05, 0.06, 0.06), (-0.04, 0.95, 1.0), 0.02, B.mat("metalGrey", "#8d949c", 0.25), hinge, c)
    B.block("party_counter", (4.0, 0.7, 0.9), (x0 - 0.5, 3.1, 0.45), 0.04, B.mat("counter", "#5d9a8a", 0.5), coll=c)
    B.block("party_counterTop", (4.1, 0.75, 0.06), (x0 - 0.5, 3.1, 0.93), 0.02, B.mat("trim_#ffffff", "#ffffff", 0.5), coll=c)
    S.window("party_win", x0 - 0.5, 3.5, 1.7, 1.4, 0.9)
    B.block("party_table", (1.8, 1.1, 0.07), (x0, 0.9, 0.74), 0.03, B.mat("wood", "#8a5a34", 0.6), coll=c)
    B.block("party_cloth", (1.84, 1.14, 0.01), (x0, 0.9, 0.78), 0.0, B.mat("partyCloth", "#9fd2f5", 0.8), coll=c)
    for sx in (-1, 1):
        for sy in (-1, 1):
            B.block(f"party_tleg{sx}{sy}", (0.07, 0.07, 0.72), (x0 + sx * 0.8, 0.9 + sy * 0.45, 0.36), 0.01, B.mat("wood", "#8a5a34", 0.6), coll=c)
    sign("party_banner", "HAPPY BIRTHDAY!", (x0 - 0.5, 3.38, 2.45), 0.28, (3.2, 0.04, 0.5), "#f2cf4a", "#d4302c")
    cake("PartyCake", (x0, 0.9, 0.785), c)
    for k, (x, y, colr) in enumerate(((x0 - 3.2, 2.6, "#e2453c"), (x0 - 2.7, 2.9, "#3f9fd5"), (x0 + 2.9, 2.8, "#f2cf4a"), (x0 + 3.3, 2.4, "#9a6ad5"))):
        b = S.balloon(f"Balloon{k}", colr); b.location = (x, y, 0.95)
    return c

def street():
    st = B.col("Set")
    B.ground(st)
    cols = ["#f2d27a", "#9fc6e8", "#f4a3a3", "#c7e3a6", "#f4f1ea", "#e8b98a", "#b9a6e0"]
    for i, x in enumerate(range(-30, 31, 10)):
        if x == -10:
            B.house(st, x, 23, 7, 6, 5.4, "#c0392b", "#3a2a2a", face=-1)        # the cinema
        elif x == 10:
            B.house(st, x, 23, 7, 6, 5.8, "#4a3a5a", "#231a2a", face=-1)        # the old haunted house
        else:
            B.house(st, x, 23, 7, 6, 4.2 + (i % 3) * 0.8, cols[i % 7], ["#a8453a", "#4a5a7a", "#6a4a3a"][i % 3], face=-1)
        B.tree(st, x + 5, 19.5, 0.9)
    for i, x in enumerate(range(-25, 26, 10)):
        B.house(st, x, 1, 7, 6, 4.6, ["#e8b98a", "#c7e3a6", "#9fc6e8", "#f2d27a", "#f4a3a3", "#f4f1ea"][i % 6], ["#4a5a7a", "#a8453a"][i % 2], face=1)
    sign("cinema_sign", "NOW SHOWING:\nFLUFFY BUNNIES 3", (-10, 19.85, 3.2), 0.36, (3.6, 0.08, 1.2), "#fff3c4", "#c0392b")
    sign("zoo_sign", "PETTING ZOO", (10, 19.85, 3.3), 0.42, (3.4, 0.08, 0.8), "#c7e3a6", "#2f5a3f")
    sign("zoo_old", "HAUNTED HOUSE", (10, 19.86, 4.2), 0.26, (2.6, 0.06, 0.45), "#3a2a3a", "#8a7a9a")
    bpy.data.objects["zoo_old_txt"].rotation_euler[1] = math.radians(8)
    # the statue in the square
    B.block("plinth", (1.4, 1.4, 0.9), (4.5, 12.0, 0.45), 0.04, B.mat("plinth", "#9a9ea6", 0.8), coll=st)
    sign("plaque", "FRANK\nSAW A MOUSE", (4.5, 11.28, 0.45), 0.13, (0.9, 0.03, 0.45), "#c9a441", "#3a2a10")
    # grandpa's yard (in front of the back-row house at x = 20)
    B.block("yard_fence", (7, 0.08, 0.6), (20, 14.6, 0.3), 0.02, B.mat("fence", "#f4f1ea", 0.5), coll=st)
    for k, (x, y, r) in enumerate(((18.6, 17.6, 0.3), (19.2, 18.4, -0.2), (21.6, 17.9, -0.4), (22.2, 18.6, 0.1), (17.9, 18.8, 0.5))):
        gnome(f"Gnome{k}", x, y, r, st)

# ---------------- build ----------------
CH = {}
def build():
    B.wipe()
    street()
    party_room(300)
    B.world_sky(); B.sun(az=200, el=50, strength=3.2); B.render_setup(1080, 1920, 8)
    CH.update(RC.load(CAST_DIR))
    hero_noface()
    CH["dog"] = S.dog("Dog")
    CH["cat"] = S.cat("ZooCat", 11.2, 18.6, rot=math.radians(200), s=1.0)
    CH["spider"] = spider("Spider")
    return {"objects": len(bpy.data.objects), "cast": [k for k in CH]}


def hero_noface():
    """the avatar's own face is baked into its head texture; swap in a copy with it painted out so our expressions show alone"""
    img = bpy.data.images.load(os.path.join(CAST_DIR, "Handle21_diff_noface.png"), check_existing=True)
    for m in bpy.data.objects["Hero_head"].data.materials:
        for n in m.node_tree.nodes:
            if n.type == "TEX_IMAGE":
                n.image = img
    f = CH["Hero"]["face"]; f.hide_render = False; f.hide_viewport = False


def reconnect():
    for n in ("Hero", "Sis", "Mom", "Dad", "Grandpa", "Grandma", "Buddy", "Bully", "Teacher", "Mayor", "Cop", "Chef", "Kara", "Milo"):
        CH[n] = RC.handles(n)
    hero_noface()
    CH["dog"] = bpy.data.objects["Dog"]; CH["spider"] = bpy.data.objects["Spider"]

KIDS = ("Hero", "Sis", "Buddy", "Bully", "Kara", "Milo")
PEOPLE = ("Hero", "Sis", "Mom", "Dad", "Grandpa", "Grandma", "Buddy", "Bully", "Teacher", "Mayor", "Cop", "Chef", "Kara", "Milo")

# ---------------- staging helpers ----------------
def place(n, x, y, z=0.0, face=None):
    ch = CH[n]; r = ch["root"]
    r.location = (x, y, z)
    s = 0.78 if n in KIDS else 1.0
    r.scale = (s, s, s)
    ch["target"] = face
    if face is not None:
        d = Vector(face) - Vector((x, y, z))
        r.rotation_euler = (0, 0, math.atan2(d.x, -d.y) if d.length > 1e-6 else 0)

def cheat_to_camera(k=0.6):
    cp = bpy.context.scene.camera.location
    for n in PEOPLE:
        ch = CH[n]; r = ch["root"]
        if r.location.z < -10 or ch.get("target") is None:
            continue
        dc = cp - r.location
        ac = math.atan2(dc.x, -dc.y)
        at = r.rotation_euler[2]
        dd = (at - ac + math.pi) % (2 * math.pi) - math.pi
        r.rotation_euler[2] = ac + dd * (1 - k)
        ch["neck"].rotation_euler[2] += dd * (1 - k) * -0.4

def hide_all():
    for n in PEOPLE:
        CH[n]["root"].location = (0, -500, -50); CH[n]["target"] = None
    for k in ("dog", "spider"):
        CH[k].location = (0, -500, -60)

def talk(n, t, amt=1.0, seed=0):
    a = math.sin(t * 7 + seed) * 12 * amt
    B.pose(CH[n], arms=(8 + a, -4 - a * 0.6), head=(math.sin(t * 5.3 + seed) * 4 * amt, math.sin(t * 2.1 + seed) * 6 * amt), arms_out=(8, 8))

def idle(n, t, seed=0):
    B.pose(CH[n], arms=(math.sin(t * 1.6 + seed) * 3, -math.sin(t * 1.6 + seed) * 3), head=(0, math.sin(t * 0.9 + seed) * 4), arms_out=(4, 4))

def walk(n, t, speed=1.0, seed=0):
    p = math.sin(t * 8 * speed + seed)
    B.pose(CH[n], arms=(-28 * p, 28 * p), legs=(28 * p, -28 * p))

def laugh(n, t, seed=0):
    b = math.sin(t * 16 + seed)
    B.pose(CH[n], arms=(20 + 10 * b, 20 + 10 * b), arms_out=(25, 25), head=(-12 + 6 * b, 0))
    B.set_expr(CH[n], "happy")

def scream(n, t, seed=0):
    s = math.sin(t * 40 + seed) * 3
    B.pose(CH[n], arms=(0, 0), arms_out=(150 + s, 150 - s), head=(-6, s))
    B.set_expr(CH[n], "shock")

def frozen(n, k):
    """stiffen toward the statue pose (arms half up), k 0..1"""
    B.pose(CH[n], arms=(0, 0), arms_out=(70 * k, 70 * k), head=(-5 * k, 0))

def cam(pos, look, lens, t, t0, push=0.04):
    k = 1 - push * sm((t - t0) / 3.0)
    p, l = Vector(pos), Vector(look)
    B.camera(tuple(l + (p - l) * k), tuple(l), lens)

def head(n):
    bpy.context.view_layer.update()
    return CH[n]["neck"].matrix_world @ Vector((0, 0, 0.19))

def closeup(n, t, t0, dist=1.15, lens=32, dx=0.0, dz=0.0, push=0.05):
    """frame a face from the front of the character (its local -y), slightly off-axis by dx"""
    bpy.context.view_layer.update()
    h = head(n)
    r = CH[n]["root"]
    fwd = r.matrix_world.to_3x3() @ Vector((0, -1, 0)); fwd.z = 0; fwd.normalize()
    side = Vector((-fwd.y, fwd.x, 0))
    pos = h + fwd * dist + side * dx + Vector((0, 0, 0.05 + dz))
    cam(tuple(pos), tuple(h + Vector((0, 0, -0.04))), lens, t, t0, push)

def hand(n, side="R"):
    bpy.context.view_layer.update()
    return CH[n]["arms"][1 if side == "R" else 0].matrix_world @ Vector((0, 0, -0.74))

def spider_at(loc, rz=0.0, t=0.0, scurry=0.0, dance=0.0, s=1.0):
    sp = CH["spider"]; sp.location = loc; sp.rotation_euler = (0, 0, rz); sp.scale = (s, s, s)
    body = bpy.data.objects["Spider_bodyPiv"]
    body.location = (0, 0, 0.09 + 0.05 * dance * abs(math.sin(t * 9)))
    body.rotation_euler = (0.35 * dance * math.sin(t * 9), 0.25 * dance * math.sin(t * 4.5), 0)
    for i, ln in enumerate(sp["legs"]):
        l = bpy.data.objects[ln]
        l.rotation_euler[0] = (0.35 * scurry + 0.5 * dance) * math.sin(t * 22 + i * 1.7)

# ---------------- hair / stone state over time ----------------
def colours(t):
    H = {n: 0.0 for n in PEOPLE}; ST = {n: 0.0 for n in PEOPLE}; G = {n: 0.0 for n in PEOPLE}
    H.update(Mayor=0.75, Teacher=0.3, Dad=0.12, Grandma=0.55, Cop=0.2, Grandpa=0.88, Chef=1.0)
    ST["Chef"] = 1.0
    H["Kara"] = ramp(t, W["fear"], W["fear"] + 0.35, 0.0, 0.4)
    back = lambda v: ramp(t, W["back"] - 0.5, W["strand"] + 0.2, v, 0.0)
    H["Sis"] = ramp(t, W["pigtails"], W["gray"] + 0.1, 0, 0.75) if t < W["back"] - 0.5 else back(0.75)
    H["Mom"] = ramp(t, W["mom"], W["mom"] + 0.5, 0, 0.75) if t < W["back"] - 0.5 else back(0.75)
    H["Dad"] = ramp(t, W["dad"], W["dad"] + 0.5, 0.12, 0.8) if t < W["back"] - 0.5 else ramp(t, W["back"] - 0.5, W["strand"] + 0.2, 0.8, 0.12)
    H["Grandma"] = ramp(t, W["dad"] + 0.3, W["fast"], 0.55, 0.85) if t < W["back"] - 0.5 else ramp(t, W["back"] - 0.5, W["strand"] + 0.2, 0.85, 0.55)
    H["Grandpa"] = ramp(t, W["turning"], W["fast"] + 0.5, 0.88, 1.0) if t < W["back"] - 0.5 else ramp(t, W["back"] - 0.5, W["strand"] + 0.2, 1.0, 0.88)
    H["Buddy"] = ramp(t, W["threw"] + 1.0, W["screamed"] + 0.6, 0, 0.5) if t < W["back"] - 0.5 else back(0.5)
    H["Kara"] = max(H["Kara"], ramp(t, W["threw"] + 1.2, W["screamed"] + 0.8, 0, 0.55)) if t < W["back"] - 0.5 else back(0.55)
    for n, k in (("Sis", 0.4), ("Mom", 0.4), ("Dad", 0.4), ("Grandma", 0.45), ("Buddy", 0.3), ("Kara", 0.3)):
        ST[n] = ramp(t, W["five_s"], W["four"] + 0.5, 0, k) if t < W["grandpa3"] else ramp(t, W["grandpa3"], W["cracking"] + 0.4, k, 0)
    ST["Grandpa"] = ramp(t, W["turning"], W["four"] + 0.5, 0, 0.6) if t < W["grandpa3"] else ramp(t, W["grandpa3"], W["snorted"] + 0.5, 0.6, 0)
    G["Bully"] = ramp(t, W["turned"] + 0.1, W["green2"] + 0.4, 0, 1.0)
    return H, ST, G

def apply_colours(t):
    H, ST, G = colours(t)
    for n in PEOPLE:
        if n == "Hero":
            continue
        RC.hair(CH[n], white=H[n], green=G[n])
        RC.stone(CH[n], ST[n])

# ---------------- shots ----------------
def shot_of(t):
    i = 0
    while i + 1 < len(SHOTS) and t >= SHOTS[i + 1]: i += 1
    return i + 1, SHOTS[i]

def state(f):
    _state(f)
    cheat_to_camera()

def party_positions(t, family_expr="smile"):
    place("Sis", 300.0, 1.75, 0, face=(300, 0.0, 1))
    place("Mom", 298.9, 1.95, 0, face=(300, 0.6, 1)); place("Dad", 301.1, 1.95, 0, face=(300, 0.6, 1))
    place("Grandma", 297.9, 1.0, 0, face=(300, 0.9, 1)); place("Grandpa", 302.1, 1.0, 0, face=(300, 0.9, 1))
    place("Buddy", 298.4, 0.0, 0, face=(300, 0.9, 1)); place("Kara", 301.6, 0.0, 0, face=(300, 0.9, 1))
    place("Hero", 299.3, -0.25, 0, face=(300, 0.9, 1))
    for i, n in enumerate(("Sis", "Mom", "Dad", "Grandma", "Grandpa", "Buddy", "Kara", "Hero")):
        idle(n, t, i); B.set_expr(CH[n], family_expr)

def _state(f):
    t = f / FPS
    n, t0 = shot_of(t)
    hide_all()
    for p in PEOPLE:
        B.set_expr(CH[p], "smile"); B.pose(CH[p])
    bpy.data.objects["party_hinge"].rotation_euler[2] = 0.0
    apply_colours(t)
    if n == 1:  # the street: people with greyed hair going about their day
        for i, (p, x, y) in enumerate((("Mayor", -2.2, 8.2), ("Teacher", -0.9, 7.6), ("Mom", 1.0, 8.6), ("Dad", 2.0, 8.4), ("Grandma", 3.2, 7.8))):
            place(p, x + 0.35 * (t - t0) * (1 if i % 2 else -1), y, 0.1, face=(x + (5 if i % 2 else -5), y, 0)); walk(p, t, 0.9, i)
        place("Kara", -0.2, 9.6, 0.1, face=(0, 3, 1)); idle("Kara", t); B.set_expr(CH["Kara"], "smile")
        cam((0.2, 3.0, 1.9), (0.3, 8.4, 1.5), 26, t, t0, 0.06)
    elif n == 2:  # fully white: frozen. The statue, face first
        place("Chef", 4.5, 12.0, 0.9, face=(4.5, 4, 1.5)); scream("Chef", 0.0); CH["Chef"]["target"] = None
        h = head("Chef")
        cam((4.5, 10.6, h.z + 0.1), (4.5, 12.0, h.z), 34, t, t0, 0.12)
    elif n == 3:  # like a statue. forever. (plaque, kids walk past)
        place("Chef", 4.5, 12.0, 0.9, face=(4.5, 4, 1.5)); scream("Chef", 0.0); CH["Chef"]["target"] = None
        place("Milo", 2.6 + 0.6 * (t - t0), 10.4, 0.1, face=(8, 10.4, 0)); walk("Milo", t)
        cam((3.4, 7.6, 1.3), (4.4, 12.0, 1.4), 26, t, t0)
    elif n == 4:  # fear timer: a dog barks at Kara, her hair jumps whiter
        place("Kara", -3.0, 9.2, 0.1, face=(-3.0, 6, 1))
        d = CH["dog"]; d.location = (-2.15, 9.05, 0.1 + 0.05 * abs(math.sin(t * 12)) * (t > W["fear"] - 0.4)); d.rotation_euler = (0, 0, math.radians(100))
        if t < W["fear"]: idle("Kara", t); B.set_expr(CH["Kara"], "smile")
        else: scream("Kara", t)
        cam((-2.75, 7.1, 1.35), (-2.85, 9.2, 1.2), 30, t, t0, 0.05)
    elif n == 5:  # nobody watches scary movies (cinema with bunnies)
        for i, (p, x) in enumerate((("Milo", -11.2), ("Buddy", -10.4), ("Grandma", -9.4))):
            place(p, x, 18.4, 0.1, face=(x, 20, 1)); idle(p, t, i)
        place("Teacher", -8.4, 18.0, 0.1, face=(-10, 18.5, 1)); talk("Teacher", t, 0.5)
        cam((-10.0, 12.8, 1.7), (-10.0, 19.8, 2.4), 26, t, t0)
    elif n == 6:  # the haunted house is a petting zoo now
        place("Sis", 10.6, 18.7, 0.1, face=(11.2, 18.6, 0)); B.set_expr(CH["Sis"], "happy")
        B.pose(CH["Sis"], arms=(60, 10), head=(15, 0))
        d = CH["dog"]; d.location = (9.4, 18.5, 0.1); d.rotation_euler = (0, 0, math.radians(-20))
        cam((10.2, 13.2, 1.5), (10.1, 19.5, 2.6), 24, t, t0)
    elif n == 7:  # saying boo gets you arrested
        place("Milo", 3.0, 8.6, 0.1, face=(1.5, 7, 1))
        if t < W["arrested"] - 0.3:
            B.pose(CH["Milo"], arms=(80, 80), arms_out=(-20, -20), head=(-8, 0)); B.set_expr(CH["Milo"], "grin")
            place("Cop", 4.6, 9.2, 0.1, face=(3, 8.6, 1)); idle("Cop", t); B.set_expr(CH["Cop"], "neutral")
        else:
            B.pose(CH["Milo"], arms=(0, 0), arms_out=(160, 160)); B.set_expr(CH["Milo"], "shock")
            place("Cop", 3.6, 8.9, 0.1, face=(3, 8.6, 1)); B.pose(CH["Cop"], arms=(60, 75), arms_out=(0, -10)); B.set_expr(CH["Cop"], "angry")
        cam((3.0, 6.3, 1.5), (3.3, 8.8, 1.3), 28, t, t0)
    elif n == 8:  # grandpa: 99 percent white
        place("Grandpa", 20.3, 17.8, 0.1, face=(20.3, 14, 1)); idle("Grandpa", t); B.set_expr(CH["Grandpa"], "worried")
        closeup("Grandpa", t, t0, 1.2, 32, dx=0.15)
    elif n == 9:  # one more scare and he's a lawn ornament (among the gnomes, frozen-stiff pose)
        place("Grandpa", 20.3, 17.8, 0.1, face=(20.3, 14, 1)); B.set_expr(CH["Grandpa"], "worried")
        B.pose(CH["Grandpa"], arms=(0, 0), arms_out=(4, 4), head=(0, math.sin(t * 30) * 1.5))
        cam((20.2, 15.2, 1.45), (20.2, 18.0, 0.95), 26, t, t0, 0.07)
    elif n == 10:  # but me? still green. never been scared
        place("Hero", 21.4, 17.2, 0.1, face=(21.4, 14, 1)); B.set_expr(CH["Hero"], "grin")
        talk("Hero", t, 0.6) if t > W["never"] else B.pose(CH["Hero"], arms=(10, -10), arms_out=(20, 20), head=(0, -10))
        place("Grandpa", 20.3, 17.9, 0.1, face=(21.4, 17.2, 1)); B.set_expr(CH["Grandpa"], "worried"); idle("Grandpa", t)
        closeup("Hero", t, t0, 1.25, 30, dx=-0.2)
    elif n == 11:  # the birthday: everyone there
        party_positions(t, "happy"); talk("Sis", t, 0.6)
        cam((300.0, -3.4, 2.1), (300.0, 1.0, 1.15), 22, t, t0, 0.05)
    elif n == 12:  # the bully kicks the door open; heads turn
        party_positions(t, "smile")
        kick = sm((t - W["kicked"]) / 0.15)
        bpy.data.objects["party_hinge"].rotation_euler[2] = math.radians(-105) * kick
        place("Bully", 304.9 - 0.9 * sm((t - W["door"]) / 0.5), 0.35, 0, face=(300, 0.6, 1)); B.set_expr(CH["Bully"], "grin")
        B.pose(CH["Bully"], legs=(75 * (1 - abs(2 * kick - 1)) if t < W["door"] else 0, 0), arms=(10, 30), arms_out=(15, 15))
        if t > W["door"]:
            for p in ("Sis", "Mom", "Dad", "Grandma", "Grandpa", "Buddy", "Kara", "Hero"): B.set_expr(CH[p], "shock")
        cam((302.3, -0.7, 1.45), (304.4, 0.4, 1.1), 26, t, t0)
    elif n == 13:  # he throws a giant hairy spider onto the cake
        party_positions(t, "shock")
        place("Bully", 304.0, 0.35, 0, face=(300, 0.6, 1)); B.set_expr(CH["Bully"], "grin")
        u = sm((t - W["threw"]) / (W["cake"] - W["threw"]))
        B.pose(CH["Bully"], arms=(10, 30 + 120 * min(1, u * 3)), arms_out=(10, 10))
        a, b = Vector((303.7, 0.35, 1.25)), Vector((300.0, 0.9, 1.13))
        p = a.lerp(b, u); p.z += math.sin(math.pi * u) * 0.9
        spider_at(p, math.radians(90) + u * 6, t, scurry=1.0, s=1.0 + 0.2 * math.sin(math.pi * u))
        if u < 0.55: cam((301.9, -1.2, 1.6), (302.6, 0.6, 1.4), 24, t, t0, 0.0)
        else: cam((300.0, -0.25, 1.35), (300.0, 0.9, 1.1), 30, t, t0, 0.1)
    elif n == 14:  # my sister screamed; her pigtails went grey
        party_positions(t, "shock"); scream("Sis", t)
        spider_at((300.0, 0.9, 1.13), math.radians(10), t, scurry=0.6)
        closeup("Sis", t, t0, 1.1, 30, dz=0.18, push=0.08)
    elif n == 15:  # then mom's hair, then dad's
        party_positions(t, "worried")
        scream("Mom", t, 1) if t > W["mom"] else B.set_expr(CH["Mom"], "worried")
        scream("Dad", t, 2) if t > W["dad"] else B.set_expr(CH["Dad"], "worried")
        closeup("Mom" if t < 30.55 else "Dad", t, 29.38 if t < 30.55 else 30.55, 1.15, 30, dx=0.1)
    elif n == 16:  # grandpa turning white fast (and stiff: freezing)
        party_positions(t, "shock")
        frozen("Grandpa", sm((t - W["turning"]) / 1.2)); B.set_expr(CH["Grandpa"], "shock")
        closeup("Grandpa", t, t0, 1.2, 30, dx=-0.15, push=0.1)
    elif n == 17:  # five seconds before my family turns to stone
        party_positions(t, "shock")
        for p in ("Sis", "Mom", "Dad", "Grandma", "Grandpa"): frozen(p, sm((t - W["five_s"]) / 2.0) * 0.8)
        B.set_expr(CH["Hero"], "worried"); idle("Hero", t)
        closeup("Hero", t, t0, 1.35, 28, dx=0.25, push=0.12)
    elif n == 18:  # five. four. (wide: the family going grey and stiff)
        party_positions(t, "shock")
        for p in ("Sis", "Mom", "Dad", "Grandma", "Grandpa", "Buddy", "Kara"): frozen(p, 0.8 + 0.2 * sm((t - W["five"]) / 1.0))
        B.set_expr(CH["Hero"], "worried")
        spider_at((300.0, 0.9, 1.13), math.radians(10), t, scurry=0.4)
        cam((300.0, -3.0, 2.4), (300.0, 1.0, 1.1), 22, t, t0, 0.1)
    elif n == 19:  # you can't be scared if you're laughing
        party_positions(t, "shock")
        for p in ("Sis", "Mom", "Dad", "Grandma", "Grandpa"): frozen(p, 1.0)
        B.set_expr(CH["Hero"], "worried" if t < W["remembered"] else "neutral" if t < W["laughing"] else "grin")
        B.pose(CH["Hero"], arms=(0, 0), head=(-6 if t > W["remembered"] else 0, 0))
        closeup("Hero", t, t0, 1.05, 32, dx=-0.1, push=0.1)
    elif n == 20:  # I grabbed the spider and made it do the worm
        party_positions(t, "shock")
        for p in ("Sis", "Mom", "Dad", "Grandma", "Grandpa"): frozen(p, 1.0)
        B.set_expr(CH["Hero"], "grin"); B.pose(CH["Hero"], arms=(10, 85), arms_out=(0, -10), head=(12, 8))
        hp = hand("Hero")
        spider_at(hp + Vector((0, -0.02, 0.05)), math.radians(170), t, dance=1.0 if t > W["grabbed"] else 0.2)
        h = head("Hero")
        cam(tuple(hp + Vector((0.35, -0.9, 0.25))), tuple((hp + h) / 2), 30, t, t0, 0.05)
    elif n == 21:  # three, two... grandpa snorted
        party_positions(t, "shock")
        if t < W["grandpa3"]: frozen("Grandpa", 1.0); B.set_expr(CH["Grandpa"], "shock")
        else: laugh("Grandpa", t)
        closeup("Grandpa", t, t0, 1.2, 30, dx=0.2)
    elif n == 22:  # my sister giggled
        party_positions(t, "shock"); laugh("Sis", t); laugh("Grandpa", t, 1)
        closeup("Sis", t, t0, 1.1, 30, dx=-0.15)
    elif n == 23:  # the whole room cracking up
        party_positions(t, "happy")
        for i, p in enumerate(("Sis", "Mom", "Dad", "Grandma", "Grandpa", "Buddy", "Kara", "Hero")): laugh(p, t, i)
        B.pose(CH["Hero"], arms=(10, 70), head=(0, 0))
        spider_at(hand("Hero") + Vector((0, -0.02, 0.05)), math.radians(170), t, dance=1.0)
        cam((300.0, -3.2, 2.0), (300.0, 1.0, 1.2), 22, t, t0, 0.06)
    elif n == 24:  # their hair turned back, every single strand
        party_positions(t, "happy")
        for i, p in enumerate(("Sis", "Mom", "Dad")): laugh(p, t, i)
        cam((300.0, -0.4, 1.85), (300.0, 1.9, 1.6), 24, t, t0, 0.06)
    elif n == 25:  # now: a dancing spider at every party
        for i, (p, x, y) in enumerate((("Kara", 299.1, 0.1), ("Milo", 300.9, 0.1), ("Buddy", 298.9, 1.7), ("Sis", 300.0, 1.75), ("Hero", 301.1, 1.7))):
            place(p, x, y, 0, face=(300, 0.9, 1)); laugh(p, t, i)
        spider_at((300.0, 0.5, 0.79), math.radians(10), t, dance=1.0, s=1.2)
        cam((300.0, -0.9, 1.25), (300.0, 0.95, 0.95), 26, t, t0, 0.06)
    elif n in (26, 27):  # and the bully laughed so hard his hair turned green
        place("Bully", 303.4, 0.35, 0, face=(300, 0.4, 1)); laugh("Bully", t)
        bpy.data.objects["party_hinge"].rotation_euler[2] = math.radians(-105)
        if n == 26: cam((301.6, -0.6, 1.4), (303.4, 0.35, 1.2), 28, t, t0)
        else:
            B.pose(CH["Bully"], arms=(20, 20), arms_out=(40, 40), head=(-10, 0)); B.set_expr(CH["Bully"], "happy" if t < W["turned"] else "shock" if t < W["green2"] + 0.3 else "grin")
            closeup("Bully", t, t0, 1.1, 30, dx=0.1, push=0.1)
