# "In This Town: Say It Wasn't Me and Another You Appears" - scene build + per-frame state, timed to voice/words.json
# (Adam, 1.35x pitched). Run inside Blender (via town/tools/bl.py): build() once, then state(f) before each frame render.
import sys, math, importlib
sys.path.insert(0, r"D:/clawde-factory/town/engine")
importlib.invalidate_caches()
import blocky as B, sets as S
importlib.reload(B); importlib.reload(S)
import bpy
from mathutils import Vector, Matrix, Euler

FPS = 30
END = 57.6
TOTAL = int(round(END * FPS))
MARKER = "Gus_torso"

# word cues (s), from voice/words.json
W = dict(me0=1.28, another=1.80, owns=3.58, gus=4.42, knocked=5.68, juice=6.26, me1=6.58, pop1=7.28, two=8.02, moust=9.78, picture=10.66,
         me2=11.13, me3=12.36, pop2=14.20, pop3=14.57, four=14.82, kicked=17.06, window=17.78, crash=18.30, me4=18.56, me5=19.30,
         popA=20.26, popB=20.57, popC=20.88, parade=21.92, dog=24.02, cheese=29.52, hundred=30.34, pushed=31.80, wobbled=32.38,
         crash2=33.24, down=34.14, head=35.40, who=36.61, pointed=38.66, stepped=40.04, me6=40.79, sorry=43.10, pop4=43.58,
         pop5=45.04, only=46.16, glued=47.82, backwards=49.42, opened=50.98, empty=51.86, wiped=53.74, me7=55.19, pop6=56.30)

SHOTS = [0.0, 1.72, 2.82, 4.1, 4.9, 5.66, 6.52, 7.22, 8.5, 9.68, 11.08, 12.3, 14.12, 14.8, 16.28, 17.66, 18.5, 20.2, 21.22, 22.66,
         23.58, 25.2, 26.35, 27.35, 28.7, 30.1, 31.56, 32.32, 33.2, 34.2, 35.15, 36.52, 37.74, 38.6, 39.36, 40.72, 42.15, 43.5, 45.0,
         46.12, 47.42, 48.95, 50.32, 51.8, 52.3, 53.4, 55.12, 55.85, 56.22]
HITS = [(W["crash"], 0.8), (33.95, 2.4)]

