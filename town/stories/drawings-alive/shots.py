# "In This Town: Everything You Draw Comes to Life" - scene build + per-frame state, timed to voice/words.json
# (Adam, true 1.35x pitched, 83.0 s). Run inside Blender (town/tools/bl.py): build() once, then state(f) before each frame.
# First person: the narrator is Leo. Props are in drawings_props.py; poof(t, key, ...) hides every swap behind a burst of puffs.
import sys, math, importlib
sys.path.insert(0, r"D:/clawde-factory/town/engine"); sys.path.insert(0, r"D:/clawde-factory/town/stories/drawings-alive")
importlib.invalidate_caches()
import blocky as B, sets as S, drawings_props as D
importlib.reload(B); importlib.reload(S); importlib.reload(D)
import bpy
from mathutils import Vector

FPS = 24
END = 84.0
TOTAL = int(round(END * FPS))
MARKER = "Dr_torso"
PF = dict(duck=1.42, flower=4.94, stache=13.66, dog=17.97, cloud=25.5, cat=29.3, drag=33.74, eras=61.99, gone=68.95, ccloud=70.22, ccat=70.86, toast=71.5)
SHOTS = [0.0, 1.24, 2.1, 3.68, 5.38, 6.66, 8.01, 9.32, 10.4, 12.02, 13.52, 14.06, 15.22, 16.42, 17.7, 19.08, 20.0, 21.06, 22.2, 23.98, 25.3, 26.72, 28.51, 29.2, 30.88,
         31.76, 33.06, 33.6, 34.7, 35.6, 36.2, 36.66, 37.58, 39.29, 41.1, 42.0, 42.66, 44.15, 45.21, 46.2, 46.98, 48.25, 50.0, 51.52, 52.7, 53.91, 54.82, 55.98, 57.32, 58.44, 59.75,
         60.42, 61.8, 63.35, 64.91, 66.32, 67.42, 69.36, 70.5, 71.2, 72.5, 73.48, 74.91, 77.2, 78.11, 78.8, 80.02, 81.5]
HITS = [(v, 0.5) for v in PF.values()] + [(33.8, 1.6), (34.05, 1.0), (38.76, 1.1), (40.26, 1.0), (40.77, 1.1), (54.82, 0.7), (55.1, 0.7), (55.38, 0.8), (63.54, 0.7), (64.05, 0.8), (64.45, 0.9), (73.9, 0.5)]
R = math.radians

