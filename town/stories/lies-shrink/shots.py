# "In This Town: Lies Make You Shrink" - scene build + per-frame state, timed to voice/words.json (Adam, 1.35x).
# Run inside Blender (via town/tools/bl.py): build() once, then state(f) before each frame render.
import sys, math, importlib
sys.path.insert(0, r"D:/clawde-factory/town/engine")
importlib.invalidate_caches()  # Python caches directory listings: new engine files are invisible without this
import blocky as B, sets as S
importlib.reload(B); importlib.reload(S)
import bpy
from mathutils import Vector

FPS = 30
END = 57.0
TOTAL = int(END * FPS)

# word cues (s)
W = dict(rule=0.58, nobody=2.88, ever=3.92, except_=4.36, leo=4.58, monday=5.48, brushed=6.86, shrank1=7.78, tuesday=8.58,
         dog=9.98, shrank2=11.32, nodog=12.18, wednesday=13.66, backflip=15.98, two=16.52, friday=17.78, soda=19.16,
         shoes=19.86, bed=21.0, cat=22.86, saturday=24.58, signed=26.8, flip2=27.62, town=28.24, spotlight=29.52,
         nobody2=30.97, ava=32.24, top=33.44, truth=35.4, deep=37.24, cant=37.98, teeth=39.78, dog2=41.06, gasped=42.16,
         grow=44.02, taller=46.1, normal=48.12, standing=48.71, mom=50.26, smiled=50.52, lesson=52.5, yes=53.23, shrank3=54.66)

def sm(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)

# ---------------- Leo's size (relative to a normal kid) ----------------
def leo_size(t):
    s = 1.0
    for tw, to in ((W["shrank1"], 0.94), (W["shrank2"], 0.88), (W["two"], 0.78)):
        if t >= tw - 0.05: s = to
    if t >= W["friday"] - 0.1: s = 0.07
    if t >= W["grow"] - 0.3: s = 0.07 + (1.0 - 0.07) * sm((t - (W["grow"] - 0.3)) / (W["normal"] - W["grow"] + 0.3))
    if t >= W["shrank3"] - 0.05: s = 0.94
    return s

def pop(t, tw, d=0.25):
    """a quick squash 'pop' right after a shrink moment (0..1..0)"""
    u = (t - tw) / d
    return math.sin(math.pi * u) if 0 <= u <= 1 else 0.0

# ---------------- build ----------------
CH = {}
def build():
    B.wipe()
    sc = bpy.context.scene
    st = B.col("Set")
    # street (x ~ 0)
    B.ground(st)
    for i, x in enumerate(range(-30, 31, 10)):
        B.house(st, x, 23, 7, 6, 4.2 + (i % 3) * 0.8, ["#f2d27a", "#9fc6e8", "#f4a3a3", "#c7e3a6", "#f4f1ea", "#e8b98a", "#b9a6e0"][i % 7], ["#a8453a", "#4a5a7a", "#6a4a3a"][i % 3], face=-1)
        B.tree(st, x + 5, 19.5, 0.9)
    for i, x in enumerate(range(-25, 26, 10)):
        B.house(st, x, 1, 7, 6, 4.6, ["#e8b98a", "#c7e3a6", "#9fc6e8", "#f2d27a", "#f4a3a3", "#f4f1ea"][i % 6], ["#4a5a7a", "#a8453a"][i % 2], face=1)
    S.bathroom(200); S.classroom(300); S.schoolyard(400); S.bedroom(500); S.auditorium(600)
    S.cat("Cat", 500.95, -0.3, rot=math.radians(200), s=1.0)
    B.world_sky(); B.sun(az=200, el=50, strength=3.2); B.render_setup(1080, 1920, 8)
    # cast
    CH["leo"] = B.character("Leo", shirt="#e2453c", pants="#2f4f8a", skin="#f3c9a3", hair="#3a2a20", hair_style="fringe", top="hoodie", kid=True)
    CH["ava"] = B.character("Ava", shirt="#f2cf4a", pants="#5d3a7a", skin="#b9805a", hair="#2a201a", hair_style="bun", top="jacket", accent="#e08ab0", kid=True)
    CH["mom"] = B.character("Mom", shirt="#7b5ac9", pants="#3b3f52", skin="#f3c9a3", hair="#8a5a3c", hair_style="long", top="dress")
    CH["teacher"] = B.character("Teacher", shirt="#3f8a8a", pants="#3d3d44", skin="#e0a77f", hair="#7a7a7a", hair_style="hat", top="sweater", accent="#f2cf4a")
    folks = [("#c25a3a", "#3b3f52", "#ffd9b8", "#d9a441", "long", "tee"), ("#5d9a5a", "#4a4d55", "#8a5a3c", "#1d1a22", "curly", "tee"),
             ("#3f6fb5", "#6b4a2a", "#e0a77f", "#3a2a20", "cap", "hoodie"), ("#e08ab0", "#3b5b9a", "#f3c9a3", "#c9a441", "bun", "jacket"),
             ("#f08a2c", "#2f4f8a", "#b9805a", "#1d1a22", "spiky", "tee"), ("#8a5a3c", "#3d3d44", "#ffd9b8", "#7a4a2a", "fringe", "sweater"),
             ("#e8c45a", "#5d3a7a", "#8a5a3c", "#2a201a", "long", "dress"), ("#4a9a8a", "#2a2d33", "#f3c9a3", "#5a3b2a", "fringe", "jacket")]
    for i in range(16):
        sh, pa, sk, ha, hs, tp = folks[i % 8]
        CH[f"f{i}"] = B.character(f"Folk{i}", shirt=sh, pants=pa, skin=sk, hair=ha, hair_style=hs, top=tp, kid=(i % 3 == 0),
                                  accent=["#f4f1ea", "#f2cf4a", "#e2453c", "#3f9fd5"][i % 4])
    CH["brush"] = S.toothbrush("Brush")
    return {"objects": len(bpy.data.objects)}

