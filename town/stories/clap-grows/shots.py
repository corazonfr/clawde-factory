# "In This Town: Clap for Something and It Grows" - scene build + per-frame state, timed to voice/words.json
# (Adam, true 1.35x pitched, 82.8 s). Run inside Blender (town/tools/bl.py): build() once, then state(f) before each frame.
# First person: the narrator is Leo. The kitten, house, bus, mosquito, airplane and moon are props defined in this file.
import sys, math, importlib
sys.path.insert(0, r"D:/clawde-factory/town/engine")
importlib.invalidate_caches()
import blocky as B, sets as S
importlib.reload(B); importlib.reload(S)
import bpy
from mathutils import Vector

FPS = 24
END = 84.4
TOTAL = int(round(END * FPS))
MARKER = "Kit_head"
NP = 16
# every moment something grows: a poof hides the jump
PF = dict(duck=1.72, duck2=3.3, sand=10.4, mosq=14.92, dog=23.34, horse=26.9, h1=28.95, h2=29.34, h3=29.74, home=63.9, tree=64.8, leo=65.62, moon=82.42)
SHOTS = [0.0, 1.62, 2.33, 4.34, 5.98, 6.78, 7.66, 8.7, 9.84, 11.38, 12.29, 13.03, 14.72, 15.79, 16.99, 18.91, 20.05, 20.83, 22.04, 23.2, 23.76, 25.32, 26.72, 27.9, 28.85, 30.07,
         31.69, 33.07, 34.13, 35.22, 36.3, 36.8, 37.3, 38.0, 38.88, 39.86, 41.5, 43.36, 45.02, 45.88, 47.14, 47.98, 49.48, 50.88, 51.94, 52.9, 54.24, 55.39, 56.18, 56.78, 57.94, 58.89, 60.08, 60.82, 61.85, 62.48, 62.94, 63.24,
         63.55, 64.32, 65.45, 66.2, 67.05, 68.3, 69.52, 70.95, 71.8, 73.15, 74.14, 75.01, 76.57, 78.3, 79.21, 80.32, 81.28, 82.3, 83.05]
HITS = [(v, 0.6) for v in PF.values()] + [(29.74, 0.9), (33.6, 0.7), (34.7, 0.7), (36.9, 1.1), (39.9, 0.6), (45.06, 0.6), (56.23, 0.6), (66.26, 0.6), (82.42, 1.2), (83.2, 1.2)]

# ---------------- places ----------------
STG, KIT = 300.0, 500.0
LX, LY = 12.0, 16.0                   # town law sign
HX, HY = -18.0, 4.0                   # our little house (front wall y = 2)
PX = -27.0                            # the birthday party on the lawn beside it
BIG, HOLD = 9.0, 14.0                 # kitten sizes: beside the house, and holding Grandpa over it

LEO = dict(shirt="#e2453c", pants="#2f4f8a", skin="#f3c9a3", hair="#3a2a20", hair_style="fringe", top="hoodie", kid=True)
CAST = {
    "leo": ("Leo", LEO, 0.78),
    "mia": ("Mia", dict(shirt="#f2cf4a", pants="#f2cf4a", skin="#f3c9a3", hair="#3a2a20", hair_style="bun", top="sweater", accent="#ffffff", sole="#f4f4f4"), 0.42),
    "gp": ("Grandpa", dict(shirt="#4f8a6a", pants="#6b5a44", skin="#f3c9a3", hair="#eceae4", hair_style="fringe", top="sweater", accent="#f2dfb0"), 1.0),
    "dad": ("Dad", dict(shirt="#3f6fb5", pants="#3d3d44", skin="#f3c9a3", hair="#3a2a20", hair_style="fringe", top="jacket", accent="#f4f1ea"), 1.0),
    "mom": ("Mom", dict(shirt="#5dbf8a", pants="#3d3d44", skin="#f3c9a3", hair="#7a4a2a", hair_style="long", top="dress", accent="#f4f1ea"), 1.0),
    "mail": ("Mail", dict(shirt="#6fa8dc", pants="#2f3f6a", skin="#b9805a", hair="#1d1a22", hair_style="cap", top="jacket", accent="#2f4f9a"), 1.0),
    "mayor": ("Mayor", dict(shirt="#5a2f6a", pants="#3a2348", skin="#e0a77f", hair="#1d1a22", hair_style="hat", top="jacket", accent="#f2cf4a"), 1.0),
}
FOLKS = [("#5d9a5a", "#4a4d55", "#8a5a3c", "#1d1a22", "long", "tee"), ("#9a6ad5", "#6b4a2a", "#e0a77f", "#3a2a20", "spiky", "hoodie"),
         ("#e08ab0", "#3b5b9a", "#f3c9a3", "#c9a441", "bun", "jacket"), ("#c8643a", "#2f4f8a", "#b9805a", "#1d1a22", "spiky", "tee"),
         ("#3fb0c0", "#3d3d44", "#ffd9b8", "#7a4a2a", "curly", "sweater"), ("#e8c45a", "#5d3a7a", "#8a5a3c", "#2a201a", "long", "dress")]
for i in range(6):
    sh, pa, sk, ha, hs, tp = FOLKS[i]
    CAST[f"f{i}"] = (f"Folk{i}", dict(shirt=sh, pants=pa, skin=sk, hair=ha, hair_style=hs, top=tp, accent=["#f4f1ea", "#f2cf4a", "#e2453c", "#3f9fd5"][i % 4]), 0.78 if i % 3 == 1 else 1.0)
BASE = {n: s for (n, kw, s) in CAST.values()}
FINGERS = ("Folk0", "Folk2", "Folk4", "Mom", "Dad")
BUBS = {"no": ("MIA, NO!", 1.5, 0.45), "small": ("MAKE IT\nSMALL!", 1.5, 0.75), "town": ("CLAP FOR\nTHE TOWN!", 1.7, 0.75), "crazy": ("ARE YOU\nCRAZY?", 1.5, 0.75), "meow": ("MEOW", 1.05, 0.45)}
MOVERS = ["Kit", "Duck", "Sand", "Mosq", "Plane", "Moon", "Stars", "Car", "Bus", "X2", "March", "Dec", "Mini", "Tutu"] + [f"Th{k}" for k in range(5)] + [f"Bl{k}" for k in range(4)] \
    + [f"Pf{k}" for k in range(NP)] + [f"Bub_{k}" for k in BUBS]