def sm(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
def cl(x): return max(0.0, min(1.0, x))
def rnd(i, k=0): return (math.sin(i * 127.1 + k * 311.7) * 43758.5453) % 1.0

# ---------------- places ----------------
KIT, BED, CLS, YARD, HM = 300.0, 400.0, 500.0, 700.0, 1000.0
WZ = 0.1                              # top of the sidewalk
TT = 0.79                             # kitchen table top
DX, DY = HM - 0.4, 4.6                # the dragon's spot on Leo's front lawn
CAST = {
    "leo": ("Leo", dict(shirt="#e2453c", pants="#2f4f8a", skin="#f3c9a3", hair="#3a2a20", hair_style="fringe", top="hoodie", kid=True), 0.78),
    "mia": ("Mia", dict(shirt="#f2cf4a", pants="#f2cf4a", skin="#f3c9a3", hair="#3a2a20", hair_style="bun", top="sweater", accent="#ffffff", sole="#f4f4f4"), 0.5),
    "gp": ("Grandpa", dict(shirt="#4f8a6a", pants="#6b5a44", skin="#f3c9a3", hair="#eceae4", hair_style="fringe", top="sweater", accent="#f2dfb0"), 1.0),
    "tea": ("Teacher", dict(shirt="#9a6ad5", pants="#3d3d44", skin="#b9805a", hair="#1d1a22", hair_style="bun", top="dress", accent="#f2cf4a"), 1.0),
}
FOLKS = [("#5d9a5a", "#4a4d55", "#8a5a3c", "#1d1a22", "long", "tee"), ("#9a6ad5", "#6b4a2a", "#e0a77f", "#3a2a20", "spiky", "hoodie"),
         ("#e08ab0", "#3b5b9a", "#f3c9a3", "#c9a441", "bun", "jacket"), ("#c8643a", "#2f4f8a", "#b9805a", "#1d1a22", "spiky", "tee"),
         ("#3fb0c0", "#3d3d44", "#ffd9b8", "#7a4a2a", "curly", "sweater"), ("#e8c45a", "#5d3a7a", "#8a5a3c", "#2a201a", "long", "dress")]
for i in range(6):
    sh, pa, sk, ha, hs, tp = FOLKS[i]
    CAST[f"f{i}"] = (f"Folk{i}", dict(shirt=sh, pants=pa, skin=sk, hair=ha, hair_style=hs, top=tp, accent=["#f4f1ea", "#f2cf4a", "#e2453c", "#3f9fd5"][i % 4]), 0.78)
BASE = {n: s for (n, kw, s) in CAST.values()}
NP, ND, NC = 16, 90, 14
PAPERS = ("Duck", "Flower", "Dog", "Cloud", "Cat", "Dragon", "Blank") + tuple(f"Scrib{k}" for k in range(5))
CRAY = {"CrR": "#d8382c", "CrB": "#2f6fd0", "CrG": "#2f9a4a", "CrP": "#8a4ac8", "CrO": "#f07a1c", "CrW": "#ffffff"}
HALF = {"CrR": "#d8382c", "CrB": "#2f6fd0", "CrG": "#2f9a4a", "CrW": "#ffffff"}
MOVERS = ["Dr", "Er", "Er0", "Er1", "Er2", "Box", "Easel", "Duck", "Flw", "Scr", "TCat", "Tst", "Stache", "Cloud", "Cake", "Num", "Rock", "Hat", "Stool", "Idea"] + [f"P_{k}" for k in PAPERS] + list(CRAY) \
    + [f"{k}_{h}" for k in HALF for h in (1, 2)] + [f"Wk{k}" for k in range(5)] + [f"Pf{k}" for k in range(NP)] + [f"Cloud_drop{k}" for k in range(ND)] + [f"Cb{k}" for k in range(NC)]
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
    pole = B.mat("metalGrey", "#8d949c", 0.25); wood = B.mat("wood", "#8a5a34", 0.6); white = B.mat("trim_#ffffff", "#ffffff", 0.5)
    # street
    B.ground(st)
    for i, x in enumerate(range(-50, 41, 10)):
        B.house(st, x, 23, 7, 6, 4.2 + (i % 3) * 0.8, ["#f2d27a", "#9fc6e8", "#f4a3a3", "#c7e3a6", "#e8b98a", "#9fc6e8", "#b9a6e0"][i % 7], ["#a8453a", "#4a5a7a", "#6a4a3a"][i % 3], face=-1)
    for x in range(-45, 36, 10): B.tree(st, float(x), 19.5, 0.9)
    for sx in (-1, 1): B.block(f"LawPole{sx}", (0.1, 0.1, 2.5), (sx * 0.95, 16.08, 1.25), 0.02, pole, coll=st)
    sign("LawTop", "TOWN LAW", (0, 16, 2.6), size=0.34, board=(2.4, 0.07, 0.5), bg="#c8302c", fg="#ffffff", coll=st)
    sign("LawSign", "NO\nDRAWING", (0, 16, 1.85), size=0.38, board=(2.4, 0.07, 0.92), coll=st)
    # the mayor's poster (grandpa's crime scene)
    for sx in (-1, 1): B.block(f"PosPole{sx}", (0.1, 0.1, 2.9), (-20 + sx * 0.75, 16.1, 1.45), 0.02, wood, coll=st)
    sign("Poster", "", (-20, 16, 1.95), board=(1.7, 0.07, 2.0), bg="#cfe6f7", coll=st); sign("PosTxt", "VOTE MAYOR", (-20, 15.95, 1.17), size=0.2, board=(1.55, 0.04, 0.3), bg="#c8302c", fg="#ffffff", coll=st)
    B.block("PosHead", (0.95, 0.04, 1.0), (-20, 15.95, 2.0), 0.02, B.mat("skin_#e0a77f", "#e0a77f", 0.5), coll=st); B.block("PosHat", (1.0, 0.05, 0.28), (-20, 15.94, 2.56), 0.02, B.mat("hatPurple", "#5a2f6a", 0.6), coll=st); B.block("PosBrim", (1.3, 0.05, 0.07), (-20, 15.93, 2.42), 0.01, B.mat("hatPurple", "#5a2f6a", 0.6), coll=st)
    pr_root = B.empty("PosFace", (-20, 15.92, 2.0), coll=st); S.face_plate("PosF", 0.85, (0, 0, 0), pr_root, st)
    # kitchen, bedroom, classroom, schoolyard
    S.kitchen(KIT); S.bedroom(BED); S.classroom(CLS); S.schoolyard(YARD)
    for n in o:
        if n.name.startswith(("yard_post", "yard_rail", "yard_hoop", "yard_board", "kit_pancake", "kit_butter", "kit_plate", "kit_juice", "kit_cloth", "bed_can", "bed_shoe")): n.hide_render = True
    o["bed_frame"].location.z = 0.72; o["bed_frame"].scale.z = 0.5
    for n in ("bed_mattress", "bed_blanket", "bed_pillow"): o[n].location.z += 0.36
    for sx in (-1, 1): B.block(f"bed_lg{sx}", (0.14, 0.14, 0.7), (BED - 1.8 + sx * 0.98, 0.15, 0.35), 0.02, B.mat("woodDark", "#6a4226", 0.6), coll=st)
    sign("BoardTxt", "TODAY WE DRAW:\nROCKS", (CLS + 0.2, 3.3, 1.95), size=0.38, board=(3.4, 0.02, 1.1), bg="#2f5a3f", fg="#ffffff", coll=st)
    for k in range(3): B.block(f"BoardRock{k}", (0.42 + 0.1 * k, 0.03, 0.26), (CLS - 0.7 + 0.8 * k, 3.29, 1.2), 0.1, B.mat("chalkGrey", "#c4ccc6", 0.9), coll=st)
    # Leo's front lawn
    B.block("HmGrass", (160, 120, 0.2), (HM, 20, -0.1), 0, B.mat("grass", "#6cbf4f", 0.9), coll=st); B.block("HmPath", (1.3, 14, 0.03), (HM + 3.3, 3.5, 0.0), 0.0, B.mat("walk", "#c9c4ba", 0.8), coll=st)
    B.house(st, HM + 3.3, 13.0, 6.4, 5, 4.4, "#f2d27a", "#a8453a", face=-1); B.house(st, HM - 8.0, 16.0, 7, 5, 4.6, "#9fc6e8", "#4a5a7a", face=-1); B.house(st, HM + 14, 16.0, 7, 5, 4.6, "#f4a3a3", "#6a4a3a", face=-1); B.house(st, HM - 19, 18.0, 7, 5, 4.6, "#c7e3a6", "#a8453a", face=-1)
    for x, y, s in ((-3.2, 13.5, 1.1), (-13.5, 14, 1.2), (8.6, 14, 1.0), (20, 15, 1.2), (-26, 17, 1.3)): B.tree(st, HM + x, y, s)
    D.mailbox("Mail", HM - 3.2, 1.2); D.fence("Fen", HM + 1.7, 1.3, 5)
    # doodles and props
    D.dragon("Dr"); D.eraser("Er"); D.easel("Easel"); D.crayon_box("Box"); D.flower("Flw"); D.scribbles("Scr"); D.toothy_cat("TCat"); D.toaster("Tst"); D.mustache("Stache")
    for k in range(3): D.eraser(f"Er{k}")
    for k in PAPERS: D.paper(f"P_{k}", "Scrib" if k.startswith("Scrib") else k)
    for k, cc in CRAY.items(): D.crayon(k, cc)
    for k, cc in HALF.items():
        for h in (1, 2): D.crayon(f"{k}_{h}", cc, h)
    for k in range(5): D.crayon(f"Wk{k}", "#ffffff")
    S.duck("Duck"); bpy.data.materials["duckWhite"].node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*B.srgb("#ffd23a"), 1); S.big_cake("Cake"); S.raincloud("Cloud", ND)
    for mn, cc, em in (("cloudMat", "#9a5ad8", 0.12), ("rainDrop", "#7a2ab8", 0.35)):
        b = bpy.data.materials[mn].node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*B.srgb(cc), 1); b.inputs["Emission Color"].default_value = (*B.srgb(cc), 1); b.inputs["Emission Strength"].default_value = em
    for q in range(4): o[f"Cloud_bolt{q}"].hide_render = True
    rk = D.park("Rock"); B.outline(B.block("Rock0", (0.5, 0.4, 0.36), (0, 0, 0.18), 0.14, D.wax("rockGrey", "#8d9299"), rk, pr), 0.01); S.face_plate("Rock_face", 0.34, (0, -0.215, 0.19), rk, pr)
    nm = D.park("Num"); D.text("Num_txt", "5", 1.0, (0, 0, 0), nm, "#ffd23a", 0.06); m = bpy.data.materials["ink_#ffd23a"].node_tree.nodes["Principled BSDF"]; m.inputs["Emission Color"].default_value = (*B.srgb("#ffd23a"), 1); m.inputs["Emission Strength"].default_value = 0.8
    sl = D.park("Stool"); B.block("Stool0", (0.5, 0.45, 0.08), (0, 0, 0.42), 0.02, wood, sl, pr); B.block("Stool1", (0.4, 0.36, 0.4), (0, 0, 0.2), 0.02, wood, sl, pr)
    B.block("Idea0", (1.5, 0.05, 1.0), (0, 0.03, 0), 0.02, B.mat("ideaBlue", "#bfe3ff", 0.8), D.park("Idea"), pr).visible_shadow = False
    pm = B.mat("puff", "#ffffff", 0.9, emit=0.35); cm = B.mat("crumb", "#fbfaf4", 0.8, emit=0.15)
    for k in range(NP): B.block(f"Pf{k}", (1, 1, 1), (0, -500, -60), 0.36, pm, coll=pr, segs=4).visible_shadow = False
    for k in range(NC): B.block(f"Cb{k}", (0.24, 0.09, 0.09), (0, -500, -60), 0.03, cm, coll=pr).visible_shadow = False
    B.world_sky(); B.sun(az=30, el=48, strength=2.9); B.render_setup(1080, 1920, 8)
    for k, (n, kw, s) in CAST.items(): B.character(n, **kw)
    cc = B.col("Cast"); o["Mia_neck"].scale = (1.35,) * 3; nk = o["Grandpa_neck"]; wh = B.mat("hair_#eceae4", "#eceae4", 0.6)
    for sx in (-1, 1): B.block(f"GpBr{sx}", (0.12, 0.05, 0.04), (sx * 0.1, -0.225, 0.4), 0.015, wh, nk, cc)
    ph = S.party_hat("Hat", nk); ph.parent = None; ph.location = (0, -500, -60)
    reconnect()

def reconnect():
    o = bpy.data.objects
    CH.clear(); PROPS.clear()
    for k, (n, kw, s) in CAST.items():
        CH[k] = {"root": o[n], "neck": o[f"{n}_neck"], "arms": [o[f"{n}_shoulderL"], o[f"{n}_shoulderR"]],
                 "legs": [o[f"{n}_hipL"], o[f"{n}_hipR"]], "face": o[f"{n}_face"], "name": n, "skin": kw["skin"]}
    for n in MOVERS: PROPS[n] = o[n]

def hide_all():
    o = bpy.data.objects
    for ch in CH.values():
        ch["root"].location = (0, -500, -50); ch["root"].rotation_euler = (0, 0, 0); ch["seated"] = False; ch["target"] = None
        expr(ch, "smile"); pose(ch)
    for p in PROPS.values():
        p.location = (0, -500, -60); p.rotation_euler = (0, 0, 0); p.scale = (1, 1, 1)
    o["Mail"].scale = (1, 1, 1); o["Mail"].rotation_euler = (0, 0, 0)
    for k in range(5): o[f"Fen{k}"].scale = (1, 1, 1)
    for k in PAPERS:
        for q in o[f"P_{k}"].children: q.scale = (1, 1, 1)
    for sx in (-1, 1): o[f"TstTo{sx}"].location.z = 0.24

def expr(ch, e):
    ch["e"] = e; B.set_expr(ch, e)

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