def sm(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
def cl(x): return max(0.0, min(1.0, x))
lin = B.srgb
def rnd(i, k=0): return (math.sin(i * 127.1 + k * 311.7) * 43758.5453) % 1.0

# ---------------- build ----------------
CH, PROPS = {}, {}
NG, NC, NFOLK, NBURST, NPB = 7, 100, 8, 8, 100
NAMES = {"mom": "Mom", "mom2": "MomB", "lopez": "Lopez", "mayor": "Mayor", "rule": "Rule", "rule2": "RuleB"}
NAMES.update({f"g{i}": ("Gus" if i == 0 else f"Gus{i}") for i in range(NG)})
KIDS = {NAMES[f"g{i}"] for i in range(NG)} | {f"Folk{i}" for i in range(NFOLK) if i % 4 == 1}
SCHOOL, HALL, KIT = 300.0, 600.0, 800.0
PX = SCHOOL + 3.0                        # the teacher's picture
ST = (HALL + 3.0, 4.3)                   # the statue
WX, WY, WZ = 7 / 3, 19.94, 2.75          # the window that gets broken
GUS = dict(shirt="#e2453c", pants="#3b5b9a", skin="#b9805a", hair="#2a201a", hair_style="curly", top="sweater", accent="#f7ead0", kid=True)
MOM = dict(shirt="#4a9a8a", pants="#3d3d44", skin="#b9805a", hair="#2a201a", hair_style="long", top="jacket", accent="#f4f1ea")
RULE = dict(shirt="#f2b92c", pants="#5d3a7a", skin="#f3c9a3", hair="#a8451f", hair_style="fringe", top="hoodie")
WALKS = 8

def clone_poses():
    """name -> (expression, pose kwargs) for the baked Guses"""
    d = {}
    for k in range(WALKS):
        p = math.sin(2 * math.pi * k / WALKS)
        d[f"walk{k}"] = ("grin", dict(arms=(-32 * p, 32 * p), legs=(30 * p, -30 * p)))
    d["stand"] = ("grin", dict(arms_out=(5, 5)))
    d["wave"] = ("happy", dict(arms_out=(5, 150)))
    d["cheer"] = ("grin", dict(arms_out=(150, 150), head=(-6, 0)))
    d["push"] = ("angry", dict(arms=(88, 88), legs=(-18, 18), head=(8, 0)))
    d["shock"] = ("shock", dict(arms_out=(48, 48), head=(-5, 0)))
    d["ptL"] = ("angry", dict(arms_out=(88, 6), head=(0, 22)))
    d["ptR"] = ("angry", dict(arms_out=(6, 88), head=(0, -22)))
    d["ptL2"] = ("worried", dict(arms_out=(80, 14), head=(0, 22)))
    d["ptR2"] = ("worried", dict(arms_out=(14, 80), head=(0, -22)))
    d["sad"] = ("worried", dict(arms_out=(6, 6), head=(6, 0)))
    return d

def tree_of(o):
    out = [o]
    for c in o.children: out += tree_of(c)
    return out

def build():
    for m in list(bpy.data.meshes):
        if m.name.startswith("GB_") or m.name.startswith("SHeadM"): m.use_fake_user = False
    B.wipe()
    st = B.col("Set"); pr = B.col("Props"); o = bpy.data.objects
    B.ground(st)
    for i, x in enumerate(range(-40, 71, 10)):
        B.house(st, x, 23, 7, 6, 4.2 + (i % 3) * 0.8, ["#f2d27a", "#9fc6e8", "#f4a3a3", "#c7e3a6", "#e8b98a", "#9fc6e8", "#b9a6e0"][i % 7], ["#a8453a", "#4a5a7a", "#6a4a3a"][i % 3], face=-1)
    for i, x in enumerate(range(-35, 76, 10)):
        B.house(st, x, 1, 7, 6, 4.6, ["#e8b98a", "#c7e3a6", "#9fc6e8", "#f2d27a", "#f4a3a3", "#f4f1ea"][i % 6], ["#4a5a7a", "#a8453a"][i % 2], face=1)
    for x in range(-35, 66, 10):
        B.tree(st, float(x), 19.5, 0.9)
    S.classroom(SCHOOL); S.kitchen(KIT); S.town_hall(HALL)
    for n in list(o):
        if n.name.startswith("class_win"): n.hide_render = True
    for k in range(9):  # chalk strokes on the board (no words)
        B.block(f"class_chalk{k}", (0.3 + 0.2 * (k % 3), 0.02, 0.05), (SCHOOL - 1.5 + 1.4 * (k % 3), 3.29, 2.2 - 0.4 * (k // 3)), 0.0, B.mat("chalkWhite", "#f4f4ee", 0.9), coll=st)
    S.portrait("Por", PX, 3.38, 2.0)
    B.world_sky(); B.sun(az=28, el=48, strength=2.8); B.render_setup(1080, 1920, 8)
    for i in range(NG): B.character(NAMES[f"g{i}"], **GUS)
    B.character("Mom", **MOM); B.character("MomB", **MOM)
    B.character("Rule", **RULE); B.character("RuleB", **RULE)
    B.character("Lopez", shirt="#5a7ab5", pants="#2a2d33", skin="#e0a77f", hair="#2a201a", hair_style="bun", top="jacket", accent="#f2cf4a")
    B.character("Mayor", shirt="#2f3f6f", pants="#2a2d33", skin="#f3c9a3", hair="#1d1a22", hair_style="hat", top="jacket", accent="#f4f1ea")
    B.block("MayorSash", (0.16, 0.36, 0.86), (0, 0, 1.13), 0.02, B.mat("sash", "#e2453c", 0.4), o["Mayor"], pr).rotation_euler[1] = math.radians(38)
    folks = [("#5d9a5a", "#4a4d55", "#8a5a3c", "#1d1a22", "long", "tee"), ("#3f6fb5", "#6b4a2a", "#e0a77f", "#3a2a20", "cap", "hoodie"),
             ("#e08ab0", "#3b5b9a", "#f3c9a3", "#c9a441", "bun", "jacket"), ("#f08a2c", "#2f4f8a", "#b9805a", "#1d1a22", "spiky", "tee"),
             ("#9a6ad5", "#3d3d44", "#ffd9b8", "#7a4a2a", "fringe", "sweater"), ("#e8c45a", "#5d3a7a", "#8a5a3c", "#2a201a", "long", "dress"),
             ("#4a9a8a", "#2a2d33", "#f3c9a3", "#5a3b2a", "fringe", "jacket"), ("#6a7a8a", "#3b3f52", "#ffd9b8", "#d9d9d9", "bun", "sweater")]
    for i in range(NFOLK):
        sh, pa, sk, ha, hs, tp = folks[i]
        B.character(f"Folk{i}", shirt=sh, pants=pa, skin=sk, hair=ha, hair_style=hs, top=tp, kid=(i % 4 == 1), accent=["#f4f1ea", "#f2cf4a", "#e2453c", "#3f9fd5"][i % 4])
    # the mayor's golden statue on its pedestal: StatueRig (base centre) > Statue; the head is baked loose so it can roll
    gold = "#f5c542"
    rig = B.empty("StatueRig", (ST[0], ST[1], 0), coll=pr); wh = B.mat("statStone", "#d9dde2", 0.6)
    for k, (w, z, h) in enumerate(((1.5, 0.12, 0.24), (1.2, 0.6, 0.76), (1.4, 1.02, 0.14))):
        B.outline(B.block(f"Ped{k}", (w, w, h), (0, 0, z), 0.03, wh, rig, pr))
    sc = B.character("Statue", shirt=gold, pants=gold, skin=gold, hair=gold, hair_style="hat", shoes=gold, sole=gold, top="jacket", accent="#ffdf7a")
    B.pose(sc, arms=(0, 0), arms_out=(-152, -38)); B.set_expr(sc, "grin")
    sc["root"].parent = rig; sc["root"].location = (0, 0, 1.09); sc["root"].scale = (1.45,) * 3
    bpy.context.view_layer.update()
    nk = o["Statue_neck"]
    hm = S.bake("SHeadM", [x for x in tree_of(nk) if x.type == "MESH"], Matrix.Translation((0, 0, -0.27)) @ nk.matrix_world.inverted())
    for x in tree_of(nk):
        if x.type == "MESH": x.hide_render = True
    h = bpy.data.objects.new("SHead", hm); pr.objects.link(h)
    glue = B.block("Glue", (0.42, 0.4, 0.08), (0, -500, -60), 0.035, B.mat("glueWhite", "#ffffff", 0.2), coll=pr, segs=4)
    # bake the clones
    g0 = {"root": o["Gus"], "neck": o["Gus_neck"], "arms": [o["Gus_shoulderL"], o["Gus_shoulderR"]], "legs": [o["Gus_hipL"], o["Gus_hipR"]], "face": o["Gus_face"], "skin": GUS["skin"], "name": "Gus"}
    for key, (e, kw) in clone_poses().items():
        pose(g0, **kw); B.set_expr(g0, e); bpy.context.view_layer.update()
        S.bake(f"GB_{key}", [x for x in tree_of(o["Gus"]) if x.type == "MESH"], o["Gus"].matrix_world.inverted())
    cc = B.col("Clones")
    for i in range(NC):
        c = bpy.data.objects.new(f"Gc{i}", bpy.data.meshes["GB_stand"]); cc.objects.link(c); c.location = (0, -500, -60)
    # puffs: bursts of loose lumps for the hero pops, one-piece puff balls for the big cascade
    pm = B.mat("puff", "#ffffff", 0.9, emit=0.35)
    for b in range(NBURST):
        for k in range(12):
            B.block(f"Pf{b}_{k}", (0.5, 0.5, 0.45), (0, -500, -60), 0.2, pm, coll=pr, segs=4).visible_shadow = False
    tmp = [B.block(f"pbT{k}", (0.5, 0.5, 0.5), (0.34 * math.cos(k * 1.05), 0.2 * math.sin(k * 2.1), 0.35 * math.sin(k * 1.05)), 0.2, pm, coll=pr, segs=4) for k in range(6)] + [B.block("pbT6", (0.7, 0.6, 0.7), (0, 0, 0), 0.28, pm, coll=pr, segs=4)]
    bpy.context.view_layer.update()
    pb = S.bake("GB_puff", tmp, Matrix.Identity(4))
    for x in tmp: bpy.data.objects.remove(x, do_unlink=True)
    for i in range(NPB):
        c = bpy.data.objects.new(f"Pb{i}", pb); cc.objects.link(c); c.location = (0, -500, -60); c.visible_shadow = False
    # small props
    B.block("Puddle", (0.5, 0.42, 0.42), (0, -500, -60), 0.18, B.mat("juice", "#f39a2c", 0.2), coll=pr)
    for k in range(6): B.block(f"Drip{k}", (0.05, 0.05, 0.08), (0, -500, -60), 0.02, B.mat("juice", "#f39a2c", 0.2), coll=pr)
    B.block("Ball", (0.34, 0.34, 0.34), (0, -500, -60), 0.15, B.mat("ballW", "#f7f7f5", 0.4), coll=pr, segs=5)
    for k, (dx, dy, dz) in enumerate(((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))):
        B.block(f"BallS{k}", tuple(0.14 if d == 0 else 0.02 for d in (dx, dy, dz)), (dx * 0.166, dy * 0.166, dz * 0.166), 0.008, B.mat("ballK", "#2a2a2e", 0.5), o["Ball"], pr)
    hole = B.empty("WinHole", (WX, WY - 0.03, WZ), coll=pr)
    for k, (w, hh, a) in enumerate(((0.62, 0.3, 0.2), (0.5, 0.26, 1.2), (0.66, 0.2, 2.2), (0.44, 0.4, 0.8))):
        B.block(f"WinHole{k}", (w, 0.02, hh), (0, -0.002 * k, 0), 0, B.mat("holeDark", "#141824", 0.9), hole, pr).rotation_euler[1] = a
    for k in range(7):
        a = k * 0.9
        B.block(f"Crack{k}", (0.4, 0.02, 0.02), (0.36 * math.cos(a), -0.01, 0.36 * math.sin(a)), 0, B.mat("trim_#ffffff", "#ffffff", 0.5), hole, pr).rotation_euler[1] = -a
    for k in range(18): B.block(f"Shard{k}", (0.1 + 0.08 * rnd(k), 0.015, 0.1 + 0.1 * rnd(k, 1)), (0, -500, -60), 0, B.mat("shard", "#c8e8fa", 0.1, emit=0.3), coll=pr)
    for k in range(5): B.block(f"Pot{k}", (0.2 + 0.05 * (k % 3), 0.16, 0.1 + 0.05 * (k % 2)), (0, -500, -60), 0.02, B.mat("pot_#c8643a", "#c8643a", 0.7), coll=pr)
    B.block("PotSoil", (0.6, 0.5, 0.1), (0, -500, -60), 0.04, B.mat("soil", "#4a3222", 0.9), coll=pr, segs=4)
    S.pot_plant("PotPl", 0, 0, 0); o["PotPl_pot"].hide_render = True
    S.dog("Dog"); S.tripod_camera("Tripod"); S.step_ladder("Ladder", 1.75); S.cookie_jar("Jar")
    for n in ("Mom", "MomB"):
        for k, (dx, dz, s) in enumerate(((-0.08, 0.06, 0.035), (0.05, 0.045, 0.03), (0.11, 0.075, 0.026), (-0.02, 0.035, 0.032), (0.0, 0.085, 0.022), (-0.13, 0.085, 0.024))):
            B.block(f"{n}_crumb{k}", (s, 0.03, s), (dx, -0.222, dz), 0.006, B.mat("cookie", "#c98a45", 0.7), o[f"{n}_neck"], pr)
    for k in range(10): B.block(f"Dust{k}", (0.6, 0.6, 0.5), (0, -500, -60), 0.24, B.mat("dust", "#e6dcc6", 0.95), coll=pr, segs=4).visible_shadow = False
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
    for n in ["Sun", "StatueRig", "SHead", "Glue", "Puddle", "Ball", "WinHole", "PotSoil", "PotPl", "Dog", "Tripod", "Ladder", "Jar", "Jar_lid", "Por_mo", "kit_juice", "kit_butter", "kit_plate"] \
            + [f"kit_pancake{k}" for k in range(3)] + [f"Drip{k}" for k in range(6)] + [f"Shard{k}" for k in range(18)] + [f"Pot{k}" for k in range(5)] + [f"Dust{k}" for k in range(10)] \
            + [f"Gc{i}" for i in range(NC)] + [f"Pb{i}" for i in range(NPB)] + [f"Pf{b}_{k}" for b in range(NBURST) for k in range(12)]:
        PROPS[n] = o[n]

# ---------------- world ----------------
DAY = dict(hor="#cfe8ff", top="#4a90e2", s=1.35, sun=2.8, sunc="#fff4e2", exp=-0.35)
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
    bl = bpy.data.objects["kit_lamp"].data
    bl.energy = 130 if night else 380; bl.color = lin("#ffc98a" if night else "#fff2dc")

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
    """look at a head from `side` degrees off the direction the character faces"""
    h = hc(ch) + Vector((0, 0, lz)); rz = ch["root"].rotation_euler[2] + math.radians(side)
    cam(tuple(h + Vector((math.sin(rz), -math.cos(rz), 0)) * dist + Vector((0, 0, dz))), tuple(h), lens, t, t0, push)
def shot_of(t):
    i = 0
    while i + 1 < len(SHOTS) and t >= SHOTS[i + 1]: i += 1
    return i + 1, SHOTS[i]

# ---------------- pops, clones, statue ----------------
def popin(t, ts, dur=0.32):
    """scale of something popping into being: 0 before ts, a springy overshoot, then 1"""
    u = (t - ts) / dur
    if u <= 0: return 0.0
    if u >= 2: return 1.0
    return 1 + math.exp(-4.2 * u) * math.cos(u * 7.0) * -1.0
def size(ch, k):
    k = max(0.001, k); ch["root"].scale = tuple(s * k for s in ch["root"].scale)
def appear(ch, t, ts): size(ch, popin(t, ts))
def burst(b, x, y, z, t, ts, s=1.0):
    """hero pop b: a ring of loose white lumps flying outward"""
    u = (t - ts + 0.04) / 0.5
    if not 0 < u < 1: return
    for k in range(12):
        a = k * math.pi / 6 + b; r = s * (0.25 + 0.85 * (1 - (1 - u) ** 2)) * (0.85 + 0.3 * rnd(k, b))
        o = PROPS[f"Pf{b}_{k}"]; o.location = (x + r * math.cos(a), y - 0.25 - 0.3 * u, z + r * 1.1 * math.sin(a))
        q = s * 0.95 * (0.7 + 0.5 * rnd(k, b + 3)) * (1 - u) ** 0.7; o.scale = (q, q, q)
def ball(i, x, y, z, t, ts, s=1.0):
    u = (t - ts + 0.05) / 0.42
    if not 0 < u < 1: return
    o = PROPS[f"Pb{i}"]; o.location = (x, y, z + 0.3 * u); q = s * 1.5 * math.sin(math.pi * u ** 0.6); o.scale = (q, q, q); o.rotation_euler = (0, i + u, 0)

def clone(i, key, x, y, z=0.0, face=None, k=1.0, rz=None, tilt=0.0):
    o = PROPS[f"Gc{i}"]; me = bpy.data.meshes[f"GB_{key}"]
    if o.data != me: o.data = me
    o.location = (x, y, z); s = max(0.001, 0.78 * k); o.scale = (s, s, s)
    if rz is None:
        rz = math.atan2(face[0] - x, -(face[1] - y)) if face is not None else 0.0
    o.rotation_euler = (0, tilt, rz)
def walk_key(t, i=0, speed=1.5): return f"walk{int(t * speed * WALKS + i * 3) % WALKS}"

SLOTS = []                        # the hundred places in the photo (x rel. HALL, y)
for r in range(5):
    for c in range(13): SLOTS.append((-6.3 + 0.68 * c + 0.3 * (r % 2) - 0.1, 2.5 - 0.68 * r))
for r in range(2):
    for c in range(16): SLOTS.append((-6.2 + 0.82 * c + 0.35 * r, 5.5 + 0.6 * r))
SLOTS += [(1.95, 3.95), (1.8, 4.55), (2.0, 5.1)]          # three right behind the pedestal, pushing it over
NSLOT = len(SLOTS)
def crowd_clones(t, mode, keep=None):
    """mode: run (flooding in) | stand | jostle | shock | point | sad | vanish"""
    for i in range(NC):
        x, y = SLOTS[i]; X = HALL + x; pusher = i >= NSLOT - 3
        if keep and not keep(x, y): continue
        j = rnd(i); rz = math.radians(16 * (rnd(i, 1) - 0.5)); z = 0.0; key = "stand"
        if mode == "run":
            side = -1 if x < 0.5 else 1
            ta = 30.25 + 0.95 * rnd(i, 2); d = 4.6 * max(0.0, ta + 0.35 - t)
            if d > 0.02:
                yy = y - 0.25 * d; clone(i, walk_key(t, i, 2.6), X + side * d, yy, 0.05 * abs(math.sin(t * 16 + i)), rz=math.radians(-55 * side))
                continue
            key = ["stand", "cheer", "wave"][i % 3]; z = 0.07 * abs(math.sin(t * 9 + i * 2))
        elif mode == "jostle":
            key = "push" if pusher else ["stand", "cheer", "wave", "stand"][i % 4]; X += 0.09 * math.sin(t * 11 + i * 1.7); z = 0.05 * abs(math.sin(t * 10 + i * 2))
            if pusher: rz = math.radians(82); z = 0
        elif mode == "shock": key = "shock"; z = 0.12 * abs(math.sin(min(t - 33.9, 0.35) * 9)) if t > 33.9 else 0.0
        elif mode == "point":
            if 39 <= i < 65 and i % 2: continue   # room for the arms in the two front rows
            key = ["ptL", "ptR", "ptL2", "ptR2"][int(j * 4)]; z = 0.05 * abs(math.sin(t * 9 + i))
        elif mode in ("sad", "vanish"):
            key = "sad" if i % 3 else "shock"
            if mode == "vanish":
                tv = W["pop5"] + 0.95 * rnd(i, 5) ** 0.85; ball(i, X, y - 0.2, 0.8, t, tv, 0.9)
                if t > tv: continue
        clone(i, key, X, y, z, rz=rz)

def statue(th, head=True):
    """th: tilt in degrees, + falls toward +x; the pedestal pivots on its bottom edge"""
    a = math.radians(th); rg = PROPS["StatueRig"]; e = 0.75 if a >= 0 else -0.75
    rg.location = (ST[0] + e - e * math.cos(a), ST[1], abs(e * math.sin(a))); rg.rotation_euler = (0, a, 0)
    if head: shead(Vector(rg.location) + Euler((0, a, 0)).to_matrix() @ Vector((0, 0, 3.6)), (0, a, 0))
def shead(p, r): o = PROPS["SHead"]; o.location = p; o.rotation_euler = r; o.scale = (1.45,) * 3
FALL0, FALL1 = 33.28, 33.95
def statue_at(t):
    if t < W["pushed"]: statue(0)
    elif t < FALL0: statue(3.2 * math.sin((t - W["pushed"]) * 8.5) * cl((t - W["pushed"]) / 1.0))
    elif t < FALL1: statue(90 * ((t - FALL0) / (FALL1 - FALL0)) ** 2)
    else:
        u = t - FALL1; statue(90 - 5 * abs(math.sin(u * 10)) * math.exp(-u * 6), False)
        x0 = HALL + 7.35
        if t < 35.2:
            b = cl(u / 0.9); shead((x0 + 0.25 * b, ST[1] - 0.6 * b, 0.42 + 1.5 * abs(math.sin(math.pi * min(1, u / 0.55))) * (1 if u < 0.55 else 0) + 0.15 * abs(math.sin(u * 9)) * math.exp(-u * 3)), (-0.5 * b, math.radians(90) * (1 - b), 0))
        else:
            v = cl((t - 35.2) / 1.15); v = 1 - (1 - v) ** 2; D = 2 * math.pi * 0.4 * 2
            shead((x0 + 0.25 - 0.5 * v, ST[1] - 0.6 - D * v, 0.4 + 0.05 * abs(math.sin(v * 14)) * (1 - v)), (-0.5 * (1 - v) + 4 * math.pi * v, 0, 0.12 * math.sin(v * 9)))
def dust(t, ts):
    u = (t - ts) / 1.1
    if 0 < u < 1:
        for k in range(10):
            o = PROPS[f"Dust{k}"]; o.location = (HALL + 3.6 + 0.5 * k, ST[1] - 0.8 - 1.1 * u * (0.6 + 0.6 * rnd(k)), 0.2 + 0.9 * u * rnd(k, 1)); q = 1.4 * math.sin(math.pi * u ** 0.5) * (0.6 + 0.6 * rnd(k, 2)); o.scale = (q, q, q)

FPOS = [(0, -2.7, 4.5), (3, -1.75, 4.6), (6, -0.8, 4.5), (4, 0.15, 4.6), (1, -2.25, 3.7), (5, -1.3, 3.75), (2, -0.35, 3.7), (7, 0.6, 3.75)]
def town(t, e="happy", keep=None):
    for i, x, y in FPOS:
        c = CH[f"f{i}"]
        if keep and not keep(i): continue
        place(c, HALL + x, y, 0, face=(HALL + x * 0.7, -8, 1)); idle(c, t, i); expr(c, e if isinstance(e, str) else e[i % len(e)])
def guses(n): return [CH[f"g{i}"] for i in range(n)]

def deny(ch, t, seed=0, e="worried"):
    """a big "who, me?" shrug with a head shake"""
    a = math.sin(t * 9 + seed)
    pose(ch, arms=(42 + 4 * a, 42 - 4 * a), arms_out=(52, 52), head=(-3, 15 * math.sin(t * 10 + seed))); expr(ch, e)

# ---------------- per-frame ----------------
def state(f):
    _state(f)
    cheat_to_camera()

PARK = ("Pf", "Pb", "Gc", "Shard", "Drip", "Pot", "Dust")
def _state(f):
    t = f / FPS
    n, t0 = shot_of(t)
    hide_all()
    for c in CH.values():
        c["flipped"] = False; expr(c, "smile"); pose(c); c["root"].rotation_euler = (0, 0, 0)
    for k, o in PROPS.items():
        if k.startswith(PARK) or k in ("Puddle", "Ball", "WinHole", "Dog", "Tripod", "Ladder", "Jar", "Glue"):
            o.location = (0, -500, -60); o.rotation_euler = (0, 0, 0)
    K = KIT
    j = PROPS["kit_juice"]; j.location = (K - 0.2, 0.8, 0.9); j.rotation_euler = (0, 0, 0); j.scale = (1.6,) * 3
    PROPS["Por_mo"].scale = (0.001,) * 3; PROPS["Jar_lid"].location = (0, 0, 0.33); PROPS["Jar_lid"].rotation_euler = (0, 0, 0)
    for nm in ("Mom", "MomB"):
        for k in range(6): bpy.data.objects[f"{nm}_crumb{k}"].hide_render = n < 43
    for k in ["kit_plate", "kit_butter"] + [f"kit_pancake{k}" for k in range(3)]: PROPS[k].hide_render = n >= 43
    j.hide_render = n >= 43
    statue(0)
    for nm in ("class_sdesk11", "class_sleg11"): bpy.data.objects[nm].hide_render = n == 14
    set_world(NIGHT if n >= 43 else DAY)
    if n <= 4: _rule(t, n, t0)
    elif n <= 8: _breakfast(t, n, t0)
    elif n <= 14: _school(t, n, t0)
    elif n <= 21: _street(t, n, t0)
    elif n <= 42: _photo(t, n, t0)
    else: _cookie(t, n, t0)

def _rule(t, n, t0):
    Ru, Rb = CH["rule"], CH["rule2"]; c6 = CH["f6"]; w = W
    if n <= 2:   # a broken flower pot; "it wasn't me"; pop
        for k, (dx, dy, a) in enumerate(((-0.3, 0, 0.5), (0.25, 0.1, -0.7), (0.05, -0.25, 0.2), (-0.12, 0.2, 1.1), (0.42, -0.12, 0.4))):
            o = PROPS[f"Pot{k}"]; o.location = (-0.15 + dx, 17.3 + dy, 0.09); o.rotation_euler = (0.3 * a, a, a * 2)
        PROPS["PotSoil"].location = (-0.15, 17.3, 0.05); PROPS["PotPl"].location = (0.0, 17.3, 0.12); PROPS["PotPl"].rotation_euler = (0, 1.2, 0)
        place(Ru, 0.62, 18.1, 0.02, face=(0.2, 14, 1)); deny(Ru, t)
        place(c6, -1.0, 18.1, 0.02, face=(0.2, 16.4, 1)); pose(c6, arms=(6, 52 + 5 * math.sin(t * 9)), arms_out=(8, -8), head=(6, -10)); expr(c6, "angry")
        if n == 1: cam((0.2, 13.5, 1.6), (-0.1, 18.0, 1.15), 25, t, t0, 0.08)
        else:
            ts = 1.95; c6["root"].location = (0, -500, -50); expr(Ru, "worried" if t < ts else "shock"); pose(Ru, arms_out=(30, 30), head=(0, -18 if t > ts else 0))
            place(Rb, 1.75, 18.1, 0.02, face=(1.5, 14, 1)); appear(Rb, t, ts); burst(0, 1.75, 17.9, 1.0, t, ts, 1.25)
            pose(Rb, arms_out=(30, 150 + 10 * math.sin(t * 12))); expr(Rb, "grin")
            cam((1.2, 13.9, 1.5), (1.15, 18.1, 1.15), 25, t, t0, 0.05)
    else:
        PROPS["PotSoil"].location = PROPS["PotPl"].location = (0, -500, -60)
    if n == 3:   # everybody owns up
        for k, (i, x) in enumerate(((0, -11.15), (5, -10.0), (3, -8.85))):
            c = CH[f"f{i}"]; place(c, x, 18.2 - 0.3 * (k == 1), 0.02, face=(-10, 13, 1)); u = sm((t - 3.1 - 0.15 * k) / 0.25)
            pose(c, arms_out=(6, 8 + 150 * u), head=(6, 0)); expr(c, "smile" if k != 1 else "worried")
        cam((-9.8, 13.3, 1.6), (-10.0, 18.1, 1.2), 23, t, t0, 0.08)
    elif n == 4:
        G = CH["g0"]; place(G, -20, 17.8, 0.05, face=(-20, 13, 1)); pose(G, arms=(-18, -18), arms_out=(6, 6), head=(0, 10 * math.sin(t * 5))); expr(G, "grin")
        cam((-19.9, 15.6, 1.2), (-20, 17.8, 1.1), 30, t, t0, 0.12)

def _breakfast(t, n, t0):
    K = KIT; w = W; G, H = CH["g0"], CH["g1"]; Mo = CH["mom"]; j = PROPS["kit_juice"]; tk = 5.76
    place(G, K - 0.55, 1.45, 0.12, face=(K - 0.4, -3, 1)); place(Mo, K + 1.55, 1.5, 0, face=(K + 0.8, -2, 1)); idle(Mo, t)
    if t > tk:   # the juice goes over
        u = cl((t - tk) / 0.22); a = math.radians(-92) * u * u
        j.rotation_euler = (0, a, 0); j.location = (K - 0.2 - 0.13 * u, 0.8, 0.9 - 0.055 * u)
        p = PROPS["Puddle"]; q = 0.2 + 1.2 * sm((t - tk - 0.12) / 0.6); p.location = (K - 0.5, 0.6, 0.782); p.scale = (q, q * 1.1, 0.06)
        if t > tk + 0.3:
            for k in range(6):
                v = ((t * 1.6 + k / 6) % 1); PROPS[f"Drip{k}"].location = (K - 0.82 + 0.12 * k, 0.02, 0.74 - 0.72 * v * v)
    if n in (5, 6):
        g = sm((t - 5.3) / 0.35); pose(G, arms=(10 + 62 * g, 8), arms_out=(-18 * g, 6), head=(8, 18)); expr(G, "happy" if t < tk else "shock")
        if n == 5: cam((K + 0.2, -2.9, 1.6), (K + 0.3, 1.3, 1.1), 23, t, t0, 0.06)
        else: Mo["root"].location = (0, -500, -50); cam((K - 0.1, -0.9, 1.35), (K - 0.4, 0.9, 0.98), 27, t, t0, 0.06)
    elif n == 7:
        deny(G, t); pose(Mo, arms_out=(48, -10), arms=(0, 20), head=(5, 0)); expr(Mo, "angry")
        cam((K - 0.1, -1.6, 1.5), (K - 0.3, 1.4, 1.25), 27, t, t0, 0.1)
    else:
        ts = w["pop1"]; place(H, K + 0.5, 1.45, 0.12, face=(K + 0.4, -3, 1)); appear(H, t, ts); burst(0, K + 0.5, 1.3, 1.1, t, ts, 1.0)
        pose(H, arms_out=(8, 8), arms=(4, 4), head=(0, -18 * sm((t - 7.8) / 0.3))); expr(H, "grin")
        pose(G, arms_out=(26, 26), head=(0, 20)); expr(G, "shock" if t < 8.0 else "grin"); shocked(Mo, 44)
        cam((K + 0.35, -2.8, 1.65), (K + 0.4, 1.4, 1.2), 23, t, t0, 0.08)

def _school(t, n, t0):
    X = SCHOOL; w = W; G = guses(4); Lo = CH["lopez"]; mo = PROPS["Por_mo"]
    k = sm((t - w["moust"]) / 0.35) if n <= 10 else 1.0
    mo.scale = (max(0.001, k),) * 3
    if n == 9:
        place(G[0], PX - 0.85, 2.1, 0, face=(PX + 0.1, 1.2, 1)); place(G[1], PX + 0.9, 2.1, 0, face=(PX - 0.1, 1.2, 1))
        for q, g in enumerate(G[:2]): pose(g, arms=(-20, -20), arms_out=(5, 5), head=(-8, 10 * math.sin(t * 4 + q))); expr(g, "grin")
        cam((PX - 0.1, -1.5, 1.6), (PX, 2.8, 1.6), 25, t, t0, 0.08)
    elif n == 10:
        cam((PX + 0.1, 0.9, 1.95), (PX, 3.38, 1.98), 26, t, t0, 0.14)
    elif n == 11:
        place(G[0], PX - 0.5, 2.0, 0, face=(PX - 0.3, -3, 1)); deny(G[0], t)
        place(Lo, PX + 0.65, 2.45, 0, face=(PX - 0.2, 0, 1)); pose(Lo, arms_out=(48, 48), arms=(-5, -5), head=(8, 0)); expr(Lo, "angry")
        cam((PX - 0.1, -1.3, 1.5), (PX, 2.2, 1.4), 25, t, t0, 0.08)
    elif n in (12, 13):
        xs = (-0.5, 0.5, -1.35, 1.2)
        for q in range(4):
            place(G[q], PX + xs[q], 2.0 + (0.35 if q > 1 else 0), 0, face=(PX + xs[q] * 0.6, -3, 1)); pose(G[q], arms_out=(26, 26), head=(0, 10 * math.sin(t * 6 + q))); expr(G[q], "grin")
        if n == 12:
            G[2]["root"].location = G[3]["root"].location = (0, -500, -50)
            if t < 13.3: deny(G[1], t); pose(G[0], arms=(6, 6), head=(0, 20)); expr(G[0], "shock")
            else: deny(G[1], t, 0, "grin"); pose(G[0], arms_out=(80, 6), head=(0, 20)); expr(G[0], "angry")
            cam((PX + 0.15, -1.1, 1.35), (PX, 2.0, 1.2), 26, t, t0, 0.08)
        else:
            for q, ts in ((2, w["pop2"]), (3, w["pop3"])):
                appear(G[q], t, ts); burst(q, PX + xs[q], 2.1, 0.9, t, ts, 0.9)
            for q in (0, 1): expr(G[q], "shock")
            cam((PX - 0.1, -1.75, 1.5), (PX - 0.08, 2.0, 1.2), 23, t, t0, 0.05)
    else:   # four Guses, one desk
        place(Lo, X - 0.9, 2.5, 0, face=(X, -3, 1)); pose(Lo, arms=(0, 0), arms_out=(48, 48), head=(10 + 3 * math.sin(t * 6), 0)); expr(Lo, "angry")
        for q, (dx, y) in enumerate(((-0.62, 1.05), (0.05, 0.98), (0.7, 1.05), (0.1, 1.55))):
            g = G[q]; sw = 0.06 * math.sin(t * 10 + q * 1.6)
            place(g, X + 0.6 + dx + sw, y, 0.28 if q == 3 else 0.0, face=(X + 0.6, -5, 1)); pose(g, arms=(52, 52), arms_out=(-14 if q == 0 else 4, -14 if q == 2 else 4), head=(0, 12 * math.sin(t * 7 + q * 2))); expr(g, ["grin", "angry", "happy", "grin"][q])
            g["root"].rotation_euler[1] += 0.05 * math.sin(t * 10 + q)
        cam((X + 0.7, -3.0, 1.75), (X + 0.5, 1.0, 1.1), 24, t, t0, 0.1)

def _street(t, n, t0):
    w = W; G = guses(7); b = PROPS["Ball"]; kt = 17.2; hit = w["crash"]
    if n >= 17 and n <= 18 or (n == 16 and t > hit): PROPS["WinHole"].location = (WX, WY - 0.03, WZ)
    if n == 15:
        for q, (x, y) in enumerate(((0.2, 16.9), (-0.75, 17.8), (1.5, 17.9), (2.2, 17.1))):
            run = cl((t - t0) / 0.75); place(G[q], x - 2.2 * (1 - run), y, 0.08, face=(x + 2, y - 0.9, 1))
            if t < kt - 0.15: walk(G[q], t + q * 0.3, 1.8, 36)
            elif q == 0: u = sm((t - kt + 0.15) / 0.2); pose(G[0], legs=(0, -35 + 115 * u), arms_out=(60, 60), head=(-6, 0))
            else: pose(G[q], arms_out=(140 + 10 * math.sin(t * 14 + q), 140 - 10 * math.sin(t * 14 + q)))
            expr(G[q], "grin")
        if t < kt: b.location = (0.75 - 2.2 * (1 - cl((t - t0) / 0.75)), 16.6, 0.26); b.rotation_euler = (0, t * 12, 0)
        else: u = (t - kt); b.location = (0.75 + 3.4 * u, 16.6 + 2.5 * u, 0.26 + 5.2 * u); b.rotation_euler = (u * 14, u * 12, 0)
        cam((0.9, 12.5, 1.35), (0.65, 17.1, 1.25), 24, t, t0, 0.06)
    elif n == 16:
        u = cl((t - t0) / (hit - t0))
        if t < hit: b.location = (WX - 0.9 + 0.9 * u, 16.9 + 3.0 * u, 2.0 + (WZ - 2.0) * u + 0.5 * math.sin(math.pi * u)); b.rotation_euler = (u * 10, u * 8, 0)
        else: shards(t, hit)
        cam((WX - 0.5, 15.6, 2.3), (WX, 19.9, 2.65), 25, t, t0, 0.1)
    elif n in (17, 18):
        xs = [(-0.1, 17.5), (1.0, 17.4), (2.1, 17.5), (3.15, 17.6), (0.45, 18.5), (1.6, 18.6), (2.75, 18.6)]
        for q in range(4 if n == 17 else 7):
            x, y = xs[q]; place(G[q], x, y, 0.08, face=(1.5 + (x - 1.5) * 0.5, 12, 1))
            if n == 17: deny(G[q], t, q * 1.4, "worried" if (q + int(t * 2.2)) % 3 else "grin")
            else: pose(G[q], arms_out=(30, 30), head=(0, 14 * math.sin(t * 7 + q))); expr(G[q], "shock" if q < 4 else "grin")
        if n == 18:
            for q, ts in ((4, w["popA"]), (5, w["popB"]), (6, w["popC"])):
                appear(G[q], t, ts); G[q]["root"].location.z = 0.45; burst(q, xs[q][0], xs[q][1] - 0.2, 1.5, t, ts, 1.0)
        cam((1.6, 12.0, 1.9), (1.55, 17.8, 1.55), 24 if n == 17 else 25, t, t0, 0.06)
    elif n in (19, 20):   # the parade
        sp = 1.5
        for i in range(NC):
            r, c = divmod(i, 5); x = 2.6 + 1.35 * r + 0.3 * (c % 2) - sp * (t - t0); y = 12 + 1.25 * (c - 2)
            if x < (0.9 if n == 19 else -4): x += 27
            clone(i, walk_key(t, r, 1.5), x, y, 0.03 + 0.05 * abs(math.sin(t * 1.5 * 2 * math.pi + r)), rz=math.radians(-90))
        if n == 19: cam((-2.6, 12.5, 3.4), (6.0, 12.0, 0.9), 23, t, t0, 0.04)
        else: cam((-0.6, 8.2, 0.75), (4.2, 12.0, 1.25), 22, t, t0, 0.05)
    else:   # the dog
        d = PROPS["Dog"]; d.location = (2.0, 8.6, 0.1); d.scale = (1.7,) * 3
        tl = 0.1 * math.sin((t - t0) * 4.5); d.rotation_euler = (0, tl, math.radians(12) + 0.35 * math.sin((t - t0) * 2.3))
        for i in range(40):
            r, c = divmod(i, 2); x = -6 + 1.05 * r + 0.4 * c - 1.6 * (t - t0); clone(i, walk_key(t, r, 1.5), x, 10.6 + 1.1 * c, 0.03 + 0.05 * abs(math.sin(t * 1.5 * 2 * math.pi + r)), rz=math.radians(-72))
        cam((2.3, 5.4, 0.95), (2.0, 8.7, 0.98), 25, t, t0, 0.1)

def shards(t, ts):
    u = t - ts
    for k in range(18):
        a = k * 2.399; v = 0.8 + 1.8 * rnd(k, 4); o = PROPS[f"Shard{k}"]
        z = WZ + v * math.sin(a) * u + 0.8 * u - 4.9 * u * u
        o.location = (WX + v * math.cos(a) * u, WY - 0.1 - (1.2 + 1.6 * rnd(k, 5)) * u, max(0.1, z)); o.rotation_euler = (u * 9 * rnd(k, 6), u * 11, k)

def _photo(t, n, t0):
    w = W; X = HALL; G = guses(7); My = CH["mayor"]; g = G[0]
    statue_at(t) if n < 41 else statue(0, False)
    place(My, X + 1.45, 3.7, 0, face=(X + 1.2, -6, 1)); idle(My, t); expr(My, "grin")
    tp = PROPS["Tripod"]
    if n == 22:
        town(t); tp.location = (X - 1.6, -3.2, 0); cam((X + 0.6, -10.5, 2.2), (X + 0.5, 5.0, 3.9), 23, t, t0, 0.12)
    elif n == 23:
        town(t); tp.location = (X - 1.05, -2.6, 0); tp.rotation_euler = (0, 0, 0.06)
        cam((X - 0.2, -6.4, 2.1), (X - 0.2, 3.5, 1.75), 24, t, t0, 0.07)
    elif n == 24:
        place(My, ST[0] - 1.5, 3.4, 0, face=(ST[0] - 1.2, -3, 1)); pose(My, arms=(5, 5), arms_out=(95 + 8 * math.sin(t * 7), 20), head=(-5, 8)); expr(My, "grin")
        cam((ST[0] - 1.0, -3.6, 1.3), (ST[0] - 0.45, 4.2, 2.3), 22, t, t0, 0.07)
    elif n == 25:
        town(t, "grin"); 
        for i in range(NFOLK): CH[f"f{i}"]["root"].location.z += 0.05 * abs(math.sin(t * 6 + i))
        cam((X - 0.9, -0.3, 1.9), (X - 0.95, 4.0, 1.5), 25, t, t0, 0.1)
    elif n == 26:
        town(t, "grin" if t < 30.8 else "shock"); crowd_clones(t, "run"); expr(My, "shock" if t > 30.7 else "grin")
        cam((X - 0.2, -9.2, 4.2), (X + 0.1, 3.0, 1.7), 23, t, t0, 0.05)
    elif n == 27:
        town(t, ["shock", "angry", "worried"]); crowd_clones(t, "jostle", lambda x, y: y > 3); shocked(My)
        My["root"].location = (X + 0.95, 4.1, 0)
        cam((X + 1.5, -0.6, 1.7), (X + 2.1, 4.3, 1.5), 24, t, t0, 0.08)
    elif n == 28:
        town(t, "shock"); crowd_clones(t, "jostle"); shocked(My); cam((X + 2.2, -5.2, 1.5), (X + 2.4, 4.3, 2.7), 22, t, t0, 0.06)
    elif n in (29, 30):
        town(t, "shock"); crowd_clones(t, "shock"); shocked(My, 60); dust(t, FALL1)
        if n == 29: cam((X + 4.2, -7.2, 1.9), (X + 4.5, 4.2, 2.1), 22, t, t0, 0.04)
        else: cam((X + 5.2, -1.6, 1.8), (X + 5.6, 4.3, 0.85), 23, t, t0, 0.08)
    elif n == 31:
        crowd_clones(t, "shock", lambda x, y: y > 5); cam((X + 7.0, -4.6, 0.8), (X + 6.9, 1.0, 0.8), 28, t, t0, 0.03)
    elif n == 32:
        place(My, X + 1.6, 1.0, 0, face=(X + 1.5, -4, 1)); pose(My, arms=(0, 70 + 12 * math.sin(t * 12)), arms_out=(40, -6), head=(8, 5 * math.sin(t * 9))); expr(My, "angry")
        cam((X + 1.5, -1.5, 1.75), (X + 1.6, 1.0, 1.55), 27, t, t0, 0.12)
    elif n == 33:
        town(t, ["angry", "shock"]); crowd_clones(t, "point"); pose(My, arms_out=(48, 48)); expr(My, "angry")
        cam((X - 1.4, -7.4, 4.4), (X - 1.5, 1.6, 0.9), 23, t, t0, 0.1)
    elif n == 34:
        crowd_clones(t, "point", lambda x, y: y < 1.5)
        for q, (dx, s) in enumerate(((-1.2, 1), (0.0, -1), (1.2, -1))):
            place(G[q], X - 2 + dx, -1.5 - 0.15 * (q == 1), 0, face=(X - 2 + dx * 0.7, -8, 1)); a = 6 * math.sin(t * 14 + q)
            pose(G[q], arms_out=(82 + a, 6) if s > 0 else (6, 82 + a), head=(0, 24 * s)); expr(G[q], ["angry", "worried", "angry"][q])
        cam((X - 2.0, -5.6, 1.45), (X - 2.0, -1.4, 1.1), 25, t, t0, 0.08)
    elif n <= 39:   # the real one
        gx, gy = X - 1.6, -2.0
        if n == 35: gy = -0.4 - 1.6 * sm((t - 39.55) / 0.9)
        crowd_clones(t, "vanish" if n == 39 else "sad"); pose(My, arms_out=(48, 48)); expr(My, "angry" if n < 38 else "shock"); town(t, "neutral" if n < 38 else "shock")
        place(g, gx, gy, 0, face=(gx + 0.2, -9, 1)); pose(g, arms_out=(6, 6), head=(12, 0)); expr(g, "worried")
        if n == 35:
            if t > 39.55 and t < 40.5: walk(g, t, 1.2, 24)
            expr(g, "worried"); cam((gx + 0.5, -6.4, 1.7), (gx, -1.0, 0.95), 24, t, t0, 0.06)
        elif n == 36:
            pose(g, arms=(0, 0), arms_out=(6, 6), head=(8 - 6 * sm((t - 40.9) / 0.3), 5 * math.sin(t * 3))); expr(g, "sad"); cam_head(g, 1.75, 6, 28, t, t0, 0.16, 0.0, -0.1)
        elif n == 37:
            pose(g, arms=(30, 30), arms_out=(-18, -18), head=(10, 4 * math.sin(t * 4))); expr(g, "sad" if t < 42.9 else "worried"); cam((gx - 0.6, -5.4, 1.5), (gx, -2.0, 1.0), 25, t, t0, 0.1)
        elif n == 38:
            h = G[1]; place(h, gx + 1.15, -2.0, 0, face=(gx + 0.8, -9, 1)); ts = w["pop4"]
            pose(h, arms_out=(6, 120 + 20 * math.sin(t * 12))); expr(h, "smile")
            if t > ts: h["root"].location = (0, -500, -50)
            burst(1, gx + 1.15, -2.1, 0.8, t, ts, 1.15); pose(g, arms_out=(24, 24), head=(0, 22)); expr(g, "shock")
            cam((gx + 0.7, -5.9, 1.4), (gx + 0.55, -2.0, 1.0), 24, t, t0, 0.06)
        else:
            pose(g, arms_out=(30, 30), head=(0, 20 * math.sin(t * 5))); expr(g, "shock"); cam((X - 1.3, -9.8, 4.0), (X - 1.2, 1.0, 1.2), 23, t, t0, 0.05)
    elif n == 40:
        town(t, "happy"); place(g, X - 0.4, -1.4, 0, face=(X - 0.3, -8, 1)); pose(g, arms_out=(10, 10), head=(0, 22 * math.sin((t - t0) * 4))); expr(g, "shock" if t < 46.6 else "smile")
        expr(My, "smile"); cam((X - 0.1, -6.2, 1.7), (X - 0.2, 0.0, 1.35), 24, t, t0, 0.08)
    else:   # glued back on... backwards
        PROPS["Ladder"].location = (ST[0] - 1.1, 3.55, 0); place(g, ST[0] - 1.1, 3.6, 1.79, face=(ST[0] - 0.2, 2.6, 2)); g["seated"] = True
        u = sm((t - 47.5) / 0.75); z = 3.6 + 0.75 * (1 - u); PROPS["Glue"].location = (ST[0], ST[1], 3.25); PROPS["Glue"].scale = (1.35, 1.35, 1.2)
        hr = math.pi * sm((t - 47.42) / 0.6)
        shead((ST[0], ST[1], z), (0, 0.05 * math.sin(t * 8) * (1 - u), hr))
        if n == 41:
            My["root"].location = (0, -500, -50); pose(g, arms=(150 - 12 * u, 150 - 12 * u), head=(-14, 0)); expr(g, "neutral" if t < 48.4 else "happy")
            cam((ST[0] - 1.6, -1.8, 2.7), (ST[0] - 0.45, 4.1, 2.9), 23, t, t0, 0.06)
        else:
            pose(g, arms=(5, 5), arms_out=(150, 20), head=(0, -10)); expr(g, "grin")
            place(My, ST[0] + 1.45, 2.9, 0, face=(ST[0] + 1, -3, 1)); shocked(My, 30)
            if t < 49.62: cam((ST[0] + 0.3, -2.4, 2.1), (ST[0] + 0.1, 4.2, 2.35), 23, t, t0, 0.1)
            else: cam((ST[0] - 1.5, 7.0, 3.5), (ST[0] - 0.1, 4.3, 3.25), 24, t, 49.62, 0.1)   # from behind: the face is on the wrong side

def _cookie(t, n, t0):
    K = KIT; w = W; g = CH["g0"]; Mo, Mb = CH["mom"], CH["mom2"]; jr = PROPS["Jar"]; ld = PROPS["Jar_lid"]
    jr.location = (K - 0.15, 0.62, 0.775); jr.scale = (1.15,) * 3; op = sm((t - 51.1) / 0.4)
    ld.location = (0.42 * op, -0.1 * op, 0.33 + 0.12 * math.sin(math.pi * op) - 0.33 * op); ld.rotation_euler = (0, 0.5 * math.sin(math.pi * op), 0)
    place(g, K - 0.2, 1.42, 0.12, face=(K - 0.1, -3, 1))
    if n == 43:
        pose(g, arms=(70, 70), arms_out=(-22 + 26 * op, -10), head=(14, 0)); expr(g, "happy" if t < 51.6 else "neutral")
        cam((K + 0.15, -2.1, 1.6), (K - 0.1, 1.2, 1.12), 26, t, t0, 0.12)
    elif n == 44:
        pose(g, arms_out=(10, 10), head=(20, 0)); expr(g, "shock"); cam((K - 0.12, -0.22, 1.95), (K - 0.13, 0.68, 1.05), 28, t, t0, 0.1)
    elif n == 45:
        jr.location = (0, -500, -60); pose(g, arms_out=(34, 34), head=(0, -14)); expr(g, "worried"); cam_head(g, 1.5, -6, 28, t, t0, 0.1, 0.05, -0.1)
    elif n in (46, 47):
        place(Mo, K + 1.5, 1.1, 0, face=(K + 1.2, -3, 1)); wp = cl((t - w["wiped"]) / 0.15) * (1 - sm((t - 54.4) / 0.22)); s = math.sin(t * 20)
        pose(Mo, arms=(6, 8 + 86 * wp), arms_out=(5, 5 * (1 - wp)), head=(0, 4 * s * wp)); Mo["arms"][1].rotation_euler[2] = (0.72 + 0.16 * s) * wp; expr(Mo, "smile" if n == 47 or t > 54.6 else "neutral")
        if t > 54.2:
            for k in (1, 2, 5): bpy.data.objects[f"Mom_crumb{k}"].hide_render = True
        if n == 47: pose(Mo, arms=(40, 40), arms_out=(45, 45), head=(0, 8 * math.sin(t * 8))); expr(Mo, "grin")
        if n == 46: cam_head(Mo, 1.95, 6, 27, t, t0, 0.14, 0.0, -0.1)
        else: cam_head(Mo, 2.1, -6, 27, t, t0, 0.1, 0.0, -0.12)
    elif n == 48:
        jr.location = (0, -500, -60); pose(g, arms_out=(40, 40), head=(-4, 0)); expr(g, "shock"); cam_head(g, 1.35, 4, 28, t, t0, 0.14, 0.03, -0.1)
    else:
        ts = w["pop6"]; place(g, K - 1.3, 0.75, 0, face=(K - 0.9, -3, 1)); pose(g, arms_out=(48, 48), head=(-6, 0)); expr(g, "shock")
        place(Mo, K - 0.15, 1.75, 0, face=(K, -3, 1)); place(Mb, K + 1.05, 1.75, 0, face=(K + 0.8, -3, 1)); appear(Mb, t, ts); burst(0, K + 1.05, 1.5, 1.2, t, ts, 1.2)
        pose(Mo, arms_out=(34, 34), head=(0, 18)); expr(Mo, "shock"); pose(Mb, arms_out=(150 + 12 * math.sin(t * 13), 10), head=(0, -4)); expr(Mb, "grin")
        for k in (1, 2, 5): bpy.data.objects[f"Mom_crumb{k}"].hide_render = True
        jr.location = (K + 0.55, 0.55, 0.775)
        cam((K + 0.05, -2.75, 1.65), (K - 0.08, 1.5, 1.25), 23, t, t0, 0.06)
