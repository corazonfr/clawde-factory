# "In This Town" engine: our own blocky toy cast and town kit for Blender (EEVEE), built from code.
# Characters: soft-bevel block parts (head, hair cap, torso, arms, legs) parented to a root empty, with pivots at the
# shoulders and hips so poses are just rotations. Faces are painted textures (our own simple style: oval eyes with a
# glint, brows, mouth shapes), swapped per expression. Nothing here copies another game's avatar or assets.
import bpy, bmesh, math, os
from mathutils import Vector

OUT_TEX = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tex")
os.makedirs(OUT_TEX, exist_ok=True)

# ---------------- helpers ----------------
def col(name):
    c = bpy.data.collections.get(name)
    if not c:
        c = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(c)
    return c

def mat(name, rgb, rough=0.45, emit=0.0, spec=0.45):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*srgb(rgb), 1)
    b.inputs["Roughness"].default_value = rough
    if "Specular IOR Level" in b.inputs:
        b.inputs["Specular IOR Level"].default_value = spec
    if emit:
        b.inputs["Emission Color"].default_value = (*srgb(rgb), 1)
        b.inputs["Emission Strength"].default_value = emit
    return m

def srgb(h):
    if isinstance(h, str):
        h = h.lstrip("#")
        v = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    else:
        v = list(h)
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in v)

def block(name, size, loc=(0, 0, 0), bevel=0.08, m=None, parent=None, coll=None, segs=3):
    """a soft-bevelled box, size (x, y, z) in metres, origin at its centre"""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
    if bevel > 0:
        bmesh.ops.bevel(bm, geom=bm.verts[:] + bm.edges[:], offset=min(bevel, min(size) * 0.45), segments=segs, affect="EDGES", profile=0.5)
    bm.to_mesh(me); bm.free()
    for p in me.polygons:
        p.use_smooth = True
    o = bpy.data.objects.new(name, me)
    (coll or bpy.context.scene.collection).objects.link(o)
    o.location = loc
    if m:
        o.data.materials.append(m)
    if parent:
        o.parent = parent
    return o

def empty(name, loc=(0, 0, 0), parent=None, coll=None):
    o = bpy.data.objects.new(name, None)
    (coll or bpy.context.scene.collection).objects.link(o)
    o.location = loc
    o.empty_display_size = 0.2
    if parent:
        o.parent = parent
    return o

# ---------------- faces (painted with pure Python into an image) ----------------
EXPRS = ["smile", "grin", "shock", "worried", "angry", "happy", "neutral", "sad"]

