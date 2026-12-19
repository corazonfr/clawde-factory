# "In This Town: Whatever You Call Someone, They Turn Into It" - scene build + per-frame state, timed to voice/words.json
# (Adam, true 1.35x pitched, 86.0 s). Run inside Blender (town/tools/bl.py): build() once, then state(f) before each frame.
# First person: the narrator is Leo. poof(t, key, ...) hides every swap behind a burst of puffs; bub(...) is a speech bubble.
import sys, math, importlib
sys.path.insert(0, r"D:/clawde-factory/town/engine")
importlib.invalidate_caches()
import blocky as B, sets as S
importlib.reload(B); importlib.reload(S)
import bpy
from mathutils import Vector

FPS = 24
END = 86.8
TOTAL = int(round(END * FPS))
MARKER = "Goat_body"
PF = dict(duck=2.1, unduck=5.34, honey=8.72, snail=11.66, star=14.95, pump=23.66, goat=29.86, gp=63.27, mia=66.52, drv=70.02, ungoat=71.4, brave=75.75,
          balle=77.38, big=78.86, sunday=83.95)
SHOTS = [0.0, 1.8, 2.64, 3.9, 5.2, 5.62, 7.15, 7.8, 8.92, 10.28, 11.5, 12.2, 13.65, 15.35, 16.65, 17.65, 18.8, 19.8, 21.24, 22.0, 23.55, 24.07, 25.82, 27.08,
         28.15, 29.75, 30.9, 32.78, 34.08, 35.55, 36.25, 36.95, 38.33, 39.2, 39.95, 41.95, 42.72, 44.36, 46.4, 48.2, 48.64, 49.95, 50.88, 51.4, 52.3,
         53.88, 54.7, 55.95, 56.96, 57.88, 59.58, 60.6, 61.78, 63.85, 64.53, 65.28, 65.8, 66.45, 68.0, 69.25, 70.9, 72.05, 73.75, 75.48, 77.05, 78.6, 79.76, 81.1, 82.3, 84.48]
HITS = [(v, 0.5) for v in PF.values()] + [(39.62, 0.9), (41.06, 0.6), (41.34, 0.6), (41.6, 0.7), (42.3, 0.5), (48.22, 0.5), (50.9, 0.5), (53.9, 0.6), (56.98, 0.6), (66.5, 1.2)]