# ---------------- poses ----------------
def place(ch, x, y, z=0.0, face=None, s=1.0, kid=False):
    r = ch["root"]
    r.location = (x, y, z)
    base = 0.78 if ch["name"] in ("Leo", "Ava") or ch["name"].startswith("Folk") and int(ch["name"][4:]) % 3 == 0 else 1.0
    r.scale = (base * s,) * 3
    ch["target"] = face
    if face is not None:
        d = Vector(face) - Vector((x, y, z))
        r.rotation_euler = (0, 0, math.atan2(d.x, -d.y) if d.length > 1e-6 else 0)

def cheat_to_camera(k=0.65):
    """cartoon staging: everyone on screen turns most of the way toward the lens (k = share of the turn)"""
    cp = bpy.context.scene.camera.location
    for ch in CH.values():
        if not isinstance(ch, dict) or ch["root"].location.z < -10 or ch.get("target") is None or ch.get("seated"):
            continue
        r = ch["root"]
        dc = cp - r.location
        ac = math.atan2(dc.x, -dc.y)
        at = r.rotation_euler[2]
        dd = (at - ac + math.pi) % (2 * math.pi) - math.pi
        r.rotation_euler[2] = ac + dd * (1 - k)
        ch["neck"].rotation_euler[2] += dd * (1 - k) * -0.4

def hide_all():
    for k, ch in CH.items():
        if isinstance(ch, dict):
            ch["root"].location = (0, -500, -50); ch["seated"] = False; ch["target"] = None

def talk(ch, t, amt=1.0, seed=0):
    a = math.sin(t * 7 + seed) * 12 * amt
    B.pose(ch, arms=(8 + a, -4 - a * 0.6), head=(math.sin(t * 5.3 + seed) * 4 * amt, math.sin(t * 2.1 + seed) * 6 * amt), arms_out=(8, 8))

def idle(ch, t, seed=0):
    B.pose(ch, arms=(math.sin(t * 1.6 + seed) * 3, -math.sin(t * 1.6 + seed) * 3), head=(0, math.sin(t * 0.9 + seed) * 4), arms_out=(4, 4))

def walk(ch, t, speed=1.0, seed=0):
    p = math.sin(t * 8 * speed + seed)
    B.pose(ch, arms=(-28 * p, 28 * p), legs=(28 * p, -28 * p), head=(0, 0))

def sit(ch):
    for o in ch["legs"]:
        o.rotation_euler = (math.radians(-80), 0, 0)
    for o in ch["arms"]:
        o.rotation_euler = (math.radians(-30), 0, 0)

# ---------------- camera ----------------
def cam(pos, look, lens, t, t0, push=0.04):
    k = 1 - push * sm((t - t0) / 3.0)
    p, l = Vector(pos), Vector(look)
    B.camera(tuple(l + (p - l) * k), tuple(l), lens)