def face_image(expr, skin):
    """512x512 face texture for the head's front: skin background, eyes, brows, mouth"""
    key = f"face_{expr}_{skin}"
    img = bpy.data.images.get(key)
    if img:
        return img
    W = 256
    px = [0.0] * (W * W * 4)
    sk = (0.0, 0.0, 0.0)  # transparent background: only the features are drawn onto the head

    def disc(cx, cy, rx, ry, c, a0=None):
        for y in range(max(0, int(cy - ry - 1)), min(W, int(cy + ry + 2))):
            for x in range(max(0, int(cx - rx - 1)), min(W, int(cx + rx + 2))):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1:
                    j = (y * W + x) * 4
                    px[j:j + 4] = [*c[:3], 1.0] if c is not None else [0.0, 0.0, 0.0, 0.0]

    def line(x0, y0, x1, y1, w, c):
        n = int(max(abs(x1 - x0), abs(y1 - y0)) * 2) + 1
        for k in range(n + 1):
            t = k / n
            disc(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, w, w, c)

    def arc(cx, cy, rx, ry, a0, a1, w, c):
        n = 40
        pts = [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * k / n)), cy + ry * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]
        for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
            line(xa, ya, xb, yb, w, c)

    hexv = lambda h: [int(h.lstrip("#")[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    ink = hexv("#1d1a22")
    white = [1.0, 1.0, 1.0]
    mouthc = hexv("#7a2a3a")
    # image y runs up (Blender), so the eyes sit above the middle
    ey = 152
    for sx in (-1, 1):
        cx = 128 + sx * 52
        if expr == "happy" or (expr == "wink" and sx == 1):
            arc(cx, ey - 4, 20, 15, 20, 160, 7, ink)
        elif expr in ("yawn", "sleep"):   # eyes squeezed / gently shut
            arc(cx, ey + 6, 20, 13, 200, 340, 7, ink)
        elif expr in ("shock",):
            disc(cx, ey, 24, 29, white); disc(cx, ey, 13, 16, ink); disc(cx - 4, ey + 6, 4, 4, white)
        else:
            disc(cx, ey, 17, 25, ink); disc(cx - 5, ey + 9, 6, 7, white)
        # brows
        if expr == "angry":
            line(cx - 22 * sx, ey + 32, cx + 18 * sx, ey + 46, 7, ink)  # inner ends down
        elif expr in ("worried", "sad"):
            line(cx - 20 * sx, ey + 48, cx + 18 * sx, ey + 34, 7, ink)  # inner ends up
        elif expr == "shock":
            arc(cx, ey + 44, 20, 10, 20, 160, 7, ink)
        else:
            line(cx - 19, ey + 40, cx + 19, ey + 42, 7, ink)
    my = 72
    if expr == "yawn":
        disc(128, my + 2, 34, 42, ink); disc(128, my + 1, 27, 35, mouthc); disc(128, my - 18, 19, 13, hexv("#e8808c"))
    elif expr == "sleep":
        disc(128, my + 4, 11, 12, ink); disc(128, my + 4, 6, 7, mouthc)
    elif expr in ("smile", "happy", "wink"):
        arc(128, my + 18, 42, 28, 200, 340, 8, ink)
    elif expr == "grin":
        disc(128, my, 44, 26, mouthc)
        for x in range(82, 175):
            for y in range(my, my + 27):
                j = (y * W + x) * 4
                px[j:j + 4] = [0.0, 0.0, 0.0, 0.0]
        disc(128, my + 7, 38, 8, white)
        arc(128, my + 2, 45, 27, 180, 360, 6, ink)
    elif expr == "shock":
        disc(128, my, 20, 27, mouthc); arc(128, my, 21, 28, 0, 360, 6, ink)
    elif expr == "worried":
        for k in range(8):
            x0 = 90 + k * 10
            line(x0, my + (6 if k % 2 else -6), x0 + 10, my + (-6 if k % 2 else 6), 5, ink)
    elif expr == "sad":
        arc(128, my - 16, 36, 22, 20, 160, 8, ink)
    elif expr == "angry":
        line(98, my - 2, 158, my - 2, 8, ink)
    else:
        line(104, my, 152, my, 7, ink)
    img = bpy.data.images.new(key, W, W, alpha=True)
    img.pixels = px
    img.pack()
    return img

def face_mat(expr, skin):
    key = f"faceM_{expr}_{skin}"
    m = bpy.data.materials.get(key)
    if m:
        return m
    m = bpy.data.materials.new(key)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image = face_image(expr, skin)
    t.interpolation = "Smart"
    nt.links.new(t.outputs["Color"], b.inputs["Base Color"])
    nt.links.new(t.outputs["Alpha"], b.inputs["Alpha"])
    b.inputs["Roughness"].default_value = 0.6
    if hasattr(m, "surface_render_method"):
        m.surface_render_method = "DITHERED"
    if hasattr(m, "blend_method"):
        m.blend_method = "CLIP"
    return m

# ---------------- characters ----------------
SKINS = ["#f3c9a3", "#e0a77f", "#b9805a", "#8a5a3c", "#ffd9b8"]

OUTLINE = None
def outline_mat():
    global OUTLINE
    m = bpy.data.materials.get("Outline")
    if not m:
        m = bpy.data.materials.new("Outline")
        m.use_nodes = True
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = (0.012, 0.01, 0.016, 1)
        b.inputs["Roughness"].default_value = 1.0
        if "Specular IOR Level" in b.inputs:
            b.inputs["Specular IOR Level"].default_value = 0.0
        m.use_backface_culling = True
        if hasattr(m, "use_backface_culling_shadow"):
            m.use_backface_culling_shadow = True
    return m

def outline(o, th=0.014):
    """inverted-hull cartoon outline: a solidified, flipped shell drawn only from behind (backface culling)"""
    om = outline_mat()
    if om.name not in [s.name for s in o.data.materials if s]:
        o.data.materials.append(om)
    md = o.modifiers.new("Outline", "SOLIDIFY")
    md.thickness = th; md.offset = 1.0; md.use_flip_normals = True; md.use_rim = False
    md.material_offset = len(o.data.materials) - 1
    md.material_offset_rim = len(o.data.materials) - 1
    return o

def shade(h, k):
    h = h.lstrip("#"); v = [int(h[i:i + 2], 16) for i in (0, 2, 4)]
    return "#" + "".join(f"{max(0, min(255, int(c * k))):02x}" for c in v)

def character(name, shirt="#e2453c", pants="#2f4f8a", skin="#f3c9a3", hair="#3a2a20", hair_style="fringe", shoes="#f4f4f4",
              sole="#3f6fb5", top="tee", accent=None, scale=1.0, kid=False, coll=None, line=True):
    """our blocky toy figure v2, ~1.92 m (kids x0.78). top: tee | hoodie | jacket | sweater | dress.
    hair_style: fringe | spiky | long | bun | curly | cap | bald. Root at the feet; pivots at shoulders, hips, neck."""
    c = coll or col("Cast")
    root = empty(name, coll=c)
    s = scale * (0.78 if kid else 1.0)
    root.scale = (s, s, s)
    M = lambda k, v, r=0.5: mat(f"{k}_{v}", v, r)
    acc = accent or shade(shirt, 0.72)
    parts = []
    def P(o):
        parts.append(o); return o
    # legs + shoes (pivot at the hips, z 0.78)
    legs = []
    for side, x in (("L", 0.155), ("R", -0.155)):
        hip = empty(f"{name}_hip{side}", (x, 0, 0.78), parent=root, coll=c)
        if top == "dress":
            P(block(f"{name}_leg{side}", (0.2, 0.22, 0.6), (0, 0, -0.38), 0.05, M("skin", skin), hip, c))
        else:
            P(block(f"{name}_leg{side}", (0.3, 0.3, 0.64), (0, 0, -0.34), 0.05, M("pants", pants), hip, c))
        P(block(f"{name}_shoe{side}", (0.31, 0.38, 0.12), (0, -0.04, -0.7), 0.05, M("shoe", shoes), hip, c))
        P(block(f"{name}_sole{side}", (0.32, 0.39, 0.04), (0, -0.04, -0.76), 0.015, M("sole", sole), hip, c))
        legs.append(hip)
    # torso
    if top == "dress":
        P(block(f"{name}_torso", (0.6, 0.32, 0.5), (0, 0, 1.22), 0.07, M("shirt", shirt), root, c))
        P(block(f"{name}_skirt", (0.72, 0.42, 0.42), (0, 0, 0.84), 0.08, M("shirt", shirt), root, c))
        P(block(f"{name}_sash", (0.61, 0.33, 0.06), (0, 0, 0.99), 0.02, M("acc", acc), root, c))
    else:
        P(block(f"{name}_torso", (0.62, 0.32, 0.68), (0, 0, 1.12), 0.07, M("shirt", shirt), root, c))
        P(block(f"{name}_belt", (0.63, 0.33, 0.07), (0, 0, 0.8), 0.02, M("belt", shade(pants, 0.6)), root, c))
    # top details (geometry, so they read in any light)
    if top == "tee":
        P(block(f"{name}_collar", (0.3, 0.05, 0.06), (0, -0.165, 1.44), 0.02, M("acc", acc), root, c))
        P(block(f"{name}_print", (0.22, 0.02, 0.22), (0, -0.168, 1.16), 0.04, M("print", accent or "#f4f1ea"), root, c)).rotation_euler[1] = math.radians(45)
    elif top == "hoodie":
        P(block(f"{name}_hood", (0.5, 0.2, 0.22), (0, 0.17, 1.42), 0.08, M("shirt", shirt), root, c))
        P(block(f"{name}_pocket", (0.4, 0.04, 0.16), (0, -0.17, 0.95), 0.03, M("acc", acc), root, c))
        for x in (-0.07, 0.07):
            P(block(f"{name}_string{x}", (0.025, 0.02, 0.2), (x, -0.172, 1.32), 0.01, M("string", "#f4f1ea"), root, c))
    elif top == "jacket":
        P(block(f"{name}_inner", (0.2, 0.03, 0.66), (0, -0.162, 1.12), 0.02, M("inner", accent or "#f4f1ea"), root, c))
        P(block(f"{name}_zip", (0.025, 0.035, 0.66), (0.115, -0.17, 1.12), 0.01, M("zip", "#c9ccd2"), root, c))
        P(block(f"{name}_lapelL", (0.06, 0.03, 0.3), (-0.13, -0.165, 1.32), 0.02, M("acc", acc), root, c))
    elif top == "sweater":
        for k, z in enumerate((0.92, 1.1, 1.28)):
            P(block(f"{name}_stripe{k}", (0.63, 0.33, 0.06), (0, 0, z), 0.02, M("acc", accent or "#f4f1ea"), root, c))
    # arms (pivot at the shoulders), hands
    arms = []
    for side, x in (("L", 0.46), ("R", -0.46)):
        sh = empty(f"{name}_shoulder{side}", (x, 0, 1.42), parent=root, coll=c)
        sleeve = shirt if top != "dress" else skin
        P(block(f"{name}_arm{side}", (0.28, 0.28, 0.5), (0, 0, -0.22), 0.06, M("shirt" if top != "dress" else "skin", sleeve), sh, c))
        if top in ("tee", "dress"):
            P(block(f"{name}_forearm{side}", (0.26, 0.26, 0.2), (0, 0, -0.52), 0.06, M("skin", skin), sh, c))
        else:
            P(block(f"{name}_cuff{side}", (0.29, 0.29, 0.06), (0, 0, -0.47), 0.02, M("acc", acc), sh, c))
        P(block(f"{name}_hand{side}", (0.24, 0.26, 0.17), (0, 0, -0.66), 0.07, M("skin", skin), sh, c))
        arms.append(sh)
    # head: a rounded block on a short neck pivot
    neck = empty(f"{name}_neck", (0, 0, 1.47), parent=root, coll=c)
    P(block(f"{name}_head", (0.46, 0.42, 0.46), (0, 0, 0.24), 0.13, M("skin", skin), neck, c, segs=5))
    # face plane in front of the head (-y), big features
    fp = bpy.data.meshes.new(f"{name}_faceM")
    bm = bmesh.new()
    v = [bm.verts.new(p) for p in ((-0.2, -0.2118, 0.04), (0.2, -0.2118, 0.04), (0.2, -0.2118, 0.44), (-0.2, -0.2118, 0.44))]
    f = bm.faces.new(v)
    uv = bm.loops.layers.uv.new()
    for l, (a, bb) in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
        l[uv].uv = (1 - a, bb)
    bm.to_mesh(fp); bm.free()
    face = bpy.data.objects.new(f"{name}_face", fp)
    c.objects.link(face)
    face.parent = neck
    face.data.materials.append(face_mat("smile", skin))
    face.visible_shadow = False
    # hair
    hm = M("hair", hair, 0.6)
    H = lambda n, sz, loc, bev=0.05, rot=None: (lambda o: (setattr(o, "rotation_euler", rot) if rot else None, P(o))[1])(block(f"{name}_{n}", sz, loc, bev, hm, neck, c))
    if hair_style == "fringe":
        H("hairTop", (0.5, 0.46, 0.13), (0, 0.01, 0.5), 0.06)
        H("hairBack", (0.5, 0.14, 0.34), (0, 0.18, 0.36), 0.05)
        for k, x in enumerate((-0.15, 0.0, 0.15)):
            H(f"fringe{k}", (0.17, 0.08, 0.12), (x, -0.2, 0.43 - 0.02 * (k == 1)), 0.03, (0.2, 0, 0.15 * (1 - k)))
        for sx in (-1, 1):
            H(f"side{sx}", (0.05, 0.36, 0.2), (sx * 0.235, 0.03, 0.38), 0.02)
    elif hair_style == "spiky":
        H("hairTop", (0.48, 0.44, 0.1), (0, 0.01, 0.49), 0.04)
        for k, (x, y, a) in enumerate(((-0.14, -0.1, 0.4), (0.0, -0.12, 0.1), (0.14, -0.1, -0.4), (-0.12, 0.1, 0.3), (0.12, 0.1, -0.3), (0, 0.12, 0))):
            H(f"spike{k}", (0.12, 0.12, 0.2), (x, y, 0.58), 0.03, (math.radians(-20 if y < 0 else 20), math.radians(-a * 40), 0))
        H("hairBack", (0.48, 0.12, 0.3), (0, 0.18, 0.36), 0.04)
    elif hair_style == "long":
        H("hairTop", (0.52, 0.48, 0.14), (0, 0.01, 0.5), 0.06)
        H("fringe", (0.46, 0.08, 0.12), (0, -0.2, 0.43), 0.04)
        H("hairBack", (0.52, 0.16, 0.62), (0, 0.17, 0.22), 0.06)
        for sx in (-1, 1):
            H(f"side{sx}", (0.08, 0.38, 0.56), (sx * 0.25, 0.03, 0.24), 0.04)
    elif hair_style == "bun":
        H("hairTop", (0.5, 0.46, 0.13), (0, 0.01, 0.5), 0.06)
        H("hairBack", (0.5, 0.14, 0.3), (0, 0.18, 0.37), 0.05)
        H("bun", (0.22, 0.22, 0.2), (0, 0.08, 0.62), 0.09)
        H("fringe", (0.44, 0.07, 0.09), (0, -0.2, 0.45), 0.03)
    elif hair_style == "curly":
        for k in range(9):
            a = k / 9 * 2 * math.pi
            H(f"curl{k}", (0.17, 0.17, 0.17), (0.19 * math.cos(a), 0.05 + 0.17 * math.sin(a), 0.5), 0.08)
        H("curlTop", (0.26, 0.26, 0.2), (0, 0.04, 0.58), 0.1)
    elif hair_style == "cap":
        capc = accent or "#e2453c"
        P(block(f"{name}_cap", (0.5, 0.46, 0.16), (0, 0.01, 0.52), 0.07, M("cap", capc), neck, c))
        P(block(f"{name}_brim", (0.44, 0.24, 0.035), (0, -0.3, 0.45), 0.015, M("cap", capc), neck, c))
        H("hairBack", (0.48, 0.12, 0.2), (0, 0.18, 0.37), 0.04)
    elif hair_style == "hat":
        P(block(f"{name}_hat", (0.5, 0.46, 0.18), (0, 0.0, 0.53), 0.06, hm, neck, c))
        P(block(f"{name}_brim", (0.66, 0.62, 0.035), (0, 0.0, 0.45), 0.015, hm, neck, c))
    if line:
        for o in parts:
            outline(o, 0.012 if kid else 0.014)
    for o in parts:
        o.visible_shadow = True
    return {"root": root, "neck": neck, "arms": arms, "legs": legs, "face": face, "skin": skin, "name": name}

def set_expr(ch, expr):
    ch["face"].data.materials[0] = face_mat(expr, ch["skin"])

def pose(ch, arms=(0, 0), legs=(0, 0), head=(0, 0), arms_out=(0, 0)):
    """angles in degrees: arms swing forward (+) / back, arms_out raises sideways, legs swing, head (nod, turn)"""
    for o, a, b in zip(ch["arms"], arms, arms_out):
        o.rotation_euler = (math.radians(-a), math.radians(b * (1 if o.name.endswith("L") else -1)), 0)
    for o, a in zip(ch["legs"], legs):
        o.rotation_euler = (math.radians(-a), 0, 0)
    ch["neck"].rotation_euler = (math.radians(head[0]), 0, math.radians(head[1]))

# ---------------- town kit ----------------
def ground(coll):
    g = block("Grass", (220, 220, 0.2), (0, 0, -0.1), 0, mat("grass", "#6cbf4f", 0.9), coll=coll)
    block("Road", (220, 8, 0.04), (0, 12, 0.0), 0, mat("road", "#55575f", 0.85), coll=coll)
    for y in (7.4, 16.6):
        block(f"Walk{y}", (220, 2.6, 0.12), (0, y, 0.04), 0.03, mat("walk", "#c9c4ba", 0.8), coll=coll)
    for x in range(-100, 101, 6):
        block(f"Dash{x}", (3, 0.25, 0.01), (x, 12, 0.025), 0, mat("dash", "#f2f0e6", 0.6), coll=coll)

def house(coll, x, y, w, d, h, wall, roof, face=-1):
    block(f"House{x}_{y}", (w, d, h), (x, y, h / 2), 0.06, mat(f"wall_{wall}", wall, 0.75), coll=coll)
    r = block(f"Roof{x}_{y}", (w + 0.6, d * 0.75, 0.5), (x, y, h + 0.25), 0.05, mat(f"roof_{roof}", roof, 0.7), coll=coll)
    r2 = block(f"RoofTop{x}_{y}", (w + 0.4, d * 0.45, 0.5), (x, y, h + 0.7), 0.05, mat(f"roof_{roof}", roof, 0.7), coll=coll)
    fy = y + face * (d / 2 + 0.02)
    block(f"Door{x}_{y}", (0.9, 0.08, 1.9), (x, fy, 0.95), 0.02, mat("door", "#7a4a2a", 0.6), coll=coll)
    for dx in (-w / 3, w / 3):
        block(f"Win{x}_{y}_{dx}", (1.0, 0.08, 1.0), (x + dx, fy, h * 0.55), 0.02, mat("window", "#a8d4f0", 0.15, spec=0.8), coll=coll)
        block(f"WinF{x}_{y}_{dx}", (1.12, 0.06, 1.12), (x + dx, fy - face * 0.01, h * 0.55), 0.02, mat("trim", "#f4f1ea", 0.6), coll=coll)

def tree(coll, x, y, s=1.0):
    block(f"Trunk{x}_{y}", (0.35 * s, 0.35 * s, 2.2 * s), (x, y, 1.1 * s), 0.05, mat("trunk", "#7a5234", 0.8), coll=coll)
    for dx, dy, dz, r in ((0, 0, 3.0, 1.5), (0.6, 0.3, 2.6, 1.1), (-0.6, -0.2, 2.7, 1.1)):
        block(f"Leaf{x}_{y}_{dx}", (r * s * 1.4, r * s * 1.4, r * s * 1.2), (x + dx * s, y + dy * s, dz * s), 0.35 * s, mat("leaf", "#3f9a3c", 0.8), coll=coll, segs=4)

def world_sky(top="#4a90e2", hor="#cfe8ff", strength=1.35):
    w = bpy.context.scene.world or bpy.data.worlds.new("World")
    bpy.context.scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    grad = nt.nodes.new("ShaderNodeTexGradient"); grad.gradient_type = "LINEAR"
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (*srgb(hor), 1)
    ramp.color_ramp.elements[1].color = (*srgb(top), 1)
    ramp.color_ramp.elements[1].position = 0.45
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])  # world Generated = view direction
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = 0.0; mr.inputs["From Max"].default_value = 0.55
    nt.links.new(sep.outputs["Z"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = strength
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

def sun(az=35, el=50, strength=4.0, angle=6):
    s = bpy.data.objects.get("Sun")
    if not s:
        d = bpy.data.lights.new("Sun", "SUN")
        s = bpy.data.objects.new("Sun", d)
        bpy.context.scene.collection.objects.link(s)
    s.data.energy = strength
    s.data.angle = math.radians(angle)
    s.data.color = srgb("#fff4e2")
    s.rotation_euler = (math.radians(90 - el), 0, math.radians(az))
    return s

def render_setup(w=1080, h=1920, samples=8):
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE"
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = w, h, 100
    e = sc.eevee
    for k, v in (("taa_render_samples", samples), ("use_raytracing", False), ("use_shadows", True), ("shadow_ray_count", 2), ("use_gtao", True)):
        if hasattr(e, k):
            try: setattr(e, k, v)
            except Exception: pass
    sc.view_settings.view_transform = "Standard"  # toy colours stay saturated (AgX greyed them)
    sc.view_settings.look = "None"
    sc.view_settings.exposure = -0.35
    sc.render.image_settings.file_format = "JPEG"
    sc.render.image_settings.quality = 92

def camera(loc, look, lens=28):
    c = bpy.data.objects.get("Cam")
    if not c:
        c = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
        bpy.context.scene.collection.objects.link(c)
    c.location = loc
    d = Vector(look) - Vector(loc)
    c.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    c.data.lens = lens
    c.data.sensor_fit = "VERTICAL"
    c.data.sensor_height = 36
    bpy.context.scene.camera = c
    return c

def wipe():
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    for c in list(bpy.data.collections):
        bpy.data.collections.remove(c)
    for block_ in (bpy.data.meshes, bpy.data.materials, bpy.data.lights, bpy.data.cameras, bpy.data.images):
        for d in list(block_):
            if d.users == 0:
                block_.remove(d)