def shout(ch, t, seed=0):
    a = math.sin(t * 8 + seed) * 5
    pose(ch, arms=(112 + a, 112 + a), arms_out=(-4, -4), head=(-12 + a, math.sin(t * 3 + seed) * 6)); expr(ch, "shock" if math.sin(t * 11 + seed * 2) > -0.5 else "grin")


# ---------------- this story's moves ----------------
def put(k, x, y, z, rx=0.0, ry=0.0, rz=0.0, s=1.0):
    p = PROPS[k]; p.location = (x, y, z); p.rotation_euler = (R(rx), R(ry), R(rz)); p.scale = (max(s, 1e-3),) * 3; return p
def poof(t, key, x, y, z, r=0.9):
    """a burst of white puffs centred on (x, y, z); biggest 0.1 s after PF[key], gone after 0.6 s"""
    u = t - (PF[key] if isinstance(key, str) else key) + 0.06
    if not 0 <= u < 0.62: return
    g = sm(u / 0.13) * (1 - sm((u - 0.2) / 0.42)); sp = 0.35 + 0.75 * math.sqrt(u / 0.62)
    for i in range(NP):
        a = i * 2.39996; h = -0.9 + 1.8 * (i + 0.5) / NP; q = math.sqrt(1 - h * h); p = PROPS[f"Pf{i}"]
        p.location = (x + r * sp * q * math.cos(a), y + r * sp * q * math.sin(a) * 0.8 - 0.15 * r, z + r * sp * h + 0.25 * u)
        p.scale = (max(r * (0.55 + 0.35 * rnd(i)) * g, 1e-3),) * 3; p.rotation_euler = (a, u * 3 + i, 0)
def after(t, key): return t >= PF[key] + 0.06
def pface(obj, e): bpy.data.objects[f"{obj}_face"].data.materials[0] = B.face_mat(e, "prop")
def born(t, key, d=0.35):
    """0 -> 1 with an overshoot: a doodle growing out of its poof"""
    u = cl((t - PF[key] - 0.04) / d); return u * (1 + 0.35 * math.sin(u * math.pi))
def draw_arm(ch, t, sp=1.0, base=70, side="R"):
    w = math.sin(t * 17 * sp) * 7; v = math.cos(t * 23 * sp) * 7
    a = (10, base + w) if side == "R" else (base + w, 10)
    pose(ch, arms=a, arms_out=(4, -12 + v) if side == "R" else (-12 + v, 4), head=(8, 6 * math.sin(t * 3)))
def grip(k, ch, side="R", rx=-35, ry=0, s=1.0, dz=0.1, dy=-0.06):
    h = hand(ch, side); put(k, h.x, h.y + dy, h.z + dz, rx, ry, 0, s)
def hat(ch):
    ch["target"] = None; bpy.context.view_layer.update(); m = ch["neck"].matrix_world; p = PROPS["Hat"]
    p.location = m @ Vector((0, 0, 0.56)); p.rotation_euler = m.to_euler(); p.scale = (ch["root"].scale.z,) * 3
def pieces(k, n):
    """show only the first n (float) doodle strokes on paper k"""
    q = sorted((x for x in bpy.data.objects[f"P_{k}"].children if "_d" in x.name), key=lambda x: int(x.name.split("_d")[1]))
    for i, x in enumerate(q): x.scale = (max(cl(n - i), 1e-3),) * 3
def scr(x, y, z, t, rz=0.0, s=1.0, wag=1.0, walkk=0.0, nod=0.0):
    put("Scr", x, y, z, 0, 0, rz, s); o = bpy.data.objects
    o["ScrTail"].rotation_euler = (-0.3, 0.7 * math.sin(t * 18) * wag, 0); o["ScrHead"].rotation_euler = (R(nod), R(7 * math.sin(t * 6)), 0)
    for k in range(5): o[f"Scr_l{k}"].rotation_euler[0] = R(walkk * math.sin(t * 16 + k * 1.3))
def cloud(x, y, z, t, s=1.0, rain=True, floor=0.0):
    put("Cloud", x + 0.04 * math.sin(t * 3), y, z, s=s)
    if rain:
        for i in range(ND):
            f = (rnd(i) + t * (1.9 + 0.4 * rnd(i, 3))) % 1.0
            p = PROPS[f"Cloud_drop{i}"]; p.location = (x + (rnd(i, 1) - 0.5) * 1.7 * s, y + (rnd(i, 2) - 0.5) * 0.8 * s, z - 0.15 - f * (z - 0.15 - floor)); p.scale = (2.0, 2.0, 1.4)
def crumbs(t, x, y, z, r=0.7, wide=1.0):
    """eraser crumbs / splinters flying out of (x, y, z)"""
    for i in range(NC):
        f = (rnd(i, 4) + t * 1.8) % 1.0; a = i * 2.4
        put(f"Cb{i}", x + r * wide * (0.3 + f) * math.cos(a), y - 0.3 + r * 0.6 * (0.3 + f) * math.sin(a), max(0.06, z + r * (0.9 * f - 2.0 * f * f)), a * 40, f * 300, a * 57, min(1.0, 0.12 + 0.88 * r) * (1 - 0.3 * f))
def dragon(t, x=DX, y=DY, rz=0.0, s=1.0, nod=0.0, turn=0.0, jaw=8.0, neck=0.0, wob=1.0, tail=1.0, wings=1.0, head=1.0, flap=1.0, body=1.0):
    """parts shrink to nothing with tail / wings / head / body"""
    o = bpy.data.objects; q = math.sin(t * 5.5) * wob; put("Dr", x, y, 0, 0, 2.6 * q, rz, s)
    o["DrBody"].scale = (body * (1 + 0.025 * q), body, body * (1 - 0.03 * q)); o["DrNeck"].rotation_euler = (R(neck), R(-4 * q), R(turn * 0.4)); o["DrHead"].rotation_euler = (R(nod), R(6 * math.sin(t * 5.5 + 1) * min(wob, 1.5)), R(turn * 0.6))
    o["DrHead"].scale = (max(head, 1e-3),) * 3; o["DrNeck"].scale = (max(cl(head * 2), 1e-3),) * 3; o["DrJaw"].rotation_euler[0] = R(jaw)
    for sx in (-1, 1): w = o[f"DrW{sx}"]; w.scale = (max(wings, 1e-3),) * 3; w.rotation_euler = (0, R(sx * (-18 + 20 * math.sin(t * 8)) * flap), R(sx * 14))
    for k in range(5): e = o[f"DrT{k}"]; e.rotation_euler = (0, R(-6 - 5 * math.sin(t * 4 + k)), R(-8 + 9 * math.sin(t * 5 + k * 0.8))); e.scale = (max(tail if k == 0 else 1.0, 1e-3),) * 3
def chomp(t, hits):
    """jaw angle: wide open, shut at each hit"""
    j = 30
    for h in hits:
        u = t - h
        if -0.2 < u < 0: j = min(j, 30 * cl(-u / 0.2))
        elif 0 <= u < 0.3: j = min(j, 30 * sm(u / 0.3))
    return j
def er(t, x, y, z=0.0, rz=0.0, s=1.0, ry=0.0, e="happy", k="Er"):
    put(k, x, y, z, 0, ry, rz, s); pface(k, e)
def hop(t, ts, xs):
    """ground position and height (0..1) along hops: lands at ts[i] on xs[i]"""
    if t <= ts[0]: return xs[0], 0.0
    for i in range(1, len(ts)):
        if t < ts[i]:
            u = (t - ts[i - 1]) / (ts[i] - ts[i - 1]); return tuple(a + (b - a) * u for a, b in zip(xs[i - 1], xs[i])), 4 * u * (1 - u)
    return xs[-1], 0.0
def mia_table(t, e="smile", x=0.0, drawing=True):
    """Mia on a stool behind the kitchen table"""
    M = CH["mia"]; put("Stool", KIT + x, 1.42, 0); place(M, KIT + x, 1.42, 0.46, face=(KIT + x, -3, 1)); expr(M, e)
    if drawing: draw_arm(M, t, 1.0, 62)
    else: pose(M, arms=(70, 70), arms_out=(18, 18), head=(-4, 6 * math.sin(t * 7)))
    return M
