# "In This Town: Every Secret Makes You Heavier" - scene build + per-frame state, timed to voice/words.json
# (Adam, 1.35x pitched, 76.9 s). Run inside Blender (via town/tools/bl.py): build() once, then state(f) before each frame.
# First person: the narrator is Leo. Heavy = the character's root drops below the ground by a depth in metres, inside a
# ring of broken earth (S.sink_hole); Grandpa's depth over time is gdepth(t).
import sys, math, importlib
sys.path.insert(0, r"D:/clawde-factory/town/engine")
importlib.invalidate_caches()
import blocky as B, sets as S
importlib.reload(B); importlib.reload(S)
import bpy
from mathutils import Vector

FPS = 24
END = 78.0
TOTAL = int(round(END * FPS))
MARKER = "Leo_torso"

W = dict(heavier=1.56, pound=3.24, sink=4.90, ground=5.90, surprise=9.16, friday=9.98, trick=11.52, herself=14.10,
         dark=21.78, winked=22.32, creak=23.38, ankles=26.20, sinking=27.48, crunch1=29.32, pulled=30.90, nothing1=31.18,
         dadpull=31.84, nothing2=32.43, carpull=33.42, snap=34.08, crunch2=34.51, shook=37.68, crunch3=39.24, wait=46.72,
         butthey=48.16, ding1=50.70, ding2=50.88, ding3=51.14, came=52.02, yelled=54.04, pop1=55.05, wig=57.0, pop2=57.66,
         pop3=60.10, baker=60.60, pop4=62.40, pop5=62.82, pop6=63.30, belly=63.82, knees=64.46, toes=65.12, hugged=65.80,
         fell=67.18, inch=74.20)

SHOTS = [0.0, 1.45, 2.4, 3.8, 4.8, 6.2, 8.1, 9.1, 10.5, 11.5, 12.5, 14.55, 15.95, 18.25, 20.0, 21.9, 22.65, 23.95, 25.8,
         26.85, 28.25, 29.2, 30.5, 31.6, 32.95, 34.45, 36.05, 37.4, 39.15, 40.6, 42.6, 44.5, 46.65, 48.1, 49.65, 51.6, 52.5,
         53.95, 55.0, 56.2, 57.6, 58.45, 60.05, 60.6, 62.35, 63.65, 65.65, 66.85, 67.75, 70.0, 72.2, 73.5, 75.7]
HITS = [(1.56, 0.8), (3.0, 0.5), (5.45, 0.6), (14.2, 0.8), (W["creak"], 0.4), (W["crunch1"], 1.2), (W["crunch2"], 1.3),
        (W["snap"], 0.7), (W["crunch3"], 1.4), (W["fell"] + 0.15, 0.8)]