# ---------------- shots ----------------
SHOTS = [0.0, 2.7, 4.3, 5.3, 7.6, 8.4, 11.15, 12.1, 13.4, 16.45, 17.55, 19.6, 20.8, 22.5, 24.1, 26.1, 28.1, 29.3, 30.9,
         32.2, 34.7, 36.7, 41.7, 43.0, 46.7, 50.0, 53.1, 54.4]

def shot_of(t):
    i = 0
    while i + 1 < len(SHOTS) and t >= SHOTS[i + 1]: i += 1
    return i + 1, SHOTS[i]

def state(f):
    _state(f)
    cheat_to_camera()
    beam = bpy.data.objects.get("aud_beam")
    if beam: beam.hide_render = bpy.data.objects["aud_spot"].data.energy < 1 or shot_of(f / FPS)[0] not in (18, 25)  # the haze cone only on the wide shots

def _state(f):
    t = f / FPS
    n, t0 = shot_of(t)
    hide_all()
    L, A, M, T = CH["leo"], CH["ava"], CH["mom"], CH["teacher"]
    spot = bpy.data.objects["aud_spot"].data
    spot.energy = 0
    ls = leo_size(t)
    for c in CH.values():
        if isinstance(c, dict):
            B.set_expr(c, "smile"); B.pose(c)
    if n == 1:  # town street: neighbours chatting; the rule
        for i, (x, y) in enumerate(((-2.2, 7.6), (-1.0, 7.9), (1.4, 7.5), (2.6, 7.9))):
            place(CH[f"f{i + 1}"], x, y, 0.1, face=(0, 0, 0)); talk(CH[f"f{i + 1}"], t, 0.7, i)
        cam((0, 1.8, 2.1), (0.2, 7.8, 1.3), 24, t, t0, 0.05)
    elif n == 2:  # one neighbour fibs and pops smaller; the others stare
        f1, f2 = CH["f2"], CH["f4"]
        shrink = 1.0 - 0.08 * sm((t - 3.0) / 0.2)
        place(f1, -0.5, 7.8, 0.1, face=(0, 4, 1.4), s=shrink * (1 + 0.08 * pop(t, 3.0)))
        talk(f1, t, 1.0); B.set_expr(f1, "shock" if t > 3.05 else "grin")
        place(f2, 0.6, 7.6, 0.1, face=(0, 4, 1.4)); B.set_expr(f2, "shock" if t > 3.1 else "smile"); idle(f2, t)
        cam((0.1, 4.6, 1.5), (0.05, 7.7, 1.3), 30, t, t0)
    elif n == 3:  # except Leo
        place(L, 0.0, 9.0, 0.02, face=(0, 5, 1)); B.set_expr(L, "grin")
        B.pose(L, arms=(10, -10), arms_out=(15, 60), head=(0, -8))
        cam((0.05, 6.8, 1.2), (0.0, 9.0, 1.05), 34, t, t0, 0.06)
    elif n in (4, 5):  # Monday: bathroom, "I brushed my teeth"; shrink
        place(M, 199.2, 1.2, 0, face=(200.5, 1.4, 1)); place(L, 200.5, 1.4, 0, face=(199.2, 1.2, 1), s=ls * (1 + 0.1 * pop(t, W["shrank1"])))
        B.set_expr(M, "neutral" if n == 4 else "shock"); B.set_expr(L, "grin" if n == 4 else "worried")
        talk(L, t, 1.0 if n == 4 else 0.2); idle(M, t, 2)
        br = CH["brush"]; br.location = (200.85, 1.1, 0.95 * ls + 0.05); br.rotation_euler = (0.3, 0, 0.2)
        if n == 4: cam((200.0, -1.6, 1.45), (199.85, 1.4, 1.15), 26, t, t0)
        else: cam((200.55, 0.05, 1.05), (200.5, 1.4, 0.95), 30, t, t0, 0.08)
    elif n in (6, 7, 8):  # Tuesday: classroom; shrink; "doesn't have a dog"
        place(T, 297.7, 2.4, 0, face=(299.4, 1.2, 1)); place(L, 299.4, 1.2, 0, face=(297.7, 2.4, 1), s=ls * (1 + 0.1 * pop(t, W["shrank2"])))
        B.set_expr(T, "neutral" if n == 6 else "angry" if n == 7 else "worried")
        B.set_expr(L, "grin" if n == 6 else "worried" if n == 7 else "neutral")
        talk(L, t, 1.0 if n == 6 else 0.3); idle(T, t, 1)
        if n == 8: B.pose(L, arms=(0, 0), arms_out=(55, 55), head=(0, 0))  # shrug
        for i, (x, y) in enumerate(((300.6, 2.6), (301.9, 2.2))):  # two classmates at the back, out of the lens's way
            place(CH[f"f{i + 5}"], x, y, 0, face=(299.4, 1.2, 1)); idle(CH[f"f{i + 5}"], t, i); B.set_expr(CH[f"f{i + 5}"], "shock" if n == 7 else "smile")
        if n == 6: cam((299.2, -2.0, 1.6), (298.6, 1.8, 1.2), 24, t, t0)
        elif n == 7: cam((299.45, -0.15, 1.0), (299.4, 1.2, 0.92), 30, t, t0, 0.08)
        else: cam((299.4, -0.6, 1.0), (299.4, 1.2, 0.85), 28, t, t0)
    elif n in (9, 10):  # Wednesday: schoolyard, Ava; "two inches, gone"
        place(A, 399.4, 3.0, 0, face=(400.4, 3.0, 1)); place(L, 400.4, 3.0, 0, face=(399.4, 3.0, 1), s=ls * (1 + 0.12 * pop(t, W["two"])))
        B.set_expr(A, "smile" if t < W["backflip"] else "shock" if n == 10 else "happy")
        B.set_expr(L, "grin" if n == 9 else "shock"); talk(L, t, 1.0 if n == 9 else 0.1); idle(A, t, 3)
        if n == 9: B.pose(L, arms=(0, 0), arms_out=(160, 20))
        cam((399.9, 0.3, 1.3), (399.9, 3.0, 1.0), 28, t, t0) if n == 9 else cam((400.4, 1.5, 0.85), (400.4, 3.0, 0.72), 30, t, t0, 0.1)
    elif n == 11:  # Friday: the size of a soda can
        place(L, 500.66, -0.6, 0, face=(500.66, -1.2, 0), s=ls); B.set_expr(L, "worried"); idle(L, t)
        cam((500.73, -1.05, 0.075), (500.73, -0.6, 0.065), 30, t, t0, 0.06)
    elif n == 12:  # shoes were boats
        place(L, 501.46, -0.7, 0, face=(501.5, -1.2, 0), s=ls); B.set_expr(L, "shock"); idle(L, t)
        cam((501.5, -1.15, 0.09), (501.55, -0.5, 0.06), 30, t, t0)
    elif n == 13:  # bed was a football field
        place(L, 498.2, 0.9, 0.75, face=(498.2, 0.0, 0.8), s=ls); B.set_expr(L, "worried"); walk(L, t, 1.3)
        L["root"].location.y = 0.9 - 0.05 * (t - t0)
        cam((498.2, 0.55, 0.85), (498.2, 1.6, 0.8), 18, t, t0)
    elif n == 14:  # the cat looks like a lion
        place(L, 500.7, -0.72, 0, face=(500.95, -0.3, 0.2), s=ls); B.set_expr(L, "shock"); B.pose(L, arms=(0, 0), arms_out=(40, 40))
        cam((500.6, -1.0, 0.045), (500.92, -0.32, 0.26), 22, t, t0, 0.05)
    elif n == 15:  # Saturday: the talent show (school front, people heading in)
        for i in range(6):
            x = 396 + i * 1.5; place(CH[f"f{i}"], x, 3.0 + (i % 2) * 0.8 + 0.6 * (t - t0), 0, face=(x, 8, 1)); walk(CH[f"f{i}"], t, 1.0, i)
        cam((400.0, -5.0, 2.2), (400.0, 6.0, 3.2), 24, t, t0)
    elif n == 16:  # Leo signed up to do a backflip (tiny, backstage, nervous)
        place(L, 602.6, 4.4, 1.0, face=(602.4, 3.7, 1.05), s=ls); B.set_expr(L, "worried"); idle(L, t)
        cam((602.45, 3.85, 1.07), (602.6, 4.4, 1.06), 26, t, t0, 0.06)
    elif n in (17, 18, 19):  # the whole town watching; spotlight; nobody can see him
        seat(t, "smile" if n == 17 else "neutral" if n == 18 else "worried")
        spot.energy = 6000 * sm((t - (W["spotlight"] - 0.2)) / 0.3) if n >= 18 else 0
        place(L, 600.0, 4.0, 1.0, face=(600, -4, 1), s=ls); B.set_expr(L, "worried")
        if n == 17: cam((600.0, 3.2, 2.3), (600.0, -3.0, 0.9), 24, t, t0)
        elif n == 18: cam((600.0, -5.0, 1.8), (600.0, 4.2, 1.5), 26, t, t0, 0.06)
        else: cam((600.3, 1.6, 1.3), (600.0, -2.5, 0.95), 28, t, t0)
    elif n in (20, 21):  # Ava lifts Leo onto the mic: "just tell the truth"
        spot.energy = 6000; seat(t, "worried")
        place(A, 600.7, 3.8, 1.0, face=(600.0, 4.2, 2.0)); B.set_expr(A, "smile")
        u = sm((t - (W["ava"] + 0.2)) / 1.3)
        lp = Vector((600.45, 3.6, 1.0)).lerp(Vector((600.0, 4.2, 2.65)), u)
        place(L, lp.x, lp.y, lp.z, face=(600.0, 1.0, 2.0), s=ls); B.set_expr(L, "worried")
        B.pose(A, arms=(60 * (1 - u) + 40, 60 * (1 - u) + 40)); A["neck"].rotation_euler[0] = math.radians(-15)
        if n == 20: cam((600.25, 1.3, 2.0), (600.2, 4.0, 1.75), 26, t, t0)
        else: cam((600.7, 2.4, 2.05), (600.6, 3.8, 1.95), 30, t, t0, 0.06); B.set_expr(A, "happy"); talk(A, t, 0.3)
    elif n in (22, 23):  # the confession on top of the mic; the crowd gasps
        spot.energy = 6000
        place(L, 600.0, 4.2, 2.65, face=(600.0, 1.0, 2.0), s=ls); B.set_expr(L, "sad" if t < W["cant"] else "worried"); talk(L, t, 0.6)
        if n == 22: cam((600.0, 3.86, 2.705), (600.0, 4.2, 2.705), 32, t, t0, 0.05)
        else: seat(t, "shock"); cam((600.2, 1.8, 1.3), (600.0, -2.5, 0.95), 26, t, t0, 0.07)
    elif n in (24, 25):  # Leo grows back; back to normal in front of the town
        spot.energy = 6000; seat(t, "shock" if n == 24 else "happy")
        place(L, 600.6, 3.9, 1.0, face=(600.4, 0.5, 2.0), s=ls); B.set_expr(L, "worried" if n == 24 else "smile"); talk(L, t, 0.8)
        if n == 24: cam((600.5, 0.6, 1.9), (600.5, 4.0, 1.7), 26, t, t0, 0.03)
        else: cam((600.0, -9.0, 3.2), (600.2, 4.0, 1.8), 26, t, t0, 0.05)
    elif n == 26:  # mom smiles: "so, did you learn your lesson?"
        spot.energy = 6000
        place(M, 601.6, 1.6, 0, face=(600.6, 3.9, 2)); B.set_expr(M, "smile"); talk(M, t, 0.5 if t > 51.4 else 0.0, 1)
        place(L, 600.6, 3.9, 1.0, face=(601.6, 1.6, 1.5), s=ls)
        cam((601.6, 0.0, 1.55), (601.6, 1.6, 1.5), 30, t, t0, 0.05)
    elif n in (27, 28):  # "Yes." ... and he shrank one inch
        spot.energy = 6000
        place(L, 600.6, 3.9, 1.0, face=(600.6, 2.5, 2.2), s=ls * (1 + 0.12 * pop(t, W["shrank3"])))
        B.set_expr(L, "grin" if n == 27 else "shock"); talk(L, t, 0.4 if n == 27 else 0.0)
        place(M, 601.6, 1.6, 0, face=(600.6, 3.9, 2)); B.set_expr(M, "smile" if n == 27 else "angry")
        if n == 27: cam((600.6, 2.5, 2.25), (600.6, 3.9, 2.15), 32, t, t0, 0.05)
        else: cam((600.7, 1.4, 2.0), (600.6, 3.9, 1.7), 28, t, t0, 0.1)

def seat(t, expr):
    """the audience: 16 townsfolk in the front rows, sitting, facing the stage"""
    for i in range(16):
        r, k = divmod(i, 8)
        x, y = 594.4 + k * 1.4 + (r % 2) * 0.7, -1.0 - r * 1.3
        ch = CH[f"f{i}"]
        place(ch, x, y, 0.33, face=(600, 4.2, 1.5)); sit(ch); ch["seated"] = True
        B.set_expr(ch, expr)
        ch["neck"].rotation_euler[0] = math.radians(-8)