def table_paper(k, n=99, x=0.0, y=0.62): put(f"P_{k}", KIT + x, y, TT + 0.012, -90, 0, 0, 1.0); pieces(k, n)
def box(x, y, z, rz=0.0, s=1.0, only=("CrR", "CrO", "CrG", "CrB", "CrW")):
    put("Box", x, y, z, 0, 0, rz, s); a = R(rz)
    for i, k in enumerate(only):
        d = (-0.14 + 0.07 * i) * s; put(k, x + d * math.cos(a), y + d * math.sin(a), z + 0.24 * s, 0, 5 * math.sin(i * 2.1), rz, s)
def numtxt(s):
    cu = bpy.data.objects["Num_txt"].data
    if cu.body != s: cu.body = s
def feet(on):
    for h in ("Stache_ft-1", "Stache_ft1"): bpy.data.objects[h].hide_render = not on
def little(ch):
    ch["root"].scale = (0.55,) * 3

# ---------------- frame state ----------------
def state(f):
    t = f / FPS; n, t0 = shot_of(t)
    _state(t, n, t0); cheat_to_camera()

def _state(t, n, t0):
    hide_all(); C = CH; o = bpy.data.objects; u = t - t0
    L, M, G, T = (C[k] for k in ("leo", "mia", "gp", "tea"))
    if n >= 34: o["Mail"].scale = (1e-3,) * 3          # eaten for good
    if n >= 35:
        for k in range(5): o[f"Fen{k}"].scale = (1e-3,) * 3
    if n in (1, 2, 4):    # everything you draw / comes to life / it pops right off the paper. Poof!
        k, key = ("Duck", "duck") if n < 3 else ("Flower", "flower"); X, Y = -9.3 if n < 3 else 8.0, 12.0
        put("Easel", X + 0.55, Y, 0.02); put(f"P_{k}", X + 0.55, Y - 0.08, 1.14, -4, 0, 0, 1.15); done = after(t, key)
        if done: pieces(k, 0)
        elif n == 1: pieces(k, 6.2 * cl((t + 0.25) / 1.25))
        place(L, X - 0.4, Y - 0.05, 0.02, face=(X + 0.6, Y - 1.6, 1)); L["target"] = None
        if not done: draw_arm(L, t, 1.0, 82, "L"); expr(L, "grin"); grip("CrO" if n < 3 else "CrP", L, "L", -30, 40)
        else: pose(L, arms=(50, 50), arms_out=(35, 35), head=(-4, 0)); expr(L, "shock")
        g = born(t, key)
        if done and n < 3: put("Duck", X + 0.5, Y - 0.75 - 0.3 * cl((t - 1.42) / 0.4), 0.02 + 0.95 * math.sin(cl((t - 1.42) / 0.62) * math.pi), 0, 0, 14 * math.sin(t * 12), 1.75 * g)
        if done and n == 4: put("Flw", X + 0.5, Y - 0.85, 0.02 + 0.5 * math.sin(cl((t - 4.94) / 0.4) * math.pi), 0, 8 * math.sin(t * 14), 0, 1.05 * g); pface("Flw", "grin")
        poof(t, key, X + 0.55, Y - 0.5, 1.0, 0.62); cam((X + 0.15, Y - 3.7, 1.35), (X + 0.12, Y, 1.05), 28, t, t0, 0.08)
    elif n == 3:  # You see, the second you finish a drawing,
        X, Y = 8.0, 12.0; put("P_Flower", X, Y, 1.3, 0, 0, 0, 1.5); q = 0.6 + 5.4 * cl(u / 1.5); pieces("Flower", q); d = D.DRAW["Flower"][min(5, int(q))]
        put("CrP", X + d[2] * 1.5 + 0.12 + 0.05 * math.sin(t * 40), Y - 0.2, 1.3 + d[3] * 1.5 - 0.2 + 0.04 * math.cos(t * 33), 25, -32, 0, 1.7); put("Easel", X, Y + 0.1, 0.02)
        cam((X + 0.1, Y - 1.75, 1.42), (X, Y, 1.28), 30, t, t0, 0.12)
    elif n == 5:  # And it never, ever goes away.
        X, Y = 8.0, 12.0; place(L, X, Y, 0.02, face=(X, Y - 5, 1)); sulk(L, t, 0, "neutral" if t < 5.9 else "worried"); j = abs(math.sin(t * 9))
        put("Flw", X + 0.72, Y - 0.15, 0.02 + 0.12 * j, 0, 7 * math.sin(t * 9), -22, 1.1); pface("Flw", "grin"); put("Duck", X - 0.72, Y - 0.25, 0.02 + 0.1 * (1 - j), 0, 0, 25, 1.7)
        cam((X, Y - 3.4, 1.2), (X, Y, 0.95), 28, t, t0, 0.14)
    elif n == 6:  # So nobody here draws much.
        for i, (k, x, v) in enumerate((("f0", -1.9, 0.75), ("f3", 1.7, -0.75))):
            q = x + v * u; place(C[k], q, 14.4 - 0.6 * i, 0.0, face=(q + v * 5, 13, 1)); walk(C[k], t + i, 0.9); expr(C[k], "worried")
        cam((0.2, 9.9, 1.45), (0.0, 16, 1.75), 27, t, t0, 0.12)
    elif n == 7:  # Kids color with their eyes shut,
        for i, (k, x, y) in enumerate((("f1", -1.0, -0.6), ("f4", 0.6, -0.6), ("f2", 2.2, -0.6), ("f3", -1.0, 0.95), ("f5", 0.6, 0.95))):
            place(C[k], CLS + x, y, 0, face=(CLS + x, -6, 1)); draw_arm(C[k], t + i * 0.7, 1.0, 58, "RL"[i % 2]); C[k]["neck"].rotation_euler = (R(-6), 0, R(14 * math.sin(t * 4 + i))); expr(C[k], "happy" if i % 2 else "sleep")
            if i < 3: put(f"P_Scrib{i}", CLS + x, y - 0.5, 0.75, -90, 0, 4 * i - 4, 0.85); pieces(f"Scrib{i}", 3 + 2.6 * u); grip(("CrR", "CrB", "CrG")[i], C[k], "RL"[i % 2], 25, 0, 0.95, -0.05, -0.05)
        cam((CLS - 0.2, -4.1, 2.0), (CLS - 0.2, -0.4, 1.0), 26, t, t0, 0.1)
    elif n == 8:  # so nothing ever gets finished.
        k = C["f4"]; place(k, CLS + 0.6, -0.55, 0, face=(CLS + 0.6, -6, 1)); draw_arm(k, t, 1.3, 58); k["neck"].rotation_euler = (R(-10), 0, R(10 * math.sin(t * 5))); expr(k, "happy")
        put("P_Scrib3", CLS + 0.6, -1.12, 0.75, -90, 0, 0, 0.95); pieces("Scrib3", 4 + 5 * u); grip("CrB", k, "R", 25, 0, 1.0, -0.05, -0.05); cam((CLS + 0.75, -2.55, 1.75), (CLS + 0.58, -0.8, 0.98), 29, t, t0, 0.12)
    elif n == 9:  # The art teacher only lets us draw rocks,
        place(T, CLS - 1.05, 2.3, 0, face=(CLS - 0.6, -3, 1)); pose(T, arms=(10, 10), arms_out=(112 + 6 * math.sin(t * 9), 6), head=(-3, 5 * math.sin(t * 5))); expr(T, "grin")
        put("Rock", CLS + 0.6, -1.15, 0.73, 0, 0, 6 * math.sin(t * 6), 1.0); pface("Rock", "neutral"); cam((CLS + 0.3, -3.9, 1.75), (CLS - 0.1, 2.8, 1.45), 29, t, t0, 0.08)
    elif n in (10, 11):  # and my grandpa once doodled a mustache on a poster.
        done = after(t, "stache"); place(G, -20.95, 15.0, WZ, face=(-19.8, 12, 1)); o["PosF"].data.materials[0] = B.face_mat("smile" if not done else "shock", "prop"); feet(done)
        if not done:
            draw_arm(G, t, 0.9, 112, "L"); expr(G, "grin"); grip("CrP", G, "L", -20, 0, 1.0, 0.12); put("Stache", -20, 15.86, 1.73, s=1.0 * cl((t - 12.6) / 0.35))
        else: pose(G, arms=(60, 60), arms_out=(30, 30)); expr(G, "shock"); q = cl((t - 13.7) / 0.32); put("Stache", -20 + 0.2 * q, 15.86 - 1.3 * q, 1.73 - 1.6 * q * q, 0, 0, 0, 1.0 + 0.2 * q)
        poof(t, "stache", -20, 15.4, 1.8, 0.5); cam((-20.3, 11.1, 1.8), (-20.35, 16, 1.65), 28, t, 12.02, 0.1)
    elif n == 12:  # It's still following him around.
        X = -12 + 1.25 * u; place(G, X, 15.6, WZ, face=(X + 4, 14.4, 1)); walk(G, t, 0.95, 26); expr(G, "worried"); G["neck"].rotation_euler = (0, 0, R(-22 * abs(math.sin(t * 3)))); feet(True)
        put("Stache", X - 1.0, 15.2, WZ + 0.26 * abs(math.sin(t * 10)), 0, 12 * math.sin(t * 10), 25, 1.35); cam((X - 0.3, 11.5, 1.35), (X - 0.4, 15.6, 1.05), 27, t, t0, 0.04)
    elif n == 13:  # But me? I loved drawing.
        X, Y = 8.0, 12.0; place(L, X, Y, 0.02, face=(X, Y - 5, 1)); pose(L, arms=(0, 82), arms_out=(8, -4), head=(-3, 6 * math.sin(t * 7))); expr(L, "grin" if t < 16.0 else "happy"); grip("CrR", L, "R", -5, 10 * math.sin(t * 8), 1.25, 0.17)
        cam_head(L, 2.1, 6, 30, t, t0, 0.14, lz=-0.12)
    elif n in (14, 15):  # When I was little, I drew a dog. Poof! That's Scribbles.
        X, Y = BED + 1.1, -0.1; done = after(t, "dog"); place(L, X - 0.4, Y + 0.45, 0.02, face=(X, Y - 3, 0.5)); little(L)
        put("P_Dog", X + 0.2, Y - 0.35, 0.03, -90, 0, 0, 0.95); pieces("Dog", 0 if done else 9 * cl((t - 16.5) / 1.35))
        if not done: draw_arm(L, t, 1.0, 45, "L"); L["root"].rotation_euler[0] = R(14); expr(L, "happy"); grip("CrB", L, "L", 25, 20, 0.8, -0.04)
        else: pose(L, arms_out=(120, 120), head=(-4, 0)); expr(L, "grin" if t > 18.3 else "shock"); g = born(t, "dog"); scr(X + 0.45, Y - 0.05, 0.02 + 0.35 * math.sin(cl((t - 18.0) / 0.4) * math.pi), t, -12, 0.95 * g)
        poof(t, "dog", X + 0.35, Y - 0.2, 0.45, 0.5); cam((X + 0.05, Y - 2.9, 1.3), (X + 0.02, Y, 0.5), 28, t, t0, 0.08)
    elif n == 16:  # He has five legs,
        X, Y = BED + 1.1, -0.1; scr(X, Y, 0.02, t, 62, 1.25, walkk=16, nod=-4); cam((X + 0.2, Y - 2.9, 0.75), (X + 0.18, Y, 0.45), 29, t, t0, 0.14)
    elif n == 17:  # because I couldn't count yet.
        X, Y = BED + 1.1, -0.1; place(L, X, Y + 0.2, 0.02, face=(X, Y - 4, 0.5)); little(L); pose(L, arms=(95, 95), arms_out=(-14, -14), head=(10, 14 * math.sin(t * 7))); expr(L, "worried" if t < 20.6 else "happy")
        scr(X + 0.62, Y + 0.25, 0.02, t, -18, 0.95); cam((X + 0.2, Y - 1.9, 0.95), (X + 0.18, Y, 0.62), 29, t, t0, 0.1)
    elif n == 18:  # Then, on my tenth birthday,
        put("Cake", KIT + 0.25, 0.6, TT, s=0.42); place(L, KIT - 0.45, 1.5, 0, rz=0.0); cheer(L, t, 0, "grin"); hat(L); place(G, KIT + 1.05, 1.7, 0, face=(KIT + 0.4, -3, 1)); q = math.sin(t * 16); pose(G, arms=(70 + 12 * q, 70 + 12 * q), arms_out=(-14 + 10 * q, -14 + 10 * q)); expr(G, "happy")
        put("Num", KIT + 0.25, 0.6, TT + 0.93, 0, 0, 8 * math.sin(t * 4), 0.36); numtxt("10"); cam((KIT + 0.1, -2.5, 1.55), (KIT + 0.1, 1, 1.25), 26, t, t0, 0.1)
    elif n == 19:  # my little sister Mia found my crayons.
        mia_table(t, "grin", 0, False); box(KIT - 0.02, 0.92, TT); a = 74 + 8 * math.sin(t * 9); pose(M, arms=(a, a), arms_out=(4, 4), head=(6, 7 * math.sin(t * 5))); cam((KIT + 0.1, -0.75, 1.5), (KIT, 1.2, 1.12), 29, t, t0, 0.16)
    elif n == 20:  # First, she drew a cloud.
        mia_table(t, "smile"); table_paper("Cloud", 8 * cl(u / 1.2)); grip("CrP", M, "R", 25, 0, 0.9, -0.03, -0.1); cam((KIT + 0.25, -0.75, 1.9), (KIT, 0.95, 0.98), 29, t, t0, 0.12)
    elif n == 21:  # Poof! A purple cloud
        table_paper("Cloud", 0 if after(t, "cloud") else 9); mia_table(t, "grin", 0, False); q = sm((t - 25.55) / 0.5)
        if after(t, "cloud"): cloud(KIT, 0.95, 1.2 + 1.05 * q, t, 0.95 * born(t, "cloud"), False)
        poof(t, "cloud", KIT, 0.7, 1.15, 0.5); cam((KIT + 0.1, -2.3, 1.6), (KIT, 1, 1.5), 27, t, t0, 0.08)
    elif n == 22:  # raining grape juice all over the kitchen.
        cloud(KIT - 0.05, 1.0, 2.45, t, 1.15, True, 0.5); mia_table(t, "happy", 0.35, False); q = 14 * math.sin(t * 10); pose(M, arms_out=(140 + q, 140 - q), head=(-12, 0)); place(L, KIT - 0.62, 1.45, 0, rz=0.1); pose(L, arms=(6, 6), arms_out=(28, 28), head=(4, 6 * math.sin(t * 20))); expr(L, "sad"); hat(L)
        cam((KIT - 0.05, -2.35, 1.55), (KIT - 0.05, 1, 1.45), 26, t, t0, 0.08)
    elif n == 23:  # Then she drew a cat.
        mia_table(t, "happy", 0, False); pose(M, arms=(88, 88), arms_out=(8, 8), head=(0, 6 * math.sin(t * 7))); h = hand(M, "R"); h2 = hand(M, "L"); put("P_Cat", KIT, h.y - 0.1, (h.z + h2.z) / 2 - 0.12, 0, 3 * math.sin(t * 9), 0, 0.72); cam((KIT + 0.08, -0.6, 1.3), (KIT, 1.0, 1.13), 29, t, t0, 0.12)
    elif n in (24, 25):  # Poof! It had twelve teeth. / And it ate our toaster.
        X, Y = KIT + 0.75, 2.42; g = born(t, "cat"); w = sm((t - 31.0) / 0.2) - sm((t - 31.45) / 0.2)
        if after(t, "cat"): put("TCat", X - (0.18 if n == 25 else 0), Y - 0.02, 0.96 + 0.18 * math.sin(cl((t - 29.36) / 0.35) * math.pi), 0, 4 * math.sin(t * 13), 5 if n == 24 else 8 + 26 * w, 1.1 * g)
        q = sm((t - 31.15) / 0.28)
        if t < 31.42: put("Tst", X + 0.5 - 0.45 * q, Y - 0.06 - 0.24 * q, 0.96 + 0.3 * q, 0, -20 * q, 0, 1.0 - 0.75 * q)
        poof(t, "cat", X, Y - 0.1, 1.3, 0.5); poof(t, 31.44, X - 0.08, Y - 0.35, 1.3, 0.16)
        if n == 24: cam((X + 0.12, Y - 2.0, 1.42), (X + 0.08, Y, 1.27), 28, t, t0, 0.3)
        else: cam((X + 0.15, Y - 1.85, 1.4), (X + 0.13, Y, 1.24), 28, t, t0, 0.08)
    elif n == 26:  # Then she drew the biggest thing she knew,
        put("P_Dragon", HM, -1.6, 0.03, -90, 0, 0, 2.6); pieces("Dragon", 2 + 7 * cl(u / 1.3)); place(M, HM + 0.35 - 0.3 * math.sin(t * 4), -0.6, 0.02, face=(HM, -5, 0)); draw_arm(M, t, 1.2, 38); M["root"].rotation_euler[0] = R(10); M["neck"].rotation_euler[0] = R(-16); expr(M, "grin"); grip("CrO", M, "R", 25, 0, 1.3, -0.06); cam((HM + 0.3, -4.5, 2.6), (HM, -1.2, 0.35), 27, t, t0, 0.1)
    elif n == 27:  # a dragon.
        put("P_Dragon", HM, -1.6, 0.03, -90, 0, 0, 2.6); put("CrO", HM + 0.65, -2.25, 0.08, 90, 0, 35, 1.3); q = 0.012 * math.sin(t * 60); cam((HM + 0.1 + q, -3.5, 2.5), (HM, -1.75, 0.0), 28, t, t0, 0.5)
    elif n in (28, 29):  # Poof! It was as tall / as our house.
        g = born(t, "drag", 0.4)
        if after(t, "drag"): dragon(t, s=max(g, 0.01), jaw=16 if n == 29 else 34, nod=-8 if n == 28 else 0, turn=20 * math.sin(t * 2.4))
        place(M, HM - (1.5 if n == 28 else 0.75), -0.6, 0.02, rz=R(175)); pose(M, arms_out=(150, 150) if n == 28 else (60, 60), head=(-22, 0)); place(L, HM + 1.45, -0.7, 0.02, rz=R(168)); pose(L, arms_out=(55, 55), head=(-18, 0))
        poof(t, "drag", DX, DY - 0.6, 2.4, 2.9)
        if n == 28: cam((HM + 0.2, -5.6, 1.3), (HM - 0.1, 4, 2.75), 24, t, t0, 0.04)
        else: cam((HM + 1.0, -6.6, 1.4), (HM + 0.9, 5, 2.8), 24, t, t0, 0.08)
    elif n in (30, 31):  # Orange. / Wobbly. And
        if n == 30: dragon(t, wob=0.4, jaw=8, nod=20, neck=6); cam((DX + 0.9, DY - 5.6, 2.6), (DX, DY - 0.9, 3.7), 27, t, t0, 0.1)
        else: dragon(t * 1.7, wob=3.2, jaw=20); cam((HM + 0.2, -4.2, 1.3), (DX + 0.3, 4, 2.55), 25, t, t0, 0.05)
    elif n == 32:  # very, very hungry.
        dragon(t, nod=18, neck=12, jaw=22 + 14 * math.sin(t * 13), wob=0.6, turn=10 * math.sin(t * 5)); cam((DX + 0.35, DY - 5.3, 3.5), (DX, DY - 1.4, 4.1), 30, t, t0, 0.14)
    elif n == 33:  # It ate the mailbox. Crunch!
        MX, MY = HM - 3.2, 1.2; k = sm((t - 38.1) / 0.5); dragon(t, x=HM - 2.9, y=5.6, neck=30 + 26 * k, nod=20 - 2 * k, jaw=chomp(t, (38.76,)) + 4, wob=0.5)
        if t > 38.76: o["Mail"].scale = (1e-3,) * 3; crumbs(t, MX, MY - 0.4, 1.3, 1.0)
        else: o["Mail"].rotation_euler = (0, 0.05 * math.sin(t * 40) * k, 0)
        cam((MX + 2.1, -3.6, 1.6), (MX + 0.35, 3, 1.95), 25, t, t0, 0.05)
    elif n == 34:  # It ate the fence. Crunch, crunch!
        k = sm((t - 39.6) / 0.5); q = sm((t - 40.4) / 0.25); dragon(t, x=HM + 1.95 + 0.9 * q, y=5.7, neck=30 + 27 * k, nod=20 - 2 * k, jaw=chomp(t, (40.26, 40.77)) + 4, wob=0.5)
        for i in range(5):
            if t > (40.26 if i < 3 else 40.77): o[f"Fen{i}"].scale = (1e-3,) * 3
        if t > 40.26: crumbs(t, HM + 2.0 + 0.9 * q, 0.8, 1.1, 1.0)
        cam((HM + 1.1, -3.7, 1.5), (HM + 2.2, 3, 1.9), 25, t, t0, 0.05)
    elif n == 35:  # Then it looked down...
        k = sm((t - 41.35) / 0.45); dragon(t, neck=4 + 18 * k, nod=-6 + 38 * k, jaw=10, wob=0.4); cam((DX + 0.5, DY - 5.0, 1.0), (DX, DY - 1.2, 4.3), 28, t, t0, 0.1)
    elif n == 36:  # at Mia.
        place(M, HM - 0.2, -1.2, 0.02, rz=0.0); pose(M, arms_out=(12, 12 + 40 * abs(math.sin(t * 9))), head=(-26, 0)); expr(M, "smile"); cam((HM - 0.1, -2.9, 2.6), (HM - 0.2, -1.1, 0.6), 29, t, t0, 0.12)
    elif n == 37:  # I grabbed the crayon box.
        place(L, HM + 1.0, -2.6, 0.02, rz=0.0); pose(L, arms=(62, 62), arms_out=(-6, -6), head=(12, 6 * math.sin(t * 13))); expr(L, "shock"); h = hand(L, "R"); h2 = hand(L, "L"); box((h.x + h2.x) / 2, h.y - 0.12, h.z - 0.2, 4 * math.sin(t * 22), 0.95); dragon(t, turn=-14, nod=10, jaw=16); cam((HM + 1.15, -5.0, 1.55), (HM + 0.95, -2.4, 1.2), 28, t, t0, 0.14)
    elif n in (38, 39, 40):  # Red, broken. Blue, broken. Green, broken.
        k, tb = (("CrR", 44.61), ("CrB", 45.75), ("CrG", 46.6))[n - 38]; X, Y = HM + 1.0, -2.6; place(L, X, Y, 0.02, rz=0.0); br = t >= tb; q = sm((t - tb) / 0.12)
        pose(L, arms=(92, 92), arms_out=(-20 + 10 * q, -20 + 10 * q), head=(4, 4 * math.sin(t * 9))); expr(L, "worried" if not br else ("shock" if n < 40 else "sad")); h = hand(L, "R"); h2 = hand(L, "L"); cx, cy, cz = (h.x + h2.x) / 2, h.y - 0.17, h.z - 0.04
        if not br: put(k, cx, cy, cz, 0, 90, 0, 1.75)
        else: put(f"{k}_1", cx - 0.05 - 0.05 * q, cy, cz - 0.02, 0, 90 - 38 * q, 0, 1.75); put(f"{k}_2", cx + 0.05 + 0.05 * q, cy, cz - 0.02, 0, 90 + 38 * q, 0, 1.75)
        cam((X + (-0.45, 0.5, 0.05)[n - 38], Y - (2.05, 1.95, 1.75)[n - 38], 1.42), (X, Y, 1.22), 29, t, t0, 0.12)
    elif n == 41:  # Only one crayon left.
        X, Y = HM + 1.0, -2.6; box(X, Y, 0.02, 8, 1.6, only=()); put("CrW", X + 0.05, Y, 0.44, 0, 6 * math.sin(t * 10) * (1 - cl(u)), 8, 1.7); cam((X + 0.25, Y - 1.75, 1.0), (X, Y, 0.42), 30, t, t0, 0.25)
    elif n == 42:  # White. White doesn't even show up on paper!
        X, Y = HM + 1.0, -2.6; place(L, X, Y, 0.02, rz=0.0); pose(L, arms=(20, 82), arms_out=(18, 6), head=(3, -8 + 5 * math.sin(t * 8))); expr(L, "neutral" if t < 48.7 else ("shock" if math.sin(t * 13) > 0 else "worried")); grip("CrW", L, "R", 0, 4, 1.25, 0.17, -0.06); cam_head(L, 2.05, -4, 30, t, t0, 0.12, lz=-0.1)
    elif n in (43, 44):  # I drew a sword. Nothing. / I drew a shield. Nothing.
        X, Y = HM + 1.0, -2.6; tn = 50.97 if n == 43 else 52.39; place(L, X, Y, 0.02, rz=0.0)
        if t < tn - 0.05: put("P_Blank", X + 0.02, Y - 0.62, 0.86, -58, 0, 0, 0.95); draw_arm(L, t, 1.5, 62); L["neck"].rotation_euler = (R(16), 0, 0); expr(L, "angry"); grip("CrW", L, "R", 25, 0, 1.3, 0.02, -0.1)
        else: pose(L, arms=(86, 86), arms_out=(4, 4), head=(6, 5 * math.sin(t * 9))); expr(L, "sad" if n == 43 else "shock"); h = hand(L, "R"); put("P_Blank", X, h.y - 0.12, h.z - 0.16, 0, 3 * math.sin(t * 15), 0, 0.95)
        cam((X + (0.35 if n == 43 else -0.35), Y - 2.5, 1.5), (X, Y - 0.2, 1.05), 29, t, t0, 0.1)
    elif n == 45:  # The dragon opened its mouth.
        dragon(t, neck=22, nod=14, jaw=6 + 42 * sm((t - 52.95) / 0.7), wob=0.4); cam((DX + 0.3, DY - 6.0, 2.6), (DX, DY - 2, 3.75), 30, t, t0, 0.2)
    elif n in (46, 47):  # Mia was right under it. Five! Four! Three!
        X = DX; k = 0.4 * cl((t - 54.82) / 1.1); dragon(t, neck=44 + 12 * k, nod=14 + 4 * k, jaw=46, wob=0.25, flap=0.4)
        place(M, X + 0.1, 0.45, 0.02, rz=0.0); pose(M, arms_out=(16, 16), head=(-18, 0)); expr(M, "smile" if n == 46 else "worried")
        if n == 47:
            c, ts = ("5", 54.82) if t < 55.1 else (("4", 55.1) if t < 55.38 else ("3", 55.38)); numtxt(c); put("Num", X + 1.15, -1.2, 0.5, 0, 0, 0, 0.85 * (1 + 0.5 * math.exp(-(t - ts) * 12)))
        cam((X + 1.0, -4.5, 1.0), (X + 0.1, 1.5, 1.95), 25, t, 53.91, 0.06)
    elif n in (48, 49):  # Wait. Drawings never go away. / Unless something rubs them out.
        X, Y = HM + 1.0, -2.6; place(L, X, Y, 0.02, rz=0.0); pose(L, arms=(10, 82), arms_out=(10, 6), head=(-4 if n == 48 else 0, 10 if n == 49 else 0)); expr(L, "shock" if n == 48 else ("neutral" if t < 57.9 else "grin")); (grip("CrW", L, "R", 0, 0, 1.25, 0.17, -0.06) if n == 49 else pose(L, arms=(12, 12), arms_out=(14, 14), head=(-4, 3 * math.sin(t * 9))))
        if n == 48: cam_head(L, 1.75, 5, 31, t, t0, 0.2, lz=-0.08)
        else:   # a thought board: a little eraser rubs a scribble away
            q = cl((t - 57.4) / 0.15); put("Idea", X + 0.1, Y + 0.1, 2.3, s=0.8 * q); put("P_Scrib4", X + 0.02, Y + 0.02, 2.32, s=0.85 * q); a = 0.2 * math.sin(t * 14); pieces("Scrib4", 8 - 8 * cl((t - 57.75) / 0.5)); er(t, X + 0.12 + a, Y - 0.12, 2.08, 0, 0.16 * q, 12 * math.sin(t * 14)); cam((X + 0.05, Y - 3.1, 1.7), (X + 0.03, Y, 1.7), 28, t, t0, 0.08)
    elif n == 50:  # And you know what color an eraser is?
        X, Y = HM + 1.0, -2.6; place(L, X, Y, 0.02, rz=0.0); pose(L, arms=(10, 88), arms_out=(10, 4), head=(0, -10)); expr(L, "grin"); grip("CrW", L, "R", 0, 5 * math.sin(t * 6), 1.3, 0.17, -0.06); cam_head(L, 1.95, -8, 30, t, t0, 0.14, lz=-0.12)
    elif n == 51:  # White.
        X, Y = HM + 1.0, -2.6; put("CrW", X, Y, 1.5, 0, 12 + 10 * math.sin(t * 5), 40 * u, 3.4); cam((X, Y - 1.9, 1.35), (X, Y, 1.52), 30, t, t0, 0.35)
    elif n == 52:  # So I drew the biggest eraser in the world.
        X, Y = HM + 1.6, -1.9; put("P_Blank", X, Y, 0.03, -90, 0, 0, 2.6); place(L, X - 0.25 + 0.5 * math.sin(t * 6), Y + 0.75, 0.04, rz=0.0); draw_arm(L, t, 1.7, 40); L["root"].rotation_euler[0] = R(20); expr(L, "angry" if t < 61.2 else "grin"); L["neck"].rotation_euler = (R(-8), 0, 0); grip("CrW", L, "R", 25, 0, 1.6, -0.06, -0.1); cam((X + 0.3, Y - 3.0, 2.3), (X, Y + 0.3, 0.6), 27, t, t0, 0.12)
    elif n == 53:  # Poof! It hopped off the paper.
        X, Y = HM + 1.6, -1.6; put("P_Blank", X, Y, 0.03, -90, 0, 0, 2.6); place(L, X - 1.75, Y - 0.6, 0.02, face=(X - 0.6, -8, 1)); pose(L, arms_out=(140, 140) if t > 62.4 else (50, 50), head=(-8, 0)); expr(L, "grin" if t > 62.4 else "shock"); g = born(t, "eras", 0.4)
        if after(t, "eras"): er(t, X, Y, 0.02 + 0.8 * math.sin(cl((t - 62.55) / 0.4) * math.pi) + 0.45 * math.sin(cl((t - 62.95) / 0.35) * math.pi), -6, 1.4 * g, 0, "grin")
        poof(t, "eras", X, Y, 1.5, 1.5); cam((X - 0.4, Y - 5.4, 1.5), (X - 0.45, Y, 1.55), 26, t, t0, 0.06)
    elif n == 54:  # Squeak. Squeak. Squeak.
        (x, y), z = hop(t, (63.2, 63.54, 64.05, 64.45), ((HM + 2.9, -3.2), (HM + 2.6, -2.0), (HM + 2.3, -0.3), (HM + 2.1, 1.3))); er(t, x, y, 0.02 + 0.9 * z, 150, 1.35, 6 * math.sin(t * 9)); dragon(t, x=DX - 0.6, turn=26, nod=16, neck=8, jaw=24); cam((HM + 1.2, -6.6, 1.9), (HM + 0.9, 3, 2.3), 24, t, t0, 0.08)
    elif n == 55:  # The dragon's tail? Gone.
        k = 1 - sm((t - 65.35) / 0.4); dragon(t, turn=30, nod=18, jaw=12, tail=k, wob=0.6); q = 0.45 * math.sin(t * 26); er(t, DX + 2.6 + q - 0.8 * (1 - k), DY - 1.0, 0.05, -10, 1.0, 22 * q, "grin")
        if t < 66.0: crumbs(t, DX + 2.4, DY - 0.9, 0.9, 1.0)
        cam((DX + 2.6, DY - 6.6, 1.7), (DX + 1.5, DY, 1.75), 26, t, t0, 0.07)
    elif n == 56:  # Its wings? Gone.
        k = 1 - sm((t - 66.75) / 0.4); dragon(t, turn=16, nod=8, jaw=14, tail=0, wings=k, wob=0.6); q = math.sin(t * 24); er(t, DX - 2.0 + 0.25 * q, DY - 0.9, 2.2 + 0.25 * math.cos(t * 24), 8, 0.85, 10 * q, "grin")
        if t < 67.35: crumbs(t, DX - 1.6, DY - 0.9, 3.4, 0.9)
        cam((DX - 0.5, DY - 7.0, 2.3), (DX - 0.2, DY, 3.0), 26, t, t0, 0.07)
    elif n == 57:  # Its big, hungry mouth? Gone.
        k = 1 - sm((t - 68.05) / 0.45); b = 1 - sm((t - 68.6) / 0.35)
        if b > 0.02: dragon(t, neck=16, nod=10, jaw=40 if t < 67.9 else 10, tail=0, wings=0, head=k, wob=0.5, body=b)
        q = math.sin(t * 25); zz = 3.1 - 3.05 * sm((t - 68.5) / 0.35); er(t, DX + 0.9 + 0.55 * q * (t < 68.9) - 0.8 * (1 - b), DY - 2.9, zz, -6, 0.8, 10 * q * (t < 68.9), "grin")
        if 67.8 < t < 69.0: crumbs(t, DX + 0.2, DY - 2.9, 3.8 if t < 68.55 else 1.4, 1.1)
        poof(t, "gone", DX, DY - 0.5, 1.2, 1.5); cam((DX + 0.4, DY - 7.6, 2.2), (DX + 0.1, DY - 1, 2.8), 27, t, t0, 0.05)
    elif n == 58:  # Then it rubbed out the grape cloud,
        k = 1 - sm((t - 69.95) / 0.35); cloud(KIT + 0.25, 1.1, 2.35, t, max(k, 0.01), k > 0.5, 0.8); q = math.sin(t * 25); er(t, KIT - 0.55 + 0.25 * q + 0.35 * (1 - k), 0.75, 1.35 + 0.1 * math.cos(t * 25), 0, 0.5, 14 * q, "grin"); poof(t, "ccloud", KIT + 0.25, 0.9, 2.2, 0.35)
        if t < 70.3: crumbs(t, KIT + 0.1, 0.8, 2.1, 0.45)
        mia_table(t, "grin", 0.55, False); cam((KIT + 0.05, -2.3, 1.6), (KIT, 1, 1.65), 27, t, t0, 0.07)
    elif n == 59:  # and the cat,
        X, Y = KIT + 0.75, 2.42; k = 1 - sm((t - 70.65) / 0.3); put("TCat", X, Y - 0.02, 0.96, 0, 5 * math.sin(t * 20), 8, 1.1 * k); q = math.sin(t * 25); er(t, X - 0.42 + 0.12 * q + 0.3 * (1 - k), Y - 0.35, 0.97, 0, 0.32, 14 * q, "grin"); crumbs(t, X - 0.1, Y - 0.35, 1.3, 0.25); cam((X + 0.05, Y - 1.95, 1.42), (X, Y, 1.28), 28, t, t0, 0.1)
    elif n == 60:  # and we got our toaster back.
        X, Y = KIT + 0.3, 0.55; put("Tst", X, Y, TT, s=1.2 * born(t, "toast", 0.25)); q = sm((t - 71.85) / 0.12)
        for sx in (-1, 1): o[f"TstTo{sx}"].location.z = 0.24 + 0.4 * q * abs(math.cos(cl((t - 71.97) / 0.5) * 1.57)) + 0.08 * q
        place(L, KIT - 0.35, 1.4, 0, rz=0.1); pose(L, arms_out=(125, 125) if t > 71.8 else (30, 30), head=(0, 8)); expr(L, "grin" if t > 71.7 else "shock"); mia_table(t, "grin", 0.5, False); poof(t, "toast", X, Y - 0.1, 1.0, 0.4); cam((KIT + 0.1, -2.0, 1.5), (KIT + 0.05, 1, 1.12), 27, t, t0, 0.1)
    elif n == 61:  # Mia hugged me so hard,
        X, Y = HM + 0.3, -1.5; q = sm(u / 0.3); w = 3 * math.sin(t * 22); place(L, X, Y, 0.02, rz=R(8)); pose(L, arms=(35, 118), arms_out=(-10, 14), head=(2 + w, 8)); expr(L, "happy" if t < 73.1 else "shock"); L["root"].rotation_euler[1] = R(-4 * q + w * 0.5)
        place(M, X + 0.95 - 0.48 * q, Y - 0.16, 0.02, rz=R(-66)); pose(M, arms=(86, 86), arms_out=(6, 6), head=(-8, 22)); expr(M, "happy"); grip("CrW", L, "R", 0, 0, 1.4, 0.14, -0.08); cam((X + 0.3, Y - 2.75, 1.15), (X + 0.15, Y, 0.92), 28, t, t0, 0.12)
    elif n == 62:  # my crayon snapped in half.
        X, Y = HM + 0.3, -1.5; br = t >= 73.9; q = sm((t - 73.9) / 0.14); place(L, X, Y, 0.02, rz=0.0); pose(L, arms=(0, 86), arms_out=(8, 6), head=(4, -12)); expr(L, "happy" if not br else "shock"); h = hand(L, "R"); px, py, pz = h.x, h.y - 0.06, h.z + 0.17
        if not br: put("CrW", px, py, pz, 0, 3 * math.sin(t * 50), 0, 1.3)
        else: v = t - 73.9; put("CrW_1", px, py, pz, 0, -6 * q, 0, 1.3); put("CrW_2", px - 0.12 * v, py, pz + 0.04 + 1.15 * v - 2.0 * v * v, 0, -300 * v, 0, 1.3)
        cam_head(L, 1.95, -10, 30, t, t0, 0.08, lz=-0.12)
    elif n in (63, 64):  # Now every kid in town keeps a white crayon in their pocket. / Just in case.
        ks = (("f1", -1.5, 3.4), ("f4", -0.5, 3.0), ("leo", 0.45, 2.6), ("f2", 1.4, 3.1), ("f3", 0.0, 4.1)); k = sm((t - 75.95) / 0.3)
        for i, (c, x, y) in enumerate(ks):
            ch = C[c]; place(ch, YARD + x, y, 0.06 * abs(math.sin(t * 7 + i)) * (n == 64), rz=0.1 * x); a = 12 + 138 * k + (6 * math.sin(t * 8 + i) if k > 0.9 else 0); pose(ch, arms=(0, a), arms_out=(6, 8), head=(-3 * k, 5 * math.sin(t * 3 + i))); expr(ch, ("grin", "happy", "smile")[i % 3])
            if t > 75.7: grip(f"Wk{i}", ch, "R", 0, 5 * math.sin(t * 8 + i), 1.25, 0.17, -0.06)
        if n == 63: cam((YARD + 0.1, -1.2, 1.4), (YARD, 3.2, 1.15), 25, t, t0, 0.08)
        else: cam((YARD + 0.5, 0.35, 1.25), (YARD + 0.42, 2.8, 1.25), 28, t, t0, 0.14)
    elif n in (65, 66, 67):  # And Mia? / She only draws erasers now, / and every time she picks up a crayon,
        X, Y = BED + 1.0, 0.3; place(M, X, Y, 0.02, rz=0.0)
        for i, (x, y, s) in enumerate(((-0.75, 0.25, 0.4), (0.78, 0.15, 0.34), (0.42, 0.85, 0.45))):
            if n > 65 or i < 2: er(t, X + x, Y + y, 0.02 + 0.16 * abs(math.sin(t * 8 + i * 1.1)), -x * 18, s, 8 * math.sin(t * 8 + i), ("grin", "happy", "smile")[i], f"Er{i}")
        if n < 67: put("P_Blank", X, Y - 0.6, 0.03, -90, 0, 0, 1.0); draw_arm(M, t, 1.2, 40); M["root"].rotation_euler[0] = R(14); expr(M, "smile" if n == 65 else "grin"); grip("CrW", M, "R", 25, 0, 1.0, -0.04, -0.06); M["neck"].rotation_euler[0] = R(-8)
        else: k = sm((t - 80.55) / 0.3); pose(M, arms=(6, 30 + 105 * k), arms_out=(8, 0), head=(0, -8)); expr(M, "grin"); grip("CrR", M, "R", 0, 6 * math.sin(t * 9), 1.3, 0.14, -0.08)
        if n == 65: cam((X + 0.1, Y - 2.5, 1.3), (X, Y, 0.55), 28, t, t0, 0.1)
        elif n == 66: cam((X - 0.5, Y - 2.9, 0.9), (X + 0.05, Y, 0.6), 28, t, t0, 0.1)
        else: cam((X + 0.1, Y - 2.0, 0.95), (X, Y, 0.78), 29, t, t0, 0.14)
    elif n == 68:  # Scribbles hides under the bed.
        X = BED - 1.8; k = sm((t - 81.7) / 0.55); shiver = 0.012 * math.sin(t * 55) * (t > 82.5); scr(X + 1.9 * (1 - k) + shiver, -0.6 + 0.95 * k, 0.02, t, -70 * (1 - k), 0.8, wag=0.2, walkk=30 * (1 - k), nod=6); cam((X + 0.3, -2.5, 0.6), (X + 0.08, 0.3, 0.52), 28, t, t0, 0.18)