def sm(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
def cl(x): return max(0.0, min(1.0, x))
def rnd(i, k=0): return (math.sin(i * 127.1 + k * 311.7) * 43758.5453) % 1.0

# ---------------- places ----------------
KIT, SQ, YARD = 300.0, 500.0, 700.0
WZ = 0.1                              # top of the sidewalk
GX, GY = -18.0, 6.9                   # grandpa's spot on the near sidewalk (road behind him)
LX, LY = 0.0, 16.0                    # town law sign
FX = YARD + 1.9                       # finish line
SZ = 0.36                             # top of the stump under the hammer

LEO = dict(shirt="#e2453c", pants="#2f4f8a", skin="#f3c9a3", hair="#3a2a20", hair_style="fringe", top="hoodie", kid=True)
CAST = {
    "leo": ("Leo", LEO, 0.78),
    "mia": ("Mia", dict(shirt="#f2cf4a", pants="#f2cf4a", skin="#f3c9a3", hair="#3a2a20", hair_style="bun", top="sweater", accent="#ffffff", sole="#f4f4f4"), 0.42),
    "gp": ("Grandpa", dict(shirt="#4f8a6a", pants="#6b5a44", skin="#f3c9a3", hair="#eceae4", hair_style="fringe", top="sweater", accent="#f2dfb0"), 1.0),
    "dad": ("Dad", dict(shirt="#3f6fb5", pants="#3d3d44", skin="#f3c9a3", hair="#3a2a20", hair_style="fringe", top="jacket", accent="#f4f1ea"), 1.0),
    "mom": ("Mom", dict(shirt="#5dbf8a", pants="#3d3d44", skin="#f3c9a3", hair="#7a4a2a", hair_style="long", top="dress", accent="#f4f1ea"), 1.0),
    "mail": ("Mail", dict(shirt="#6fa8dc", pants="#2f3f6a", skin="#b9805a", hair="#1d1a22", hair_style="cap", top="jacket", accent="#2f4f9a"), 1.0),
    "mayor": ("Mayor", dict(shirt="#5a2f6a", pants="#3a2348", skin="#e0a77f", hair="#1d1a22", hair_style="hat", top="jacket", accent="#f2cf4a"), 1.0),
    "coach": ("Coach", dict(shirt="#f08a2c", pants="#3d3d44", skin="#8a5a3c", hair="#f4f1ea", hair_style="cap", top="tee", accent="#3f9a5a"), 1.0),
    "drv": ("Driver", dict(shirt="#e8c45a", pants="#4a4d55", skin="#ffd9b8", hair="#c8501e", hair_style="curly", top="jacket", accent="#c8302c"), 1.0),
}
FOLKS = [("#5d9a5a", "#4a4d55", "#8a5a3c", "#1d1a22", "long", "tee"), ("#9a6ad5", "#6b4a2a", "#e0a77f", "#3a2a20", "spiky", "hoodie"),
         ("#e08ab0", "#3b5b9a", "#f3c9a3", "#c9a441", "bun", "jacket"), ("#c8643a", "#2f4f8a", "#b9805a", "#1d1a22", "spiky", "tee"),
         ("#3fb0c0", "#3d3d44", "#ffd9b8", "#7a4a2a", "curly", "sweater"), ("#e8c45a", "#5d3a7a", "#8a5a3c", "#2a201a", "long", "dress")]
for i in range(6):
    sh, pa, sk, ha, hs, tp = FOLKS[i]
    CAST[f"f{i}"] = (f"Folk{i}", dict(shirt=sh, pants=pa, skin=sk, hair=ha, hair_style=hs, top=tp, accent=["#f4f1ea", "#f2cf4a", "#e2453c", "#3f9fd5"][i % 4]), 0.78 if i % 3 == 1 else 1.0)
BASE = {n: s for (n, kw, s) in CAST.values()}
NP = 16
BUBS = {"duck": ("YOU SILLY\nDUCK!", 1.5, 0.75), "back": ("I TAKE IT\nBACK!", 1.5, 0.75), "honey": ("THANKS,\nHONEY!", 1.5, 0.75), "snail": ("HURRY UP,\nSNAILS!", 1.6, 0.75),
        "star": ("YOU'RE\nA STAR!", 1.4, 0.75), "coffee": ("WHERE'S MY\nCOFFEE?", 1.65, 0.75), "goat": ("OLD GOAT!", 1.6, 0.45), "brave": ("I'M BRAVE!", 1.65, 0.45), "balle": ("I'M A\nBALLERINA!", 1.65, 0.75),
        "baa": ("BAA?", 0.9, 0.45), "quack": ("QUACK?", 1.15, 0.45)}
MOVERS = ["Goat", "Pump", "Duck", "Jar", "Sn0", "Sn1", "Sn2", "Star", "Stars", "Car", "Crate", "Tutu", "Cape", "Cup", "Dog", "Hat", "Leaf", "Sunday", "Tue", "CBeard", "Tuft"] \
    + [f"Mir{k}" for k in range(6)] + [f"Pf{k}" for k in range(NP)] + [f"Bub_{k}" for k in BUBS]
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
    pole = B.mat("metalGrey", "#8d949c", 0.25); wood = B.mat("wood", "#8a5a34", 0.6); hay = B.mat("hay", "#e0b84a", 0.9); red = B.mat("calRed", "#c8302c", 0.5); white = B.mat("trim_#ffffff", "#ffffff", 0.5)
    # street
    B.ground(st)
    for i, x in enumerate(range(-50, 41, 10)):
        B.house(st, x, 23, 7, 6, 4.2 + (i % 3) * 0.8, ["#f2d27a", "#9fc6e8", "#f4a3a3", "#c7e3a6", "#e8b98a", "#9fc6e8", "#b9a6e0"][i % 7], ["#a8453a", "#4a5a7a", "#6a4a3a"][i % 3], face=-1)
    for x in range(-45, 36, 10): B.tree(st, float(x), 19.5, 0.9)
    for sx in (-1, 1): B.block(f"LawPole{sx}", (0.1, 0.1, 2.5), (LX + sx * 0.95, LY + 0.08, 1.25), 0.02, pole, coll=st)
    sign("LawTop", "TOWN LAW", (LX, LY, 2.6), size=0.34, board=(2.4, 0.07, 0.5), bg="#c8302c", fg="#ffffff", coll=st)
    sign("LawSign", "NO\nNICKNAMES", (LX, LY, 1.85), size=0.36, board=(2.4, 0.07, 0.92), bg="#f4f1ea", fg="#1d1a22", coll=st)
    for k, x in enumerate((-4.5, 5.5)): S.lamp_post(f"SLamp{k}", x, 15.4, energy=170)
    # pumpkin day stall on the near sidewalk
    for sx in (-1, 1): B.block(f"PdPole{sx}", (0.1, 0.1, 2.7), (GX - 2.6 + sx * 1.05, GY + 1.0, 1.35), 0.02, wood, coll=st)
    sign("PdSign", "PUMPKIN\nDAY!", (GX - 2.6, GY + 0.95, 2.5), size=0.42, board=(2.3, 0.06, 1.05), bg="#f0801e", fg="#ffffff", coll=st)
    for k, (x, y, z, s) in enumerate(((-3.3, 0.7, 0.42, 1.0), (-2.6, 0.75, 0.42, 1.15), (-1.95, 0.7, 0.4, 0.9), (-2.95, 0.75, 0.95, 0.9), (-2.25, 0.75, 0.95, 0.95))):
        S.pumpkin(f"PdP{k}", loc=(GX + x, GY + y, z), s=s).rotation_euler[2] = k * 1.3
    B.block("PdHay", (2.2, 0.7, 0.16), (GX - 2.6, GY + 0.72, 0.16), 0.04, hay, coll=st)
    # town square: the Pumpkin Smash
    S.town_hall(SQ); S.giant_hammer("Ham", SQ + 3.0, 0.3)
    B.block("Stump", (1.0, 1.0, SZ), (SQ, 0.0, SZ / 2), 0.06, wood, coll=st); B.block("StumpTop", (0.86, 0.86, 0.02), (SQ, 0.0, SZ), 0.0, B.mat("stumpTop", "#d9b07a", 0.7), coll=st)
    for sx in (-1, 1): B.block(f"SmPole{sx}", (0.14, 0.14, 5.2), (SQ + sx * 2.6, 4.9, 2.6), 0.02, wood, coll=st)
    sign("SmSign", "PUMPKIN\nSMASH!", (SQ, 4.85, 4.7), size=0.8, board=(5.3, 0.08, 1.9), bg="#f0801e", fg="#ffffff", coll=st)
    for k, (x, y, s) in enumerate(((-3.6, 1.6, 1.3), (-4.2, 0.9, 1.0), (-3.3, 0.8, 0.9), (4.5, 1.5, 1.2), (4.2, 2.4, 1.0))): S.pumpkin(f"SmP{k}", loc=(SQ + x, y, 0.27 * s), s=s).rotation_euler[2] = k * 1.7
    B.block("CntPole", (0.12, 0.12, 3.8), (SQ - 2.15, 1.9, 1.9), 0.02, pole, coll=st)
    sign("Cnt", "5", (SQ - 2.15, 1.8, 3.72), size=1.15, board=(1.15, 0.08, 1.2), bg="#14162a", fg="#ffd23a", coll=st)
    dm = bpy.data.materials["ink_#ffd23a"].node_tree.nodes["Principled BSDF"]; dm.inputs["Emission Color"].default_value = (*B.srgb("#ffd23a"), 1); dm.inputs["Emission Strength"].default_value = 1.0
    # kitchen, school race track
    S.kitchen(KIT); S.schoolyard(YARD)
    for n in o:
        if n.name.startswith(("yard_post", "yard_rail", "yard_hoop", "yard_board", "kit_pancake", "kit_butter", "kit_plate")): n.hide_render = True
    for k in range(5): B.block(f"Lane{k}", (14, 0.07, 0.01), (YARD - 2.0, -0.6 + k * 1.0, 0.006), 0, white, coll=st)
    for x in (-1.2, 1.2): B.block(f"FinPole{x}", (0.12, 0.12, 2.8), (FX + x, 4.5, 1.4), 0.02, pole, coll=st)
    sign("Finish", "FINISH", (FX, 4.4, 2.5), size=0.62, board=(2.7, 0.06, 0.85), bg="#1d1a22", fg="#ffffff", coll=st)
    for k in range(10): B.block(f"FinLine{k}", (0.3, 0.5, 0.012), (FX + 0.3 * (k % 2), -0.8 + 0.5 * k, 0.01), 0, B.mat("catEye", "#2a2a1a", 0.2), coll=st)
    # moving props
    S.goat("Goat"); S.pumpkin("Pump", face=True); S.duck("Duck"); S.honey_jar("Jar"); S.star_man("Star"); S.stars("Stars"); S.car("Car", "#3f9fd5"); S.tutu("Tutu"); S.cape("Cape"); S.dog("Dog")
    for k, cc in enumerate(("#e2453c", "#3f9fd5", "#5dbf8a")): S.snail(f"Sn{k}", cc)
    for k, cc in enumerate(("#9a6ad5", "#e2453c", "#3f9fd5", "#5dbf8a", "#f08a2c", "#f7a6c9")): S.hand_mirror(f"Mir{k}", cc)
    B.block("Crate", (0.7, 0.6, 0.45), (0, -500, -60), 0.03, wood, coll=pr)
    mg = B.empty("Cup", (0, -500, -60), coll=pr)
    B.block("Cup0", (0.26, 0.26, 0.28), (0, 0, 0.14), 0.04, red, mg, pr); B.block("Cup1", (0.2, 0.2, 0.02), (0, 0, 0.28), 0.0, B.mat("coffeeBrown", "#4a2a1a", 0.3), mg, pr); B.block("Cup2", (0.12, 0.06, 0.05), (0.18, 0, 0.22), 0.02, red, mg, pr); B.block("Cup3", (0.05, 0.06, 0.18), (0.23, 0, 0.14), 0.02, red, mg, pr); B.block("Cup4", (0.12, 0.06, 0.05), (0.18, 0, 0.07), 0.02, red, mg, pr)
    ht = B.empty("Hat", (0, -500, -60), coll=pr); tan = B.mat("hatTan", "#c98a4a", 0.8)
    B.block("HatT", (0.4, 0.36, 0.22), (0, 0, 0.1), 0.05, tan, ht, pr); B.block("HatB", (0.62, 0.56, 0.04), (0, 0, 0), 0.015, tan, ht, pr); B.block("HatR", (0.42, 0.38, 0.07), (0, 0, 0.05), 0.01, red, ht, pr)
    lf = B.empty("Leaf", (0, -500, -60), coll=pr)
    B.block("Leaf0", (0.2, 0.14, 0.03), (0.05, 0, 0.03), 0.012, B.mat("leaf", "#3f9a3c", 0.8), lf, pr).rotation_euler[1] = -0.3; B.block("Leaf1", (0.05, 0.05, 0.1), (-0.04, 0, 0.04), 0.015, B.mat("stem", "#3f9a3c", 0.8), lf, pr)
    tf = B.empty("Tuft", (0, -500, -60), coll=pr)
    for k in range(16):
        a = k * 2.4; r = 0.05 + 0.017 * k; B.block(f"Tuft{k}", (0.06, 0.03, 0.3 + 0.2 * rnd(k)), (r * math.cos(a), r * math.sin(a), 0.16), 0.01, B.mat(("tuftA", "tuftB")[k % 2], ("#3f9a3c", "#58b848")[k % 2], 0.8), tf, pr).rotation_euler = (0.22, 0, a)
    bd = B.empty("CBeard", (0, -500, -60), coll=pr)
    for k, (w, z) in enumerate(((0.4, 0), (0.34, -0.2), (0.26, -0.4), (0.16, -0.6))): B.block(f"CB{k}", (w, 0.12, 0.24), (0, 0, z), 0.05, B.mat("hair_#eceae4", "#eceae4", 0.6), bd, pr)
    for n, tx in (("Sunday", "SUNDAY"), ("Tue", "TUESDAY")):
        sign(n, tx, (0, -500, -60), size=0.2, board=(1.1, 0.05, 0.75), bg="#f4f1ea", fg="#1d1a22", coll=pr); B.block(f"{n}Top", (1.14, 0.08, 0.18), (0, 0, 0.4), 0.02, red, o[n], pr)
    for k, (tx, w, h) in BUBS.items():
        sign(f"Bub_{k}", tx, (0, -500, -60), size=0.25, board=(w, 0.04, h), bg="#ffffff", fg="#1d1a22", coll=pr)
        B.block(f"Bub_{k}_tail", (0.2, 0.035, 0.2), (0, 0.004, -h / 2), 0.01, B.mat("sign_#ffffff", "#ffffff", 0.6), o[f"Bub_{k}"], pr).rotation_euler[1] = math.radians(45)
        for q in o[f"Bub_{k}"].children: q.visible_shadow = False
    pm = B.mat("puff", "#ffffff", 0.9, emit=0.35)
    for k in range(NP): B.block(f"Pf{k}", (1, 1, 1), (0, -500, -60), 0.36, pm, coll=pr, segs=4).visible_shadow = False
    B.world_sky(); B.sun(az=30, el=48, strength=2.9); B.render_setup(1080, 1920, 8)
    for k, (n, kw, s) in CAST.items(): B.character(n, **kw)
    cc = B.col("Cast"); o["Mia_neck"].scale = (1.45,) * 3; nk = o["Grandpa_neck"]; wh = B.mat("hair_#eceae4", "#eceae4", 0.6)
    for sx in (-1, 1): B.block(f"GpMo{sx}", (0.13, 0.05, 0.055), (sx * 0.06, -0.225, 0.195), 0.02, wh, nk, cc).rotation_euler[1] = 0.3 * sx
    B.block("CoachWh", (0.1, 0.07, 0.07), (0, -0.2, 1.25), 0.02, red, o["Coach"], cc)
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
    o["Ham"].rotation_euler = (0, math.radians(26), 0); goat_pose(0)
    for sx in (-1, 1): o[f"GpMo{sx}"].rotation_euler[1] = 0.3 * sx

DAY = dict(hor="#cfe8ff", top="#4a90e2", s=1.35, sun=2.9, sunc="#fff4e2", exp=-0.35)
NIGHT = dict(hor="#3a4c96", top="#101a48", s=1.15, sun=1.25, sunc="#a9bcff", exp=0.28)
def bsdf(m): return bpy.data.materials[m].node_tree.nodes["Principled BSDF"]
def set_world(night):
    a = NIGHT if night else DAY; o = bpy.data.objects; nt = bpy.context.scene.world.node_tree
    rp = next(n for n in nt.nodes if n.type == "VALTORGB"); bg = next(n for n in nt.nodes if n.type == "BACKGROUND")
    rp.color_ramp.elements[0].color = (*B.srgb(a["hor"]), 1); rp.color_ramp.elements[1].color = (*B.srgb(a["top"]), 1)
    bg.inputs["Strength"].default_value = a["s"]; o["Sun"].data.energy = a["sun"]; o["Sun"].data.color = B.srgb(a["sunc"])
    bpy.context.scene.view_settings.exposure = a["exp"]
    for k in range(2): o[f"SLamp{k}_light"].data.energy = 170 if night else 0
    bsdf("lampGlow").inputs["Emission Strength"].default_value = 4.0 if night else 0.2
    w = bsdf("window"); w.inputs["Emission Color"].default_value = (*B.srgb("#ffcf7a"), 1); w.inputs["Emission Strength"].default_value = 1.1 if night else 0.0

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
def bub(k, x, y, z, t=0.0, t0=-1.0, s=1.0):
    """speech bubble k pops up at t0"""
    p = PROPS[f"Bub_{k}"]; u = cl((t - t0) / 0.14); s *= u * (1 + 0.25 * math.sin(u * math.pi))
    p.location = (x, y, z); p.scale = (max(s, 1e-3),) * 3; p.rotation_euler = (0, 0.03 * math.sin(t * 5), 0)
def goat_pose(t, walk=0.0, head=(0, 0), jaw=0.0, tongue=0.0, sp=1.0):
    o = bpy.data.objects; p = math.sin(t * 15 * sp) * walk
    for k in range(4): o[f"Goat_l{k}"].rotation_euler[0] = math.radians(p if k in (0, 3) else -p)
    o["Goat_neck"].rotation_euler = (math.radians(head[0]), 0, math.radians(head[1])); o["Goat_jaw"].rotation_euler[0] = math.radians(jaw)
    o["Goat_tongue"].scale = (1, tongue, 1) if tongue > 0 else (0.01,) * 3
def goat(x, y, z, t, rz=0.0, s=1.0, **kw):
    """rz in degrees: 0 faces the camera side (-y), 90 faces +x"""
    g = PROPS["Goat"]; g.location = (x, y, z); g.rotation_euler = (0, 0, math.radians(rz)); g.scale = (s,) * 3; goat_pose(t, **kw)
def chew(t): return 9 + 9 * math.sin(t * 17)
def pface(obj, e): bpy.data.objects[f"{obj}_face"].data.materials[0] = B.face_mat(e, "prop")
def pump(x, y, z, e="worried", rz=0.0, roll=0.0, s=1.0):
    p = PROPS["Pump"]; p.location = (x, y, z); p.scale = (s,) * 3; p.rotation_euler = (0, roll, math.radians(rz)); pface("Pump", e)
def carry(ch, e="shock"):
    """the pumpkin hugged in front of the chest"""
    for a, s in zip(ch["arms"], (-1, 1)): a.rotation_euler = (math.radians(-62), 0, math.radians(s * 10))
    ch["target"] = None; r = ch["root"]; s = r.scale.z; a = r.rotation_euler[2]
    p = Vector(r.location) + Vector((math.sin(a), -math.cos(a), 0)) * (0.52 * s + 0.1) + Vector((0, 0, 1.02 * s))
    pump(p.x, p.y, p.z, e, rz=math.degrees(a) * 0.55, s=0.78)
def ham(a): bpy.data.objects["Ham"].rotation_euler = (0, math.radians(a), 0)
def hcount(t):
    """the hammer ratchets up with every number, then falls and stops just above Mia"""
    a, c = 20.0, "5"
    for ts, to, n in ((48.22, 28, "5"), (50.9, 35, "4"), (53.9, 42, "3"), (56.98, 49, "2"), (65.3, 52, "1")):
        if t >= ts: a += (to - a) * sm((t - ts) / 0.22); c = n
    if t >= 65.55: a = 52 - 49 * cl((t - 65.55) / 0.97) ** 2.6
    if t >= 66.52: a = 3 + 5 * math.exp(-(t - 66.52) * 4) * abs(math.sin((t - 66.52) * 12))
    ham(a); cu = bpy.data.objects["Cnt_txt"].data
    if cu.body != c: cu.body = c
CROWD = [("f0", -1.0, 2.6), ("f2", 0.95, 2.5), ("f4", -0.05, 3.1), ("f5", 1.95, 3.0), ("dad", -1.95, 3.2), ("mom", 2.7, 3.7), ("f3", 0.9, 3.9), ("coach", -1.1, 4.0)]
def square(t, mode="cheer", e="grin", mayor=True, pumpe="worried"):
    """the smash: crowd, mayor on the crate, pumpkin on the stump"""
    hcount(t)
    for i, (k, x, y) in enumerate(CROWD):
        ch = CH[k]; place(ch, SQ + x, y, 0.16 * abs(math.sin(t * 8 + i)) if mode == "cheer" else 0.0, face=(SQ, -2, 1))
        if mode == "cheer": cheer(ch, t, i, e)
        else: idle(ch, t, i); expr(ch, e)
    if mayor:
        PROPS["Crate"].location = (SQ - 1.75, 0.5, 0.22); M = CH["mayor"]; place(M, SQ - 1.75, 0.5, 0.45, face=(SQ - 1.2, -6, 1))
        pose(M, arms=(0, 150 + 12 * math.sin(t * 9)), arms_out=(20, 10), head=(-6, 0)); expr(M, "grin" if mode == "cheer" else e)
    if pumpe: pump(SQ, 0, SZ + 0.26, pumpe, roll=0.05 * math.sin(t * 22))
def cape(ch, t):
    r = ch["root"]; p = PROPS["Cape"]; s = r.scale.z; ch["target"] = None; p.location = Vector(r.location) + Vector((0, 0, 1.42 * s)); p.rotation_euler = (0.22 + 0.1 * math.sin(t * 9), 0, r.rotation_euler[2]); p.scale = (s,) * 3
def mirror(ch, k, t, arm=78):
    """holds a hand mirror up in the right hand and looks into it"""
    pose(ch, arms=(4, arm), arms_out=(5, -10), head=(4, -8 + 4 * math.sin(t * 2 + k))); ch["target"] = None
    p = PROPS[f"Mir{k}"]; p.location = hand(ch, "R") + Vector((0, 0, 0.1)); p.rotation_euler = (0, 0, ch["root"].rotation_euler[2]); p.scale = (ch["root"].scale.z,) * 3
def grandpa(x, y, t, e="smile", z=WZ, face=None):
    G = CH["gp"]; place(G, x, y, z, face=face or (x, y - 5, 1)); idle(G, t); expr(G, e); return G

# ---------------- frame state ----------------
def state(f):
    t = f / FPS; n, t0 = shot_of(t); set_world(n == 14)
    _state(t, n, t0); cheat_to_camera()

def _state(t, n, t0):
    hide_all(); C = CH; o = bpy.data.objects
    L, M, G, D, Mo, Ma, My, Co, Dr = (C[k] for k in ("leo", "mia", "gp", "dad", "mom", "mail", "mayor", "coach", "drv"))
    X, Y = GX, GY
    if n in (1, 2):    # In this town, whatever you call someone, they turn into it. (a woman calls a man a silly duck)
        A, V = C["f2"], C["f3"]; place(A, -5.55, 12.0, face=(-4.2, 9, 1)); pose(A, arms=(0, 88), arms_out=(5, -22), head=(0, 6 * math.sin(t * 8))); expr(A, "grin" if t < 2.2 else "shock")
        if not after(t, "duck"): place(V, -4.2, 12.0, face=(-4.6, 8, 1)); idle(V, t); expr(V, "smile" if t < 1.2 else "shock")
        else: PROPS["Duck"].location = (-4.2, 11.9, 0.02); PROPS["Duck"].scale = (1.9,) * 3; PROPS["Duck"].rotation_euler = (0, 0, 0.2 * math.sin(t * 9))
        bub("duck", -5.05, 11.9, 2.55, t, 0.75); poof(t, "duck", -4.2, 11.9, 0.9, 0.95)
        if n == 1: cam((-4.7, 7.6, 1.6), (-4.85, 12, 1.5), 27, t, t0, 0.08)
        else: cam((-4.5, 8.4, 1.4), (-4.55, 12, 1.15), 27, t, t0, 0.08)
    elif n == 3:  # You see, names stick here. Poof!
        d = PROPS["Duck"]; d.location = (-4.2, 11.9, 0.02); d.scale = (2.2,) * 3; d.rotation_euler = (0, 0, 0.35 * math.sin(t * 6)); bub("quack", -4.2, 12.0, 1.75, t, 3.1, 0.9)
        cam((-4.0, 9.6, 1.1), (-4.2, 12, 1.0), 29, t, t0, 0.1)
    elif n in (4, 5):  # And only the person who said it can take it back.
        A, V = C["f2"], C["f3"]; place(A, -5.55, 12.0, face=(-4.2, 9, 1)); pose(A, arms=(60, 60), arms_out=(18, 18), head=(6, 8 * math.sin(t * 6))); expr(A, "worried" if not after(t, "unduck") else "happy")
        if after(t, "unduck"): place(V, -4.2, 12.0, face=(-4.6, 8, 1)); pose(V, arms=(40, 40), arms_out=(30, 30)); expr(V, "shock")
        else: PROPS["Duck"].location = (-4.2, 11.9, 0.02); PROPS["Duck"].scale = (1.9,) * 3
        bub("back", -5.1, 11.9, 2.55, t, 4.5); poof(t, "unduck", -4.2, 11.9, 0.9, 0.95); cam((-4.7, 7.8, 1.6), (-4.85, 12, 1.45), 27, t, 3.9, 0.08)
    elif n == 6:  # So nobody here uses nicknames. (hands clapped over mouths)
        for i, (k, x0, y, v) in enumerate((("f0", -2.4, 14.6, 1.0), ("f5", 2.6, 14.0, -1.0), ("f1", 1.15, 13.0, 0.5))):
            ch = C[k]; x = x0 + v * (t - t0); place(ch, x, y, face=(x + v * 4, y, 1)); walk(ch, t + i, 0.9); ch["arms"][1].rotation_euler = (math.radians(-128), 0, math.radians(38)); expr(ch, "shock" if i == 2 else "worried")
        cam((0.3, 7.6, 1.6), (0.0, 16, 1.75), 25, t, t0, 0.08)
    elif n == 7:  # Ever.
        cam((0.1, 11.6, 1.9), (0, 16, 2.15), 28, t, t0, 0.5)
    elif n == 8:  # Dad called Mom "honey."
        place(D, KIT - 0.75, 1.65, face=(KIT + 0.5, -2, 1)); pose(D, arms=(70, 70), arms_out=(10, 10)); expr(D, "happy" if t < 8.7 else "shock")
        if not after(t, "honey"): place(Mo, KIT + 0.6, 1.65, face=(KIT - 0.4, -3, 1)); pose(Mo, arms=(62, 20)); expr(Mo, "smile")
        else: PROPS["Jar"].location = (KIT + 0.5, 0.95, 0.79); PROPS["Jar"].scale = (1.2,) * 3; pface("Jar", "shock")
        bub("honey", KIT - 0.45, 1.6, 2.42, t, 8.05, 0.95); poof(t, "honey", KIT + 0.6, 1.5, 1.2, 0.9); cam((KIT + 0.1, -2.6, 1.65), (KIT - 0.05, 1.6, 1.5), 27, t, t0, 0.06)
    elif n == 9:  # She was a jar until Tuesday.
        PROPS["Jar"].location = (KIT + 0.12, 0.5, 0.79); PROPS["Jar"].scale = (1.25,) * 3; PROPS["Jar"].rotation_euler = (0, 0.03 * math.sin(t * 30), 0.1); pface("Jar", "angry")
        place(D, KIT - 0.75, 1.55, face=(KIT, -2, 1)); pose(D, arms=(95, 95), arms_out=(-32, -32), head=(8, 0)); expr(D, "worried")
        if t > 9.55: PROPS["Tue"].location = (KIT + 0.5, 1.9, 1.95); PROPS["Tue"].scale = (0.78 * cl((t - 9.55) / 0.12),) * 3
        cam((KIT + 0.05, -1.75, 1.5), (KIT - 0.05, 1.0, 1.32), 27, t, t0, 0.07)
    elif n in (10, 11):  # Our coach yelled, "Hurry up, you snails!"
        place(Co, YARD - 1.75, 2.3, face=(YARD + 0.5, -2, 1)); pose(Co, arms=(130, 110), arms_out=(-22, -30), head=(-8 + 4 * math.sin(t * 14), 0)); expr(Co, "shock" if t < 11.9 else "worried")
        if not after(t, "snail"):
            for i, k in enumerate(("f1", "f4")):
                x, y = YARD + 0.25 + 1.0 * i - 0.25 * (11.6 - t), 0.9 - 0.6 * i; place(C[k], x, y, face=(x + 3, y - 1.5, 1)); walk(C[k], t + i * 0.3, 1.7, 40); expr(C[k], "grin")
        else:
            for i in range(3): p = PROPS[f"Sn{i}"]; p.location = (YARD - 0.35 + 0.85 * i, 1.4 - 0.75 * i, 0.01); p.rotation_euler = (0, 0, math.radians(35)); p.scale = (1.15,) * 3; pface(f"Sn{i}", "shock")
        bub("snail", YARD - 1.2, 2.2, 2.6, t, 10.95); poof(t, "snail", YARD + 0.5, 0.5, 0.7, 1.25); cam((YARD - 0.1, -4.6, 1.65), (YARD - 0.35, 1.6, 1.4), 25, t, t0, 0.07)
    elif n == 12:  # We're still waiting for them to finish. (the coach has grown a beard)
        for i in range(3):
            p = PROPS[f"Sn{i}"]; p.location = (FX - (1.25, 1.0, 1.75)[i] + 0.16 * (t - t0), (2.9, 1.2, 0.0)[i], 0.01); p.rotation_euler = (0, 0, math.radians(44)); p.scale = (1.15, 1.15 * (1 + 0.06 * math.sin(t * 8 + i)), 1.15); pface(f"Sn{i}", ("happy", "smile", "grin")[i])
        place(Co, FX + 0.35, 2.7, rz=math.radians(-12)); sulk(Co, t, 0, "sleep"); bpy.context.view_layer.update(); PROPS["CBeard"].location = Co["neck"].matrix_world @ Vector((0, -0.2, 0.06)); PROPS["CBeard"].rotation_euler = (0, 0, math.radians(-12))
        cam((FX - 0.5, -4.6, 1.8), (FX - 0.5, 2.2, 1.2), 25, t, t0, 0.07)
    elif n == 13:  # And somebody called the mailman a star.
        up = max(0.0, t - 15.02); A = C["f0"]; place(A, 1.95, 12.2, face=(3.2, 9, 1)); pose(A, arms=(0, 120 if up else 80), arms_out=(5, -15), head=(-20 * cl(up * 4), 0)); expr(A, "grin" if not up else "shock")
        if not after(t, "star"): place(Ma, 3.25, 12.2, face=(2.8, 8, 1)); idle(Ma, t); expr(Ma, "happy")
        else: PROPS["Star"].location = (3.25, 12.3, 1.2 + 26 * up * up); PROPS["Star"].scale = (0.75,) * 3; pface("Star", "shock")
        bub("star", 2.5, 12.1, 2.6, t, 14.15); poof(t, "star", 3.25, 12.1, 1.1, 1.0); cam((2.7, 7.6, 1.5), (2.6, 12.2, 1.55), 26, t, t0, 0.06)
    elif n == 14:  # Now we only see him at night.
        p = PROPS["Star"]; p.location = (1.6, 34, 16.5 + 0.3 * math.sin(t * 3)); p.scale = (2.5,) * 3; p.rotation_euler = (math.radians(-18), 0.12 * math.sin(t * 4), 0); pface("Star", "happy")
        place(L, -0.35, 12.6, rz=math.radians(160)); pose(L, arms_out=(5, 150 + 15 * math.sin(t * 12)), head=(-14, 0)); A = C["f0"]; place(A, 0.75, 12.9, rz=math.radians(185)); pose(A, arms_out=(150 + 15 * math.sin(t * 11), 5), head=(-14, 0))
        cam((0.6, 7.2, 1.5), (0.7, 20, 5.7), 25, t, t0, 0.04); PROPS["Stars"].location = (0.6, 7.2, 1.5)
    elif n == 15:  # But my grandpa?
        grandpa(X, Y, t, "happy"); place(L, X - 0.85, Y - 0.1, WZ, face=(X, Y - 5, 1)); pose(L, arms_out=(5, 62), head=(0, 8)); expr(L, "grin"); cam((X - 0.2, Y - 3.5, 1.65), (X - 0.35, Y, 1.4), 28, t, t0, 0.08)
    elif n == 16:  # Grandpa forgets things. (the mug is on his head)
        grandpa(X, Y, t, "neutral"); pose(G, arms=(60, 0), arms_out=(45, 45), head=(0, 26 * math.sin(t * 6.5))); PROPS["Cup"].location = (X, Y + 0.02, WZ + 2.01); PROPS["Cup"].scale = (1.3,) * 3
        bub("coffee", X + 0.05, Y + 0.2, 3.12, t, 17.75, 0.85); cam((X + 0.1, Y - 3.0, 1.75), (X, Y, 1.85), 28, t, t0, 0.06)
    elif n == 17:  # Then, on Pumpkin Day,
        grandpa(X - 0.75, Y - 0.2, t, "happy"); cam((X - 1.4, Y - 5.4, 1.5), (X - 1.95, Y + 0.6, 1.6), 25, t, t0, 0.12)
    elif n == 18:  # he opened his arms to my baby sister
        grandpa(X, Y, t, "happy", face=(X + 1.5, Y - 1.5, 0.5)); pose(G, arms=(58, 58), arms_out=(42, 42), legs=(16, 16), head=(12, 0)); G["root"].rotation_euler[0] = math.radians(16)
        place(M, X + 1.75 - 0.55 * (t - t0), Y - 0.6, WZ, face=(X, Y - 1.6, 0.5)); walk(M, t, 1.6, 34); expr(M, "grin")
        for a in M["arms"]: a.rotation_euler = (math.radians(-80), 0, 0)
        cam((X + 0.7, Y - 4.0, 1.15), (X + 0.6, Y, 0.95), 27, t, t0, 0.06)
    elif n == 19:  # Mia.
        place(M, X + 0.9, Y - 0.6, WZ, rz=math.radians(-8)); pose(M, arms=(80, 80), arms_out=(12, 12), head=(0, 8 * math.sin(t * 9))); expr(M, "happy"); cam((X + 0.85, Y - 2.2, 0.85), (X + 0.9, Y - 0.6, 0.72), 30, t, t0, 0.12)
    elif n == 20:  # "Come here, my little pumpkin!"
        grandpa(X, Y, t, "grin" if math.sin(t * 13) > 0 else "happy"); pose(G, arms=(62, 62), arms_out=(28, 28), head=(4, 8 * math.sin(t * 5))); cam_head(G, 1.6, 8, 30, t, t0, 0.1, lz=-0.1)
    elif n == 21:  # Poof!
        if not after(t, "pump"): place(M, X + 0.55, Y - 0.7, WZ, rz=0.0); pose(M, arms=(80, 80)); expr(M, "shock")
        else: pump(X + 0.55, Y - 0.7, WZ + 0.26 + 0.25 * abs(math.sin(cl((t - 23.8) * 2.2) * 3.14)), "shock")
        grandpa(X - 0.45, Y, t, "shock" if t > 23.75 else "happy"); pose(G, arms=(50, 50), arms_out=(40, 40), head=(14, -10)); poof(t, "pump", X + 0.55, Y - 0.7, 0.55, 0.8); cam((X + 0.2, Y - 3.6, 1.3), (X + 0.05, Y - 0.2, 1.0), 27, t, t0, 0.05)
    elif n == 22:  # "Grandpa! Take it back!" I yelled.
        pump(X + 0.62, Y - 0.85, WZ + 0.26, "worried", rz=8); place(L, X - 0.25, Y - 0.55, WZ, face=(X - 0.1, Y - 5, 1)); pose(L, arms=(70 + 10 * math.sin(t * 15), 110), arms_out=(15, -10), head=(-5 + 5 * math.sin(t * 15), 0)); expr(L, "shock")
        cam((X + 0.3, Y - 3.5, 1.15), (X + 0.22, Y - 0.5, 0.95), 28, t, t0, 0.08)
    elif n == 23:  # He opened his mouth.
        grandpa(X, Y, t, "neutral" if t < 26.2 else "shock"); pose(G, arms=(0, 100), arms_out=(5, 8), head=(-4, 0)); cam_head(G, 1.35, -6, 31, t, t0, 0.14, lz=-0.1)
    elif n in (24, 25, 26):  # But just then, a car zoomed by. / "Out of the way, you old goat!" / Poof! And the car was gone.
        u = t - t0; x = X - 9 + 9.5 * u if n == 24 else (X + 0.2 + 0.55 * u if n == 25 else X + 2.2 + 13 * u)
        c = PROPS["Car"]; c.location = (x, 10.2, 0.03 * math.sin(t * 40)); c.rotation_euler = (0, 0, math.radians(-90)); place(Dr, x - 0.25, 10.2, 0.45, rz=math.radians(62 if n != 25 else 20))
        pose(Dr, arms=(30, 60) if n != 25 else (20, 120 + 14 * math.sin(t * 13)), arms_out=(10, 20)); expr(Dr, "angry" if n != 25 or math.sin(t * 15) > 0.2 else "shock")
        if n == 24: grandpa(X, Y, t, "shock"); pose(G, arms_out=(40, 40), head=(0, -20)); pump(X + 0.85, Y - 0.7, WZ + 0.26, "worried"); cam((X + 0.6, Y - 5.2, 1.7), (X + 0.5, Y + 1, 1.45), 25, t, t0, 0.04)
        elif n == 25: bub("goat", x + 0.1, 10.1, 3.02, t, 29.0, 0.95); cam((x + 0.5, 5.9, 2.0), (x - 0.1, 10.2, 2.0), 27, t, 99, 0)
        else:
            if not after(t, "goat"): grandpa(X, Y, t, "shock"); pose(G, arms_out=(60, 60))
            else: goat(X, Y, WZ, t, rz=12, head=(-6 if t < 30.4 else 0, 25 * math.sin((t - 30) * 7)), jaw=14)
            pump(X + 0.95, Y - 0.7, WZ + 0.26, "shock"); poof(t, "goat", X, Y, 1.05, 1.05); cam((X + 0.5, Y - 4.6, 1.5), (X + 0.4, Y + 1, 1.2), 26, t, t0, 0.05)
    elif n == 27:  # Now my grandpa was a goat.
        goat(X + 0.4, Y, WZ, t, rz=-14, head=(0, 8 * math.sin(t * 4)), jaw=chew(t) * 0.5); place(L, X - 0.6, Y - 0.1, WZ, face=(X, Y - 4, 1)); pose(L, arms=(112, 112), arms_out=(-18, -18), head=(0, -8)); expr(L, "shock"); bub("baa", X + 0.55, Y + 0.1, 1.85, t, 32.3, 0.9)
        cam((X + 0.0, Y - 3.3, 1.25), (X - 0.05, Y, 1.1), 27, t, t0, 0.08)
    elif n == 28:  # Goats can't take anything back.
        goat(X, Y, WZ, t, rz=0, head=(0, 24 * math.sin(t * 9) if t < 33.7 else 0), jaw=chew(t)); cam((X + 0.25, Y - 2.25, 1.35), (X, Y - 0.4, 1.15), 30, t, t0, 0.1)
    elif n == 29:  # And do you know what goats love to eat? (he turns his head to the pumpkin)
        k = sm((t - 34.45) / 0.6); goat(X - 0.3, Y, WZ, t, rz=10, head=(14 * k, 42 * k), jaw=chew(t) * k); pump(X + 0.62, Y - 0.75, WZ + 0.26, "neutral" if t < 35.0 else "worried"); cam((X + 0.25, Y - 3.1, 1.15), (X + 0.1, Y - 0.4, 0.82), 28, t, t0, 0.08)
    elif n == 30:  # Pumpkins.
        goat(X + 0.5, Y + 0.35, WZ, t, rz=0, head=(12, 0), jaw=chew(t)); pump(X + 0.5, Y - 0.95, WZ + 0.26, "shock", roll=0.05 * math.sin(t * 40)); cam((X + 0.5, Y - 2.75, 0.75), (X + 0.5, Y - 0.6, 0.75), 28, t, t0, 0.2)
    elif n == 31:  # He licked her.
        u = sm((t - 36.3) / 0.5); goat(X - 0.45, Y - 0.75, WZ, t, rz=72, head=(34 - 22 * u, 0), jaw=22, tongue=1.0); pump(X + 0.54, Y - 0.85, WZ + 0.26, "shock", rz=-6, roll=0.12 * u); cam((X + 0.35, Y - 3.0, 0.95), (X + 0.15, Y - 0.8, 0.68), 29, t, t0, 0.1)
    elif n in (32, 33):  # I grabbed Mia, and I ran! The goat ran faster.
        xl = X + 4 + 3.6 * (t - 36.95); gx = xl - 2.1 + 0.75 * max(0, t - 37.7)
        place(L, xl, Y, WZ + 0.07 * abs(math.sin(t * 15)), rz=math.radians(62)); walk(L, t, 1.9, 48); expr(L, "shock"); carry(L, "shock")
        goat(gx, Y + 0.25, WZ + 0.1 * abs(math.sin(t * 15)), t, rz=84, walk=38, head=(6, 0), jaw=20, tongue=0.6)
        if n == 32: cam((xl + 1.1, Y - 4.4, 1.2), (xl - 0.55, Y, 0.95), 25, t, 99, 0)
        else: cam((gx + 1.7, Y - 3.9, 1.0), (gx + 0.95, Y, 0.9), 25, t, 99, 0)
    elif n == 34:  # Then I tripped.
        u = cl((t - 39.22) / 0.4); x = X + 13; place(L, x + 0.5 * u, Y, WZ + 0.18 * u, rz=0); L["root"].rotation_euler = (0, math.radians(84 * u * u), 0); pose(L, arms_out=(150 * u, 150 * u), legs=(20, -20)); expr(L, "shock")
        q = max(0.0, t - 39.35); pump(x + 0.45 + 0.25 * u + 3.3 * q, Y - 0.45, 0.95 + 1.9 * q - 4.9 * q * q if q < 0.55 else 0.36, "shock", roll=q * 7); goat(x - 1.6 + 0.3 * u, Y + 0.3, WZ, t, rz=70, walk=25, jaw=16); cam((x + 0.9, Y - 4.8, 1.25), (x + 0.85, Y, 0.85), 24, t, t0, 0.05)
    elif n == 35:  # And Mia rolled down the street. Bonk! Bonk! Bonk! (off three heads)
        xs = [(39.95, -5.1, 0.35), (40.5, -3.6, 0.35), (41.06, -1.5, 2.2), (41.34, 0.0, 2.2), (41.6, 1.5, 2.2), (42.1, 4.4, 0.6)]; x, z = xs[-1][1], xs[-1][2]; bx = X + 26
        for (ta, xa, za), (tb, xb, zb) in zip(xs, xs[1:]):
            if ta <= t < tb: k = (t - ta) / (tb - ta); x = xa + (xb - xa) * k; z = za + (zb - za) * k + 4 * k * (1 - k) * (0.35 if ta < 41 else 0.55)
        pump(bx + x, Y, z, "shock", roll=(t - t0) * 11)
        for i, (k, dx, tb) in enumerate((("f0", -1.5, 41.06), ("f4", 0.0, 41.34), ("f5", 1.5, 41.6))):
            v = t - tb; sq = 0.22 * math.exp(-v * 7) if v > 0 else 0; place(C[k], bx + dx, Y, WZ, rz=0); C[k]["root"].scale = (1 + sq, 1 + sq, 1 - sq)
            pose(C[k], arms_out=(68, 68) if 0 < v < 0.5 else (8, 8), head=(8 if v > 0 else 0, -30 if v < 0 else 0)); expr(C[k], "neutral" if v < 0 else "shock")
        cx = -2.6 + 2.7 * sm((t - 39.95) / 1.1); cam((bx + cx, Y - 6.2, 1.5), (bx + cx, Y, 1.55), 25, t, 99, 0)
    elif n == 36:  # Right into the town square.
        square(t, "cheer", "grin", pumpe=None); k = cl((t - 41.95) / 0.5); v = max(0, t - 42.45)
        pump(SQ - 3.4 * (1 - k), -0.4 * (1 - k), SZ + 0.26 + 4.8 * k * (1 - k) + (1 - k) * 0.5 + 0.18 * abs(math.sin(v * 14)) * math.exp(-v * 6), "shock", roll=(1 - k) * -7); cam((SQ - 0.2, -6.0, 1.6), (SQ - 0.2, 1, 1.75), 25, t, t0, 0.05)
    elif n == 37:  # Right under a giant hammer.
        square(t, "idle", "smile", pumpe="shock" if t > 43.2 else "worried"); k = sm((t - 42.9) / 0.7); cam((SQ + 0.3, -5.6, 1.0), (SQ + 0.15 + 0.4 * k, 0.2, 0.9 + 1.75 * k), 24, t, t0, 0.03)
    elif n == 38:  # "Time for the Pumpkin Smash!" yelled the mayor.
        square(t, "cheer"); pose(My, arms_out=(140 + 10 * math.sin(t * 8), 140 - 10 * math.sin(t * 8)), head=(-8 + 4 * math.sin(t * 12), 0)); expr(My, "shock" if math.sin(t * 13) > -0.2 else "grin"); cam((SQ - 1.2, -3.6, 1.75), (SQ - 1.45, 0.8, 2.3), 25, t, t0, 0.08)
    elif n == 39:  # And the whole town started to count.
        square(t, "cheer"); cam((SQ + 0.2, -6.6, 1.5), (SQ + 0.1, 2.5, 2.7), 24, t, t0, 0.08)
    elif n in (40, 43, 46, 49):  # Five! Four! Three! Two!
        square(t, "cheer", "shock" if n != 49 else "grin", pumpe={40: "worried", 43: "worried", 46: "sad", 49: "shock"}[n])
        if n == 40: cam((SQ - 1.6, -2.9, 2.5), (SQ - 1.95, 1.8, 3.1), 27, t, t0, 0.2)
        elif n == 43: cam((SQ - 0.3, -5.2, 1.4), (SQ - 0.35, 1.5, 2.35), 25, t, t0, 0.15)
        elif n == 46: cam((SQ - 0.55, -3.3, 0.7), (SQ + 0.15, 0.5, 2.3), 23, t, t0, 0.1)
        else: cam((SQ - 0.5, -4.6, 1.2), (SQ - 0.25, 1.2, 2.45), 24, t, t0, 0.15)
    elif n in (41, 42):  # "Stop! That's my sister!" Nobody heard me.
        square(t, "cheer", mayor=False, pumpe=None); place(L, SQ - 0.2, -2.3, 0.25 * abs(math.sin(t * 9)) if n == 41 else 0, face=(SQ, -8, 1))
        if n == 41: pose(L, arms_out=(140 + 25 * math.sin(t * 17), 140 - 25 * math.sin(t * 17)), head=(-8, 0)); expr(L, "shock"); cam_head(L, 1.9, 4, 28, t, t0, 0.06, lz=-0.1)
        else: pose(L, arms_out=(6, 6), head=(12, 0)); expr(L, "sad"); cam((SQ + 0.1, -5.8, 1.7), (SQ, 0.6, 1.5), 26, t, t0, 0.07)
    elif n in (44, 45):  # "I take it back!" Nothing. I wasn't the one who said it.
        square(t, "idle" if n == 45 else "cheer", "grin", mayor=False, pumpe="sad" if t > 52.2 else "worried"); place(L, SQ - 1.05, -0.95, face=(SQ - 0.6, -6, 1))
        if n == 44: pose(L, arms=(118, 118), arms_out=(-14, -14), head=(-10, -14)); expr(L, "shock"); cam((SQ - 0.35, -3.7, 1.2), (SQ - 0.5, -0.4, 1.0), 27, t, t0, 0.07)
        else: pose(L, arms=(20, 20), arms_out=(38, 38), head=(10, 8 * math.sin(t * 3))); expr(L, "sad"); cam((SQ - 0.6, -3.3, 1.15), (SQ - 0.55, -0.4, 0.95), 28, t, t0, 0.07)
    elif n == 47:  # Only Grandpa could save her.
        square(t, "idle", "smile", mayor=False, pumpe=None); place(L, SQ - 0.2, -2.0, face=(SQ, -6, 1)); k = sm((t - 54.9) / 0.25); pose(L, arms=(0, 60 * k), arms_out=(5, 10), head=(-4, 24 * k)); expr(L, "shock" if k > 0.5 else "worried"); cam_head(L, 1.25, 0, 30, t, t0, 0.1, lz=-0.1)
    elif n == 48:  # And Grandpa was eating a hat.
        goat(SQ + 3.3, -3.6, 0, t, rz=-10, head=(4, 0), jaw=chew(t)); bpy.context.view_layer.update(); m = o["Goat_jaw"].matrix_world @ Vector((0.0, -0.3, 0.0)); PROPS["Hat"].location = m + Vector((0.02, 0, -0.14 + 0.02 * math.sin(t * 17))); PROPS["Hat"].scale = (0.72,) * 3; PROPS["Hat"].rotation_euler = (0.35, 0.3 + 0.12 * math.sin(t * 17), 0.2)
        K = C["f1"]; place(K, SQ + 2.2, -2.9, face=(SQ + 2.6, -8, 1)); pose(K, arms=(140, 140), arms_out=(-20, -20)); expr(K, "shock"); cam((SQ + 3.1, -6.4, 1.2), (SQ + 2.9, -3.6, 1.0), 28, t, t0, 0.08)
    elif n in (50, 51):  # Wait. Whatever you call someone. I'm someone!
        square(t, "cheer", mayor=False, pumpe=None); place(L, SQ - 0.4, -2.2, face=(SQ - 0.4, -8, 1))
        if n == 50: pose(L, arms=(0, 125), arms_out=(5, -25), head=(4, 8 * math.sin(t * 3))); expr(L, "neutral" if t < 58.5 else "worried"); cam_head(L, 1.35, 8, 31, t, t0, 0.16, lz=-0.1)
        else: pose(L, arms=(0, 165), arms_out=(5, 5), head=(-6, 0)); expr(L, "shock" if t < 59.85 else "grin"); cam_head(L, 1.1, -5, 31, t, t0, 0.14, lz=-0.08)
    elif n == 52:  # So I pointed at myself,
        square(t, "cheer", mayor=False); place(L, SQ - 0.95, -1.5, rz=math.radians(6)); pose(L, arms=(88, 88), arms_out=(-44, -44), head=(-6, 0)); expr(L, "grin"); cam((SQ - 0.5, -4.5, 1.2), (SQ - 0.6, -0.8, 1.05), 28, t, t0, 0.08)
    elif n == 53:  # and I yelled, "I'm Grandpa!" Poof!
        square(t, "cheer", mayor=False); x, y = SQ - 0.95, -1.5
        if not after(t, "gp"): place(L, x, y, rz=math.radians(6)); pose(L, arms=(88, 88), arms_out=(-44, -44), head=(-14 + 3 * math.sin(t * 20), 0)); expr(L, "shock")
        else: grandpa(x, y, t, "shock", z=0); pose(G, arms=(70, 70), arms_out=(20, 20), head=(12, 0))
        poof(t, "gp", x, y, 1.0, 1.05); cam((SQ - 0.5, -5.0, 1.35), (SQ - 0.65, -0.8, 1.25), 27, t, t0, 0.06)
    elif n == 54:  # My back hurt.
        square(t, "idle", "smile", mayor=False); grandpa(SQ - 0.95, -1.5, t, "worried", z=0); G["target"] = None; G["root"].rotation_euler = (math.radians(16), 0, math.radians(38)); pose(G, arms=(10, -42), arms_out=(10, 4), head=(-14, 0)); cam((SQ - 0.4, -5.0, 1.35), (SQ - 0.75, -0.8, 1.15), 28, t, t0, 0.1)
    elif n == 55:  # I had a moustache.
        square(t, "idle", "smile", mayor=False, pumpe=None); grandpa(SQ - 0.95, -1.9, t, "shock", z=0)
        for sx in (-1, 1): o[f"GpMo{sx}"].rotation_euler[1] = sx * (0.3 + 0.25 * math.sin(t * 26))
        cam_head(G, 1.05, 4, 31, t, t0, 0.12, lz=-0.06)
    elif n == 56:  # One! (the hammer drops)
        square(t, "cheer", "grin", pumpe="shock"); cam((SQ - 0.3, -4.4, 0.9), (SQ + 0.1, 0.5, 2.1), 23, t, t0, 0.1)
    elif n == 57:  # "I take it back!"
        square(t, "cheer", "grin", mayor=False, pumpe="shock"); grandpa(SQ - 1.15, -1.3, t, "shock", z=0); pose(G, arms=(112, 20), arms_out=(10, 30), head=(-10 + 4 * math.sin(t * 20), -10)); cam((SQ - 0.4, -5.0, 1.3), (SQ - 0.5, -0.5, 1.45), 25, t, t0, 0.08)
    elif n in (58, 59):  # Poof! And there was Mia. With a leaf on her head. Giggling.
        square(t, "idle" if n == 58 else "cheer", "shock" if n == 58 else "happy", pumpe=None if after(t, "mia") else "shock"); expr(My, "shock")
        if after(t, "mia"):
            place(M, SQ, 0, SZ, rz=0); gg = math.sin(t * 22) if t > 68.7 else 0; pose(M, arms=(45 + 10 * gg, 45 - 10 * gg), head=(-5 + 5 * gg, 6 * math.sin(t * 5))); expr(M, ("grin" if gg > -0.3 else "happy") if t > 68.7 else "smile")
            bpy.context.view_layer.update(); PROPS["Leaf"].location = M["neck"].matrix_world @ Vector((0, 0.0, 0.66)); PROPS["Leaf"].scale = (1.3,) * 3
        poof(t, "mia", SQ, -0.1, SZ + 0.4, 0.8)
        if n == 58: cam((SQ + 0.1, -4.2, 1.2), (SQ + 0.05, 0.5, 1.45), 25, t, t0, 0.12)
        else: cam((SQ + 0.05, -1.95, 1.2), (SQ, 0, 1.0), 29, t, t0, 0.12)
    elif n in (60, 61):  # Then I called myself that driver, and I took back the goat, too.
        x, y = SQ - 0.8, -1.8; square(t, "idle", "happy", mayor=False, pumpe=None)
        if not after(t, "drv"): grandpa(x, y, t, "grin", z=0); pose(G, arms=(88, 88), arms_out=(-40, -40))
        else: place(Dr, x, y, face=(x + 0.5, -8, 1)); pose(Dr, arms=(88 + 8 * math.sin(t * 14), 0), arms_out=(22, 10), head=(-6, 0)); expr(Dr, "grin" if math.sin(t * 13) > 0 else "shock")
        if not after(t, "ungoat"): goat(SQ + 0.75, y, 0, t, rz=-14, head=(0, 10 * math.sin(t * 5)), jaw=chew(t))
        else: place(G, SQ + 0.75, y, 0, face=(SQ + 0.4, -8, 1)); pose(G, arms=(50, 50), arms_out=(30, 30)); expr(G, "shock" if t < 71.75 else "happy")
        poof(t, "drv" if t < 70.8 else "ungoat", x if t < 70.8 else SQ + 0.75, y, 1.0, 1.0); cam((SQ + 0.05, -6.2 if n == 60 else -5.9, 1.4), (SQ - 0.02, -1.4, 1.2), 27, t, t0, 0.06)
    elif n in (62, 63):  # Now every morning, the whole town looks in the mirror and picks something good.
        for i, (k, x, y) in enumerate((("f2", -1.05, 12.2), ("f4", 0.0, 12.9), ("mom", 1.05, 12.3), ("f0", 2.0, 13.4), ("f5", -2.0, 13.5))):
            place(C[k], x + 8, y, rz=math.radians(4 * i - 10)); expr(C[k], "smile" if n == 62 else ("happy", "grin")[i % 2]); mirror(C[k], i, t, 64)
        if n == 62: cam((8.1, 6.9, 1.7), (8, 13, 1.5), 25, t, t0, 0.08)
        else: cam((8.6, 9.2, 1.75), (8.5, 12.7, 1.5), 27, t, t0, 0.1)
    elif n == 64:  # "I'm brave," says the mailman.
        x = -6; place(Ma, x, 12.4, rz=math.radians(10)); on = after(t, "brave"); pose(Ma, arms=(-8, -8) if on else (5, 80), arms_out=(38, 38) if on else (5, 5), head=(-8, 0)); expr(Ma, "grin" if on else "smile")
        if on: cape(Ma, t)
        d = PROPS["Dog"]; d.location = (x + 1.05, 11.7, 0.05 * abs(math.sin(t * 14))); d.scale = (1.7,) * 3; d.rotation_euler = (0, 0, math.radians(-30)); bub("brave", x + 0.1, 12.3, 2.5, t, 75.5, 0.95); poof(t, "brave", x, 12.2, 1.1, 0.9); cam((x + 0.4, 7.9, 1.2), (x + 0.2, 12.2, 1.4), 27, t, t0, 0.07)
    elif n == 65:  # "I'm a ballerina," says the mayor.
        x = -6; on = after(t, "balle"); sp = max(0.0, t - 77.45) * 8.5 if on else 0; place(My, x, 12.4, 0.08 if on else 0, rz=sp)
        if on: pose(My, arms_out=(158, 158), legs=(0, 70), head=(-4, 0)); PROPS["Tutu"].location = (x, 12.4, 0.95); PROPS["Tutu"].rotation_euler = (0, 0, sp); expr(My, "happy")
        else: pose(My, arms=(10, 70)); expr(My, "grin")
        bub("balle", x, 12.7, 2.95, t, 77.2, 0.95); poof(t, "balle", x, 12.2, 1.0, 1.0); cam((x + 0.2, 7.3, 1.2), (x, 12.4, 1.65), 26, t, t0, 0.07)
    elif n == 66:  # "I'm big!" says Mia.
        x = -15; on = after(t, "big"); place(M, x, 17.8 if on else 12.0, rz=0); expr(M, "grin")
        if on: M["root"].scale = (0.42 * (1 + 8.6 * sm((t - 78.9) / 0.3)),) * 3; pose(M, arms_out=(140 + 15 * math.sin(t * 9), 20), head=(8, 0))
        else: pose(M, arms=(100, 100))
        place(L, x - 1.0, 10.6, rz=math.radians(150)); pose(L, arms_out=(60, 60), head=(-22, 0)); expr(L, "shock"); poof(t, "big", x, 12.2 if t < 78.95 else 15, 1.0, 1.3)
        cam((x + 0.3, 2.6, 1.4), (x + 0.1, 14, 1.2 + 3.1 * cl((t - 78.8) / 0.25)), 24, t, t0, 0.04)
    elif n == 67:  # Because whatever you call yourself,
        place(L, 8, 12.0, rz=math.radians(14)); expr(L, "smile"); mirror(L, 1, t, 72); grandpa(9.0, 13.2, t, "happy", z=0); place(M, 7.1, 12.9, 0, face=(7.4, 6, 1)); cheer(M, t); cam((8.15, 9.3, 1.3), (8.0, 12.2, 1.12), 28, t, t0, 0.1)
    elif n == 68:  # you just might turn into it.
        place(L, 8, 12.0, face=(8, 6, 1)); expr(L, "wink"); pose(L, arms=(0, 92), arms_out=(8, 5), head=(0, 6)); cam_head(L, 1.3, 2, 30, t, t0, 0.14, lz=-0.1)
    elif n == 69:  # And Grandpa? Every Sunday, he's an old goat again.
        x = X + 8; me = t > 83.3
        if not after(t, "sunday"): grandpa(x, 4.6, t, "wink" if me else "smile", z=0); pose(G, arms=(88, 88) if me else (0, 0), arms_out=(-40, -40) if me else (5, 5))
        else: goat(x, 4.6, 0, t, rz=-12, head=(0, 6 * math.sin(t * 9)), jaw=chew(t))
        if t > 83.15: PROPS["Sunday"].location = (x + 0.95, 4.9, 2.1); PROPS["Sunday"].scale = (cl((t - 83.15) / 0.12),) * 3
        poof(t, "sunday", x, 4.5, 1.0, 1.05); cam((x + 0.4, 0.2, 1.4), (x + 0.3, 4.6, 1.3), 27, t, t0, 0.07)
    else:  # He says the grass is delicious.
        x = X + 8; h = 56 + 12 * math.sin(t * 7) if t < 85.75 else 56 * (1 - sm((t - 85.75) / 0.3)); PROPS["Tuft"].location = (x - 0.36, 3.78, 0); PROPS["Tuft"].scale = (1.15, 1.15, 1.0 if t < 85.75 else 0.5); goat(x, 4.6, 0, t, rz=-24, head=(h, 0), jaw=chew(t)); place(L, x - 1.1, 4.8, face=(x - 0.7, -2, 1)); sulk(L, t, 0, "neutral" if t < 85.3 else "happy"); L["neck"].rotation_euler = (0, 0, math.radians(14))
        cam((x - 0.2, 1.1, 1.05), (x - 0.25, 4.5, 0.85), 27, t, t0, 0.1)