def sm(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
def cl(x): return max(0.0, min(1.0, x))
def rnd(i, k=0): return (math.sin(i * 127.1 + k * 311.7) * 43758.5453) % 1.0

# ---------------- places ----------------
PARK, BED, CEL, STG = 400.0, 500.0, 700.0, 72.0
GX, GY = PARK, 6.0                  # where Grandpa stands in his garden
LX, LY = PARK - 3.3, 7.4            # the town law sign in the garden
BX, BY = PARK + 15.5, 6.0           # the town bell
BAN = -10.0                         # the surprise-party banner on the street

LEO = dict(shirt="#e2453c", pants="#2f4f8a", skin="#f3c9a3", hair="#3a2a20", hair_style="fringe", top="hoodie", kid=True)
CAST = {
    "leo": ("Leo", LEO, 0.78),
    "leos": ("LeoSmall", LEO, 0.55),
    "gp": ("Grandpa", dict(shirt="#4f8a6a", pants="#6b5a44", skin="#f3c9a3", hair="#eceae4", hair_style="fringe", top="sweater", accent="#f2dfb0"), 1.0),
    "dad": ("Dad", dict(shirt="#3f6fb5", pants="#3d3d44", skin="#f3c9a3", hair="#3a2a20", hair_style="fringe", top="jacket", accent="#f4f1ea"), 1.0),
    "plum": ("Plum", dict(shirt="#8a4ab0", pants="#3d3d44", skin="#ffd9b8", hair="#8a5a3c", hair_style="bun", top="dress", accent="#f2cf4a"), 1.0),
    "mag": ("Magician", dict(shirt="#2a2a3a", pants="#2a2a3a", skin="#b9805a", hair="#1d1a22", hair_style="hat", top="jacket", accent="#e2453c"), 1.0),
    "mayor": ("Mayor", dict(shirt="#2f3f6a", pants="#2f3f6a", skin="#e0a77f", hair="#c9a441", hair_style="bald", top="jacket", accent="#f2cf4a"), 1.0),
    "guard": ("Guard", dict(shirt="#e2453c", pants="#f2cf4a", skin="#8a5a3c", hair="#1d1a22", hair_style="cap", top="tee", accent="#f4f1ea"), 1.0),
    "baker": ("Baker", dict(shirt="#f7f5f0", pants="#5a6a8a", skin="#ffd9b8", hair="#b8642a", hair_style="fringe", top="jacket", accent="#f4a3c4"), 1.0),
}
FOLKS = [("#5d9a5a", "#4a4d55", "#8a5a3c", "#1d1a22", "long", "tee"), ("#3f6fb5", "#6b4a2a", "#e0a77f", "#3a2a20", "cap", "hoodie"),
         ("#e08ab0", "#3b5b9a", "#f3c9a3", "#c9a441", "bun", "jacket"), ("#f08a2c", "#2f4f8a", "#b9805a", "#1d1a22", "spiky", "tee"),
         ("#9a6ad5", "#3d3d44", "#ffd9b8", "#7a4a2a", "curly", "sweater"), ("#e8c45a", "#5d3a7a", "#8a5a3c", "#2a201a", "long", "dress")]
for i in range(6):
    sh, pa, sk, ha, hs, tp = FOLKS[i]
    CAST[f"f{i}"] = (f"Folk{i}", dict(shirt=sh, pants=pa, skin=sk, hair=ha, hair_style=hs, top=tp, accent=["#f4f1ea", "#f2cf4a", "#e2453c", "#3f9fd5"][i % 4]), 0.78 if i % 3 == 1 else 1.0)
BASE = {n: s for (n, kw, s) in CAST.values()}
NBITS = 14
MOVERS = ["Hole", "Hole2", "HoleW", "Rabbit", "Gift", "Ring", "Car", "Rope", "Recipe", "Crate", "May", "BigCake"] + [f"Wt{k}" for k in range(6)] + [f"Bit{k}" for k in range(NBITS)]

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
    pole = B.mat("metalGrey", "#8d949c", 0.25); wood = B.mat("wood", "#8a5a34", 0.6)
    # street (x ~ 0)
    B.ground(st)
    for i, x in enumerate(range(-40, 41, 10)):
        B.house(st, x, 23, 7, 6, 4.2 + (i % 3) * 0.8, ["#f2d27a", "#9fc6e8", "#f4a3a3", "#c7e3a6", "#e8b98a", "#9fc6e8", "#b9a6e0"][i % 7], ["#a8453a", "#4a5a7a", "#6a4a3a"][i % 3], face=-1)
    for x in range(-35, 36, 10):
        B.tree(st, float(x), 19.5, 0.9)
    B.block("LawPole", (0.12, 0.12, 2.6), (3.2, 16.6, 1.3), 0.02, pole, coll=st)
    sign("LawSign", "TOWN LAW\nNO SECRETS", (3.2, 16.5, 2.55), size=0.27, board=(1.9, 0.06, 1.1), bg="#f4f1ea", fg="#c8302c", coll=st)
    for sx in (-1, 1):
        B.block(f"BanPole{sx}", (0.12, 0.12, 3.6), (BAN + sx * 2.5, 16.4, 1.8), 0.02, wood, coll=st)
    sign("Banner", "SURPRISE PARTY!", (BAN, 16.4, 3.2), size=0.46, board=(4.9, 0.05, 0.75), bg="#f2cf4a", fg="#c8302c", coll=st)
    sign("Banner2", "(THIS FRIDAY, 3 PM)", (BAN, 16.4, 2.5), size=0.3, board=(3.9, 0.05, 0.52), bg="#f4f1ea", fg="#2f4f8a", coll=st)
    for k, cc in enumerate(("#e2453c", "#3f9fd5", "#9a6ad5", "#5dbf8a")):
        bl = S.balloon(f"Bal{k}", cc); bl.location = (BAN + (-2.5, -2.2, 2.2, 2.5)[k], 16.2, 2.4 + 0.3 * (k % 2))
    # magician's stage (far end of the street)
    S.stage(STG, 3.0)
    for n in ("stg_podium", "stg_podTop", "stg_seal", "stg_micPole", "stg_mic"): o[n].hide_render = True
    tb = S.show_table("MagTable", STG, 2.0, 1.7, "#e2453c"); tb.location.z = 0.8
    o["MagTable_cloth"].scale = (1, 1, 0.4); o["MagTable_cloth"].location.z = 0.7
    sign("RabSign", "THE RABBIT\nIS UNDER HERE", (STG + 1.55, 1.5, 1.95), size=0.17, board=(1.35, 0.05, 0.62), bg="#f4f1ea", fg="#c8302c", rot=-0.15, coll=st)
    B.block("RabPole", (0.07, 0.07, 1.0), (STG + 1.55, 1.56, 1.3), 0.01, pole, coll=st)
    S.rabbit("Rabbit")
    # garden, law sign, bell
    S.park(PARK); S.garden(PARK, GY)
    B.block("LawPole2", (0.12, 0.12, 2.5), (LX, LY + 0.05, 1.25), 0.02, pole, coll=st)
    sign("LawSign2", "TOWN LAW: NO SECRETS", (LX, LY, 2.35), size=0.155, board=(2.2, 0.06, 0.42), bg="#f4f1ea", fg="#c8302c", coll=st)
    sign("LawDef", "A secret is something\nyou DON'T SAY OUT LOUD.", (LX, LY, 1.78), size=0.15, board=(2.2, 0.06, 0.62), bg="#f4f1ea", fg="#1d1a22", coll=st)
    S.town_bell("Bell", BX, BY)
    sign("May", "MAY", (0, -500, -60), size=0.5, board=(1.3, 0.05, 0.9), bg="#f4f1ea", fg="#1d1a22", coll=pr)
    B.block("MayTop", (1.34, 0.08, 0.2), (0, 0, 0.5), 0.02, B.mat("calRed", "#c8302c", 0.5), o["May"], pr)
    # rooms
    S.bedroom(BED); o["bed_lamp"].data.energy = 330
    S.basement(CEL)
    S.show_table("PlumTable", CEL - 0.9, 0.5, 1.5, "#8fc4dc")
    for k in range(9):
        B.block(f"Cookie{k}", (0.17, 0.17, 0.05), (CEL - 1.45 + (k % 3) * 0.2 + 0.1 * (k // 6), 0.35 + 0.02 * k, 0.82 + 0.05 * (k // 3)), 0.02, B.mat("cookie", "#c98a4a", 0.7), coll=st)
    # moving props
    S.sink_hole("Hole"); S.sink_hole("Hole2", "#8f8a82"); S.sink_hole("HoleW", "#9a7556")
    S.gift("Gift"); S.swim_ring("Ring"); S.car("Car", "#3f9fd5"); S.big_cake("BigCake")
    for k in range(6): S.weight_prop(f"Wt{k}")
    for k in range(NBITS): B.block(f"Bit{k}", (0.11, 0.1, 0.09), (0, -500, -60), 0.02, B.mat("dirt_#7a5234", "#7a5234", 0.95), coll=pr)
    B.block("Rope", (1, 0.05, 0.05), (0, -500, -60), 0.0, B.mat("rope", "#d9b77a", 0.8), coll=pr, segs=1)
    B.block("Crate", (0.7, 0.6, 0.45), (0, -500, -60), 0.03, wood, coll=pr)
    sign("Recipe", "SECRET\nCOOKIE\nRECIPE", (0, -500, -60), size=0.085, board=(0.42, 0.02, 0.36), bg="#f4f1ea", fg="#8a4ab0", coll=pr)
    B.world_sky(); B.sun(az=30, el=48, strength=2.9); B.render_setup(1080, 1920, 8)
    for k, (n, kw, s) in CAST.items():
        B.character(n, **kw)
    # Grandpa's moustache, the mayor's wig, the baker's hat and icing
    cc = B.col("Cast"); nk = o["Grandpa_neck"]; wh = B.mat("hair_#eceae4", "#eceae4", 0.6)
    for sx in (-1, 1):
        m = B.block(f"GpMo{sx}", (0.13, 0.05, 0.055), (sx * 0.06, -0.225, 0.195), 0.02, wh, nk, cc); m.rotation_euler[1] = 0.3 * sx
    wg = B.empty("Wig", (0, 0, 0.47), o["Mayor_neck"], cc); wm = B.mat("hair_#e8b23a", "#e8b23a", 0.6)
    B.block("WigTop", (0.54, 0.5, 0.18), (0, 0.01, 0.04), 0.08, wm, wg, cc)
    for k in range(8):
        a = k / 8 * 2 * math.pi
        B.block(f"WigC{k}", (0.19, 0.19, 0.19), (0.2 * math.cos(a), 0.02 + 0.18 * math.sin(a), 0.1), 0.08, wm, wg, cc)
    bn = o["Baker_neck"]; hw = B.mat("chefHat", "#ffffff", 0.7)
    B.block("ChefBand", (0.5, 0.46, 0.16), (0, 0.01, 0.6), 0.04, hw, bn, cc); B.block("ChefPuff", (0.6, 0.56, 0.28), (0, 0.01, 0.8), 0.12, hw, bn, cc, segs=4)
    for k, (x, z) in enumerate(((-0.12, 0.1), (0.13, 0.16), (0.02, 0.06))):
        B.block(f"Icing{k}", (0.08, 0.03, 0.06), (x, -0.222, z), 0.015, B.mat("icing", "#f4a3c4", 0.4), bn, cc)
    reconnect()

def reconnect():
    o = bpy.data.objects
    CH.clear(); PROPS.clear()
    for k, (n, kw, s) in CAST.items():
        CH[k] = {"root": o[n], "neck": o[f"{n}_neck"], "arms": [o[f"{n}_shoulderL"], o[f"{n}_shoulderR"]],
                 "legs": [o[f"{n}_hipL"], o[f"{n}_hipR"]], "face": o[f"{n}_face"], "name": n, "skin": kw["skin"]}
    for n in MOVERS: PROPS[n] = o[n]

def hide_all():
    for ch in CH.values():
        ch["root"].location = (0, -500, -50); ch["root"].rotation_euler = (0, 0, 0); ch["seated"] = False; ch["target"] = None
        expr(ch, "smile"); pose(ch)
    for p in PROPS.values():
        p.location = (0, -500, -60); p.rotation_euler = (0, 0, 0)
    for n in ("Hole", "Hole2", "HoleW"): PROPS[n].scale = (1, 1, 1)
    o = bpy.data.objects
    o["Wig"].location = (0, 0, 0.47); o["Wig"].rotation_euler = (0, 0, 0); o["Bell"].rotation_euler = (0, 0, 0)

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

# ---------------- sinking ----------------
def step(t, ts, dur=0.16):
    """0 -> 1 at ts with a small overshoot"""
    u = (t - ts) / dur
    if u <= 0: return 0.0
    return 1 + 0.18 * math.exp(-(u - 1) * 1.6) * math.sin((u - 1) * 3.0) if u > 1 else u * u
def gdepth(t):
    """how deep Grandpa stands in the lawn (m)"""
    d = 0.2
    for ts, to in ((W["crunch1"], 0.46), (W["crunch2"], 1.0), (W["crunch3"], 1.27), (W["pop1"], 1.2), (W["pop2"], 1.1), (W["pop3"], 1.0),
                   (W["pop4"], 0.95), (W["pop5"], 0.88), (W["pop6"], 0.8), (W["belly"], 0.62), (W["knees"], 0.34), (W["toes"], 0.0)):
        if t >= ts: d = d + (to - d) * step(t, ts)
    return max(0.0, d)
def hole(name, x, y, z=0.0, s=1.0):
    PROPS[name].location = (x, y, z); PROPS[name].scale = (s, s, s)
def bits(t, ts, x, y, z=0.0, power=1.0):
    """clods of earth flying out of the hole for 0.9 s after ts"""
    u = t - ts
    if not 0 <= u < 0.9: return
    for k in range(NBITS):
        a = k / NBITS * 2 * math.pi; v = (0.9 + rnd(k, 1)) * power; h = (2.2 + 1.6 * rnd(k, 2)) * power
        zz = z + 0.05 + h * u - 4.9 * u * u
        if zz < z: continue
        PROPS[f"Bit{k}"].location = (x + math.cos(a) * (0.4 + v * u), y + math.sin(a) * (0.4 + v * u), zz)
        PROPS[f"Bit{k}"].rotation_euler = (u * 9 * rnd(k, 3), u * 7, a)
def grandpa(t, e="smile", head=(0, 0), face=None, depth=None):
    """Grandpa at his spot; his arms rest on the grass once he is in deep"""
    G = CH["gp"]; d = gdepth(t) if depth is None else depth
    place(G, GX, GY, -d, face=face or (GX, GY - 5, 1)); expr(G, e)
    if d > 1.15: pose(G, arms_out=(98, 98), head=head)
    elif d > 0.75: pose(G, arms=(62, 62), arms_out=(52, 52), head=head)
    else: idle(G, t); G["neck"].rotation_euler = (math.radians(head[0]), 0, math.radians(head[1]))
    if d > 0.03: hole("Hole", GX, GY)
    return G
def rope(a, b):
    r = PROPS["Rope"]; a, b = Vector(a), Vector(b); d = b - a
    r.location = (a + b) / 2; r.scale = (d.length, 1, 1); r.rotation_euler = d.to_track_quat("X", "Z").to_euler()
def shout(ch, t, seed=0):
    a = math.sin(t * 8 + seed) * 5
    pose(ch, arms=(112 + a, 112 + a), arms_out=(-4, -4), head=(-12 + a, math.sin(t * 3 + seed) * 6)); expr(ch, "shock" if math.sin(t * 11 + seed * 2) > -0.5 else "grin")
def ring(ch):
    r = ch["root"]; s = r.scale.z
    PROPS["Ring"].location = Vector(r.location) + Vector((0, 0, 0.86 * s)); PROPS["Ring"].rotation_euler = r.rotation_euler; PROPS["Ring"].scale = (s,) * 3
def crowd(t, mode="idle", e="happy", skip=()):
    """the town in a half circle behind Grandpa"""
    spots = [(-1.5, 1.6), (1.6, 1.5), (2.7, 0.7), (-2.6, 0.8), (0.6, 2.4), (-0.6, 2.5), (0.1, 3.3), (3.5, 2.0), (2.5, 2.7)]
    for i, (k, (dx, dy)) in enumerate(zip(("mayor", "guard", "baker", "f0", "f1", "f2", "f3", "f4", "f5"), spots)):
        if k in skip: continue
        ch = CH[k]; place(ch, GX + dx, GY + dy, face=(GX, GY - 1.5, 1))
        if mode == "cheer": cheer(ch, t, i, e)
        elif mode == "shout": shout(ch, t, i)
        else: idle(ch, t, i); expr(ch, e)
        if k == "guard": ring(ch)
def weights(ch, n, t, wob=0.0):
    h = Vector(ch["root"].location) + Vector((0, 0, 2.1 * ch["root"].scale.z))
    for k in range(n):
        PROPS[f"Wt{k}"].location = h + Vector((wob * 0.03 * (k + 1) * math.sin(t * 7 + k * 0.4), 0, 0.31 * k))
        PROPS[f"Wt{k}"].rotation_euler = (0, wob * 0.04 * math.sin(t * 7 + k), 0.1 * math.sin(k * 2.1))

# ---------------- frame state ----------------
def state(f):
    _state(f)
    cheat_to_camera()

def _state(f):
    t = f / FPS
    n, t0 = shot_of(t)
    hide_all()
    L, G, D, P = CH["leo"], CH["gp"], CH["dad"], CH["plum"]
    if n == 1:    # In this town, every secret... (a kid on a crate whispers in a woman's ear)
        A, Bb = CH["f1"], CH["f0"]
        PROPS["Crate"].location = (-0.5, 11.8, 0.23)
        place(A, -0.5, 11.8, 0.45, rz=math.radians(62)); pose(A, arms=(95, 0), arms_out=(-15, 5), head=(4, 8)); expr(A, "smile")
        place(Bb, 0.35, 12.0, face=(0.2, 6, 1)); pose(Bb, head=(0, -8), arms_out=(5, 5)); expr(Bb, "smile" if t < 0.9 else "shock")
        cam((0.2, 7.9, 1.75), (0.0, 12.0, 1.45), 30, t, t0, 0.08)
    elif n == 2:  # ...makes you heavier (she drops into the road)
        A, Bb = CH["f1"], CH["f0"]; d = 0.5 * step(t, 1.56, 0.12)
        place(Bb, 0.4, 12.0, 0.02 - d, face=(0.4, 6, 1)); pose(Bb, arms_out=(70, 70), head=(8, 0)); expr(Bb, "shock")
        place(A, -1.0, 11.8, 0.0, face=(0.4, 12, 1)); pose(A, arms=(60, 60), arms_out=(-20, -20)); expr(A, "shock")
        if t > 1.58: hole("Hole2", 0.4, 12.0, 0.02); bits(t, 1.6, 0.4, 12.0)
        cam((0.2, 6.6, 1.5), (-0.05, 12.0, 0.85), 28, t, t0, 0.05)
    elif n == 3:  # one little secret weighs a pound (a 1 LB weight lands on a kid's head)
        K = CH["f3"]; place(K, 0.0, 12.0, face=(0, 6, 1)); u = t - 3.0
        pose(K, head=(6 * math.exp(-u * 5) if u > 0 else -10, 0), arms_out=(8, 8)); expr(K, "neutral" if u < 0 else "worried")
        drop = 2.6 * max(0.0, 1 - (t - 2.55) / 0.45) if t < 3.0 else 0.1 * abs(math.sin(u * 12)) * math.exp(-u * 6)
        PROPS["Wt0"].location = (0, 11.98, 2.1 + drop)
        cam((0.25, 8.9, 2.0), (0.0, 12.0, 1.85), 28, t, t0, 0.06)
    elif n == 4:  # and if you keep too many... (a wobbling tower of weights)
        M = CH["f4"]; wob = math.sin(t * 7) * 5
        place(M, 0.0, 12.0, face=(0, 6, 1)); pose(M, arms_out=(75 + wob * 3, 75 - wob * 3), legs=(wob, -wob), head=(0, wob)); expr(M, "worried")
        weights(M, 6, t, 1.6)
        cam((0.4, 6.6, 1.4), (0.0, 12.0, 1.85), 25, t, t0, 0.05)
    elif n == 5:  # you sink. Straight into the ground.
        M = CH["f4"]; d = 1.02 * sm((t - 4.88) / 0.95)
        place(M, 0.0, 12.0, 0.02 - d, face=(0, 6, 1)); pose(M, arms_out=(100, 100), head=(-4, 0)); expr(M, "shock")
        weights(M, 6, t, 0.6); hole("Hole2", 0.0, 12.0, 0.02, 1.1); bits(t, 4.95, 0, 12.0)
        if t >= 5.5: bits(t, 5.5, 0, 12.0)
        cam((0.6, 6.4, 1.9), (0.0, 12.0, 1.15), 25, t, t0, 0.08)
    elif n == 6:  # So nobody here keeps secrets. Ever.
        for i, (x0, y, sp) in enumerate(((1.0, 14.6, 0.9), (4.9, 13.8, -0.9), (2.4, 12.7, 0.6))):
            ch = CH[("f2", "f0", "f3")[i]]; x = x0 + sp * (t - t0)
            place(ch, x, y, face=(x + sp * 3, y, 1.3)); talk(ch, t, 1.0, i); expr(ch, "grin" if math.sin(t * 9 + i * 2) > 0 else "shock")
        cam((2.8, 7.4, 2.0), (3.0, 16.5, 1.95), 25, t, t0, 0.1)
    elif n == 7:  # Surprise parties? (the birthday kid gets mobbed)
        K = CH["f1"]; place(K, BAN, 13.4, face=(BAN, 6, 1)); idle(K, t); expr(K, "neutral")
        for i, (k, dx) in enumerate((("f0", -1.3), ("f3", 1.3), ("f2", 2.3))):
            place(CH[k], BAN + dx, 14.6, 0.3 * abs(math.sin(t * 8 + i)), face=(BAN, 13.4, 1)); cheer(CH[k], t, i)
        cam((BAN + 0.3, 7.6, 1.5), (BAN, 14.0, 1.5), 26, t, t0, 0.05)
    elif n == 8:  # "Surprise! It's on Friday."
        K = CH["f1"]; place(K, BAN, 13.4, face=(BAN, 6, 1)); pose(K, arms_out=(30, 30)); expr(K, "neutral")
        for i, (k, dx) in enumerate((("f0", -1.3), ("f3", 1.3))):
            place(CH[k], BAN + dx, 14.6, 0.0, face=(BAN, 8, 1)); cheer(CH[k], t, i)
        cam((BAN + 0.2, 7.2, 1.6), (BAN, 16.0, 2.35), 26, t, t0, 0.1)
    elif n == 9:  # The magician shows you how the trick works.
        M = CH["mag"]; place(M, STG - 0.35, 2.9, 0.8, face=(STG, -3, 1.8)); pose(M, arms=(40, 70 + 10 * math.sin(t * 8)), arms_out=(10, -20)); expr(M, "grin")
        PROPS["Rabbit"].location = (STG - 0.1, 1.9, 0.8); PROPS["Rabbit"].scale = (1.15,) * 3
        cam((STG + 0.6, -3.6, 1.9), (STG + 0.62, 2.0, 1.8), 26, t, t0, 0.05)
    elif n == 10:  # First. (the rabbit under the table)
        M = CH["mag"]; place(M, STG - 0.35, 2.9, 0.8, face=(STG, -3, 1.8)); pose(M, arms=(30, 30)); expr(M, "grin")
        PROPS["Rabbit"].location = (STG - 0.1, 1.75, 0.8 + 0.08 * abs(math.sin(t * 10))); PROPS["Rabbit"].scale = (1.15,) * 3
        cam((STG + 0.25, -0.6, 1.25), (STG + 0.0, 1.8, 1.14), 28, t, t0, 0.08)
    elif n == 11:  # And Mrs. Plum kept one cookie recipe to herself. (then the road gives way)
        d = 5.7 * max(0.0, t - 14.05) ** 1.2
        place(P, 0.0, 13.4, 0.02 - d, face=(0, 6, 1)); pose(P, arms=(72, 72), arms_out=(-16, -16), head=(0, 10 * math.sin(t * 4))); expr(P, "smile" if t < 14.0 else "shock")
        if t < 14.3:
            h = (hand(P, "L") + hand(P, "R")) / 2; PROPS["Recipe"].location = h + Vector((0, -0.16, 0.08)); P["target"] = None
        if t > 14.05: hole("Hole2", 0.0, 13.4, 0.02, 1.1); bits(t, 14.07, 0, 13.4)
        cam((0.3, 8.8, 1.5), (0.0, 13.4, 1.15), 28, t, t0, 0.06)
    elif n == 12:  # Now she lives in her own basement.
        place(P, CEL + 0.5, 0.5, face=(CEL, -5, 1)); pose(P, arms=(75, 0), arms_out=(0, 5), head=(0, 5 * math.sin(t * 3))); expr(P, "neutral")
        PROPS["Recipe"].location = (CEL - 0.45, 0.2, 0.98); PROPS["Recipe"].rotation_euler = (-0.2, 0, 0)
        cam((CEL + 0.2, -4.3, 1.6), (CEL - 0.05, 0.6, 1.2), 25, t, t0, 0.06)
    elif n == 13:  # But my grandpa? Everybody tells Grandpa everything.
        grandpa(t, "happy", depth=0.0)
        for i, (k, x, y) in enumerate((("f0", 1.2, 0.15), ("f2", -1.2, 0.15), ("guard", 0.75, 1.2), ("baker", -0.75, 1.2))):
            place(CH[k], GX + x, GY + y, face=(GX, GY, 1.6)); r = x < 0
            pose(CH[k], arms=(72, 0) if r else (0, 72), arms_out=(4, 5) if r else (5, 4), head=(2 + 3 * math.sin(t * 9 + i), 0)); expr(CH[k], "smile")
            if k == "guard": ring(CH[k])
        cam((GX + 0.2, GY - 5.6, 1.7), (GX, GY, 1.4), 26, t, t0, 0.1)
    elif n == 14:  # Because Grandpa never, ever tells.
        grandpa(t, "wink" if t > 19.3 else "smile", depth=0.0, head=(0, 7 * math.sin(t * 6)))
        cam_head(G, 1.35, 6, 31, t, t0, 0.08, lz=-0.1)
    elif n in (15, 16, 17):  # I told him I was scared of the dark / He just winked / creak
        Ls = CH["leos"]; d = 0.07 * step(t, W["creak"], 0.1)
        place(G, BED - 0.12, 0.75, -d, face=(BED - 0.2, -4, 1)); pose(G, arms_out=(5, 5), head=(3, 14)); expr(G, "smile" if t < W["winked"] else "wink")
        place(Ls, BED - 0.98, 0.72, 0.8, rz=math.radians(52))
        pose(Ls, arms=(100, 0), arms_out=(-18, 5), head=(0, 6)); expr(Ls, "worried")
        if n == 15: cam((BED - 0.2, -3.0, 1.75), (BED - 0.5, 0.7, 1.5), 28, t, t0, 0.07)
        elif n == 16: cam_head(G, 1.2, 8, 32, t, t0, 0.08, lz=-0.06)
        else:
            if t > W["creak"]: hole("HoleW", BED - 0.12, 0.75, 0.0, 0.75)
            cam((BED + 0.5, -1.2, 0.7), (BED - 0.12, 0.75, 0.2), 28, t, t0, 0.08)
    elif n == 18:  # Then, one Sunday, I found him in the garden.
        grandpa(t, "smile")
        x = GX + 3.4 - 1.5 * (t - t0); place(L, x, GY - 1.2, face=(GX, GY, 1)); walk(L, t, 1.1); expr(L, "smile" if t < 25.2 else "shock")
        cam((GX + 1.0, GY - 6.2, 1.9), (GX + 0.75, GY, 1.25), 25, t, t0, 0.05)
    elif n == 19:  # Up to his ankles.
        grandpa(t, "smile")
        cam((GX + 0.5, GY - 2.6, 0.75), (GX, GY, 0.22), 28, t, t0, 0.1)
    elif n == 20:  # "Grandpa, you're sinking!"
        grandpa(t, "smile")
        place(L, GX + 1.2, GY - 1.2, face=(GX, GY, 1)); pose(L, arms=(80, 80), arms_out=(25, 25), head=(-6 + 4 * math.sin(t * 14), 0)); expr(L, "shock")
        cam_head(L, 1.15, 12, 31, t, t0, 0.07, lz=-0.08)
    elif n == 21:  # "I'm fine," he said.
        grandpa(t, "happy", head=(0, 5 * math.sin(t * 7)))
        cam_head(G, 1.25, -8, 31, t, t0, 0.05, lz=-0.08)
    elif n == 22:  # Crunch. Up to his knees.
        grandpa(t, "smile" if t < W["crunch1"] else "worried", head=(6, 0)); bits(t, W["crunch1"], GX, GY)
        place(L, GX + 1.3, GY - 0.6, face=(GX, GY, 0.6)); pose(L, arms_out=(40, 40), head=(6, 0)); expr(L, "shock")
        cam((GX + 0.7, GY - 4.4, 1.2), (GX + 0.55, GY, 0.8), 26, t, t0, 0.06)
    elif n in (23, 24):  # I pulled. Nothing. Dad pulled. Nothing.
        grandpa(t, "worried"); ch = L if n == 23 else D; w = math.sin(t * 22) * 3
        place(ch, GX + (1.0 if n == 23 else 1.15), GY - 0.35, rz=math.radians(-62)); ch["root"].rotation_euler = (math.radians(-12 - w), 0, math.radians(-62))
        done = t > (W["nothing1"] if n == 23 else W["nothing2"])
        pose(ch, arms=(88, 88) if n == 23 else (58, 58), arms_out=(-8, -8), legs=(18, -12), head=(-8 if not done else 14, 0)); expr(ch, "angry" if not done else "sad")
        G["target"] = None; G["root"].rotation_euler = (0, math.radians(w * 0.6), math.radians(25)); pose(G, arms=(40, 10), arms_out=(40, 10), head=(0, 10))
        cam((GX + 0.7, GY - 4.5, 1.35), (GX + 0.5, GY, 0.95), 27, t, t0, 0.05)
    elif n == 25:  # Dad's car pulled. Snap!
        grandpa(t, "worried" if t < W["snap"] else "shock"); pose(G, arms_out=(85, 10)); G["target"] = None; G["root"].rotation_euler = (0, 0, math.radians(15))
        go = max(0.0, t - W["snap"]); cx = GX + 4.4 + 0.04 * math.sin(t * 40) + 14 * go * go + 3 * go
        c = PROPS["Car"]; c.location = (cx, GY + 0.1, 0); c.rotation_euler = (math.radians(3 if go == 0 else 7), 0, math.radians(-90))
        h = hand(G, "L")
        if go == 0: rope(h, (cx - 1.9, GY + 0.1, 0.6))
        else: rope(h, (h.x + 0.9, h.y - 0.3, max(0.05, h.z - 3 * go)))
        place(L, GX - 1.0, GY - 0.7, face=(GX + 3, GY, 1)); pose(L, arms_out=(50, 50)); expr(L, "shock" if go else "worried")
        cam((GX + 1.8, GY - 8.0, 1.9), (GX + 1.8, GY, 1.1), 24, t, t0, 0.03)
    elif n == 26:  # Crunch. Up to his belly.
        grandpa(t, "shock" if t < 35.2 else "worried"); bits(t, W["crunch2"], GX, GY, 0, 1.1)
        place(L, GX - 1.3, GY - 0.5, face=(GX, GY, 0.6)); pose(L, arms=(60, 60), arms_out=(20, 20), head=(8, 0)); expr(L, "shock")
        cam((GX - 0.5, GY - 4.2, 1.35), (GX - 0.4, GY, 0.65), 27, t, t0, 0.08)
    elif n == 27:  # "Just tell us the secrets!" I said.
        place(L, GX - 1.3, GY - 0.9, face=(GX, GY, 0.6)); pose(L, arms=(85, 85), arms_out=(8, 8), head=(6 + 4 * math.sin(t * 12), 0)); expr(L, "worried")
        grandpa(t, "worried")
        cam_head(L, 1.15, -14, 31, t, t0, 0.07, lz=-0.1)
    elif n == 28:  # He shook his head. "I promised."
        grandpa(t, "sad", head=(4, 22 * math.sin((t - 37.4) * 11) if t < 38.4 else 0))
        cam((GX - 0.3, GY - 1.75, 1.0), (GX, GY, 0.68), 29, t, t0, 0.08)
    elif n == 29:  # Crunch. Up to his chest.
        grandpa(t, "shock" if t < 39.9 else "worried"); bits(t, W["crunch3"], GX, GY, 0, 1.2)
        cam((GX + 0.5, GY - 3.2, 1.2), (GX, GY, 0.45), 28, t, t0, 0.08)
    elif n == 30:  # One more secret, and Grandpa was gone.
        grandpa(t, "sad", head=(-8, 0))
        place(L, GX + 1.15, GY - 0.35, -0.36, face=(GX, GY, 0.6)); pose(L, legs=(-80, -80), arms=(50, 50), head=(14, 0)); expr(L, "sad")
        place(D, GX - 1.6, GY + 0.9, face=(GX, GY, 0.6)); pose(D, head=(14, 0), arms=(60, 60), arms_out=(-30, -30)); expr(D, "sad")
        cam((GX + 0.6, GY - 5.6, 3.0), (GX + 0.1, GY, 0.75), 27, t, t0, 0.16)
    elif n == 31:  # Then I read the town law one more time.
        place(L, LX + 1.45, LY - 1.2, face=(LX, LY, 1.8)); pose(L, head=(-12, 0)); expr(L, "worried")
        cam((LX + 0.2, LY - 4.8, 1.5), (LX + 0.68, LY - 0.4, 1.6), 27, t, t0, 0.07)
    elif n == 32:  # "A secret is something you don't say out loud."
        cam((LX + 0.1, LY - 3.4, 1.85), (LX, LY, 1.95), 28, t, t0, 0.14)
    elif n == 33:  # Wait. Grandpa can't say them.
        place(L, LX + 0.5, LY - 1.5, face=(LX + 0.5, 0, 1)); pose(L, arms=(0, 125), arms_out=(5, -25), head=(4, 8 * math.sin(t * 3))); expr(L, "neutral")
        cam_head(L, 1.15, 8, 31, t, t0, 0.07, lz=-0.1)
    elif n == 34:  # But they're not his secrets.
        place(L, LX + 0.5, LY - 1.5, face=(LX + 0.5, 0, 1)); pose(L, arms=(0, 165), arms_out=(5, 5), head=(-6, 0)); expr(L, "shock" if t < 48.6 else "grin")
        cam_head(L, 1.05, -6, 32, t, t0, 0.16, lz=-0.08)
    elif n == 35:  # I rang the town bell. Ding, ding, ding!
        u = max(0.0, t - 49.95); sw = math.sin(u * 14) * 26 * cl(u * 2)
        bpy.data.objects["Bell"].rotation_euler = (0, math.radians(sw), 0)
        place(L, BX + 0.45, BY - 0.35, face=(BX, BY - 3, 1)); pose(L, arms=(0, 168 + sw * 0.4), arms_out=(10, -6), head=(-8, 0)); expr(L, "shock" if t > 50.6 else "grin")
        cam((BX + 0.4, BY - 4.9, 1.4), (BX, BY, 1.8), 25, t, t0, 0.05)
    elif n == 36:  # Everybody came running.
        for i, k in enumerate(("mayor", "f1", "guard", "f2", "baker", "f3", "f0")):
            ch = CH[k]; x = GX + 5.2 - i * 0.95 - 3.6 * (t - t0) + 1.0; y = GY - 0.6 + 0.9 * (i % 2)
            place(ch, x, y, 0.08 * abs(math.sin(t * 15 + i)), face=(x - 3, y, 1.2)); walk(ch, t + i * 0.3, 1.9, 42); expr(ch, "shock" if i % 2 else "worried")
            if k == "guard": ring(ch)
        cam((GX + 1.0, GY - 7.0, 1.6), (GX + 0.8, GY, 1.2), 25, t, t0, 0.03)
    elif n in (37, 38):  # I took a deep breath. And I yelled...
        PROPS["Crate"].location = (GX + 1.4, GY - 1.2, 0.22)
        place(L, GX + 1.4, GY - 1.2, 0.45, face=(GX + 1.2, 0, 1.4))
        crowd(t, "idle", "neutral"); grandpa(t, "worried")
        if n == 37:
            k = sm((t - 52.8) / 0.7); pose(L, arms_out=(10 + 30 * k, 10 + 30 * k), head=(-14 * k, 0)); expr(L, "neutral")
            cam((GX + 0.9, GY - 5.6, 1.6), (GX + 0.6, GY, 1.15), 27, t, t0, 0.06)
        else:
            shout(L, t); expr(L, "shock")
            cam_head(L, 1.25, 6, 30, t, t0, 0.12, lz=-0.08)
    elif n == 39:  # Pop! Grandpa came up an inch.
        grandpa(t, "shock" if t < 55.7 else "happy"); bits(t, W["pop1"], GX, GY, 0, 0.8)
        cam((GX - 0.4, GY - 2.9, 0.95), (GX, GY, 0.5), 28, t, t0, 0.08)
    elif n == 40:  # The mayor coughed. "This is a wig."
        M = CH["mayor"]; place(M, GX - 1.2, GY + 1.6, face=(GX - 0.9, 0, 1)); k = sm((t - 56.95) / 0.3)
        if t < 56.9: pose(M, arms=(0, 110), arms_out=(5, -28), head=(8 + 5 * math.sin(t * 18), 0)); expr(M, "worried")
        else: pose(M, arms=(0, 172), arms_out=(5, -14), head=(4, 0)); expr(M, "sad" if t < 57.35 else "smile")
        w = bpy.data.objects["Wig"]; w.location = (-0.16 * k, 0, 0.47 + 0.34 * k); w.rotation_euler = (0, -0.35 * k, 0)
        for k2, dx in (("f5", -1.3), ("f3", 1.35)):
            place(CH[k2], GX - 1.2 + dx, GY + 2.6, face=(GX - 1.2, GY + 1.6, 1.6)); idle(CH[k2], t); expr(CH[k2], "shock" if t > 57 else "neutral")
        cam((GX - 1.05, GY - 1.5, 1.75), (GX - 1.2, GY + 1.6, 1.65), 29, t, t0, 0.07)
    elif n in (41, 43):  # Pop!
        grandpa(t, "grin"); bits(t, W["pop2"] if n == 41 else W["pop3"], GX, GY, 0, 0.9)
        if n == 41: cam((GX + 0.6, GY - 2.8, 1.0), (GX, GY, 0.55), 28, t, t0, 0.08)
        else: cam((GX - 0.5, GY - 2.6, 1.0), (GX, GY, 0.62), 28, t, t0, 0.08)
    elif n == 42:  # "I can't swim," said the lifeguard.
        M = CH["guard"]; place(M, GX + 1.6, GY + 1.5, face=(GX + 1.2, 0, 1)); pose(M, arms=(20, 20), arms_out=(42, 42), head=(6, 5 * math.sin(t * 5))); expr(M, "worried"); ring(M)
        for k2, dx in (("f4", -1.35), ("f0", 1.3)):
            place(CH[k2], GX + 1.6 + dx, GY + 2.3, face=(GX + 1.6, GY + 1.6, 1.6)); idle(CH[k2], t); expr(CH[k2], "shock")
        cam((GX + 1.45, GY - 2.2, 1.6), (GX + 1.6, GY + 1.5, 1.4), 28, t, t0, 0.07)
    elif n == 44:  # "I ate the wedding cake," said the baker.
        M = CH["baker"]; place(M, GX + 2.7, GY + 0.9, face=(GX + 2.4, 0, 1)); pose(M, arms=(44, 44), arms_out=(-6, -6), head=(6, 5 * math.sin(t * 5))); expr(M, "worried" if t < 61.9 else "happy")
        M["target"] = None; h = (hand(M, "L") + hand(M, "R")) / 2
        PROPS["BigCake"].location = h + Vector((0, -0.14, 0.02)); PROPS["BigCake"].scale = (0.26,) * 3
        place(CH["f2"], GX + 1.5, GY + 2.0, face=(GX + 2.6, GY + 1, 1.6)); idle(CH["f2"], t); expr(CH["f2"], "shock")
        cam((GX + 2.5, GY - 2.2, 1.7), (GX + 2.65, GY + 0.9, 1.5), 28, t, t0, 0.07)
    elif n == 45:  # Pop! Pop! Pop!
        grandpa(t, "grin"); crowd(t, "shout")
        for k in ("pop4", "pop5", "pop6"): bits(t, W[k], GX, GY, 0, 1.0)
        cam((GX + 0.3, GY - 4.4, 1.35), (GX, GY, 1.0), 27, t, t0, 0.06)
    elif n == 46:  # His belly. His knees. His toes!
        grandpa(t, "grin"); hole("Hole", GX, GY)
        if t > W["toes"]: cheer(G, t)
        G["root"].location.z += 0.45 * math.sin(math.pi * cl((t - W["toes"] - 0.05) / 0.4))
        for k in ("belly", "knees", "toes"): bits(t, W[k], GX, GY, 0, 1.2)
        crowd(t, "cheer", "grin"); place(L, GX - 1.3, GY - 0.7, face=(GX, GY, 1)); cheer(L, t)
        cam((GX - 0.2, GY - 5.0, 1.4), (GX - 0.2, GY, 1.1), 26, t, t0, 0.05)
    elif n in (47, 48):  # I hugged him so hard, we both fell over.
        hole("Hole", GX, GY); fall = sm((t - 66.95) / 0.35) if n == 48 else 0.0; run = cl((t - 65.65) / 0.35)
        place(G, GX + 0.3, GY - 1.0, 0.2 * fall, rz=0); G["root"].rotation_euler = (0, math.radians(84 * fall), math.radians(-35))
        place(L, GX - 0.3 - 1.2 * (1 - run) + 0.95 * fall, GY - 1.25 - 0.25 * fall, 0.28 * run + 0.3 * fall, rz=0); L["root"].rotation_euler = (0, math.radians(84 * fall), math.radians(68 - 103 * fall))
        pose(G, arms=(70, 70), arms_out=(-20, -20), head=(8, 0)); expr(G, "happy"); pose(L, arms=(85, 85), arms_out=(-10, -10), legs=(0, 25 * run)); expr(L, "happy")
        crowd(t, "idle" if n == 47 else "cheer", "happy")
        if n == 47: cam((GX + 0.0, GY - 4.6, 1.6), (GX + 0.0, GY - 1.0, 1.3), 28, t, t0, 0.08)
        else: cam((GX + 0.9, GY - 6.2, 1.9), (GX + 0.9, GY - 0.8, 0.8), 26, t, t0, 0.05)
    elif n == 49:  # Now every Sunday, the whole town shouts its secrets out loud.
        crowd(t, "shout"); place(L, GX - 0.7, GY + 0.2, face=(GX - 0.7, -3, 1)); shout(L, t, 5)
        place(P, GX + 0.6, GY + 0.1, face=(GX + 0.6, -3, 1)); shout(P, t, 8)
        cam((GX + 0.2, GY - 5.8, 2.2), (GX, GY + 1.0, 1.3), 25, t, t0, 0.07)
    elif n == 50:  # And Grandpa stays on top of the grass.
        place(G, GX, GY, 0.12 * abs(math.sin(t * 7)), face=(GX, 0, 1)); dance(G, t)
        place(L, GX + 1.25, GY - 0.2, 0.12 * abs(math.sin(t * 7 + 1)), face=(GX + 1.1, 0, 1)); dance(L, t, 1.5)
        cam((GX + 0.6, GY - 5.2, 0.9), (GX + 0.55, GY, 1.05), 26, t, t0, 0.06)
    elif n == 51:  # Except in May.
        PROPS["May"].location = (GX - 0.95, GY - 1.0, 1.55); PROPS["May"].rotation_euler = (0, 0.04 * math.sin(t * 5), 0)
        place(G, GX + 0.6, GY + 0.8, rz=0); pose(G, arms=(-28, -28), arms_out=(-6, -6)); expr(G, "neutral")
        cam((GX - 0.2, GY - 5.0, 1.5), (GX - 0.25, GY - 0.6, 1.5), 27, t, t0, 0.06)
    elif n == 52:  # Every May, Grandpa sinks one inch. And he won't tell me why.
        d = 0.1 * step(t, W["inch"], 0.12); bits(t, W["inch"], GX, GY, 0, 0.6)
        grandpa(t, "smile" if t < 74.9 else "wink", depth=d); pose(G, arms=(-30, -30), arms_out=(-8, -8), head=(-4 if t > 74.9 else 4, -10)); G["target"] = None
        place(L, GX + 1.1, GY - 0.5, face=(GX, GY, 1)); pose(L, arms=(72, 72), arms_out=(-36, -36), head=(-10, 0)); expr(L, "neutral")
        cam((GX + 0.7, GY - 4.4, 1.25), (GX + 0.45, GY, 0.95), 27, t, t0, 0.07)
    elif n == 53:  # My birthday's in June. (behind his back: a present)
        place(G, GX, GY, -0.1, rz=0); hole("Hole", GX, GY)
        pose(G, arms=(-38, -38), arms_out=(-12, -12), head=(0, 12)); expr(G, "smile")
        PROPS["Gift"].location = (GX, GY + 0.5, 0.92); PROPS["Gift"].rotation_euler = (0, 0.05 * math.sin(t * 6), 0)
        lean = sm((t - 76.3) / 0.5)
        place(L, GX + 0.95, GY - 0.9, face=(GX + 0.7, GY + 4, 1)); L["target"] = None
        pose(L, arms_out=(8 + 40 * lean, 8 + 40 * lean)); L["root"].rotation_euler[1] = math.radians(8 * lean); expr(L, "neutral" if t < 76.4 else ("shock" if t < 76.95 else "grin"))
        cam((GX + 0.55, GY + 4.2, 1.6), (GX + 0.25, GY, 1.15), 28, t, t0, 0.1)