# ---------------- helpers (shared with name-turns) ----------------
def sm(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
def cl(x): return max(0.0, min(1.0, x))
def rnd(i, k=0): return (math.sin(i * 127.1 + k * 311.7) * 43758.5453) % 1.0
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
def reconnect():
    o = bpy.data.objects
    CH.clear(); PROPS.clear()
    for k, (n, kw, s) in CAST.items():
        CH[k] = {"root": o[n], "neck": o[f"{n}_neck"], "arms": [o[f"{n}_shoulderL"], o[f"{n}_shoulderR"]],
                 "legs": [o[f"{n}_hipL"], o[f"{n}_hipR"]], "face": o[f"{n}_face"], "name": n, "skin": kw["skin"]}
    for n in MOVERS: PROPS[n] = o[n]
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
def hc(ch):
    r = ch["root"]
    return Vector(r.location) + r.rotation_euler.to_matrix() @ Vector((0, 0, r.scale.z * 1.72))
def hand(ch, side="R"):
    bpy.context.view_layer.update()
    return bpy.data.objects[f"{ch['name']}_hand{side}"].matrix_world.translation.copy()
def hold(prop, ch, side="R", off=(0, 0, 0)):
    ch["target"] = None
    p = PROPS[prop]; p.location = hand(ch, side) + Vector(off)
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
def poof(t, key, x, y, z, r=0.9):
    """a burst of white puffs centred on (x, y, z); biggest 0.1 s after PF[key], gone after 0.6 s"""
    u = t - (PF[key] if isinstance(key, str) else key) + 0.06
    if not 0 <= u < 0.62: return
    g = sm(u / 0.13) * (1 - sm((u - 0.2) / 0.42)); sp = 0.35 + 0.75 * math.sqrt(u / 0.62)
    for i in range(NP):
        a = i * 2.39996; h = -0.9 + 1.8 * (i + 0.5) / NP; q = math.sqrt(1 - h * h); p = PROPS[f"Pf{i}"]
        p.location = (x + r * sp * q * math.cos(a), y + r * sp * q * math.sin(a) * 0.8 - 0.15 * r, z + r * sp * h + 0.25 * u)
        p.scale = (max(r * (0.55 + 0.35 * rnd(i)) * g, 1e-3),) * 3; p.rotation_euler = (a, u * 3 + i, 0)
def bub(k, x, y, z, t=0.0, t0=-1.0, s=1.0):
    """speech bubble k pops up at t0"""
    p = PROPS[f"Bub_{k}"]; u = cl((t - t0) / 0.14); s *= u * (1 + 0.25 * math.sin(u * math.pi))
    p.location = (x, y, z); p.scale = (max(s, 1e-3),) * 3; p.rotation_euler = (0, 0.03 * math.sin(t * 5), 0)

# ---------------- this story's props ----------------
def kitten(name):
    """a sitting ginger kitten facing -y, ~0.6 m to the ears at scale 1; root on the ground. Pivots: _tor (torso, scale z to stretch),
    _neck, _jaw (open x), _pawL/_pawR (swing x), _tail; pupils _pup-1/_pup1 (scale)"""
    c = B.col("Props"); r = B.empty(name, (0, -500, -60), coll=c); M = B.mat
    fur, dk, wh = M("kitFur", "#f09a3e", 0.85), M("kitDark", "#c56a1f", 0.85), M("kitWhite", "#fff4e4", 0.85)
    b = lambda n, sz, loc, m, p, bev=0.04, segs=4: B.block(f"{name}_{n}", sz, loc, bev, m, p, c, segs=segs)
    tor = B.empty(f"{name}_tor", (0, 0, 0.03), r, c)
    b("body", (0.25, 0.22, 0.32), (0, 0.0, 0.15), fur, tor, 0.09); b("bib", (0.15, 0.06, 0.2), (0, -0.095, 0.17), wh, tor, 0.03)
    for k in range(3): b(f"bstr{k}", (0.255, 0.1, 0.03), (0, 0.065, 0.1 + 0.075 * k), dk, tor, 0.012)
    for s in (-1, 1): b(f"hau{s}", (0.11, 0.22, 0.15), (s * 0.12, 0.0, 0.08), fur, r, 0.05); b(f"foot{s}", (0.085, 0.12, 0.05), (s * 0.125, -0.12, 0.028), wh, r, 0.02)
    for s, n in ((1, "L"), (-1, "R")):
        p = B.empty(f"{name}_paw{n}", (s * 0.06, -0.09, 0.22), r, c); b(f"leg{n}", (0.075, 0.075, 0.19), (0, -0.02, -0.1), fur, p, 0.03); b(f"toe{n}", (0.085, 0.1, 0.06), (0, -0.035, -0.19), wh, p, 0.025)
    n = B.empty(f"{name}_neck", (0, -0.02, 0.33), r, c)
    b("head", (0.36, 0.27, 0.28), (0, -0.02, 0.12), fur, n, 0.1, 5)
    for s in (-1, 1):
        b(f"ear{s}", (0.11, 0.05, 0.13), (s * 0.115, 0.0, 0.28), fur, n, 0.03).rotation_euler[1] = s * 0.25; b(f"earIn{s}", (0.055, 0.02, 0.075), (s * 0.115, -0.026, 0.275), M("kitPink", "#f49aa8", 0.7), n, 0.01).rotation_euler[1] = s * 0.25
        b(f"eyeRim{s}", (0.106, 0.018, 0.12), (s * 0.09, -0.149, 0.135), M("catEye", "#2a2a1a", 0.2), n, 0.008); b(f"eye{s}", (0.092, 0.02, 0.105), (s * 0.09, -0.152, 0.135), M("kitEye", "#8fd44a", 0.2), n, 0.009)
        pp = B.empty(f"{name}_pup{s}", (s * 0.09, -0.163, 0.135), n, c); b(f"pupil{s}", (0.05, 0.012, 0.085), (0, 0, 0), M("kitInk", "#15121a", 0.15), pp, 0.005)
        b(f"glint{s}", (0.022, 0.008, 0.026), (s * 0.09 - 0.014, -0.173, 0.163), M("glint", "#ffffff", 0.3, emit=0.8), n, 0.003)
        for k in range(2): b(f"wsk{s}{k}", (0.15, 0.006, 0.007), (s * 0.19, -0.155, 0.045 + 0.03 * k), wh, n, 0.002).rotation_euler[1] = s * (0.08 - 0.18 * k)
    b("muz", (0.16, 0.06, 0.075), (0, -0.155, 0.045), wh, n, 0.028); b("nose", (0.045, 0.025, 0.03), (0, -0.188, 0.078), M("kitPink", "#f49aa8", 0.7), n, 0.01)
    for k, x in enumerate((-0.07, 0.0, 0.07)): b(f"hstr{k}", (0.03, 0.12, 0.06), (x, -0.09, 0.245), dk, n, 0.012)
    j = B.empty(f"{name}_jaw", (0, -0.1, 0.012), n, c); b("jawB", (0.13, 0.08, 0.035), (0, -0.045, -0.008), wh, j, 0.015); b("tongue", (0.07, 0.06, 0.01), (0, -0.05, 0.012), M("kitPink", "#f49aa8", 0.7), j, 0.004)
    t = B.empty(f"{name}_tail", (0.0, 0.1, 0.05), r, c); b("t0", (0.06, 0.06, 0.26), (0, 0, 0.12), fur, t, 0.025); b("t1", (0.065, 0.065, 0.09), (0, 0, 0.28), dk, t, 0.028)
    return r
def little_house(name="Home"):
    """our house, parented to one empty so it can grow: 5 x 4 m, wall 2.35, roof top 3.45; front wall at local y -2"""
    c = B.col("Set"); r = B.empty(name, (HX, HY, 0), coll=c); M = B.mat; b = lambda n, sz, loc, m, bev=0.04: B.block(f"{name}_{n}", sz, loc, bev, m, r, c)
    b("wall", (5, 4, 2.35), (0, 0, 1.175), M("homeWall", "#fff0c8", 0.75), 0.06); rf = M("homeRoof", "#c8453a", 0.7)
    b("roof0", (5.7, 4.6, 0.42), (0, 0, 2.5), rf, 0.06); b("roof1", (4.6, 3.4, 0.42), (0, 0, 2.88), rf, 0.06); b("roof2", (3.2, 2.0, 0.36), (0, 0, 3.24), rf, 0.06); b("chim", (0.5, 0.5, 0.9), (1.5, 0.6, 3.4), M("brick", "#c0553f", 0.85))
    b("door", (0.95, 0.1, 1.85), (0, -2.02, 0.925), M("homeDoor", "#3f9fd5", 0.5)); b("knob", (0.09, 0.09, 0.09), (0.32, -2.1, 0.92), M("brass", "#f2c040", 0.25))
    for x in (-1.6, 1.6): b(f"winF{x}", (1.12, 0.08, 1.02), (x, -2.01, 1.35), M("trim", "#f4f1ea", 0.6)); b(f"win{x}", (0.95, 0.1, 0.85), (x, -2.02, 1.35), M("window", "#a8d4f0", 0.15, spec=0.8)); b(f"box{x}", (1.1, 0.25, 0.18), (x, -2.12, 0.74), M("stem", "#3f9a3c", 0.8))
    b("step", (1.3, 0.5, 0.12), (0, -2.25, 0.06), M("walk", "#c9c4ba", 0.8)); return r
def bus(name):
    """a yellow school bus ~5 m along local x, side toward -y; root on the ground"""
    c = B.col("Props"); r = B.empty(name, (0, -500, -60), coll=c); M = B.mat; b = lambda n, sz, loc, m, bev=0.05, s=3: B.block(f"{name}_{n}", sz, loc, bev, m, r, c, segs=s)
    y, k_ = M("busY", "#f7b51e", 0.4), M("tyre", "#2a2a2e", 0.7)
    b("body", (4.4, 1.9, 1.7), (-0.3, 0, 1.4), y, 0.16); b("hood", (1.0, 1.7, 0.85), (2.3, 0, 0.98), y, 0.14); b("band", (4.45, 1.94, 0.09), (-0.3, 0, 1.18), k_, 0.02)
    for k in range(5): b(f"w{k}", (0.62, 1.94, 0.55), (-2.0 + 0.82 * k, 0, 1.72), M("carGlass", "#2f3f5a", 0.1, spec=0.8), 0.04)
    for x in (-1.6, 1.9):
        for s in (-1, 1): b(f"wh{x}{s}", (0.75, 0.3, 0.75), (x, s * 0.85, 0.38), k_, 0.26, 4)
    tx = sign(f"{name}_sg", "SCHOOL", (0, 0, 0), size=0.42, board=(2.3, 0.05, 0.42), bg="#ffd86a", fg="#1d1a22", coll=c); tx.parent = r; tx.location = (-0.3, -0.98, 0.82); return r
def mosquito(name):
    """a mosquito facing -y, big enough to ride at scale 1 (~2 m long); root at its belly. Wings _w-1/_w1 flap about y"""
    c = B.col("Props"); r = B.empty(name, (0, -500, -60), coll=c); M = B.mat; b = lambda n, sz, loc, m, p=None, bev=0.05: B.block(f"{name}_{n}", sz, loc, bev, m, p or r, c, segs=4)
    g, d = M("mosA", "#6a6f86", 0.5), M("mosB", "#3a3d50", 0.5)
    b("tho", (0.5, 0.6, 0.5), (0, -0.1, 0.2), g, bev=0.18)
    for k in range(4): b(f"ab{k}", (0.42 - 0.06 * k, 0.36, 0.4 - 0.06 * k), (0, 0.35 + 0.3 * k, 0.14 - 0.06 * k), d if k % 2 else g, bev=0.12)
    b("head", (0.42, 0.36, 0.38), (0, -0.58, 0.26), g, bev=0.14); b("nose", (0.05, 0.75, 0.05), (0, -1.05, 0.12), d, bev=0.02).rotation_euler[0] = 0.25
    for s in (-1, 1):
        b(f"eyeW{s}", (0.2, 0.12, 0.24), (s * 0.13, -0.73, 0.36), M("trim_#ffffff", "#ffffff", 0.5), bev=0.05); b(f"eyeP{s}", (0.09, 0.03, 0.12), (s * 0.11, -0.8, 0.36), M("kitInk", "#15121a", 0.15), bev=0.01); b(f"ant{s}", (0.03, 0.3, 0.03), (s * 0.12, -0.72, 0.62), d, bev=0.01).rotation_euler[0] = -0.7
        w = B.empty(f"{name}_w{s}", (s * 0.2, 0.05, 0.46), r, c); m = M("mosWing", "#dff2ff", 0.15); b(f"wing{s}", (1.15, 0.42, 0.02), (s * 0.6, 0.12, 0), m, w, 0.008).rotation_euler[2] = s * 0.25
        for k in range(3): b(f"leg{s}{k}", (0.04, 0.04, 0.85), (s * 0.42, -0.25 + 0.3 * k, -0.25), d, bev=0.01).rotation_euler = (0.25 * (k - 1), -s * 0.45, 0)
    return r
def plane(name):
    """an airliner, nose along local -x, 1 m long; root at its centre"""
    c = B.col("Props"); r = B.empty(name, (0, -500, -60), coll=c); M = B.mat; b = lambda n, sz, loc, m, bev=0.02: B.block(f"{name}_{n}", sz, loc, bev, m, r, c, segs=4)
    w, rd = M("planeW", "#ffffff", 0.3), M("planeR", "#e2453c", 0.4)
    b("fus", (1.0, 0.16, 0.17), (0, 0, 0), w, 0.07); b("str", (0.86, 0.165, 0.025), (0.02, 0, -0.02), rd, 0.004); b("wing", (0.2, 1.0, 0.025), (0.02, 0, -0.03), w, 0.01); b("tail", (0.13, 0.02, 0.2), (0.43, 0, 0.15), rd, 0.008); b("tw", (0.1, 0.36, 0.02), (0.45, 0, 0.06), w, 0.008)
    for s in (-1, 1): b(f"eng{s}", (0.14, 0.07, 0.07), (-0.05, s * 0.26, -0.08), rd, 0.025)
    for k in range(9): b(f"wn{k}", (0.04, 0.168, 0.035), (-0.32 + 0.075 * k, 0, 0.035), M("carGlass", "#2f3f5a", 0.1, spec=0.8), 0.004)
    b("cock", (0.06, 0.12, 0.05), (-0.455, 0, 0.045), M("carGlass", "#2f3f5a", 0.1, spec=0.8), 0.01); return r
def moon(name):
    """a blocky glowing moon (1 m across) with a face toward -y; scale the root"""
    c = B.col("Props"); r = B.empty(name, (0, -500, -60), coll=c); m = B.mat("moonBody", "#f6edc4", 0.9, emit=0.75)
    p = [B.block(f"{name}_b", (1, 0.5, 1), (0, 0, 0), 0.24, m, r, c, segs=6)]
    for k, (x, z, s) in enumerate(((-0.34, 0.3, 0.13), (0.36, 0.2, 0.09), (0.3, -0.34, 0.14), (-0.38, -0.2, 0.08), (0.08, 0.41, 0.08))): p.append(B.block(f"{name}_c{k}", (s, 0.03, s), (x, -0.245, z), 0.012, B.mat("moonCr", "#d9cc98", 0.9, emit=0.5), r, c))
    p.append(S.face_plate(f"{name}_face", 0.62, (0, -0.262, -0.02), r, c, "moon"))
    for q in p: q.visible_shadow = False
    return r
def mini_town(name):
    """the next town over, tiny: a cluster of little houses, a road and a sign on a 1.7 m patch"""
    c = B.col("Props"); r = B.empty(name, (0, -500, -60), coll=c); M = B.mat; b = lambda n, sz, loc, m, bev=0.008: B.block(f"{name}_{n}", sz, loc, bev, m, r, c, segs=2)
    b("pad", (1.7, 0.8, 0.02), (0, 0, 0.01), M("miniPad", "#8fd46a", 0.9)); b("road", (1.7, 0.12, 0.008), (0, -0.12, 0.022), M("road", "#55575f", 0.85), 0)
    for k in range(9):
        x, y = -0.72 + 0.18 * k, 0.12 + 0.14 * (k % 2); h = 0.12 + 0.05 * ((k * 7) % 4) / 3
        b(f"h{k}", (0.13, 0.11, h), (x, y, 0.02 + h / 2), M(f"mini{k % 5}", ["#9fc6e8", "#f4a3a3", "#f2d27a", "#c7e3a6", "#b9a6e0"][k % 5], 0.7)); b(f"r{k}", (0.15, 0.1, 0.03), (x, y, 0.035 + h), M("roof_#a8453a", "#a8453a", 0.7)); b(f"r2{k}", (0.1, 0.06, 0.03), (x, y, 0.06 + h), M("roof_#a8453a", "#a8453a", 0.7)); b(f"d{k}", (0.03, 0.01, 0.05), (x, y - 0.056, 0.045), M("door", "#7a4a2a", 0.6), 0.002)
    for k in range(4): b(f"c{k}", (0.07, 0.035, 0.03), (-0.6 + 0.38 * k, -0.12 + 0.025 * (-1) ** k, 0.042), M(f"miniC{k}", ["#e2453c", "#3f9fd5", "#f2cf4a", "#ffffff"][k], 0.4))
    s = sign(f"{name}_sg", "NEXT TOWN", (0, 0, 0), size=0.1, board=(0.72, 0.02, 0.15), bg="#3f9a5a", fg="#ffffff", coll=c); s.parent = r; s.location = (0, -0.34, 0.2)
    for x in (-0.28, 0.28): b(f"p{x}", (0.02, 0.02, 0.2), (x, -0.33, 0.1), M("metalGrey", "#8d949c", 0.25), 0.002)
    return r

# ---------------- build ----------------
CH, PROPS = {}, {}
def build():
    B.wipe()
    st = B.col("Set"); pr = B.col("Props"); o = bpy.data.objects
    pole = B.mat("metalGrey", "#8d949c", 0.25); wood = B.mat("wood", "#8a5a34", 0.6); red = B.mat("calRed", "#c8302c", 0.5)
    B.ground(st)
    for i, x in enumerate(range(-60, 41, 10)):
        B.house(st, x, 23, 7, 6, 4.2 + (i % 3) * 0.8, ["#f2d27a", "#9fc6e8", "#f4a3a3", "#c7e3a6", "#e8b98a", "#9fc6e8", "#b9a6e0"][i % 7], ["#a8453a", "#4a5a7a", "#6a4a3a"][i % 3], face=-1)
    for x in range(-55, 36, 10): B.tree(st, float(x), 19.5, 0.9)
    for sx in (-1, 1): B.block(f"LawPole{sx}", (0.1, 0.1, 2.5), (LX + sx * 0.95, LY + 0.08, 1.25), 0.02, pole, coll=st)
    sign("LawTop", "TOWN LAW", (LX, LY, 2.6), size=0.34, board=(2.4, 0.07, 0.5), bg="#c8302c", fg="#ffffff", coll=st)
    sign("LawSign", "NO\nCLAPPING", (LX, LY, 1.85), size=0.38, board=(2.4, 0.07, 0.92), bg="#f4f1ea", fg="#1d1a22", coll=st)
    for k, x in enumerate((7.5, 16.5)): S.lamp_post(f"SLamp{k}", x, 15.4, energy=170)
    # home, two growing trees, the party
    little_house(); S.grow_tree("GT0", HX - 5.2, HY + 2.0, 0.8); S.grow_tree("GT1", HX + 5.0, HY + 1.5, 0.8)
    S.show_table("Tab", PX + 1.5, 0.6, 2.0, "#f7a6c9"); S.big_cake("Cake"); o["Cake"].location = (PX + 1.5, 0.6, 0.79); o["Cake"].scale = (0.42,) * 3
    for sx in (-1, 1): B.block(f"BanP{sx}", (0.09, 0.09, 3.1), (PX + 0.2 + sx * 2.3, 1.7, 1.55), 0.02, wood, coll=st)
    sign("Banner", "HAPPY BIRTHDAY\nGRANDPA!", (PX + 0.2, 1.65, 2.75), size=0.42, board=(4.5, 0.05, 1.05), bg="#3f9fd5", fg="#ffffff", coll=st)
    for k, cc in enumerate(("#e2453c", "#f2cf4a", "#5dbf8a", "#9a6ad5")): S.balloon(f"Bl{k}", cc)
    # school play, kitchen
    S.stage(STG, 4.0); S.kitchen(KIT)
    for n in o:
        if n.name.startswith(("stg_pod", "stg_seal", "stg_mic", "kit_pancake", "kit_butter", "kit_plate", "kit_juice", "kit_cloth")): n.hide_render = True
    B.block("StgG", (60, 50, 0.1), (STG, 0, -0.05), 0, B.mat("grass", "#6cbf4f", 0.9), coll=st)
    sign("StgS", "SCHOOL PLAY", (STG, 5.6, 3.75), size=0.55, board=(4.6, 0.06, 0.8), bg="#f2cf4a", fg="#1d1a22", coll=st)
    # props
    kitten("Kit"); S.duck("Duck"); S.sandwich("Sand", 0, -500, -60); mosquito("Mosq"); plane("Plane"); moon("Moon"); S.stars("Stars"); S.car("Car", "#3f9fd5"); bus("Bus"); mini_town("Mini"); S.tutu("Tutu")
    sign("X2", "1 CLAP\n= x2", (0, -500, -60), size=0.42, board=(1.7, 0.06, 1.1), bg="#f2cf4a", fg="#1d1a22", coll=pr); B.block("X2p", (0.09, 0.09, 1.7), (0, 0.06, -0.85), 0.02, pole, o["X2"], pr)
    for n, tx in (("March", "MARCH"), ("Dec", "DECEMBER")):
        sign(n, tx, (0, -500, -60), size=0.2, board=(1.25, 0.05, 0.75), bg="#f4f1ea", fg="#1d1a22", coll=pr); B.block(f"{n}Top", (1.29, 0.08, 0.18), (0, 0, 0.4), 0.02, red, o[n], pr)
    yarn = [B.mat("yarnA", "#5fa882", 0.9), B.mat("yarnB", "#f2dfb0", 0.9)]
    for k in range(5): B.block(f"Th{k}", (0.055, 0.055, 1.0), (0, -500, -60), 0.02, yarn[k % 2], coll=pr)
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
    for n in FINGERS:   # wiggling fingers for the school play
        m = o[f"{n}_handL"].data.materials[0]
        for s in "LR":
            for k in range(4): B.block(f"{n}_fg{s}{k}", (0.05, 0.07, 0.17), (-0.087 + 0.058 * k, 0, -0.14), 0.02, m, o[f"{n}_hand{s}"], cc)
    reconnect()

def hide_all():
    o = bpy.data.objects
    for ch in CH.values():
        ch["root"].location = (0, -500, -50); ch["root"].rotation_euler = (0, 0, 0); ch["seated"] = False; ch["target"] = None
        expr(ch, "smile"); pose(ch)
    for p in PROPS.values():
        p.location = (0, -500, -60); p.rotation_euler = (0, 0, 0); p.scale = (1, 1, 1)
    o["Home"].scale = (1,) * 3; o["Home"].location = (HX, HY, 0); o["GT0"].scale = o["GT1"].scale = (0.8,) * 3
    for n in FINGERS:
        for s in "LR":
            for k in range(4): o[f"{n}_fg{s}{k}"].hide_render = True
    for q in o:
        if q.name.startswith(("kit_table", "kit_tleg")): q.hide_render = False

# ---------------- this story's moves ----------------
def swing(ch, k, up=75, e=None):
    """k = 1: hands together in front, k = 0: hands apart"""
    for a, s in zip(ch["arms"], (-1, 1)): a.rotation_euler = (math.radians(-up), 0, math.radians(s * (-14 + 50 * k)))
    if e: expr(ch, e)
def clap(ch, t, times=None, up=75, e=None, seed=0.0, rate=9.0):
    """claps at `times` (contact exactly on each), or applauds continuously"""
    if times is None: k = abs(math.sin(t * rate + seed)) ** 0.7
    else: k = max(max(0.0, 1 - abs(t - x) / 0.2) for x in times)
    swing(ch, k, up, e)
def wiggle(ch, t, seed=0, up=160):
    o = bpy.data.objects; a = math.sin(t * 5 + seed) * 8
    pose(ch, arms_out=(up + a, up - a), head=(-4, 5 * math.sin(t * 3 + seed)))
    for s in "LR":
        for k in range(4): q = o[f"{ch['name']}_fg{s}{k}"]; q.hide_render = False; q.rotation_euler = (0.45 * math.sin(t * 22 + k * 1.4 + seed), 0, 0)
def kit(x, y, s, t, z=0.0, rz=0.0, head=(0, 0, 0), jaw=0.0, up=0.0, paw=(0, 0), pup=1.0):
    """head = (nod, turn, tilt) degrees; up 0..1 stretches tall; pup widens the pupils; paw = swing forward in degrees"""
    o = bpy.data.objects; p = PROPS["Kit"]; p.location = (x, y, z); p.scale = (s,) * 3; p.rotation_euler = (0, 0, math.radians(rz))
    o["Kit_tor"].scale = (1 - 0.1 * up, 1, 1 + 0.5 * up); n = o["Kit_neck"]; n.location.z = 0.33 + 0.15 * up; n.rotation_euler = tuple(math.radians(q) for q in (head[0], head[2], head[1]))
    o["Kit_jaw"].rotation_euler[0] = math.radians(jaw); o["Kit_tail"].rotation_euler = (math.radians(-35), math.radians(35 * math.sin(t * 3.2)), 0)
    for k, a in zip("LR", paw): q = o[f"Kit_paw{k}"]; q.rotation_euler[0] = math.radians(-a); q.location.z = 0.22 + 0.1 * up
    for q in (-1, 1): o[f"Kit_pup{q}"].scale = (pup, 1, min(1.12, 0.8 + 0.2 * pup))
def jaw_at():
    bpy.context.view_layer.update(); return bpy.data.objects["Kit_jaw"].matrix_world @ Vector((0, -0.085, 0.0))
def threads(t, n, top, gx, gy, gz, s=1.0):
    """n whole threads from Grandpa's shoulders (feet at gz) up to `top`; the others are snapped, waving stubs"""
    order = [2, 0, 4, 1, 3]
    for k in range(5):
        p = PROPS[f"Th{k}"]; x = gx + (-0.42 + 0.21 * k) * s; a = Vector((x, gy + 0.16 * s, gz + 1.44 * s)); whole = order.index(k) < n
        b = Vector((top.x + (-0.3 + 0.15 * k) * s, top.y, top.z)) if whole else a + Vector((0.1 * math.sin(t * 9 + k), 0.02, 0.3)) * s
        d = b - a; p.location = (a + b) / 2; p.scale = (s, s, d.length); p.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
def nthreads(t): return 5 - sum(t >= x + 0.03 for x in (39.9, 45.06, 56.23, 66.26))
def dangle(t, n=None, e="shock", z=0.0):
    """the giant kitten sits behind the house and holds Grandpa over the roof by his sweater"""
    sw = 0.12 * math.sin(t * 2.4); kit(HX, HY + 4.6, HOLD, t, z=z, up=1.0, head=(0, 5 * math.sin(t * 1.7), 3 * math.sin(t * 1.3)), jaw=5, pup=1.25)
    j = jaw_at(); G = CH["gp"]; gz = j.z - 2.42; place(G, j.x + sw, j.y - 0.35, gz, rz=sw * 0.8); G["root"].rotation_euler[1] = -sw * 0.5
    q = math.sin(t * 9); pose(G, arms=(30 + 20 * q, 30 - 20 * q), arms_out=(48, 48), legs=(28 * q, -28 * q), head=(4, 14 * math.sin(t * 2.7))); expr(G, e)
    threads(t, nthreads(t) if n is None else n, j, j.x + sw, j.y - 0.35, gz); return j, gz
def crowd(t, e="grin", y0=-3.4, x0=HX, skip=()):
    for i, (k, x, y) in enumerate((("mom", -1.0, 0.0), ("dad", 1.0, 0.1), ("f0", -2.1, 0.7), ("mayor", 2.1, 0.7), ("f4", 0.0, 0.9), ("mail", -2.9, -0.3), ("f2", 2.9, -0.2), ("f3", -0.5, -1.1), ("f1", 0.7, -1.2))):
        if k in skip: continue
        ch = CH[k]; place(ch, x0 + x, y0 + y, 0, face=(x0 + x * 0.6, y0 - 9, 1))
        clap(ch, t, None, 80 + 10 * (i % 3), e, i * 1.7, 8.5 + i % 3); ch["neck"].rotation_euler = (math.radians(-6), 0, 0.12 * math.sin(t * 4 + i))
def balloons(t, x=PX):
    for k, (dx, dy) in enumerate(((-2.0, 1.4), (2.5, 1.3), (-1.6, 1.8), (2.9, 1.9))): p = PROPS[f"Bl{k}"]; p.location = (x + dx, dy, 0.2 + 0.25 * (k % 2)); p.rotation_euler = (0, 0.07 * math.sin(t * 1.8 + k), 0)
def grow(t, key, a, b, d=0.16):
    """from a to b at PF[key], with a springy overshoot"""
    u = t - PF[key]
    if u < 0: return a
    k = min(1.0, u / d); return a + (b - a) * (k + 0.22 * math.sin(min(u / 0.45, 1) * math.pi * 2) * math.exp(-u * 5))
def calendar(n, x, y, z, t, t0, s=0.85): p = PROPS[n]; p.location = (x, y, z); p.scale = (max(s * cl((t - t0) / 0.12), 1e-3),) * 3
def duck(x, y, s, t, rz=0.0): d = PROPS["Duck"]; d.location = (x, y, 0.02); d.scale = (s,) * 3; d.rotation_euler = (0, 0, rz + 0.12 * math.sin(t * 7))
def mosq(x, y, z, s, t, rz=0.0):
    p = PROPS["Mosq"]; p.location = (x, y, z); p.scale = (s,) * 3; p.rotation_euler = (0, 0, math.radians(rz))
    for q in (-1, 1): bpy.data.objects[f"Mosq_w{q}"].rotation_euler[1] = -q * (0.35 + 0.55 * math.sin(t * 70))
def cradle(ch):
    """arms held out in front, hands together, palms up"""
    for a, s in zip(ch["arms"], (-1, 1)): a.rotation_euler = (math.radians(-66), 0, math.radians(s * 24))
NIGHT_SHOTS = (74, 75, 76, 77)

# ---------------- frame state ----------------
def state(f):
    t = f / FPS; n, t0 = shot_of(t); set_world(n in NIGHT_SHOTS)
    _state(t, n, t0); cheat_to_camera()

def _state(t, n, t0):
    hide_all(); C = CH; o = bpy.data.objects
    L, M, G, D, Mo, Ma, My = (C[k] for k in ("leo", "mia", "gp", "dad", "mom", "mail", "mayor"))
    u = t - t0
    if n in (1, 2):    # In this town, if you clap for something, it grows.
        A = C["f2"]; x = -4.4; place(A, x - 0.95, 12.2, face=(x, 8, 1)); clap(A, t, (0.95, 1.7), 70, "grin" if t < 1.75 else "shock"); s = grow(t, "duck", 1.3, 2.9)
        duck(x + 0.45, 11.9, s, t); poof(t, "duck", x + 0.45, 11.8, 0.6, 0.8); cam((x + 0.1, 7.9, 1.35), (x - 0.15, 12, 1.15), 27, t, 0, 0.1)
    elif n == 3:  # You see, one clap makes it twice as big.
        x = -4.4; A = C["f2"]; place(A, x - 1.15, 12.6, face=(x, 8, 1)); clap(A, t, (2.85, 3.28), 72, "grin"); s = grow(t, "duck2", 2.9, 5.6); duck(x + 0.6, 12.4, s, t); poof(t, "duck2", x + 0.6, 11.8, 1.2, 1.2)
        p = PROPS["X2"]; p.location = (x - 0.95, 10.9, 0.72 * 1.7); p.scale = (0.72 * cl((t - 2.36) / 0.12) + 1e-3,) * 3; cam((x + 0.1, 6.9, 1.4), (x - 0.1, 12, 1.4), 26, t, t0, 0.07)
    elif n == 4:  # And nothing here ever gets small again.
        x = -4.0; k = math.sin(t * 13); duck(x + 0.6, 12.4, 5.6 * (1 + 0.012 * k), t * 0.5); A = C["f3"]; place(A, x - 1.55, 11.3, rz=math.radians(62)); pose(A, arms=(88 + 3 * k, 88 - 3 * k), legs=(-24, 22), head=(10, -20)); expr(A, "worried")
        A2 = C["f2"]; place(A2, x - 1.9, 12.9, face=(x - 0.5, 8, 1)); pose(A2, arms=(120, 120), arms_out=(-20, -20)); expr(A2, "shock"); cam((x - 0.2, 6.9, 1.5), (x - 0.3, 12, 1.35), 26, t, t0, 0.07)
    elif n == 5:  # So nobody claps. (hands behind their backs)
        for i, (k, x0, y, v) in enumerate((("f0", LX - 2.6, 14.4, 1.2), ("f5", LX + 2.6, 13.8, -1.2), ("f1", LX + 0.9, 12.7, 0.5))):
            ch = C[k]; x = x0 + v * u; place(ch, x, y, face=(x + v * 4, y - 2, 1)); walk(ch, t + i, 1.0); expr(ch, "worried" if i else "neutral")
            for a, s in zip(ch["arms"], (1, -1)): a.rotation_euler = (math.radians(32), 0, math.radians(s * 28))
        cam((LX + 0.2, 7.8, 1.6), (LX, 16, 1.75), 25, t, t0, 0.08)
    elif n == 6:  # Ever.
        cam((LX + 0.1, 11.6, 1.9), (LX, 16, 2.15), 28, t, t0, 0.5)
    elif n in (7, 8):  # After the school play, we just wiggle our fingers.
        K = C["f1"]; place(K, STG, 3.6, 0.8, face=(STG, -4, 1)); pose(K, arms=(20, 20), arms_out=(35, 35), head=(20 + 14 * math.sin(t * 5), 0)); expr(K, "happy"); PROPS["Tutu"].location = (STG, 3.6, 0.8 + 0.72); PROPS["Tutu"].scale = (0.85,) * 3
        if n == 7:
            for i, (k, x) in enumerate((("f0", -1.35), ("f4", 0.05), ("f2", 1.4))): place(C[k], STG + x, -0.6 - 0.2 * (i % 2), 0, rz=math.pi); wiggle(C[k], t, i, 150)
            cam((STG + 0.3, -5.6, 2.1), (STG, 3.0, 1.95), 25, t, t0, 0.08)
        else:
            for i, (k, x, y) in enumerate((("f4", 0.0, -1.2), ("mom", -1.15, -0.5), ("dad", 1.15, -0.4))): place(C[k], STG + x, y, 0, rz=0.1 * (1 - i)); wiggle(C[k], t, i, 158); expr(C[k], "grin" if i == 0 else "happy")
            cam((STG + 0.1, -4.6, 1.75), (STG, -0.8, 1.72), 27, t, t0, 0.08)
    elif n == 9:  # Dad clapped for a sandwich once.
        place(D, KIT - 0.55, 1.75, face=(KIT, -3, 1)); clap(D, t, (10.02, 10.38), 66, "happy" if t < 10.5 else "shock"); s = grow(t, "sand", 1.1, 4.4); p = PROPS["Sand"]; p.location = (KIT + 0.25, 0.75, 0.78); p.scale = (s,) * 3
        poof(t, "sand", KIT + 0.25, 0.6, 1.1, 0.75); cam((KIT + 0.1, -2.6, 1.75), (KIT - 0.05, 1.2, 1.35), 27, t, t0, 0.06)
    elif n in (10, 11):  # That was in March. We're still eating it.
        for q in o:
            if q.name.startswith(("kit_table", "kit_tleg")): q.hide_render = True
        p = PROPS["Sand"]; p.location = (KIT, 1.0, 0); p.scale = (7.2,) * 3
        if n == 10: place(D, KIT + 0.9, -0.95, face=(KIT + 0.4, -5, 1)); pose(D, arms=(60, 60), arms_out=(30, 30), head=(0, 10 * math.sin(t * 5))); expr(D, "worried"); calendar("March", KIT - 0.75, -0.7, 1.95, t, 11.6, 0.95)
        else:
            for i, (ch, x, y) in enumerate(((D, 0.95, -0.7), (L, -0.05, -1.0), (Mo, -1.0, -0.65))):
                place(ch, KIT + x, y, 0, face=(KIT + x * 0.7, -5, 1)); b = math.sin(t * 13 + i); pose(ch, arms=(112 + 6 * b, 112 + 6 * b), arms_out=(4, 4), head=(6 + 5 * b, 0)); expr(ch, "sad" if b > 0 else "neutral")
            calendar("Dec", KIT, 0.0, 2.35, t, 12.4, 1.0)
        cam((KIT + 0.1, -4.6, 1.65), (KIT, 0.6, 1.3), 25, t, t0, 0.07)
    elif n in (12, 13):  # And the mailman tried to squash a mosquito. Clap! He missed.
        x = 3.0; place(Ma, x - 0.5, 12.3, face=(x, 7, 1)); w = t * 6
        if t < PF["mosq"]: mosq(x + 0.25 + 0.3 * math.sin(w), 11.4 + 0.15 * math.cos(w * 1.3), 1.55 + 0.18 * math.sin(w * 1.7), 0.17, t, 40 * math.cos(w))
        else: mosq(x + 0.75, 11.7, 1.3 + 0.08 * math.sin(t * 9), grow(t, "mosq", 0.17, 0.85), t, -28)
        clap(Ma, t, (14.1, 14.55, 14.9), 88, "angry" if t < 14.95 else "shock"); Ma["neck"].rotation_euler = (0, 0, 0.35 * math.sin(w) if t < 14.9 else 0.3); poof(t, "mosq", x + 0.6, 11.5, 1.5, 0.9); cam((x + 0.15, 7.6, 1.6), (x + 0.05, 12, 1.4), 27, t, t0, 0.08)
    elif n == 14:  # Now he rides it to work.
        x = 3.0 + 2.6 * u; z = 1.75 + 0.18 * math.sin(t * 7); mosq(x, 11.0, z, 1.15, t, 62); place(Ma, x - 0.03, 11.02, z - 0.28, rz=math.radians(62)); Ma["seated"] = True
        pose(Ma, arms=(62, 62), arms_out=(-6, -6), head=(-4, -20))
        for q, s in zip(Ma["legs"], (1, -1)): q.rotation_euler = (math.radians(-55), math.radians(-s * 38), 0)
        expr(Ma, "grin"); cam((x + 1.2, 6.2, 1.5), (x + 0.15, 11, 2.0), 26, t, 99, 0)
    elif n == 15:  # But nobody told my baby sister, Mia.
        balloons(t); place(M, PX, -2.2, 0, rz=0.05); pose(M, arms=(25, 25), arms_out=(20, 20), head=(-4, 12 * math.sin(t * 4))); expr(M, "smile" if t < 18.3 else "grin"); cam((PX + 0.1, -4.4, 0.85), (PX, -2.1, 0.62), 29, t, t0, 0.14)
    elif n == 16:  # It was Grandpa's birthday.
        balloons(t); place(G, PX - 0.1, -0.7, face=(PX, -8, 1)); pose(G, arms_out=(60 + 6 * math.sin(t * 9), 60 - 6 * math.sin(t * 9)), head=(-4, 0)); expr(G, "grin"); place(L, PX - 1.15, -1.1, face=(PX - 0.6, -8, 1)); cheer(L, t); place(Mo, PX + 0.95, -0.5, face=(PX, -8, 1)); talk(Mo, t); expr(Mo, "happy")
        cam((PX + 0.2, -6.3, 1.6), (PX + 0.1, 0, 1.6), 25, t, t0, 0.08)
    elif n in (17, 18):  # And he got a kitten. A teeny, tiny kitten.
        balloons(t); place(G, PX, -0.8, rz=0.0); pose(G, head=(16, 0)); expr(G, "happy"); cradle(G)
        kit(PX, -1.52, 0.62, t, z=1.12, head=(-4, 8 * math.sin(t * 3), 14 * math.sin(t * 2.2)), jaw=16 if math.sin(t * 7) > 0.6 else 0, pup=1.5)
        if n == 17: cam((PX + 0.15, -4.1, 1.55), (PX, -0.9, 1.35), 28, t, t0, 0.08)
        else: cam((PX + 0.05, -2.85, 1.45), (PX, -1.5, 1.3), 31, t, t0, 0.14)
    elif n in (19, 20):  # Mia loved it so much that... Clap!
        balloons(t); s = grow(t, "dog", 0.62, 1.5); place(M, PX - 0.42, -2.0, face=(PX, -6, 0.6)); clap(M, t, (23.3,), 70, "happy" if t < 23.0 else "grin"); M["neck"].rotation_euler = (0.05 * math.sin(t * 9), 0, 0.25); kit(PX + 0.36, -1.7, s, t, rz=-10, head=(0, -10, 10 * math.sin(t * 3)), pup=1.5)
        poof(t, "dog", PX + 0.36, -1.9, 0.45, 0.6); cam((PX + 0.05, -4.5 if n == 19 else -4.1, 0.85), (PX, -1.9, 0.6), 29, t, t0, 0.08)
    elif n == 21:  # Now it was as big as a dog.
        balloons(t); place(M, PX - 0.5, -2.0, face=(PX, -6, 0.6)); pose(M, arms=(60, 60), arms_out=(20, 20), head=(0, 14)); expr(M, "grin"); kit(PX + 0.4, -1.7, 1.5, t, rz=-14, head=(4, 16, 12 * math.sin(t * 3)), pup=1.4, paw=(0, 40 * max(0, math.sin(t * 6))))
        place(G, PX + 1.45, -1.0, face=(PX + 0.8, -8, 1)); pose(G, arms=(40, 40), arms_out=(35, 35), head=(10, 0)); expr(G, "shock"); cam((PX + 0.45, -5.4, 1.15), (PX + 0.4, -1.6, 0.98), 27, t, t0, 0.08)
    elif n == 22:  # "Mia, no!" I yelled.
        balloons(t); place(L, PX - 1.2, -1.6, face=(PX - 1.0, -8, 1)); shout(L, t); bub("no", PX - 1.15, -1.5, 1.95, t, 25.36, 0.72); cam((PX - 1.05, -3.75, 1.35), (PX - 1.17, -1.6, 1.36), 29, t, t0, 0.1)
    elif n == 23:  # Clap! As big as a horse!
        balloons(t); s = grow(t, "horse", 1.5, 3.4); place(M, PX - 0.95, -2.2, face=(PX - 0.6, -6, 0.6)); clap(M, t, (26.86,), 70, "grin"); kit(PX + 0.55, -1.2, s, t, rz=-6, head=(4, 8, 6 * math.sin(t * 3)), pup=1.3); poof(t, "horse", PX + 0.5, -1.6, 0.9, 1.05); cam((PX, -6.2, 1.2), (PX + 0.1, -1.5, 1.15), 26, t, t0, 0.08)
    elif n == 24:  # Mia giggled.
        balloons(t); g = math.sin(t * 21); place(M, PX, -2.4, 0, rz=0.0); pose(M, arms=(95, 95), arms_out=(-30, -30), head=(-6 + 5 * g, 5 * math.sin(t * 6))); expr(M, "happy" if g > -0.2 else "grin"); cam((PX + 0.05, -4.25, 0.8), (PX, -2.3, 0.64), 30, t, t0, 0.14)
    elif n == 25:  # Clap! Clap! Clap!
        x = PX - 5; s = grow(t, "h1", 3.4, 5.0) if t < PF["h2"] else (grow(t, "h2", 5.0, 7.0) if t < PF["h3"] else grow(t, "h3", 7.0, 9.5)); place(M, x, -3.4, 0, rz=0.05); clap(M, t, (28.95, 29.34, 29.74), 74, "grin")
        kit(x + 0.2, 4.5, s, t, head=(6, 0, 5 * math.sin(t * 4)), pup=1.2)
        for q in ("h1", "h2", "h3"):
            if t < PF[q] + 0.36: poof(t, q, x + 0.2, 1.8, 1.6, 2.1); break
        cam((x + 0.1, -7.4, 0.75), (x + 0.1, 0, 2.3), 24, t, t0, 0.03)
    elif n == 26:  # Now the kitten was as big as our house.
        x = HX - 6.0; kit(x, HY - 0.5, BIG, t, rz=6, head=(6, 14, 4 * math.sin(t * 3)), pup=1.1); o["GT0"].scale = (0.001,) * 3
        for i, (k, dx) in enumerate((("leo", 3.4), ("mom", 4.5), ("gp", 5.6))): place(C[k], x + dx, HY - 4.2, 0, face=(x + dx, -14, 1)); pose(C[k], arms=(112, 112), arms_out=(-20, -20), head=(-8, 0)); expr(C[k], "shock")
        cam((HX - 3.0, -11.5, 1.6), (HX - 3.3, HY, 2.9), 25, t, t0, 0.07)
    elif n == 27:  # And kittens love to play.
        x = -35; kit(x, 8, BIG, t, head=(4 + 6 * math.sin(t * 5), 0, 20 * math.sin(t * 3.4)), pup=1.0 + 0.5 * sm((t - 32.1) / 0.4), paw=(0, 30 * max(0, math.sin(t * 8)))); cam((x + 0.4, -0.6, 3.6), (x, 6, 4.0), 27, t, t0, 0.12)
    elif n == 28:  # It played with our car.
        x = -35; q = (t - 33.07) * 8.5; kit(x, 9, BIG, t, head=(14, 16 * math.sin(t * 6), 8), pup=1.5, paw=(75 * abs(math.sin(q)), 75 * abs(math.cos(q))))
        c = PROPS["Car"]; a = (t - 33.07) * 9; c.location = (x + 0.9 * math.sin(a), 5.0, 1.0 + 0.9 * abs(math.sin(a * 1.1))); c.rotation_euler = (0.5 * math.sin(a), 0.7 * math.sin(a), math.radians(90) + 0.6 * math.cos(a)); cam((x + 0.3, -3.6, 1.7), (x, 7, 2.75), 26, t, t0, 0.06)
    elif n == 29:  # It played with the school bus.
        x = -35; b = math.sin(t * 9); kit(x, 9, BIG, t, head=(20 + 8 * b, 0, 10 * b), pup=1.5, jaw=18, paw=(82, 82)); p = PROPS["Bus"]; p.location = (x, 6.0, 1.35 + 0.15 * b); p.rotation_euler = (0.1 * b, math.radians(-24 + 14 * b), 0); p.scale = (0.85,) * 3; cam((x + 0.3, -3.0, 1.9), (x, 7, 2.9), 25, t, t0, 0.06)
    elif n == 30:  # Then it saw Grandpa's fuzzy sweater.
        place(G, HX - 6.5, -2.0, face=(HX - 6.5, -9, 1)); pose(G, arms=(50 + 12 * math.sin(t * 9), 50 - 12 * math.sin(t * 9)), arms_out=(-24, -24), head=(18, 0)); expr(G, "happy"); cam((HX - 6.4, -4.3, 1.35), (HX - 6.5, -2, 1.25), 28, t, t0, 0.14)
    elif n == 31:  # (the kitten's pupils go huge)
        kit(HX - 6.5, 8, BIG, t, head=(6, 0, 0), pup=0.5 + 1.2 * sm((t - 36.32) / 0.25)); cam((HX - 6.4, 1.8, 4.2), (HX - 6.5, 6, 4.1), 27, t, t0, 0.3)
    elif n in (32, 33):  # Chomp! It picked him up,
        x = HX - 6.5; k = sm((t - 36.82) / 0.13); r = sm((t - 37.3) / 0.55); z = 3.6 * (1 - k) - 3.45 * k + (3.2 * r if n == 33 else 0)
        kit(x, 1.6, HOLD, t, z=z - 0.95, head=(0, 0, 4 * math.sin(t * 8)), jaw=26 * (1 - k) + 5, pup=1.7); j = jaw_at(); lift = max(0.0, j.z - 2.42)
        place(G, x, j.y - 0.35, lift if t > 36.95 else 0, rz=0); q = math.sin(t * 13); pose(G, arms=(20 * q, -20 * q), arms_out=(60, 60), legs=(25 * q, -25 * q) if n == 33 else (0, 0), head=(-6, 0)); expr(G, "happy" if t < 36.86 else "shock")
        if t > 36.95: threads(t, 5, j, x, j.y - 0.35, lift)
        cam((x + 0.2, j.y - 6.2, 1.5), (x, j.y, 1.75 + (0.9 * r if n == 33 else 0)), 26, t, t0, 0.04)
    elif n == 34:  # way up over the roof,
        dangle(t)
        for i, (k, dx) in enumerate((("leo", -1.4), ("mom", -2.4), ("dad", 1.9))): place(C[k], HX + dx, -0.6, 0, rz=math.pi + 0.2 * i); pose(C[k], arms=(120, 120), arms_out=(-20, -20), head=(-20, 0))
        cam((HX + 0.6, -10.5, 1.3), (HX, HY, 4.7), 26, t, t0, 0.07)
    elif n in (35, 36):  # and the sweater started to rip. Pop! Only four threads left!
        j, gz = dangle(t, e="shock" if n == 36 or t > 39.3 else "worried")
        if n == 35: cam((HX + 0.4, j.y - 4.3, gz + 1.0), (HX, j.y, gz + 1.45), 27, t, t0, 0.1)
        else: cam((HX + 0.25, j.y - 2.6, gz + 1.9), (HX, j.y, gz + 1.85), 29, t, t0, 0.1)
    elif n == 37:  # "Make it small!" yelled Mom.
        place(Mo, HX - 1.0, -2.6, face=(HX - 1, -9, 1)); shout(Mo, t); place(D, HX + 0.15, -1.9, face=(HX, -9, 1)); pose(D, arms=(115, 115), arms_out=(-22, -22), head=(-10, 0)); expr(D, "shock"); bub("small", HX - 0.75, -2.5, 2.5, t, 41.55, 0.95); cam((HX - 0.6, -6.1, 1.55), (HX - 0.6, -2, 1.55), 27, t, t0, 0.08)
    elif n == 38:  # But nothing here ever gets small.
        place(L, HX - 0.3, -3.0, face=(HX, -9, 1)); pose(L, arms=(15, 15), arms_out=(35, 35), head=(8, 10 * math.sin(t * 3))); expr(L, "sad"); place(Mo, HX - 1.35, -2.1, face=(HX, -9, 1)); pose(Mo, arms=(110, 110), arms_out=(-24, -24)); expr(Mo, "worried"); place(D, HX + 0.9, -2.0, face=(HX, -9, 1)); pose(D, head=(12, 0)); expr(D, "worried"); cam((HX - 0.1, -6.3, 1.4), (HX - 0.2, -2.4, 1.25), 27, t, t0, 0.1)
    elif n in (39, 49):  # Pop! Three! / Pop! Two!
        j, gz = dangle(t); cam((HX - 0.25, j.y - 2.5, gz + 1.95), (HX, j.y, gz + 1.88), 29, t, t0, 0.14)
    elif n == 40:  # I looked at the giant kitten.
        dangle(t); place(L, HX - 0.75, -4.6, 0, rz=math.pi - 0.15); pose(L, arms=(5, 5), head=(-26, 0)); cam((HX + 0.1, -8.0, 0.7), (HX, HY, 5.0), 24, t, t0, 0.06)
    elif n == 41:  # I looked at our little house.
        kit(HX, HY + 4.6, HOLD, t, up=1.0); place(L, HX - 1.0, -4.8, 0, rz=math.pi - 0.2); pose(L, arms=(5, 5), head=(6, 0)); cam((HX + 0.6, -8.2, 1.7), (HX - 0.1, HY - 2, 1.35), 27, t, t0, 0.1)
    elif n in (42, 43):  # Wait. What if the kitten isn't too big? What if our town is too small?
        place(L, HX - 0.2, -3.6, face=(HX, -10, 1))
        if n == 42: pose(L, arms=(0, 125), arms_out=(5, -25), head=(4, 9 * math.sin(t * 3))); expr(L, "neutral" if t < 48.5 else "worried"); cam_head(L, 1.4, 6, 31, t, t0, 0.14, lz=-0.1)
        else: k = sm((t - 50.0) / 0.2); pose(L, arms=(0, 125 + 40 * k), arms_out=(5, -25 + 30 * k), head=(-6 * k, 0)); expr(L, "shock" if t < 50.4 else "grin"); cam_head(L, 1.15, -5, 31, t, t0, 0.14, lz=-0.08)
    elif n in (44, 45, 46):  # So I climbed up on the car, and I yelled, "Everybody! Clap for the town!"
        cx, cy = HX - 1.6, -3.2; c = PROPS["Car"]; c.location = (cx, cy, 0); c.rotation_euler = (0, 0, math.radians(90)); top = 1.6; dangle(t)
        k = sm((t - 50.95) / 0.6); place(L, cx - 0.1, cy - 1.3 * (1 - k), top * k + 0.5 * math.sin(k * math.pi), face=(cx, -12, 1))
        if n == 44: pose(L, arms=(120 * (1 - k), 120 * (1 - k)), arms_out=(30, 30), legs=(50 * math.sin(k * 9), -50 * math.sin(k * 9))); expr(L, "angry" if k < 1 else "grin"); cam((cx + 0.6, -8.8, 1.7), (cx + 0.2, cy, 1.75), 26, t, t0, 0.05)
        elif n == 45: pose(L, arms_out=(140 + 12 * math.sin(t * 15), 140 - 12 * math.sin(t * 15)), head=(-10, 0)); expr(L, "shock"); cam((cx + 1.0, -10.2, 0.9), (cx + 0.9, 1, 3.8), 23, t, t0, 0.05)
        else: shout(L, t); bub("town", cx + 0.0, cy + 0.1, top + 1.98, t, 52.92, 0.9); cam((cx + 0.15, cy - 3.0, top + 0.75), (cx - 0.02, cy, top + 1.12), 28, t, t0, 0.08)
    elif n in (47, 48):  # "Are you crazy?" yelled the mayor.
        place(My, HX + 2.3, -3.8, face=(HX + 2.2, -10, 1)); shout(My, t) if n == 47 else sulk(My, t, 0, "angry"); place(C["f4"], HX + 3.35, -3.0, face=(HX + 3, -10, 1)); idle(C["f4"], t); expr(C["f4"], "worried"); bub("crazy", HX + 2.35, -3.7, 2.62, t, 54.28, 0.95)
        cam((HX + 2.45, -7.0 if n == 47 else -5.9, 1.65), (HX + 2.45, -3.6, 1.7), 27, t, t0, 0.08)
    elif n == 50:  # So I clapped first.
        cx, cy = HX - 1.6, -3.2; c = PROPS["Car"]; c.location = (cx, cy, 0); c.rotation_euler = (0, 0, math.radians(90)); place(L, cx - 0.1, cy, 1.6, face=(cx, -12, 1)); clap(L, t, (57.2, 57.5, 57.8), 78, "angry" if t < 57.1 else "grin"); cam((cx + 0.2, cy - 2.9, 2.35), (cx - 0.05, cy, 2.55), 28, t, t0, 0.1)
    elif n == 51:  # Then Mom clapped.
        place(Mo, HX - 1.0, -2.8, face=(HX - 1, -9, 1)); clap(Mo, t, (58.35, 58.65), 78, "worried" if t < 58.3 else "happy"); place(D, HX + 0.1, -2.0, face=(HX, -9, 1)); pose(D, head=(0, -20)); expr(D, "shock"); cam((HX - 0.75, -5.8, 1.6), (HX - 0.75, -2.4, 1.45), 28, t, t0, 0.08)
    elif n == 52:  # Then everybody clapped!
        crowd(t); cam((HX + 0.2, -9.6, 1.7), (HX, -3, 1.4), 25, t, t0, 0.08)
    elif n == 53:  # For the houses!
        o["Home"].scale = (1 + 0.03 * math.sin(t * 25),) * 3
        for i, (k, dx) in enumerate((("f0", -1.2), ("mom", 1.2))): place(C[k], HX + dx, -1.4, 0, rz=math.pi - 0.5 * dx); clap(C[k], t, None, 95, seed=i)
        cam((HX + 0.2, -6.6, 1.8), (HX, 2, 1.75), 25, t, t0, 0.08)
    elif n == 54:  # For the trees!
        q = o["GT1"]; q.scale = (0.8 * (1 + 0.04 * math.sin(t * 25)),) * 3; x = HX + 5.0; place(Ma, x - 0.85, HY - 1.5, face=(x, -8, 1)); clap(Ma, t, None, 90, "grin"); place(C["f1"], x + 0.8, HY - 1.8, face=(x, -8, 1)); clap(C["f1"], t, None, 95, "happy", 1.5); cam((x + 0.1, -3.4, 1.3), (x, HY, 1.7), 25, t, t0, 0.08)
    elif n == 55:  # For each other!
        place(My, HX - 0.7, -3.4, rz=math.radians(48)); clap(My, t, None, 78, "grin"); place(C["f2"], HX + 0.7, -3.4, rz=math.radians(-48)); clap(C["f2"], t, None, 78, "happy", 1.3); cam((HX, -7.0, 1.5), (HX, -3.4, 1.4), 28, t, t0, 0.08)
    elif n in (56, 57, 58):  # Clap! Clap! Clap!
        k, e, tc = {56: ("dad", "grin", 62.6), 57: ("f3", "happy", 63.02), 58: ("mia", "grin", 63.34)}[n]; ch = C[k]; place(ch, HX, -3.6, 0, rz=0); clap(ch, t, (tc,), 80, e); s = BASE[ch["name"]]; z = 1.33 * s + (0.03 if k == "mia" else 0); cam((HX + 0.1 * s, -3.6 - 2.5 * s - 0.25, z + 0.1), (HX, -3.6, z), 28, t, t0, 0.25)
    elif n == 59:  # The houses grew.
        kit(HX + 1.6, HY + 9, HOLD, t, head=(0, 0, 8 * math.sin(t * 4)), pup=1.0); q = grow(t, "home", 1.0, 2.7, 0.35); o["Home"].scale = (q,) * 3; o["Home"].location = (HX, HY + 2 * (q - 1), 0); poof(t, "home", HX, 1.4, 1.6, 2.4); cam((HX + 0.8, -13.5, 1.4), (HX, HY, 4.6), 25, t, t0, 0.04)
    elif n == 60:  # The trees grew.
        q = grow(t, "tree", 0.8, 3.1, 0.35); o["GT1"].scale = (q,) * 3; x = HX + 5.0; place(Ma, x - 1.8, HY - 4.2, face=(x - 1.5, -12, 1)); clap(Ma, t, None, 90, "grin" if t < 64.9 else "shock"); poof(t, "tree", x, HY - 1.5, 1.7, 1.8); cam((x + 0.1, -7.6, 1.1), (x - 0.2, HY, 3.9), 23, t, t0, 0.04)
    elif n == 61:  # I grew!
        cx, cy = -38.0, 14.2; q = grow(t, "leo", 0.78, 4.4, 0.25); place(L, cx, cy, 0, rz=0); L["root"].scale = (q,) * 3; pose(L, arms_out=(70 + 60 * cl(u * 3), 70 + 60 * cl(u * 3)), head=(-2, 0)); expr(L, "shock" if t < 65.95 else "grin"); poof(t, "leo", cx, cy - 1, 1.6, 2.0); c = PROPS["Car"]; c.location = (cx + 2.1, 10.8, 0); c.rotation_euler = (0, 0, math.radians(100)); cam((cx + 0.4, 0.6, 1.2), (cx, 14, 4.3), 23, t, t0, 0.04)
    elif n == 62:  # Pop! One!
        j, gz = dangle(t); cam((HX + 0.1, j.y - 2.4, gz + 1.95), (HX, j.y, gz + 1.9), 29, t, t0, 0.14)
    elif n in (63, 64):  # And Grandpa grew, too. Now he wasn't hanging from the kitten. (everything but the kitten doubles: it shrinks next to him)
        k = sm((t - 67.15) / 1.05); s = HOLD * (0.6 / HOLD) ** k; gx, gy, gz = HX, HY - 6.0, 3.9 * (1 - sm((t - 67.5) / 0.7))
        place(G, gx, gy, gz, rz=0); q = math.sin(t * 9) * (1 - k); pose(G, arms=(25 * q, -25 * q), arms_out=(50 - 30 * k, 50 - 30 * k), legs=(25 * q, -25 * q), head=(0, 20 * math.sin(t * 5) * k)); expr(G, "shock")
        side = sm((t - 67.7) / 0.5); kit(gx, gy, s, t, up=1.0, pup=1.3); j = jaw_at(); tgt = Vector((gx + 0.42 * side, gy + 0.2 * (1 - side) - 0.45 * side, gz + 2.42 - 1.35 * side)); PROPS["Kit"].location += tgt - j
        if side < 0.5: threads(t, 1, tgt, gx, gy, gz)
        if n == 63: cam((gx + 0.3, gy - 4.6, gz + 1.5), (gx + 0.1, gy, gz + 1.35), 27, t, 67.05, 0.03)
        else: cam((gx + 0.3, gy - 4.2, 1.5), (gx + 0.1, gy, 1.2), 27, t, t0, 0.08)
    elif n in (65, 66):  # The kitten was hanging from him. "Meow."
        gx, gy = HX, HY - 6.0; place(G, gx, gy, 0, rz=0); pose(G, arms=(10, 60), arms_out=(18, 45), head=(22, 26)); expr(G, "shock" if n == 65 else "happy"); sw = 0.14 * math.sin(t * 6)
        kit(gx + 0.44, gy - 0.45, 0.62, t, up=0.6, head=(-8, 0, 0), pup=1.5, jaw=26 if 71.0 < t < 71.6 else 6, paw=(25 + 15 * math.sin(t * 9), 25 - 15 * math.sin(t * 9))); PROPS["Kit"].rotation_euler[1] = sw; PROPS["Kit"].location.z = 0.72
        p = PROPS["Th0"]; p.location = (gx + 0.36, gy - 0.4, 1.16); p.scale = (0.9, 0.9, 0.36); p.rotation_euler = (0.2, 0.25, 0)
        if n == 65: cam((gx + 0.35, gy - 3.7, 1.35), (gx + 0.12, gy, 1.2), 28, t, t0, 0.1)
        else: bub("meow", gx + 0.42, gy - 0.5, 1.45, t, 71.02, 0.55); cam((gx + 0.5, gy - 2.35, 1.05), (gx + 0.38, gy - 0.4, 1.02), 30, t, t0, 0.08)
    elif n == 67:  # It was teeny tiny again.
        place(L, HX - 0.2, -3.6, rz=0.0); pose(L, head=(16, 0)); expr(L, "happy"); cradle(L)
        kit(HX - 0.2, -4.16, 0.55, t, z=0.84, head=(-4, 0, 14 * math.sin(t * 4)), pup=1.5); cam((HX - 0.05, -6.5, 1.25), (HX - 0.2, -3.8, 1.12), 29, t, t0, 0.14)
    elif n in (68, 69):  # Now we clap for everybody, all day long.
        crowd(t, skip=("f3", "f1")); place(L, HX - 0.55, -4.7, face=(HX - 0.5, -12, 1)); clap(L, t, None, 82, "grin"); place(M, HX + 0.45, -4.8, face=(HX + 0.4, -12, 1)); clap(M, t, None, 82, "happy", 1.0)
        if n == 68: cam((HX + 0.1, -10.2, 1.5), (HX, -3, 1.45), 26, t, t0, 0.08)
        else: cam((HX - 0.05, -7.6, 1.0), (HX - 0.05, -4.6, 0.95), 28, t, t0, 0.1)
    elif n == 70:  # And we live in the biggest town in the world. (the next town is tiny)
        x = -34.0; p = PROPS["Mini"]; p.location = (x + 0.1, -4.4, 0); place(L, x - 0.55, -3.3, face=(x, -8, 0.4)); pose(L, arms=(30, 70), arms_out=(30, 20), head=(26, -8)); expr(L, "grin"); place(M, x + 0.55, -3.45, face=(x, -8, 0.4)); pose(M, arms=(70, 70), head=(18, 0)); expr(M, "shock"); cam((x + 0.15, -7.4, 1.15), (x + 0.02, -3.9, 0.72), 28, t, t0, 0.12)
    elif n in (71, 72):  # See that little fly on Grandpa's nose? That's an airplane.
        gx, gy = HX, -3.4; place(G, gx, gy, 0, rz=0); a = t * 3.6; pose(G, arms=(0, 20), head=(4, 10 * math.sin(a))); expr(G, "worried" if n == 71 else "shock"); h = hc(G); p = PROPS["Plane"]
        if n == 71: p.location = h + Vector((0.32 * math.cos(a), -0.42 + 0.16 * math.sin(a), 0.02 + 0.06 * math.sin(a * 2))); p.rotation_euler = (0.25, 0, a - math.pi / 2); p.scale = (0.2,) * 3; cam((gx + 0.1, gy - 2.1, 1.75), (gx, gy, 1.68), 30, t, t0, 0.16)
        else: p.location = h + Vector((0.42 - 0.5 * u, -0.5, 0.05 + 0.02 * math.sin(t * 7))); p.rotation_euler = (0.22, 0.05 * math.sin(t * 5), 0.2); p.scale = (0.36,) * 3; cam((gx + 0.06, gy - 1.55, 1.78), (gx + 0.02, gy - 0.2, 1.74), 31, t, t0, 0.08)
    elif n == 73:  # So everything was perfect.
        place(L, HX - 0.75, -3.6, face=(HX - 0.6, -10, 1)); cheer(L, t, 0, "happy"); place(G, HX + 0.35, -3.0, face=(HX, -10, 1)); idle(G, t); expr(G, "happy"); place(M, HX + 0.1, -4.1, face=(HX, -10, 0.6)); pose(M, arms=(40, 40), head=(0, 10 * math.sin(t * 5))); expr(M, "grin"); kit(HX + 0.75, -4.2, 0.6, t, head=(0, 0, 14 * math.sin(t * 3)), pup=1.4)
        cam((HX, -7.6, 1.35), (HX, -3.4, 1.2), 27, t, t0, 0.1)
    elif n in (74, 75):  # Until last night, Mia looked up at the moon.
        x = LX; m = PROPS["Moon"]; m.location = (x + 1.2, 40, 17.5); m.scale = (6.0,) * 3; o["Moon_face"].data.materials[0] = B.face_mat("smile", "moon"); PROPS["Stars"].location = (x, 4, 1.0)
        if n == 74: place(M, x - 0.3, 10.8, 0, rz=math.pi - 0.1); pose(M, arms=(5, 5), head=(-18, 0)); kit(x + 0.45, 10.9, 0.6, t, rz=175, head=(-14, 0, 0)); cam((x + 0.2, 7.6, 0.7), (x + 0.2, 20, 4.4), 24, t, t0, 0.05)
        else: place(M, x, 10.4, 0, rz=0.1); pose(M, arms=(20, 20), arms_out=(14, 14), head=(-24, 10)); expr(M, "shock" if t < 81.75 else "grin"); cam((x + 0.1, 8.35, 0.62), (x, 10.4, 0.7), 29, t, t0, 0.12)
    else:  # Clap! (the moon doubles, and doubles)
        x = LX; m = PROPS["Moon"]; k = grow(t, "moon", 6.0, 12.5, 0.2)
        if t > 83.2: k = 12.5 + 12 * sm((t - 83.2) / 0.25) + 5 * cl((t - 83.45) / 0.9)
        m.location = (x + 0.6, 40, 17.0); m.scale = (k,) * 3; o["Moon_face"].data.materials[0] = B.face_mat("smile" if t < 82.45 else "shock", "moon"); PROPS["Stars"].location = (x, 4, 1.0)
        if n == 76: place(M, x - 0.2, 10.6, 0, rz=0.05); clap(M, t, (82.4,), 78, "grin"); cam((x + 0.1, 7.7, 0.55), (x + 0.1, 20, 4.9), 24, t, t0, 0.02)
        else:
            for i, (ch, dx, dy) in enumerate(((L, -0.95, 0.4), (G, 0.95, 1.1), (Mo, 1.9, 1.7), (D, -1.9, 1.6))): place(ch, x + dx, 10.6 + dy, 0, rz=math.pi); pose(ch, arms=(120, 120), arms_out=(-15, -15), head=(-18, 0))
            place(M, x, 10.3, 0, rz=0.0); pose(M, arms=(60, 60), arms_out=(20, 20)); expr(M, "grin" if math.sin(t * 14) > 0 else "happy"); cam((x + 0.05, 6.8, 0.7), (x + 0.1, 20, 5.0), 23, t, t0, 0.03)
